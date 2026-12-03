"""Step 3: the emulator g of the derived era's VIIRS -> DN model (PREREGISTRATION step 3).

The derived era (2014-2024) is Chiovelli et al.'s model applied to EOG's VNL v2 annual composites.
g learns that mapping from the VIIRS era of the VIIRS-like series (EOG monthly composites averaged
to years, averaged onto the 30" grid): extremely randomized trees on 13 neighbourhood features,
trained on every Bolivian pixel of year t + 1 to emulate year t (backward, horizon 1).

Tasks (municipal errors e = ln X_hat - ln X, X total light S or population-weighted mean PW):
  tuning   train 2015 -> emulate 2014           gives the emulator variance by fifth
  test     train 2016 -> 2015, 2019 -> 2018, 2024 -> 2023   bars EM-1..EM-4 (S), reported for PW
  apply    train 2014 -> emulate 2013           the link's denominator side (X_hat 2013)
  offset   the application model on V_t and on V_t - c0, t = 2017..2024 (the offset transfer)

Outputs: work/emulated/derived_hat_2013.tif, work/emulator_unit_errors.csv, work/offset_transfer.csv;
outputs/validation/s3_emulator.json
"""
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

from common import (C0, C0_JSON, PW, WORK, Zonal, dmsp_path, features, fifths, on_dmsp_grid, pool, read, record,
                    viirs_path, write_cog)

assert abs(json.loads(C0_JSON.read_text())['results']['c0'] - C0) < 1e-12, 'c0 differs from the VIIRS-like product'
Z = Zonal(); P = PW(); M = Z.mask
shape = read(dmsp_path(2013)).shape
Q = fifths(Z.geo_id)
PARAMS = dict(n_estimators=60, min_samples_leaf=5, max_features=0.6, random_state=1, n_jobs=-1)
V, F = {}, {}


def feat(y):
    if y not in F:
        V[y] = on_dmsp_grid(viirs_path(y))
        F[y] = features(V[y], M)
    return F[y]


def fit(y):
    return ExtraTreesRegressor(**PARAMS).fit(feat(y), read(dmsp_path(y)).ravel()[M])


def image(pred):
    out = np.zeros(M.size); out[M] = pred
    return out.reshape(shape)


def stats(img):
    return dict(S=Z.sum(img), PW=P.mean(img))


def task(name, train, target):
    g = fit(train)
    pred = stats(image(g.predict(feat(target))))
    true, pers = stats(read(dmsp_path(target))), stats(read(dmsp_path(train)))
    rows, summ = [], {}
    for k in ('S', 'PW'):
        ok = (pred[k] > 0) & (true[k] > 0)
        e = np.where(ok, np.log(np.where(ok, pred[k], 1)) - np.log(np.where(ok, true[k], 1)), np.nan)
        okp = (pers[k] > 0) & (true[k] > 0)
        ep = np.where(okp, np.log(np.where(okp, pers[k], 1)) - np.log(np.where(okp, true[k], 1)), np.nan)
        rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, task=name, train=train, target=target, stat=k, fifth=Q,
                                      true=true[k], pred=pred[k], persistence=pers[k], err=e, err_persistence=ep)))
        fin = np.isfinite(e)
        fq = {int(q): dict(n=int((fin & (Q == q)).sum()), median=float(np.median(e[fin & (Q == q)])) if (fin & (Q == q)).any() else None)
              for q in range(1, 6)}
        nat = float(np.nansum(np.where(ok, pred[k], 0)) / np.nansum(np.where(ok, true[k], 0)) - 1) if k == 'S' else None
        s = dict(n=int(fin.sum()), median_abs=float(np.median(np.abs(e[fin]))), fifths=fq,
                 persistence_median_abs=float(np.nanmedian(np.abs(ep))), national_rel=nat)
        s['EM1'] = s['median_abs'] <= 0.10
        s['EM2'] = all(abs(v['median']) <= 0.10 for v in fq.values() if v['n'] >= 10)
        s['EM3'] = s['median_abs'] < s['persistence_median_abs']
        s['EM4'] = None if nat is None else abs(nat) <= 0.05
        summ[k] = s
    return pd.concat(rows), summ, g


