# Replication

Everything in `outputs/` is rebuilt from the inputs listed in §2 by one command, `./run_all.sh`.

- **Network:** no step uses it. Nothing is downloaded and no Earth Engine call is made.
- **Determinism:** the emulator's trees are seeded (`random_state` 1) and the bootstrap is seeded
  (20261202). One source of variation remains: scikit-learn adds up the trees' predictions across
  threads in whichever order they finish. That moves the last bits of the emulator's outputs, by at
  most 3e-13 relative (§5). The panel and `links.csv`, written to 10 significant digits, are
  unaffected.

## 1. Environment

| | version |
|---|---|
| Python | 3.14.4 (`.python-version`) |
| numpy | 2.5.5 |
| pandas | 3.1.2 |
| scikit-learn | 1.9.1 |
| scipy | 1.18.1 |
| rasterio | 1.5.2 (bundled GDAL) |
| geopandas | 1.2.1 |
| shapely, pyogrio, matplotlib | pinned in `uv.lock` |

**Locking.** The environment is locked in `uv.lock` and created by `uv sync --frozen`, which
`run_all.sh` calls first. Each step's JSON records the versions it ran with (`meta`).

**Machine.** Built on macOS 26 (Apple silicon). A full run takes 4.0 minutes, with a peak memory of
3.4 GB (maximum resident set size). The emulator (step 3) takes about 2 minutes. The reharmonized
VIIRS-like product, which must be built first, takes another 6 minutes.

## 2. Inputs

The pipeline reads only files that are already in this repository. Step 1 verifies 72 of them
against their published SHA-256; a mismatch stops the run.

| input | where | checked against |
|---|---|---|
| DMSP-like annual rasters 1992–2024 (33) | `../rasters/dmsp-like/ntl_dmsplike_bolivia_{year}.tif` | `../rasters/SHA256SUMS` |
| VIIRS-like annual rasters 1992–2024 (33; 2012–2024 used) | `../rasters/viirs-like/ntl_viirslike_bolivia_{year}.tif` | `../rasters/SHA256SUMS` |
| published DMSP-like panel v1.0 (full) | `../ntl-popweighted-bolivia-adm3-dmsp-like/dmsp-like-via-bolivia343-boundaries/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv` | that folder's `SHA256SUMS` |
| unit boundaries | `…/ntl_popw_bolivia343_annual_boundaries.geojson` | same |
| census benchmarks (electricity, population) | `…/bolivia343_census_benchmarks.csv` | same |
| census household-asset index | `…/bolivia343_census_assets.csv` | same |
| published VIIRS-like panel v3.1.1 (for the brightness fifths) | `../ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv` | that folder's `SHA256SUMS` |
| WorldPop 2024, Bolivia, 3″ | `../ntl-reharmonized-bolivia-adm3-viirs-like/inputs/worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif` | the SHA-256 in step 1 and in that folder's `inputs/README.md` |

**From the reharmonized VIIRS-like product** (`../ntl-reharmonized-bolivia-adm3-viirs-like/`),
two more files are read. Build it first.

- **The January 2017 offset c0:** its `outputs/validation/s2_step2017.json`. Step 3 asserts that
  the JSON's value equals the constant `C0` in `harmonize/common.py`.
- **Its corrected rasters V\*:** its `outputs/rasters/ntl_viirslike_vstar_bolivia_{2014..2024}.tif`,
  for exploration x1 only. x1 records their SHA-256.

**Where the inputs come from:** `../rasters/README.md` describes how the rasters were fetched from
the Earth Engine assets, on each asset's own grid. Each published panel's REPLICATION.md describes
how it was built. The VIIRS-like product's `inputs/README.md` gives WorldPop's source and how to
fetch it again.

## 3. Commands

```sh
cd ntl-reharmonized-bolivia-adm3-viirs-like && ./run_all.sh && cd ..   # if its outputs are not there
cd ntl-reharmonized-bolivia-adm3-dmsp-like
./run_all.sh            # all steps, then outputs/SHA256SUMS
```

**Running one step.** Each step can also be run alone, in this order. A step reads the previous
steps' files in `work/` and `outputs/`.

| order | command | needs | writes |
|---|---|---|---|
| 1 | `uv run python harmonize/s1_inputs_and_weights.py` | inputs | `work/zonal_weights_30s.npz`, `work/pw_weights_30s.npz`, `work/s1_reproduction.csv`, `s1_inputs_and_weights.json` |
| 2 | `uv run python harmonize/s0_diagnose.py` | step 1 | `s0_diagnose.json` |
| 3 | `uv run python harmonize/s2_repair2009.py` | step 1 | `work/dmsp_2009_repaired.tif`, `s2_repair2009.json` |
| 4 | `uv run python harmonize/s3_emulator.py` | step 1, c0 | `work/emulated/derived_hat_2013.tif`, `work/emulated/unit_2013.csv`, `work/emulator_unit_errors.csv`, `work/offset_transfer.csv`, `s3_emulator.json` |
| 5 | `uv run python harmonize/s4_link.py` | steps 1, 3 | `links.csv`, `work/noise_residuals.csv`, `s4_link.json` |
| 6 | `uv run python harmonize/s5_products.py` | steps 2–4 | `outputs/panel/*`, `s5_products.json` |
| 7 | `uv run python harmonize/s6_validate.py` | step 5 | `s6_validate.json`, `outputs/figures/*.png` |
| 8 | `uv run python harmonize/explore/x1_step2017_options.py` | step 1, V\* | `explore_x1_step2017_options.json` |
| 9 | `uv run python harmonize/explore/x2_emulator_forward.py` | step 1 | `explore_x2_emulator_forward.json` |

