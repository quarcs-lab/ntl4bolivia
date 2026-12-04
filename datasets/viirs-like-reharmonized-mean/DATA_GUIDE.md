# Data guide: VIIRS-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md).

## 1. At a glance

- **What:** the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out), with era 1 linked to era 2 unit by unit.
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every year
  1992–2024: 11,319 unit-years, no gaps.
- **Column to use:** `ntl_mean_rh` (nW/cm²/sr), with its 95 % interval `ntl_mean_rh_lo`–`ntl_mean_rh_hi` in era 1.
- **Two eras:** era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS).
- **Zeros:** 3.7 % of unit-years; 4 units are 0 in 2024 and 293 are above 0 in every year.
- **Recommended for:** The common evaluation does not recommend this dataset for any of the three purposes: for each, another VIIRS-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-reharmonized-mean`, version 1.0]. Nagoya University.

**Cite the sources it is built from** (full entries in [`references.bib`](references.bib)):
- **Lights.** Cheng et al. (2026), *Earth System Science Data* 18(5), 3449–3479, <https://doi.org/10.5194/essd-18-3449-2026>.
  Data: <https://doi.org/10.25442/hku.31321315.v2>.
- **The land mask.** Pekel et al. (2016), JRC Global Surface Water, Yearly Water Classification History v1.4; MODIS
  MCD43A3 albedo and MOD13A1 NDVI (Schaaf and Wang; Didan), and SRTM (Jarvis et al., 2008), for the salt flats.
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).

**License.** The dataset is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse
freely, with attribution ([LICENSE.md](LICENSE.md)). Respect also the sources' terms: the Cheng et al. annual
composites are CC BY 4.0 on their HKU Data Hub record;
the JRC Global Surface Water data are free to use with attribution; the SDSN boundaries and the Atlas are CC BY 4.0; INE data are public (cite INE).

## 3. Files

| file | rows | content |
|---|---|---|
| `data/panel.csv` | 11,319 | the panel, one row per `geo_id` × `year`, sorted by both; UTF-8, comma-separated, empty = missing |
| `data/panel.dta` | 11,319 | the same, Stata 14+ (format 118), variable and value labels, one note per variable, `xtset mun_id year` |
| `data/variables.csv` | | the dictionary below, machine-readable |
| `data/codebook.pdf` | | Stata's `describe`, `notes` and `codebook` |
| `data/links.csv` | 343 | the link of each unit (§7.2) |
| `validation/placebo_tasks.csv` | | the backtest tasks (§7.3) |
| `rasters/ntl4bolivia_viirs_like_reharmonized_mean_<year>.tif` | | the reharmonized pixel values (§6) |
| `validation/anomalies.csv` | | flagged unit-years (§10) |
| `notebooks/` | | the validation and anomaly notebooks, executed (`.ipynb`) and as web pages (`.html`) |
| `validation/claims.json` | | the claims of these documents, for `verify_claims.py` |

In [`datasets/_shared/`](../_shared/README.md), common to the eight datasets:
- `units.csv`: the 343 units (names, codes, department, province, area, the common **fifth** of brightness);
- `viirs-like_auxiliaries.csv`: series-wide measures of VIIRS-like: total light, lit pixels, lit share, light per
  census person;
- `bolivia343_census_benchmarks.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv`,
  `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv`: the benchmarks;
- `boundaries/`: the SDSN 2025 limits (GeoJSON and Shapefile), key `geo_id`;
- `rasters/`: the unit labels, the water and salt masks and the population per light pixel, on each light grid.

## 4. Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_mean_rh')
# growth within era 2, between full years, units lit at both ends
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
print(ok.sum(), 'units; median growth', g.median())
```

```stata
use data/panel.dta, clear
generate dln = D.ln_ntl_mean_rh           // missing across a zero
```

For a change that spans the seam, carry the interval: in era 1 the value is uncertain by the factor
exp(±1.96 × `link_sd`), a median of 3.36 in the darkest fifth and
1.29 in the brightest.

## 5. The sources

### 5.1 Light: VIIRS-like, Cheng et al. (2026)

