# NTL4Bolivia 1.0: replication kit

This kit rebuilds the eight NTL4Bolivia 1.0 datasets and their common evaluation with one command, and compares
every output with the published one. It ends with **REPRODUCED** or **NOT REPRODUCED**.

The eight datasets are `{viirs-like,dmsp-like}-{original,reharmonized}-{mean,pw}`: night light for Bolivia's 343
municipalities and indigenous territories, 1992–2024 (https://quarcs-lab.github.io/ntl4bolivia/).

## What it rebuilds, and from what

The Earth Engine step (zonal reductions of the source rasters over the 343 units) is not rerun: its results are
cached in `datasets/_shared/ee_exports/`, with the pixel rasters it used (`datasets/_shared/rasters/`). Everything
after it is rebuilt: the census and atlas benchmarks, the four original datasets (with a local twin of every Earth
Engine reduction), the reharmonization of both series (links, sensitivities, the pixel rasters), the evaluation
against its frozen criteria, the dictionaries, the Stata files (if Stata is installed), the executed notebooks,
every document, the check of every number in the documents, and the checksums.

## What is inside

The folders mirror the NTL4Bolivia repository, so every script finds its inputs where it expects them.

| folder | content |
|---|---|
| `rasters/` | **the original data:** 66 annual night-light GeoTIFFs of Bolivia, 1992–2024: VIIRS-like (Cheng et al. 2026) and DMSP-like (Chiovelli et al. 2026), cropped on the source's own grid, values unchanged |
| `datasets/_shared/` | the cached Earth Engine reductions (`ee_exports/`), the shared rasters (unit labels, water, salt, WorldPop 2024 on the light grids), the membership exceptions; and the published shared tables |
| `datasets/<id>/` | the eight datasets as published (the run rebuilds them). The reharmonized pixel rasters (`rasters/`, about 100 MB) are left out: the run rebuilds them and the comparison checks each against its published SHA-256 |
| `evaluation/` | the frozen criteria (`CRITERIA.md`, `criteria.yaml`, `criteria.lock`), the code and the published results |
| `pipelines/` | the code (`run_all.sh`), its locked environment (`uv.lock`), the inputs of the benchmarks (INE tables, SDSN atlas, boundaries) and the recorded results of the Earth Engine checks |
| `legacy/` | the six files of the legacy packages that the comparisons read |
| `replicate.sh` | runs the pipeline, then the comparison |
| `compare_outputs.py` | compares the new outputs with the published ones |
| `LICENSE` | the legal code of CC BY 4.0, the licence of everything in the kit |

## Requirements

- **System:** macOS or Linux (on Windows, use WSL), with `bash`.
- **uv** (https://docs.astral.sh/uv/). It installs Python and the exact package versions locked in
  `pipelines/uv.lock`; it needs the network once.
- **Stata 14 or later** (optional), for `panel.dta` and `codebook.pdf`: set `STATA` to the `stata-se` or `stata-mp`
  binary if it is not found. Without Stata the published `.dta` files are kept and reported as such.
- **Resources:** about 8 GB of memory and 1.5 GB of free disk; about half an hour (last section).

## Run

```sh
unzip ntl4bolivia-1.0-replication-kit.zip
cd ntl4bolivia-1.0-replication-kit
bash replicate.sh
```

`replicate.sh` first keeps a copy of the published outputs in `published/`, then runs
`pipelines/run_all.sh --downstream`, renders the documents and dictionaries once more with `--check`, and runs
`compare_outputs.py`.

## What to expect

Every file listed in a dataset's `SHA256SUMS`, the evaluation's results and `FINDINGS.md` is compared:

- **byte-identical:** the panels, dictionaries, documents, notebooks, evaluation results and the reharmonized pixel
  rasters;
- **time stamps only:** `panel.dta` and `codebook.pdf` carry the time they were written; the pipeline checks the
  `.dta`'s values against the CSV (`check_panel_dta.py`);
- **re-rendered, unchanged:** the documents, dictionaries and claims files. The renderers write only the files whose
  text changes, so a document rendered again from the rebuilt results, and identical, keeps its time stamp; every
  number in the documents is also re-derived (`docs/verify_claims.py`);
- **inputs:** `_shared/ee_exports`, `_shared/rasters`, `_shared/membership` and `_shared/boundaries` are read, not
  rebuilt; they are compared with their published checksums.

The legacy pixel arrays (117 MB) are not in the kit, so the regression gate (`reharmonize/gate.py`, which shows that
the ported code with the legacy options gives the legacy links) prints `skipped` and keeps its recorded result.

## Rerunning Earth Engine

To rerun the reductions themselves (`run_all.sh --ee`), clone the repository (https://github.com/quarcs-lab/ntl4bolivia);
it needs an Earth Engine account and WorldPop's 2024 raster (`pipelines/inputs/worldpop/`). Each dataset's
`REPLICATION.md` describes the levels R0–R3.

## Resources and time

Measured on 2026-12-04 from an empty folder, on a Mac (Intel, 20 threads) with Stata installed: **28 minutes**,
peak memory **6.9 GB**, and 1.1 GB of disk once run (most of it the Python environment). The reharmonization takes
most of the time. The result:

```
== 717 published files compared
    217  byte-identical, rebuilt by the run
    131  re-rendered by the run and unchanged (documents, dictionaries, claims)
      0  equal in values (CSV/JSON, 1e-9)
     24  time stamps only (panel.dta, codebook.pdf and their SHA256SUMS lines)
    345  inputs, not rebuilt, equal to the published files (and the Stata files without Stata)
      0  NOT REBUILT
      0  DIFFERENT
      0  MISSING

REPRODUCED
```

Licence: CC BY 4.0 for everything in the kit, data, documents and code (`LICENSE`). Cite the dataset you use (see
each dataset's `CITATION.cff`).
