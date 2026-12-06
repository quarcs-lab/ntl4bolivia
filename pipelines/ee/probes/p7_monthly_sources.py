"""P7 (2.1): what the monthly VIIRS-like images hold in their VIIRS era, against EOG's monthly composites.

Cheng et al. (2026) take the VIIRS months from the Earth Observation Group's monthly composites. Earth Engine
holds two versions: VCMCFG (cloud-free observations, no stray-light correction) and VCMSLCFG (stray-light
corrected). Both have avg_rad and cf_cvg (the number of cloud-free observations in the month). For a few months
(rainy and dry season, early and late VIIRS), over Bolivia's box on the monthly grid's own transform (EOG's grid
is within 2e-6 degrees, 0.05 % of a pixel, so nearest-neighbour reading takes the same pixel):

    which version the monthly images equal (exactly, as float32), where there are observations
    what they hold where cf_cvg == 0 (no cloud-free observation in the month): 0, or a value
    how much of the box has no observation, by version
    the background: the share of the box at 0, against EOG's own avg_rad
    the pixels lit in the year's annual image (> 0.4 nW) that had no observation in the month: are they 0 that
    month (then a month without observation reads as dark, not as missing)

It decides which cf_cvg the dataset's no-observation share (obs_none_share) reads. Output:
ee/probes/results/p7_monthly_sources.json

Usage:  uv run python ee/probes/p7_monthly_sources.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib'), str(HERE.parent)]
from auth import VIIRS_LIKE, VIIRS_LIKE_MONTHLY, init  # noqa: E402
from grid import GRIDS  # noqa: E402

ee = init()
G = GRIDS['viirs-like']
T = G.box_ee_transform
BOX = ee.Geometry.Rectangle([T[2], T[5] - G.height * G.a, T[2] + G.width * G.a, T[5]], 'EPSG:4326', False)
MONTHS = [(2012, 4), (2014, 1), (2014, 7), (2019, 2), (2023, 9)]
EOG = {'vcm': 'NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG', 'vcmsl': 'NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG'}
FIRST = {'vcm': (2012, 4), 'vcmsl': (2014, 1)}      # VCMSLCFG starts in January 2014 in Earth Engine


def month_img(col, y, m):
    return ee.ImageCollection(col).filterDate(ee.Date.fromYMD(y, m, 1), ee.Date.fromYMD(y, m, 1).advance(1, 'month')).first()


def one(y, m):
    mv = (ee.ImageCollection(VIIRS_LIKE_MONTHLY).filter(ee.Filter.eq('year', y)).filter(ee.Filter.eq('month', m))
          .first().select('b1').toFloat())
    ann = ee.ImageCollection(VIIRS_LIKE).filter(ee.Filter.eq('year', y)).first().select('b1').toFloat()
    lit = ann.gt(0.4)
    bands = [ee.Image.constant(1).rename('n'), mv.eq(0).rename('mv0'), lit.rename('annual_lit')]
    have = {k: cid for k, cid in EOG.items() if (y, m) >= FIRST[k]}
    for k, cid in have.items():
        e = month_img(cid, y, m)
        avg, cf = e.select('avg_rad').toFloat(), e.select('cf_cvg')
        obs, none = cf.gt(0), cf.eq(0)
        bands += [
            none.rename(f'{k}_cf0'),
            mv.eq(avg).rename(f'{k}_eq'),
            mv.eq(avg).updateMask(obs).rename(f'{k}_eq_obs'),
            mv.subtract(avg).abs().updateMask(obs).rename(f'{k}_absdiff_obs'),
            mv.eq(0).updateMask(none).rename(f'{k}_mv0_where_cf0'),
            mv.updateMask(none).rename(f'{k}_mv_where_cf0'),
            avg.updateMask(none).rename(f'{k}_avg_where_cf0'),
            avg.lte(0).rename(f'{k}_avg_le0'),
            avg.lt(0).rename(f'{k}_avg_neg'),
            mv.eq(0).And(avg.gt(0)).updateMask(obs).rename(f'{k}_mv0_avg_pos_obs'),
            avg.updateMask(mv.eq(0).And(obs)).rename(f'{k}_avg_where_mv0_obs'),
            none.updateMask(lit).rename(f'{k}_cf0_where_annual_lit'),
            mv.eq(0).updateMask(lit.And(none)).rename(f'{k}_mv0_where_annual_lit_cf0'),
            mv.eq(0).updateMask(lit.And(obs)).rename(f'{k}_mv0_where_annual_lit_obs'),
            ann.updateMask(lit.And(none)).rename(f'{k}_annual_where_lit_cf0'),
        ]
    img = ee.Image.cat(bands)
    red = ee.Reducer.mean().combine(ee.Reducer.max(), sharedInputs=True)
    r = img.reduceRegion(red, BOX, crs='EPSG:4326', crsTransform=T, maxPixels=1e10, tileScale=4).getInfo()
    ids = {k: month_img(cid, y, m).get('system:index').getInfo() for k, cid in have.items()}
    return {'period': f'{y}-{m:02d}', 'eog_images': ids, 'box_means': {k: v for k, v in sorted(r.items()) if k.endswith('_mean')},
            'box_max': {k: v for k, v in sorted(r.items()) if k.endswith('_max') and not k.startswith('n_')}}


if __name__ == '__main__':
    out = {'grid': 'monthly VIIRS-like (= annual 15s box)', 'crsTransform': T, 'eog': EOG,
           'eog_grid_offset_deg': 'VCMCFG origin (-180.00208525335, 75.00208393335) vs (-180.00208333335, 75.00208333335)',
           'months': [one(y, m) for y, m in MONTHS]}
    for mo in out['months']:
        b = mo['box_means']
        ks = list(mo['eog_images'])
        print(mo['period'], 'equal where observed:', {k: round(b[f'{k}_eq_obs_mean'], 4) for k in ks}, 'no obs:',
              {k: round(b[f'{k}_cf0_mean'], 4) for k in ks}, 'mv=0 where no obs:',
              {k: None if b.get(f'{k}_mv0_where_cf0_mean') is None else round(b[f'{k}_mv0_where_cf0_mean'], 4) for k in ks})
    (HERE / 'results' / 'p7_monthly_sources.json').write_text(json.dumps(out, indent=1))
