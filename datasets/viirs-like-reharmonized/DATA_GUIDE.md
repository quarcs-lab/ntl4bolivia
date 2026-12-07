# Data guide: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md).

## 1. At a glance

- **What:** 83 zonal statistics of the VIIRS-like light value for each unit and year: 15 area
  statistics over the unit's land pixels, 7 people statistics over all its pixels, weighted by WorldPop 2024
  population (§7), with era 1 linked to era 2 unit by unit, and 61 statistics of how unequal the
  light is inside the unit (24 of them in 2015–2024 only; [INEQUALITY.md](INEQUALITY.md)).
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every year
  1992–2024: 11,319 unit-years, no gaps; the 9 departments and Bolivia in `data/aggregates.csv`.
- **The two evaluated statistics:**
  - `ntl_mean_rh` (nW/cm²/sr): the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out); 95 % interval `ntl_mean_rh_lo`–`ntl_mean_rh_hi` in era 1.
  - `ntl_pw_rh` (nW/cm²/sr): the population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year); 95 % interval `ntl_pw_rh_lo`–`ntl_pw_rh_hi` in era 1.
- **Two eras:** era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS).
- **Zeros:** `ntl_mean_rh` is 0 in 3.7 % of unit-years, 4 units in 2024; 293 units are above 0 in every year; `ntl_pw_rh` is 0 in 6.0 % of unit-years, 4 units in 2024; 273 units are above 0 in every year.
- **Recommended for:**
  - The common evaluation does not recommend the plain mean of this dataset (`ntl_mean_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.
  - The common evaluation does not recommend the PW mean of this dataset (`ntl_pw_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-reharmonized`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the statistic (the column) you use. **Cite the sources it is built from** (full entries in
[`references.bib`](references.bib)):
- **Lights.** Cheng et al. (2026), *Earth System Science Data* 18(5), 3449–3479, <https://doi.org/10.5194/essd-18-3449-2026>.
  Data: <https://doi.org/10.25442/hku.31321315.v2>.
- **Population (the people weight).** Bondarenko et al. (2025), WorldPop R2025A, 100 m constrained, v1, <https://doi.org/10.5258/SOTON/WP00839>.
- **The land mask (area statistics).** Pekel et al. (2016), JRC Global Surface Water, Yearly Water Classification History v1.4; MODIS
  MCD43A3 albedo and MOD13A1 NDVI (Schaaf and Wang; Didan), and SRTM (Jarvis et al., 2008), for the salt flats.
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).

**License.** The dataset is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse
freely, with attribution ([LICENSE.md](LICENSE.md)). Respect also the sources' terms: the Cheng et al. annual
composites are CC BY 4.0 on their HKU Data Hub record;
WorldPop distributes its data under CC BY 4.0; the JRC Global Surface Water data are free to use with attribution; the SDSN boundaries and the Atlas are CC BY 4.0; INE data are public (cite INE).

## 3. Files

| file | rows | content |
|---|---|---|
| `data/panel.csv` | 11,319 | the panel, one row per `geo_id` × `year`, sorted by both, every statistic; UTF-8, comma-separated, empty = missing |
| `data/panel.dta` | 11,319 | the same, Stata 14+ (format 118), variable and value labels, one note per variable, `xtset mun_id year` |
| `data/aggregates.csv` | 330 | the same statistics for the 9 departments and Bolivia, every year (§7.5) |
| `data/variables.csv` | | the dictionary below, machine-readable |
| `data/codebook.pdf` | | Stata's `describe`, `notes` and `codebook` |
| `data/links.csv` | 686 | the links of each unit, one row per unit and family (§7.6) |
| `validation/placebo_tasks.csv` | | the backtest tasks of each family (§7.7) |
| `rasters/mean/`, `rasters/pw/` | | the reharmonized pixel values of each family, one GeoTIFF per year (§6) |
| `validation/anomalies.csv` | | flagged unit-years of the two evaluated statistics (§10) |
| `notebooks/` | | the overview of all statistics, the inequality statistics, and the validation and anomaly notebooks of each evaluated statistic, executed (`.ipynb`) and as web pages (`.html`) |
| `validation/claims.json` | | the claims of these documents, for `verify_claims.py` |

In [`datasets/_shared/`](../_shared/README.md), common to the four datasets:
- `units.csv`: the 343 units (names, codes, department, province, area, the common **fifth** of brightness);
- `bolivia343_population_annual_census.csv`: census population interpolated between censuses (`pop_census`, the
  denominator of `ntl_pc_census`);
- `bolivia343_census_benchmarks.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv`,
  `bolivia_dept_gdp_ine.csv`: the benchmarks;
- `boundaries/`: the SDSN 2025 limits (GeoJSON and Shapefile), key `geo_id`;
- `rasters/`: the unit labels, the water and salt masks and the population per light pixel, on each light grid (WorldPop
  2024, and each year's WorldPop 2015–2023 for the yearly-people inequality statistics).

## 4. Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_pw_rh')     # pick the statistic (§7)
# growth within era 2, between full years, units lit at both ends
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
print(ok.sum(), 'units; median growth', g.median())
```

```stata
use data/panel.dta, clear
generate dln = D.ln_ntl_pw_rh           // missing across a zero
```

For a change that spans the seam, carry the interval: in era 1 a value is uncertain by the factor
exp(±1.96 × `link_sd` of its family), a median of 3.36 in the darkest fifth and
1.29 in the brightest for the plain mean, 72.77 in the darkest fifth and
1.39 in the brightest for the PW mean.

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

### 5.2 Population: the people weight

WorldPop R2025A (Bondarenko et al., 2025), 100 m, constrained, v1, for **2024**, summed into each light pixel (cells on
a pixel's edge are split by area). It is the weight of every people statistic in every year. WorldPop is a model, not a count: `pop_wp_2024` is
not census population; for that use `pop_census` in `datasets/_shared/bolivia343_population_annual_census.csv`.

### 5.3 The land mask

Pixels are left out of the area statistics in a year if they are **permanent water** that year: at least half of the
pixel's observed area is class 3 of the JRC Yearly Water Classification History (v1.4; Pekel et al., 2016), with an
unobserved pixel taking its last observed year's class and 2022–2024 using 2021, JRC's last year. **Salt flats** are
left out in every year: pixels at least half covered by a physical rule on MODIS's 500 m grid (dry-season white-sky
albedo ≥ 0.35, NDVI < 0.10, slope < 0.5°, elevation > 3,500 m). Water moves `n_px` in some units over time
(`flag_mask_change` in the original dataset); salt flats do not. The people statistics use no mask: an unpopulated
pixel has no weight.

### 5.4 Boundaries, census and atlas

- **Boundaries:** SDSN Bolivia 2025 municipal limits, 343 units, key `geo_id`.
- **Census (INE):** population, household electricity and an asset index from the censuses of 1992, 2001, 2012 and
  2024; annual census population interpolated geometrically between census dates.
- **SDSN Atlas** of the Sustainable Development Goals in Bolivia 2026: the composite index (IDS) in 2012 and 2024 and
  the indicators behind it.
- **INE department GDP** for the validation notebook.

These are the benchmarks of the common evaluation; they are independent of the satellite data.

## 6. How the dataset was built

1. **Membership.** A light pixel belongs to the unit that contains its centre, as Earth Engine rasterizes the
   boundaries; no pixel belongs to two units, and a department is the union of its units.
2. **Zonal statistics.** The same zonal engine as the original dataset's (`pipelines/lib/zonal.py`), applied to
   the reharmonized images of the two families below.
3. **Reharmonization.** The VIIRS era is corrected pixel by pixel (from 2017 an offset c0 = 0.0852 nW is
   subtracted, and values below a floor F = 0.18 nW are set to 0, from 2012). Era 1 is
   multiplied by the unit's link: exp(`link_ln_mean`), estimated on the plain mean, for the **mean-link image**, and
   exp(`link_ln_pw`), estimated on the PW mean, for the **PW-link image**. Each link is estimated in 2013 from an
   emulator of the era-1 sensor and shrunk toward a prior (METHODS.md §4).
4. **Two families.** Every area statistic is computed on the mean-link image, every people statistic on the PW-link
   image. The two linked headlines (`ntl_mean_rh`, `ntl_pw_rh`) and their intervals are the reharmonization's own
   values; the zonal engine on the images reproduces them. Statistics that a link cannot rescale (lit pixels, lit
   shares) are left out: they are in [`viirs-like-original`](../viirs-like-original/DATA_GUIDE.md). The inequality statistics,
   which ignore scale, are computed on the image of their family, with the lit pixels of the source image
   ([INEQUALITY.md](INEQUALITY.md) §6).
5. **Pixel products.** The two images are `rasters/mean/` and `rasters/pw/`; every scaled statistic of the panel equals
   its value recomputed from them, and the same images built in Earth Engine (public collections, METHODS.md §6) give
   the same numbers.

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. The statistics

### 7.1 The catalogue

| column | statistic | family | menu | evaluated |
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
| `ntl_atk05_rh` | Reharmonized Atkinson (0.5) of land light (mean link image) | area | Explorer |  |
| `ntl_hoover_rh` | Reharmonized Hoover of land light (mean link image) | area | Explorer |  |
| `ntl_top1_rh` | Reharmonized top 1 % share of land light (mean link image) | area | Explorer |  |
| `ntl_gini_lit_rh` | Reharmonized Gini of land light, lit only (mean link image) | area | Explorer |  |
| `ntl_theil_lit_rh` | Reharmonized Theil T of land light, lit only (mean link image) | area | Explorer |  |
| `ntl_mld_lit_rh` | Reharmonized MLD of land light, lit only (mean link image) | area | Explorer |  |
| `ntl_pw_gini_rh` | Reharmonized Gini of light among people (PW link image) | people | yes |  |
| `ntl_pw_cv_rh` | Reharmonized CV of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_theil_rh` | Reharmonized Theil T of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_atk05_rh` | Reharmonized Atkinson (0.5) of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_hoover_rh` | Reharmonized Hoover of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_top10_rh` | Reharmonized top 10 % share of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_top1_rh` | Reharmonized top 1 % share of light among people (PW link image) | people | Explorer |  |
| `ntl_pw_gini_lit_rh` | Reharmonized Gini of light among people, lit only (PW link image) | people | yes |  |
| `ntl_pw_theil_lit_rh` | Reharmonized Theil T of light among people, lit only (PW link image) | people | Explorer |  |
| `ntl_pw_mld_lit_rh` | Reharmonized MLD of light among people, lit only (PW link image) | people | Explorer |  |
| `ntl_lpp_gini_rh` | Reharmonized Gini of light per person (PW link image) | people | yes |  |
| `ntl_lpp_theil_rh` | Reharmonized Theil T of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_atk05_rh` | Reharmonized Atkinson (0.5) of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_hoover_rh` | Reharmonized Hoover of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_top10_rh` | Reharmonized top 10 % share of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_top1_rh` | Reharmonized top 1 % share of light per person (PW link image) | people | Explorer |  |
| `ntl_lpp_gini_lit_rh` | Reharmonized Gini of light per person, lit only (PW link image) | people | Explorer |  |
| `ntl_lpp_theil_lit_rh` | Reharmonized Theil T of light per person, lit only (PW link image) | people | Explorer |  |
| `ntl_lpp_mld_lit_rh` | Reharmonized MLD of light per person, lit only (PW link image) | people | Explorer |  |
| `ntl_nldi_rh` | Reharmonized Night Light Development Index (PW link image) | people | Explorer |  |
| `n_clusters_lit_rh` | Clusters of lit land pixels in the unit (lit in the source image) | area | Explorer |  |
| `primacy_light_rh` | Share of the unit's lit light in its brightest lit cluster (mean link image) | area | yes |  |
| `primacy_pop_rh` | Share of the unit's people in its brightest lit cluster (mean link image) | area | Explorer |  |
| `moran_i_rh` | Moran's I of reharmonized light over land pixels (mean link image) | area | Explorer |  |
| `share_light_nopop_rh` | Share of the unit's reharmonized light in pixels with no people (PW link image) | people | Explorer |  |
| `sett_gini_rh` | Gini of the reharmonized light of the lit settlements (mean link image) | area | Explorer |  |
| `sett_theil_rh` | Theil T of the reharmonized light of the lit settlements (mean link image) | area | Explorer |  |
| `sett_pw_gini_rh` | Gini of reharmonized light per person across settlements (PW link image) | people | Explorer |  |
| `sett_pw_theil_rh` | Theil T of reharmonized light per person across settlements (PW link image) | people | Explorer |  |
| `sett_zipf_rh` | Pareto (Zipf) exponent of the settlements' reharmonized light (mean link) | area | Explorer |  |
| `ntl_pw_gini_tv_rh` | Reharmonized Gini of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_cv_tv_rh` | Reharmonized CV of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_theil_tv_rh` | Reharmonized Theil T of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_atk05_tv_rh` | Reharmonized Atkinson (0.5) of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_hoover_tv_rh` | Reharmonized Hoover of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_top10_tv_rh` | Reharmonized top 10 % share of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_top1_tv_rh` | Reharmonized top 1 % share of light among people (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_gini_lit_tv_rh` | Reharmonized Gini of light among people, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_theil_lit_tv_rh` | Reharmonized Theil T of light among people, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_pw_mld_lit_tv_rh` | Reharmonized MLD of light among people, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_gini_tv_rh` | Reharmonized Gini of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_theil_tv_rh` | Reharmonized Theil T of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_atk05_tv_rh` | Reharmonized Atkinson (0.5) of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_hoover_tv_rh` | Reharmonized Hoover of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_top10_tv_rh` | Reharmonized top 10 % share of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_top1_tv_rh` | Reharmonized top 1 % share of light per person (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_gini_lit_tv_rh` | Reharmonized Gini of light per person, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_theil_lit_tv_rh` | Reharmonized Theil T of light per person, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_lpp_mld_lit_tv_rh` | Reharmonized MLD of light per person, lit only (PW link, yearly people) | people | Explorer |  |
| `ntl_nldi_tv_rh` | Reharmonized Night Light Development Index (PW link, yearly people) | people | Explorer |  |
| `share_light_nopop_tv_rh` | Reharmonized light where no one lives, yearly people | people | Explorer |  |
| `primacy_pop_tv_rh` | Reharmonized people in the brightest cluster, yearly people | area | Explorer |  |
| `sett_pw_gini_tv_rh` | Reharmonized light per person between settlements (Gini), yearly people | people | Explorer |  |
| `sett_pw_theil_tv_rh` | Reharmonized light per person between settlements (Theil T), yearly people | people | Explorer |  |

- **Family.** An **area** statistic is taken over the unit's land pixels of the year (water and salt flats left out),
  each pixel counting once and a dark pixel as 0. A **people** statistic is taken over all the unit's pixels, each
  weighted by its WorldPop 2024 population, so unpopulated pixels do not count.
- **Menu.** The website's dashboard offers the statistics marked "yes". A statistic is admitted when, in 2024, fewer
  than half of the units share one value in every series that has it (a frozen rule, `pipelines/registry.py`); among
  those admitted, the menu keeps one statistic for each question (DECISIONS D47): the two evaluated means, the total,
  the brightest pixel, light per person (census) and four
  statistics of inequality inside the unit: the Gini of the light people live under (`ntl_pw_gini_rh`), the same among
  the people with light (`ntl_pw_gini_lit_rh`), the Gini of light per person (`ntl_lpp_gini_rh`) and the brightest
  settlement's share of the light (`primacy_light_rh`). The others are in the Explorer's list of all statistics: they
  restate a menu statistic (a rank correlation across the units of at least 0.9 in every series, as
  the 99th percentile and the SD do with the plain mean), cover few years, or answer a narrower
  question. The Gini of the land (`ntl_gini_rh`) mostly says how much of the land is dark: in 2024, in the original
  series, the median unit's is 0.97, and it orders the units as the plain mean does, reversed
  (Spearman ρ −0.89).
- **Evaluated.** Only the plain mean and the PW mean were judged by the common evaluation (§1). The other statistics
  are described here and in `notebooks/statistics.html`, not evaluated.
- **Inequality.** The 61 inequality statistics (from `ntl_theil_rh` on) describe how the light is spread inside
  the unit, in three views and between its settlements; [INEQUALITY.md](INEQUALITY.md) defines them, says which
  question each answers, and what they cannot tell. Those ending in `_tv_rh` exist in 2015–2024 only.

### 7.2 Definitions

- **Percentiles of land pixels** (`ntl_p10` ... `ntl_p99`): the k-th smallest of the unit's n land-pixel values, with
  k = ⌈q·n/100⌉ (Hyndman and Fan's type 1): always an observed pixel value, never an interpolation. The minimum and
  the maximum are the smallest and the largest.
- **Percentiles of people** (`ntl_pw_p10`, `ntl_pw_p50`, `ntl_pw_p90`): the light of the q-th percentile resident: the
  smallest light value x such that the unit's WorldPop 2024 population on pixels at or below x is at least q % of the
  unit's (the lower weighted quantile).
- **SDs:** in the population form (divided by n, or by the sum of the weights), 0 for a unit with one pixel.
- **CV and Gini:** `ntl_sd_rh` / `ntl_mean_rh`, and the Gini of the land-pixel values with dark pixels as 0; both missing
  where the unit's light sums to 0. With the other inequality statistics, in [INEQUALITY.md](INEQUALITY.md).
- **Light per person** (`ntl_pc_census_rh`): the unit's total light over its census population.

The full definition of every column is in §7.4 and in `data/variables.csv`.

### 7.3 Statistics that say little about most units

Most land pixels of most units are dark. So the minimum and the lower percentiles of land pixels are 0 in most units:
in 2024, one value is shared by 100 % of the units for
`ntl_min`, 94 % for the median land pixel (`ntl_p50`) and
72 % for `ntl_p90`, in the original VIIRS-like series. The light of the median
resident (`ntl_pw_p50`) is shared by 46 %. These columns are
complete and exact; they rank only the brighter units. `notebooks/statistics.html` shows the share at 0 of every
statistic in every year.

### 7.4 `data/panel.csv` (and `panel.dta`)

| # | variable | label | units |
|---|---|---|---|
| 1 | `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) |  |
| 2 | `year` | Calendar year of the annual composite |  |
| 3 | `era` | Satellite era: 1 = reconstructed from DMSP (1992-2011), 2 = VIIRS (2012-2024) |  |
| 4 | `viirs_phase` | Input phase: 0 = 1992-2011, 1 = 2012-2016, 2 = 2017-2024 |  |
| 5 | `partial_year` | 1 = nine-month composite (1992, 2012): April to December |  |
| 6 | `n_px` | Land pixels (centre in the unit; not water that year, not salt flat) | pixels |
| 7 | `n_px_all` | All pixels whose centre is in the unit (no mask) | pixels |
| 8 | `pop_wp_2024` | WorldPop 2024 population on the unit's light pixels (sum of weights) | persons |
| 9 | `ntl_mean_rh` | Reharmonized mean light over land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 10 | `ntl_sum_rh` | Reharmonized total light over land pixels, nW/cm²/sr x pixel (mean link) | nW/cm²/sr x pixel |
| 11 | `ntl_min_rh` | Reharmonized darkest land pixel (minimum), nW/cm²/sr (mean link) | nW/cm²/sr |
| 12 | `ntl_p10_rh` | Reharmonized 10th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 13 | `ntl_p25_rh` | Reharmonized 25th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 14 | `ntl_p50_rh` | Reharmonized median land pixel, nW/cm²/sr (mean link) | nW/cm²/sr |
| 15 | `ntl_p75_rh` | Reharmonized 75th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 16 | `ntl_p90_rh` | Reharmonized 90th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 17 | `ntl_p99_rh` | Reharmonized 99th percentile of land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 18 | `ntl_max_rh` | Reharmonized brightest land pixel (maximum), nW/cm²/sr (mean link) | nW/cm²/sr |
| 19 | `ntl_pc_census_rh` | Reharmonized total light per person (census): ntl_sum_rh / pop_census | nW/cm²/sr x pixel per person |
| 20 | `ntl_sd_rh` | Reharmonized SD of light over land pixels, nW/cm²/sr (mean link) | nW/cm²/sr |
| 21 | `ntl_cv_rh` | Coefficient of variation of reharmonized light, land pixels (mean link image) |  |
| 22 | `ntl_gini_rh` | Gini of reharmonized light over land pixels (mean link image) |  |
| 23 | `ntl_pw_rh` | Reharmonized PW mean light, nW/cm²/sr (PW link) | nW/cm²/sr |
| 24 | `ntl_pw_p10_rh` | Reharmonized light of the 10th-percentile person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 25 | `ntl_pw_p50_rh` | Reharmonized light of the median person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 26 | `ntl_pw_p90_rh` | Reharmonized light of the 90th-percentile person, nW/cm²/sr (PW link) | nW/cm²/sr |
| 27 | `ntl_pw_sd_rh` | Reharmonized PW SD of light among residents, nW/cm²/sr (PW link) | nW/cm²/sr |
| 28 | `ntl_theil_rh` | Reharmonized Theil T of land light (mean link image) |  |
| 29 | `ntl_atk05_rh` | Reharmonized Atkinson (0.5) of land light (mean link image) |  |
| 30 | `ntl_hoover_rh` | Reharmonized Hoover of land light (mean link image) | share (0-1) |
| 31 | `ntl_top1_rh` | Reharmonized top 1 % share of land light (mean link image) | share (0-1) |
| 32 | `ntl_gini_lit_rh` | Reharmonized Gini of land light, lit only (mean link image) |  |
| 33 | `ntl_theil_lit_rh` | Reharmonized Theil T of land light, lit only (mean link image) |  |
| 34 | `ntl_mld_lit_rh` | Reharmonized MLD of land light, lit only (mean link image) |  |
| 35 | `ntl_pw_gini_rh` | Reharmonized Gini of light among people (PW link image) |  |
| 36 | `ntl_pw_cv_rh` | Reharmonized CV of light among people (PW link image) |  |
| 37 | `ntl_pw_theil_rh` | Reharmonized Theil T of light among people (PW link image) |  |
| 38 | `ntl_pw_atk05_rh` | Reharmonized Atkinson (0.5) of light among people (PW link image) |  |
| 39 | `ntl_pw_hoover_rh` | Reharmonized Hoover of light among people (PW link image) | share (0-1) |
| 40 | `ntl_pw_top10_rh` | Reharmonized top 10 % share of light among people (PW link image) | share (0-1) |
| 41 | `ntl_pw_top1_rh` | Reharmonized top 1 % share of light among people (PW link image) | share (0-1) |
| 42 | `ntl_pw_gini_lit_rh` | Reharmonized Gini of light among people, lit only (PW link image) |  |
| 43 | `ntl_pw_theil_lit_rh` | Reharmonized Theil T of light among people, lit only (PW link image) |  |
| 44 | `ntl_pw_mld_lit_rh` | Reharmonized MLD of light among people, lit only (PW link image) |  |
| 45 | `ntl_lpp_gini_rh` | Reharmonized Gini of light per person (PW link image) |  |
| 46 | `ntl_lpp_theil_rh` | Reharmonized Theil T of light per person (PW link image) |  |
| 47 | `ntl_lpp_atk05_rh` | Reharmonized Atkinson (0.5) of light per person (PW link image) |  |
| 48 | `ntl_lpp_hoover_rh` | Reharmonized Hoover of light per person (PW link image) | share (0-1) |
| 49 | `ntl_lpp_top10_rh` | Reharmonized top 10 % share of light per person (PW link image) | share (0-1) |
| 50 | `ntl_lpp_top1_rh` | Reharmonized top 1 % share of light per person (PW link image) | share (0-1) |
| 51 | `ntl_lpp_gini_lit_rh` | Reharmonized Gini of light per person, lit only (PW link image) |  |
| 52 | `ntl_lpp_theil_lit_rh` | Reharmonized Theil T of light per person, lit only (PW link image) |  |
| 53 | `ntl_lpp_mld_lit_rh` | Reharmonized MLD of light per person, lit only (PW link image) |  |
| 54 | `ntl_nldi_rh` | Reharmonized Night Light Development Index (PW link image) |  |
| 55 | `n_clusters_lit_rh` | Clusters of lit land pixels in the unit (lit in the source image) | clusters |
| 56 | `primacy_light_rh` | Share of the unit's lit light in its brightest lit cluster (mean link image) | share (0-1) |
| 57 | `primacy_pop_rh` | Share of the unit's people in its brightest lit cluster (mean link image) | share (0-1) |
| 58 | `moran_i_rh` | Moran's I of reharmonized light over land pixels (mean link image) |  |
| 59 | `share_light_nopop_rh` | Share of the unit's reharmonized light in pixels with no people (PW link image) | share (0-1) |
| 60 | `sett_gini_rh` | Gini of the reharmonized light of the lit settlements (mean link image) |  |
| 61 | `sett_theil_rh` | Theil T of the reharmonized light of the lit settlements (mean link image) |  |
| 62 | `sett_pw_gini_rh` | Gini of reharmonized light per person across settlements (PW link image) |  |
| 63 | `sett_pw_theil_rh` | Theil T of reharmonized light per person across settlements (PW link image) |  |
| 64 | `sett_zipf_rh` | Pareto (Zipf) exponent of the settlements' reharmonized light (mean link) |  |
| 65 | `ntl_pw_gini_tv_rh` | Reharmonized Gini of light among people (PW link, yearly people) |  |
| 66 | `ntl_pw_cv_tv_rh` | Reharmonized CV of light among people (PW link, yearly people) |  |
| 67 | `ntl_pw_theil_tv_rh` | Reharmonized Theil T of light among people (PW link, yearly people) |  |
| 68 | `ntl_pw_atk05_tv_rh` | Reharmonized Atkinson (0.5) of light among people (PW link, yearly people) |  |
| 69 | `ntl_pw_hoover_tv_rh` | Reharmonized Hoover of light among people (PW link, yearly people) | share (0-1) |
| 70 | `ntl_pw_top10_tv_rh` | Reharmonized top 10 % share of light among people (PW link, yearly people) | share (0-1) |
| 71 | `ntl_pw_top1_tv_rh` | Reharmonized top 1 % share of light among people (PW link, yearly people) | share (0-1) |
| 72 | `ntl_pw_gini_lit_tv_rh` | Reharmonized Gini of light among people, lit only (PW link, yearly people) |  |
| 73 | `ntl_pw_theil_lit_tv_rh` | Reharmonized Theil T of light among people, lit only (PW link, yearly people) |  |
| 74 | `ntl_pw_mld_lit_tv_rh` | Reharmonized MLD of light among people, lit only (PW link, yearly people) |  |
| 75 | `ntl_lpp_gini_tv_rh` | Reharmonized Gini of light per person (PW link, yearly people) |  |
| 76 | `ntl_lpp_theil_tv_rh` | Reharmonized Theil T of light per person (PW link, yearly people) |  |
| 77 | `ntl_lpp_atk05_tv_rh` | Reharmonized Atkinson (0.5) of light per person (PW link, yearly people) |  |
| 78 | `ntl_lpp_hoover_tv_rh` | Reharmonized Hoover of light per person (PW link, yearly people) | share (0-1) |
| 79 | `ntl_lpp_top10_tv_rh` | Reharmonized top 10 % share of light per person (PW link, yearly people) | share (0-1) |
| 80 | `ntl_lpp_top1_tv_rh` | Reharmonized top 1 % share of light per person (PW link, yearly people) | share (0-1) |
| 81 | `ntl_lpp_gini_lit_tv_rh` | Reharmonized Gini of light per person, lit only (PW link, yearly people) |  |
| 82 | `ntl_lpp_theil_lit_tv_rh` | Reharmonized Theil T of light per person, lit only (PW link, yearly people) |  |
| 83 | `ntl_lpp_mld_lit_tv_rh` | Reharmonized MLD of light per person, lit only (PW link, yearly people) |  |
| 84 | `ntl_nldi_tv_rh` | Reharmonized Night Light Development Index (PW link, yearly people) |  |
| 85 | `share_light_nopop_tv_rh` | Reharmonized light where no one lives, yearly people | share (0-1) |
| 86 | `primacy_pop_tv_rh` | Reharmonized people in the brightest cluster, yearly people | share (0-1) |
| 87 | `sett_pw_gini_tv_rh` | Reharmonized light per person between settlements (Gini), yearly people |  |
| 88 | `sett_pw_theil_tv_rh` | Reharmonized light per person between settlements (Theil T), yearly people |  |
| 89 | `ntl_mean_rh_lo` | Lower end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 90 | `ntl_mean_rh_hi` | Upper end of the 95 % interval of ntl_mean_rh (era 1; = value in era 2) | nW/cm²/sr |
| 91 | `ntl_mean_rh_rs` | ntl_mean_rh on the reconstruction's scale: era 1 unlinked, era 2 / link | nW/cm²/sr (reconstruction scale) |
| 92 | `ntl_pw_rh_lo` | Lower end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | nW/cm²/sr |
| 93 | `ntl_pw_rh_hi` | Upper end of the 95 % interval of ntl_pw_rh (era 1; = value in era 2) | nW/cm²/sr |
| 94 | `ntl_pw_rh_rs` | ntl_pw_rh on the reconstruction's scale: era 1 unlinked, era 2 / link | nW/cm²/sr (reconstruction scale) |
| 95 | `flag_rh_dark_mean` | 1 = era-1 source plain mean over land is 0 here, so ntl_mean_rh = 0 x link = 0 |  |
| 96 | `flag_rh_dark_pw` | 1 = era-1 source population-weighted mean is 0 here, so ntl_pw_rh = 0 x link = 0 |  |
| 97 | `ln_ntl_mean_rh` | ln(ntl_mean_rh); missing where it is 0 |  |
| 98 | `ln_ntl_pw_rh` | ln(ntl_pw_rh); missing where it is 0 |  |
| 99 | `link_ln_mean` | The unit's mean link, ln L (posterior; constant over years) |  |
| 100 | `link_sd_mean` | Total s.d. of link_ln_mean (posterior and common error); 95 % = +-1.96 sd |  |
| 101 | `link_common_sd_mean` | Common-error s.d. of the mean link in the unit's fifth (does not average out) |  |
| 102 | `link_weight_mean` | Weight on the unit's own raw mean link (0 = prior only, not identified) |  |
| 103 | `link_identified_mean` | 1 = own mean link measured (both sides usable in the anchor year) |  |
| 104 | `link_ln_pw` | The unit's PW link, ln L (posterior; constant over years) |  |
| 105 | `link_sd_pw` | Total s.d. of link_ln_pw (posterior and common error); 95 % = +-1.96 sd |  |
| 106 | `link_common_sd_pw` | Common-error s.d. of the PW link in the unit's fifth (does not average out) |  |
| 107 | `link_weight_pw` | Weight on the unit's own raw PW link (0 = prior only, not identified) |  |
| 108 | `link_identified_pw` | 1 = own PW link measured (both sides usable in the anchor year) |  |
| 109 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 110 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 111 | `dept` | Department |  |
| 112 | `fifth` | Common fifth of brightness (1 = darkest; VIIRS-like PW mean 2009-2011) |  |

Definitions:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).

