"""The original datasets, reduced in Earth Engine: per unit and year, on each source's own grid.

Membership: a light pixel belongs to a unit if its centre is inside it (unweighted reducers on the
grid's own crsTransform; see ee/membership.py for Earth Engine's exact rule).

Unweighted measures, over the unit's LAND in year t (pixels that are neither permanent water in t nor
salt flat; ee/aux_rasters.py):
    ntl_mean      ee.Reducer.mean().unweighted() of the light value (dark = 0)   -> the plain-mean datasets
    ntl_sum       sum of the light value                                          (total light)
    n_px          land pixels; n_px_all = all member pixels
    n_px_lit, ntl_sum_lit, ntl_mean_lit, lit_share   lit = VIIRS-like > 0.4 nW/cm2/sr; DMSP-like DN > 0
    DMSP-like also: strictly lit (DN > 9) and DN > 63 (the source's top-coding correction)
Population-weighted measures, over ALL member pixels (no mask: water and salt hold no people):
    ntl_pw        ee.Reducer.mean().splitWeights() of [light, people]: sum(p x) / sum(p)  -> the PW datasets
                  p = WorldPop R2025A 2024 people per light pixel (fixed in every year)
    pop_wp        sum of p over the unit
    ntl_pw_tv     the same with each year's own WorldPop (2015-2024; auxiliary)

Results are cached per (series, year) in datasets/_shared/ee_exports/<series>/<year>.json, so a rerun
resumes and the downstream build needs no Earth Engine access.

The check of the statistics 2.0 adds (--stats; written to ee_exports/<series>/stats/<year>.json). The local
engine (lib/zonal.py) is their source; Earth Engine checks those it computes exactly (ee/probes/p6_reducers.py):
    area         minMax().unweighted() and stdDev().unweighted() (the population SD) of the light over land
    pw2          mean().splitWeights() of [light^2, people]: the PW SD is sqrt(pw2 - ntl_pw^2)
    pop_lit      sum().unweighted() of the people in pixels above the series' 'lit' threshold (all members)

--monthly (2.1): the same reductions of the monthly VIIRS-like images (one per month, April 1992 - December 2024)
on the same grid, with the same masks (the water of the month's year) and weights, cached per month in
ee_exports/viirs-like-monthly/<YYYY-MM>.json (and stats/<YYYY-MM>.json with --stats).

Usage:  uv run python ee/originals.py [--force] [--stats] [--series viirs-like|dmsp-like] [--years 1992-2024]
        uv run python ee/originals.py --monthly [--stats] [--years 1992-2024]
"""
import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE)]
from auth import BOUNDARIES, DMSP_LIKE, OUT_ROOT, VIIRS_LIKE, VIIRS_LIKE_MONTHLY, WORLDPOP, init  # noqa: E402
from grid import GRIDS, REPO  # noqa: E402

ee = init()
AUX = f'{OUT_ROOT}/aux'
CACHE = REPO / 'datasets' / '_shared' / 'ee_exports'
YEARS = list(range(1992, 2025))
TV_YEARS = list(range(2015, 2025))
TILE_SCALE = 4
SALT_SHARE = 0.5
SALT_BAND = 'B'                      # the physical rule (owner, checkpoint 1, 2026-12-04; ee/probes/p4_salt.py)
SOURCE = {'viirs-like': VIIRS_LIKE, 'dmsp-like': DMSP_LIKE}
LIT = {'viirs-like': {'lit': 0.4}, 'dmsp-like': {'lit': 0, 'litt': 9, 'gt63': 63}}
MONTHLY = 'viirs-like-monthly'       # its grid, masks and thresholds are viirs-like's


def source_image(series, year, month=None):
    if month is None:
        return ee.ImageCollection(SOURCE[series]).filter(ee.Filter.eq('year', year)).first()
    assert series == 'viirs-like'
    return ee.ImageCollection(VIIRS_LIKE_MONTHLY).filter(ee.Filter.eq('year', year)).filter(ee.Filter.eq('month', month)).first()


def light(series, year, month=None):
    return source_image(series, year, month).select([0]).toDouble()


def cache_path(series, year, month=None, stats=False):
    folder = CACHE / (series if month is None else MONTHLY)
    name = f'{year}.json' if month is None else f'{year}-{month:02d}.json'
    return (folder / 'stats' / name) if stats else (folder / name)


def land(series, year):
    g = GRIDS[series]
    water = ee.Image(f'{AUX}/water_{g.key}').select(f'w{year}')
    salt = ee.Image(f'{AUX}/salt{SALT_BAND}_{g.key}').select(SALT_BAND).gte(SALT_SHARE)
    return water.eq(0).And(salt.eq(0))


def pop_tv(series, year):
    g = GRIDS[series]
    return ee.Image(f'{AUX}/poptv_{g.key}').select(f'p{year}')


