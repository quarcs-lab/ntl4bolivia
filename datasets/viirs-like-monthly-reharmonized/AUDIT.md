# Build audit: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · **AUDIT**

The checks that every build of this dataset must pass, and their results for version 2.2. The checks shared
with the annual datasets (membership, WorldPop, the masks) are in [`viirs-like-reharmonized`, AUDIT.md](../viirs-like-reharmonized/AUDIT.md).

## 1. Checks of the build

| # | check | tool | result |
|---|---|---|---|
| M1 | the Earth Engine asset = HKU's files, pixel for pixel, on a sample of 17 months | `pipelines/originals/provenance_monthly.py` | passes |
| M2 | each unit's pixels: Earth Engine's assignment, as for the annual VIIRS-like datasets (the same grid) | `pipelines/ee/membership.py` | yes |
| M3 | the zonal engine on each family's images reproduces the reharmonization's headline values (1e-12) | `pipelines/reharmonize/assemble_rh_monthly.py` | 7.2e-14 (mean), 1.0e-14 (PW) |
| M4 | every era-1 statistic = the original monthly dataset's times the link (order statistics exact); every inequality statistic = the original's (1e-10) | `pipelines/reharmonize/assemble_rh_monthly.py` | SD within 1.1e-11; any statistic within 1.1e-11 |
| M5 | departments and Bolivia = the weighted units (1e-10) | `pipelines/reharmonize/assemble_rh_monthly.py` | 3.2e-12 (Bolivia, plain mean) |
| M6 | the two images of each family built in Earth Engine reduce to the panel's headlines, on a sample of months | `pipelines/ee/reharmonized_ee.py check-monthly` | passes; max relative difference 5.4e-14 (mean), 1.0e-14 (PW) |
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
