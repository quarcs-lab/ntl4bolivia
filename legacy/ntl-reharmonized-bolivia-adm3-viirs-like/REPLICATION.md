# Replication

Everything in `outputs/` is rebuilt from the inputs listed in §2 by one command, `./run_all.sh`.

- **Network:** no step uses it, and no Earth Engine call is made. v1.1's two downloaded inputs were
  fetched once, before the pipeline ran, and are kept in `inputs/` (§2).
- **Determinism:** every random draw is seeded (20261202), and the computations are otherwise
  deterministic.

## 1. Environment

| | version |
|---|---|
| Python | 3.14.4 (`.python-version`) |
| numpy | 2.5.5 |
| pandas | 3.1.2 |
| rasterio | 1.5.2 (bundled GDAL) |
| geopandas | 1.2.1 |
| shapely, pyogrio, matplotlib | pinned in `uv.lock` |

**Locking.** The environment is locked in `uv.lock` and created by `uv sync --frozen`, which
`run_all.sh` calls first. Each step's JSON records the versions it ran with (`meta`).

**Machine.** Built on macOS 26 (Apple silicon). A full run of v1.1 takes 6.0 minutes, with a peak
memory of 7.3 GB (maximum resident set size). The emulator (step 3) and the operator (step 4) take
about 2 minutes each.

## 2. Inputs

The pipeline reads only files that are already in this repository. Each one is verified against its
published or recorded SHA-256 (step 1; step 7 for the monthly crops). A mismatch stops the run.

| input | where | checked against |
|---|---|---|
| VIIRS-like annual rasters 1992–2024 (33) | `../rasters/viirs-like/ntl_viirslike_bolivia_{year}.tif` | `../rasters/SHA256SUMS` |
| DMSP-like annual rasters 1992–2024 (33; 1993–2013 used) | `../rasters/dmsp-like/ntl_dmsplike_bolivia_{year}.tif` | `../rasters/SHA256SUMS` |
| published panel v3.1.1 (full) | `../ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv` | that folder's `SHA256SUMS` |
| unit boundaries | `…/ntl_popw_bolivia343_annual_boundaries.geojson` | same |
| census benchmarks (electricity, population) | `…/bolivia343_census_benchmarks.csv` | same |
| census household-asset index | `…/bolivia343_census_assets.csv` | same |
| v1.1: WorldPop 2024, Bolivia, 3″ | `inputs/worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif` | the SHA-256 in step 1 and in `inputs/README.md` |
| v1.1: Cheng et al.'s monthly reconstruction, Jan–Mar 2011 and 2012 (6 crops) | `inputs/cheng_monthly/cheng_simulated_bolivia_YYYYMM.tif` | `inputs/cheng_monthly/SHA256SUMS` |

**Where the rasters come from:** `../rasters/README.md` describes how the rasters were fetched from
the Earth Engine assets, on each asset's own grid, with no resampling. **Where the panel comes
from:** its own REPLICATION.md describes how the published panel was built. **Where v1.1's
downloads come from:** `inputs/README.md` gives their sources, licences, sizes and checksums, and
the commands to fetch them again.

## 3. Commands

```sh
cd ntl-reharmonized-bolivia-adm3-viirs-like
./run_all.sh            # all steps, then outputs/SHA256SUMS
```

**Running one step.** Each step can also be run alone, in this order. A step reads the previous
steps' files in `work/` and `outputs/`.

| order | command | needs | writes |
|---|---|---|---|
| 1 | `uv run python harmonize/s1_inputs_and_weights.py` | inputs | `work/zonal_weights_15s.npz`, `work/pw_weights_15s.npz`, `work/s1_reproduction.csv`, `s1_inputs_and_weights.json` |
| 2 | `uv run python harmonize/s0_diagnose.py` | step 1 | `s0_diagnose.json` |
| 3 | `uv run python harmonize/s2_step2017.py` | step 1 | `work/vstar/vstar_{2012..2024}.tif`, `s2_step2017.json` |
| 4 | `uv run python harmonize/s3_emulator.py` | step 1 | `work/emulated/recon_hat_{2012,2013}.tif`, `work/emulator_unit_errors.csv`, `s3_emulator.json` |
| 5 | `uv run python harmonize/s4_operator.py` | steps 2, 3 | `work/a/a_{2012..2024}.tif`, `s4_operator.json` |
| 6 | `uv run python harmonize/s5_products.py` | steps 2–4 | `outputs/panel/*`, `outputs/rasters/*`, `links.csv`, `preregistered_products.csv`, `s5_products.json` |
| 7 | `uv run python harmonize/s6_validate.py` | step 5 | `s6_validate.json`, `outputs/figures/fig1…fig6_*.png` |
| 8 | `uv run python harmonize/s7_cheng_monthly.py` | steps 1, 3; `inputs/cheng_monthly/` | `s7_cheng_monthly.json`, `outputs/figures/fig7_cheng_monthly_check.png` |
| 9 | `uv run python harmonize/explore/x1_floor.py` | step 2 | `explore_x1_floor.json` |
| 10 | `uv run python harmonize/explore/x2_twoscale.py` | step 4 | `explore_x2_twoscale.json` |

