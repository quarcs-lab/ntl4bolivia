# Data guide: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md). The statistics are
those of the annual dataset [`viirs-like-reharmonized`](../viirs-like-reharmonized/DATA_GUIDE.md), whose guide defines them in full; this
guide says what changes when they are taken month by month.

## 1. At a glance

- **What:** 32 zonal statistics of the VIIRS-like light value for each unit and month: 15 area statistics
  over the unit's land pixels, 7 people statistics over all its pixels, weighted by WorldPop 2024 population
  (§7), with era 1 linked to era 2 unit by unit, and 10 statistics of how unequal the light is inside the
  unit ([INEQUALITY.md](INEQUALITY.md)); and quality flags for clouds, fires and repeated months.
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every month
  from April 1992 to December 2024 (393 months): 134,799 unit-months, no gaps; the 9 departments and Bolivia
  in `data/aggregates.csv`.
- **The two headline statistics:**
  - `ntl_mean_rh` (nW/cm²/sr): the plain mean of the VIIRS-like monthly light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out); 95 % interval `ntl_mean_rh_lo`–`ntl_mean_rh_hi` in era 1.
  - `ntl_pw_rh` (nW/cm²/sr): the population-weighted mean of the VIIRS-like monthly light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year); 95 % interval `ntl_pw_rh_lo`–`ntl_pw_rh_hi` in era 1.
