# Data guide: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md). The statistics are
those of the annual dataset [`viirs-like-original`](../viirs-like-original/DATA_GUIDE.md), whose guide defines them in full; this
guide says what changes when they are taken month by month.

## 1. At a glance

- **What:** 39 zonal statistics of the VIIRS-like light value for each unit and month: 19 area statistics
  over the unit's land pixels, 10 people statistics over all its pixels, weighted by WorldPop 2024 population
  (§7), and 10 statistics of how unequal the light is inside the
  unit ([INEQUALITY.md](INEQUALITY.md)); and quality flags for clouds, fires and repeated months.
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every month
  from April 1992 to December 2024 (393 months): 134,799 unit-months, no gaps; the 9 departments and Bolivia
  in `data/aggregates.csv`.
- **The two headline statistics:**
  - `ntl_mean` (nW/cm²/sr): the plain mean of the VIIRS-like monthly light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out).
  - `ntl_pw` (nW/cm²/sr): the population-weighted mean of the VIIRS-like monthly light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year).
- **Two eras:** era 1, 1992-04–2012-03 (reconstructed from DMSP), and era 2, 2012-04–2024-12 (VIIRS). The seam is between March and April 2012.
- **Zeros:** `ntl_mean` is 0 in 3.7 % of unit-months, 4 units in January 2024 and 4 in August 2024; 249 units are above 0 in every month; `ntl_pw` is 0 in 6.0 % of unit-months, 4 units in January 2024 and 4 in August 2024; 234 units are above 0 in every month.
- **Judged:** the frozen seam check of amendment 2 (§8.2). The census and atlas criteria of the common evaluation are
  annual and were not applied to months; for levels and for growth over years, the evaluation's recommendations for
  the annual datasets ([`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md)) are the guide.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-monthly-original`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the statistic (the column) you use. **Cite the sources it is built from** (full entries in
[`references.bib`](references.bib)):
- **Lights.** Cheng et al. (2026), *Earth System Science Data* 18(5), 3449–3479, <https://doi.org/10.5194/essd-18-3449-2026>.
  Data: <https://doi.org/10.25442/hku.31321315.v2> (the monthly images).
- **Population (the people weight).** Bondarenko et al. (2025), WorldPop R2025A, 100 m constrained, v1, <https://doi.org/10.5258/SOTON/WP00839>.
- **The land mask (area statistics).** Pekel et al. (2016), JRC Global Surface Water, Yearly Water Classification History v1.4; MODIS
  MCD43A3 albedo and MOD13A1 NDVI (Schaaf and Wang; Didan), and SRTM (Jarvis et al., 2008), for the salt flats.
- **The flags.** Cloud-free observations: the Earth Observation Group's monthly VIIRS composites, band `cf_cvg` (Elvidge
  et al., 2017). Fires: NASA FIRMS, MODIS Collection 6 active fires (Giglio et al., 2016).
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).

**License.** The dataset is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse
freely, with attribution ([LICENSE.md](LICENSE.md)). Respect also the sources' terms: the Cheng et al. monthly images are
CC BY 4.0 on their HKU Data Hub record; WorldPop distributes its data under CC BY 4.0; the JRC Global Surface Water
data, EOG's VIIRS composites and NASA's FIRMS data are free to use with attribution; the SDSN boundaries are CC BY 4.0.

## 3. Files

| file | rows | content |
|---|---|---|
| `data/panel.csv` | 134,799 | the panel, one row per `geo_id` × `period`, sorted by both, every statistic and flag; UTF-8, comma-separated, empty = missing |
| `data/panel.dta` | 134,799 | the same, Stata 14+ (format 118), variable and value labels, one note per variable; `ym` is the month as a Stata date (`%tm`), `xtset mun_id ym` |
| `data/aggregates.csv` | 3,930 | the same statistics for the 9 departments and Bolivia, every month (§7.4) |
| `data/variables.csv` | | the dictionary below, machine-readable |
| `data/codebook.pdf` | | Stata's `describe`, `notes` and `codebook` |
| `validation/claims.json` | | the claims of these documents, for `verify_claims.py` |
| `validation/notebook_summary.json` | | the numbers the notebook's text quotes, written by the executed notebook |
| `notebooks/monthly.ipynb`, `.html` | | the months: Bolivia month by month, the seasons, clouds and fires, the seam by fifth (it reproduces `seam_stats_monthly.json`), the months against the annual dataset |
| `validation/inequality_summary.json` | | the numbers the inequality notebook's text quotes, written by the executed notebook |
| `notebooks/inequality.ipynb`, `.html` | | the inequality statistics: the electrification margin, the median unit over time, Bolivia within and between units |

The monthly source images over Bolivia, one GeoTIFF per month, are in [`rasters/viirs-like-monthly/`](../../rasters/README.md).
In [`datasets/_shared/`](../_shared/README.md), common to the six datasets: `units.csv` (the 343 units and the common
**fifth** of brightness), the census population (`pop_census`, the denominator of `ntl_pc_census`),
the boundaries, and the masks and weights on each light grid; and, in `ee_exports/viirs-like-monthly/`, Earth Engine's
reductions of every month and the flags' sources.