**File locations.** JSON files are in `outputs/validation/`. `work/` holds intermediate files
(about 110 MB) and is git-ignored.

## 4. Where each number comes from

Every number in METHODS.md is read from a step's JSON under `outputs/validation/`, from `links.csv`,
or from the panel. The JSON key names follow the METHODS sections:

| METHODS | file | keys |
|---|---|---|
| §2 diagnosis | `s0_diagnose.json` | `agreement`, `calibration_by_*`, `dmsp2013_by_viirs2013`, `municipal_seam_by_fifth` |
| §3 reproduction | `s1_inputs_and_weights.json` | `ntl_sum_all`, `ntl_sum_lit_all`, `n_px_lit_w_all`, `n_px_valid_w`; v1.1 `ntl_pw_mean_all`, `population` |
| §4 2017 step, floor | `s2_step2017.json` | `bins`, `identification_bins`, `c0`, `c0_cross_fitted`, `common_floor`, `kappa*`, `fifth_tests` |
| §4.5 floor grid | `explore_x1_floor.json` | `floors` |
| §5 emulator | `s3_emulator.json` | `selected`, `tuning`, `test_selected_2011`, `bars`, `amendment_1_within_F18`, `application` |
| §6 operator | `s4_operator.json`, `explore_x2_twoscale.json` | `kernel`, `grid_mse`, `in_sample_2013`, `out_of_sample_2012`, `bars`, `national_totals` |
| §5.5 check CM (v1.1) | `s7_cheng_monthly.json` | `CM1`, `median_abs_error_*`, `corr_p_a`, `by_fifth`, `national`, `sanity` |
| §7 link | `s5_products.json`, `links.csv` | `link`, `link_diagnostics`, `missing_unit_years`, `national`; v1.1 `link_pw`, `missing_unit_years_pw` |
| §8 validation | `s6_validate.json` | `tests`, `seam`, `step_2016_2017`, `synthetic_backcast`, `link_calibration`, `external`, `by_fifth`, `jaccard`; v1.1 `pw` |

**Provenance in each JSON.** The `meta` block holds:

- the run time (UTC);
- the versions;
- the SHA-256 of every input the step read.

`s6_validate.json` also holds the SHA-256 of PREREGISTRATION.md as it stood when the tests ran.

## 5. Check of a clean rebuild

### v1.1

On 2026-12-03 `work/` and `outputs/` were deleted again and `./run_all.sh` was run from scratch:
361 s wall time, peak memory 7.3 GB, exit code 0.

**Against the runs before the rebuild:**

- every file in `work/` (32) is byte-identical;
- 23 of 35 output files are byte-identical;
- the step JSON files differ only in their run time;
- figure 6 differs, because its title and y label were corrected between the two runs.

**Against v1.0 as committed** (git `8d59352`):

| compared | result |
|---|---|
| figures 1–5, V\* rasters, `preregistered_products.csv` | **byte-identical** |
| panel: v1.0's 28 columns, every row | **identical**; 12 columns added after them |
| dictionary: v1.0's 28 rows | **identical**; 12 rows added |
| `links.csv`: v1.0's 14 columns | **identical**; 8 `pw_*` columns added |
| `results` of the v1.0 step JSON files | **identical**, except as below |

The exceptions are all expected:

- `s1` `inputs_checked`: 70 → 71 (WorldPop);
- `s6` `tests`: v1.1's tests added, every v1.0 entry unchanged;
- `s6` `preregistration_sha256`: Amendment 3 was appended;
- new keys: `s1` `ntl_pw_mean_all`, `population`; `s5` `link_pw`, `missing_unit_years_pw`; `s6` `pw`.

### v1.0

On 2026-12-03 `work/` and `outputs/` were deleted and `./run_all.sh` was run from scratch: 339 s
wall time, exit code 0. The result was compared with the outputs of the original runs, which were
kept aside:

| compared | files | result |
|---|---|---|
| panel, dictionary, links, products A/B, V\* rasters, figures | 22 | **byte-identical** |
| intermediate files in `work/` (weights, V\*, emulated images, A, unit errors) | all | **byte-identical** |
| `results` blocks of the 9 step JSON files | 9 | **identical**, except one key (below) |

**The one difference.** In `s6_validate.json`, `preregistration_sha256` changed from `be925135…` to
`055d7018…`. This is expected: the wording erratum to Amendment 2 was appended to
PREREGISTRATION.md between the two runs. The JSON `meta` blocks differ only in their run times.

**After the check,** one annotation in figure 2 was moved, so it no longer overlaps the lines, and
step 6 was rerun. The figure's checksum in `outputs/SHA256SUMS` is the new one, and nothing else
changed.

## 6. Verifying a copy

```sh
cd outputs && shasum -a 256 -c SHA256SUMS
```

**What to expect after a rebuild:**

- **The JSON files differ:** they carry the run time.
- **Everything else should match byte for byte** on the same platform and versions.
- **On another platform or library version,** results may differ in the last floating-point digits.
  Two places are most exposed:
  - the FFT blur (steps 3, 4, x2);
  - the order of floating-point sums.

  The comparison that matters is then the `results` blocks of the JSON files and the panel's
  values, to about 1e-9 relative.