**File locations.** JSON files and `links.csv` are in `outputs/validation/`. `work/` holds
intermediate files (about 8 MB) and is git-ignored.

## 4. Where each number comes from

Every number in METHODS.md is read from a step's JSON under `outputs/validation/`, from `links.csv`,
or from the panel:

| METHODS | file | keys |
|---|---|---|
| §2 diagnosis | `s0_diagnose.json` | `pixels`, `agreement`, `municipal_by_fifth`, `dark_units_by_fifth`, `gap_2009`, `derived_2017`, `dmsp_noise_exploratory` |
| §3 reproduction | `s1_inputs_and_weights.json` | `ntl_sum_all`, `ntl_pw_mean_all`, `population`, `n_px_lit_w_all` |
| §4.1 2009 repair | `s2_repair2009.json` | `effect_2009`, `TC1` |
| §4.2 offset transfer | `s3_emulator.json`, `s5_products.json` | `offset_transfer_national_S`; `adj_2017_national_sum`, `adj_2017_by_fifth_median` |
| §4.2, M04 alternatives | `explore_x1_step2017_options.json` | `none`, `vstar`, `offset` |
| §5 emulator | `s3_emulator.json`, `explore_x2_emulator_forward.json` | `tasks`, `sigma2_emu`, `application`; `isotonic`, `trees` |
| §6 link | `s4_link.json`, `links.csv` | `S`, `PW` (identified, raw links, `sigma2_eps`, `tau2`, `beta`, posterior summaries) |
| §7 products | `s5_products.json` | `missing_unit_years`, `era1_prior_unit_years`, `national` |
| §8 validation | `s6_validate.json` | `tests`, `seam`, `step_2016_2017`, `kappa`, `link_calibration`, `noise_calibration`, `external`, `reported` |

**Provenance in each JSON.** The `meta` block holds:

- the run time (UTC);
- the versions;
- the SHA-256 of every input the step read.

`s6_validate.json` also holds the SHA-256 of PREREGISTRATION.md as it stood when the tests ran.

## 5. Check of a clean rebuild

On 2026-12-03 `work/` and `outputs/` were deleted and `./run_all.sh` was run from scratch: 243 s
wall time, peak memory 3.4 GB, exit code 0. The result was compared with the outputs of the
original runs, which were kept aside:

| compared | result |
|---|---|
| panel, dictionary, `links.csv`, figures 1, 3, 4 | **byte-identical** |
| figure 2 | differs: two annotations were moved between the runs (CHANGELOG §5) |
| `work/`: weights, the repaired 2009 image, the emulated 2013 image, the noise residuals (6 files) | **byte-identical** |
| `work/`: `emulated/unit_2013.csv`, `emulator_unit_errors.csv`, `offset_transfer.csv` | differ by at most 3.1e-13 relative |
| `results` of `s0`, `s2` and `explore_x2` | **identical** |
| `results` of `s1` | identical except `inputs_checked`, 71 → 72 (the corrected count; CHANGELOG §5) |
| `results` of `s3`, `s4`, `s5`, `s6` and `explore_x1` | differ by at most 7.6e-14 relative |

**Why the emulator's outputs move in the last bits.** The trees are fitted deterministically from
the seed. When they predict, scikit-learn (`n_jobs` = −1) adds the 60 trees' predictions across
threads in whichever order they finish. The full-precision CSV files and the JSON summaries show
the resulting differences of order 1e-13. The 32-bit emulated image and the 10-digit panel do not.
No number in the documentation changes.

The JSON `meta` blocks also differ in their run times, and they now record the scipy and
scikit-learn versions.

## 6. Verifying a copy

```sh
cd outputs && shasum -a 256 -c SHA256SUMS
```

**What to expect after a rebuild:**

- **The JSON files differ:** they carry the run time.
- **Everything else should match byte for byte** on the same platform and versions, except the
  emulator's full-precision outputs. They can differ by about 1e-13 relative between runs, even on
  one machine (§5).
- **On another platform or library version,** results may differ in the last digits. Three places
  are most exposed:
  - the emulator's trees (scikit-learn's implementation and threading);
  - the Gaussian blurs of the features;
  - the order of floating-point sums.

  The comparison that matters is then the `results` blocks of the JSON files and the panel's
  values.
