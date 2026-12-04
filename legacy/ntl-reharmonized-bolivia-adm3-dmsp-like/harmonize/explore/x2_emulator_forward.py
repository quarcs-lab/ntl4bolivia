"""Exploration x2 (before the pre-registration; DECISIONS M03): how well can the derived DN be
emulated from the VIIRS-like series' VIIRS era?

  isotonic  a monotone map T(K_sigma * V), sigma in {0, 0.5, 1, 1.5} px, fitted on 2014 pixels
  trees     the 13-feature extremely randomized trees of step 3, fitted on 2014

Both are applied forward to 2015, 2016 and 2017 and scored on municipal totals (median |e|, fifth
medians, national error). The trees were adopted. Output: outputs/validation/explore_x2_emulator_forward.json
"""
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import Zonal, blur, dmsp_path, features, fifths, on_dmsp_grid, read, record, viirs_path  # noqa: E402

Z = Zonal(); M = Z.mask; Q = fifths(Z.geo_id); shape = read(dmsp_path(2013)).shape
V = {y: on_dmsp_grid(viirs_path(y)) for y in (2014, 2015, 2016, 2017)}
D = {y: read(dmsp_path(y)) for y in V}


def score(pred_img, y):
    sp, so = Z.sum(pred_img), Z.sum(D[y]); ok = (sp > 0) & (so > 0); e = np.log(sp[ok]) - np.log(so[ok])
    return dict(median_abs=float(np.median(np.abs(e))), n=int(ok.sum()), national_rel=float(sp.sum() / so.sum() - 1),
                fifths={int(q): float(np.median(e[Q[ok] == q])) for q in range(1, 6) if (Q[ok] == q).sum() >= 10})


def iso_fit(U, R, nb=200):
    """Binned conditional mean of R given U > 0 (200 quantile bins), made monotone by pool-adjacent-violators."""
    u, r = U.ravel()[M], R.ravel()[M]; pos = u > 0
    e = np.unique(np.quantile(u[pos], np.linspace(0, 1, nb + 1)[1:-1])); b = np.searchsorted(e, u[pos])
    n = np.bincount(b, minlength=e.size + 1); ok = n > 0
    cu = np.bincount(b, weights=u[pos], minlength=n.size)[ok] / n[ok]
    cr = np.bincount(b, weights=r[pos], minlength=n.size)[ok] / n[ok]
    vals, wts, cnt = [], [], []
    for yi, wi in zip(cr, n[ok]):
        vals.append(yi); wts.append(wi); cnt.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / (wts[-2] + wts[-1])
            vals[-2:] = [v]; wts[-2:] = [wts[-2] + wts[-1]]; cnt[-2:] = [cnt[-2] + cnt[-1]]
    return cu, np.repeat(vals, cnt), float(r[~pos].mean()) if (~pos).any() else 0.0


def iso_apply(T, U):
    cu, cr, t0 = T; out = np.full(U.shape, t0); p = U > 0
    out[p] = np.interp(U[p], cu, cr); hi = U > cu[-1]; out[hi] = U[hi] * cr[-1] / cu[-1]
    return out


res = {'isotonic': {}, 'trees': {}}
for s in (0, 0.5, 1, 1.5):
    K = (lambda v: blur(v, [s], [1.0])) if s else (lambda v: v)
    T = iso_fit(K(V[2014]), D[2014])
    res['isotonic'][str(s)] = {y: score(iso_apply(T, K(V[y])), y) for y in (2015, 2016, 2017)}
g = ExtraTreesRegressor(n_estimators=60, min_samples_leaf=5, max_features=0.6, random_state=1, n_jobs=-1).fit(
    features(V[2014], M), D[2014].ravel()[M])
for y in (2015, 2016, 2017):
    out = np.zeros(M.size); out[M] = g.predict(features(V[y], M))
    res['trees'][y] = score(out.reshape(shape), y)
record('explore_x2_emulator_forward', res, inputs=[viirs_path(y) for y in V] + [dmsp_path(y) for y in V])
for k, v in res['isotonic'].items():
    print(f'isotonic sigma {k}:', {y: round(s['median_abs'], 3) for y, s in v.items()})
print('trees:', {y: round(s['median_abs'], 3) for y, s in res['trees'].items()})
