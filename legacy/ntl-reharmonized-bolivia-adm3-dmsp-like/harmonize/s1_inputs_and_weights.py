"""Step 1: verify the inputs, build the zonal weights, and reproduce the published DMSP-like panel.

1. Every input is checked against the SHA-256 its source publishes (rasters/SHA256SUMS and the
   DMSP-like package's SHA256SUMS). Any mismatch stops the pipeline.
2. Zonal weights: each 30" light pixel is split into 10 x 10 cells of 3" (about 93 m, WorldPop's
   grid, which the published panel sums on; the 30" grid nests it exactly), and each cell goes to
   the unit containing its centre. f[i, p] = (cells of pixel p in unit i) / 100.
   A unit's total light is sum_p f[i, p] x[p].
3. Population weights for the population-weighted mean: each populated WorldPop 2024 cell (3",
   R2025A constrained 100 m, the published panel's weights) goes to the unit containing its centre
   and reads the 30" light pixel containing its centre (the 3" grid nests the 30" grid exactly).
4. Reproduction check: the weights applied to the source rasters must reproduce the published
   panel's ntl_sum (every year), n_px_lit_w (DN > 0), n_px_valid_w and ntl_pw_mean, so that the
   reharmonized panel and the published one aggregate alike.

Outputs: work/zonal_weights_30s.npz, work/pw_weights_30s.npz, work/s1_reproduction.csv;
outputs/validation/s1_inputs_and_weights.json.
"""
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from affine import Affine
from rasterio.features import rasterize

from common import (ASSETS, BOUNDARIES, CENSUS, PANEL_CSV, PANEL_DIR, PW, RASTERS, SUB, VIIRS_PANEL_CSV, WORK, WORLDPOP,
                    YEARS, Zonal, build_pw, dmsp_path, panel, profile, read, record, sha256, viirs_path)

WORLDPOP_SHA256 = '1c681661e0a41fc1e92e4d96d9a9c36db4307c900061c4fb47f1268cfec37d82'   # as downloaded, 28,811,649 bytes


def sums(path):
    return {ln.split()[1]: ln.split()[0] for ln in path.read_text().splitlines() if ln.strip()}


want = sums(RASTERS / 'SHA256SUMS')
want_pkg = sums(PANEL_DIR / 'SHA256SUMS')
want_v = sums(VIIRS_PANEL_CSV.parent / 'SHA256SUMS')
inputs = [dmsp_path(y) for y in YEARS] + [viirs_path(y) for y in YEARS]
bad = [str(p) for p in inputs if sha256(p) != want[str(p.relative_to(RASTERS))]]
inputs_pkg = [PANEL_CSV, BOUNDARIES, CENSUS, ASSETS]
bad += [str(p) for p in inputs_pkg if sha256(p) != want_pkg[p.name]]
bad += [str(VIIRS_PANEL_CSV)] if sha256(VIIRS_PANEL_CSV) != want_v[VIIRS_PANEL_CSV.name] else []
bad += [str(WORLDPOP)] if sha256(WORLDPOP) != WORLDPOP_SHA256 else []
if bad:
    sys.exit(f'checksum mismatch: {bad}')
print(f'inputs: {len(inputs) + len(inputs_pkg) + 2} files match their published SHA-256')

# ---- weights -------------------------------------------------------------------------------------
prof = profile()
T, H, W = prof['transform'], prof['height'], prof['width']
units = gpd.read_file(BOUNDARIES)
units = units.set_crs(4326) if units.crs is None else units.to_crs(4326)
units = units.sort_values('geo_id').reset_index(drop=True)
n = len(units)
Tsub = T * Affine.scale(1 / SUB)
uid_l, pix_l, cnt_l = [], [], []
STRIP = 100                                                 # 30" rows per strip
for r0 in range(0, H, STRIP):
    r1 = min(H, r0 + STRIP)
    Ts = Tsub * Affine.translation(0, r0 * SUB)
    lab = rasterize(((g, i + 1) for i, g in enumerate(units.geometry)), out_shape=((r1 - r0) * SUB, W * SUB),
                    transform=Ts, fill=0, dtype='uint16', all_touched=False)
    rows = np.repeat(np.arange(r0, r1), SUB)[:, None]
    cols = np.repeat(np.arange(W), SUB)[None, :]
    key = (rows * W + cols).astype('int64') * (n + 1) + lab
    key = key[lab > 0]
    k, c = np.unique(key, return_counts=True)
    pix_l.append((k // (n + 1)).astype('int32')); uid_l.append((k % (n + 1) - 1).astype('int16')); cnt_l.append(c)
uid, pix, cnt = np.concatenate(uid_l), np.concatenate(pix_l), np.concatenate(cnt_l)
frac = (cnt / SUB ** 2).astype('float32')
WORK.mkdir(parents=True, exist_ok=True)
np.savez_compressed(WORK / 'zonal_weights_30s.npz', uid=uid, pix=pix, frac=frac, npix=np.int64(H * W),
                    geo_id=units.geo_id.to_numpy().astype('U'))
Z = Zonal()
print(f'weights: {len(pix):,} unit-pixel pairs; {np.unique(pix).size:,} pixels; '
      f'{(np.bincount(pix, weights=frac) > 1 + 1e-6).sum()} pixels over-assigned')

build_pw(prof, units, WORK / 'pw_weights_30s.npz')
P = PW()
assert np.isin(P.pix, Z.pix).all(), 'a populated cell reads a pixel outside the zonal mask'
print(f'population weights: {len(P.pix):,} unit-pixel pairs; population {P.pop.sum():,.2f}')

# ---- reproduce the published panel ---------------------------------------------------------------
pan = panel().set_index(['geo_id', 'year']).sort_index()
rows = []
for y in YEARS:
    x = read(dmsp_path(y))
    p = pan.xs(y, level='year').reindex(Z.geo_id)
    rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, year=y, ntl_sum=Z.sum(np.where(x > 0, x, 0)), ntl_sum_panel=p.ntl_sum.values,
                                  n_px_lit_w=Z.count(x > 0), n_px_lit_w_panel=p.n_px_lit_w.values,
                                  n_px_valid_w=Z.count(np.ones_like(x, bool)), n_px_valid_w_panel=p.n_px_valid_w.values,
                                  ntl_pw_mean=P.mean(x), ntl_pw_mean_panel=p.ntl_pw_mean.values, pop_2024_panel=p.pop_2024.values)))