The annual composites (release v2) of the global VIIRS-like nighttime light dataset of Cheng et al. (2026): a
15-arc-second grid (about 464 m; at Bolivia's latitudes a pixel is about 461 m north–south and 427–457 m east–west),
radiance in nW cm⁻² sr⁻¹, 1992–2024. It joins two sources:
- **1992–2011: reconstructed from DMSP-OLS.** The Earth Observation Group's monthly DMSP-OLS composites, from April
  1992, gap-filled and calibrated to the stepwise-calibrated annual DMSP series of Li and Zhou (2017), were translated
  into VIIRS-like images by a deep super-resolution network (NightNet) trained on the 2013 overlap, which also uses
  Landsat reflectance and GAIA impervious-surface fractions; the monthly reconstructions were then corrected over time
  against VIIRS months of 2012–2013.
- **2012–2024: VIIRS.** The Earth Observation Group's monthly VIIRS composites (Elvidge et al., 2017, 2021),
  screened by a global maximum threshold. Gap-filling applies only poleward of 33°, never in Bolivia.

Each annual composite is the mean of its monthly images. The monthly inputs begin in April of both 1992 and 2012, so
**the 1992 and 2012 values average April–December only** (`partial_year` = 1). In January 2017 the source changed its
VIIRS input; dim pixels step up (§8.4).

The source images are the public Earth Engine assets listed in [METHODS.md §2](METHODS.md#2-data-sources), and local
copies (Cloud-Optimized GeoTIFFs) are fetched by `rasters/fetch_rasters.py`.

### 5.2 The land mask

Pixels are left out of the plain mean in a year if they are **permanent water** that year: at least half of the
pixel's observed area is class 3 of the JRC Yearly Water Classification History (v1.4; Pekel et al., 2016), with an
unobserved pixel taking its last observed year's class and 2022–2024 using 2021, JRC's last year. **Salt flats** are
left out in every year: pixels at least half covered by a physical rule on MODIS's 500 m grid (dry-season white-sky
albedo ≥ 0.35, NDVI < 0.10, slope < 0.5°, elevation > 3,500 m). Water moves `n_px` in some units over time
(`flag_mask_change`); salt flats do not.

### 5.3 Boundaries, census and atlas

- **Boundaries:** SDSN Bolivia 2025 municipal limits, 343 units, key `geo_id`.
- **Census (INE):** population, household electricity and an asset index from the censuses of 1992, 2001, 2012 and
  2024; annual census population interpolated geometrically between census dates.
- **SDSN Atlas** of the Sustainable Development Goals in Bolivia 2026: the composite index (IDS) in 2012 and 2024 and
  the indicators behind it.
- **INE department GDP** for the validation notebook.

These are the benchmarks of the common evaluation; they are independent of the satellite data.

## 6. How the dataset was built

1. **Membership.** A light pixel belongs to the unit that contains its centre, as Earth Engine rasterizes the
   boundaries. The local twin uses Earth Engine's own assignment, so both count the same pixels.
2. **Aggregation in Earth Engine.** `ee.Reducer.mean().unweighted()` over the land pixels of each
   unit, with dark pixels as 0, at the source's own grid (`crs` and `crsTransform` pinned); one reduction per year, cached in
   `datasets/_shared/ee_exports/`.
3. **Local twin.** The same numbers recomputed in Python from the source rasters; every value equal to Earth Engine's
   within 1e-9 (relative).
4. **Reharmonization.** The VIIRS era is corrected pixel by pixel (from 2017 an offset c0 = 0.0852 nW is
   subtracted, and values below a floor F = 0.18 nW are set to 0, from 2012). Era 1 is multiplied by the unit's
   link exp(`link_ln`), estimated in 2013 from an emulator of the era-1 sensor and shrunk toward a prior (METHODS.md §4).
5. **Pixel products.** The same recipe, applied to pixels, gives `rasters/`; their unit means equal the panel, and
   the same images built in Earth Engine (public collection, METHODS.md §6) give the same numbers.

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. Variable dictionary

### 7.1 `data/panel.csv` (and `panel.dta`)

| # | variable | label | units |
|---|---|---|---|
| 1 | `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) |  |
| 2 | `year` | Calendar year of the annual composite |  |
| 3 | `era` | Satellite era: 1 = reconstructed from DMSP (1992-2011), 2 = VIIRS (2012-2024) |  |
| 4 | `viirs_phase` | Input phase: 0 = 1992-2011, 1 = 2012-2016, 2 = 2017-2024 |  |
| 5 | `partial_year` | 1 = nine-month composite (1992, 2012): April to December |  |
| 6 | `ntl_mean_rh` | Reharmonized mean light over land pixels, nW/cm²/sr (era 1 linked to era 2) | nW/cm²/sr |
| 7 | `ntl_mean_rh_lo` | Lower end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 8 | `ntl_mean_rh_hi` | Upper end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 9 | `ntl_mean_rh_rs` | The series on the reconstruction's scale: era 1 unlinked, era 2 / link | nW/cm²/sr (reconstruction scale) |
| 10 | `flag_rh_dark` | 1 = era-1 source mean is 0 here, so the value is 0 x link = 0 |  |
| 11 | `ln_ntl_mean_rh` | ln(ntl_mean_rh); missing where it is 0 |  |
| 12 | `link_ln` | Unit link ln L (posterior; era 1 x exp(link_ln) is on the era-2 scale) |  |
| 13 | `link_sd` | Total s.d. of link_ln (posterior and common error); 95 % = +-1.96 sd |  |
| 14 | `link_common_sd` | Common-error s.d. of the unit's fifth (shared, does not average out) |  |
| 15 | `link_weight` | Weight on the unit's own raw link (0 = prior only, not identified) |  |
| 16 | `link_identified` | 1 = own link measured (both sides usable in the anchor year) |  |
| 17 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 18 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 19 | `dept` | Department |  |
| 20 | `fifth` | Common fifth of brightness (1 = darkest; viirs-like-original-pw 2009-2011) |  |

Definitions:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).

- **`year`**: The year of the annual light composite, 1992 to 2024.

- **`era`**: The era of the VIIRS-like series: 1 = reconstructed from DMSP, 1992-2011; 2 = VIIRS, 2012-2024. The two eras come from different satellites; in the original datasets a change across 2011 to 2013 mixes growth with the change of source. Values: 1 = era 1: reconstructed from DMSP (1992-2011); 2 = era 2: VIIRS (2012-2024).

- **`viirs_phase`**: The input phase of the VIIRS-like series: 0 = reconstructed from DMSP (1992-2011); 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024, when the source changed its VIIRS input (a step in January 2017, largest in dim units). Values: 0 = reconstructed 1992-2011; 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024 (new input).

- **`partial_year`**: 1 in 1992 and 2012, whose VIIRS-like composites cover April to December only; 0 otherwise. Avoid them as endpoints of a growth rate (use 1993 and 2013). Values: 0 = no; 1 = yes.

- **`ntl_mean_rh`**: The plain mean over land pixels (as `ntl_mean` of viirs-like-original-mean) of the reharmonized pixel values. Era 2 (2012-2024) is the era-2 source with its pixel corrections; era 1 (1992-2011) is the era-1 source times the unit's link exp(`link_ln`), so that a change across 2011 to 2013 is on one scale. See METHODS.md.

- **`ntl_mean_rh_lo`**: Era 1: the era-1 mean times exp(`link_ln` - 1.96 x `link_sd`), the lower end of a 95 % interval that carries the uncertainty of the link. Era 2: equal to `ntl_mean_rh` (era 2 is not linked).

- **`ntl_mean_rh_hi`**: Era 1: the era-1 mean times exp(`link_ln` + 1.96 x `link_sd`). Era 2: equal to `ntl_mean_rh`.

- **`ntl_mean_rh_rs`**: The same series expressed on the era-1 (reconstruction) scale instead: era 1 is the reconstruction's own mean (no link), era 2 is `ntl_mean_rh` divided by exp(`link_ln`). Growth within an era equals that of `ntl_mean_rh`; only the level of era 2 differs.

- **`flag_rh_dark`**: 1 in era-1 unit-years whose era-1 source mean is 0: the reharmonized value is then 0 (0 times the link), a lower bound rather than a measurement of the unit's light. 0 elsewhere. Values: 0 = no; 1 = yes.

- **`ln_ntl_mean_rh`**: The natural logarithm of `ntl_mean_rh`, missing where it is 0.

- **`link_ln`**: The unit's link on the log scale: the posterior (empirical-Bayes, t random effect) of ln L, the log ratio of the era-2 to the era-1 measure in the 2013 anchor year. Constant over years. `links.csv` gives its parts (`ln_L_hat`, `prior`, `weight`).

- **`link_sd`**: The total standard deviation of the link: the square root of the posterior variance plus the common error of the unit's fifth (`link_common_sd` squared). The era-1 interval is exp(`link_ln` +- 1.96 x `link_sd`).

- **`link_common_sd`**: The part of the link error shared by all units of a fifth (the s.d. of the fifth's median error across backtest tasks). It does not average out when units are aggregated: for a total over many units of one fifth, the link error is at least this.

- **`link_weight`**: The shrinkage weight w on the unit's own raw link `ln_L_hat`; 1 - w goes to the prior predicted from its fifth group and department. 0 for units not identified (`link_identified` = 0).

- **`link_identified`**: 1 if the unit's own raw link could be measured: on both sides of the anchor, mean x pixels at least 1 nW/cm²/sr x pixel and at least 2 lit pixels (the VIIRS-like side may use its first usable year of 2014-2016). 0: the link is the prior only, predicted from brighter units of its group; its interval is wide and its level may be biased for very dark units (QUALITY.md). Values: 0 = no; 1 = yes.

- **`ine_mun_id`**: The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string.

- **`mun_name`**: The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list).

- **`dept`**: The department (one of nine) the unit belongs to.

- **`fifth`**: The unit's fifth of brightness, the same in all eight datasets: quintiles of the mean of viirs-like-original-pw over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation. Values: 1 = 1 darkest; 2 = 2; 3 = 3; 4 = 4; 5 = 5 brightest.

In `panel.dta` only: **`mun_id`**, the INE code as a number, for `xtset`.

### 7.2 `data/links.csv`

One row per unit:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`fifth`**: The unit's fifth of brightness, the same in all eight datasets: quintiles of the mean of viirs-like-original-pw over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`dept`**: The department (one of nine) the unit belongs to.
- **`a_viirs`**: The VIIRS-side anchor: ln of the dataset's measure of the corrected VIIRS image V* in 2013. A unit not usable in 2013 takes its first usable year t of 2014-2016, less its fifth's median change from 2013 to t. Missing if no year is usable.
- **`a_recon`**: The reconstruction-side anchor: ln of the measure of the reconstruction emulated from 2011 to 2013. Missing if not usable.
- **`viirs_year_used`**: The year whose VIIRS image gave `a_viirs` (2013, or 2014-2016 for units dark in 2013); 0 if none.
- **`shift_var`**: For a unit whose VIIRS-side anchor comes from 2014-2016: the robust variance of the fifth's change from 2013 to that year, added to the unit's error variance. 0 otherwise.
- **`ln_L_hat`**: The unit's own raw link, the difference of the two anchors; missing where the unit is not identified.
- **`sigma2`**: The error variance of `ln_L_hat`: the backtest (or emulator-task) error variance of the unit's fifth, plus both sides' year-to-year noise in the anchor year (plus `shift_var` where it applies).
- **`ln_L`**: The posterior link, shrunk toward `prior` with weight `weight`; the panel's `link_ln`.
- **`sd_posterior`**: The posterior standard deviation: w x sigma2 + (1 - w)^2 x the prior's variance (Li-Lahiri adjusted likelihood for tau2, degrees-of-freedom correction).
- **`common_sd`**: The common error of the unit's fifth; the panel's `link_common_sd`.
- **`sd`**: The square root of `sd_posterior` squared plus `common_sd` squared; the panel's `link_sd`.
- **`weight`**: The weight on `ln_L_hat`; 0 for units not identified.
- **`lam`**: The expected precision multiplier lambda of the unit's random effect under the t model (nu = 4): below 1 for a unit whose raw link is far from its prior, which is then shrunk less.
- **`prior`**: The fitted prior mean of the link from the unit's fifth group and department.
- **`identified`**: The panel's `link_identified`.
- **`group`**: The shrinkage group; fifths with fewer than 10 identified units are pooled with the next brighter fifth.
- **`ln_L_hat_multi`**: The raw link with multi-year line anchors on both sides; a reported sensitivity, not used in the products.

### 7.3 `validation/placebo_tasks.csv`

One row per unit and backtest task:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`task`**: VIIRS-like: the origin year b of a backtest in which the reconstruction is emulated from b to b + 2. DMSP-like: the year t emulated by an emulator trained on t + 1 (t = 2014, 2015, 2017-2023).
- **`target_year`**: VIIRS-like b + 2; DMSP-like t.
- **`fifth`**: The unit's fifth of brightness, the same in all eight datasets: quintiles of the mean of viirs-like-original-pw over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`err`**: The log error of the emulated measure against the true one in the target year, where both are usable.
- **`err_persistence`**: The log error of the naive prediction that nothing changed (VIIRS-like: the origin year's value for the target year; DMSP-like: the next year's value), where both are usable.

## 8. Caveats: read before you regress

### 8.1 The seam

Era 1 is linked to era 2 unit by unit. The link is an estimate: the median 95 % interval factor exp(1.96 × `link_sd`),
by fifth, is

| fifth | 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|
| identified units | 35 | 69 | 68 | 69 | 68 |
| median interval factor | × 3.36 | × 2.39 | × 2.12 | × 1.40 | × 1.29 |

For the 34 units that are not identified, the link is the prior alone. The evaluation's seam test by
fifth (C1) passes; its power to detect a seam of 0.5 log points is
0.64, below the 0.80 the evaluation requires, so a pass does not prove the seam is gone.
For a sum or mean over many units, the link errors of a fifth do not all average out: add the common error
`link_common_sd` of each fifth in full.

### 8.2 Zeros and logs

3.7 % of unit-years are 0 (4.9 % in era 1, 2.0 % in era 2). `ln_ntl_mean_rh` is missing there, so a
growth rate in logs drops those units. Within era 2, from 2013 to 2024, 329 units are above 0 at both ends; within era 1,
from 1993 to 2011, 319. Report the sample. Adding a constant before the log makes the
result depend on the constant.
Where the era-1 source is 0 the reharmonized value is 0 as well (`flag_rh_dark` = 1; 335 unit-years in
36 units): 0 times the link, a lower bound.

### 8.3 Nine-month years

1992 and 2012 average April to December, and 1992 is low; do not use them as endpoints of a growth rate.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. This dataset subtracts the offset c0 from every pixel from 2017 and
sets values below F to 0 from 2012, so the step is corrected at the pixel.

### 8.5 The mask moves

This dataset averages over the same land pixels as [`viirs-like-original-mean`](../viirs-like-original-mean/DATA_GUIDE.md#85-the-mask-moves),
whose `flag_mask_change` marks the unit-years in which the water mask moved a unit's pixel count by more than 1 %: there the
mean changes partly because the averaged area changes.

### 8.6 Small units

The smallest unit holds 59 pixels. A mean over a few
dozen 15″ (about 464 m) pixels moves with a single pixel; border pixels belong to the unit holding their centre.

### 8.7 Light is not only where people live

Gas flares, mines, airports and roads emit light without residents. The plain mean counts every land pixel alike.
The shared auxiliaries flag units whose light per census person exceeds ten times the national ratio
(`flag_light_pc10`).

## 9. Windows for analysis

| purpose | use | avoid |
|---|---|---|
| levels in a year | any full year (not 1992, 2012) | |
| growth within era 1 | 1993–2011 | |
| growth within era 2 | 2013–2016 and 2017–2024 (one window allowed: corrected) | a window across January 2017 without checking `adj_2017` |
| growth across the seam | with the interval; see the evaluation |  |

The evaluation's recommendation for each purpose: [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## 10. The anomaly flags

`validation/anomalies.csv` lists unit-years that the screens of the anomaly notebook flag on `ntl_mean_rh`: spikes and
dips, level shifts and trend changes, and spatial outliers (local Moran's I after a false-discovery-rate control, and
changes out of line with the neighbours'). Each flag has a robust score, its size, a context tag (the seam, a partial
year, the 2017 step, darkness, a small unit, ...; `candidate` when none applies) and how many of four series of the
same light flag the unit within a year (the columns are in §7). A flag is a reason to look, not a correction; the
panel is not edited. The notebook (`notebooks/anomalies.html`) shows how each screen works and how many flags chance
alone would give.
