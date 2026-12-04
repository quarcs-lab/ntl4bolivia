"""Step 3: emulate the reconstruction for 2012 and 2013 from DMSP (the transfer standard).

The VIIRS-like series has no year observed by both of its sources: the DMSP-based reconstruction
stops in 2011 and VIIRS starts in 2012. The DMSP record, however, runs to 2013 (DMSP-like series,
Chiovelli et al. 2026). Cheng et al.'s reconstruction of year t is a function of DMSP in year t
plus slowly changing land cover, so we learn, on 1992-2011, how the reconstruction changes when
DMSP changes, and carry the 2011 reconstruction to 2012 and 2013 with the observed DMSP change.
The emulated 2013 image is "what the reconstruction would have shown in 2013", and sits next to
the real VIIRS 2013 image: the overlap that step 4 needs.

Candidates (PREREGISTRATION.md, step 3), base year b, target year tau, D~ = DMSP-like resampled
to the 15" grid and blurred by sigma_s pixels:
  E0  R^[p,tau] = R[p,b]
  E1  R^[p,tau] = R[p,b] (D~[p,tau] + k) / (D~[p,b] + k)
  E2  R^[p,tau] = max(R[p,b] + h(D~[p,tau]) - h(D~[p,b]), 0),  h = isotonic E[R | D~] on 1993..b
  E3  E1 where R[p,b] > 0, E2 where R[p,b] = 0
All predictions are floored like the reconstruction (values < 0.05 nW set to 0).
Tuning: base 2007 -> 2008, 2009. Test: base 2009 -> 2010, 2011 (bars EM-1..EM-4).
Application: base 2011 -> 2012, 2013, with h fitted on 1993-2011.

Per-unit errors of the selected emulator (tuning, test, Amendment 1) are saved for total light and,
from v1.1, for the population-weighted mean (Amendment 3).

Outputs: work/emulated/recon_hat_{2012,2013}.tif, work/emulator_unit_errors.csv; outputs/validation/s3_emulator.json.
"""
import itertools

import numpy as np
import pandas as pd

from common import (FLOOR, PW, WORK, Zonal, blur, dmsp_on_viirs_grid, dmsp_path, panel, pav, read, record,
                    viirs_path, write_cog)