- **Two eras:** era 1, 1992-04–2012-03 (reconstructed from DMSP), and era 2, 2012-04–2024-12 (VIIRS). The seam is between March and April 2012.
- **Zeros:** `ntl_mean_rh` is 0 in 3.8 % of unit-months, 4 units in January 2024 and 4 in August 2024; 244 units are above 0 in every month; `ntl_pw_rh` is 0 in 6.1 % of unit-months, 4 units in January 2024 and 4 in August 2024; 231 units are above 0 in every month.
- **Judged:** the frozen seam check of amendment 2 (§8.2). The census and atlas criteria of the common evaluation are
  annual and were not applied to months; for levels and for growth over years, the evaluation's recommendations for
  the annual datasets ([`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md)) are the guide.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-monthly-reharmonized`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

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
| `data/links.csv` | 686 | the links of each unit, one row per unit and family (§7.5) |
| `validation/placebo_tasks.csv` | | the backtest tasks of each family (§7.6) |
| `validation/claims.json` | | the claims of these documents, for `verify_claims.py` |
| `validation/notebook_summary.json` | | the numbers the notebook's text quotes, written by the executed notebook |
| `notebooks/monthly.ipynb`, `.html` | | the months: Bolivia month by month, the seasons, clouds and fires, the seam by fifth (it reproduces `seam_stats_monthly.json`), the months against the annual dataset |
| `validation/inequality_summary.json` | | the numbers the inequality notebook's text quotes, written by the executed notebook |
| `notebooks/inequality.ipynb`, `.html` | | the inequality statistics: the electrification margin, the median unit over time, Bolivia within and between units |

The monthly source images over Bolivia, one GeoTIFF per month, are in [`rasters/viirs-like-monthly/`](../../rasters/README.md).
In [`datasets/_shared/`](../_shared/README.md), common to the six datasets: `units.csv` (the 343 units and the common
**fifth** of brightness), the census population (`pop_census`, the denominator of `ntl_pc_census_rh`),
the boundaries, and the masks and weights on each light grid; and, in `ee_exports/viirs-like-monthly/`, Earth Engine's
reductions of every month and the flags' sources.

## 4. Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='period', values='ntl_pw_rh')     # pick the statistic (§7)
# 12-month change, same calendar month, units lit at both ends
ok = (W['2023-08'] > 0) & (W['2024-08'] > 0)
g = np.log(W.loc[ok, '2024-08']) - np.log(W.loc[ok, '2023-08'])
print(ok.sum(), 'units; median 12-month change', g.median())
# a yearly level that keeps every month's weight: the 12-month mean
Y = P[P.year == 2024].groupby('geo_id')['ntl_pw_rh'].mean()
```

```stata
use data/panel.dta, clear                 // xtset mun_id ym
generate d12 = S12.ln_ntl_pw_rh            // 12-month change of the log, missing across a zero
```

Do not compute a one-month change and call it growth: the seasons move it (§8.1).

## 5. The sources

### 5.1 Light: Cheng et al.'s monthly VIIRS-like images

The monthly images (release v2) of the global VIIRS-like nighttime light dataset of Cheng et al. (2026), from which
the annual composites of [`viirs-like-reharmonized`](../viirs-like-reharmonized/DATA_GUIDE.md#51-light-viirs-like-cheng-et-al-2026) are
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
weight of every people statistic in every month. WorldPop is a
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
2. **Zonal statistics.** The same zonal engine, applied to the reharmonized images of the two families below, month by month.
3. **Reharmonization.** The annual VIIRS-like machinery, re-fitted on the **yearly means of the monthly images** (2012:
   the mean of its nine VIIRS months), estimates each unit's link of each family; the VIIRS era is corrected pixel by
   pixel (from January 2017 an offset c0 = 0.1060 nW is subtracted, and values below a floor F = 0.17 nW are
   set to 0, from April 2012). Every era-1 month, January–March 2012 included, is multiplied by the unit's link:
   exp(`link_ln_mean`) for the **mean-link image**, exp(`link_ln_pw`) for the **PW-link image** (METHODS.md §5).
4. **Two families.** Every area statistic is computed on the mean-link image, every people statistic on the PW-link
   image. Statistics that a link cannot rescale are left out: they are in [`viirs-like-monthly-original`](../viirs-like-monthly-original/DATA_GUIDE.md). The
   inequality statistics, which ignore scale, are computed on the image of their family, with the lit pixels of the
   source image ([INEQUALITY.md](INEQUALITY.md) §6).
5. **Flags.** Earth Engine reduces the two flag sources over each unit's land pixels, month by month
   (`pipelines/ee/flags_monthly.py`); `flag_repeat_months` and `flag_viirs_2012` are computed from the panel.

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. The statistics

### 7.1 The catalogue

| column | statistic | family | menu | headline |
|---|---|---|---|---|
| `n_px` | Land pixels (centre in the unit; not water that year, not salt flat) | area | Explorer |  |
| `n_px_all` | All pixels whose centre is in the unit (no mask) | people | Explorer |  |
| `pop_wp_2024` | WorldPop 2024 population on the unit's light pixels (sum of weights) | people | Explorer |  |
| `ntl_mean_rh` | Reharmonized mean light over land pixels, nW/cm²/sr (mean link) | area | yes | yes |
| `ntl_sum_rh` | Reharmonized total light over land pixels, nW/cm²/sr x pixel (mean link) | area | yes |  |
| `ntl_min_rh` | Reharmonized darkest land pixel (minimum), nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p10_rh` | Reharmonized 10th percentile of land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p25_rh` | Reharmonized 25th percentile of land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p50_rh` | Reharmonized median land pixel, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p75_rh` | Reharmonized 75th percentile of land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p90_rh` | Reharmonized 90th percentile of land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_p99_rh` | Reharmonized 99th percentile of land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_max_rh` | Reharmonized brightest land pixel (maximum), nW/cm²/sr (mean link) | area | yes |  |
| `ntl_pc_census_rh` | Reharmonized total light per person (census): ntl_sum_rh / pop_census | area | yes |  |
| `ntl_sd_rh` | Reharmonized SD of light over land pixels, nW/cm²/sr (mean link) | area | Explorer |  |
| `ntl_cv_rh` | Coefficient of variation of reharmonized light, land pixels (mean link image) | area | Explorer |  |
| `ntl_gini_rh` | Gini of reharmonized light over land pixels (mean link image) | area | Explorer |  |
| `ntl_pw_rh` | Reharmonized PW mean light, nW/cm²/sr (PW link) | people | yes | yes |
| `ntl_pw_p10_rh` | Reharmonized light of the 10th-percentile person, nW/cm²/sr (PW link) | people | Explorer |  |
| `ntl_pw_p50_rh` | Reharmonized light of the median person, nW/cm²/sr (PW link) | people | Explorer |  |
| `ntl_pw_p90_rh` | Reharmonized light of the 90th-percentile person, nW/cm²/sr (PW link) | people | Explorer |  |
| `ntl_pw_sd_rh` | Reharmonized PW SD of light among residents, nW/cm²/sr (PW link) | people | Explorer |  |
| `ntl_theil_rh` | Reharmonized Theil T of land light (mean link image) | area | Explorer |  |
| `ntl_top1_rh` | Reharmonized top 1 % share of land light (mean link image) | area | Explorer |  |
| `ntl_pw_gini_rh` | Reharmonized Gini of light among people (PW link image) | people | yes |  |
| `ntl_pw_theil_rh` | Reharmonized Theil T of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_top10_rh` | Reharmonized top 10 % share of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_gini_lit_rh` | Reharmonized Gini of light among people, lit only (PW link image) | people | yes |  |
| `ntl_lpp_gini_rh` | Reharmonized Gini of light per person (PW link image) | people | yes |  |
| `ntl_lpp_theil_rh` | Reharmonized Theil T of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_top10_rh` | Reharmonized top 10 % share of light per person (PW link image) | people | Explorer |  |
| `ntl_nldi_rh` | Reharmonized Night Light Development Index (PW link image) | people | Explorer |  |

**Family**, **menu** and every definition (the percentiles of land pixels and of people, the SDs, the CV and the
Gini) are those of the annual dataset: [its §7](../viirs-like-reharmonized/DATA_GUIDE.md#7-the-statistics). The
inequality statistics (from `ntl_theil_rh` on) are a core set of the annual dataset's, defined in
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
| 10 | `ntl_mean_rh` | Reharmonized mean light over land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 11 | `ntl_sum_rh` | Reharmonized total light over land pixels, nW/cm²/sr x pixel (mean link) | nW/cm²/sr x pixel |
| 12 | `ntl_min_rh` | Reharmonized darkest land pixel (minimum), nW/cm²/sr (mean link) | nW/cm²/sr |
| 13 | `ntl_p10_rh` | Reharmonized 10th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 14 | `ntl_p25_rh` | Reharmonized 25th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 15 | `ntl_p50_rh` | Reharmonized median land pixel, nW/cm²/sr (mean link) | nW/cm²/sr |
| 16 | `ntl_p75_rh` | Reharmonized 75th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 17 | `ntl_p90_rh` | Reharmonized 90th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 18 | `ntl_p99_rh` | Reharmonized 99th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 19 | `ntl_max_rh` | Reharmonized brightest land pixel (maximum), nW/cm²/sr (mean link) | nW/cm²/sr |
| 20 | `ntl_pc_census_rh` | Reharmonized total light per person (census): ntl_sum_rh / pop_census | nW/cm²/sr x pixel per person |
| 21 | `ntl_sd_rh` | Reharmonized SD of light over land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 22 | `ntl_cv_rh` | Coefficient of variation of reharmonized light, land pixels (mean link image) |  |
| 23 | `ntl_gini_rh` | Gini of reharmonized light over land pixels (mean link image) |  |
| 24 | `ntl_pw_rh` | Reharmonized PW mean light, nW/cm²/sr (PW link) | nW/cm²/sr |
| 25 | `ntl_pw_p10_rh` | Reharmonized light of the 10th-percentile person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 26 | `ntl_pw_p50_rh` | Reharmonized light of the median person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 27 | `ntl_pw_p90_rh` | Reharmonized light of the 90th-percentile person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 28 | `ntl_pw_sd_rh` | Reharmonized PW SD of light among residents, nW/cm²/sr (PW link) | nW/cm²/sr |
| 29 | `ntl_theil_rh` | Reharmonized Theil T of land light (mean link image) |  |
| 30 | `ntl_top1_rh` | Reharmonized top 1 % share of land light (mean link image) | share (0-1) |
| 31 | `ntl_pw_gini_rh` | Reharmonized Gini of light among people (PW link image) |  |
| 32 | `ntl_pw_theil_rh` | Reharmonized Theil T of light among people (PW link image) |  |
| 33 | `ntl_pw_top10_rh` | Reharmonized top 10 % share of light among people (PW link image) | share (0-1) |
| 34 | `ntl_pw_gini_lit_rh` | Reharmonized Gini of light among people, lit only (PW link image) |  |
| 35 | `ntl_lpp_gini_rh` | Reharmonized Gini of light per person (PW link image) |  |
| 36 | `ntl_lpp_theil_rh` | Reharmonized Theil T of light per person (PW link image) |  |
| 37 | `ntl_lpp_top10_rh` | Reharmonized top 10 % share of light per person (PW link image) | share (0-1) |
| 38 | `ntl_nldi_rh` | Reharmonized Night Light Development Index (PW link image) |  |
| 39 | `ntl_mean_rh_lo` | Lower end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 40 | `ntl_mean_rh_hi` | Upper end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 41 | `ntl_mean_rh_rs` | ntl_mean_rh on the reconstruction's scale: era 1 unlinked, era 2 / link | nW/cm²/sr (reconstruction scale) |
| 42 | `ntl_pw_rh_lo` | Lower end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | nW/cm²/sr |
| 43 | `ntl_pw_rh_hi` | Upper end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | nW/cm²/sr |
| 44 | `ntl_pw_rh_rs` | ntl_pw_rh on the reconstruction's scale: era 1 unlinked, era 2 / link | nW/cm²/sr (reconstruction scale) |
| 45 | `flag_rh_dark_mean` | 1 = era-1 source plain mean over land is 0 here, so ntl_mean_rh = 0 x link = 0 |  |
| 46 | `flag_rh_dark_pw` | 1 = era-1 source population-weighted mean is 0 here, so ntl_pw_rh = 0 x link = 0 |  |
| 47 | `flag_repeat_months` | 1 = a reconstructed month whose image of the unit repeats another month |  |
| 48 | `flag_obs_gap` | 1 = more than 10 % of the unit's light had no clear-sky observation |  |
| 49 | `flag_fire` | 1 = more than 10 % of the month's light fell on pixels with an active fire |  |
| 50 | `flag_viirs_2012` | 1 = one of the first VIIRS months, April to December 2012 (they sit low) |  |
| 51 | `obs_none_share` | Share of the unit's land pixels with no clear-sky VIIRS observation that month | share (0-1) |
| 52 | `obs_none_light_share` | Share of the unit's usual light on pixels not observed that month | share (0-1) |
| 53 | `fire_share` | Share of the unit's land pixels with an active fire that month (FIRMS) | share (0-1) |
| 54 | `fire_light_share` | Share of the month's light on pixels with an active fire | share (0-1) |
| 55 | `ln_ntl_mean_rh` | ln(ntl_mean_rh); missing where it is 0 |  |
| 56 | `ln_ntl_pw_rh` | ln(ntl_pw_rh); missing where it is 0 |  |
| 57 | `link_ln_mean` | The unit's mean link, ln L (posterior; constant over years) |  |
| 58 | `link_sd_mean` | Total s.d. of link_ln_mean (posterior and common error); 95 % = +-1.96 sd |  |
| 59 | `link_common_sd_mean` | Common-error s.d. of the mean link in the unit's fifth (does not average out) |  |
| 60 | `link_weight_mean` | Weight on the unit's own raw mean link (0 = prior only, not identified) |  |
| 61 | `link_identified_mean` | 1 = own mean link measured (both sides usable in the anchor year) |  |
| 62 | `link_ln_pw` | The unit's PW link, ln L (posterior; constant over years) |  |
| 63 | `link_sd_pw` | Total s.d. of link_ln_pw (posterior and common error); 95 % = +-1.96 sd |  |
| 64 | `link_common_sd_pw` | Common-error s.d. of the PW link in the unit's fifth (does not average out) |  |
| 65 | `link_weight_pw` | Weight on the unit's own raw PW link (0 = prior only, not identified) |  |
| 66 | `link_identified_pw` | 1 = own PW link measured (both sides usable in the anchor year) |  |
| 67 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 68 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 69 | `dept` | Department |  |
| 70 | `fifth` | Common fifth of brightness (1 = darkest; VIIRS-like PW mean 2009-2011) |  |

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

- **`ntl_mean_rh`**: The plain mean of the VIIRS-like monthly light value over the unit's land pixels (`n_px`): each pixel counts once and a dark pixel counts as 0; `ntl_sum` / `n_px`. Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on this statistic (on the yearly means of the months). The monthly seam check of the evaluation (amendment 2) judged the original monthly dataset, not this one; its descriptive run on this statistic is in pipelines/reharmonize/results/seam_stats_monthly.json (QUALITY.md). Computed by the reharmonization (pipelines/reharmonize) and checked against the zonal engine on each month's image and against Earth Engine's image of the family on a sample of months.

- **`ntl_sum_rh`**: The sum of the light value over the unit's land pixels: `ntl_mean` x `n_px`. It grows with the unit's size; to compare units, use `ntl_mean` or `ntl_pc_census`. Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_min_rh`**: The smallest light value among the unit's land pixels. It is 0 in almost every unit: most units have at least one dark pixel (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p10_rh`**: The 10th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(10 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p25_rh`**: The 25th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(25 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p50_rh`**: The 50th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(50 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p75_rh`**: The 75th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(75 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p90_rh`**: The 90th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(90 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p99_rh`**: The 99th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(99 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_max_rh`**: The largest light value among the unit's land pixels: the brightest place of the unit. Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pc_census_rh`**: `ntl_sum` divided by `pop_census`, the INE census population interpolated between censuses (datasets/_shared/bolivia343_population_annual_census.csv): light per person with the census population, not WorldPop. Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_sd_rh`**: The standard deviation of the light value over the unit's land pixels, in the population form (the sum of squared deviations from `ntl_mean` divided by n = `n_px`, not n - 1); 0 for a unit whose land pixels are all equally bright. Reharmonized: the same statistic of the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_cv_rh`**: `ntl_sd` / `ntl_mean`: the spread of the unit's land pixels relative to their mean. Missing where `ntl_mean` is 0. Reharmonized: the same statistic computed on the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_gini_rh`**: The Gini coefficient of the light value over the unit's land pixels, dark pixels included as 0: the sum over i of (2i - n - 1) x(i), divided by n times the sum of x, where x(i) is the i-th smallest of the n = `n_px` values. 0 if every land pixel is equally bright; close to 1 if one pixel holds almost all the light. Missing where the unit's light sums to 0. Reharmonized: the same statistic computed on the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_rh`**: The population-weighted mean of the VIIRS-like monthly light value over the 15″ (about 464 m) pixels whose centre is in the unit: the sum of w x light over the sum of w, where w is WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area). The weight is fixed at 2024 for every year, so the statistic moves only with light. No water or salt mask: unpopulated pixels have no weight. Reharmonized: the same statistic of the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on this statistic (on the yearly means of the months). The monthly seam check of the evaluation (amendment 2) judged the original monthly dataset, not this one; its descriptive run on this statistic is in pipelines/reharmonize/results/seam_stats_monthly.json (QUALITY.md). Computed by the reharmonization (pipelines/reharmonize) and checked against the zonal engine on each month's image and against Earth Engine's image of the family on a sample of months.

- **`ntl_pw_p10_rh`**: The light of the 10th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 10 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_p50_rh`**: The light of the 50th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 50 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_p90_rh`**: The light of the 90th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 90 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_sd_rh`**: The population-weighted standard deviation of the light value over the unit's pixels: the square root of the sum of w x (light - `ntl_pw`) squared over the sum of w, with the weights of `ntl_pw`. How unequal the light is among the unit's residents. Reharmonized: the same statistic of the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month, and Earth Engine builds the same image): in era 1 (1992-04 to 2012-03) each pixel is the reconstructed month times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-04 to 2024-12) each pixel is the VIIRS value with the January 2017 offset c0 = 0.105985 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.17 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_top1_rh`**: The share of the unit's light held by its brightest hundredth of land pixels. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - L(0.99), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the mean link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_gini_rh`**: The Gini coefficient of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_top10_rh`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit_rh`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_rh`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_lpp_top10_rh`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_nldi_rh`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop 2024) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. Reharmonized: the same statistic computed on the PW link's image of the month (not shipped: pipelines/reharmonize/monthly_rh.py rebuilds any month), with the pixels that are lit read from the source image. It ignores scale, so in a month where each unit's image is the source times one factor it equals the original monthly dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which months). Written to 6 significant digits. Not evaluated (QUALITY.md).

- **`ntl_mean_rh_lo`**: Era 1: the era-1 plain mean over land times exp(`link_ln_mean` - 1.96 x `link_sd_mean`), the lower end of a 95 % interval that carries the uncertainty of the link. Era 2: equal to `ntl_mean_rh` (era 2 is not linked).

- **`ntl_mean_rh_hi`**: Era 1: the era-1 plain mean over land times exp(`link_ln_mean` + 1.96 x `link_sd_mean`). Era 2: equal to `ntl_mean_rh`.

- **`ntl_mean_rh_rs`**: `ntl_mean_rh` expressed on the era-1 (reconstruction) scale instead: era 1 is the reconstruction's own plain mean over land (no link), era 2 is `ntl_mean_rh` divided by exp(`link_ln_mean`). Growth within an era equals that of `ntl_mean_rh`; only the level of era 2 differs.

- **`ntl_pw_rh_lo`**: Era 1: the era-1 population-weighted mean times exp(`link_ln_pw` - 1.96 x `link_sd_pw`), the lower end of a 95 % interval that carries the uncertainty of the link. Era 2: equal to `ntl_pw_rh` (era 2 is not linked).

- **`ntl_pw_rh_hi`**: Era 1: the era-1 population-weighted mean times exp(`link_ln_pw` + 1.96 x `link_sd_pw`). Era 2: equal to `ntl_pw_rh`.

- **`ntl_pw_rh_rs`**: `ntl_pw_rh` expressed on the era-1 (reconstruction) scale instead: era 1 is the reconstruction's own population-weighted mean (no link), era 2 is `ntl_pw_rh` divided by exp(`link_ln_pw`). Growth within an era equals that of `ntl_pw_rh`; only the level of era 2 differs.

- **`flag_rh_dark_mean`**: 1 in era-1 unit-years whose era-1 source plain mean over land is 0: `ntl_mean_rh` is then 0 (0 times the mean link), a lower bound rather than a measurement of the unit's light; so are the family's other statistics. 0 elsewhere. Values: 0 = no; 1 = yes.

- **`flag_rh_dark_pw`**: 1 in era-1 unit-years whose era-1 source population-weighted mean is 0: `ntl_pw_rh` is then 0 (0 times the PW link), a lower bound rather than a measurement of the unit's light; so are the family's other statistics. 0 elsewhere. Values: 0 = no; 1 = yes.

- **`flag_repeat_months`**: 1 for a month of era 1 whose image of the unit repeats another month of the same year exactly (`ntl_sum` and `ntl_pw` equal bit for bit) while the unit has some light; 0 otherwise. The reconstruction gives such months the same values, mostly in near-dark units: their month-to-month change is not observed. Values: 0 = no; 1 = yes.

- **`flag_obs_gap`**: 1 if `obs_none_light_share` exceeds 0.10 (from 2012-04; 0 before): more than a tenth of the unit's usual light fell on pixels that VIIRS did not see under clear sky that month, which the source records as 0, so the month reads darker than it was. Most common in the rainy season (December to March). Values: 0 = no; 1 = yes.

- **`flag_fire`**: 1 if `fire_light_share` exceeds 0.10 (from 2000-11; 0 before): more than a tenth of the unit's light that month fell on pixels where NASA FIRMS detected an active fire (confidence 30 or more). The source does not remove fires: such a month's light may be burning, not settlement. Most common from July to October. Values: 0 = no; 1 = yes.

- **`flag_viirs_2012`**: 1 in 2012-04 ... 2012-12, the source's first nine VIIRS months; 0 otherwise. In every fifth of units they sit 0.09 to 0.20 log points below the VIIRS era's trend (in the source itself; the annual 2012 composite too), so a change that starts or ends in them overstates or understates growth (QUALITY.md). Values: 0 = no; 1 = yes.

- **`obs_none_share`**: The share of the unit's land pixels (`n_px`) with no cloud-free VIIRS observation in the month (`cf_cvg` = 0 in NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG, read on the source's grid); missing before 2012-04. The source records such pixels as 0. For a department or Bolivia: over its units' pixels.