errs, res = [], dict(params={k: v for k, v in PARAMS.items() if k != 'n_jobs'}, tasks={})
for name, train, target in (('tuning', 2015, 2014), ('test', 2016, 2015), ('test', 2019, 2018), ('test', 2024, 2023)):
    df, summ, _ = task(name, train, target)
    errs.append(df)
    res['tasks'][f'{name}_{train}_to_{target}'] = summ
    print(f"{name} {train}->{target}: S median |e| {summ['S']['median_abs']:.3f} (persistence {summ['S']['persistence_median_abs']:.3f}), "
          f"fifths {({q: None if v['median'] is None else round(v['median'], 3) for q, v in summ['S']['fifths'].items()})}, "
          f"national {100 * summ['S']['national_rel']:+.1f} %; PW median |e| {summ['PW']['median_abs']:.3f}")
E = pd.concat(errs)
E.to_csv(WORK / 'emulator_unit_errors.csv', index=False)
tests = {k: v for k, v in res['tasks'].items() if k.startswith('test')}
res['bars_S'] = {b: all(v['S'][b] for v in tests.values()) for b in ('EM1', 'EM2', 'EM3', 'EM4')}
res['bars_PW_reported'] = {b: all(v['PW'][b] for v in tests.values()) for b in ('EM1', 'EM2', 'EM3')}

# emulator variance by fifth (tuning task), pooled by the rule -------------------------------------------
sig = {}
for k in ('S', 'PW'):
    t = E[(E.task == 'tuning') & (E.stat == k)].set_index('geo_id').reindex(Z.geo_id)
    has = t.err.notna().values
    grp = pool(Q, has)
    out = {}
    for gname in sorted(set(grp.values())):
        members = [q for q, gq in grp.items() if gq == gname]
        e = t.err.values[has & np.isin(Q, members)]
        out[gname] = dict(members=members, n=int(len(e)), sigma2=float((1.4826 * np.median(np.abs(e - np.median(e)))) ** 2))
    sig[k] = dict(groups={int(q): int(g) for q, g in grp.items()}, by_group=out,
                  by_fifth={int(q): out[grp[q]]['sigma2'] for q in range(1, 6)})
res['sigma2_emu'] = sig

# application: train 2014 -> emulate 2013; and the offset transfer ------------------------------------------
g14 = fit(2014)
h13 = image(g14.predict(feat(2013)))
write_cog(WORK / 'emulated' / 'derived_hat_2013.tif', h13, dict(
    year=2013, units='DN', series='emulated derived (VIIRS -> DMSP-like DN) 2013',
    method='ExtraTrees on 13 VIIRS features, trained on 2014 (PREREGISTRATION step 3)', source=viirs_path(2013).name))
a13 = stats(h13)
d13 = stats(read(dmsp_path(2013)))
rows = []
for t in range(2017, 2025):
    raw = stats(image(g14.predict(feat(t))))
    cor = stats(image(g14.predict(features(on_dmsp_grid(viirs_path(t), offset=C0), M))))
    rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, year=t, S_g=raw['S'], S_g_c0=cor['S'], PW_g=raw['PW'], PW_g_c0=cor['PW'])))
    print(f'offset transfer {t}: national S factor {cor["S"].sum() / raw["S"].sum():.4f}')
OT = pd.concat(rows)
OT.to_csv(WORK / 'offset_transfer.csv', index=False)
pd.DataFrame(dict(geo_id=Z.geo_id, S_hat_2013=a13['S'], PW_hat_2013=a13['PW'], S_dmsp_2013=d13['S'], PW_dmsp_2013=d13['PW'])
             ).to_csv(WORK / 'emulated' / 'unit_2013.csv', index=False)
res['application'] = dict(train=2014, target=2013, national_S_hat=float(a13['S'].sum()), national_S_dmsp=float(d13['S'].sum()),
                          national_rel=float(a13['S'].sum() / d13['S'].sum() - 1),
                          units_S_hat_pos=int((a13['S'] > 0).sum()), units_dmsp_pos=int((d13['S'] > 0).sum()),
                          units_PW_hat_pos=int((a13['PW'] > 0).sum()), units_PW_dmsp_pos=int((d13['PW'] > 0).sum()))
res['offset_transfer_national_S'] = {int(t): float(g.S_g_c0.sum() / g.S_g.sum()) for t, g in OT.groupby('year')}
record('s3_emulator', res, inputs=[dmsp_path(y) for y in range(2013, 2025)] + [viirs_path(y) for y in range(2013, 2025)] + [C0_JSON])
print('bars (S, all test tasks):', res['bars_S'], '| PW reported:', res['bars_PW_reported'])
print('sigma2_emu S by fifth:', {q: round(v, 4) for q, v in sig['S']['by_fifth'].items()}, '| PW:', {q: round(v, 4) for q, v in sig['PW']['by_fifth'].items()})
print(f"application 2013: national emulated / DMSP {100 * res['application']['national_rel']:+.1f} %")
