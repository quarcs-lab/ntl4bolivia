"""A-2 (VIIRS-like): do the published link intervals cover the truth?  A placebo-seam backtest.

The shipped intervals (ln L +- 1.96 link_sd) are tested by LC-1 only through sigma_Q (the measurement
s.d.), not as intervals for L. Here the whole chain is rerun on pseudo-seams where the truth is known:

  for each origin b = 1995..2009 (target t = b + 2, inside the reconstruction era):
    h is fitted on 1993..b; the reconstruction R_t is emulated from R_b with DMSP's b -> t change (E2, s=1);
    a pseudo-VIIRS image is R_t x exp(u_i) for a known "true link" u_i;
    ln L^_i = u_i - e_i   (e_i = ln S^_t - ln S_t, the emulator's real error at horizon 2);
    the shipped measurement variances sigma2_Q (tuning task 2007->2009) and the shipped shrinkage
    (fifth + department means, moment tau2) give posterior means and s.d.;
    coverage = share of units with |u_i - post_i| <= 1.96 sd_i (identified and prior units).

True links u: (a) the shipped posterior ln L of each unit (realistic level, fifth and department
structure); (b) the shipped raw ln L^ where identified (heavier tails), the posterior elsewhere.
Origin 2007 is the tuning task itself (in-sample for sigma2_Q) and is reported separately.

The emulator is re-implemented from METHODS 5.2 (not imported): DMSP resampled to the 15" grid by
area-weighted averaging, Gaussian blur by scipy.ndimage, isotonic h by scikit-learn. It is first
checked against the pre-registered tasks in work/emulator_unit_errors.csv.
Optional 2nd argument 'repair2009': use the DMSP-like package's repaired 2009 (A-5 sensitivity).
"""
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject
from scipy.ndimage import gaussian_filter
from sklearn.isotonic import IsotonicRegression

from lib import DL, RASTERS, VL, links, save, val, work

REPAIR = len(sys.argv) > 1 and sys.argv[1] == 'repair2009'
FLOOR = 0.05

with rasterio.open(RASTERS / 'viirs-like' / 'ntl_viirslike_bolivia_2013.tif') as s:
    prof = s.profile
z = np.load(VL / 'work' / 'zonal_weights_15s.npz')
uid, pix, frac = z['uid'], z['pix'], z['frac'].astype(float)
geo = z['geo_id'].astype(str)
n = len(geo)
M = np.zeros(int(z['npix']), bool); M[pix] = True


def usum(a):
    return np.bincount(uid, weights=frac * a.ravel()[pix], minlength=n)


def readv(y):
    with rasterio.open(RASTERS / 'viirs-like' / f'ntl_viirslike_bolivia_{y}.tif') as s:
        return s.read(1).astype(float)


def readd(y):
    src_path = DL / 'work' / 'dmsp_2009_repaired.tif' if (REPAIR and y == 2009) else RASTERS / 'dmsp-like' / f'ntl_dmsplike_bolivia_{y}.tif'
    out = np.zeros((prof['height'], prof['width']))
    with rasterio.open(src_path) as s:
        reproject(s.read(1).astype(float), out, src_transform=s.transform, src_crs=s.crs,
                  dst_transform=prof['transform'], dst_crs=prof['crs'], resampling=Resampling.average)
    return gaussian_filter(out, sigma=1.0, mode='constant', truncate=4.0)


R = {y: readv(y) for y in range(1993, 2012)}
D = {y: readd(y) for y in range(1993, 2014)}
SR = {y: usum(R[y]) for y in R}


def fit_h(years):
    ref = D[years[-1]].ravel()[M]
    edges = np.unique(np.quantile(ref[ref > 0], np.linspace(0, 1, 101)[1:-1]))
    nb = len(edges) + 2
    cw, cr, cd = np.zeros(nb), np.zeros(nb), np.zeros(nb)
    for y in years:
        d, r = D[y].ravel()[M], R[y].ravel()[M]
        b = np.where(d > 0, 1 + np.searchsorted(edges, d), 0)
        cw += np.bincount(b, minlength=nb); cr += np.bincount(b, r, minlength=nb); cd += np.bincount(b, d, minlength=nb)
    ok = cw > 0
    x, yv = cd[ok] / cw[ok], cr[ok] / cw[ok]
    yi = IsotonicRegression(increasing=True).fit(np.arange(ok.sum()), yv, sample_weight=cw[ok]).predict(np.arange(ok.sum()))
    return lambda d: np.interp(d, x, yi)


def emulate(b, t, h):
    out = np.maximum(R[b] + h(D[t]) - h(D[b]), 0)
    return np.where(out < FLOOR, 0.0, out)


def unit_err(b, t, h):
    sp, st = usum(emulate(b, t, h)), SR[t]
    e = np.full(n, np.nan)
    ok = (sp > 0) & (st > 0)
    e[ok] = np.log(sp[ok]) - np.log(st[ok])
    return e, sp


