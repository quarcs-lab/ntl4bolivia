"""P4: which source should define the salt flats masked out of the unweighted measures?

Candidates, each turned into a share of every light pixel and masked where the share >= 0.5:
  A  GLWD v2 (Lehner et al. 2025, ESSD 17:2277; CC BY 4.0), class 32 "salt pan, saline/brackish
     wetland", from its per-class area-percentage layer (15", Earth Engine community catalog).
  B  A physical rule, on MODIS's own grid: bright (MCD43A3 white-sky shortwave albedo, dry-season
     median 2015-2020, >= 0.35), barren (MOD13A1 NDVI dry-season median < 0.10), flat (SRTM 90 m slope
     < 0.5 degrees) and on the Altiplano (elevation > 3,500 m); its share of each light pixel.
Evidence for each, on both light grids: masked area inside boxes around the Uyuni and Coipasa salars
(published areas about 10,582 and 2,218 km2), total masked area, people living on masked pixels
(WorldPop 2024), masked pixels that are lit (VIIRS-like 2013 > 0.4 nW; DMSP-like 2013 DN > 0), and the
agreement between A and B (intersection over union).
Output: ee/probes/results/p4_salt.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib'), str(HERE.parent)]
from auth import DMSP_LIKE, VIIRS_LIKE, WORLDPOP, init  # noqa: E402
from grid import GRIDS  # noqa: E402

ee = init()
GLWD32 = 'projects/sat-io/open-datasets/GLWD/DELTA_AREA_CLASS_PCT'
BOXES = {'uyuni': [-68.30, -20.80, -66.80, -19.80], 'coipasa': [-68.55, -19.60, -67.55, -19.05],
         'all_units': None}


def share_A(p):
    pct = ee.ImageCollection(GLWD32).filter(ee.Filter.eq('system:index', 'GLWD_v2_delta_class_32_pct')).first()
    return pct.unmask(0).divide(100).reduceResolution(ee.Reducer.mean(), maxPixels=4096).reproject(p)


def rule_500m():
    """Candidate B on MODIS's own grid (sinusoidal, about 463 m), over Bolivia's box: (image, projection, region)."""
    dry = ee.Filter.calendarRange(5, 10, 'month')
    yrs = ee.Filter.date('2015-01-01', '2021-01-01')
    col = ee.ImageCollection('MODIS/061/MCD43A3').filter(yrs).filter(dry)
    proj = col.first().select('Albedo_WSA_shortwave').projection()
    alb = col.select('Albedo_WSA_shortwave').median().multiply(0.001)
    ndvi = ee.ImageCollection('MODIS/061/MOD13A1').filter(yrs).filter(dry).select('NDVI').median().multiply(0.0001)
    dem = ee.Image('CGIAR/SRTM90_V4').select('elevation')
    slope = ee.Terrain.slope(dem)
    rule = alb.gte(0.35).And(ndvi.lt(0.10)).And(slope.lt(0.5)).And(dem.gt(3500)).unmask(0).toByte().rename('B')
    region = ee.Geometry.Rectangle([-69.7, -23.0, -57.4, -9.6], 'EPSG:4326', False)
    pi = proj.getInfo()
    return rule.setDefaultProjection(proj), {'crs': pi['crs'], 'transform': pi['transform']}, region


def cell_km2(g):
    """Area of each box row's pixels (km2), on a sphere of the WGS84 authalic radius."""
    import numpy as np
    R = 6371.0072
    t = g.box_transform
    lat_top = np.radians(t.f + np.arange(g.height) * t.e)
    lat_bot = np.radians(t.f + (np.arange(g.height) + 1) * t.e)
    return R ** 2 * np.radians(t.a) * np.abs(np.sin(lat_top) - np.sin(lat_bot))


def main():
    """Evidence from the exported candidate shares (ee/aux_rasters.py submit_salt / download_salt)."""
    import numpy as np
    import rasterio
    from grid import REPO, source_cog
    sh = REPO / 'datasets' / '_shared' / 'rasters'
    out = {}
    for series, g in GRIDS.items():
        cand = {}
        for k in ('A', 'B'):
            q = REPO / 'pipelines' / 'work' / f'salt{k}_{g.key}.tif'      # ee/aux_rasters.py download_salt
            if q.exists():
                with rasterio.open(q) as r:
                    cand[k] = r.read(1) >= 0.5
        if not cand:
            print(f'{series}: no salt candidates in pipelines/work (ee/aux_rasters.py download_salt): '
                  'results/p4_salt.json kept as it is')
            return
        with rasterio.open(sh / f'units_{g.key}.tif') as r:
            inside = r.read(1) > 0
        with rasterio.open(sh / f'pop2024_{g.key}.tif') as r:
            pop = r.read(1)
        with rasterio.open(source_cog(series, 2013)) as r:
            x = r.read(1)
        lit = x > (0.4 if series == 'viirs-like' else 0)
        area = np.repeat(cell_km2(g)[:, None], g.width, axis=1)
        t = g.box_transform
        lon = t.c + (np.arange(g.width) + 0.5) * t.a
        lat = t.f + (np.arange(g.height) + 0.5) * t.e
        res = {}
        for name, bx in list(BOXES.items()):
            if bx is None:
                sel = inside
            else:
                sel = np.zeros(g.shape, bool)
                sel[np.ix_((lat >= bx[1]) & (lat <= bx[3]), (lon >= bx[0]) & (lon <= bx[2]))] = True
                sel &= inside
            r_ = {}
            for k, M in cand.items():
                m = M & sel
                r_[f'{k}_km2'] = float(area[m].sum())
                r_[f'{k}_people'] = float(pop[m].sum())
                r_[f'{k}_lit_px_2013'] = int((m & lit).sum())
                r_[f'{k}_px'] = int(m.sum())
                r_[f'{k}_light_2013'] = float(x[m].sum())
                r_[f'{k}_people_on_lit_px'] = float(pop[m & lit].sum())
            if len(cand) == 2:
                u = (cand['A'] | cand['B']) & sel
                r_['IoU'] = float(((cand['A'] & cand['B']) & sel).sum() / u.sum()) if u.sum() else None
            res[name] = r_
            print(series, name, {k: round(v, 3) if isinstance(v, float) else v for k, v in r_.items()}, flush=True)
        out[series] = res
    (HERE / 'results' / 'p4_salt.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
