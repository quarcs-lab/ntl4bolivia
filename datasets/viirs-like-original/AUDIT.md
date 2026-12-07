# Build audit: VIIRS-like, original (NTL4Bolivia 2.2)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · **AUDIT**

The checks that every build of this dataset must pass, and their results for version 2.2. The external audit
of the earlier packages, whose findings shaped this version, is [`AUDIT_2026-12.md`](../../AUDIT_2026-12.md).

## 1. Checks of the build

| # | check | tool | result |
|---|---|---|---|
| A1 | each unit's pixels: Earth Engine's assignment reproduced locally (five fingerprints per unit) | `pipelines/ee/membership.py` | yes |
| A2 | WorldPop 2024 in Earth Engine = the committed raster | `pipelines/ee/probes/p3_worldpop.py` | passes |
| A3 | the local engine = Earth Engine: the 1.0 statistics of the original VIIRS-like dataset (1e-9 relative, counts exact), and the minimum, maximum and SDs Earth Engine computes, every unit and year | `pipelines/originals/assemble.py` | 0 failures; SD within 9.4e-12 |
| A3b | the local engine = an independent implementation, every statistic, unit, department and year (order statistics exact; SDs and the Gini within 1e-10) | `pipelines/originals/check_zonal.py` | passes |
| A3c | every column of 1.0 has the same text in 2.2 | `pipelines/regression/v1_columns.py check` | enforced: a difference stops the build |
| A3d | the inequality engine = an independent implementation, every inequality statistic, unit, department and year (1e-10); the Gini of every zone of at most 1,500 observations = the mean absolute difference over its pairs; within + between = the total (1e-12); in 2024 every yearly-people statistic = its fixed-weight one | `pipelines/originals/check_zonal.py` | passes; max relative difference 9.8e-14 |
| A3e | every column of version 2.1 has the same text in 2.2 | `pipelines/regression/v21_columns.py check` | enforced: a difference stops the build |
| A4 | the JavaScript twin = Python | `pipelines/ee/js_parity.py` | passes (66 series-years; max relative difference 4.6e-16, tolerance 1e-12) |
| A8 | `panel.dta` = `panel.csv`, labels = the dictionary | `pipelines/stata/check_panel_dta.py` | passes |
| A9 | every number in the documents re-derived from the shipped files | `pipelines/docs/verify_claims.py` | [CLAIMS.md](CLAIMS.md) |
| A10 | the documents are what the templates and facts give | `pipelines/docs/render.py --check` | enforced: a difference fails the check |
| A11 | the evaluation reruns byte for byte, under the frozen criteria and amendment 1 | `evaluation/run.py` | the hashes of the criteria and the amendment are asserted on every run; with the 1.0 labels put back, the 2.2 results are 1.0's, byte for byte |
| A11b | the notebooks give 1.0's numbers for the two evaluated statistics | `pipelines/notebooks/check_v1.py` | enforced: a difference stops the build |
| A11c | every number of 1.0's documents and main findings is reproduced by the 2.2 files | `pipelines/docs/check_v1_claims.py` | 1,660 of 1,660 claims |
| A12 | no licence serial, absolute path or personal e-mail address in any file | `pipelines/docs/release_check.py scan` | run before SHA256SUMS are written; a finding stops the release |

## 2. The audit's findings and where they are addressed

| finding (AUDIT_2026-12.md) | in this version |
|---|---|
| F09 stale dictionary | the dictionary is generated from `pipelines/docs/variables.yaml` |
| F10 unit-trend test over-sized | small-sample correction in the validation notebooks |
| F31, F57, F58 source statements | corrected wording in DATA_GUIDE.md §5 |
| F33 LISA at chance level | two-sided permutation p with a false-discovery-rate control and the chance count, in the anomaly notebooks |
| F34 partial-r intervals | province-cluster bootstrap |
| F59 convergence across the seam | within-era σ-convergence only |
| F60 per-capita population | the population used is named |
| F61 PW growth tests | controlled for the PW mean's own initial level |

The audit judged 1.0's two headlines. The other statistics of 2.2 are checked as computations (A3, A3b, A3d); what is known about them as measures is in [QUALITY.md §2.7](QUALITY.md#27-the-statistics-that-were-not-evaluated) and, for the inequality
statistics, [INEQUALITY.md](INEQUALITY.md).