Z = Zonal()
M = Z.mask
PWop = PW()
pan = panel()
q11 = pan[pan.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(Z.geo_id)
Q = pd.qcut(q11.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values

R = {y: read(viirs_path(y)) for y in range(1993, 2012)}
D = {y: dmsp_on_viirs_grid(y) for y in range(1993, 2014)}
_blur_cache = {}


def Dt(y, s):
    if (y, s) not in _blur_cache:
        _blur_cache[(y, s)] = blur(D[y], [s], [1.0]) if s > 0 else D[y]
    return _blur_cache[(y, s)]


def fit_h(years, s, nbins=100):
    """Isotonic E[R | D~] pooled over `years`: bin 0 is D~ = 0, then quantile bins of D~ > 0."""
    ref = Dt(years[-1], s).ravel()[M]
    edges = np.unique(np.quantile(ref[ref > 0], np.linspace(0, 1, nbins + 1)[1:-1]))
    sw, sr, sd = np.zeros(len(edges) + 2), np.zeros(len(edges) + 2), np.zeros(len(edges) + 2)
    for y in years:
        d = Dt(y, s).ravel()[M]; r = R[y].ravel()[M]
        b = np.where(d > 0, 1 + np.searchsorted(edges, d), 0)
        sw += np.bincount(b, minlength=sw.size); sr += np.bincount(b, weights=r, minlength=sw.size)
        sd += np.bincount(b, weights=d, minlength=sw.size)
    ok = sw > 0
    x = sd[ok] / sw[ok]; y_ = pav(sr[ok] / sw[ok], sw[ok])
    return lambda d: np.interp(d, x, y_)


def predict(kind, b, tau, k, s, h=None):
    Rb = R[b]
    if kind == 'E0':
        out = Rb.copy()
    else:
        d0, d1 = Dt(b, s), Dt(tau, s)
        e1 = Rb * (d1 + k) / (d0 + k)
        if kind == 'E1':
            out = e1
        else:
            e2 = np.maximum(Rb + h(d1) - h(d0), 0)
            out = e2 if kind == 'E2' else np.where(Rb > 0, e1, e2)
    out = np.where(out < FLOOR, 0.0, out)
    return out


def metrics(pred, truth):
    sp, st = Z.sum(pred), Z.sum(truth)
    ok = (sp > 0) & (st > 0)
    e = np.log(sp[ok]) - np.log(st[ok])
    lg = lambda a: np.log(a.ravel()[M] + FLOOR)
    return dict(median_abs_err=float(np.median(np.abs(e))), mean_err=float(np.mean(e)),
                fifth_median_err={int(q): float(np.median(e[Q[ok] == q])) for q in range(1, 6)},
                national_rel_err=float(sp.sum() / st.sum() - 1), n_units=int(ok.sum()),
                units_zero_pred_lit_truth=int(((sp == 0) & (st > 0)).sum()),
                pixel_r_log=float(np.corrcoef(lg(pred), lg(truth))[0, 1]))


def evaluate(b, targets):
    res = {}
    hs = {s: fit_h(list(range(1993, b + 1)), s) for s in (0, 1, 2)}
    grid = [('E0', 0, 0)] + [(kind, k, s) for kind in ('E1', 'E3') for k, s in itertools.product((1, 3, 10), (0, 1, 2))] \
        + [('E2', 0, s) for s in (0, 1, 2)]
    for kind, k, s in grid:
        name = f'{kind}_k{k}_s{s}'
        res[name] = {str(t): metrics(predict(kind, b, t, k, s, hs[s]), R[t]) for t in targets}
        res[name]['score'] = float(np.mean([res[name][str(t)]['median_abs_err'] for t in targets]))
    return res


tune = evaluate(2007, [2008, 2009])
best = min((n for n in tune if not n.startswith('E0')), key=lambda n: tune[n]['score'])
kind, k, s = best.split('_')[0], int(best.split('_k')[1].split('_')[0]), int(best.split('_s')[1])
print('tuning (median |error|, mean of 2008 and 2009):')
for n in sorted(tune, key=lambda n: tune[n]['score'])[:6] + ['E0_k0_s0']:
    print(f'  {n:<12} {tune[n]["score"]:.4f}')
print(f'selected: {best}')

test = evaluate(2009, [2010, 2011])
tb, t0 = test[best]['2011'], test['E0_k0_s0']['2011']
bars = dict(EM1=tb['median_abs_err'] <= 0.10,
            EM2=all(abs(v) <= 0.10 for v in tb['fifth_median_err'].values()),
            EM3=tb['median_abs_err'] < t0['median_abs_err'],
            EM4=abs(tb['national_rel_err']) <= 0.05)
print(f"test 2009->2011: selected {tb['median_abs_err']:.4f} (E0 {t0['median_abs_err']:.4f}); fifths "
      f"{ {q: round(v, 3) for q, v in tb['fifth_median_err'].items()} }; national {100 * tb['national_rel_err']:+.2f} %; "
      f"pixel r {tb['pixel_r_log']:.3f}; bars {bars}")

# ---- Amendment 1 (post hoc; PREREGISTRATION.md): a check inside one DMSP satellite --------------------
# The pre-registered test (2009 -> 2010, 2011) crosses the F16 -> F18 change of 2010; the application
# (2011 -> 2012, 2013) stays on F18. The only within-F18 check the reconstruction allows is 2010 -> 2011.
h10 = fit_h(list(range(1993, 2011)), s)
am1 = dict(selected=metrics(predict(kind, 2010, 2011, k, s, h10), R[2011]),
           persistence=metrics(predict('E0', 2010, 2011, 0, 0), R[2011]))
am1['bars_same_thresholds'] = dict(
    EM1=am1['selected']['median_abs_err'] <= 0.10,
    EM2=all(abs(v) <= 0.10 for v in am1['selected']['fifth_median_err'].values()),
    EM3=am1['selected']['median_abs_err'] < am1['persistence']['median_abs_err'],
    EM4=abs(am1['selected']['national_rel_err']) <= 0.05)
a1 = am1['selected']
print(f"amendment 1, F18 2010->2011: {a1['median_abs_err']:.4f} (E0 {am1['persistence']['median_abs_err']:.4f}); fifths "
      f"{ {q: round(v, 3) for q, v in a1['fifth_median_err'].items()} }; national {100 * a1['national_rel_err']:+.2f} %; "
      f"bars {am1['bars_same_thresholds']}")

# ---- per-unit errors of the selected emulator (inputs of the link's measurement variance, step 5) -------
rows = []
for task, b, targets, years_h in (('tuning', 2007, (2008, 2009), range(1993, 2008)), ('test', 2009, (2010, 2011), range(1993, 2010)),
                                  ('amendment1', 2010, (2011,), range(1993, 2011))):
    hh = fit_h(list(years_h), s)
    for t in targets:
        pr = predict(kind, b, t, k, s, hh)
        sp, st = Z.sum(pr), Z.sum(R[t])
        pp, pt = PWop.mean(pr), PWop.mean(R[t])
        lerr = lambda a, b: np.where((a > 0) & (b > 0), np.log(np.maximum(a, 1e-300)) - np.log(np.maximum(b, 1e-300)), np.nan)
        rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, task=task, base=b, target=t, horizon=t - b, fifth=Q,
                                      S_true=st, S_pred=sp, err=lerr(sp, st), PW_true=pt, PW_pred=pp, err_pw=lerr(pp, pt))))
pd.concat(rows).to_csv(WORK / 'emulator_unit_errors.csv', index=False)

# ---- application: base 2011 -> 2012, 2013 -----------------------------------------------------------
h = fit_h(list(range(1993, 2012)), s)
hat = {}
for t in (2012, 2013):
    hat[t] = predict(kind, 2011, t, k, s, h)
    write_cog(WORK / 'emulated' / f'recon_hat_{t}.tif', hat[t], dict(
        year=t, units='nW/cm2/sr (reconstruction scale)', method=f'{best}: base 2011, DMSP-like 2011 -> {t}',
        note='emulated reconstruction: what the DMSP-based reconstruction would have shown in this year'))
app = {str(t): dict(national=float(Z.sum(hat[t]).sum()), national_2011=float(Z.sum(R[2011]).sum()),
                    dmsp_national_change=float(Z.sum(D[t]).sum() / Z.sum(D[2011]).sum() - 1)) for t in (2012, 2013)}
print('application:', {t: (round(v['national']), round(v['national'] / v['national_2011'] - 1, 4),
                           round(v['dmsp_national_change'], 4)) for t, v in app.items()})
record('s3_emulator', dict(selected=dict(name=best, kind=kind, k=k, sigma_s=s), tuning=tune, test=test,
                           test_selected_2011=tb, test_persistence_2011=t0, bars=bars, passed=all(bars.values()),
                           application=app, amendment_1_within_F18=am1),
       inputs=[viirs_path(y) for y in range(1993, 2012)] + [dmsp_path(y) for y in range(1993, 2014)])