- **`obs_none_light_share`**: The share of the unit's light in the year's annual VIIRS-like image (land pixels) that falls on pixels with no cloud-free observation in the month: how much of the unit's usual light the month could not see; missing before 2012-04. For a department or Bolivia: the units' light, summed.

- **`fire_share`**: The share of the unit's land pixels inside a NASA FIRMS active-fire detection (MODIS, confidence 30 or more) on some day of the month; missing before 2000-11. For a department or Bolivia: over its units' pixels.

- **`fire_light_share`**: The share of the unit's light that month (land pixels) on pixels inside a FIRMS active-fire detection; missing before 2000-11. For a department or Bolivia: the units' light, summed.

- **`ln_ntl_mean_rh`**: The natural logarithm of `ntl_mean_rh`, missing where it is 0.

- **`ln_ntl_pw_rh`**: The natural logarithm of `ntl_pw_rh`, missing where it is 0.

- **`link_ln_mean`**: The unit's mean link on the log scale: the posterior (empirical-Bayes, t random effect) of ln L, the log ratio of the era-2 to the era-1 plain mean over land in the 2013 anchor year. Era 1 of every statistic of the family is the era-1 source times exp(`link_ln_mean`). Constant over years; `links.csv` (rows with family = mean) gives its parts (`ln_L_hat`, `prior`, `weight`).

