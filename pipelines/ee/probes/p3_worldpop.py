"""P3: is Earth Engine's WorldPop R2025A 2024 (BOL) the same raster as the committed file?

Fingerprint on WorldPop's own grid, over the whole raster: count of valid cells, sum, sum of squares,
and the population-weighted sums of column and row. Output: ee/probes/results/p3_worldpop.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib'), str(HERE.parent)]
from auth import WORLDPOP, init  # noqa: E402
from grid import PIPE  # noqa: E402

ee = init()
TIF = PIPE / 'inputs' / 'worldpop' / 'bol_pop_2024_CN_100m_R2025A_v1.tif'

with rasterio.open(TIF) as r:
    x = r.read(1, masked=True)
    t = r.transform
    H, W = r.height, r.width
v = x.filled(0).astype(np.float64)
m = ~np.ma.getmaskarray(x)
rr, cc = np.indices(v.shape)
local = {'n': int(m.sum()), 's': float(v.sum()), 's2': float((v ** 2).sum()), 'sc': float((v * cc).sum()), 'sr': float((v * rr).sum())}

wp = (ee.ImageCollection(WORLDPOP).filter(ee.Filter.eq('country', 'BOL'))
      .filter(ee.Filter.calendarRange(2024, 2024, 'year')).first().select('population').toDouble())
ll = ee.Image.pixelLonLat()
c = ll.select('longitude').subtract(t.c).divide(t.a).floor()
r_ = ll.select('latitude').subtract(t.f).divide(t.e).floor()
img = ee.Image.cat([wp.mask().rename('n'), wp.rename('s'), wp.pow(2).rename('s2'), wp.multiply(c).rename('sc'), wp.multiply(r_).rename('sr')])
img = img.updateMask(wp.mask())
box = ee.Geometry.Rectangle([t.c, t.f + H * t.e, t.c + W * t.a, t.f], 'EPSG:4326', False)
e = img.reduceRegion(ee.Reducer.sum().unweighted(), box, crs='EPSG:4326', crsTransform=[t.a, 0, t.c, 0, t.e, t.f], maxPixels=1e10).getInfo()
res = {'local': local, 'ee': e, 'rel_diff': {k: abs(e[k] - local[k]) / max(abs(local[k]), 1) for k in local}}
res['identical'] = all(v < 1e-9 for v in res['rel_diff'].values())
(HERE / 'results' / 'p3_worldpop.json').write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