- **`year`**: The year of the annual light composite, 1992 to 2024.

- **`era`**: The era of the VIIRS-like series: 1 = reconstructed from DMSP, 1992-2011; 2 = VIIRS, 2012-2024. The two eras come from different satellites; in the original dataset a change across 2011 to 2013 mixes growth with the change of source. Values: 1 = era 1: reconstructed from DMSP (1992-2011); 2 = era 2: VIIRS (2012-2024).

- **`viirs_phase`**: The input phase of the VIIRS-like series: 0 = reconstructed from DMSP (1992-2011); 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024, when the source changed its VIIRS input (a step in January 2017, largest in dim units). Values: 0 = reconstructed 1992-2011; 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024 (new input).

- **`partial_year`**: 1 in 1992 and 2012, whose VIIRS-like composites cover April to December only; 0 otherwise. Avoid them as endpoints of a growth rate (use 1993 and 2013). Values: 0 = no; 1 = yes.

- **`n_px`**: The number of the unit's land pixels: 15″ (about 464 m) pixels whose centre is in the unit that are neither permanent water in that year (JRC Yearly Water Classification, at least half of the pixel's observed area; carried from the last observed year; 2021 used for 2022-2024) nor salt flat (a fixed mask: MODIS albedo at least 0.35, NDVI below 0.10, slope below 0.5 degrees, above 3,500 m, on at least half the pixel). The members of every area statistic, and the weight that averages `ntl_mean` over units. It moves over time only with the water mask.