# ---- 1. validate the re-implementation on the pre-registered tasks ----------------------------------
E = work(VL, 'emulator_unit_errors.csv').set_index(['task', 'target', 'geo_id'])
check = {}
for task, b, t, years in (('tuning', 2007, 2009, range(1993, 2008)), ('test', 2009, 2011, range(1993, 2010)),
                          ('amendment1', 2010, 2011, range(1993, 2011))):
    e, _ = unit_err(b, t, fit_h(list(years)))
    shipped = E.loc[(task, t)].reindex(geo).err.values
    both = np.isfinite(e) & np.isfinite(shipped)
    check[task] = {'n_both': int(both.sum()), 'median_abs_err_mine': float(np.nanmedian(np.abs(e))),
                   'median_abs_err_shipped': float(np.nanmedian(np.abs(shipped))),
                   'corr': float(np.corrcoef(e[both], shipped[both])[0, 1]),
                   'median_abs_diff': float(np.median(np.abs(e[both] - shipped[both]))),
                   'identified_set_equal': bool((np.isfinite(e) == np.isfinite(shipped)).all())}
print('re-implementation vs shipped:', check)

# ---- 2. backtest -------------------------------------------------------------------------------------
L = links(VL).set_index('geo_id').reindex(geo)
Q = L.fifth_2011.values
dept = L.dept.values
s5 = val(VL, 's5_products')
sig2 = np.array([s5['link']['sigma2_by_fifth'][str(q)] for q in Q])


def design():
    cols, names = [np.ones(n)], ['c']
    for q in (2, 3, 4, 5):
        cols.append((Q == q).astype(float))
    for d in sorted(set(dept))[1:]:
        cols.append((dept == d).astype(float))
    return np.column_stack(cols)


X = design()


def shrink(y, s2):
    has = np.isfinite(y)
    Xh, yh, sh = X[has], y[has], s2[has]
    tau2 = max(np.var(yh) - np.mean(sh), 1e-4)
    for _ in range(500):
        w = 1 / (tau2 + sh)
        beta = np.linalg.solve((Xh.T * w) @ Xh, (Xh.T * w) @ yh)
        new = max(np.mean((yh - Xh @ beta) ** 2 - sh), 1e-4)
        if abs(new - tau2) < 1e-10:
            tau2 = new; break
        tau2 = new
    w = 1 / (tau2 + sh)
    Vb = np.linalg.inv((Xh.T * w) @ Xh)
    beta = Vb @ ((Xh.T * w) @ yh)
    prior = X @ beta
    post, var = prior.copy(), tau2 + np.einsum('ij,jk,ik->i', X, Vb, X)
    wt = tau2 / (tau2 + sh)
    post[has] = wt * yh + (1 - wt) * prior[has]
    var[has] = 1 / (1 / tau2 + 1 / sh)
    return post, np.sqrt(var), has, tau2


U = {'posterior': L.ln_L.values, 'raw_where_identified': np.where(np.isfinite(L.ln_L_hat.values), L.ln_L_hat.values, L.ln_L.values)}
rows = []
for b in range(1995, 2010):
    t = b + 2
    e, sp = unit_err(b, t, fit_h(list(range(1993, b + 1))))
    for uname, u in U.items():
        # identification: pseudo-VIIRS > 0 iff S_t > 0; emulated > 0
        y = np.where(np.isfinite(e), u - e, np.nan)
        post, sd, has, tau2 = shrink(y, sig2)
        cov = np.abs(u - post) <= 1.96 * sd
        for q in range(1, 6):
            for grp, m in (('identified', has), ('prior', ~has)):
                mm = m & (Q == q)
                if mm.any():
                    rows.append(dict(origin=b, truth=uname, fifth=q, group=grp, n=int(mm.sum()), covered=int(cov[mm].sum()),
                                     tau2=tau2, mean_e=float(np.nanmean(e[mm])) if grp == 'identified' else np.nan))
B = pd.DataFrame(rows)


def summary(df):
    g = df.groupby(['fifth', 'group'])[['n', 'covered']].sum()
    g['coverage'] = g.covered / g.n
    tot = df[['n', 'covered']].sum()
    return {'pooled': float(tot.covered / tot.n), 'n': int(tot.n),
            'by_fifth_group': {f'Q{q}_{grp}': {'n': int(r.n), 'coverage': float(r.coverage)} for (q, grp), r in g.iterrows()}}


out = {'reimplementation_check': check, 'repair2009': REPAIR}
for uname in U:
    held = B[(B.truth == uname) & (B.origin != 2007)]
    out[f'truth={uname}'] = {'held_out_origins': summary(held), 'origin_2007_in_sample': summary(B[(B.truth == uname) & (B.origin == 2007)]),
                             'by_origin': {int(o): float(g.covered.sum() / g.n.sum()) for o, g in B[B.truth == uname].groupby('origin')}}
save('a2_backtest_viirs' + ('_repair2009' if REPAIR else ''), out)
for uname in U:
    r = out[f'truth={uname}']['held_out_origins']
    print(uname, 'pooled coverage', round(r['pooled'], 3), 'n', r['n'])
    print('   ', {k: (v['n'], round(v['coverage'], 2)) for k, v in r['by_fifth_group'].items()})
    print('    by origin', {k: round(v, 2) for k, v in out[f'truth={uname}']['by_origin'].items()})
