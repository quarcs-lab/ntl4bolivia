# Build audit: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · **AUDIT**

The checks that every build of this dataset must pass, and their results for version 2.2. The checks shared
with the annual datasets (membership, WorldPop, the masks) are in [`viirs-like-original`, AUDIT.md](../viirs-like-original/AUDIT.md).

## 1. Checks of the build

| # | check | tool | result |
|---|---|---|---|
| M1 | the Earth Engine asset = HKU's files, pixel for pixel, on a sample of 17 months | `pipelines/originals/provenance_monthly.py` | passes |
| M2 | each unit's pixels: Earth Engine's assignment, as for the annual VIIRS-like datasets (the same grid) | `pipelines/ee/membership.py` | yes |
| M3 | the local engine = Earth Engine, every unit and month: counts exact, means and sums within 1e-12, the minimum, maximum and SDs within 1e-9 | `pipelines/originals/assemble_monthly.py` | 0 failures; SD within 1.2e-11 |
| M4 | the local engine = an independent implementation, every statistic, unit, department and month (order statistics exact) | `pipelines/originals/check_zonal_monthly.py` | passes |
| M4b | the inequality engine = an independent implementation, every inequality statistic, unit, department and month (1e-10; the pairwise Gini of the small zones; within + between = the total); the 6-digit columns = the engine within 6e-6 (relative) | `pipelines/originals/check_zonal_monthly.py` | max relative difference 1.8e-13; files 5e-06 |
| M5 | the JavaScript twin = Python, on a sample of months | `pipelines/ee/js_parity.py --monthly` | passes (10 months) |
| M6 | the flags' pixel counts = the engine's land pixels | `pipelines/originals/assemble_monthly.py` | 0 unit-months differ |
| M7b | every column of version 2.1 has the same text in 2.2 | `pipelines/regression/v21_columns.py check` | enforced: a difference stops the build |
| M7 | `panel.dta` = `panel.csv`, `ym` = ym(year, month), labels = the dictionary | `pipelines/stata/check_panel_dta.py` | passes |
| M8 | the seam check ran under the frozen amendment 2 (its hash asserted) | `evaluation/monthly.py`, `evaluation/lock.py` | enforced: a changed amendment stops the run |
| M9 | every number in the documents re-derived from the shipped files | `pipelines/docs/verify_claims.py` | [CLAIMS.md](CLAIMS.md) |
| M10 | the documents are what the templates and facts give | `pipelines/docs/render.py --check` | enforced: a difference fails the check |
| M11 | no licence serial, absolute path or personal e-mail address in any file | `pipelines/docs/release_check.py scan` | run before SHA256SUMS are written; a finding stops the release |

## 2. What the checks do not cover

- The source's own construction (the reconstruction of era 1, EOG's monthly composites): that is Cheng et al.'s
  (2026) work, checked here only for provenance.
- Whether the months track economic activity: no benchmark of monthly frequency was used (QUALITY.md, L08).
