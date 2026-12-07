# Methods: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

This dataset gives 32 zonal statistics of the monthly VIIRS-like light value for Bolivia's 343 municipalities and
indigenous territories, every month from April 1992 to December 2024, and for its 9 departments and the country,
with quality flags for clouds, fires and repeated months. It is built by the pipeline of the annual datasets, with the
same grid, units, masks, weights, statistics and checks; this document says what is new for months and refers to
the annual methods ([`viirs-like-reharmonized`, METHODS.md](../viirs-like-reharmonized/METHODS.md)) for the rest. §2 gives the sources and their
provenance, §3 the construction, §4 the frozen seam check that decided whether to reharmonize, §5 the
reharmonization, §6 the checks.

## 2. Data sources and provenance

| input | source | Earth Engine asset |
|---|---|---|
| light | Cheng et al. (2026), monthly VIIRS-like images (release v2), 15″ (about 464 m), nW/cm²/sr, 1992-04 – 2024-12 | `projects/ee-carlosmendez777/assets/viirs_like_monthly` (393 images; properties `year`, `month`; band `b1`) |
| cloud-free observations | EOG monthly VIIRS composites, `cf_cvg`, 2012-04 onwards | `NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG` |
| fires | NASA FIRMS, MODIS Collection 6 active fires, daily, 2000-11 onwards | `FIRMS` |
| boundaries, population, water, salt flats | as for the annual datasets | [annual METHODS §2](../viirs-like-reharmonized/METHODS.md#2-data-sources) |
| auxiliary light | the DMSP-like series (Chiovelli et al., 2026), resampled to 15″, drives the emulator (§5.2) | `projects/ee-carlosmendez777/assets/dmsp_like_econ` |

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
of the month's year (water of that year and salt flats left out; [annual METHODS §3.2](../viirs-like-reharmonized/METHODS.md#32-the-land-mask-area-statistics)),
the people statistics over all its pixels weighted by WorldPop 2024 ([§3.3](../viirs-like-reharmonized/METHODS.md#33-the-population-weight-people-statistics)),
with the annual definitions ([§3.4](../viirs-like-reharmonized/METHODS.md#34-the-zonal-statistics)). The statistics of a family are those of its
reharmonized image (§5.4), month by month (`pipelines/reharmonize/assemble_rh_monthly.py`).
Departments and Bolivia are zones of all their member pixels. The inequality statistics, a core set of the annual
datasets', are computed by the inequality engine (`pipelines/lib/inequality.py`) as in the annual datasets
([annual METHODS §3.4](../viirs-like-reharmonized/METHODS.md#34-the-zonal-statistics); [INEQUALITY.md](INEQUALITY.md)), on the
images of their family with the lit pixels read from the source month (D42); their columns are written to 6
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
The flags are the original monthly dataset's: they describe the month's input,
  which a link does not change.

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
| the plain mean | monthly original | +0.93 | −0.05 | −0.23 | −0.41 | −0.15 |
| the plain mean | monthly reharmonized (this dataset) | −0.13 | −0.32 | −0.20 | −0.21 | −0.03 |
| the plain mean | annual original | +1.38 | +0.40 | −0.12 | −0.24 | −0.02 |
| the plain mean | annual reharmonized | +0.24 | −0.01 | −0.09 | −0.11 | +0.06 |
| the PW mean | monthly original | +5.03 | +1.00 | +0.31 | +0.11 | +0.11 |
| the PW mean | monthly reharmonized (this dataset) | +0.33 | −0.44 | −0.26 | −0.29 | −0.15 |
| the PW mean | annual original | +5.48 | +1.74 | +0.55 | +0.35 | +0.27 |
| the PW mean | annual reharmonized | +0.50 | −0.03 | −0.05 | −0.02 | −0.02 |


## 5. Reharmonization

The owner chose, at checkpoint 2, to re-fit the annual VIIRS-like machinery on the months rather than reuse the 2.0
links (the months do not average to the source's annual composites: [DATA_GUIDE §8.10](DATA_GUIDE.md#810-the-months-and-the-annual-dataset))
or fit a link per month, each anchored on one month of 2013. Every choice of the annual method
is kept ([annual METHODS §4](../viirs-like-reharmonized/METHODS.md#4-reharmonization)); what changes is its input and where the
corrections apply (`pipelines/reharmonize/run_viirs.py --monthly`, `monthly_rh.py`).

### 5.1 Pixel corrections

- **The input.** The yearly mean of the monthly images, pixel by pixel (2012: the mean of its nine VIIRS months,
  April–December; 1992: April–December), in place of the annual composite.
- **The January 2017 offset c0**, estimated on the yearly means as in the annual method: c0 = 0.105985 nW
  (annual: 0.085191; cross-fitted on halves of the pixels: 0.1102 and 0.1008). It is
  subtracted from each month's positive pixels from January 2017, V* = max(V − c0, 0). Because of the max, a yearly
  mean of the corrected months keeps 0.0023 nW of the offset, on average over the domain's pixels.
- **The common floor F** = 0.17 nW (annual: 0.18), set by the annual rule on the **monthly** images:
  the 0.1 % quantile of positive corrected pixels in the binding month, 2023-11. From April 2012, values below F are 0
  in every month.

### 5.2 The emulator, its errors, the links and the shrinkage

As in the annual method, on the yearly means: the emulator carries the reconstruction forward from 2011 with the
change of the DMSP-like series (E2, a Gaussian blur of 1 pixel cut at 4σ, the repaired 2009 composite); the
backtest origins are 1996–2008; the error scales are by fifth; each link is
ln L = ln m(V*₂₀₁₃) − ln m(R̂₂₀₁₃), with m the family's headline of the yearly mean; the links are shrunk toward a
prior (Li–Lahiri τ²). For this dataset:

| link | | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| mean | identified units | 33 | 69 | 68 | 69 | 68 |
| mean | median ln L | +0.59 | +0.14 | −0.12 | −0.23 | −0.11 |
| PW | identified units | 22 | 69 | 68 | 69 | 68 |
| PW | median ln L | +4.06 | +1.45 | +0.54 | +0.37 | +0.21 |

307 units are identified for the mean link and 296 for the PW link. Against the annual reharmonized
dataset's links, unit by unit, among the units identified in both, the correlation of ln L is
0.986 (mean link) and 0.980 (PW link); the median difference, monthly less annual, is
+0.02 and −0.10.

### 5.3 Applying the link to months

Every era-1 month, April 1992 – March 2012, is multiplied pixel by pixel by the unit's link of the family:
R_t × exp(ln L). Every VIIRS month is its V*. The 95 % interval of an era-1 headline value is the value times
exp(±1.96 × `link_sd_<family>`), as in the annual dataset; the source-scale columns (`_rs`) keep the original values.

### 5.4 The images and the statistics of a family

The mean-link image of a month gives every area statistic, the PW-link image every people statistic; the inequality
statistics take the image of their view, with the lit pixels of the source month (D42). The images are
not stored (two float64 images × 393 months); `pipelines/reharmonize/monthly_rh.py` (`image`) rebuilds any month, and
Earth Engine builds the same from the public asset and the links (§6).

### 5.5 The seam after reharmonization (descriptive)

The frozen tests, run again on this dataset (`pipelines/reharmonize/seam_stats_monthly.py`): M1 fails for the plain mean
and fails for the PW mean. In log points by fifth (table of §4), the darkest fifth's seam is mostly
gone, but a seam of the other sign remains in the second to fourth fifths; with 12-month means in place of the mean of monthly logs, the
plain mean's seam is −0.09, −0.30, −0.27, −0.28, −0.08 by fifth. The first VIIRS months
contribute: they sit low in the source (DATA_GUIDE §8.3). At checkpoint 3 the owner chose to publish the dataset with
this residual documented and a flag for those months, and not to tune the links to the test (DECISIONS.md, D33).

## 6. Checks of the computation

- **Run = engine:** the engine's plain and PW means of the images equal the reharmonization's `ntl_mean_rh` and
  `ntl_pw_rh` (largest relative difference 7.2e-14 and 1.0e-14).
- **Era-1 statistic = original × factor:** in every reconstructed month every scaled statistic equals the original
  monthly dataset's times exp(link): order statistics exactly, the SD within 1.1e-11; and
  every inequality statistic equals the original monthly dataset's, since none changes when a unit's pixels are
  multiplied by one factor (the largest difference of any statistic, 1.1e-11).
- **The inequality statistics** of the images are those of the engine and its independent implementation, checked
  on the original months (`pipelines/originals/check_zonal_monthly.py`; [`viirs-like-monthly-original`](../viirs-like-monthly-original/METHODS.md)).
- **Aggregates = weighted units:** each department's and Bolivia's plain and PW means equal the weighted unit values
  (largest 3.2e-12).
- **Earth Engine:** the same images built in Earth Engine from the public asset and the links give the same unit
  values on a sample of months (yes; `pipelines/ee/probes/results/ee_rh_check.json`).
- **Every column of version 2.1** is unchanged in 2.2 (`pipelines/regression/v21_columns.py`; a difference stops
  the build).
- **The Stata file** equals the CSV, column by column (`pipelines/stata/check_panel_dta.py`: yes).
- **Every number in these documents** is re-derived by `pipelines/docs/verify_claims.py` ([CLAIMS.md](CLAIMS.md)).
