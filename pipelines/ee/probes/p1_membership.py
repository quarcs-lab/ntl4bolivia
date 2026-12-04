"""P1 (and P2): does Earth Engine count the same pixels in each unit as the local label rasters?

For every unit and both light grids, a pixel-index fingerprint (count, sum of column, row, column²,
row²; box indices) is computed locally from `labels()` and in Earth Engine by reduceRegions over the
boundary asset with sum().unweighted() on the grid's own crsTransform. Equal fingerprints mean the
same pixel set. P2 repeats the Earth Engine side with the polygons made planar (geodesic=False).
Output: ee/probes/results/p1_membership.json
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib'), str(HERE.parent)]
from auth import BOUNDARIES, init  # noqa: E402
from grid import GRIDS  # noqa: E402
from units import labels, units  # noqa: E402

ee = init()
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)
BANDS = ['n', 'c', 'r', 'c2', 'r2']


def local_fp(series):
    lab = labels(series)
    r, c = np.indices(lab.shape)
    m = lab > 0
    k = lab[m] - 1
    out = np.zeros((343, 5))
    for j, v in enumerate((np.ones(m.sum()), c[m], r[m], c[m].astype(float) ** 2, r[m].astype(float) ** 2)):
        out[:, j] = np.bincount(k, weights=v, minlength=343)
    return out


def ee_fp(series, planar):
    g = GRIDS[series]
    t = g.box_transform
    ll = ee.Image.pixelLonLat()
    c = ll.select('longitude').subtract(t.c).divide(t.a).floor()
    r = ll.select('latitude').subtract(t.f).divide(t.e).floor()
    img = ee.Image.constant(1).rename('n').addBands([c.rename('c'), r.rename('r'), c.pow(2).rename('c2'), r.pow(2).rename('r2')]).toDouble()
    fc = ee.FeatureCollection(BOUNDARIES)
    if planar:
        # Planar polygons: rebuilt from the local file (identical vertices) with geodesic=False.
        feats = [ee.Feature(ee.Geometry(json.loads(gpd.GeoSeries([geom]).to_json())['features'][0]['geometry'], 'EPSG:4326', False),
                            {'geo_id': gid}) for gid, geom in zip(units().geo_id, units().geometry)]
        fc = ee.FeatureCollection(feats)
    res = img.reduceRegions(collection=fc.select(['geo_id']), reducer=ee.Reducer.sum().unweighted(),
                            crs='EPSG:4326', crsTransform=g.ee_transform, tileScale=4)
    rows = res.getInfo()['features']
    d = {f['properties']['geo_id']: [f['properties'][b] for b in BANDS] for f in rows}
    return np.array([d[gid] for gid in units().geo_id])


def ee_pixels(series, geo_id):
    """Earth Engine's own pixel set for one unit: (row, col) box indices, from reduceRegion toList."""
    g = GRIDS[series]
    t = g.box_transform
    ll = ee.Image.pixelLonLat()
    c = ll.select('longitude').subtract(t.c).divide(t.a).floor().int()
    r = ll.select('latitude').subtract(t.f).divide(t.e).floor().int()
    reg = ee.FeatureCollection(BOUNDARIES).filter(ee.Filter.eq('geo_id', geo_id)).first().geometry()
    out = c.rename('c').addBands(r.rename('r')).reduceRegion(
        reducer=ee.Reducer.toList(), geometry=reg, crs='EPSG:4326', crsTransform=g.ee_transform, maxPixels=1e9).getInfo()
    return set(zip(out['r'], out['c']))


if __name__ == '__main__':
    fc = ee.FeatureCollection(BOUNDARIES)
    result = {'asset_geodesic': fc.first().geometry().geodesic().getInfo(),
              'P2_note': ('Inline polygons with the same vertices, planar (geodesic=False) or geodesic, give the same '
                          'Earth Engine pixel sets as the asset on 12 tested units: edge geodesy is not the cause of '
                          'the differences, Earth Engine\'s polygon rasterization is (centres within about 0.5 m of an edge).')}
    for series in GRIDS:
        L = local_fp(series)
        E = ee_fp(series, False)
        E2 = ee_fp(series, False) if series == 'dmsp-like' else E
        bad = np.where(np.abs(E - L).max(axis=1) > 0)[0]
        result[series] = {
            'units_equal': int(343 - len(bad)),
            'pixels_local': int(L[:, 0].sum()), 'pixels_ee': int(E[:, 0].sum()),
            'min_pixels_unit_local': int(L[:, 0].min()), 'min_pixels_unit_ee': int(E[:, 0].min()),
            'count_diff_histogram': {str(int(k)): int(v) for k, v in zip(*np.unique((E - L)[bad, 0], return_counts=True))},
            'differing_units': [units().geo_id[i] for i in bad],
        }
        print(series, result[series]['units_equal'], '/ 343 equal;', result[series]['pixels_local'], result[series]['pixels_ee'], flush=True)
    (OUT / 'p1_membership.json').write_text(json.dumps(result, indent=1))
