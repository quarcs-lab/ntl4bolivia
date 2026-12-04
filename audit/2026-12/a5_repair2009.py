"""A-5: the VIIRS-like emulator uses DMSP-like 2009 as published, whose bright cores are capped at DN 54
(the DMSP-like package repairs it in its own step 2; the VIIRS-like package does not).

2009 is the tuning target (2007 -> 2009), the base of the pre-registered test (2009 -> 2010, 2011) and
one year of h's training pool in every later task, including the application (2011 -> 2013).
Here the pre-registered tasks are rerun with the repaired 2009 and compared with the unrepaired run of
the same re-implementation (emu_viirs.py), which is first checked against the shipped errors:
  - selection over the pre-registered grid (does the chosen emulator change?);
  - sigma2_Q by fifth (robust variance of tuning errors at horizon 2);
  - EM-1..EM-4 on the test task (target 2011) and Amendment 1;
  - LC-1 (held-out coverage of 1.96 sigma_Q);
  - the 2013 application: S^_2013 by unit, so ln L^ (identified units), and the national level.
"""
import numpy as np
import pandas as pd

from emu_viirs import Emu
from lib import VL, links, robust_var, save, work

E_ship = work(VL, 'emulator_unit_errors.csv')
Lk = links(VL).set_index('geo_id')


def run(repair):
    m = Emu(repair2009=repair)
    Q = Lk.reindex(m.geo).fifth_2011.values
    out = {}
    # selection (tuning 2007 -> 2008, 2009)
    hs = {s: m.fit_h(list(range(1993, 2008)), s) for s in (0, 1, 2)}
    score = {}
    for kind, k, s in m.grid():
        errs = [np.nanmedian(np.abs(m.unit_err(m.predict(kind, 2007, t, k, s, hs[s]), t)[0])) for t in (2008, 2009)]
        score[f'{kind}_k{k}_s{s}'] = float(np.mean(errs))
    best = min((n for n in score if not n.startswith('E0')), key=score.get)
    out['selection'] = {'best': best, 'score_best': score[best], 'score_E2_k0_s1': score['E2_k0_s1'],
                        'top5': sorted(score, key=score.get)[:5]}
    kind, k, s = 'E2', 0, 1      # evaluate the shipped choice in both runs (the comparison of interest)
    rows = []
    for task, b, targets, yrs in (('tuning', 2007, (2008, 2009), range(1993, 2008)), ('test', 2009, (2010, 2011), range(1993, 2010)),
                                  ('amendment1', 2010, (2011,), range(1993, 2011))):
        h = m.fit_h(list(yrs), s)
        for t in targets:
            pred = m.predict(kind, b, t, k, s, h)
            e, sp, st = m.unit_err(pred, t)
            e0, _, _ = m.unit_err(m.predict('E0', b, t), t)
            rows.append(pd.DataFrame(dict(geo_id=m.geo, task=task, base=b, target=t, horizon=t - b, fifth=Q, err=e, err_E0=e0,
                                          S_pred=sp, S_true=st)))
    E = pd.concat(rows)
    out['errors'] = E
    tun = E[(E.task == 'tuning') & (E.horizon == 2)].dropna(subset=['err'])
    sig2 = {int(q): robust_var(g.err) for q, g in tun.groupby('fifth')}
    out['sigma2_Q'] = sig2

    def bars(g):
        g = g.dropna(subset=['err'])
        fm = g.groupby('fifth').err.median()
        nat = g.S_pred.sum() / E[(E.task == g.task.iloc[0]) & (E.target == g.target.iloc[0])].S_true.sum() - 1
        return {'median_abs_err': float(g.err.abs().median()), 'fifth_median_err': {int(q): float(v) for q, v in fm.items()},
                'EM1': bool(g.err.abs().median() <= 0.10), 'EM2': bool((fm.abs() <= 0.10).all()),
                'EM3_vs_E0': [float(g.err.abs().median()), float(g.err_E0.abs().median())], 'national_rel_err': float(nat),
                'EM4': bool(abs(nat) <= 0.05)}
    out['test_2011'] = bars(E[(E.task == 'test') & (E.target == 2011)])
    out['amendment1'] = bars(E[E.task == 'amendment1'])
    held = E[((E.task == 'test') & (E.target == 2011)) | (E.task == 'amendment1')].dropna(subset=['err'])
    z = held.err / held.fifth.map(lambda q: np.sqrt(sig2[q]))
    out['LC1'] = {'pooled': float((z.abs() <= 1.96).mean()), 'n': int(len(z)),
                  'by_fifth': {int(q): float((g.abs() <= 1.96).mean()) for q, g in z.groupby(held.fifth)}}
    # application 2011 -> 2013 (h on 1993..2011)
    h = m.fit_h(list(range(1993, 2012)), s)
    pred13 = m.predict(kind, 2011, 2013, k, s, h)
    out['S_hat_2013'] = m.usum(pred13)
    out['national_hat_2013'] = float(out['S_hat_2013'].sum())
    out['geo'] = m.geo
    return out