## 4. Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='period', values='ntl_pw')     # pick the statistic (§7)
# 12-month change, same calendar month, units lit at both ends
ok = (W['2023-08'] > 0) & (W['2024-08'] > 0)
g = np.log(W.loc[ok, '2024-08']) - np.log(W.loc[ok, '2023-08'])
print(ok.sum(), 'units; median 12-month change', g.median())
# a yearly level that keeps every month's weight: the 12-month mean
Y = P[P.year == 2024].groupby('geo_id')['ntl_pw'].mean()
```

```stata
use data/panel.dta, clear                 // xtset mun_id ym
generate d12 = S12.ln_ntl_pw            // 12-month change of the log, missing across a zero
```

Do not compute a one-month change and call it growth: the seasons move it (§8.1). Do not let any window cross
2012-03–2012-04 (§8.2).

## 5. The sources

### 5.1 Light: Cheng et al.'s monthly VIIRS-like images

The monthly images (release v2) of the global VIIRS-like nighttime light dataset of Cheng et al. (2026), from which
the annual composites of [`viirs-like-original`](../viirs-like-original/DATA_GUIDE.md#51-light-viirs-like-cheng-et-al-2026) are
averaged: the same 15-arc-second grid, radiance in nW cm⁻² sr⁻¹, 393 months.
- **April 1992 – March 2012: reconstructed from DMSP-OLS.** The Earth Observation Group's monthly DMSP-OLS
  composites, translated into VIIRS-like images by a deep network (NightNet) and corrected over time against the VIIRS
  months of April 2012 – April 2013. They are model outputs, not observations. January–March 2012 are reconstructions
  too (the source names them "simulated"), so the monthly seam is between March and April 2012.
- **April 2012 – December 2024: VIIRS.** EOG's monthly VIIRS composites, screened by a global maximum threshold.
  Gap-filling applies only poleward of 33°, never in Bolivia; where VIIRS saw a pixel through no cloud-free night of
  the month, the image is 0 (§8.5). No fire screening (§8.6).

The images are the Earth Engine asset `projects/ee-carlosmendez777/assets/viirs_like_monthly`, the HKU monthly files
loaded unchanged: a sample of 17 months read from HKU's zip files is identical, pixel for pixel
(METHODS.md §2). In January 2017 the source changed its VIIRS input; dim pixels step up (§8.4).

### 5.2 Population: the people weight

WorldPop R2025A (Bondarenko et al., 2025), 100 m, constrained, v1, for **2024**, summed into each light pixel; the
weight of every people statistic in every month. `ntl_pw_tv` uses the same year's WorldPop (2015–2024). WorldPop is a
model, not a count: for census population use `pop_census` in `datasets/_shared/bolivia343_population_annual_census.csv`.

### 5.3 The land mask

The annual dataset's mask: **permanent water of the month's year** (JRC Yearly Water Classification History; 2022–2024
use 2021) and **salt flats** in every month are left out of the area statistics. Water moves `n_px` from one year to
the next, never within a year.

### 5.4 The flags' sources

- **Cloud-free observations** (April 2012 onwards): band `cf_cvg` of EOG's monthly VIIRS composites
  (`NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG` on Earth Engine), the number of cloud-free observations of each pixel in the
  month, read on the light grid (its origin is within 0.05 % of a pixel of it).
- **Fires** (November 2000 onwards): NASA FIRMS, MODIS active fires on a grid of about 1 km (Earth Engine `FIRMS`),
  daily; a light pixel is on fire in a month if its centre lies in a FIRMS cell with a detection of confidence 30 or
  more on any day of the month.

## 6. How the dataset was built

1. **Membership.** A light pixel belongs to the unit that contains its centre, as Earth Engine rasterizes the
   boundaries; a department is the union of its units. The same as the annual datasets.
2. **Zonal statistics.** The annual datasets' local engine (`pipelines/lib/zonal.py`) reads each month's image once and
   computes every statistic of every unit, department and Bolivia exactly, the inequality statistics with the
   inequality engine (`pipelines/lib/inequality.py`). Earth Engine reduces the same months, and the two agree: every
   count exactly, the means and sums within 1e-12 (relative), the minimum, maximum and SDs within 1e-9 (METHODS.md §3).
3. **Flags.** Earth Engine reduces the two flag sources over each unit's land pixels, month by month
   (`pipelines/ee/flags_monthly.py`); `flag_repeat_months` and `flag_viirs_2012` are computed from the panel.

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. The statistics

### 7.1 The catalogue

| column | statistic | family | menu | headline |
|---|---|---|---|---|
| `n_px` | Land pixels (centre in the unit; not water that year, not salt flat) | area | Explorer |  |
| `n_px_all` | All pixels whose centre is in the unit (no mask) | people | Explorer |  |
| `pop_wp_2024` | WorldPop 2024 population on the unit's light pixels (sum of weights) | people | Explorer |  |
| `ntl_mean` | Mean light over land pixels, nW/cm²/sr (dark pixels = 0) | area | yes | yes |
| `ntl_sum` | Total light over land pixels, nW/cm²/sr x pixel | area | yes |  |
| `ntl_min` | Darkest land pixel (minimum), nW/cm²/sr | area | Explorer |  |
| `ntl_p10` | 10th percentile of land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_p25` | 25th percentile of land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_p50` | Median land pixel (50th percentile), nW/cm²/sr | area | Explorer |  |
| `ntl_p75` | 75th percentile of land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_p90` | 90th percentile of land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_p99` | 99th percentile of land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_max` | Brightest land pixel (maximum), nW/cm²/sr | area | yes |  |
| `ntl_pc_census` | Total light per person (census population): ntl_sum / pop_census | area | yes |  |
| `ntl_sd` | Standard deviation of light over land pixels, nW/cm²/sr | area | Explorer |  |
| `ntl_cv` | Coefficient of variation of land pixels: ntl_sd / ntl_mean | area | Explorer |  |
| `ntl_gini` | Gini of light over land pixels (0 = even; near 1 = in one pixel) | area | Explorer |  |
| `n_px_lit` | Land pixels above 0.4 nW | area | Explorer |  |
| `share_lit` | Share of land pixels above 0.4 nW | area | Explorer |  |
| `ntl_sum_lit` | Light summed over land pixels above 0.4 nW | area | Explorer |  |
| `ntl_mean_lit` | Mean light of land pixels above 0.4 nW (missing if none) | area | yes |  |
| `ntl_pw` | Population-weighted mean light, nW/cm²/sr (WorldPop 2024 weight, fixed) | people | yes | yes |
| `ntl_pw_p10` | Light of the 10th-percentile person, nW/cm²/sr (WorldPop 2024) | people | Explorer |  |
| `ntl_pw_p50` | Light of the median person, nW/cm²/sr (WorldPop 2024) | people | Explorer |  |
| `ntl_pw_p90` | Light of the 90th-percentile person, nW/cm²/sr (WorldPop 2024) | people | Explorer |  |
| `ntl_pw_tv` | PW mean light with the same year's WorldPop weight (2015-2024 only), nW/cm²/sr | people | Explorer |  |
| `ntl_pw_sd` | Population-weighted SD of light among residents, nW/cm²/sr | people | Explorer |  |
| `pop_lit` | WorldPop 2024 population on pixels above 0.4 nW | people | Explorer |  |
| `pop_share_lit` | Share of people (WorldPop 2024) on pixels above 0.4 nW | people | yes |  |
| `ntl_theil` | Theil T of land light | area | Explorer |  |
| `ntl_top1` | Top 1 % share of land light | area | Explorer |  |
| `ntl_pw_gini` | Gini of light among people | people | yes |  |
| `ntl_pw_theil` | Theil T of light among people | people | Explorer |  |
| `ntl_pw_top10` | Top 10 % share of light among people | people | Explorer |  |
| `ntl_pw_gini_lit` | Gini of light among people, lit only | people | yes |  |
| `ntl_lpp_gini` | Gini of light per person | people | yes |  |
| `ntl_lpp_theil` | Theil T of light per person | people | Explorer |  |
| `ntl_lpp_top10` | Top 10 % share of light per person | people | Explorer |  |
| `ntl_nldi` | Night Light Development Index: people against light (Elvidge et al. 2012) | people | Explorer |  |

