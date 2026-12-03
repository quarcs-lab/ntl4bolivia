"""Per-unit-year light diagnostics shipped with the v3.0 panel (AUDIT.md §6.5).

Reads the Earth Engine diagnostic tables in inputs/ee_diagnostics/ (exported by
tools/ee_diagnostics_bolivia343.js with the owner's approval) and writes
viirs-like-via-bolivia343-boundaries/bolivia343_light_diagnostics.csv, one row per unit-year:

  Both shares are blank where the unit has no light at all (a share of nothing is undefined).
  fire_excess_share   VIIRS years 2012-2024: the share of the unit's total light (Sum_NTL) that is the
                      EXCESS of night-time fire / gas-flare months over the pixel's non-fire median
                      (VNP14A1 FireMask >= 7 with the night flag, dilated one light pixel; method M3).
                      Blank before 2012 (no VIIRS fire product). Not subtracted from any measure: it was
                      not material under the pre-registered rule PR2.
  nonres_share        All years: the share of total light on light pixels with no residents in GHS-POP
                      (nearest 5-year epoch; < 0.5 person per ~0.2 km2 pixel) — gas fields, mines,
                      industry, transport, and glow spilling from towns onto empty neighbouring pixels
                      (PR9: material, so the panel adds residential light = ntl_sum x (1 - share)).
                      Measured on the ~464 m light grid.
  gaia_imperv_px      1992-2018: GAIA impervious pixels inside the unit (coverage-weighted pixel
                      equivalents of GAIA's ~30 m grid; proportional to impervious area, so its log
                      changes are area growth rates), the reconstruction's own land-cover input (PR7);
                      blank after 2018.
  month_n             All years: the number of monthly composites behind the annual value (12; 9 in
                      1992 and 2012, which start in April).
  month_rse           2012-2024 only: the precision of the annual value, as the relative standard
                      error of the mean of the unit's monthly light totals, SD / (sqrt(month_n) x mean)
                      (AUDIT.md §6.2.1, amendment 1). Months are treated as independent draws, so
                      seasonality counts as noise. Blank before 2012 (v3.0 cold read, CR7: many
                      reconstructed months are gap-filled copies, 90 unit-years having twelve identical
                      months, so their spread is not sampling precision), and where the annual panel's
                      total light or the monthly totals are zero (the monthly asset is another release).

Run from exports/ntl-popweighted-bolivia-adm3-viirs-like/:  ~/miniforge3/bin/python tools/build_light_diagnostics.py
Author: Carlos Mendez (Nagoya University), 2026 — v3.0.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

DIAG = Path('inputs/ee_diagnostics')
OUT = Path('viirs-like-via-bolivia343-boundaries/bolivia343_light_diagnostics.csv')
rd = lambda f: pd.read_csv(DIAG / f, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip')

d1 = rd('diag_v3_bolivia343_D1_annual.csv')[['geo_id', 'ine_mun_id', 'year', 's_all']]
assert len(d1) == 343 * 33 and not d1.duplicated(['geo_id', 'year']).any()
out = d1.copy()

d3 = rd('diag_v3_bolivia343_D3_fire.csv')[['geo_id', 'year', 's_excess']]
out = out.merge(d3, on=['geo_id', 'year'], how='left', validate='1:1')
out['fire_excess_share'] = out.s_excess / out.s_all.where(out.s_all > 0)     # blank where there is no light
out.loc[out.year < 2012, 'fire_excess_share'] = np.nan
assert out.fire_excess_share.dropna().between(0, 1).all()

d8f = DIAG / 'diag_v3_bolivia343_D8_nonresidential.csv'
if d8f.exists():
    d8 = rd(d8f.name)[['geo_id', 'year', 's_all', 's_nores_ghs']].rename(columns={'s_all': 's_all_d8'})
    out = out.merge(d8, on=['geo_id', 'year'], how='left', validate='1:1')
    assert np.allclose(out.s_all_d8, out.s_all, rtol=1e-12, atol=1e-9), 'D8 total != D1 total'
    out['nonres_share'] = out.s_nores_ghs / out.s_all.where(out.s_all > 0)   # blank where there is no light
    assert out.nonres_share.dropna().between(0, 1 + 1e-12).all()
else:
    out['nonres_share'] = np.nan

g = rd('diag_v3_bolivia343_D6_gaia.csv')
def imperv(h, y):                     # GAIA change_year_index: 1 = 2018 ... 34 = 1985 or earlier
    d = json.loads(h) if isinstance(h, str) and h.strip() else {}
    return sum(v for k, v in d.items() if int(k) >= 2019 - y)
rows = [(gid, y, imperv(h, y)) for gid, h in zip(g.geo_id, g.gaia_hist) for y in range(1992, 2019)]
gi = pd.DataFrame(rows, columns=['geo_id', 'year', 'gaia_imperv_px'])
out = out.merge(gi, on=['geo_id', 'year'], how='left', validate='1:1')

d5 = rd('diag_v3_bolivia343_D5_unitmonth.csv')[['geo_id', 'ym', 's_m']]
d5['year'] = d5.ym.str[:4].astype(int)
# The months BEHIND each annual value: 2012's annual composite averages the VIIRS months April-December
# (AUDIT.md P2), while the monthly asset also holds reconstructed January-March 2012. Drop those three.
d5 = d5[~((d5.year == 2012) & (d5.ym.str[5:7].astype(int) < 4))]
pm = d5.groupby(['geo_id', 'year']).s_m.agg(['size', 'mean', 'std']).reset_index()   # std: ddof = 1
pm['month_n'] = pm['size'].astype(int)
pm['month_rse'] = np.where(pm['mean'] > 0, pm['std'] / (np.sqrt(pm['size']) * pm['mean'].where(pm['mean'] > 0)),
                           np.nan)
assert set(pm.month_n) == {9, 12} and set(pm.loc[pm.month_n == 9, 'year']) == {1992, 2012}
out = out.merge(pm[['geo_id', 'year', 'month_n', 'month_rse']], on=['geo_id', 'year'], how='left', validate='1:1')
assert out.month_n.notna().all()
# CR7: a precision only where it is one. Reconstructed years (many months are gap-filled copies) and unit-years
# whose ANNUAL total light is zero (the monthly asset is a different release) get no month_rse.
ann = pd.read_csv(OUT.parent / 'ntl_popw_bolivia343_annual_panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', 'Sum_NTL'])
out = out.merge(ann, on=['geo_id', 'year'], how='left', validate='1:1')
assert out.Sum_NTL.notna().all()
out.loc[(out.year < 2012) | (out.Sum_NTL <= 0), 'month_rse'] = np.nan

cols = ['geo_id', 'ine_mun_id', 'year', 'fire_excess_share', 'nonres_share', 'gaia_imperv_px', 'month_n',
        'month_rse']
out[cols].sort_values(['geo_id', 'year']).to_csv(OUT, index=False, float_format='%.10g')
print('wrote', OUT, len(out), 'rows; fire_excess_share non-missing', int(out.fire_excess_share.notna().sum()),
      '; nonres_share non-missing', int(out.nonres_share.notna().sum()),
      '; month_rse non-missing', int(out.month_rse.notna().sum()), '; median month_rse (2012-2024)',
      round(float(out.month_rse.median()), 4))
