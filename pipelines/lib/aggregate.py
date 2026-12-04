"""Local twin of the Earth Engine reductions (pipelines/ee/originals.py), and the reducers every later
step uses (reharmonization, evaluation, site).

All aggregates run over Earth Engine's own pixel membership (lib/members.py) and read the same bytes
Earth Engine reads: the source COGs in rasters/ (fetched from the same assets) and the auxiliary
rasters in datasets/_shared/rasters/ (downloaded from the assets Earth Engine reduces with).

    Mean(series, year).of(x)   -> per-unit mean, sum and count of x over the unit's land in `year`
    PW(series).of(x)           -> per-unit sum(p x) / sum(p), p = people per light pixel (2024)
"""
from functools import lru_cache

import numpy as np
import rasterio

from grid import GRIDS, REPO, source_cog
from members import pairs

SHARED = REPO / 'datasets' / '_shared' / 'rasters'
SALT_SHARE = 0.5      # a light pixel is salt flat if at least half of it is (ee/probes/p4_salt.py)
N = 343


@lru_cache(maxsize=None)
def _band(path, band):
    with rasterio.open(path) as r:
        return r.read(band)


def source(series, year):
    return _band(source_cog(series, year), 1).astype(np.float64)


def water(series, year):
    g = GRIDS[series]
    return _band(SHARED / f'water_{g.key}.tif', year - 1991).astype(bool)


@lru_cache(maxsize=2)
def salt(series):
    g = GRIDS[series]
    return _band(SHARED / f'salt_{g.key}.tif', 1) >= SALT_SHARE


def land(series, year):
    return ~water(series, year) & ~salt(series)


@lru_cache(maxsize=32)
def pop(series, year=2024):
    g = GRIDS[series]
    if year == 2024:
        return _band(SHARED / f'pop2024_{g.key}.tif', 1).astype(np.float64)
    return _band(REPO / 'pipelines' / 'work' / f'poptv_{g.key}.tif', year - 2014).astype(np.float64)   # verification only


def _sum(u, w):
    return np.bincount(u, weights=w, minlength=N)


class Mean:
    """Unweighted mean over the unit's land pixels in `year` (land = not water, not salt)."""

    def __init__(self, series, year, mask=True):
        self.u, self.f = pairs(series)
        self.keep = land(series, year).ravel()[self.f] if mask else np.ones(len(self.f), bool)
        self.n = _sum(self.u[self.keep], None)

    def of(self, x, where=None):
        """(mean, sum, count) per unit; `where` restricts to pixels where the boolean raster is True."""
        k = self.keep if where is None else self.keep & where.ravel()[self.f]
        v = x.ravel()[self.f[k]]
        s, n = _sum(self.u[k], v), _sum(self.u[k], None)
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(n > 0, s / n, np.nan), s, n


class PW:
    """Population-weighted mean over all member pixels, weights = people per light pixel."""

    def __init__(self, series, year=2024):
        self.u, self.f = pairs(series)
        self.p = pop(series, year).ravel()[self.f]
        self.P = _sum(self.u, self.p)

    def of(self, x):
        s = _sum(self.u, self.p * x.ravel()[self.f])
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(self.P > 0, s / self.P, np.nan)
