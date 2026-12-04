"""P5: how much of Bolivia's units does JRC leave unobserved each year, and how often does the water
mask rest on the carry rule (a pixel unobserved in a year keeps its class of the last observed year)?

Reads the observed share of each light pixel by year (ee/aux_rasters.py -> pipelines/work/waterobs_*.tif)
and the unit labels. Output: ee/probes/results/p5_jrc_nodata.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib')]
from grid import GRIDS, PIPE, REPO  # noqa: E402

out = {}
for series, g in GRIDS.items():
    p = PIPE / 'work' / f'waterobs_{g.key}.tif'
    if not p.exists():
        continue
    with rasterio.open(REPO / 'datasets' / '_shared' / 'rasters' / f'units_{g.key}.tif') as r:
        inside = r.read(1) > 0
    with rasterio.open(REPO / 'datasets' / '_shared' / 'rasters' / f'water_{g.key}.tif') as r:
        water = r.read()
    with rasterio.open(p) as r:
        o = r.read()
        names = list(r.descriptions)
    n = int(inside.sum())
    yrs = {}
    for i, b in enumerate(names):
        y = int(b[1:])
        x = o[i][inside]
        yrs[y] = {'unobserved_share': float((x == 0).mean()), 'partly_observed_share': float(((x > 0) & (x < 1)).mean())}
    # water pixels inside units, by year
    wy = {1992 + i: int(water[i][inside].sum()) for i in range(water.shape[0])}
    out[g.key] = {'pixels_in_units': n, 'jrc_by_year': yrs, 'water_pixels_in_units': wy,
                  'max_unobserved_share_1992_2021': max(v['unobserved_share'] for y, v in yrs.items() if y >= 1992)}
    print(g.key, 'max unobserved share 1992-2021:', round(out[g.key]['max_unobserved_share_1992_2021'], 4),
          'water px in units 1992/2013/2016/2021:', wy[1992], wy[2013], wy[2016], wy[2021])
if out:
    (HERE / 'results' / 'p5_jrc_nodata.json').write_text(json.dumps(out, indent=1))
else:
    print('no observed-share rasters in pipelines/work (ee/aux_rasters.py): results/p5_jrc_nodata.json kept as it is')