rep = pd.concat(rows)
rep.to_csv(WORK / 's1_reproduction.csv', index=False)


def gaps(a, b):
    m = b > 0
    rel = (a[m] - b[m]) / b[m]
    return dict(median_abs_rel=float(np.median(np.abs(rel))), p95_abs_rel=float(np.percentile(np.abs(rel), 95)),
                max_abs_rel=float(np.max(np.abs(rel))), n=int(m.sum()))


by_year = {int(y): dict(national_rel_gap=float(g.ntl_sum.sum() / g.ntl_sum_panel.sum() - 1), unit=gaps(g.ntl_sum.values, g.ntl_sum_panel.values))
           for y, g in rep.groupby('year')}
zero_agree = float(((rep.ntl_sum == 0) == (rep.ntl_sum_panel == 0)).mean())
big = rep[rep.ntl_sum_panel > 10]
res = dict(n_units=n, n_pairs=int(len(pix)), n_pixels=int(np.unique(pix).size), inputs_checked=len(inputs) + len(inputs_pkg) + 2,
           ntl_sum_by_year=by_year,
           ntl_sum_all=dict(national_rel_gap_max_abs=max(abs(v['national_rel_gap']) for v in by_year.values()),
                            unit=gaps(rep.ntl_sum.values, rep.ntl_sum_panel.values),
                            unit_above_10=gaps(big.ntl_sum.values, big.ntl_sum_panel.values),
                            zero_status_agreement=zero_agree),
           n_px_lit_w_all=gaps(rep.n_px_lit_w.values, rep.n_px_lit_w_panel.values),
           ntl_pw_mean_all=dict(unit=gaps(rep.ntl_pw_mean.values, rep.ntl_pw_mean_panel.values),
                                zero_status_agreement=float(((rep.ntl_pw_mean == 0) == (rep.ntl_pw_mean_panel == 0)).mean())),
           population=dict(total=float(P.pop.sum()), total_panel=float(rep[rep.year == 2013].pop_2024_panel.sum()),
                           unit=gaps(P.pop, rep[rep.year == 2013].pop_2024_panel.values)),
           n_px_valid_w=gaps(rep[rep.year == 2013].n_px_valid_w.values, rep[rep.year == 2013].n_px_valid_w_panel.values))
record('s1_inputs_and_weights', res, inputs=inputs + inputs_pkg + [VIIRS_PANEL_CSV, WORLDPOP])
a = res['ntl_sum_all']
print(f"ntl_sum vs panel: national gap at most {100 * a['national_rel_gap_max_abs']:.3f} %; unit-years median "
      f"{100 * a['unit']['median_abs_rel']:.2f} %, p95 {100 * a['unit']['p95_abs_rel']:.2f} % (n {a['unit']['n']:,}); "
      f"above 10 DN x px: median {100 * a['unit_above_10']['median_abs_rel']:.2f} %, p95 {100 * a['unit_above_10']['p95_abs_rel']:.2f} %; "
      f"zero/non-zero agreement {100 * zero_agree:.2f} %")
print(f"ntl_pw_mean vs panel: unit-years median {100 * res['ntl_pw_mean_all']['unit']['median_abs_rel']:.2f} %, p95 {100 * res['ntl_pw_mean_all']['unit']['p95_abs_rel']:.2f} %; population {res['population']['total']:,.0f} vs {res['population']['total_panel']:,.0f}")
for k in ('n_px_lit_w_all', 'n_px_valid_w'):
    print(f"{k}: median {100 * res[k]['median_abs_rel']:.2f} %, p95 {100 * res[k]['p95_abs_rel']:.2f} %")
