"""Earth Engine's pixel membership, as the local twin uses it: the exact label raster plus the
exceptions read from Earth Engine (pipelines/ee/membership.py). Every local aggregate is a sum over
(unit, pixel) pairs from `pairs()`, so a pixel Earth Engine counts in two units counts in both."""
from functools import lru_cache

import numpy as np
import pandas as pd
import rasterio

from grid import GRIDS, REPO

SHARED = REPO / 'datasets' / '_shared'


@lru_cache(maxsize=2)
def pairs(series):
    """(unit index 0..342, flat box pixel index) arrays, Earth Engine's membership."""
    g = GRIDS[series]
    with rasterio.open(SHARED / 'rasters' / f'units_{g.key}.tif') as r:
        lab = r.read(1).astype(np.int64)
    flat = np.flatnonzero(lab)
    unit = lab.ravel()[flat] - 1
    X = pd.read_csv(SHARED / 'membership' / f'ee_exceptions_{g.key}.csv')
    if len(X):
        ids = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str}).geo_id if (SHARED / 'units.csv').exists() else None
        from units import units
        idx = {gid: i for i, gid in enumerate(units().geo_id)}
        k = X.row.to_numpy() * g.width + X.col.to_numpy()
        u = X.geo_id.map(idx).to_numpy()
        drop = X.change.to_numpy() < 0
        key = unit * (g.width * g.height) + flat
        dkey = u[drop] * (g.width * g.height) + k[drop]
        keep = ~np.isin(key, dkey)
        unit = np.concatenate([unit[keep], u[~drop]])
        flat = np.concatenate([flat[keep], k[~drop]])
    o = np.lexsort((flat, unit))
    return unit[o], flat[o]


def fingerprint(series):
    g = GRIDS[series]
    u, f = pairs(series)
    r, c = np.divmod(f, g.width)
    out = np.zeros((343, 5))
    for j, v in enumerate((np.ones(len(u)), c, r, c.astype(float) ** 2, r.astype(float) ** 2)):
        out[:, j] = np.bincount(u, weights=v, minlength=343)
    return out