- **`link_sd_mean`**: The total standard deviation of the mean link: the square root of the posterior variance plus the common error of the unit's fifth (`link_common_sd_mean` squared). The era-1 interval of a statistic of the family is its value times exp(+-1.96 x `link_sd_mean`).

- **`link_common_sd_mean`**: The part of the mean link's error shared by all units of a fifth (the s.d. of the fifth's median error across backtest tasks). It does not average out when units are aggregated: for a total over many units of one fifth, the link error is at least this.

- **`link_weight_mean`**: The shrinkage weight on the unit's own raw link `ln_L_hat`; the rest goes to the prior predicted from its fifth group and department. 0 for units not identified (`link_identified_mean` = 0).

- **`link_identified_mean`**: 1 if the unit's own raw mean link could be measured: on both sides of the anchor, the plain mean over land x pixels at least 1 nW/cm²/sr x pixel and at least 2 lit pixels (the VIIRS-like side may use its first usable year of 2014-2016). 0: the link is the prior only, predicted from brighter units of its group; its interval is wide and its level may be biased for very dark units (QUALITY.md). Values: 0 = no; 1 = yes.

- **`link_ln_pw`**: The unit's PW link on the log scale: the posterior (empirical-Bayes, t random effect) of ln L, the log ratio of the era-2 to the era-1 population-weighted mean in the 2013 anchor year. Era 1 of every statistic of the family is the era-1 source times exp(`link_ln_pw`). Constant over years; `links.csv` (rows with family = pw) gives its parts (`ln_L_hat`, `prior`, `weight`).

