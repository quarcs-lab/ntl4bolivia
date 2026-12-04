"""The reharmonized pixel rasters: datasets/<id>/rasters/<stem>_<year>.tif, float64 COGs (owner,
checkpoint 2), one per dataset and year, on the source's own grid. The recipe is the one Earth Engine
uses (ee/reharmonized_ee.py), with the same doubles: the per-unit factors are read from the panel
(link_ln, adj_2017) and painted on the unit labels as Earth Engine counts membership
(datasets/_shared/rasters/units_ee_<grid>.tif). Pixels outside every unit are NaN (nodata).

    viirs-like   1992-2011  V_t x L_i;  2012-2016  V*_t = V_t, 0 below F;  2017-2024  max(V_t - c0, 0), 0 below F
    dmsp-like    1992-2013  D*_t x L_i (D*_2009 repaired);  2014-2016  X_t;  2017-2024  X_t x adj_i,t

Check: each raster, reduced by the local twin with the dataset's own reducer, gives the panel's value
(|raster - panel| <= 1e-9 x max(1, |panel|)). Writes results/rasters.json (sizes and the check).

    uv run --project .. python rasters.py [--check-only]
"""
import json
import sys

import numpy as np
import pandas as pd
import rasterio

from common import Stat, load, record, src
from dmsp_like import repair

sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from registry import DS, SHARED  # noqa: E402

STEP = 2017
TOL = 1e-9


def labels(key):
    with rasterio.open(SHARED / 'rasters' / f'units_ee_{key}.tif') as r:
        return r.read(1).astype(np.int64), r.profile


def image(d, year, P, gids, lab, c0, F):
    py = P[P.year == year].set_index('geo_id').reindex(gids)
    paint = lambda v: np.concatenate([[np.nan], np.asarray(v, float)])[lab]
    s = d.series.key
    x = src(s, year)
    if s == 'viirs-like':
        if year <= 2011:
            out = x * paint(np.exp(py.link_ln.to_numpy()))
        else:
            if year >= STEP:
                x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
            out = np.where(x < F, 0.0, x)
    else:
        if year == 2009:
            x = repair(x, src(s, 2008), src(s, 2010))[0]
        if year <= 2013:
            out = x * paint(np.exp(py.link_ln.to_numpy()))
        elif year >= STEP:
            out = x * paint(py.adj_2017.to_numpy())
        else:
            out = x.astype(float)
    return np.where(lab > 0, out, np.nan)


def main():
    check_only = '--check-only' in sys.argv
    c0, F = load('viirs_like')['c0'], load('viirs_like')['floor']
    gids = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str}).geo_id.tolist()
    report = {}
    for d in (x for x in DS.values() if x.kind == 'reharmonized'):
        lab, prof = labels(d.series.grid)
        P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
        op = Stat(d.series.key, d.weight)
        out = d.folder / 'rasters'
        out.mkdir(parents=True, exist_ok=True)
        worst, size = 0.0, 0
        for y in range(1992, 2025):
            path = out / f'{d.stem}_{y}.tif'
            if not check_only:
                img = image(d, y, P, gids, lab, c0, F)
                p = dict(prof, driver='COG', dtype='float64', nodata=np.nan, compress='DEFLATE', predictor=3,
                         blocksize=512, overviews='NONE')
                with rasterio.open(path, 'w', **p) as dst:
                    dst.write(img, 1)
                    dst.update_tags(dataset=d.id, version=d.version, year=str(y), unit=d.series.unit,
                                    meaning=f'{d.title}: the pixel values whose unit {"plain mean over land" if d.weight == "mean" else "population-weighted mean"} is the panel value {d.measure}',
                                    outside='NaN: the pixel is in no unit')
            with rasterio.open(path) as r:
                a = r.read(1)
            v = op(np.nan_to_num(a, nan=0.0), y)
            pv = P[P.year == y].set_index('geo_id').reindex(gids)[d.measure].to_numpy()
            ok = np.isfinite(pv)
            worst = max(worst, float(np.max(np.abs(v[ok] - pv[ok]) / np.maximum(np.abs(pv[ok]), 1.0))))
            size += path.stat().st_size
        report[d.id] = dict(files=33, megabytes=round(size / 1e6, 2), max_rel_diff_vs_panel=worst, equal=worst <= TOL)
        print(d.id, report[d.id], flush=True)
    report['all_equal'] = all(v['equal'] for k, v in report.items() if isinstance(v, dict))
    report['total_megabytes'] = round(sum(v['megabytes'] for v in report.values() if isinstance(v, dict)), 2)
    record('rasters', report)
    print('ALL EQUAL' if report['all_equal'] else 'NOT EQUAL', report['total_megabytes'], 'MB')


if __name__ == '__main__':
    main()
