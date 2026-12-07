# NTL4Bolivia 2.2: replication kit

This kit rebuilds the six NTL4Bolivia 2.2 datasets and their evaluation with one command, and compares every output
with the published one. It ends with **REPRODUCED** or **NOT REPRODUCED**.

The four annual datasets are `{viirs-like,dmsp-like}-{original,reharmonized}`, every year 1992–2024; the two
monthly datasets are `viirs-like-monthly-{original,reharmonized}`, every month from April 1992 to December 2024. All
six are version 2.2, night light for Bolivia's 343 municipalities and indigenous territories, each with many zonal
statistics (the plain mean, the population-weighted mean, percentiles, the spread, lit shares, and since 2.2 the
inequality of light inside each unit) (https://quarcs-lab.github.io/ntl4bolivia/).

## What it rebuilds, and from what

The Earth Engine step (zonal reductions of the source rasters over the 343 units) is not rerun: its results are
cached in `datasets/_shared/ee_exports/`, with the pixel rasters it used (`datasets/_shared/rasters/`). Everything
after it is rebuilt: the census and atlas benchmarks; the two original datasets, every statistic from the local zonal
engine and its inequality statistics (checked against Earth Engine's cached reductions and against independent
implementations); the
reharmonization of both series (links, sensitivities, the two reharmonized datasets from the two link families, and
their pixel rasters); the evaluation against its frozen criteria and amendment 1; the two monthly datasets (the
original monthly panel from the monthly reductions and rasters, its independent check, the frozen seam check of
amendment 2, the monthly reharmonization and its seam); the dictionaries; the Stata files (if Stata is installed);
the executed notebooks; every document and the check of every number in it; the checks that every column, notebook
number and document claim of NTL4Bolivia 1.0 is reproduced, and that every column of 2.1 is unchanged; and the
checksums.

The checks against 1.0 read fingerprints frozen from the 1.0 release (`pipelines/regression/v1_columns.sha256`,
`pipelines/notebooks/v1_notebooks.sha256`, `pipelines/docs/v1_claims.json`, `evaluation/amendments/`), and the check
against 2.1 reads `pipelines/regression/v21_columns.sha256`, frozen from the tag `v2.1`: the kit needs no git and no
earlier release.

## What is inside

The folders mirror the NTL4Bolivia repository, so every script finds its inputs where it expects them.

| folder | content |
|---|---|
| `rasters/` | **the original data:** 66 annual night-light GeoTIFFs of Bolivia, 1992–2024: VIIRS-like (Cheng et al. 2026) and DMSP-like (Chiovelli et al. 2026), cropped on the source's own grid, values unchanged; and the checksums of the 393 monthly VIIRS-like GeoTIFFs, which `fetch_monthly.py` fetches |
| `datasets/_shared/` | the cached Earth Engine reductions of the annual datasets (`ee_exports/`; the monthly ones, 108 MB, are fetched), the shared rasters (unit labels, water, salt, WorldPop 2024 on the light grids; WorldPop 2015–2023, about 120 MB, is fetched), the membership exceptions; and the published shared tables |
| `datasets/<id>/` | the six datasets as published (the run rebuilds them). Left out: the reharmonized pixel rasters (`rasters/mean/`, `rasters/pw/`, about 100 MB), which the run rebuilds and the comparison checks against their published SHA-256; and the two monthly panels (`data/panel.csv`, `data/panel.dta`, about 280 MB), which `fetch_monthly.py` fetches |
| `evaluation/` | the frozen criteria (`CRITERIA.md`, `criteria.yaml`, `criteria.lock`), amendments 1 and 2 (`amendments/`, read by `lock.py`), the code (`run.py`, and `monthly.py` for the monthly seam check) and the published results |
| `pipelines/` | the code (`run_all.sh`), its locked environment (`uv.lock`), the inputs of the benchmarks (INE tables, SDSN atlas, boundaries), the recorded results of the Earth Engine checks and the 1.0 fingerprints |
| `legacy/` | the six files of the legacy packages that the run reads |
| `replicate.sh` | fetches the large files, runs the pipeline, then the comparison |
| `fetch_monthly.py` | fetches the large files: the 393 monthly rasters and the 18 yearly WorldPop rasters of 2015–2023 from the repository at the tag `v2.2`, the monthly reductions and the published monthly panels from the website's downloads; it checks each against the kit's `SHA256SUMS` |
| `compare_outputs.py` | compares the new outputs with the published ones |
| `LICENSE` | the legal code of CC BY 4.0, the licence of everything in the kit |

## Requirements

- **System:** macOS or Linux (on Windows, use WSL), with `bash`.
- **uv** (https://docs.astral.sh/uv/). It installs Python and the exact package versions locked in
  `pipelines/uv.lock`; it needs the network once.
- **Stata 14 or later** (optional), for `panel.dta` and `codebook.pdf`: set `STATA` to the `stata-se` or `stata-mp`
  binary if it is not found. Without Stata the published `.dta` files are kept and reported as such.
- **Network:** `fetch_monthly.py` downloads about 520 MB once (GitHub and the website).
- **Resources:** about 8 GB of memory and 2.5 GB of free disk; several hours (last section).

## Run

```sh
unzip ntl4bolivia-2.2-replication-kit.zip
unzip ntl4bolivia-2.2-replication-kit-inputs.zip     # the input data, into the same folder
cd ntl4bolivia-2.2-replication-kit
bash replicate.sh
```

`replicate.sh` first fetches the large files (`fetch_monthly.py`), keeps a copy of the published outputs in
`published/`, then runs
`pipelines/run_all.sh --downstream`, renders the documents and dictionaries once more with `--check`, and runs
`compare_outputs.py`.

## What to expect

Every file listed in the `SHA256SUMS` of the six datasets and of `datasets/_shared/`, the evaluation's results,
`FINDINGS.md` and the pipeline's recorded results (`pipelines/**/results/*.json`) are compared:

- **byte-identical:** the panels, aggregates, links, dictionaries, notebooks, evaluation results, the reharmonized
  pixel rasters and most of the pipeline's results;
- **time stamps only:** `panel.dta` and `codebook.pdf` carry the time they were written (the pipeline checks the
  `.dta`'s values against the CSV, `check_panel_dta.py`), and so do the lines of `SHA256SUMS` that list them; the
  pipeline's results record when they were written (`written_utc`);
- **re-derived, unchanged:** the documents, dictionaries and claims files, and the main findings. The renderers write
  only the files whose text changes, so a document rendered again from the rebuilt results, and identical, keeps its
  time stamp; every number in the documents is also re-derived (`docs/verify_claims.py`). The common fifths of
  `_shared/units.csv` are frozen since 1.0: the run recomputes them and stops if they differ;
- **kept:** the inputs `_shared/ee_exports`, `_shared/rasters`, `_shared/membership` and `_shared/boundaries` are read,
  not rebuilt, and the results of the steps `--downstream` does not repeat (the Earth Engine probes and checks) are
  kept; all are compared with the published files.

The legacy pixel arrays (117 MB) are not in the kit, so the regression gate (`reharmonize/gate.py`, which shows that
the ported code with the legacy options gives the legacy links) prints `skipped` and keeps its recorded result.

## Rerunning Earth Engine

To rerun the reductions themselves (`run_all.sh --ee`), clone the repository (https://github.com/quarcs-lab/ntl4bolivia);
it needs an Earth Engine account and WorldPop's 2024 raster (`pipelines/inputs/worldpop/`). Each dataset's
`REPLICATION.md` describes the levels R0–R3.

## Resources and time

Measured for 2.0 (the four annual datasets) on 2026-12-05 from an empty folder, on a Mac (Intel, 20 threads) with
Stata installed, twice: **70 and 81 minutes**, peak memory **7.0 GB**, and 1.1 GB of disk once run (most of it the
Python environment). The reharmonization and the independent check of the zonal engine take most of the time. The
monthly datasets of 2.1 add the same two steps for 393 months, which take several hours more. The 2.0 result:

```
== 735 published files compared
    217  byte-identical, rebuilt by the run
     71  re-derived by the run and unchanged (documents, dictionaries, claims, units.csv)
      0  equal in values (CSV/JSON, 1e-9)
     27  time stamps only (panel.dta, codebook.pdf, their SHA256SUMS lines; written_utc of results)
    420  inputs and results of steps not repeated, equal to the published files (and Stata's without Stata)
      0  NOT REBUILT
      0  DIFFERENT
      0  MISSING
  results of steps --downstream does not repeat, kept as published: ee_rh_check.json, js_parity.json, js_parity_stats.json, p1_membership.json, p3_worldpop.json, p4_salt.json, p5_jrc_nodata.json, p6_reducers.json, gate.json

REPRODUCED
```

The 217 byte-identical files include the 132 reharmonized pixel rasters; the 27 with time stamps only are the
`panel.dta`, `codebook.pdf` and `SHA256SUMS` of each dataset and 15 results of the reharmonization (`written_utc`).

Licence: CC BY 4.0 for everything in the kit, data, documents and code (`LICENSE`). Cite the dataset you use, the
statistic and the version (2.2; see each dataset's `CITATION.cff`).
