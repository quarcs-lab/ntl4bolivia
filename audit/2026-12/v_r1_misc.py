"""Re-verification of reviewer R1's F3 (LC-1 by horizon), F8 (CM-1 uncertainty), F9 (Q1's era-1 change
depends on the grouping year) and F10 (2017-spanning windows set the 'ordinary' bounds), VIIRS-like.
"""
import numpy as np
import pandas as pd
import rasterio

from lib import SEED, VL, orig_panel, rh_panel, save, val, work

res = {}
# F3: LC-1 by task and horizon (shipped sigma_Q)
E = work(VL, 'emulator_unit_errors.csv').dropna(subset=['err'])
sig = {int(q): np.sqrt(v) for q, v in val(VL, 's5_products')['link']['sigma2_by_fifth'].items()}
E['cov'] = (E.err / E.fifth.map(sig)).abs() <= 1.96
res['LC1_by_task_target'] = {f'{t}:{g}': {'coverage': float(d['cov'].mean()), 'n': int(len(d))} for (t, g), d in E.groupby(['task', 'target'])}

# F8: CM-1 with a unit bootstrap of median|p - a| - median|a|
z = np.load(VL / 'work' / 'zonal_weights_15s.npz')
uid, pix, frac, n = z['uid'], z['pix'], z['frac'].astype(float), len(z['geo_id'])
usum = lambda a: np.bincount(uid, weights=frac * a.ravel()[pix], minlength=n)


def rd(p):
    with rasterio.open(p) as s:
        a = s.read(1).astype(float)
    a[~np.isfinite(a)] = 0
    return a


CM = VL / 'inputs' / 'cheng_monthly'
q1 = {y: usum(np.mean([rd(CM / f'cheng_simulated_bolivia_{y}{m:02d}.tif') for m in (1, 2, 3)], axis=0)) for y in (2011, 2012)}
S11 = usum(rd(VL.parent / 'rasters' / 'viirs-like' / 'ntl_viirslike_bolivia_2011.tif'))
S12h = usum(rd(VL / 'work' / 'emulated' / 'recon_hat_2012.tif'))
ok = (q1[2011] > 0) & (q1[2012] > 0) & (S11 > 0) & (S12h > 0)
a = np.log(q1[2012][ok]) - np.log(q1[2011][ok])
p = np.log(S12h[ok]) - np.log(S11[ok])
e = p - a
rng = np.random.default_rng(SEED)
d = []
for _ in range(2000):
    i = rng.integers(0, len(a), len(a))
    d.append(np.median(np.abs(e[i])) - np.median(np.abs(a[i])))
res['CM1'] = {'n': int(ok.sum()), 'median_abs_err_emulator': float(np.median(np.abs(e))), 'median_abs_err_persistence': float(np.median(np.abs(a))),
              'diff': float(np.median(np.abs(e)) - np.median(np.abs(a))), 'diff_ci95': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
              'share_units_emulator_closer': float((np.abs(e) < np.abs(a)).mean()), 'share_tied': float((np.abs(e) == np.abs(a)).mean())}

# F9: Q1's 2001 -> 2011 change of the reconstruction, by grouping
V = orig_panel('viirs')
S = V.pivot(index='geo_id', columns='year', values='ntl_sum')
PW = V.pivot(index='geo_id', columns='year', values='ntl_pw_mean')
L = np.log(S.where(S > 0))
ch = L[2011] - L[2001]


def q(score):
    return pd.qcut(score.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)


res['Q1_change_2001_2011'] = {}
for name, sc in (('pw_2011', PW[2011]), ('pw_2001', PW[2001]), ('pw_mean_1999_2003', PW[[1999, 2000, 2001, 2002, 2003]].mean(axis=1)),
                 ('pw_2014', PW[2014])):
    g = ch.groupby(q(sc)).median()
    res['Q1_change_2001_2011'][name] = {int(k): float(v) for k, v in g.items()}

# F10: which windows set the bounds of the seam ranges (raw and B')
P = rh_panel(VL)
Qf = P[P.year == 2011].set_index('geo_id').fifth_2011
WIN2 = [(a_, a_ + 2) for a_ in range(1993, 2010)] + [(a_, a_ + 2) for a_ in range(2013, 2023)]
bounds = {}
for nm, col in (('raw', 'ntl_sum_raw'), ("B'", 'ntl_sum_rh')):
    w = P.pivot(index='geo_id', columns='year', values=col)
    lw = np.log(w.where(w > 0))
    ch2 = pd.DataFrame({f'{a_}-{b_}': (lw[b_] - lw[a_]).groupby(Qf).median() for a_, b_ in WIN2})
    span = [c for c in ch2.columns if int(c[:4]) <= 2016 and int(c[5:]) >= 2017]
    bounds[nm] = {int(k): {'argmax': ch2.loc[k].idxmax(), 'max': float(ch2.loc[k].max()),
                           'max_without_2017_spanning': float(ch2.loc[k].drop(span).max()),
                           'argmin': ch2.loc[k].idxmin()} for k in ch2.index}
    g = ch2.loc[1] - ch2.loc[4]
    bounds[nm]['gradient'] = {'argmax': g.idxmax(), 'max': float(g.max()), 'max_without_2017_spanning': float(g.drop(span).max())}
res['window_bounds'] = bounds
save('v_r1_misc', res)
for k, v in res.items():
    print(k, v)
