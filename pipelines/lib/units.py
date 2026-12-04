"""The 343 units: the cleaned boundary file uploaded to Earth Engine (`bolivia/bolivia343`), read
locally in the same order (sorted by geo_id), and their pixel-centre label rasters on each grid."""
from functools import lru_cache

import geopandas as gpd
import numpy as np
from rasterio.features import rasterize

from grid import GRIDS, PIPE

BOUNDARY_ZIP = PIPE / 'inputs' / 'boundaries' / 'bolivia343_clean_shp.zip'


@lru_cache(maxsize=1)
def units():
    g = gpd.read_file(f'zip://{BOUNDARY_ZIP}!bolivia343_clean.shp')
    g = g.sort_values('geo_id').reset_index(drop=True)
    assert len(g) == 343 and g.geo_id.is_unique
    return g


@lru_cache(maxsize=2)
def labels(series):
    """Box raster of unit index 1..343 (0 = outside every unit), a pixel belonging to the unit that
    contains its centre (GDAL's rule, all_touched=False)."""
    g = GRIDS[series]
    u = units()
    shapes = ((geom, i + 1) for i, geom in enumerate(u.geometry))
    lab = rasterize(shapes, out_shape=g.shape, transform=g.box_transform, fill=0, all_touched=False, dtype='int32')
    return lab
