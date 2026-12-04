"""How far the new original datasets are from the legacy panels (VIIRS-like v3.1.1, DMSP-like v1.0),
and why. Three rule changes separate them:

  boundary  the legacy totals integrate each light pixel by the share of it inside the unit (3" sub-grid);
            the new ones count a pixel fully if its centre is inside (Earth Engine's unweighted rule)
  mask      the new unweighted measures leave out permanent water (by year) and salt flats
  weights   the legacy PW mean reads light at each WorldPop 3" cell; the new one sums the people into
            each light pixel first (area split) and weights the light pixels

Gaps are measured in logs, unit by unit and year by year:
  boundary  ln(sum of light over all member pixels, local twin)        - ln(legacy ntl_sum)
  mask      ln(new ntl_sum, land only)                                 - ln(sum over all member pixels)
  total     ln(new ntl_sum)                                            - ln(legacy ntl_sum)
  pw        ln(new ntl_pw)                                             - ln(legacy ntl_pw_mean)
Output: pipelines/originals/results/regression_vs_legacy.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from aggregate import Mean, source  # noqa: E402
from registry import REPO, SERIES, SHARED, YEARS  # noqa: E402
from units import units  # noqa: E402

LEG = {'viirs-like': REPO / 'legacy/ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv',
       'dmsp-like': REPO / 'legacy/ntl-popweighted-bolivia-adm3-dmsp-like/dmsp-like-via-bolivia343-boundaries/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv'}


def summ(x):
    x = pd.Series(x)
    zero_one_side = int(np.isinf(x).sum())          # zero in one panel, positive in the other
    x = x.replace([np.inf, -np.inf], np.nan).dropna()
    a = x.abs()
    return {'n': int(len(x)), 'zero_in_one_panel_only': zero_one_side, 'median': float(x.median()),
            'median_abs': float(a.median()), 'p95_abs': float(a.quantile(0.95)), 'p99_abs': float(a.quantile(0.99)),
            'max_abs': float(a.max()), 'share_abs_gt_0.01': float((a > 0.01).mean()), 'share_abs_gt_0.10': float((a > 0.10).mean())}


def main():
    gids = list(units().geo_id)
    out = {}
    for s in SERIES:
        L = pd.read_csv(LEG[s], dtype={'geo_id': str}, usecols=['geo_id', 'year', 'ntl_sum', 'ntl_pw_mean', 'n_px_valid'])
        M = pd.read_csv(REPO / 'datasets' / f'{s}-original-mean' / 'data' / 'panel.csv', dtype={'geo_id': str})
        P = pd.read_csv(REPO / 'datasets' / f'{s}-original-pw' / 'data' / 'panel.csv', dtype={'geo_id': str})
        A = pd.read_csv(SHARED / f'{s}_auxiliaries.csv', dtype={'geo_id': str})
        allsum = []
        for y in YEARS:
            _, ssum, _ = Mean(s, y, mask=False).of(source(s, y))
            allsum.append(pd.DataFrame({'geo_id': gids, 'year': y, 'sum_all': ssum}))
        D = (L.merge(A[['geo_id', 'year', 'ntl_sum']].rename(columns={'ntl_sum': 'new_sum'}), on=['geo_id', 'year'])
             .merge(pd.concat(allsum), on=['geo_id', 'year'])
             .merge(P[['geo_id', 'year', 'ntl_pw']], on=['geo_id', 'year'])
             .merge(M[['geo_id', 'year', 'n_px', 'n_px_all']], on=['geo_id', 'year']))
        with np.errstate(divide='ignore', invalid='ignore'):
            D['boundary'] = np.log(D.sum_all) - np.log(D.ntl_sum)
            D['mask'] = np.log(D.new_sum) - np.log(D.sum_all)
            D['total'] = np.log(D.new_sum) - np.log(D.ntl_sum)
            D['pw'] = np.log(D.ntl_pw) - np.log(D.ntl_pw_mean)
        D['masked_share'] = 1 - D.n_px / D.n_px_all
        fin = lambda c: D[np.isfinite(D[c])].assign(a=lambda d: d[c].abs()).sort_values('a', ascending=False)  # noqa: E731
        worst = (fin('total')
                 .drop_duplicates('geo_id').head(10)[['geo_id', 'year', 'total', 'boundary', 'mask', 'masked_share']])
        worst_pw = (fin('pw')
                    .drop_duplicates('geo_id').head(10)[['geo_id', 'year', 'pw', 'ntl_pw', 'ntl_pw_mean']])
        out[s] = {k: summ(D[k]) for k in ('boundary', 'mask', 'total', 'pw')}
        # legacy n_px_valid counted every light pixel touching the unit; n_px_all counts centres inside
        out[s]['pixel_count_vs_legacy'] = {'legacy_over_new_median': float((D.n_px_valid / D.n_px_all).median()),
                                           'legacy_over_new_p95': float((D.n_px_valid / D.n_px_all).quantile(0.95)),
                                           'legacy_smaller_unit_years': int((D.n_px_valid < D.n_px_all).sum())}
        nat = D.groupby('year')[['ntl_sum', 'sum_all', 'new_sum']].sum()
        out[s]['national_total_new_over_legacy'] = {int(y): float(r.new_sum / r.ntl_sum) for y, r in nat.iterrows()}
        # the same gaps where the light is not negligible: unit-years whose legacy value is above the
        # series' 25th percentile (log gaps between near-zero values are large and mean little)
        for k, ref in (('total', 'ntl_sum'), ('pw', 'ntl_pw_mean')):
            q = D[ref].quantile(0.25)
            out[s][f'{k}_above_p25'] = summ(D.loc[D[ref] > q, k])
            out[s][f'{k}_above_p25']['p25_threshold'] = float(q)
        # how much of the country's light sits in unit-years whose total moved by more than 1 % / 10 %
        a = D.total.abs()
        out[s]['light_share_total_gap_gt_0.01'] = float(D.ntl_sum[a > 0.01].sum() / D.ntl_sum.sum())
        out[s]['light_share_total_gap_gt_0.10'] = float(D.ntl_sum[a > 0.10].sum() / D.ntl_sum.sum())
        out[s]['units_with_masked_pixels_2013'] = int((D[(D.year == 2013)].masked_share > 0).sum())
        out[s]['masked_share_2013_top'] = (D[D.year == 2013].sort_values('masked_share', ascending=False).head(8)
                                           [['geo_id', 'masked_share']].round(4).to_dict('records'))
        out[s]['worst_total'] = worst.round(4).to_dict('records')
        out[s]['worst_pw'] = worst_pw.round(4).to_dict('records')
        print(s, {k: round(out[s][k]['median_abs'], 4) for k in ('boundary', 'mask', 'total', 'pw')})
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'regression_vs_legacy.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
