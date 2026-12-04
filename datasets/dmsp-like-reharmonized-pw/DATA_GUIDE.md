# Data guide: DMSP-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md).

## 1. At a glance

- **What:** the population-weighted mean of the DMSP-like light value over the 30″ (about 928 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year), with era 1 linked to era 2 unit by unit.
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every year
  1992–2024: 11,319 unit-years, no gaps.
- **Column to use:** `ntl_pw_rh` (DN), with its 95 % interval `ntl_pw_rh_lo`–`ntl_pw_rh_hi` in era 1.
- **Two eras:** era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS).
- **Zeros:** 44.5 % of unit-years; 60 units are 0 in 2024 and 86 are above 0 in every year.
- **Recommended for:** The common evaluation does not recommend this dataset for any of the three purposes: for each, another DMSP-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `dmsp-like-reharmonized-pw`, version 1.0]. Nagoya University.

**Cite the sources it is built from** (full entries in [`references.bib`](references.bib)):
- **Lights.** Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic Journal*,
  <https://doi.org/10.1093/ej/ueaf134>. Data: <https://doi.org/10.5281/zenodo.20558766> (the `bloomtopcode_fix` series).
- **Population (the weight).** Bondarenko et al. (2025), WorldPop R2025A, 100 m constrained, v1, <https://doi.org/10.5258/SOTON/WP00839>.
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).

**License.** The dataset is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse
freely, with attribution ([LICENSE.md](LICENSE.md)). Respect also the sources' terms: Chiovelli et al.'s harmonized series is CC BY 4.0 on its Zenodo record;
WorldPop distributes its data under CC BY 4.0; the SDSN boundaries and the Atlas are CC BY 4.0; INE data are public (cite INE).

## 3. Files

| file | rows | content |
|---|---|---|
| `data/panel.csv` | 11,319 | the panel, one row per `geo_id` × `year`, sorted by both; UTF-8, comma-separated, empty = missing |
| `data/panel.dta` | 11,319 | the same, Stata 14+ (format 118), variable and value labels, one note per variable, `xtset mun_id year` |
| `data/variables.csv` | | the dictionary below, machine-readable |
| `data/codebook.pdf` | | Stata's `describe`, `notes` and `codebook` |
| `data/links.csv` | 343 | the link of each unit (§7.2) |
| `validation/placebo_tasks.csv` | | the backtest tasks (§7.3) |
| `rasters/ntl4bolivia_dmsp_like_reharmonized_pw_<year>.tif` | | the reharmonized pixel values (§6) |
| `validation/anomalies.csv` | | flagged unit-years (§10) |
| `notebooks/` | | the validation and anomaly notebooks, executed (`.ipynb`) and as web pages (`.html`) |
| `validation/claims.json` | | the claims of these documents, for `verify_claims.py` |

In [`datasets/_shared/`](../_shared/README.md), common to the eight datasets:
- `units.csv`: the 343 units (names, codes, department, province, area, the common **fifth** of brightness);
- `dmsp-like_auxiliaries.csv`: series-wide measures of DMSP-like: total light, lit pixels, lit share, light per
  census person;
- `bolivia343_census_benchmarks.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv`,
  `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv`: the benchmarks;
- `boundaries/`: the SDSN 2025 limits (GeoJSON and Shapefile), key `geo_id`;
- `rasters/`: the unit labels, the water and salt masks and the population per light pixel, on each light grid.

## 4. Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_pw_rh')
# growth within era 2, between full years, units lit at both ends
ok = (W[2014] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2014])
print(ok.sum(), 'units; median growth', g.median())
```

```stata
use data/panel.dta, clear
generate dln = D.ln_ntl_pw_rh           // missing across a zero
```

For a change that spans the seam, carry the interval: in era 1 the value is uncertain by the factor
exp(±1.96 × `link_sd`), a median of 25.59 in the darkest fifth and
1.26 in the brightest.

## 5. The sources

### 5.1 Light: DMSP-like, Chiovelli et al. (2026)

The `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan's release *Harmonized Nighttime Lights,
1992–2025* (Zenodo, doi:10.5281/zenodo.20558766, CC BY 4.0), described in Chiovelli et al. (2026): a 30-arc-second grid
(about 928 m), values in digital numbers (DN), annual images of which this dataset uses 1992–2024. It joins two
instruments:
- **1992–2013: DMSP-OLS.** The backbone is Li et al.'s (2020) harmonized DMSP series, which integrates the cross-sensor
  calibration of Li and Zhou (2017). Its DN are therefore inter-calibrated across satellites and de-top-coded, not the
  raw 0–63 DN of the sensor. Blooming is corrected after Cao et al. (2019): the method subtracts a modelled estimate of
  the light spilled from neighbouring pixels. Top coding is corrected with a truncated Pareto distribution using Bluhm
  and Krause's (2022) parameters, so **values above 63 exist only through this correction**.
