"""Per-unit-year light diagnostics shipped with the DMSP-like panel (AUDIT.md §1, PT4 and PT5).

Reads the Earth Engine diagnostic tables in inputs/ee_diagnostics/ (exported by
tools/ee_diagnostics_bolivia343_dmsplike.js with the owner's approval) and writes
dmsp-like-via-bolivia343-boundaries/bolivia343_dmsplike_light_diagnostics.csv, one row per unit-year.
Both shares are blank where the unit has no light at all (a share of nothing is undefined).

  fire_share      2014-2024: the share of the unit's light (DN, light grid) on 30" pixels with at least
                  one NIGHT fire detection that year (VNP14A1 FireMask >= 7, night QA bit, dilated by one
                  light pixel). An UPPER BOUND of fire-touched light: the series' VIIRS input (EOG VNL v2
                  average_masked) already removes fires, and a pixel that saw a fire on one night also
                  carries its town's light. Blank before 2014 (DMSP years: stable lights, no fire product
                  in this source's era of the method). Not subtracted from any measure (PT4).
  nonres_share    All years: the share of the unit's light on light pixels with no residents in GHS-POP
                  (nearest 5-year epoch; fewer than 0.5 person per 30" pixel) — gas fields, mines, industry,
                  transport, and glow on empty pixels beside towns (PT5). The panel's residential light is
                  ntl_sum x (1 - nonres_share). Measured on the 30" light grid.
  gaia_imperv_px  1992-2018: GAIA impervious pixels inside the unit (coverage-weighted pixel equivalents of
                  GAIA's ~30 m grid), copied from the VIIRS-like audit's diagnostic D6 (it does not depend on
                  the light source); blank after 2018.

Run from exports/ntl-popweighted-bolivia-adm3-dmsp-like/:  ~/miniforge3/bin/python tools/build_light_diagnostics.py
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like v1.0.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

DIAG = Path('inputs/ee_diagnostics')
OUT = Path('dmsp-like-via-bolivia343-boundaries/bolivia343_dmsplike_light_diagnostics.csv')
rd = lambda f: pd.read_csv(DIAG / f, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip')

h = rd('diag_dmsplike_bolivia343_H_hist.csv')[['geo_id', 'ine_mun_id', 'year', 's_all']]
assert len(h) == 343 * 33 and not h.duplicated(['geo_id', 'year']).any()
out = h.copy()

n = rd('diag_dmsplike_bolivia343_N_nonres.csv')[['geo_id', 'year', 's_all', 's_nores_ghs']].rename(
    columns={'s_all': 's_all_n'})
out = out.merge(n, on=['geo_id', 'year'], how='left', validate='1:1')
assert np.allclose(out.s_all_n, out.s_all, rtol=1e-12, atol=1e-9), 'N total != H total'
out['nonres_share'] = out.s_nores_ghs / out.s_all.where(out.s_all > 0)
assert out.nonres_share.dropna().between(0, 1 + 1e-12).all()

f = rd('diag_dmsplike_bolivia343_F_fire.csv')[['geo_id', 'year', 's_all', 's_fire']].rename(
    columns={'s_all': 's_all_f'})
assert len(f) == 343 * 11 and f.year.min() == 2014 and f.year.max() == 2024
out = out.merge(f, on=['geo_id', 'year'], how='left', validate='1:1')
ff = out.year >= 2014
assert np.allclose(out.loc[ff, 's_all_f'], out.loc[ff, 's_all'], rtol=1e-12, atol=1e-9), 'F total != H total'
out['fire_share'] = out.s_fire / out.s_all.where(out.s_all > 0)
out.loc[~ff, 'fire_share'] = np.nan
assert out.fire_share.dropna().between(0, 1 + 1e-12).all()

g = rd('diag_v3_bolivia343_D6_gaia.csv')
def imperv(hist, y):                  # GAIA change_year_index: 1 = 2018 ... 34 = 1985 or earlier
    d = json.loads(hist) if isinstance(hist, str) and hist.strip() else {}
    return sum(v for k, v in d.items() if int(k) >= 2019 - y)
rows = [(gid, y, imperv(hh, y)) for gid, hh in zip(g.geo_id, g.gaia_hist) for y in range(1992, 2019)]
gi = pd.DataFrame(rows, columns=['geo_id', 'year', 'gaia_imperv_px'])
out = out.merge(gi, on=['geo_id', 'year'], how='left', validate='1:1')

cols = ['geo_id', 'ine_mun_id', 'year', 'fire_share', 'nonres_share', 'gaia_imperv_px']
out[cols].sort_values(['geo_id', 'year']).to_csv(OUT, index=False, float_format='%.10g')
print('wrote', OUT, len(out), 'rows; fire_share non-missing', int(out.fire_share.notna().sum()),
      '(max', round(float(out.fire_share.max()), 4), '); nonres_share non-missing', int(out.nonres_share.notna().sum()),
      '; gaia_imperv_px non-missing', int(out.gaia_imperv_px.notna().sum()))
