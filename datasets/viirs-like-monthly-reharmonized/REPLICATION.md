# Replication guide: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · **REPLICATION** · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Levels at a glance

| level | what it reproduces | needs | time |
|---|---|---|---|
| R0 | the files are the ones released | `shasum` | seconds |
| R1 | every number in the documents | Python (uv) | a minute |
| R2 | everything after Earth Engine: panel, aggregates, links, Stata file, documents, the seam check | Python (uv), Stata for the `.dta` | an hour or more (the emulator and 393 months) |
| R3 | the Earth Engine reductions, the flags and the monthly rasters | an Earth Engine account with access to the project's assets | hours (393 months) |

## 2. Software

As for the annual datasets ([annual REPLICATION §2](../viirs-like-reharmonized/REPLICATION.md#2-software)): Python ≥ 3.12 with
uv (versions locked in `pipelines/uv.lock`), Stata 14 or later for `panel.dta` and `codebook.pdf` only, and for R3
the `earthengine-api` and Node 18+.

## 3. Commands

From the repository root:

```sh
# R0: integrity
cd datasets/viirs-like-monthly-reharmonized && shasum -a 256 -c SHA256SUMS && cd ../..

# R1: the claims
cd pipelines && uv run python docs/verify_claims.py viirs-like-monthly-reharmonized

# R2: everything after Earth Engine (no credentials), as run_all.sh --downstream does for every dataset
uv run python originals/assemble_monthly.py            # the original monthly panel, checked against Earth Engine
uv run python originals/check_zonal_monthly.py         # the engines against independent implementations (hours)
uv run python originals/monthly_vs_annual.py           # the months against the annual dataset (descriptive)
uv run python ../evaluation/monthly.py                 # the frozen seam check (amendment 2)
cd reharmonize
uv run --project .. python run_viirs.py --monthly      # the links of both families, on the yearly means
uv run --project .. python assemble_rh_monthly.py      # this dataset, with its gates
uv run --project .. python seam_stats_monthly.py       # the seam after reharmonization (descriptive)
cd ..
uv run python regression/v21_columns.py check         # every column of 2.1, unchanged
uv run python stata/build_dta.py viirs-like-monthly-reharmonized
uv run python notebooks/build_inequality.py --dataset viirs-like-monthly-reharmonized
uv run python docs/render.py

# R3: Earth Engine (needs `earthengine authenticate`)
uv run python ../rasters/fetch_rasters.py --monthly    # the monthly images over Bolivia
uv run python ee/originals.py --monthly                # Earth Engine's reductions of every month
uv run python ee/flags_monthly.py                      # the cloud and fire flags
uv run python ee/js_parity.py --monthly                # the JavaScript twin on a sample of months
uv run python originals/provenance_monthly.py          # the asset against HKU's files, on a sample of months
uv run python ee/reharmonized_ee.py check-monthly      # the reharmonized images built in Earth Engine
```

## 4. What to expect

- Panel and aggregates: identical CSV bytes. The zonal engine and the inequality engine are exact and deterministic;
  the inequality columns are written to 6 significant digits.
- The Earth Engine reductions (`datasets/_shared/ee_exports/viirs-like-monthly/`) are compared value by value with fresh
  ones and with the local engine (counts exactly; values within 1e-12 or 1e-9, relative).
- The links: identical bytes (the emulator is deterministic). The engine's results per month are cached in
  `pipelines/work/monthly/rh/`, so a rerun resumes.
- The Stata file and the codebook PDF differ in their time stamps only.

## 5. Where things are

| what | where |
|---|---|
| the dataset registry, the months and the statistics | `pipelines/registry.py` |
| the monthly rasters and their fetcher | `rasters/viirs-like-monthly/`, `rasters/fetch_rasters.py` |
| the original monthly dataset and its checks | `pipelines/originals/assemble_monthly.py`, `check_zonal_monthly.py`, `provenance_monthly.py`, `monthly_vs_annual.py` |
| the flags | `pipelines/ee/flags_monthly.py` |
| the seam check (amendment 2) | `evaluation/monthly.py`, `evaluation/amendments/2026-12-06-monthly.yaml`, `evaluation/MONTHLY.md` |
| the reharmonization | `pipelines/reharmonize/run_viirs.py --monthly`, `monthly_rh.py`, `assemble_rh_monthly.py`, `seam_stats_monthly.py` |
| the inequality engine and its independent check | `pipelines/lib/inequality.py`, `pipelines/lib/inequality_ref.py` |
| the documents | `pipelines/docs/templates/monthly/` (and `templates/INEQUALITY.md.j2`), `facts.py`, `render.py`, `verify_claims.py` |