def unweighted_image(series, year, month=None):
    x = light(series, year, month)
    m = land(series, year)
    bands = [ee.Image.constant(1).toDouble().rename('all'), x.updateMask(m).rename('ntl')]
    for k, thr in LIT[series].items():
        hit = x.gt(thr)
        bands += [hit.toDouble().updateMask(m).rename(k), x.updateMask(m).updateMask(hit).rename(f'x{k}')]
    return ee.Image.cat(bands)


UNW_REDUCER = (ee.Reducer.mean().unweighted()
               .combine(ee.Reducer.sum().unweighted(), sharedInputs=True)
               .combine(ee.Reducer.count().unweighted(), sharedInputs=True))
PW_REDUCER = ee.Reducer.mean().splitWeights()


def reduce(img, reducer, series):
    g = GRIDS[series]
    fc = ee.FeatureCollection(BOUNDARIES).select(['geo_id'])
    res = img.reduceRegions(collection=fc, reducer=reducer, crs='EPSG:4326', crsTransform=g.ee_transform,
                            tileScale=TILE_SCALE)
    for attempt in range(6):
        try:
            return {f['properties']['geo_id']: {k: v for k, v in f['properties'].items() if k != 'geo_id'}
                    for f in res.getInfo()['features']}
        except ee.EEException as e:
            if attempt == 5:
                raise
            time.sleep(15 * (attempt + 1))


STATS_AREA_REDUCER = ee.Reducer.minMax().unweighted().combine(ee.Reducer.stdDev().unweighted(), sharedInputs=True)


def stats_one(series, year, force=False, month=None):
    """The Earth Engine check of the statistics 2.0 adds (see the module's docstring)."""
    path = cache_path(series, year, month, stats=True)
    if path.exists() and not force:
        return series, year, month or '', 'cached'
    g = GRIDS[series]
    x = light(series, year, month)
    pop = ee.Image(f'{AUX}/pop2024_{g.key}').select('pop')
    out = {'series': series, 'year': year, 'grid': g.key, 'crsTransform': g.ee_transform, 'tileScale': TILE_SCALE,
           'salt': f'{SALT_BAND} >= {SALT_SHARE}', 'lit': LIT[series]['lit']}
    out['area'] = reduce(x.updateMask(land(series, year)).rename('ntl'), STATS_AREA_REDUCER, series)
    out['pw2'] = reduce(ee.Image.cat([x.multiply(x).rename('ntl'), pop.rename('w')]), PW_REDUCER, series)
    out['pop_lit'] = reduce(pop.updateMask(x.gt(LIT[series]['lit'])).rename('pop'), ee.Reducer.sum().unweighted(), series)
    if month is not None:
        out.update(month=month, period=f'{year}-{month:02d}', series=MONTHLY)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=0, sort_keys=True))
    return series, year, month or '', 'stats done'


def one(series, year, force=False, month=None):
    path = cache_path(series, year, month)
    if path.exists() and not force:
        return series, year, month or '', 'cached'
    g = GRIDS[series]
    x = light(series, year, month)
    pop = ee.Image(f'{AUX}/pop2024_{g.key}').select('pop')
    out = {'series': series, 'year': year, 'grid': g.key, 'crsTransform': g.ee_transform, 'tileScale': TILE_SCALE,
           'salt': f'{SALT_BAND} >= {SALT_SHARE}', 'source_image': source_image(series, year, month).get('system:id').getInfo()}
    if month is not None:
        out.update(month=month, period=f'{year}-{month:02d}', series=MONTHLY)
    out['unweighted'] = reduce(unweighted_image(series, year, month), UNW_REDUCER, series)
    out['pw'] = reduce(ee.Image.cat([x.rename('ntl'), pop.rename('w')]), PW_REDUCER, series)
    out['pop'] = reduce(pop.rename('pop'), ee.Reducer.sum().unweighted(), series)
    if year in TV_YEARS:
        out['pw_tv'] = reduce(ee.Image.cat([x.rename('ntl'), pop_tv(series, year).rename('w')]), PW_REDUCER, series)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=0, sort_keys=True))
    return series, year, month or '', 'done'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--stats', action='store_true', help='the check of the statistics 2.0 adds')
    ap.add_argument('--series', choices=list(GRIDS), action='append')
    ap.add_argument('--years', default='1992-2024')
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--monthly', action='store_true', help='the monthly VIIRS-like images (2.1)')
    a = ap.parse_args()
    y0, y1 = map(int, a.years.split('-'))
    if a.monthly:
        jobs = [('viirs-like', y, m) for y in range(y0, y1 + 1) for m in range(1, 13) if (y, m) >= (1992, 4)]
    else:
        jobs = [(s, y, None) for s in (a.series or list(GRIDS)) for y in range(y0, y1 + 1)]
    with ThreadPoolExecutor(a.workers) as pool:
        futs = [pool.submit(stats_one if a.stats else one, s, y, a.force, m) for s, y, m in jobs]
        for f in as_completed(futs):
            print(*f.result(), flush=True)


if __name__ == '__main__':
    main()
