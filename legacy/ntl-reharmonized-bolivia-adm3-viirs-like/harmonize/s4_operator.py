"""Step 4: the forward operator H, from VIIRS to the reconstruction's measurement scale.

    H(V) = T(K * V)

K is a normalised mixture of two Gaussians, (1 - w) G(sigma1) + w G(sigma2): the reconstruction's
spatial footprint (DMSP's blur and its halo). T is a monotone map fitted as the conditional mean of
the emulated 2013 reconstruction given K * V*_2013 (binned, then pool-adjacent-violators), so that
summed over pixels H keeps the reconstruction's expected light: it is the right map for totals.
T is linear-interpolated in log(K * V) between bin centres, flat below the first, and
proportional above the last. No floor is applied to H's output (DECISIONS H10).

Selection of (sigma1, w, sigma2) on the grid of PREREGISTRATION.md: minimum pixel-level squared
error of ln(x + 0.05) inside Bolivia, 2013. Out-of-sample: H fitted on 2013 applied to V*_2012,
against the emulated 2012 (bars OP-1..OP-3). Then A[t] = H(V*[t]) for t = 2012..2024.

Outputs: work/a/a_{year}.tif (2012-2024); outputs/validation/s4_operator.json.
"""
import itertools

import numpy as np
import pandas as pd

from common import FLOOR, VIIRS, WORK, Zonal, blur, panel, pav, read, record, write_cog

Z = Zonal()
M = Z.mask
pan = panel()
q11 = pan[pan.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(Z.geo_id)
Q = pd.qcut(q11.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values
vstar = {y: read(WORK / 'vstar' / f'vstar_{y}.tif') for y in VIIRS}
rhat = {y: read(WORK / 'emulated' / f'recon_hat_{y}.tif') for y in (2012, 2013)}
NB = 200


def fit_T(U, R):
    u, r = U.ravel()[M], R.ravel()[M]
    pos = u > 0
    edges = np.unique(np.quantile(u[pos], np.linspace(0, 1, NB + 1)[1:-1]))
    b = np.searchsorted(edges, u[pos])
    n = np.bincount(b, minlength=edges.size + 1); ok = n > 0
    cu = np.bincount(b, weights=u[pos], minlength=n.size)[ok] / n[ok]
    cr = pav(np.bincount(b, weights=r[pos], minlength=n.size)[ok] / n[ok], n[ok])
    t0 = float(r[~pos].mean()) if (~pos).any() else 0.0           # T(0): light where K*V = 0
    return dict(u=cu, t=cr, t0=t0, n=n[ok])


def apply_T(T, U):
    out = np.full(U.shape, T['t0'])
    p = U > 0
    lu = np.log(U[p])
    v = np.interp(lu, np.log(T['u']), T['t'])
    hi = U[p] > T['u'][-1]
    v[hi] = U[p][hi] * T['t'][-1] / T['u'][-1]
    out[p] = v
    return out


def kern(s1, w, s2):
    return ([s1], [1.0]) if w == 0 else ([s1, s2], [1 - w, w])


lg = lambda a: np.log(a.ravel()[M] + FLOOR)
target = lg(rhat[2013])
grid = [(s1, w, s2) for s1, (w, s2) in itertools.product((0, 0.5, 1, 1.5, 2, 2.5, 3),
                                                         ((0, 0), (0.1, 5), (0.2, 5), (0.1, 10), (0.2, 10), (0.3, 10)))]
scores = {}
for s1, w, s2 in grid:
    U = blur(vstar[2013], *kern(s1, w, s2))
    T = fit_T(U, rhat[2013])
    scores[(s1, w, s2)] = float(np.mean((lg(apply_T(T, U)) - target) ** 2))
best = min(scores, key=scores.get)
s1, w, s2 = best
K = kern(*best)
print('kernel grid, best 6 (mse of ln(x + 0.05)):', [(k, round(v, 5)) for k, v in sorted(scores.items(), key=lambda kv: kv[1])[:6]])
print('no blur, best mix:', round(min(v for k, v in scores.items() if k[0] == 0 and k[1] == 0), 5))
U13 = blur(vstar[2013], *K)
T = fit_T(U13, rhat[2013])

# ---- out of sample: 2012 -------------------------------------------------------------------------
def unit_cmp(pred, obs):
    sp, so = Z.sum(pred), Z.sum(obs)
    ok = (sp > 0) & (so > 0)
    x, y = np.log(sp[ok]), np.log(so[ok])
    r2 = 1 - ((y - x) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    e = x - y
    return dict(r2_identity=float(r2), slope=float(np.polyfit(x, y, 1)[0]), n=int(ok.sum()),
                median_abs_err=float(np.median(np.abs(e))),
                fifth_median_err={int(q): float(np.median(e[Q[ok] == q])) for q in range(1, 6)},
                national_rel=float(sp.sum() / so.sum() - 1))


A12 = apply_T(T, blur(vstar[2012], *K))
oos = unit_cmp(A12, rhat[2012])
ins = unit_cmp(apply_T(T, U13), rhat[2013])
bars = dict(OP1=oos['r2_identity'] >= 0.80, OP2=0.8 <= oos['slope'] <= 1.2,
            OP3=all(abs(v) <= 0.15 for v in oos['fifth_median_err'].values()))
print(f"in sample 2013: R2 {ins['r2_identity']:.3f}, slope {ins['slope']:.3f}, fifths {ins['fifth_median_err']}")
print(f"out of sample 2012: R2 {oos['r2_identity']:.3f}, slope {oos['slope']:.3f}, national {100 * oos['national_rel']:+.2f} %, "
      f"fifths { {q: round(v, 3) for q, v in oos['fifth_median_err'].items()} }; bars {bars}")

# ---- A for the VIIRS era ---------------------------------------------------------------------------
tot = {}
for y in VIIRS:
    a = apply_T(T, blur(vstar[y], *K))
    a[~M.reshape(a.shape)] = a[~M.reshape(a.shape)]            # outside Bolivia kept (context only)
    write_cog(WORK / 'a' / f'a_{y}.tif', a, dict(
        year=y, units='nW/cm2/sr, reconstruction scale (expected value)',
        method=f'H(V*) = T(K * V*), K = Gaussian mixture sigma1 {s1} px, w {w}, sigma2 {s2} px; T fitted on 2013'))
    tot[y] = dict(A=float(Z.sum(a).sum()), Vstar=float(Z.sum(vstar[y]).sum()))
tcurve = [dict(u=float(u), t=float(t), n=int(n)) for u, t, n in zip(T['u'], T['t'], T['n'])]
record('s4_operator', dict(kernel=dict(sigma1_px=s1, w=w, sigma2_px=s2, sigma1_km=s1 * 0.464, sigma2_km=s2 * 0.464),
                           grid_mse={f'{k[0]}|{k[1]}|{k[2]}': v for k, v in scores.items()},
                           T=dict(t0=T['t0'], curve=tcurve), in_sample_2013=ins, out_of_sample_2012=oos, bars=bars,
                           passed=all(bars.values()), national_totals=tot),
       inputs=[WORK / 'vstar' / f'vstar_{y}.tif' for y in VIIRS] + [WORK / 'emulated' / f'recon_hat_{y}.tif' for y in (2012, 2013)])
print(f"T(0) = {T['t0']:.4f}; national A/V*: { {y: round(v['A'] / v['Vstar'], 3) for y, v in tot.items()} }")
