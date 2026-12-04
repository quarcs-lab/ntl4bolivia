# Earth Engine diagnostic tables of the DMSP-like audit (exported 2026-12-03)

*`AUDIT.md` is in the pipeline folder (`docs/AUDIT.md` in the data package); `tools/` paths are relative to
the pipeline folder (`code/` in the package).*

**What:** the unit-year tables on which the pre-registered tests of `AUDIT.md` were decided, and a
print-only probe. They are inputs, not deliverables: no value of the panel is read from them, but:
- `tools/build_light_diagnostics.py` builds `bolivia343_dmsplike_light_diagnostics.csv` from N, F and the
  GAIA copy;
- `tools/build_threshold_test_dmsplike.py` reads H (PT1);
- `tools/build_seam_tests_dmsplike.py` reads V and the probe table (PT2, PT3);
- the claims register (`verify_bolivia343_dmsplike_claims.py`) recomputes the audit's decisions from them.

**How they were made:** `tools/ee_diagnostics_bolivia343_dmsplike.js` in the Earth Engine Code Editor (Cloud
project `ee-carlosmendez777`), run with `QUEUE = true`, each export task started with the owner's approval,
written to Drive folder `gee` and copied here unchanged. Every reduction is pinned to a Projection with no
metre scale: the light grid is `dmsp_like_econ`'s own 30″ grid; table V uses VNL v2's own 15″ grid. Each sum
is coverage-weighted at unit borders. Keys: `geo_id`, `ine_mun_id` (text, leading zero) and `year`.

**A consistency check:** H's light-grid sums agree with the VIIRS-like audit's independent diagnostic D6 of the
same asset to 2.2e-16 (relative) in every unit-year (`AUDIT.md` §2).

| table | rows | content | columns |
|---|---|---|---|
| `diag_dmsplike_bolivia343_H_hist.csv` | 11,319 | 1992–2024, the light grid: the DN histogram of each unit (PT1) | `s_all` (sum of positive DN); `n_valid` (observed pixel-equivalents); `h01`…`h10` (pixel-equivalents with DN = 1…10); `h11p` (DN > 10) |
| `diag_dmsplike_bolivia343_N_nonres.csv` | 11,319 | 1992–2024: light on light-grid pixels with no residents in GHS-POP R2023A (`JRC/GHSL/P2023A/GHS_POP`, nearest 5-year epoch, −200 nodata masked, moved to the light grid by a conserving density round trip): fewer than 0.5 persons per pixel (PT5) | `ghs_epoch` (1990…2025); `s_all`; `s_nores_ghs`, `n_nores_ghs` (light and lit pixel-equivalents with no GHS-POP residents); `s_nores_wp24` (the same under the WorldPop 2024 weight); `n_lit_px` |
| `diag_dmsplike_bolivia343_F_fire.csv` | 3,773 | 2014–2024: night fires from NASA VNP14A1 v002 (`FireMask` ≥ 7 and QA bit 4 = 0, i.e. night) on any day of the year, on the light grid, dilated by one light pixel (PT4) | `s_all`; `s_fire` (light on fire-touched pixels); `n_fire_px`; `n_lit_px`; `fire_days` (daily images in the year) |
| `diag_dmsplike_bolivia343_V_vnl.csv` | 4,116 | 2013–2024: EOG's annual VNL v2 (`NOAA/VIIRS/DNB/ANNUAL_V21` and `_V22`), unit sums on its own 15″ grid; Earth Engine holds no 2012 image. Yardstick V of PT2 | `vnl_index` (the image id, e.g. `1_20130101`, `2_20240101`); `v_avg_masked`, `v_avg` (sums of `average_masked` and `average`); `v_lit_px`, `v_valid_px` |
| `diag_v3_bolivia343_D6_gaia.csv` | 343 | GAIA v10 impervious surface, copied unchanged from the VIIRS-like audit's inputs (its diagnostic D6) | `gaia_hist`: JSON histogram of `change_year_index` (1 = 2018 … 34 = 1985 or earlier) in pixel-equivalents |
| `probe_dmsplike_bolivia343_max_2007_2012.txt` | 1 line | the print-only probe `tools/ee_probe_dmsplike_max55.js` (2026-12-03, no task): each unit's maximum DN over 2007–2012, as the one string `geo_id:max,…` the Console printed | copied in chunks. The string it holds (without the final newline) has the SHA-256 computed in the page, `2a395f97505d73d81b7cf8778c2adbf166f3f01a4b15d583e11f800e401437a5`, which `tools/build_probe_max55.py` asserts |
| `probe_dmsplike_bolivia343_max_2007_2012.csv` | 343 | the same, as a table, written by `tools/build_probe_max55.py`. 17 units have a maximum ≥ 55 DN, the top-coding range | `geo_id`, `max_dn_2007_2012` |

The four `diag_dmsplike_*` tables and the probe files were added after the rule freeze of `AUDIT.md`
§1.8 (they are the tables the frozen rules were waiting for); `diag_v3_bolivia343_D6_gaia.csv` is one of the
62 frozen input copies.

## SHA-256

Produced by the command below, never typed by hand:

```sh
# from inputs/ee_diagnostics/
shasum -a 256 *.csv *.txt
```

```
375423765b8cb160e3596d9edf4ee46527caf326e790bed1106f176842cf4534  diag_dmsplike_bolivia343_F_fire.csv
68d6860849b55e227e0d9623928973a51be07f39e8749a628517363ddb33ddf7  diag_dmsplike_bolivia343_H_hist.csv
6368c91d352c23279298d1ad64d41f81ed7df36c5fa078461898536e6085a535  diag_dmsplike_bolivia343_N_nonres.csv
3bbfec33c6fd4408ef1caaac764e470129ab404d57352c65326408392e0c114a  diag_dmsplike_bolivia343_V_vnl.csv
a55c87f1b7d2c1289adeb623b4290b254b8c096a09b830a806cad5eae0f761cc  diag_v3_bolivia343_D6_gaia.csv
741bd63632b8a04a29135e6bb812a1505108971fcad8fcfae70ff040cb93951f  probe_dmsplike_bolivia343_max_2007_2012.csv
3fc01a7d994055cf98aaba2c0f1b069dfec982e21138c6fe2c49c37557e789be  probe_dmsplike_bolivia343_max_2007_2012.txt
```
