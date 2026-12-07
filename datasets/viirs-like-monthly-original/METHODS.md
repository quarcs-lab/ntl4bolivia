# Methods: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

This dataset gives 39 zonal statistics of the monthly VIIRS-like light value for Bolivia's 343 municipalities and
indigenous territories, every month from April 1992 to December 2024, and for its 9 departments and the country,
with quality flags for clouds, fires and repeated months. It is built by the pipeline of the annual datasets, with the
same grid, units, masks, weights, statistics and checks; this document says what is new for months and refers to
the annual methods ([`viirs-like-original`, METHODS.md](../viirs-like-original/METHODS.md)) for the rest. §2 gives the sources and their
provenance, §3 the construction, §4 the frozen seam check that decided whether to reharmonize, §5 the checks.

## 2. Data sources and provenance

| input | source | Earth Engine asset |
|---|---|---|
| light | Cheng et al. (2026), monthly VIIRS-like images (release v2), 15″ (about 464 m), nW/cm²/sr, 1992-04 – 2024-12 | `projects/ee-carlosmendez777/assets/viirs_like_monthly` (393 images; properties `year`, `month`; band `b1`) |
| cloud-free observations | EOG monthly VIIRS composites, `cf_cvg`, 2012-04 onwards | `NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG` |
| fires | NASA FIRMS, MODIS Collection 6 active fires, daily, 2000-11 onwards | `FIRMS` |
| boundaries, population, water, salt flats | as for the annual datasets | [annual METHODS §2](../viirs-like-original/METHODS.md#2-data-sources) |

**The grid.** The monthly asset is on the annual VIIRS-like grid (86401 × 33601 pixels, the same origin and step), so
Bolivia's window, the unit labels, the masks, the WorldPop weights and the fifths of the annual datasets apply
unchanged. The monthly images over Bolivia are fetched from Earth Engine with `computePixels` on that window
(`rasters/fetch_rasters.py --monthly`) into `rasters/viirs-like-monthly/`, one GeoTIFF per month.

**Provenance.** The Earth Engine asset holds the HKU Data Hub files (doi:10.25442/hku.31321315.v2) unchanged: for a sample of
17 months (the first month, the months around the seam and the 2017 step, the last, and months drawn at random),
the window read from the member file of HKU's yearly zip archive, streamed by byte ranges, is identical to the
fetched raster, pixel for pixel (yes; `pipelines/originals/results/provenance_monthly.json`).

**What the source holds where VIIRS saw nothing** (probe P7, `pipelines/ee/probes/results/p7_monthly_sources.json`).
EOG's `cf_cvg` counts each pixel's cloud-free observations in the month. In every probed month, every pixel lit in the
year's annual image but without a cloud-free observation that month is 0 in the monthly image: the source neither
fills nor carries such pixels. VCMCFG and the stray-light-corrected VCMSLCFG agree over Bolivia, and VCMSLCFG begins
only in 2014, so VCMCFG is used.

## 3. Construction

### 3.1 The statistics

Each month is one image, reduced like a year of the annual dataset: the area statistics over the unit's land pixels
of the month's year (water of that year and salt flats left out; [annual METHODS §3.2](../viirs-like-original/METHODS.md#32-the-land-mask-area-statistics)),
the people statistics over all its pixels weighted by WorldPop 2024 ([§3.3](../viirs-like-original/METHODS.md#33-the-population-weight-people-statistics)),
with the annual definitions ([§3.4](../viirs-like-original/METHODS.md#34-the-zonal-statistics)). The local engine
(`pipelines/lib/zonal.py`) computes every statistic of every unit, department and Bolivia, month by month
(`pipelines/originals/assemble_monthly.py`). Earth Engine reduces the same 393 months
(`pipelines/ee/originals.py --monthly`, cached in `datasets/_shared/ee_exports/viirs-like-monthly/`), and `ntl_pw_tv`
(the PW mean with the same year's WorldPop, 2015–2024) is Earth Engine's only, as in the annual dataset.
Departments and Bolivia are zones of all their member pixels. The inequality statistics, a core set of the annual
datasets', are computed by the inequality engine (`pipelines/lib/inequality.py`) as in the annual datasets
([annual METHODS §3.4](../viirs-like-original/METHODS.md#34-the-zonal-statistics); [INEQUALITY.md](INEQUALITY.md)); their columns are written to 6
significant digits (D39).

### 3.2 The flags

Over each unit's land pixels of the month (`pipelines/ee/flags_monthly.py`, cached in
`datasets/_shared/ee_exports/viirs-like-monthly/flags/`):
- **No observation** (2012-04 onwards): `obs_none_share`, the share of land pixels with `cf_cvg` = 0, read on the light
  grid's own transform; `obs_none_light_share`, the share of the unit's light in the year's annual image that lies in
  those pixels, an estimate of the usual light the month could not see.
- **Fires** (2000-11 onwards): a light pixel is on fire if its centre lies in a FIRMS cell with a detection of
  confidence 30 or more (FIRMS "nominal" or "high") on any day of the month; `fire_share` is the share of land pixels
  on fire, `fire_light_share` the share of the month's light in them.
- **0/1 flags:** `flag_obs_gap` = 1 when `obs_none_light_share` > 10 %, `flag_fire` = 1 when `fire_light_share` > 10 %
  (`pipelines/originals/assemble_monthly.py`); `flag_repeat_months` = 1 for a lit era-1 month whose `ntl_sum` and
  `ntl_pw` equal those of another month of the same year bit for bit; `flag_viirs_2012` = 1 in April–December 2012.
`flag_mask_change` and `flag_light_pc10` as in the annual dataset.

A department's or Bolivia's shares are its units' pixel- and light-weighted shares.

## 4. The seam check (evaluation amendment 2)

Before any reharmonization, the owner fixed a rule: build a reharmonized monthly dataset **unless** the original
monthly dataset is shown to be seamless with enough power, for both the plain mean and the PW mean. The tests were
written into amendment 2 of the evaluation criteria and frozen (SHA-256 in `evaluation/criteria.lock`) before they ran
(`evaluation/monthly.py`; results in [`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)):
- **M1, the seam block.** For each fifth of brightness, the median over units of the 12-month log change of each
  window (same calendar month at both ends); the mean of the twelve windows starting 2011-04 … 2012-03 (each straddles
  the seam) is set against the same mean of every block of twelve consecutive ordinary windows inside one era that do
  not cross January 2017 (324 blocks). A fifth fails if the rank p ≤ 0.05; so does the gradient Q1–Q5.
- **M2, power.** A graded seam of δ × (1, ¾, ½, ¼, 0) log points by fifth is injected into ordinary blocks: M1 must
  detect δ = 0.5 at least 80 % of the time. The false-alarm rate of a seamless block is reported:
  20 % for the plain mean (five fifths and a gradient, each at 5 %).
- **M3, the month of the seam.** The change from March to April 2012 after removing each era's seasonal profile, against
  the 390 other one-month changes within an era (false alarms 13 %).
- **M4, the January 2017 step** (descriptive), and **M5, consistency with the annual dataset** (descriptive).

**Result.** M2's power at δ = 0.5 is 1.00 (plain mean) and 1.00 (PW mean): the test can see a seam. M1 and
M3 fail for both statistics (`evaluation/results/monthly/decision.json`), so the rule required `viirs-like-monthly-reharmonized`. The sizes, in
log points (seam block less the ordinary median, by fifth):

| statistic | series | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|---|
| the plain mean | monthly original (this dataset) | +0.93 | −0.05 | −0.23 | −0.41 | −0.15 |
| the plain mean | monthly reharmonized | −0.13 | −0.32 | −0.20 | −0.21 | −0.03 |
| the plain mean | annual original | +1.38 | +0.40 | −0.12 | −0.24 | −0.02 |
| the plain mean | annual reharmonized | +0.24 | −0.01 | −0.09 | −0.11 | +0.06 |
| the PW mean | monthly original (this dataset) | +5.03 | +1.00 | +0.31 | +0.11 | +0.11 |
| the PW mean | monthly reharmonized | +0.33 | −0.44 | −0.26 | −0.29 | −0.15 |
| the PW mean | annual original | +5.48 | +1.74 | +0.55 | +0.35 | +0.27 |
| the PW mean | annual reharmonized | +0.50 | −0.03 | −0.05 | −0.02 | −0.02 |



## 5. Checks of the computation

- **Engine = Earth Engine**, every unit and month (393 months; `pipelines/originals/results/check_ee_monthly.json`):
  every pixel count equal; the largest relative difference of the plain mean 0.0e+00, of the PW mean
  7.2e-15, of the SD 1.2e-11; 0 failures.
- **Engine = an independent implementation** (`pipelines/lib/zonal_ref.py`), every month, units, departments and
  Bolivia (`pipelines/originals/check_zonal_monthly.py`): order statistics equal; the largest relative difference of the
  SD 1.2e-11; all pass (yes).
- **The inequality engine = its independent implementation** (`pipelines/lib/inequality_ref.py`), every inequality
  statistic of every unit, department and Bolivia in every month, within 1e-10 (the largest relative difference
  1.8e-13, the pairwise Gini of the small zones and the within + between identity included); the
  published 6-digit columns equal the engine's within 5e-06 (relative).
- **The JavaScript twin** of the Earth Engine reductions (`pipelines/ee/ntl_bolivia343.js`) gives the same numbers on
  10 months (yes; `pipelines/ee/probes/results/js_parity_monthly.json`).
- **The flags:** the pixel counts behind the panel's flags equal the engine's land pixels (0 unit-months differ).
- **Every column of version 2.1** is unchanged in 2.2 (`pipelines/regression/v21_columns.py`; a difference stops
  the build).
- **The Stata file** equals the CSV, column by column (`pipelines/stata/check_panel_dta.py`: yes).
- **Every number in these documents** is re-derived by `pipelines/docs/verify_claims.py` ([CLAIMS.md](CLAIMS.md)).
