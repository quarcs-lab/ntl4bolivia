"""Step 1: verify the inputs, build the zonal weights, and reproduce the published panel.

1. Every input is checked against the SHA-256 its source publishes (rasters/SHA256SUMS and the
   VIIRS-like package's SHA256SUMS). Any mismatch stops the pipeline.
2. Zonal weights: each 15" light pixel is split into 5 x 5 cells of 3" (about 93 m, the grid of
   WorldPop that the published panel uses), and each cell goes to the unit containing its centre.
   f[i, p] = (cells of pixel p in unit i) / 25. A unit's total light is sum_p f[i, p] x[p].
3. Reproduction check: these weights applied to the source rasters must reproduce the published
   panel's ntl_sum (every year), n_px_valid_w and, for the lit threshold, ntl_sum_lit and
   n_px_lit_w. This shows that the reharmonized panel and the published one aggregate alike, so
   their differences come from the reharmonization only.

Outputs: work/zonal_weights_15s.npz; outputs/validation/s1_inputs_and_weights.json.
Usage:   uv run python harmonize/s1_inputs_and_weights.py
"""
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from affine import Affine
from rasterio.features import rasterize

from common import (ASSETS, BOUNDARIES, CENSUS, LIT, PANEL_CSV, PANEL_DIR, RASTERS, SUB, WORK, YEARS,
                    Zonal, dmsp_path, panel, profile, read, record, sha256, viirs_path)

# ---- 1. inputs ---------------------------------------------------------------------------------
def sums(path):
    return {ln.split()[1]: ln.split()[0] for ln in path.read_text().splitlines() if ln.strip()}


want = sums(RASTERS / 'SHA256SUMS')
want_pkg = sums(PANEL_DIR / 'SHA256SUMS')
inputs = [viirs_path(y) for y in YEARS] + [dmsp_path(y) for y in YEARS]
bad = [str(p) for p in inputs if sha256(p) != want[str(p.relative_to(RASTERS))]]
inputs_pkg = [PANEL_CSV, BOUNDARIES, CENSUS, ASSETS]
bad += [str(p) for p in inputs_pkg if sha256(p) != want_pkg[p.name]]
if bad:
    sys.exit(f'checksum mismatch: {bad}')
print(f'inputs: {len(inputs) + len(inputs_pkg)} files match their published SHA-256')

# ---- 2. weights --------------------------------------------------------------------------------
prof = profile()
T, H, W = prof['transform'], prof['height'], prof['width']
units = gpd.read_file(BOUNDARIES)
units = units.set_crs(4326) if units.crs is None else units.to_crs(4326)
units = units.sort_values('geo_id').reset_index(drop=True)
n = len(units)
T5 = T * Affine.scale(1 / SUB)
uid_l, pix_l, cnt_l = [], [], []
STRIP = 200                                                 # 15" rows per strip
for r0 in range(0, H, STRIP):
    r1 = min(H, r0 + STRIP)
    Ts = T5 * Affine.translation(0, r0 * SUB)
    lab = rasterize(((g, i + 1) for i, g in enumerate(units.geometry)), out_shape=((r1 - r0) * SUB, W * SUB),
                    transform=Ts, fill=0, dtype='uint16', all_touched=False)
    rows = np.repeat(np.arange(r0, r1), SUB)[:, None]
    cols = np.repeat(np.arange(W), SUB)[None, :]
    key = (rows * W + cols).astype('int64') * (n + 1) + lab           # pixel x unit
    key = key[lab > 0]
    k, c = np.unique(key, return_counts=True)
    pix_l.append((k // (n + 1)).astype('int32')); uid_l.append((k % (n + 1) - 1).astype('int16')); cnt_l.append(c)
uid, pix, cnt = np.concatenate(uid_l), np.concatenate(pix_l), np.concatenate(cnt_l)
frac = (cnt / SUB ** 2).astype('float32')
WORK.mkdir(parents=True, exist_ok=True)
np.savez_compressed(WORK / 'zonal_weights_15s.npz', uid=uid, pix=pix, frac=frac, npix=np.int64(H * W),
                    geo_id=units.geo_id.to_numpy().astype('U'))
Z = Zonal()
print(f'weights: {len(pix):,} unit-pixel pairs; {np.unique(pix).size:,} pixels; '
      f'{(np.bincount(pix, weights=frac) > 1 + 1e-6).sum()} pixels over-assigned')

# ---- 3. reproduce the published panel ------------------------------------------------------------
pan = panel().set_index(['geo_id', 'year']).sort_index()
rows = []
for y in YEARS:
    x = read(viirs_path(y))
    p = pan.xs(y, level='year').reindex(Z.geo_id)
    s, sl = Z.sum(x), Z.sum(np.where(x > LIT, x, 0))
    rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, year=y, ntl_sum=s, ntl_sum_panel=p.ntl_sum.values,
                                  ntl_sum_lit=sl, ntl_sum_lit_panel=p.ntl_sum_lit.values,
                                  n_px_lit_w=Z.count(x > LIT), n_px_lit_w_panel=p.n_px_lit_w.values,
                                  n_px_valid_w=Z.count(np.ones_like(x, bool)),
                                  n_px_valid_w_panel=p.n_px_valid_w.values)))
rep = pd.concat(rows)
rep.to_csv(WORK / 's1_reproduction.csv', index=False)


def gaps(a, b):
    m = (b > 0)
    rel = (a[m] - b[m]) / b[m]
    return dict(median_abs_rel=float(np.median(np.abs(rel))), p95_abs_rel=float(np.percentile(np.abs(rel), 95)),
                max_abs_rel=float(np.max(np.abs(rel))), n=int(m.sum()))


by_year = {}
for y, g in rep.groupby('year'):
    by_year[int(y)] = dict(national_rel_gap=float(g.ntl_sum.sum() / g.ntl_sum_panel.sum() - 1),
                           unit=gaps(g.ntl_sum.values, g.ntl_sum_panel.values))
res = dict(
    n_units=n, n_pairs=int(len(pix)), n_pixels=int(np.unique(pix).size),
    inputs_checked=len(inputs) + len(inputs_pkg),
    ntl_sum_by_year=by_year,
    ntl_sum_all=dict(national_rel_gap_max_abs=max(abs(v['national_rel_gap']) for v in by_year.values()),
                     unit=gaps(rep.ntl_sum.values, rep.ntl_sum_panel.values)),
    ntl_sum_lit_all=gaps(rep.ntl_sum_lit.values, rep.ntl_sum_lit_panel.values),
    n_px_lit_w_all=gaps(rep.n_px_lit_w.values, rep.n_px_lit_w_panel.values),
    n_px_valid_w=gaps(rep[rep.year == 2013].n_px_valid_w.values, rep[rep.year == 2013].n_px_valid_w_panel.values),
)
record('s1_inputs_and_weights', res, inputs=inputs + inputs_pkg)
a = res['ntl_sum_all']
print(f"ntl_sum vs panel: national gap at most {100 * a['national_rel_gap_max_abs']:.3f} %; unit-years median "
      f"{100 * a['unit']['median_abs_rel']:.2f} %, p95 {100 * a['unit']['p95_abs_rel']:.2f} % (n {a['unit']['n']:,})")
for k in ('ntl_sum_lit_all', 'n_px_lit_w_all', 'n_px_valid_w'):
    print(f"{k}: median {100 * res[k]['median_abs_rel']:.2f} %, p95 {100 * res[k]['p95_abs_rel']:.2f} %")
