# Build audit: VIIRS-like, original, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · **AUDIT**

The checks that every build of this dataset must pass, and their results for version 1.0. The external audit
of the earlier packages, whose findings shaped this version, is [`AUDIT_2026-12.md`](../../AUDIT_2026-12.md).

## 1. Checks of the build

| # | check | tool | result |
|---|---|---|---|
| A1 | each unit's pixels: Earth Engine's assignment reproduced locally (five fingerprints per unit) | `pipelines/ee/membership.py` | yes |
| A2 | WorldPop 2024 in Earth Engine = the committed raster | `pipelines/ee/probes/p3_worldpop.py` | passes |
| A3 | Earth Engine = local twin, every value of the original VIIRS-like datasets (1e-9 relative, counts exact) | `pipelines/originals/assemble.py` | 0 failures |
| A4 | the JavaScript twin = Python | `pipelines/ee/js_parity.py` | passes (66 series-years; max relative difference 4.6e-16, tolerance 1e-12) |
| A8 | `panel.dta` = `panel.csv`, labels = the dictionary | `pipelines/stata/check_panel_dta.py` | passes |
| A9 | every number in the documents re-derived from the shipped files | `pipelines/docs/verify_claims.py` | [CLAIMS.md](CLAIMS.md) |
| A10 | the documents are what the templates and facts give | `pipelines/docs/render.py --check` | enforced: a difference fails the check |
| A11 | the evaluation reruns byte for byte, under the frozen criteria | `evaluation/run.py` | the criteria's hash is asserted on every run; a rerun gave identical bytes for 1.0 |
| A12 | no licence serial, absolute path or personal e-mail address in any file | `pipelines/docs/release_check.py scan` | run before SHA256SUMS are written; a finding stops the release |

## 2. The audit's findings and where they are addressed

| finding (AUDIT_2026-12.md) | in this version |
|---|---|
| F09 stale dictionary | the dictionary is generated from `pipelines/docs/variables.yaml` |
| F10 unit-trend test over-sized | small-sample correction in the validation notebook |
| F31, F57, F58 source statements | corrected wording in DATA_GUIDE.md §5 |
| F33 LISA at chance level | two-sided permutation p with a false-discovery-rate control and the chance count, in the anomaly notebook |
| F34 partial-r intervals | province-cluster bootstrap |
| F59 convergence across the seam | within-era σ-convergence only |
| F60 per-capita population | the population used is named |
| F61 PW growth tests | controlled for the PW mean's own initial level |