- **`link_sd_pw`**: The total standard deviation of the PW link: the square root of the posterior variance plus the common error of the unit's fifth (`link_common_sd_pw` squared). The era-1 interval of a statistic of the family is its value times exp(+-1.96 x `link_sd_pw`).

- **`link_common_sd_pw`**: The part of the PW link's error shared by all units of a fifth (the s.d. of the fifth's median error across backtest tasks). It does not average out when units are aggregated: for a total over many units of one fifth, the link error is at least this.

- **`link_weight_pw`**: The shrinkage weight on the unit's own raw link `ln_L_hat`; the rest goes to the prior predicted from its fifth group and department. 0 for units not identified (`link_identified_pw` = 0).

- **`link_identified_pw`**: 1 if the unit's own raw PW link could be measured: on both sides of the anchor, the population-weighted mean x pixels at least 1 nW/cm²/sr x pixel and at least 2 lit pixels (the VIIRS-like side may use its first usable year of 2014-2016). 0: the link is the prior only, predicted from brighter units of its group; its interval is wide and its level may be biased for very dark units (QUALITY.md). Values: 0 = no; 1 = yes.

- **`ine_mun_id`**: The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string.

- **`mun_name`**: The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list).

- **`dept`**: The department (one of nine) the unit belongs to.

- **`fifth`**: The unit's fifth of brightness, the same in every dataset of NTL4Bolivia, annual and monthly: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation. Values: 1 = 1 darkest; 2 = 2; 3 = 3; 4 = 4; 5 = 5 brightest.