- **`n_px_all`**: The number of 15″ (about 464 m) pixels whose centre is in the unit, before any mask: the members of the population-weighted statistics. Constant over years.

- **`pop_wp_2024`**: The sum of the weights of the population-weighted statistics: WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area), over the pixels whose centre is in the unit; the weight that averages `ntl_pw` over units. Not census population (for that, `pop_census` in datasets/_shared/bolivia343_population_annual_census.csv).

- **`ntl_mean_rh`**: The plain mean of the VIIRS-like light value over the unit's land pixels (`n_px`): each pixel counts once and a dark pixel counts as 0; `ntl_sum` / `n_px`. Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on this statistic, and the common evaluation judges it (evaluation/CRITERIA.md). Computed by the reharmonization (pipelines/reharmonize) and checked against the zonal engine on the rasters and against Earth Engine's image of the family.

- **`ntl_sum_rh`**: The sum of the light value over the unit's land pixels: `ntl_mean` x `n_px`. It grows with the unit's size; to compare units, use `ntl_mean` or `ntl_pc_census`. Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_min_rh`**: The smallest light value among the unit's land pixels. It is 0 in almost every unit: most units have at least one dark pixel (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p10_rh`**: The 10th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(10 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p25_rh`**: The 25th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(25 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p50_rh`**: The 50th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(50 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p75_rh`**: The 75th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(75 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p90_rh`**: The 90th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(90 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_p99_rh`**: The 99th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(99 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_max_rh`**: The largest light value among the unit's land pixels: the brightest place of the unit. Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pc_census_rh`**: `ntl_sum` divided by `pop_census`, the INE census population interpolated between censuses (datasets/_shared/bolivia343_population_annual_census.csv): light per person with the census population, not WorldPop. Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_sd_rh`**: The standard deviation of the light value over the unit's land pixels, in the population form (the sum of squared deviations from `ntl_mean` divided by n = `n_px`, not n - 1); 0 for a unit whose land pixels are all equally bright. Reharmonized: the same statistic of the mean link's image (rasters/mean/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_mean`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_mean`) to exp(+1.96 `link_sd_mean`) (the panel carries it for `ntl_mean_rh` only). The link was fitted on `ntl_mean_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_cv_rh`**: `ntl_sd` / `ntl_mean`: the spread of the unit's land pixels relative to their mean. Missing where `ntl_mean` is 0. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_gini_rh`**: The Gini coefficient of the light value over the unit's land pixels, dark pixels included as 0: the sum over i of (2i - n - 1) x(i), divided by n times the sum of x, where x(i) is the i-th smallest of the n = `n_px` values. 0 if every land pixel is equally bright; close to 1 if one pixel holds almost all the light. Missing where the unit's light sums to 0. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_rh`**: The population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit: the sum of w x light over the sum of w, where w is WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area). The weight is fixed at 2024 for every year, so the statistic moves only with light. No water or salt mask: unpopulated pixels have no weight. Reharmonized: the same statistic of the PW link's image (rasters/pw/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on this statistic, and the common evaluation judges it (evaluation/CRITERIA.md). Computed by the reharmonization (pipelines/reharmonize) and checked against the zonal engine on the rasters and against Earth Engine's image of the family.

- **`ntl_pw_p10_rh`**: The light of the 10th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 10 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image (rasters/pw/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_p50_rh`**: The light of the 50th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 50 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image (rasters/pw/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_p90_rh`**: The light of the 90th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 90 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Reharmonized: the same statistic of the PW link's image (rasters/pw/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_pw_sd_rh`**: The population-weighted standard deviation of the light value over the unit's pixels: the square root of the sum of w x (light - `ntl_pw`) squared over the sum of w, with the weights of `ntl_pw`. How unequal the light is among the unit's residents. Reharmonized: the same statistic of the PW link's image (rasters/pw/, one per year): in era 1 (1992-2011) each pixel is the era-1 source times the unit's link exp(`link_ln_pw`), so that era 1 is on the era-2 scale; in era 2 (2012-2024) each pixel is the VIIRS value with the January 2017 offset c0 = 0.085191 nW removed from 2017 (max(V - c0, 0)) and every value below the floor F = 0.18 nW set to 0, the same pixels in both families (the original dataset has neither correction). In era 1 its 95 % interval is the value times exp(-1.96 `link_sd_pw`) to exp(+1.96 `link_sd_pw`) (the panel carries it for `ntl_pw_rh` only). The link was fitted on `ntl_pw_rh`, not on this statistic: this statistic was not evaluated, and its continuity across the seam was not tested (QUALITY.md).

- **`ntl_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_atk05_rh`**: The Atkinson index with inequality aversion 0.5 of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_hoover_rh`**: The Hoover (Robin Hood) index of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_top1_rh`**: The share of the unit's light held by its brightest hundredth of land pixels. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - L(0.99), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_gini_lit_rh`**: The Gini coefficient of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. As `ntl_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_theil_lit_rh`**: The Theil T index of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. As `ntl_theil` over those observations. Missing where nothing is lit. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_mld_lit_rh`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_rh`**: The Gini coefficient of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_cv_rh`**: The coefficient of variation of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The weighted standard deviation over the weighted mean (in an original dataset, `ntl_pw_sd` / `ntl_pw`); sensitive to the brightest places. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_atk05_rh`**: The Atkinson index with inequality aversion 0.5 of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_hoover_rh`**: The Hoover (Robin Hood) index of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_top10_rh`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_top1_rh`**: The share of the person-weighted light (people times light) held by the best-lit hundredth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.99), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit_rh`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_lit_rh`**: The Theil T index of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_theil` over those observations. Missing where nothing is lit. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_mld_lit_rh`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_rh`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_rh`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_atk05_rh`**: The Atkinson index with inequality aversion 0.5 of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_hoover_rh`**: The Hoover (Robin Hood) index of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_top10_rh`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_top1_rh`**: The share of the light held by the hundredth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.99), with the Lorenz curve L linear within a step. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_lit_rh`**: The Gini coefficient of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_lit_rh`**: The Theil T index of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_theil` over those observations. Missing where nothing is lit. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_mld_lit_rh`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_nldi_rh`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop 2024) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`n_clusters_lit_rh`**: The number of clusters of the unit's lit land pixels (light in the source image above 0.4 nW): pixels touching at a side or a corner belong to one cluster, inside the unit. The settlements as the sensor sees them; 0 where nothing is lit. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`primacy_light_rh`**: The share of the light of the unit's lit land pixels that is in its brightest cluster (by summed light; clusters as in `n_clusters_lit`). 1 when the unit has one lit place; low when light is spread over many. Missing where nothing is lit. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`primacy_pop_rh`**: The share of the unit's people (WorldPop 2024, all member pixels) living in the pixels of its brightest lit cluster (`primacy_light`); where clusters tie for brightest (DMSP-like light is whole numbers, so small clusters can), the one of them with the most people. 0 where nothing is lit. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`moran_i_rh`**: Moran's I of the light of the unit's land pixels, with the 8 neighbours of a pixel inside the unit as its neighbours (binary weights): (n / S0) sum_ij w_ij z_i z_j / sum_i z_i^2, z the deviation from the unit's land mean. Near 1 when bright pixels sit together (a compact centre); near 0 when light is scattered. Missing where the unit is all dark. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`share_light_nopop_rh`**: The share of the light of all the unit's member pixels that falls on pixels with no people in WorldPop 2024: roads, mines, airports, industry, fires. The light the light-per-person statistics (`ntl_lpp_*`) leave out. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_gini_rh`**: The Gini coefficient of the unit's settlements, each once, by its light: the settlements are the clusters of lit land pixels of `n_clusters_lit` (light in the source image above 0.4 nW), each with the summed light of its pixels. 0 when every settlement is as bright as the others; near 1 when one holds almost all the light. Missing with fewer than two settlements. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_theil_rh`**: The Theil T index of the unit's settlements, each once, by its light (settlements as in `sett_gini`): the sum over the settlements of (L_c / L) ln(L_c / mean), L_c a settlement's light and L their total. 0 when all are alike; at most ln(n) for n settlements. Missing with fewer than two settlements. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_pw_gini_rh`**: The Gini coefficient of light per person across the unit's settlements with people (as in `sett_gini`), each weighted by its people (WorldPop 2024): a settlement's value is its light over its people. How unequal the settlements are per resident; the people outside every lit settlement are left out (`pop_share_lit` says how many are lit). Missing with fewer than two settlements with people. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_pw_theil_rh`**: The Theil T index of light per person across the unit's settlements with people (as in `sett_pw_gini`): the sum over them of (L_c / L) ln((L_c / P_c) / (L / P)), L_c and P_c a settlement's light and people (WorldPop 2024), L and P their totals. The between-settlement part of a Theil index of light per person. Missing with fewer than two settlements with people. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_zipf_rh`**: The Pareto exponent of the light of the unit's settlements (as in `sett_gini`): minus the slope of the least-squares line of ln(rank - 1/2) on ln(light), the brightest ranked 1 (Gabaix and Ibragimov 2011). 1 is Zipf's law; below 1 the brightest settlements hold more of the light than Zipf's law says (a dominant centre); above 1 the light is spread more evenly among them. Missing with fewer than five settlements; with few its standard error is large (about the exponent times the square root of 2 / n). Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_tv_rh`**: The Gini coefficient of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_gini`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_cv_tv_rh`**: The coefficient of variation of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The weighted standard deviation over the weighted mean (in an original dataset, `ntl_pw_sd` / `ntl_pw`); sensitive to the brightest places. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_cv`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_tv_rh`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_theil`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_atk05_tv_rh`**: The Atkinson index with inequality aversion 0.5 of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_atk05`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_hoover_tv_rh`**: The Hoover (Robin Hood) index of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_hoover`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_top10_tv_rh`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_top10`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_top1_tv_rh`**: The share of the person-weighted light (people times light) held by the best-lit hundredth of the people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.99), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_top1`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit_tv_rh`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_gini_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_lit_tv_rh`**: The Theil T index of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_theil` over those observations. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_theil_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_pw_mld_lit_tv_rh`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_mld_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_tv_rh`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_gini`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_tv_rh`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_theil`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_atk05_tv_rh`**: The Atkinson index with inequality aversion 0.5 of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_atk05`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_hoover_tv_rh`**: The Hoover (Robin Hood) index of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_hoover`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_top10_tv_rh`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_top10`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_top1_tv_rh`**: The share of the light held by the hundredth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.99), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_top1`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_lit_tv_rh`**: The Gini coefficient of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_gini_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_lit_tv_rh`**: The Theil T index of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_theil` over those observations. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_theil_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_lpp_mld_lit_tv_rh`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_mld_lit`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_nldi_tv_rh`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop of the same year) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_nldi`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`share_light_nopop_tv_rh`**: The share of the light of all the unit's member pixels that falls on pixels with no people in WorldPop of the same year: roads, mines, airports, industry, fires. The light the light-per-person statistics (`ntl_lpp_*`) leave out. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `share_light_nopop`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`primacy_pop_tv_rh`**: The share of the unit's people (WorldPop of the same year, all member pixels) living in the pixels of its brightest lit cluster (`primacy_light`); where clusters tie for brightest (DMSP-like light is whole numbers, so small clusters can), the one of them with the most people. 0 where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `primacy_pop`. Reharmonized: the same statistic computed on the mean link's image (rasters/mean/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_pw_gini_tv_rh`**: The Gini coefficient of light per person across the unit's settlements with people (as in `sett_gini`), each weighted by its people (WorldPop of the same year): a settlement's value is its light over its people. How unequal the settlements are per resident; the people outside every lit settlement are left out (`pop_share_lit` says how many are lit). Missing with fewer than two settlements with people. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `sett_pw_gini`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`sett_pw_theil_tv_rh`**: The Theil T index of light per person across the unit's settlements with people (as in `sett_pw_gini`): the sum over them of (L_c / L) ln((L_c / P_c) / (L / P)), L_c and P_c a settlement's light and people (WorldPop of the same year), L and P their totals. The between-settlement part of a Theil index of light per person. Missing with fewer than two settlements with people. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `sett_pw_theil`. Reharmonized: the same statistic computed on the PW link's image (rasters/pw/, one per year), with the pixels that are lit read from the source image (a link rescales light; it does not change what the sensor detected). It ignores scale, so in a year where each unit's image is the source times one factor it equals the original dataset's value; it differs where the reharmonization is not one factor per unit (INEQUALITY.md says in which years). Not evaluated (QUALITY.md).

- **`ntl_mean_rh_lo`**: Era 1: the era-1 plain mean over land times exp(`link_ln_mean` - 1.96 x `link_sd_mean`), the lower end of a 95 % interval that carries the uncertainty of the link. Era 2: equal to `ntl_mean_rh` (era 2 is not linked).

- **`ntl_mean_rh_hi`**: Era 1: the era-1 plain mean over land times exp(`link_ln_mean` + 1.96 x `link_sd_mean`). Era 2: equal to `ntl_mean_rh`.

- **`ntl_mean_rh_rs`**: `ntl_mean_rh` expressed on the era-1 (reconstruction) scale instead: era 1 is the reconstruction's own plain mean over land (no link), era 2 is `ntl_mean_rh` divided by exp(`link_ln_mean`). Growth within an era equals that of `ntl_mean_rh`; only the level of era 2 differs.

- **`ntl_pw_rh_lo`**: Era 1: the era-1 population-weighted mean times exp(`link_ln_pw` - 1.96 x `link_sd_pw`), the lower end of a 95 % interval that carries the uncertainty of the link. Era 2: equal to `ntl_pw_rh` (era 2 is not linked).

- **`ntl_pw_rh_hi`**: Era 1: the era-1 population-weighted mean times exp(`link_ln_pw` + 1.96 x `link_sd_pw`). Era 2: equal to `ntl_pw_rh`.

- **`ntl_pw_rh_rs`**: `ntl_pw_rh` expressed on the era-1 (reconstruction) scale instead: era 1 is the reconstruction's own population-weighted mean (no link), era 2 is `ntl_pw_rh` divided by exp(`link_ln_pw`). Growth within an era equals that of `ntl_pw_rh`; only the level of era 2 differs.

- **`flag_rh_dark_mean`**: 1 in era-1 unit-years whose era-1 source plain mean over land is 0: `ntl_mean_rh` is then 0 (0 times the mean link), a lower bound rather than a measurement of the unit's light; so are the family's other statistics. 0 elsewhere. Values: 0 = no; 1 = yes.

- **`flag_rh_dark_pw`**: 1 in era-1 unit-years whose era-1 source population-weighted mean is 0: `ntl_pw_rh` is then 0 (0 times the PW link), a lower bound rather than a measurement of the unit's light; so are the family's other statistics. 0 elsewhere. Values: 0 = no; 1 = yes.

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

- **`fifth`**: The unit's fifth of brightness, the same in all four datasets: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation. Values: 1 = 1 darkest; 2 = 2; 3 = 3; 4 = 4; 5 = 5 brightest.

In `panel.dta` only: **`mun_id`**, the INE code as a number, for `xtset`.

### 7.5 `data/aggregates.csv`

One row per department (`level` = `dept`, `zone` = its INE code) or Bolivia (`level` = `nation`, `zone` = `BO`) and
year, with the panel's statistics (the columns of §7.4 that describe light, and the sizes). Each value is the
statistic over all the member pixels of the zone, computed directly: Bolivia's median land pixel is the median of
all of Bolivia's land pixels, not the median of the units' medians. For the plain and PW means this equals the
average of the units weighted by `n_px` and by `pop_wp_2024`. An inequality statistic of a zone is computed over the zone's own pixels too: a department's
Gini is not an average of its units' Gini values. For each view, the zone's Theil T and the MLD of its lit
observations are also split into a part within units and a part between them (`<view>_theil_within_rh`,
`<view>_theil_between_rh`, `<view>_mld_lit_within_rh`, `<view>_mld_lit_between_rh`; [INEQUALITY.md](INEQUALITY.md) §2), defined
below:
- **`ntl_theil_within_rh`**: The part of the zone's `ntl_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times the unit's own `ntl_theil_rh`. `ntl_theil_within_rh` + `ntl_theil_between_rh` = `ntl_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_theil_between_rh`**: The part of the zone's `ntl_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times ln(unit mean / zone mean), the means of land light. `ntl_theil_within_rh` + `ntl_theil_between_rh` = `ntl_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_mld_lit_within_rh`**: The part of the zone's `ntl_mld_lit_rh` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit land pixels times the unit's own `ntl_mld_lit_rh`. `ntl_mld_lit_within_rh` + `ntl_mld_lit_between_rh` = `ntl_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_mld_lit_between_rh`**: The part of the zone's `ntl_mld_lit_rh` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit land pixels times ln(zone mean / unit mean), the means of the lit observations. `ntl_mld_lit_within_rh` + `ntl_mld_lit_between_rh` = `ntl_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_within_rh`**: The part of the zone's `ntl_pw_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times the unit's own `ntl_pw_theil_rh`. `ntl_pw_theil_within_rh` + `ntl_pw_theil_between_rh` = `ntl_pw_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_between_rh`**: The part of the zone's `ntl_pw_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times ln(unit mean / zone mean), the PW means. `ntl_pw_theil_within_rh` + `ntl_pw_theil_between_rh` = `ntl_pw_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_mld_lit_within_rh`**: The part of the zone's `ntl_pw_mld_lit_rh` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit people times the unit's own `ntl_pw_mld_lit_rh`. `ntl_pw_mld_lit_within_rh` + `ntl_pw_mld_lit_between_rh` = `ntl_pw_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_mld_lit_between_rh`**: The part of the zone's `ntl_pw_mld_lit_rh` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit people times ln(zone mean / unit mean), the means of the lit observations. `ntl_pw_mld_lit_within_rh` + `ntl_pw_mld_lit_between_rh` = `ntl_pw_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_within_rh`**: The part of the zone's `ntl_lpp_theil_rh` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times the unit's own `ntl_lpp_theil_rh`. `ntl_lpp_theil_within_rh` + `ntl_lpp_theil_between_rh` = `ntl_lpp_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_between_rh`**: The part of the zone's `ntl_lpp_theil_rh` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times ln(unit mean / zone mean), the means of light per person. `ntl_lpp_theil_within_rh` + `ntl_lpp_theil_between_rh` = `ntl_lpp_theil_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_mld_lit_within_rh`**: The part of the zone's `ntl_lpp_mld_lit_rh` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit people times the unit's own `ntl_lpp_mld_lit_rh`. `ntl_lpp_mld_lit_within_rh` + `ntl_lpp_mld_lit_between_rh` = `ntl_lpp_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_mld_lit_between_rh`**: The part of the zone's `ntl_lpp_mld_lit_rh` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit people times ln(zone mean / unit mean), the means of the lit observations. `ntl_lpp_mld_lit_within_rh` + `ntl_lpp_mld_lit_between_rh` = `ntl_lpp_mld_lit_rh` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).