**Family**, **menu** and every definition (the percentiles of land pixels and of people, the SDs, the CV and the
Gini, lit pixels) are those of the annual dataset: [its §7](../viirs-like-original/DATA_GUIDE.md#7-the-statistics). The
inequality statistics (from `ntl_theil` on) are a core set of the annual dataset's, defined in
[INEQUALITY.md](INEQUALITY.md); the columns new in 2.2 are written to 6 significant digits. The menu
rule is the annual one, applied to the 343 units × 12 months of 2024 pooled; the monthly menu is the annual menu
(DECISIONS D47) less the brightest settlement's share of the light, which the monthly datasets do not carry. On the
pooled months the rule would also admit the light of the median resident (`ntl_pw_p50`: one value is shared by
49 % of the unit-months, just under half); it stays in the Explorer's list, as in the annual series, so that the two
menus agree (`pipelines/originals/results/stats_menu_monthly.json`).

### 7.2 Months

- **`period`** (YYYY-MM) is the key with `geo_id`; `year` and `month` are its parts. The first month is 1992-04.
- **`era`** is 1 to March 2012 and 2 from April 2012; **`viirs_phase`** is 0 in era 1, 1 from April 2012 to December
  2016 and 2 from January 2017.
- In `panel.dta`, **`ym`** is the month as a Stata date (`%tm`, `ym(year, month)`) and **`mun_id`** the INE code as a
  number, for `xtset mun_id ym`.

### 7.3 `data/panel.csv` (and `panel.dta`)

| # | variable | label | units |
|---|---|---|---|
| 1 | `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) |  |
| 2 | `year` | Calendar year of the month |  |
| 3 | `month` | Calendar month of the image (1 = January ... 12 = December) |  |
| 4 | `period` | The month as text, YYYY-MM (1992-04 ... 2024-12): the time key |  |
| 5 | `era` | Era: 1 = reconstructed from DMSP (to 2012-03), 2 = VIIRS (from 2012-04) |  |
| 6 | `viirs_phase` | Input phase: 0 = to 2012-03, 1 = 2012-04 to 2016-12, 2 = from 2017-01 |  |
| 7 | `n_px` | Land pixels (centre in the unit; not water that year, not salt flat) | pixels |
| 8 | `n_px_all` | All pixels whose centre is in the unit (no mask) | pixels |
| 9 | `pop_wp_2024` | WorldPop 2024 population on the unit's light pixels (sum of weights) | persons |
| 10 | `ntl_mean` | Mean light over land pixels, nW/cm²/sr (dark pixels = 0) | nW/cm²/sr |
| 11 | `ntl_sum` | Total light over land pixels, nW/cm²/sr x pixel | nW/cm²/sr x pixel |
| 12 | `ntl_min` | Darkest land pixel (minimum), nW/cm²/sr | nW/cm²/sr |
| 13 | `ntl_p10` | 10th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 14 | `ntl_p25` | 25th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 15 | `ntl_p50` | Median land pixel (50th percentile), nW/cm²/sr | nW/cm²/sr |
| 16 | `ntl_p75` | 75th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 17 | `ntl_p90` | 90th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 18 | `ntl_p99` | 99th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 19 | `ntl_max` | Brightest land pixel (maximum), nW/cm²/sr | nW/cm²/sr |
| 20 | `ntl_pc_census` | Total light per person (census population): ntl_sum / pop_census | nW/cm²/sr x pixel per person |
| 21 | `ntl_sd` | Standard deviation of light over land pixels, nW/cm²/sr | nW/cm²/sr |
| 22 | `ntl_cv` | Coefficient of variation of land pixels: ntl_sd / ntl_mean |  |
| 23 | `ntl_gini` | Gini of light over land pixels (0 = even; near 1 = in one pixel) |  |
| 24 | `n_px_lit` | Land pixels above 0.4 nW | pixels |
| 25 | `share_lit` | Share of land pixels above 0.4 nW | share (0-1) |
| 26 | `ntl_sum_lit` | Light summed over land pixels above 0.4 nW | nW/cm²/sr x pixel |
| 27 | `ntl_mean_lit` | Mean light of land pixels above 0.4 nW (missing if none) | nW/cm²/sr |
| 28 | `ntl_pw` | Population-weighted mean light, nW/cm²/sr (WorldPop 2024 weight, fixed) | nW/cm²/sr |
| 29 | `ntl_pw_p10` | Light of the 10th-percentile person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 30 | `ntl_pw_p50` | Light of the median person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 31 | `ntl_pw_p90` | Light of the 90th-percentile person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 32 | `ntl_pw_tv` | PW mean light with the same year's WorldPop weight (2015-2024 only), nW/cm²/sr | nW/cm²/sr |
| 33 | `ntl_pw_sd` | Population-weighted SD of light among residents, nW/cm²/sr | nW/cm²/sr |
| 34 | `pop_lit` | WorldPop 2024 population on pixels above 0.4 nW | persons |
| 35 | `pop_share_lit` | Share of people (WorldPop 2024) on pixels above 0.4 nW | share (0-1) |
| 36 | `ntl_theil` | Theil T of land light |  |
| 37 | `ntl_top1` | Top 1 % share of land light | share (0-1) |
| 38 | `ntl_pw_gini` | Gini of light among people |  |
| 39 | `ntl_pw_theil` | Theil T of light among people |  |
| 40 | `ntl_pw_top10` | Top 10 % share of light among people | share (0-1) |
| 41 | `ntl_pw_gini_lit` | Gini of light among people, lit only |  |
| 42 | `ntl_lpp_gini` | Gini of light per person |  |
| 43 | `ntl_lpp_theil` | Theil T of light per person |  |
| 44 | `ntl_lpp_top10` | Top 10 % share of light per person | share (0-1) |
| 45 | `ntl_nldi` | Night Light Development Index: people against light (Elvidge et al. 2012) |  |
| 46 | `flag_mask_change` | 1 = water mask moved n_px by more than 1 % since the month before |  |
| 47 | `flag_light_pc10` | 1 = light per person above 10 x the national ratio that month |  |
| 48 | `flag_repeat_months` | 1 = a reconstructed month whose image of the unit repeats another month |  |
| 49 | `flag_obs_gap` | 1 = more than 10 % of the unit's light had no clear-sky observation |  |
| 50 | `flag_fire` | 1 = more than 10 % of the month's light fell on pixels with an active fire |  |
| 51 | `flag_viirs_2012` | 1 = one of the first VIIRS months, April to December 2012 (they sit low) |  |
| 52 | `obs_none_share` | Share of the unit's land pixels with no clear-sky VIIRS observation that month | share (0-1) |
| 53 | `obs_none_light_share` | Share of the unit's usual light on pixels not observed that month | share (0-1) |
| 54 | `fire_share` | Share of the unit's land pixels with an active fire that month (FIRMS) | share (0-1) |
| 55 | `fire_light_share` | Share of the month's light on pixels with an active fire | share (0-1) |
| 56 | `ln_ntl_mean` | ln(ntl_mean); missing where ntl_mean = 0 |  |
| 57 | `ln_ntl_pw` | ln(ntl_pw); missing where ntl_pw = 0 |  |
| 58 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 59 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 60 | `dept` | Department |  |

Definitions:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).

- **`year`**: The calendar year of the monthly light image, 1992 to 2024 (1992 starts in April).

- **`month`**: The calendar month of the monthly light image, 1 to 12. Values: 1 = January; 2 = February; 3 = March; 4 = April; 5 = May; 6 = June; 7 = July; 8 = August; 9 = September; 10 = October; 11 = November; 12 = December.

- **`period`**: The month as text, YYYY-MM, from 1992-04 to 2024-12 (393 months): with `geo_id` (or `zone`), the key of a row. It sorts in time order.

- **`era`**: The era of the month: 1 = reconstructed from DMSP, 1992-04 to 2012-03; 2 = VIIRS, 2012-04 to 2024-12. The two eras come from different sources; in the original dataset a change across 2012-03 to 2012-04 mixes growth with the change of source. Values: 1 = era 1: reconstructed from DMSP (1992-04 to 2012-03); 2 = era 2: VIIRS (2012-04 to 2024-12).

- **`viirs_phase`**: The input phase of the month: 0 = reconstructed from DMSP (1992-04 to 2012-03); 1 = VIIRS 2012-04 to 2016-12; 2 = VIIRS from 2017-01, when the source changed its VIIRS input (a step in January 2017, largest in dim units). Values: 0 = reconstructed 1992-04 to 2012-03; 1 = VIIRS 2012-04 to 2016-12; 2 = VIIRS 2017-01 to 2024-12 (new input).

- **`n_px`**: The number of the unit's land pixels: 15″ (about 464 m) pixels whose centre is in the unit that are neither permanent water in that year (JRC Yearly Water Classification, at least half of the pixel's observed area; carried from the last observed year; 2021 used for 2022-2024) nor salt flat (a fixed mask: MODIS albedo at least 0.35, NDVI below 0.10, slope below 0.5 degrees, above 3,500 m, on at least half the pixel). The members of every area statistic, and the weight that averages `ntl_mean` over units. It moves over time only with the water mask.

- **`n_px_all`**: The number of 15″ (about 464 m) pixels whose centre is in the unit, before any mask: the members of the population-weighted statistics. Constant over years.

- **`pop_wp_2024`**: The sum of the weights of the population-weighted statistics: WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area), over the pixels whose centre is in the unit; the weight that averages `ntl_pw` over units. Not census population (for that, `pop_census` in datasets/_shared/bolivia343_population_annual_census.csv).

- **`ntl_mean`**: The plain mean of the VIIRS-like monthly light value over the unit's land pixels (`n_px`): each pixel counts once and a dark pixel counts as 0; `ntl_sum` / `n_px`. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_sum`**: The sum of the light value over the unit's land pixels: `ntl_mean` x `n_px`. It grows with the unit's size; to compare units, use `ntl_mean` or `ntl_pc_census`. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_min`**: The smallest light value among the unit's land pixels. It is 0 in almost every unit: most units have at least one dark pixel (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p10`**: The 10th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(10 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p25`**: The 25th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(25 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p50`**: The 50th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(50 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p75`**: The 75th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(75 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p90`**: The 90th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(90 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_p99`**: The 99th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(99 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_max`**: The largest light value among the unit's land pixels: the brightest place of the unit. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pc_census`**: `ntl_sum` divided by `pop_census`, the INE census population interpolated between censuses (datasets/_shared/bolivia343_population_annual_census.csv): light per person with the census population, not WorldPop. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_sd`**: The standard deviation of the light value over the unit's land pixels, in the population form (the sum of squared deviations from `ntl_mean` divided by n = `n_px`, not n - 1); 0 for a unit whose land pixels are all equally bright. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_cv`**: `ntl_sd` / `ntl_mean`: the spread of the unit's land pixels relative to their mean. Missing where `ntl_mean` is 0. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_gini`**: The Gini coefficient of the light value over the unit's land pixels, dark pixels included as 0: the sum over i of (2i - n - 1) x(i), divided by n times the sum of x, where x(i) is the i-th smallest of the n = `n_px` values. 0 if every land pixel is equally bright; close to 1 if one pixel holds almost all the light. Missing where the unit's light sums to 0. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`n_px_lit`**: The number of the unit's land pixels whose value is above 0.4 nW. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`share_lit`**: The share of the unit's land pixels whose value is above 0.4 nW: the count of such pixels over `n_px`. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_sum_lit`**: The sum of the light value over the unit's land pixels whose value is above 0.4 nW. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_mean_lit`**: The mean light of the unit's land pixels whose value is above 0.4 nW: their sum over their count. Missing where no land pixel is above 0.4 nW. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pw`**: The population-weighted mean of the VIIRS-like monthly light value over the 15″ (about 464 m) pixels whose centre is in the unit: the sum of w x light over the sum of w, where w is WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area). The weight is fixed at 2024 for every year, so the statistic moves only with light. No water or salt mask: unpopulated pixels have no weight. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pw_p10`**: The light of the 10th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 10 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pw_p50`**: The light of the 50th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 50 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pw_p90`**: The light of the 90th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 90 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_pw_tv`**: As `ntl_pw`, but weighted by WorldPop R2025A population of the same year; 2015 to 2024 only (WorldPop R2025A starts in 2015), missing before, and missing in aggregates.csv (Earth Engine reduced the units only). A check of the fixed weight, not a second headline. Computed in Earth Engine only (the yearly population rasters are not shipped).

- **`ntl_pw_sd`**: The population-weighted standard deviation of the light value over the unit's pixels: the square root of the sum of w x (light - `ntl_pw`) squared over the sum of w, with the weights of `ntl_pw`. How unequal the light is among the unit's residents. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`pop_lit`**: The WorldPop 2024 population on the unit's pixels whose value is above 0.4 nW (all member pixels, no mask, as `ntl_pw`). Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`pop_share_lit`**: `pop_lit` / `pop_wp_2024`: the share of the unit's residents who live on a pixel whose value is above 0.4 nW. Computed by the local zonal engine (pipelines/lib/zonal.py) for every month, checked against Earth Engine's reductions of the same months and against an independent implementation (METHODS.md).

- **`ntl_theil`**: The Theil T index (generalized entropy, alpha = 1) of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_top1`**: The share of the unit's light held by its brightest hundredth of land pixels. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - L(0.99), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_gini`**: The Gini coefficient of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_theil`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_top10`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_gini`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_theil`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_top10`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_nldi`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop 2024) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every month (INEQUALITY.md); written to 6 significant digits. Not evaluated (QUALITY.md).

- **`flag_mask_change`**: 1 if the unit's land-pixel count `n_px` differs from the previous month's by more than 1 %; 0 otherwise and in 1992-04. The water mask is yearly, so a flag falls in a January. A change in an area statistic in a flagged month may come from the mask. Values: 0 = no; 1 = yes.

- **`flag_light_pc10`**: 1 if `ntl_pc_census` exceeds ten times the national ratio of light to census population that month: light without matching residents, such as industrial sites. Values: 0 = no; 1 = yes.

- **`flag_repeat_months`**: 1 for a month of era 1 whose image of the unit repeats another month of the same year exactly (`ntl_sum` and `ntl_pw` equal bit for bit) while the unit has some light; 0 otherwise. The reconstruction gives such months the same values, mostly in near-dark units: their month-to-month change is not observed. Values: 0 = no; 1 = yes.

- **`flag_obs_gap`**: 1 if `obs_none_light_share` exceeds 0.10 (from 2012-04; 0 before): more than a tenth of the unit's usual light fell on pixels that VIIRS did not see under clear sky that month, which the source records as 0, so the month reads darker than it was. Most common in the rainy season (December to March). Values: 0 = no; 1 = yes.

- **`flag_fire`**: 1 if `fire_light_share` exceeds 0.10 (from 2000-11; 0 before): more than a tenth of the unit's light that month fell on pixels where NASA FIRMS detected an active fire (confidence 30 or more). The source does not remove fires: such a month's light may be burning, not settlement. Most common from July to October. Values: 0 = no; 1 = yes.

- **`flag_viirs_2012`**: 1 in 2012-04 ... 2012-12, the source's first nine VIIRS months; 0 otherwise. In every fifth of units they sit 0.09 to 0.20 log points below the VIIRS era's trend (in the source itself; the annual 2012 composite too), so a change that starts or ends in them overstates or understates growth (QUALITY.md). Values: 0 = no; 1 = yes.

- **`obs_none_share`**: The share of the unit's land pixels (`n_px`) with no cloud-free VIIRS observation in the month (`cf_cvg` = 0 in NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG, read on the source's grid); missing before 2012-04. The source records such pixels as 0. For a department or Bolivia: over its units' pixels.

- **`obs_none_light_share`**: The share of the unit's light in the year's annual VIIRS-like image (land pixels) that falls on pixels with no cloud-free observation in the month: how much of the unit's usual light the month could not see; missing before 2012-04. For a department or Bolivia: the units' light, summed.

- **`fire_share`**: The share of the unit's land pixels inside a NASA FIRMS active-fire detection (MODIS, confidence 30 or more) on some day of the month; missing before 2000-11. For a department or Bolivia: over its units' pixels.

- **`fire_light_share`**: The share of the unit's light that month (land pixels) on pixels inside a FIRMS active-fire detection; missing before 2000-11. For a department or Bolivia: the units' light, summed.

- **`ln_ntl_mean`**: The natural logarithm of `ntl_mean`, missing where it is 0 (a pure log, no constant added).

- **`ln_ntl_pw`**: The natural logarithm of `ntl_pw`, missing where it is 0.

- **`ine_mun_id`**: The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string.

- **`mun_name`**: The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list).

- **`dept`**: The department (one of nine) the unit belongs to.


### 7.4 `data/aggregates.csv`

One row per department (`level` = `dept`, `zone` = its INE code) or Bolivia (`level` = `nation`, `zone` = `BO`) and
month, with the panel's statistics computed over all the member pixels of the zone, and the flags' shares over the
zone's pixels. For the plain and PW means a zone's value equals the average of its units weighted by `n_px` and by
`pop_wp_2024`. An inequality statistic of a zone is computed over the zone's own pixels too, and for each view the
zone's Theil T is also split into a part within units and a part between them ([INEQUALITY.md](INEQUALITY.md) §2):
- **`ntl_theil_within`**: The part of the zone's `ntl_theil` that is inequality within units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times the unit's own `ntl_theil`. `ntl_theil_within` + `ntl_theil_between` = `ntl_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_theil_between`**: The part of the zone's `ntl_theil` that is inequality between units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times ln(unit mean / zone mean), the means of land light. `ntl_theil_within` + `ntl_theil_between` = `ntl_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_within`**: The part of the zone's `ntl_pw_theil` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times the unit's own `ntl_pw_theil`. `ntl_pw_theil_within` + `ntl_pw_theil_between` = `ntl_pw_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_between`**: The part of the zone's `ntl_pw_theil` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times ln(unit mean / zone mean), the PW means. `ntl_pw_theil_within` + `ntl_pw_theil_between` = `ntl_pw_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_within`**: The part of the zone's `ntl_lpp_theil` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times the unit's own `ntl_lpp_theil`. `ntl_lpp_theil_within` + `ntl_lpp_theil_between` = `ntl_lpp_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_between`**: The part of the zone's `ntl_lpp_theil` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times ln(unit mean / zone mean), the means of light per person. `ntl_lpp_theil_within` + `ntl_lpp_theil_between` = `ntl_lpp_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).


## 8. Caveats: read before you regress

### 8.1 The seasons

Light has a seasonal cycle, and it is not the same in the two eras. Bolivia's value of each calendar month over the
mean of the twelve (the national zonal statistic, averaged over each era's full years: 1993–2011 and 2013–2024):

era 1 (reconstructed):

| statistic | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ntl_mean` | 0.94 | 0.96 | 0.93 | 0.98 | 0.94 | 0.97 | 0.99 | 1.07 | 1.08 | 1.08 | 1.04 | 1.03 |
| `ntl_pw` | 0.97 | 0.98 | 0.93 | 0.97 | 0.95 | 0.96 | 0.98 | 1.05 | 1.06 | 1.06 | 1.06 | 1.05 |


era 2 (VIIRS):

| statistic | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ntl_mean` | 0.88 | 0.89 | 0.89 | 0.99 | 1.02 | 1.04 | 1.07 | 1.10 | 1.06 | 1.05 | 1.04 | 0.97 |
| `ntl_pw` | 0.86 | 0.87 | 0.88 | 0.99 | 1.05 | 1.07 | 1.11 | 1.11 | 1.05 | 1.03 | 1.02 | 0.96 |


In the VIIRS era the low is January–March, the rainy season, and the high is the dry season. Part of the cycle is not
light on the ground: clouds hide light in the wet months (§8.5) and fires add it in the dry months (§8.6). The
reconstructed era has a flatter cycle with its peak later in the year: its seasons come from DMSP-OLS months through
a model. So: compare a month with the same calendar month, or use 12-month means; a seasonal adjustment fitted on one
era does not carry over to the other.

### 8.2 The seam

Between March and April 2012 the series changes from reconstructed to observed months, and the change depends on how
bright the unit is. The frozen check (amendment 2, [`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)) compares the
12-month log changes that straddle the seam with ordinary ones, by fifth of brightness. It fails for both headline
statistics:

| test | fifth 1 | fifth 2 | fifth 3 | fifth 4 | fifth 5 | gradient Q1–Q5 |
|---|---|---|---|---|---|---|
| M1, `ntl_mean`: z | +13.5 | −1.2 | −2.8 | −4.6 | −2.4 | +10.7 |
| M3, `ntl_mean`: z | +35.0 | +1.6 | −2.5 | −3.8 | −2.6 | +11.0 |
| M1, `ntl_pw`: z | +66.0 | +17.9 | +3.0 | +1.3 | +1.5 | +45.3 |
| M3, `ntl_pw`: z | +108.9 | +31.9 | +0.6 | −1.4 | −0.9 | +50.9 |

M1 is the seam block of twelve 12-month windows against 324 ordinary blocks; M3 the seasonally adjusted change
from March to April 2012 against 390 ordinary one-month changes. In log points, by fifth (seam block
less the ordinary median):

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


A unit fixed effect does not remove a break that depends on brightness. Use growth within an era, or the
reharmonized [`viirs-like-monthly-reharmonized`](../viirs-like-monthly-reharmonized/README.md) with its caveats.

### 8.3 The first VIIRS months

April–December 2012 (`flag_viirs_2012` = 1, 3,087 unit-months) sit below the VIIRS era's trend in every
fifth, in the source itself: the 12-month changes that start in those months exceed the ordinary ones by
+0.18, +0.13, +0.12 (fifths 1, 3, 5) for the plain mean and +0.19, +0.09, +0.13 (fifths 1, 3, 5) for the PW mean, in log points. Do not use them as base
months.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. Dim units step up: the 12-month changes that straddle the step exceed the ordinary ones by +0.66 in the darkest fifth and +0.06 in the brightest for the plain mean; +0.26 in the darkest fifth and −0.02 in the brightest for the PW mean.Do not let a window cross January 2017 without a dummy for 2017–2024.

### 8.5 Clouds

From April 2012, where VIIRS saw a pixel through no cloud-free night of the month the source's value is 0 (every pixel
lit in the annual image but unobserved in the month reads 0 in the probed months: `pipelines/ee/probes/results/p7_monthly_sources.json`).
A cloudy month reads darker than it was. `obs_none_share` is the share of the unit's land pixels without a cloud-free
observation; `obs_none_light_share`, the share of the unit's usual light (the year's annual image) that lies in them.
`flag_obs_gap` = 1 when that share exceeds 10 %. Before April 2012 the source has no such information; the
reconstructed months are complete by construction.

### 8.6 Fires

The source screens no fires. `fire_share` is the share of the unit's land pixels on fire in the month (FIRMS,
November 2000 onwards), `fire_light_share` the share of the month's light in them; `flag_fire` = 1 when it exceeds 10 %.
Fires are a dry-season matter in Bolivia (§8.9).

### 8.7 Reconstructed and repeated months

Era-1 months are model outputs. In 5,730 unit-months (164 units) the unit's image repeats another month of
the same year exactly while it has light (`flag_repeat_months` = 1), mostly in dim units: there the change from month
to month was not observed. Within era 1, prefer 12-month means or changes between years.

### 8.8 Zeros and logs

`ntl_mean` is 0 in 3.7 % of unit-months (4.6 % in era 1, 2.2 % in era 2); from August 2013 to August 2024,
329 units are above 0 at both ends.
`ntl_pw` is 0 in 6.0 % of unit-months (8.5 % in era 1, 2.2 % in era 2); from August 2013 to August 2024,
328 units are above 0 at both ends.
`ln_ntl_mean` and `ln_ntl_pw` are missing at 0: report how many units a growth rate uses. A month has more zeros than a
year, and the wet months more than the dry ones.

### 8.9 The flags by calendar month

Unit-months flagged, by calendar month:

| flag | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `flag_obs_gap` | 332 | 360 | 297 | 29 | 10 | 2 | 1 | 1 | 8 | 15 | 72 | 226 | 1,353 |
| `flag_fire` | 98 | 106 | 116 | 98 | 86 | 164 | 411 | 783 | 985 | 722 | 284 | 115 | 3,968 |
| `flag_repeat_months` | 539 | 564 | 382 | 408 | 411 | 420 | 407 | 443 | 439 | 480 | 501 | 736 | 5,730 |


### 8.10 The months and the annual dataset

The mean of a year's months is not the annual composite of [`viirs-like-original`](../viirs-like-original/README.md): the source
recalibrated its annual composites. Unit by unit, the mean of the months over the annual value of the plain mean
has a median of 1.010 in era 1 (1992–2011) and 0.993 in era 2 (2013–2024); for 2012 it is
0.958, because the annual 2012 averages April–December and the months include January–March.Do not mix the two datasets in one series.

### 8.11 The fixed people weight, the moving mask, small units

The people weight is WorldPop 2024 in every month; a people statistic moves only with light (and so does an
inequality statistic of the people: the yearly-people `_tv` columns are in the annual datasets only). The water mask changes
once a year, in January (`flag_mask_change`: 126 unit-months of 17 units). The smallest unit
holds a few dozen pixels: a month's maximum and upper percentiles move with one pixel.

## 9. Windows for analysis

| purpose | use | avoid |
|---|---|---|
| seasonality | the VIIRS era, 2013–2024, with `flag_obs_gap` and `flag_fire` | mixing the eras' profiles |
| short shocks | 12-month changes (same calendar month), within an era | one-month changes; base months in April–December 2012 |
| growth within era 2 | 12-month means or same-month changes, 2013-01 to 2016-12 and 2017-01 to 2024-12 | a window across January 2017 without a dummy |
| growth within era 1 | 12-month means, 1993–2011 | month-to-month changes where `flag_repeat_months` = 1 |
| growth across the seam | the reharmonized dataset | any window spanning 2012-03–2012-04 |
| levels and long-run growth | the annual datasets and the evaluation's recommendation | |
