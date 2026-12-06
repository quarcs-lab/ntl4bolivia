"""How the monthly VIIRS-like images relate to the annual ones (2.1; descriptive: the documents quote it).

Cheng et al. (2026) build the annual images from the monthly ones, but not as plain means: in the reconstructed era
the annual image is the mean of the months recalibrated to the 2013 annual composite; in the VIIRS era it is EOG's
annual product. So the monthly dataset's yearly means need not equal the annual dataset. This measures, by year:

  pixels   over Bolivia's member pixels (the box's pixels inside a unit): the sum of the mean of the year's months
           against the sum of the annual image; the share of the annual image's light in pixels that are 0 in every
           month; the share of pixels whose months are all the same value (copied months), among the lit ones;
           2012 against the mean of all 12 months and of April-December (the VIIRS months)
  units    the mean over the year's months of the monthly dataset's ntl_mean, ntl_pw and ntl_sum against the annual
           dataset's (viirs-like-original), unit by unit: the median ratio and the share of units within 1 % and 5 %
  copies   the months flagged as repeats of another month of the year (flag_repeat_months), and their unit-years

Output: pipelines/originals/results/monthly_vs_annual.json (+ monthly_vs_annual_units.csv, one row per unit-year)

Usage:  uv run python originals/monthly_vs_annual.py [--pixels-only]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from grid import monthly_cog, source_cog  # noqa: E402
from members import pairs  # noqa: E402
from registry import DS, MDS, MONTHS, YEARS  # noqa: E402

D = MDS['viirs-like-monthly-original']
A = DS['viirs-like-original']
BASE = D.series.stats_key


def read(path):
    with rasterio.open(path) as r:
        return r.read(1).astype(np.float64)


def pixels():
    _, f = pairs(BASE)
    f = np.unique(f)
    out = {}
    for y in YEARS:
        ms = [p for p in MONTHS if p.startswith(f'{y}-')]
        X = np.stack([read(monthly_cog(p)).ravel()[f] for p in ms])
        ann = read(source_cog(BASE, y)).ravel()[f]
        mean = X.mean(0)
        lit = ann > 0.4
        same = (X == X[0]).all(0)
        r = {'months': len(ms), 'sum_mean_of_months': float(mean.sum()), 'sum_annual': float(ann.sum()),
             'ratio_mean_of_months_to_annual': float(mean.sum() / ann.sum()),
             'annual_light_in_pixels_dark_every_month': float(ann[(X == 0).all(0)].sum() / ann.sum()),
             'lit_pixels_with_identical_months': float(same[lit].mean()),
             'lit_annual_light_in_identical_months': float(ann[lit & same].sum() / ann[lit].sum()),
             'months_mean_zero_share_lit': float((X[:, lit] == 0).mean())}
        if y == 2012:
            viirs = X[3:].mean(0)
            r['ratio_mean_apr_dec_to_annual'] = float(viirs.sum() / ann.sum())
            r['ratio_mean_jan_mar_to_annual'] = float(X[:3].mean(0).sum() / ann.sum())
        out[y] = r
        print(y, round(r['ratio_mean_of_months_to_annual'], 4), round(r['lit_pixels_with_identical_months'], 4), flush=True)
    return out


def units():
    M = pd.read_csv(D.folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', 'period', 'era', 'ntl_mean', 'ntl_pw', 'ntl_sum', 'flag_repeat_months'])
    Y = pd.read_csv(A.folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', 'era', 'ntl_mean', 'ntl_pw', 'ntl_sum'])
    g = M.groupby(['geo_id', 'year'])
    mm = g[['ntl_mean', 'ntl_pw', 'ntl_sum']].mean().add_suffix('_months').reset_index()
    mm['months'] = g.size().to_numpy()
    mm['repeat'] = g.flag_repeat_months.max().to_numpy()
    t = Y.merge(mm, on=['geo_id', 'year'])
    out = {}
    for c in ('ntl_mean', 'ntl_pw', 'ntl_sum'):
        with np.errstate(invalid='ignore', divide='ignore'):
            t[f'{c}_ratio'] = t[f'{c}_months'] / t[c].where(t[c] > 0)
    for (lab, sel) in (('era 1 (1992-2011)', t.year <= 2011), ('2012', t.year == 2012), ('era 2 (2013-2024)', t.year >= 2013)):
        s = t[sel]
        out[lab] = {c: {'median_ratio': float(s[f'{c}_ratio'].median()),
                        'p10': float(s[f'{c}_ratio'].quantile(.1)), 'p90': float(s[f'{c}_ratio'].quantile(.9)),
                        'within_1pc': float((s[f'{c}_ratio'] - 1).abs().le(.01).mean()),
                        'within_5pc': float((s[f'{c}_ratio'] - 1).abs().le(.05).mean())} for c in ('ntl_mean', 'ntl_pw', 'ntl_sum')}
    by_year = t.groupby('year').agg(ntl_sum_months=('ntl_sum_months', 'sum'), ntl_sum=('ntl_sum', 'sum'))
    out['national_ratio_by_year'] = (by_year.ntl_sum_months / by_year.ntl_sum).round(6).to_dict()
    out['repeat_months'] = int(M.flag_repeat_months.sum())
    out['repeat_months_share_of_lit_era1'] = float(M.flag_repeat_months.sum() / ((M.era == 1) & (M.ntl_sum > 0)).sum())
    out['repeat_unit_years'] = int(t.repeat.sum())
    out['repeat_months_by_year'] = {int(k): int(v) for k, v in M.groupby('year').flag_repeat_months.sum().items() if v}
    t.to_csv(HERE / 'results' / 'monthly_vs_annual_units.csv', index=False, float_format='%.8g')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pixels-only', action='store_true')
    a = ap.parse_args()
    path = HERE / 'results' / 'monthly_vs_annual.json'
    res = json.loads(path.read_text()) if path.exists() else {}
    res['pixels'] = pixels()
    if not a.pixels_only:
        res['units'] = units()
    path.write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