### 7.4 `data/aggregates.csv`

One row per department (`level` = `dept`, `zone` = its INE code) or Bolivia (`level` = `nation`, `zone` = `BO`) and
month, with the panel's statistics computed over all the member pixels of the zone, and the flags' shares over the
zone's pixels. For the plain and PW means a zone's value equals the average of its units weighted by `n_px` and by
`pop_wp_2024`. An inequality statistic of a zone is computed over the zone's own pixels too, and for each view the
zone's Theil T is also split into a part within units and a part between them ([INEQUALITY.md](INEQUALITY.md) §2):
- **`ntl_theil_within_rh`**: The part of the zone's `ntl_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times the unit's own `ntl_theil_rh`. `ntl_theil_within_rh` + `ntl_theil_between_rh` = `ntl_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_theil_between_rh`**: The part of the zone's `ntl_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times ln(unit mean / zone mean), the means of land light. `ntl_theil_within_rh` + `ntl_theil_between_rh` = `ntl_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_within_rh`**: The part of the zone's `ntl_pw_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times the unit's own `ntl_pw_theil_rh`. `ntl_pw_theil_within_rh` + `ntl_pw_theil_between_rh` = `ntl_pw_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_between_rh`**: The part of the zone's `ntl_pw_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times ln(unit mean / zone mean), the PW means. `ntl_pw_theil_within_rh` + `ntl_pw_theil_between_rh` = `ntl_pw_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_within_rh`**: The part of the zone's `ntl_lpp_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times the unit's own `ntl_lpp_theil_rh`. `ntl_lpp_theil_within_rh` + `ntl_lpp_theil_between_rh` = `ntl_lpp_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_between_rh`**: The part of the zone's `ntl_lpp_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times ln(unit mean / zone mean), the means of light per person. `ntl_lpp_theil_within_rh` + `ntl_lpp_theil_between_rh` = `ntl_lpp_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).