base, rep = run(False), run(True)

# fidelity of the unrepaired re-implementation to the shipped per-unit errors
chk = base['errors'].merge(E_ship[['geo_id', 'task', 'target', 'err']], on=['geo_id', 'task', 'target'], suffixes=('', '_ship'))
both = chk.dropna(subset=['err', 'err_ship'])
fid = {'max_abs_diff': float((both.err - both.err_ship).abs().max()), 'median_abs_diff': float((both.err - both.err_ship).abs().median()),
       'identified_set_equal': bool((chk.err.isna() == chk.err_ship.isna()).all()),
       'S_hat_2013_vs_links_max_rel_diff': float(np.nanmax(np.abs(base['S_hat_2013'] / Lk.reindex(base['geo']).S_emulated_2013.values - 1)))}

# effect on ln L^ (identified units of the shipped link)
S13 = Lk.reindex(base['geo']).S_vstar_2013.values
with np.errstate(divide='ignore', invalid='ignore'):
    d_lnL = -(np.log(rep['S_hat_2013']) - np.log(base['S_hat_2013']))
ok = np.isfinite(d_lnL) & (S13 > 0)
Q = Lk.reindex(base['geo']).fifth_2011.values
res = {'fidelity_unrepaired_vs_shipped': fid}
for name, r in (('unrepaired', base), ('repaired', rep)):
    res[name] = {k: v for k, v in r.items() if k not in ('errors', 'S_hat_2013', 'geo')}
res['delta_lnL_hat'] = {'median_abs': float(np.median(np.abs(d_lnL[ok]))), 'max_abs': float(np.max(np.abs(d_lnL[ok]))),
                        'by_fifth_median': {int(q): float(np.median(d_lnL[ok & (Q == q)])) for q in range(1, 6)},
                        'national_hat_2013_rel_change': rep['national_hat_2013'] / base['national_hat_2013'] - 1}
save('a5_repair2009', res)
print('fidelity', fid)
for name in ('unrepaired', 'repaired'):
    r = res[name]
    print(f"== {name}: best {r['selection']['best']} ({r['selection']['score_best']:.4f}; E2_k0_s1 {r['selection']['score_E2_k0_s1']:.4f})")
    print('   sigma2_Q', {q: round(v, 4) for q, v in r['sigma2_Q'].items()})
    for t in ('test_2011', 'amendment1'):
        b = r[t]
        print(f"   {t}: mae {b['median_abs_err']:.4f} fifths {[round(v, 3) for v in b['fifth_median_err'].values()]} nat {b['national_rel_err']:+.4f} "
              f"EM1 {b['EM1']} EM2 {b['EM2']} EM3 {b['EM3_vs_E0']} EM4 {b['EM4']}")
    print('   LC1', round(r['LC1']['pooled'], 4), r['LC1']['n'], {q: round(v, 3) for q, v in r['LC1']['by_fifth'].items()})
print('delta lnL^', res['delta_lnL_hat'])
