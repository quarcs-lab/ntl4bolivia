"""The monthly dataset's quality flags from outside sources, reduced in Earth Engine per unit and month (2.1).

Over the unit's LAND pixels of the month's year (the same masks as ee/originals.py), on the monthly grid's own
crsTransform (the annual VIIRS-like grid):

  no observation (April 2012 onwards; EOG's monthly VCMCFG, band cf_cvg = cloud-free observations in the month;
  over Bolivia VCMCFG and the stray-light-corrected VCMSLCFG are identical, and VCMSLCFG starts only in 2014:
  ee/probes/p7_monthly_sources.py). Where cf_cvg is 0 the monthly image is 0 (probe P7: every pixel lit in the
  year's annual image but unobserved in the month is 0 that month), so a cloudy month reads darker than it was.
      obs_none_share        share of the land pixels with no cloud-free observation in the month
      obs_none_light_share  share of the unit's light in the year's ANNUAL image (land pixels) that lies in those
                            pixels: about how much of the unit's usual light the month could not see
  fires (November 2000 onwards; NASA FIRMS, MODIS active fires, ~1 km): a light pixel is "on fire" in the month if
  its centre lies in a FIRMS cell with a detection of confidence >= FIRE_CONF on any day of the month. Fires add
  light the source does not screen out (Cheng et al. 2026 screen only a global maximum).
      fire_share            share of the land pixels on fire in the month
      fire_light_share      share of the month's light (land pixels) that lies in pixels on fire

Cached per month in datasets/_shared/ee_exports/viirs-like-monthly/flags/<YYYY-MM>.json (the downstream build
needs no Earth Engine). originals/assemble_monthly.py turns them into the panel's columns.

Usage:  uv run python ee/flags_monthly.py [--force] [--years 1992-2024] [--workers 6]
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE)]
import originals as O  # noqa: E402   (Earth Engine session, masks, reducers)
from auth import VIIRS_LIKE  # noqa: E402
from grid import GRIDS  # noqa: E402

ee = O.ee
VCM = 'NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG'
FIRMS = 'FIRMS'
FIRE_CONF = 30            # FIRMS MODIS confidence: >= 30 is "nominal" or "high" (below 30 is "low")
OBS_FROM = (2012, 4)
FIRE_FROM = (2000, 11)


def month_range(y, m):
    d = ee.Date.fromYMD(y, m, 1)
    return d, d.advance(1, 'month')


def one(y, m, force=False):
    path = O.CACHE / O.MONTHLY / 'flags' / f'{y}-{m:02d}.json'
    if path.exists() and not force:
        return y, m, 'cached'
    series = 'viirs-like'
    land = O.land(series, y)
    x = O.light(series, y, m)
    bands = [x.updateMask(land).rename('x')]
    out = {'series': O.MONTHLY, 'period': f'{y}-{m:02d}', 'year': y, 'month': m, 'grid': GRIDS[series].key,
           'crsTransform': GRIDS[series].ee_transform, 'tileScale': O.TILE_SCALE, 'salt': f'{O.SALT_BAND} >= {O.SALT_SHARE}'}
    a, b = month_range(y, m)
    if (y, m) >= OBS_FROM:
        e = ee.ImageCollection(VCM).filterDate(a, b)
        out['vcm_image'] = e.first().get('system:id').getInfo()
        cf0 = e.first().select('cf_cvg').eq(0)
        ann = ee.ImageCollection(VIIRS_LIKE).filter(ee.Filter.eq('year', y)).first().select([0]).toDouble()
        bands += [cf0.toDouble().updateMask(land).rename('cf0'), ann.updateMask(land).rename('ann'),
                  ann.multiply(cf0).updateMask(land).rename('anncf0')]
    if (y, m) >= FIRE_FROM:
        f = ee.ImageCollection(FIRMS).filterDate(a, b).select('confidence')
        out['firms_days'] = f.size().getInfo()
        fire = f.max().gte(FIRE_CONF).unmask(0)
        bands += [fire.toDouble().updateMask(land).rename('fire'), x.multiply(fire).updateMask(land).rename('xfire')]
    out['fire_conf'] = FIRE_CONF
    out['units'] = O.reduce(ee.Image.cat(bands), O.UNW_REDUCER, series)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=0, sort_keys=True))
    return y, m, 'done'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--years', default='1992-2024')
    ap.add_argument('--workers', type=int, default=6)
    a = ap.parse_args()
    y0, y1 = map(int, a.years.split('-'))
    jobs = [(y, m) for y in range(y0, y1 + 1) for m in range(1, 13) if (y, m) >= (1992, 4)]
    with ThreadPoolExecutor(a.workers) as pool:
        for f in as_completed([pool.submit(one, y, m, a.force) for y, m in jobs]):
            print(*f.result(), flush=True)


if __name__ == '__main__':
    main()