### 7.5 `data/links.csv`

One row per unit and family (`family` = `mean`, the link of the area statistics; `pw`, the link of the people
statistics), estimated on the yearly means of the months (§6):
- **`family`**: Which link the row belongs to: mean, the link fitted on the plain mean over land (`ntl_mean_rh` and the family's other area statistics); pw, the link fitted on the population-weighted mean (`ntl_pw_rh` and the other population statistics). NTL4Bolivia 1.0 published each family's rows as a dataset of its own; the rows are unchanged.
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`fifth`**: The unit's fifth of brightness, the same in every dataset of NTL4Bolivia, annual and monthly: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`dept`**: The department (one of nine) the unit belongs to.
- **`a_viirs`**: The VIIRS-side anchor: ln of the family's headline statistic (`ntl_mean` or `ntl_pw`) of the corrected VIIRS image V* in 2013 (here each year's image is the mean of its monthly images). A unit not usable in 2013 takes its first usable year t of 2014-2016, less its fifth's median change from 2013 to t. Missing if no year is usable.
- **`a_recon`**: The reconstruction-side anchor: ln of the family's headline statistic of the reconstruction emulated from 2011 to 2013 (here each year's image is the mean of its monthly images). Missing if not usable.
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

### 7.6 `validation/placebo_tasks.csv`

