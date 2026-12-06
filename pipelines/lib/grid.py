"""The light grids, pinned to the Earth Engine assets' own transforms.

Both series are on EPSG:4326 grids whose transforms are stored, in Earth Engine and in the source
COGs of `rasters/`, with rounded scales (0.0041666667, 0.0083333333). Every computation here uses
those exact numbers, never 1/240 or 1/120, so that a pixel index means the same pixel locally and
in Earth Engine.

A BOX is the Bolivia crop of `rasters/`: its origin is a whole number of pixels from the asset's
origin (checked in `check()`), so box pixel (r, c) is asset pixel (r + R0, c + C0).
"""
from dataclasses import dataclass
from pathlib import Path

from affine import Affine

REPO = Path(__file__).resolve().parents[2]
PIPE = REPO / 'pipelines'
RASTERS = REPO / 'rasters'


@dataclass(frozen=True)
class Grid:
    key: str            # '15s' or '30s'
    series: str         # 'viirs-like' or 'dmsp-like'
    a: float            # pixel width (degrees, as stored)
    x0: float           # asset origin, upper-left corner x
    y0: float           # asset origin, upper-left corner y
    C0: int             # box column offset from the asset origin
    R0: int             # box row offset
    width: int          # box size
    height: int

    @property
    def ee_transform(self):
        """The asset's own crsTransform, as Earth Engine stores it."""
        return [self.a, 0, self.x0, 0, -self.a, self.y0]

    @property
    def box_transform(self):
        """The box's affine transform (what the source COGs carry)."""
        return Affine(self.a, 0, self.x0 + self.C0 * self.a, 0, -self.a, self.y0 - self.R0 * self.a)

    @property
    def box_ee_transform(self):
        t = self.box_transform
        return [t.a, 0, t.c, 0, t.e, t.f]

    @property
    def shape(self):
        return (self.height, self.width)


VIIRS15 = Grid('15s', 'viirs-like', 0.0041666667, -180.00208333335, 75.00208333335, 26485, 20321, 2927, 3178)
DMSP30 = Grid('30s', 'dmsp-like', 0.0083333333, -180.0, 75.0, 13242, 10160, 1464, 1589)
GRIDS = {'viirs-like': VIIRS15, 'dmsp-like': DMSP30}


def source_cog(series, year):
    tag = {'viirs-like': 'viirslike', 'dmsp-like': 'dmsplike'}[series]
    return RASTERS / series / f'ntl_{tag}_bolivia_{year}.tif'


def monthly_cog(period, series='viirs-like-monthly'):
    """The source COG of a month 'YYYY-MM' (rasters/viirs-like-monthly/, the annual grid's box)."""
    tag = {'viirs-like-monthly': 'viirslike_monthly'}[series]
    return RASTERS / series / f'ntl_{tag}_bolivia_{period}.tif'


def check():
    """The source COGs must sit on the grid exactly (to 1e-9 degrees)."""
    import rasterio
    for g in GRIDS.values():
        with rasterio.open(source_cog(g.series, 2013)) as r:
            t = r.transform
            assert (r.width, r.height) == (g.width, g.height), (g.key, r.width, r.height)
            for u, v in zip((t.a, t.c, t.e, t.f), (g.box_transform.a, g.box_transform.c, g.box_transform.e, g.box_transform.f)):
                assert abs(u - v) < 1e-9, (g.key, t, g.box_transform)
    return True


if __name__ == '__main__':
    print('grids match the source COGs:', check())
