"""Exploration x1 (before the pre-registration; DECISIONS M04): three treatments of the derived era's
January 2017 change, compared on total light's 2016->2017 fifth changes and the step statistic kappa.

  none     the published derived values
  vstar    X * X_g(V*_t) / X_g(V_t) for every derived year: the reharmonized VIIRS-like product's
           corrected input (offset removed and its common 0.18 nW floor), carried through g
  offset   X * X_g(V_t - c0) / X_g(V_t) for t >= 2017 only (adopted)

g is the emulator trained on 2014 (step 3's application model). Needs step 1, and V* from
../ntl-reharmonized-bolivia-adm3-viirs-like/outputs/rasters/.
Output: outputs/validation/explore_x1_step2017_options.json
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import (C0, REPO, Zonal, dmsp_path, features, fifths, on_dmsp_grid, read, record, viirs_path)  # noqa: E402

VSTAR = REPO / 'ntl-reharmonized-bolivia-adm3-viirs-like' / 'outputs' / 'rasters'
Z = Zonal(); M = Z.mask; Q = fifths(Z.geo_id); shape = read(dmsp_path(2013)).shape
FULL = list(range(2014, 2025))
g = ExtraTreesRegressor(n_estimators=60, min_samples_leaf=5, max_features=0.6, random_state=1, n_jobs=-1).fit(
    features(on_dmsp_grid(viirs_path(2014)), M), read(dmsp_path(2014)).ravel()[M])


def unit(v):
    out = np.zeros(M.size); out[M] = g.predict(features(v, M))
    return Z.sum(out.reshape(shape))


Sd = pd.DataFrame({y: Z.sum(read(dmsp_path(y))) for y in FULL}, index=Z.geo_id)
SV = pd.DataFrame({y: unit(on_dmsp_grid(viirs_path(y))) for y in FULL}, index=Z.geo_id)
SVS = pd.DataFrame({y: unit(on_dmsp_grid(VSTAR / f'ntl_viirslike_vstar_bolivia_{y}.tif')) for y in FULL}, index=Z.geo_id)
SVO = pd.DataFrame({y: (unit(on_dmsp_grid(viirs_path(y), offset=C0)) if y >= 2017 else SV[y]) for y in FULL}, index=Z.geo_id)
fac = lambda num: (num / SV.where(SV > 0)).fillna(1.0)
series = {'none': Sd, 'vstar': Sd * fac(SVS), 'offset': Sd * fac(SVO)}


def coefs(Ys, years, breaks):
    t = np.array(years, float)
    X = np.stack([np.ones_like(t), t - t.mean()] + [(t >= b).astype(float) for b in breaks], axis=1)
    return (Ys @ np.linalg.pinv(X).T)[:, 2:]


out = {}
for name, S in series.items():
    ok = (S > 0).all(axis=1).values; L = np.log(S.where(S > 0)).values
    k = np.full(Z.n, np.nan); k[ok] = coefs(L[ok], FULL, [2017])[:, 0]
    pk = np.full((Z.n, 3), np.nan); pk[ok] = coefs(L[ok], FULL, [2015, 2017, 2020])
    kq = {q: float(np.nanmedian(k[(Q == q) & ok])) for q in range(1, 6) if ((Q == q) & ok).sum() >= 10}
    band = max(max(abs(np.nanmedian(pk[(Q == q) & ok, 0])), abs(np.nanmedian(pk[(Q == q) & ok, 2]))) for q in kq)
    Lg = np.log(S.where(S > 0))
    v1 = {}
    for q in kq:
        ch = {a: float((Lg[a + 1] - Lg[a])[Q == q].median()) for a in range(2014, 2024)}
        typ = [v for a, v in ch.items() if a != 2016]
        v1[q] = dict(change=ch[2016], lo=min(typ), hi=max(typ), passed=bool(min(typ) <= ch[2016] <= max(typ)))
    out[name] = dict(kappa=kq, band=band, identified=any(abs(v) > band for v in kq.values()), v1=v1,
                     national_factor={y: float(S[y].sum() / Sd[y].sum()) for y in FULL},
                     median_factor_by_fifth={y: {int(q): float(v) for q, v in (S[y] / Sd[y].where(Sd[y] > 0)).groupby(Q).median().items()}
                                             for y in (2014, 2016, 2017, 2024)})
    print(name, {q: round(v, 3) for q, v in kq.items()}, 'band', round(band, 3), 'V-1:', {q: (round(v['change'], 2), v['passed']) for q, v in v1.items()})
record('explore_x1_step2017_options', out, inputs=[viirs_path(y) for y in FULL] + [dmsp_path(y) for y in FULL] +
       [VSTAR / f'ntl_viirslike_vstar_bolivia_{y}.tif' for y in FULL])
