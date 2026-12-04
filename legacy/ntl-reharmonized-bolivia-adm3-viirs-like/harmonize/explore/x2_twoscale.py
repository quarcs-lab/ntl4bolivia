"""Exploration x2 (cited in PREREGISTRATION Amendment 2 and DECISIONS H08): a two-scale operator.

Can the reconstruction's allocation among municipalities be predicted from VIIRS if the map T
conditions on neighbourhood brightness as well as local brightness? T2 is a two-way binned mean of
the emulated 2013 reconstruction given U1 = K * V* (the step-4 kernel) and U2 = G(sigma_w) * V*
(sigma_w = 4..32 px, 1.9-15 km); empty cells fall back to the one-way mean. Reported: pixel mse of
ln(x + 0.05), and the median municipal log error by brightness fifth, in sample (2013) and out of
sample (2012). Run after step 4:  uv run python harmonize/explore/x2_twoscale.py
-> outputs/validation/explore_x2_twoscale.json
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

from common import WORK, Zonal, blur, fifths, load, panel, read, record  # noqa: E402

Z = Zonal(); M = Z.mask; pan = panel(); Q = fifths(pan, Z.geo_id)
v13, v12 = read(WORK / 'vstar' / 'vstar_2013.tif'), read(WORK / 'vstar' / 'vstar_2012.tif')
r13, r12 = read(WORK / 'emulated' / 'recon_hat_2013.tif'), read(WORK / 'emulated' / 'recon_hat_2012.tif')
k = load('s4_operator')['kernel']
K = ([k['sigma1_px'], k['sigma2_px']], [1 - k['w'], k['w']]) if k['w'] else ([k['sigma1_px']], [1.0])


def t2fit(U1, U2, R, n1=40, n2=20):
    u1, u2, r = U1.ravel()[M], U2.ravel()[M], R.ravel()[M]
    e1 = np.unique(np.quantile(u1[u1 > 0], np.linspace(0, 1, n1 + 1)[1:-1]))
    e2 = np.unique(np.quantile(u2[u2 > 0], np.linspace(0, 1, n2 + 1)[1:-1]))
    b1 = np.where(u1 > 0, 1 + np.searchsorted(e1, u1), 0); b2 = np.where(u2 > 0, 1 + np.searchsorted(e2, u2), 0)
    w = e2.size + 2; nk = (e1.size + 2) * w; key = b1 * w + b2
    n = np.bincount(key, minlength=nk); s = np.bincount(key, weights=r, minlength=nk)
    return dict(e1=e1, e2=e2, tab=np.where(n > 0, s / np.maximum(n, 1), np.nan), n=n, w=w)


def t2apply(T, U1, U2):
    b1 = np.where(U1 > 0, 1 + np.searchsorted(T['e1'], U1), 0); b2 = np.where(U2 > 0, 1 + np.searchsorted(T['e2'], U2), 0)
    v = T['tab'][b1 * T['w'] + b2]
    w = T['w']
    m1 = np.array([np.nansum(T['tab'][i * w:(i + 1) * w] * T['n'][i * w:(i + 1) * w]) / max(T['n'][i * w:(i + 1) * w].sum(), 1)
                   for i in range(T['e1'].size + 2)])
    return np.where(np.isnan(v), m1[b1], v)


def by_fifth(pred, obs):
    sp, so = Z.sum(pred), Z.sum(obs); ok = (sp > 0) & (so > 0); e = np.log(sp[ok]) - np.log(so[ok])
    return {q: float(np.median(e[Q[ok] == q])) for q in range(1, 6)}, float(np.median(np.abs(e)))


lg = lambda a: np.log(a.ravel()[M] + 0.05)
U1_13, U1_12 = blur(v13, *K), blur(v12, *K)
out = {}
for sw in (4, 8, 16, 32):
    U2_13, U2_12 = blur(v13, [sw], [1.0]), blur(v12, [sw], [1.0])
    T = t2fit(U1_13, U2_13, r13)
    a13, a12 = t2apply(T, U1_13, U2_13), t2apply(T, U1_12, U2_12)
    ins, ins_mae = by_fifth(a13, r13); oos, oos_mae = by_fifth(a12, r12)
    out[sw] = dict(sigma_w_km=sw * 0.464, pixel_mse=float(np.mean((lg(a13) - lg(r13)) ** 2)), in_sample_2013_fifths=ins,
                   in_sample_median_abs=ins_mae, out_of_sample_2012_fifths=oos, out_of_sample_median_abs=oos_mae)
    print(f"sigma_w {sw} px: mse {out[sw]['pixel_mse']:.5f}; 2013 fifths { {q: round(v, 2) for q, v in ins.items()} }; 2012 fifths { {q: round(v, 2) for q, v in oos.items()} }")
record('explore_x2_twoscale', dict(kernel=k, results=out),
       inputs=[WORK / 'vstar' / 'vstar_2013.tif', WORK / 'vstar' / 'vstar_2012.tif', WORK / 'emulated' / 'recon_hat_2013.tif', WORK / 'emulated' / 'recon_hat_2012.tif'])