One row per family, backtest task and unit:
- **`family`**: Which link the row belongs to: mean, the link fitted on the plain mean over land (`ntl_mean_rh` and the family's other area statistics); pw, the link fitted on the population-weighted mean (`ntl_pw_rh` and the other population statistics). NTL4Bolivia 1.0 published each family's rows as a dataset of its own; the rows are unchanged.
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`task`**: VIIRS-like: the origin year b of a backtest in which the reconstruction is emulated from b to b + 2 (here each year's image is the mean of its monthly images). DMSP-like: the year t emulated by an emulator trained on t + 1 (t = 2014, 2015, 2017-2023).
- **`target_year`**: VIIRS-like b + 2; DMSP-like t.
- **`fifth`**: The unit's fifth of brightness, the same in every dataset of NTL4Bolivia, annual and monthly: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`err`**: The log error of the family's emulated headline statistic against the true one in the target year, where both are usable.
- **`err_persistence`**: The log error of the naive prediction that nothing changed (VIIRS-like: the origin year's value for the target year; DMSP-like: the next year's value), where both are usable.

## 8. Caveats: read before you regress

### 8.1 The seasons

Light has a seasonal cycle, and it is not the same in the two eras. Bolivia's value of each calendar month over the
mean of the twelve (the national zonal statistic, averaged over each era's full years: 1993–2011 and 2013–2024):

era 1 (reconstructed):

| statistic | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ntl_mean_rh` | 0.94 | 0.96 | 0.93 | 0.98 | 0.94 | 0.97 | 0.99 | 1.06 | 1.07 | 1.08 | 1.04 | 1.03 |
| `ntl_pw_rh` | 0.96 | 0.98 | 0.93 | 0.97 | 0.95 | 0.96 | 0.98 | 1.05 | 1.06 | 1.06 | 1.06 | 1.05 |


era 2 (VIIRS):

| statistic | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ntl_mean_rh` | 0.88 | 0.89 | 0.89 | 0.99 | 1.02 | 1.04 | 1.07 | 1.10 | 1.06 | 1.05 | 1.04 | 0.97 |
| `ntl_pw_rh` | 0.86 | 0.87 | 0.88 | 0.98 | 1.05 | 1.07 | 1.11 | 1.11 | 1.05 | 1.03 | 1.02 | 0.96 |


In the VIIRS era the low is January–March, the rainy season, and the high is the dry season. Part of the cycle is not
light on the ground: clouds hide light in the wet months (§8.5) and fires add it in the dry months (§8.6). The
reconstructed era has a flatter cycle with its peak later in the year: its seasons come from DMSP-OLS months through
a model. So: compare a month with the same calendar month, or use 12-month means; a seasonal adjustment fitted on one
era does not carry over to the other.

### 8.2 The seam

Era 1 is linked to era 2 unit by unit, with a link estimated on the yearly means of the months. A link is an estimate:
the median 95 % interval factor exp(1.96 × `link_sd_<family>`), by fifth, is

| link | | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|---|
| mean | identified units | 33 | 69 | 68 | 69 | 68 |
| mean | median interval factor | × 16.48 | × 2.41 | × 2.11 | × 1.39 | × 1.29 |
| PW | identified units | 22 | 69 | 68 | 69 | 68 |
| PW | median interval factor | × 116.31 | × 4.31 | × 1.72 | × 1.47 | × 1.37 |

For the units that are not identified (36 for the mean link, 47 for the PW link), the link is
the prior alone. The links remove most of the seam of the darkest fifth; in the second to fourth fifths a seam of the
other sign remains (for the PW mean, an over-correction). The
frozen tests, run again on this dataset (descriptive: amendment 2 judges the original), still fail; in log points, by
fifth (seam block less the ordinary median):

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


Treat a change across the seam as uncertain beyond its interval, above all in the second to fourth fifths; for a sum or mean
over many units, add the common error `link_common_sd_<family>` of each fifth in full.

### 8.3 The first VIIRS months

April–December 2012 (`flag_viirs_2012` = 1, 3,087 unit-months) sit below the VIIRS era's trend in every
fifth, in the source itself: the 12-month changes that start in those months exceed the ordinary ones by
+0.18, +0.13, +0.12 (fifths 1, 3, 5) for the plain mean and +0.19, +0.09, +0.13 (fifths 1, 3, 5) for the PW mean, in log points. Do not use them as base
months. They also pull the yearly mean of 2012 down, which the links did not use (they anchor on 2013), but which
a 12-month comparison across 2012 meets.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. This dataset subtracts the offset c0 from every pixel from January 2017
and sets values below F to 0 from April 2012, in both families, as the annual dataset does. In the months this
**reduces the step but does not remove it** in the dim fifths: the 12-month changes that straddle January 2017
exceed the ordinary ones by +0.36 and +0.26 in the first two fifths for the plain mean (original:
+0.66 and +0.50); +0.12 and +0.07 in the first two fifths for the PW mean (original:
+0.26 and +0.17). The c0 was estimated on the yearly means; 0.0023 nW of offset is
left in the yearly means once it is applied month by month (METHODS.md §5). Keep a dummy for 2017–2024 in the dim
units.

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

`ntl_mean_rh` is 0 in 3.8 % of unit-months (4.6 % in era 1, 2.4 % in era 2); from August 2013 to August 2024,
329 units are above 0 at both ends.
`ntl_pw_rh` is 0 in 6.1 % of unit-months (8.5 % in era 1, 2.4 % in era 2); from August 2013 to August 2024,
328 units are above 0 at both ends.
`ln_ntl_mean_rh` and `ln_ntl_pw_rh` are missing at 0: report how many units a growth rate uses. A month has more zeros than a
year, and the wet months more than the dry ones. Where the era-1 source is 0 the reharmonized value is 0 as well
(`flag_rh_dark_mean`, `flag_rh_dark_pw`).

### 8.9 The flags by calendar month

Unit-months flagged, by calendar month:

| flag | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `flag_obs_gap` | 332 | 360 | 297 | 29 | 10 | 2 | 1 | 1 | 8 | 15 | 72 | 226 | 1,353 |
| `flag_fire` | 98 | 106 | 116 | 98 | 86 | 164 | 411 | 783 | 985 | 722 | 284 | 115 | 3,968 |
| `flag_repeat_months` | 539 | 564 | 382 | 408 | 411 | 420 | 407 | 443 | 439 | 480 | 501 | 736 | 5,730 |


### 8.10 The months and the annual dataset

The mean of a year's months is not the annual composite of [`viirs-like-reharmonized`](../viirs-like-reharmonized/README.md): the source
recalibrated its annual composites. Unit by
unit, the mean of the months of the reharmonized plain mean over the annual reharmonized value has a median of
1.029 in 1993–2011 and 0.979 in 2013–2024; for the PW mean, 0.936 and 0.991.Do not mix the two datasets in one series.

### 8.11 The fixed people weight, the moving mask, small units

The people weight is WorldPop 2024 in every month; a people statistic moves only with light (and so does an
inequality statistic of the people: the yearly-people `_tv` columns are in the annual datasets only). The water mask changes
once a year, in January. The smallest unit
holds a few dozen pixels: a month's maximum and upper percentiles move with one pixel.

## 9. Windows for analysis

| purpose | use | avoid |
|---|---|---|
| seasonality | the VIIRS era, 2013–2024, with `flag_obs_gap` and `flag_fire` | mixing the eras' profiles |
| short shocks | 12-month changes (same calendar month), within an era | one-month changes; base months in April–December 2012 |
| growth within era 2 | 12-month means or same-month changes, 2013-01 to 2016-12 and 2017-01 to 2024-12 | a window across January 2017 without a dummy (the step is reduced, not removed) |
| growth within era 1 | 12-month means, 1993–2011 | month-to-month changes where `flag_repeat_months` = 1 |
| growth across the seam | with the interval, and the residual seam of §8.2 in mind | the second to fourth fifths without a check |
| levels and long-run growth | the annual datasets and the evaluation's recommendation | |