### 7.6 `data/links.csv`

One row per unit and family (`family` = `mean`, the link of the area statistics; `pw`, the link of the people
statistics):
- **`family`**: Which link the row belongs to: mean, the link fitted on the plain mean over land (`ntl_mean_rh` and the family's other area statistics); pw, the link fitted on the population-weighted mean (`ntl_pw_rh` and the other population statistics). NTL4Bolivia 1.0 published each family's rows as a dataset of its own; the rows are unchanged.
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`fifth`**: The unit's fifth of brightness, the same in all four datasets: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`dept`**: The department (one of nine) the unit belongs to.
- **`a_viirs`**: The VIIRS-side anchor: ln of the family's headline statistic (`ntl_mean` or `ntl_pw`) of the corrected VIIRS image V* in 2013. A unit not usable in 2013 takes its first usable year t of 2014-2016, less its fifth's median change from 2013 to t. Missing if no year is usable.
- **`a_recon`**: The reconstruction-side anchor: ln of the family's headline statistic of the reconstruction emulated from 2011 to 2013. Missing if not usable.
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

### 7.7 `validation/placebo_tasks.csv`

One row per family, backtest task and unit:
- **`family`**: Which link the row belongs to: mean, the link fitted on the plain mean over land (`ntl_mean_rh` and the family's other area statistics); pw, the link fitted on the population-weighted mean (`ntl_pw_rh` and the other population statistics). NTL4Bolivia 1.0 published each family's rows as a dataset of its own; the rows are unchanged.
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).
- **`task`**: VIIRS-like: the origin year b of a backtest in which the reconstruction is emulated from b to b + 2. DMSP-like: the year t emulated by an emulator trained on t + 1 (t = 2014, 2015, 2017-2023).
- **`target_year`**: VIIRS-like b + 2; DMSP-like t.
- **`fifth`**: The unit's fifth of brightness, the same in all four datasets: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation.
- **`err`**: The log error of the family's emulated headline statistic against the true one in the target year, where both are usable.
- **`err_persistence`**: The log error of the naive prediction that nothing changed (VIIRS-like: the origin year's value for the target year; DMSP-like: the next year's value), where both are usable.

## 8. Caveats: read before you regress

### 8.1 The seam

Era 1 is linked to era 2 unit by unit. A link is an estimate: the median 95 % interval factor
exp(1.96 × `link_sd_<family>`), by fifth, is

| link | | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|---|
| mean | identified units | 35 | 69 | 68 | 69 | 68 |
| mean | median interval factor | × 3.36 | × 2.39 | × 2.12 | × 1.40 | × 1.29 |
| PW | identified units | 23 | 69 | 68 | 69 | 68 |
| PW | median interval factor | × 72.77 | × 3.75 | × 1.77 | × 1.50 | × 1.39 |

For the units that are not identified (34 for the mean link, 46 for the PW
link), the link is the prior alone.
The evaluation's seam test by fifth (C1) passes for the plain mean; its power to detect a seam of 0.5 log points is
0.64, below the 0.80 the evaluation requires, so a pass does not prove the seam is gone.
The evaluation's seam test by fifth (C1) fails for the PW mean: the darkest fifth still steps by
+0.54 log points (QUALITY.md, L01); its power to detect a seam of 0.5 log points is
1.00.
For a sum or mean over many units, the link errors of a fifth do not all average out: add the common error
`link_common_sd_<family>` of each fifth in full.

### 8.2 Zeros and logs

`ntl_mean_rh` is 0 in 3.7 % of unit-years (4.9 % in era 1, 2.0 % in era 2); within era 2, from 2013 to
2024, 329 units are above 0 at both ends; within era 1, from 1993 to 2011, 319.
`ntl_pw_rh` is 0 in 6.0 % of unit-years (8.6 % in era 1, 2.1 % in era 2); within era 2, from 2013 to
2024, 328 units are above 0 at both ends; within era 1, from 1993 to 2011, 301.
`ln_ntl_mean_rh` and `ln_ntl_pw_rh` are missing at 0, so a growth rate in logs drops those units: report the sample.
Adding a constant before the log makes the result depend on the constant. Other statistics have more zeros (§7.3).
Where the era-1 source is 0 the reharmonized value is 0 as well: 0 times the link, a lower bound (`flag_rh_dark_mean`
= 1 in 335 unit-years of 36 units; `flag_rh_dark_pw` = 1 in 592 unit-years of 61 units).

### 8.3 Nine-month years

1992 and 2012 average April to December, and 1992 is low; do not use them as endpoints of a growth rate.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. This dataset subtracts the offset c0 from every pixel from 2017 and
sets values below F to 0 from 2012, so the step is corrected at the pixel, in both families.

### 8.5 The fixed people weight, and the moving mask

The people weight is WorldPop 2024 in every year. A people statistic is the light of the places where people live in
2024; it does not move when people move. The original dataset
[`viirs-like-original`](../viirs-like-original/DATA_GUIDE.md#85-the-fixed-people-weight-and-the-moving-mask) compares it with the same year's WorldPop (2015–2024).

The area statistics average over the same land pixels as
[`viirs-like-original`](../viirs-like-original/DATA_GUIDE.md#85-the-fixed-people-weight-and-the-moving-mask), whose `flag_mask_change`
marks the unit-years in which the water mask moved a unit's pixel count by more than 1 %: there an area statistic
changes partly because the area changes.

### 8.6 Small units

The smallest unit holds 59 pixels. A statistic over a few dozen 15″ (about 464 m) pixels moves with a single
pixel, the maximum and the upper percentiles most; border pixels belong to the unit holding their centre.

### 8.7 Light is not only where people live

Gas flares, mines, airports and roads emit light without residents. The area statistics count every land pixel alike;
the people statistics discount unpopulated pixels.

### 8.8 The other statistics at the seam

Each link was fitted so that its own headline continues across the seam; every other statistic of its family is
multiplied by the same factor, which keeps its era-1 ratios but was not tested. A descriptive check
(`pipelines/reharmonize/seam_stats.py`; METHODS.md, "Checks of the computation") sets the median unit's log change across the seam against the
25 ordinary windows of the same length:

| statistic | seam change (median Δ ln) | z among ordinary windows | rank p | in `viirs-like-original`: change (z) |
|---|---|---|---|---|
| `ntl_mean_rh` | +0.10 | −0.1 | 0.769 | +0.09 (−0.2) |
| `ntl_sum_rh` | +0.11 | 0.0 | 0.885 | +0.09 (−0.2) |
| `ntl_p99_rh` | +0.23 | +2.9 | 0.077 | +0.14 (+1.1) |
| `ntl_max_rh` | +0.79 | +12.8 | 0.038 | +0.66 (+10.6) |
| `ntl_sd_rh` | +0.52 | +6.7 | 0.038 | +0.37 (+4.4) |
| `ntl_pw_rh` | +0.07 | −0.1 | 0.846 | +0.69 (+5.4) |
| `ntl_pw_p90_rh` | +0.04 | −0.3 | 0.692 | +0.56 (+4.6) |
| `ntl_pw_sd_rh` | −0.02 | −1.0 | 0.462 | +0.72 (+8.0) |


`ntl_max` and `ntl_sd` change across the seam more than in any ordinary window (p = 1/26).
Treat a change across the seam of such a statistic as unverified.

### 8.9 The inequality statistics

They describe how light is spread over pixels and people, not income; where many people live in dark pixels, those
of the people mostly measure who has light. Every index is a lower bound that depends on the pixel size, and a change
of satellite changes how light is spread among pixels, which no link can undo: compare years within one era. The
descriptive seam check above covers statistics that scale with light only. [INEQUALITY.md](INEQUALITY.md) §5 lists what they cannot
tell.

## 9. Windows for analysis

| purpose | use | avoid |
|---|---|---|
| levels in a year | any full year (not 1992, 2012) | |
| growth within era 1 | 1993–2011 | |
| growth within era 2 | 2013–2016 and 2017–2024 (one window allowed: corrected) | a window across January 2017 |
| growth across the seam | with the interval, for the evaluated statistics; see the evaluation | the statistics of §8.8 beyond every ordinary window |

The evaluation's recommendation for each purpose: [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## 10. The anomaly flags

`validation/anomalies.csv` lists unit-years that the screens of the anomaly notebooks flag on `ntl_mean_rh` and on
`ntl_pw_rh` (column `statistic`): spikes and dips, level shifts and trend changes, and spatial outliers (local
Moran's I after a false-discovery-rate control, and changes out of line with the neighbours'). Each flag has a robust
score, its size, a context tag (the seam, a partial year, the 2017 step, darkness, a small unit, ...; `candidate` when
none applies) and how many of four series of the same light flag the unit within a year (the columns are in
`data/variables.csv`). A flag is a reason to look, not a correction; the panel is not edited. The notebooks
(`notebooks/anomalies_ntl_mean.html`, `notebooks/anomalies_ntl_pw.html`) show how each screen works and how many flags
chance alone would give.
