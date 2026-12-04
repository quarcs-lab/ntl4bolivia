# NTL4Bolivia: replication kit for the reharmonized night-light panels

This kit rebuilds the two reharmonized municipal panels of NTL4Bolivia from the original data, with
one command. It then compares what you get with the published results.

- **VIIRS-like, reharmonized (v1.1.1):** `ntl-reharmonized-bolivia-adm3-viirs-like/`
- **DMSP-like, reharmonized (v1.0.1):** `ntl-reharmonized-bolivia-adm3-dmsp-like/`

Both put the two eras of their source series on one scale, so that municipal night light can be
compared from 1992 to 2024. Each package's `METHODS.md` explains how, step by step.

## What is inside

The folders mirror the NTL4Bolivia repository, so every script finds its inputs where it expects
them.

| folder | content |
|---|---|
| `rasters/` | **the original data:** 66 annual night-light GeoTIFFs of Bolivia, 1992–2024. The VIIRS-like series is from Cheng et al. (2026) and the DMSP-like series from Chiovelli et al. (2026). Each is cropped on its source's own grid, with values unchanged, and `SHA256SUMS` lists their checksums |
| `ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/` | the files the pipelines read from the published VIIRS-like panel v3.1.1: the panel, the boundaries of the 343 units, the census tables, and the folder's `SHA256SUMS` |
| `ntl-popweighted-bolivia-adm3-dmsp-like/dmsp-like-via-bolivia343-boundaries/` | the same for the published DMSP-like panel v1.0 |
| `ntl-reharmonized-bolivia-adm3-viirs-like/` | the VIIRS-like package: code (`harmonize/`), documentation, its downloaded inputs (`inputs/`: WorldPop 2024 and six monthly crops of Cheng et al.'s reconstruction) and its published outputs |
| `ntl-reharmonized-bolivia-adm3-dmsp-like/` | the DMSP-like package: code, documentation and published outputs |
| `replicate.sh` | runs both packages, then the comparison |
| `compare_outputs.py` | compares the new outputs with the published ones |

The corrected VIIRS images V\* (`outputs/rasters/` of the VIIRS-like package) are left out, because
they would push the kit over the website's 95 MB file limit. The run rebuilds them, and the
comparison checks each one against the published `outputs/SHA256SUMS`.

## Requirements

- **System:** macOS or Linux (on Windows, use WSL), with `bash` and `shasum`.
- **uv** (https://docs.astral.sh/uv/). It installs Python 3.14 and the exact package versions locked
  in each package's `uv.lock`. It needs the network once.
- **Resources:** about 8 GB of memory and 3 GB of free disk.
- **Time:** about 13 minutes on a recent laptop.

## Run

```sh
unzip ntl4bolivia_reharmonization_kit.zip
cd ntl4bolivia_reharmonization_kit
./replicate.sh
```

`replicate.sh` runs four steps:

1. **It keeps a copy of the published outputs** in `published/`.
2. **It rebuilds the VIIRS-like package** with its `run_all.sh`, in about 6 minutes with a peak
   memory of about 7 GB. Its first step checks every input against its SHA-256 and stops on any
   mismatch.
3. **It rebuilds the DMSP-like package,** in about 4 minutes. This package reads two results of the
   VIIRS-like package: its January 2017 offset and its corrected images.
4. **It compares** every new output with the published one, file by file.

**Running a package alone.** Run the VIIRS-like package first:
`cd ntl-reharmonized-bolivia-adm3-viirs-like && ./run_all.sh`. Then run the DMSP-like package the
same way. Each package's `REPLICATION.md` lists its steps and what each one reads and writes. It
also says which numbers in `METHODS.md` come from which output file.

## What to expect

- **Panels, links and the corrected images** are reproduced byte for byte with the locked versions
  on macOS (Apple silicon), where they were built.
- **JSON result files differ in their run time and versions** (`meta`). Their `results` agree:
  - in the DMSP-like package, the tree emulator adds its trees' predictions across threads in
    whichever order they finish, so a few results move in their last digits (about 1e-13);
  - the comparison accepts relative differences up to 1e-6.
- **Figures** can differ in their bytes with fonts and library versions. The comparison reports them
  but does not count them as failures.
- **On another platform,** floating-point sums and the emulator's trees can change the last digits.
  The comparison prints the largest relative difference it finds in each file.

The comparison ends with `REPRODUCED` when every panel, link table and JSON result agrees within the
tolerance, and with `NOT REPRODUCED` otherwise.

**Tested on 2026-12-03.** The kit was unzipped into an empty folder on macOS (Apple silicon) and
`./replicate.sh` was run. It took 12.8 minutes, with a peak memory of 7.3 GB, and ended with
`REPRODUCED`:

- all 31 outputs that are not JSON (panels, dictionaries, link tables, figures, the 13 corrected
  images) were byte-identical to the published ones;
- the `results` of 17 of the 19 JSON files were identical, and those of the other two differed by at
  most 2e-16 relative.

## Where the original data come from

- **The annual rasters:** `rasters/README.md` explains how they were read from the source
  collections, on each source's own grid, and `rasters/SHA256SUMS` lists their checksums.
- **The published panels:** they are built by Earth Engine scripts. The full repository,
  https://github.com/quarcs-lab/ntl4bolivia, holds their code and each panel's REPLICATION.md.
- **WorldPop and the monthly crops:** `ntl-reharmonized-bolivia-adm3-viirs-like/inputs/README.md`
  gives their sources, licences, sizes and checksums, and how to fetch them again.

## Licence and citation

Everything here is released under CC BY 4.0, and the sources keep their own terms (CC BY 4.0
throughout).

Cite the reharmonized panel you use, the published panel it starts from, and their sources:

- **The sources:** Cheng et al. (2026), *Earth System Science Data*,
  https://doi.org/10.5194/essd-18-3449-2026, and Chiovelli et al. (2026), *The Economic Journal*,
  https://doi.org/10.1093/ej/ueaf134.
- **The population weights:** WorldPop (2025), https://doi.org/10.5258/SOTON/WP00839.

Each package's README gives the full list.

Website: https://quarcs-lab.github.io/ntl4bolivia/