- **2014–2024: VIIRS turned into DMSP-like values.** EOG's annual VIIRS composites (VNL v2; Elvidge et al., 2021) are
  aggregated to 30″ and mapped to DMSP DN by an extremely randomised trees model trained on 2013, the one full year in
  which both sensors overlap. The VIIRS input changes configuration between 2013 (vcmcfg) and 2014 (vcmslcfg); over
  Bolivia the two are identical, so that change cannot cause a break at the seam (AUDIT_2026-12.md, Appendix B).

The paper describes the series for 1992–2023; 2024 is from the same model, beyond the span the paper validates. In
January 2017 the VIIRS input changed; dim pixels step (§8.4).

The source images are the public Earth Engine assets listed in [METHODS.md §2](METHODS.md#2-data-sources), and local
copies (Cloud-Optimized GeoTIFFs) are fetched by `rasters/fetch_rasters.py`.

### 5.2 Population: the weight

WorldPop R2025A (Bondarenko et al., 2025), 100 m, constrained, v1, for **2024**, summed into each light pixel (cells on
a pixel's edge are split by area). It is the weight of every year. The same year's WorldPop (2015–2024) gives the check
column `ntl_pw_tv`. WorldPop is a model, not a count: `pop_wp_2024` is not census population; for that use
`pop_census` in the shared auxiliaries.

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
2. **Aggregation in Earth Engine.** `ee.Reducer.mean().splitWeights()` of [light,
   population per light pixel] over the unit's pixels, at the source's own grid; one reduction per year, cached in
   `datasets/_shared/ee_exports/`.
3. **Local twin.** The same numbers recomputed in Python from the source rasters; every value equal to Earth Engine's
   within 1e-9 (relative).
4. **Reharmonization.** The DMSP era's 2009 composite is repaired
   where it is top-coded, and from 2017 a unit factor removes the step of the VIIRS input. Era 1 is multiplied by the unit's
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
| 3 | `era` | Satellite era: 1 = DMSP-OLS (1992-2013), 2 = derived from VIIRS (2014-2024) |  |
| 4 | `vnl_phase` | Input phase: 0 = DMSP 1992-2013, 1 = 2014-2016, 2 = 2017-2024 |  |
| 5 | `ntl_pw_rh` | Reharmonized PW mean light, DN (era 1 linked to era 2) | DN |
| 6 | `ntl_pw_rh_lo` | Lower end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | DN |
| 7 | `ntl_pw_rh_hi` | Upper end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | DN |
| 8 | `ntl_pw_rh_ds` | The series on the DMSP scale: era 1 unlinked (2009 repaired), era 2 / link | DN (DMSP scale) |
| 9 | `adj_2017` | Unit factor for the January 2017 input step (1 before 2017) |  |
| 10 | `flag_rh_dark` | 1 = era-1 source mean is 0 here, so the value is 0 x link = 0 |  |
| 11 | `ln_ntl_pw_rh` | ln(ntl_pw_rh); missing where it is 0 |  |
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

- **`era`**: The era of the DMSP-like series: 1 = DMSP-OLS, 1992-2013; 2 = derived from VIIRS, 2014-2024. The two eras come from different satellites; in the original datasets a change across 2013 to 2014 mixes growth with the change of source. Values: 1 = era 1: DMSP-OLS (1992-2013); 2 = era 2: derived from VIIRS (2014-2024).

- **`vnl_phase`**: The input phase of the DMSP-like series: 0 = DMSP-OLS (1992-2013); 1 = derived from VIIRS 2014-2016; 2 = derived from VIIRS 2017-2024, when the VIIRS input changed (a step in January 2017). Values: 0 = DMSP-OLS 1992-2013; 1 = derived 2014-2016; 2 = derived 2017-2024 (new input).

- **`ntl_pw_rh`**: The population-weighted mean (as `ntl_pw` of dmsp-like-original-pw, WorldPop 2024 weight) of the reharmonized pixel values. Era 2 (2014-2024) is the era-2 source with its pixel corrections; era 1 (1992-2013) is the era-1 source times the unit's link exp(`link_ln`). See METHODS.md.

- **`ntl_pw_rh_lo`**: Era 1: the era-1 PW mean times exp(`link_ln` - 1.96 x `link_sd`). Era 2: equal to `ntl_pw_rh`.

- **`ntl_pw_rh_hi`**: Era 1: the era-1 PW mean times exp(`link_ln` + 1.96 x `link_sd`). Era 2: equal to `ntl_pw_rh`.

- **`ntl_pw_rh_ds`**: As `ntl_pw_rh` on the era-1 (DMSP-OLS) scale: era 1 is the DMSP PW mean (2009 repaired, no link), era 2 is `ntl_pw_rh` divided by exp(`link_ln`).

- **`adj_2017`**: From 2017, the unit's factor that removes the January 2017 step of the derived series: the ratio of the emulated mean with and without the VIIRS-like offset c0 = 0.085191 nW (emulator trained on 2014); set to 1 where the emulated total is below 1 DN x pixel, and at least 0.5 elsewhere. 1 before 2017.

- **`flag_rh_dark`**: 1 in era-1 unit-years whose era-1 source mean is 0: the reharmonized value is then 0 (0 times the link), a lower bound rather than a measurement of the unit's light. 0 elsewhere. Values: 0 = no; 1 = yes.

- **`ln_ntl_pw_rh`**: The natural logarithm of `ntl_pw_rh`, missing where it is 0.

- **`link_ln`**: The unit's link on the log scale: the posterior (empirical-Bayes, t random effect) of ln L, the log ratio of the era-2 to the era-1 measure in the 2013 anchor year. Constant over years. `links.csv` gives its parts (`ln_L_hat`, `prior`, `weight`).

- **`link_sd`**: The total standard deviation of the link: the square root of the posterior variance plus the common error of the unit's fifth (`link_common_sd` squared). The era-1 interval is exp(`link_ln` +- 1.96 x `link_sd`).

- **`link_common_sd`**: The part of the link error shared by all units of a fifth (the s.d. of the fifth's median error across backtest tasks). It does not average out when units are aggregated: for a total over many units of one fifth, the link error is at least this.

- **`link_weight`**: The shrinkage weight w on the unit's own raw link `ln_L_hat`; 1 - w goes to the prior predicted from its fifth group and department. 0 for units not identified (`link_identified` = 0).

- **`link_identified`**: 1 if the unit's own raw link could be measured: on both sides of the anchor, mean x pixels at least 1 DN x pixel and at least 2 lit pixels (the VIIRS-like side may use its first usable year of 2014-2016). 0: the link is the prior only, predicted from brighter units of its group; its interval is wide and its level may be biased for very dark units (QUALITY.md). Values: 0 = no; 1 = yes.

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
- **`a_derived`**: The derived-side anchor: ln of the dataset's measure of the DMSP-like image emulated from VIIRS 2013 (the emulator trained on 2014). Missing if not usable.
- **`a_dmsp`**: The DMSP-side anchor, ln of the measure of the DMSP-OLS 2013 composite. Missing if not usable.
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
| identified units | 0 | 13 | 46 | 64 | 68 |
| median interval factor | × 25.59 | × 25.59 | × 2.29 | × 1.56 | × 1.26 |

For the 152 units that are not identified, the link is the prior alone. The evaluation's seam test by
fifth (C1) passes; its power to detect a seam of 0.5 log points is
0.10, below the 0.80 the evaluation requires, so a pass does not prove the seam is gone.
For a sum or mean over many units, the link errors of a fifth do not all average out: add the common error
`link_common_sd` of each fifth in full.

### 8.2 Zeros and logs

44.5 % of unit-years are 0 (52.0 % in era 1, 29.5 % in era 2). `ln_ntl_pw_rh` is missing there, so a
growth rate in logs drops those units. Within era 2, from 2014 to 2024, 200 units are above 0 at both ends; within era 1,
from 1992 to 2013, 92. Report the sample. Adding a constant before the log makes the
result depend on the constant.
Where the era-1 source is 0 the reharmonized value is 0 as well (`flag_rh_dark` = 1; 3,921 unit-years in
256 units): 0 times the link, a lower bound.

### 8.3 The 2009 composite

DMSP-OLS 2009 is top-coded in bright cores; this dataset repairs it before the link (METHODS.md §4.1).

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. This dataset multiplies each unit's values from 2017 by
`adj_2017`, the ratio of the emulated mean with and without the VIIRS offset (median 0.957 in 2017,
0.939 in 2024; 1 for 594 unit-years where the emulated total is below 1 DN·px,
and floored at 0.5 for 205).

### 8.5 The fixed weight

The weight is WorldPop 2024 in every year. The measure is the light of the places where people live in 2024; it
does not move when people move. The original dataset
[`dmsp-like-original-pw`](../dmsp-like-original-pw/DATA_GUIDE.md#85-the-fixed-weight) compares it with the same year's WorldPop (2015–2024).

### 8.6 Small units

The smallest unit holds 14 pixels. A mean over a few
dozen 30″ (about 928 m) pixels moves with a single pixel; border pixels belong to the unit holding their centre.

### 8.7 Light is not only where people live

Gas flares, mines, airports and roads emit light without residents. The population weight discounts unpopulated pixels.
The shared auxiliaries flag units whose light per census person exceeds ten times the national ratio
(`flag_light_pc10`).

## 9. Windows for analysis

| purpose | use | avoid |
|---|---|---|
| levels in a year | any full year | |
| growth within era 1 | 1992–2013 | |
| growth within era 2 | 2014–2016 and 2017–2024 (one window allowed: corrected) | a window across January 2017 without checking `adj_2017` |
| growth across the seam | with the interval; see the evaluation |  |

The evaluation's recommendation for each purpose: [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## 10. The anomaly flags

`validation/anomalies.csv` lists unit-years that the screens of the anomaly notebook flag on `ntl_pw_rh`: spikes and
dips, level shifts and trend changes, and spatial outliers (local Moran's I after a false-discovery-rate control, and
changes out of line with the neighbours'). Each flag has a robust score, its size, a context tag (the seam, a partial
year, the 2017 step, darkness, a small unit, ...; `candidate` when none applies) and how many of four series of the
same light flag the unit within a year (the columns are in §7). A flag is a reason to look, not a correction; the
panel is not edited. The notebook (`notebooks/anomalies.html`) shows how each screen works and how many flags chance
alone would give.
