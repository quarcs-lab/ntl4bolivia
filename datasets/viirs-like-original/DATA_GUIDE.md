# Data guide: VIIRS-like, original (NTL4Bolivia 2.2)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md).

## 1. At a glance

- **What:** 91 zonal statistics of the VIIRS-like light value for each unit and year: 19 area
  statistics over the unit's land pixels, 11 people statistics over all its pixels, weighted by WorldPop 2024
  population (§7), and 61 statistics of how unequal the
  light is inside the unit (24 of them in 2015–2024 only; [INEQUALITY.md](INEQUALITY.md)).
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every year
  1992–2024: 11,319 unit-years, no gaps; the 9 departments and Bolivia in `data/aggregates.csv`.
- **The two evaluated statistics:**
  - `ntl_mean` (nW/cm²/sr): the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out).
  - `ntl_pw` (nW/cm²/sr): the population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year).
- **Two eras:** era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS).
- **Zeros:** `ntl_mean` is 0 in 3.7 % of unit-years, 4 units in 2024; 294 units are above 0 in every year; `ntl_pw` is 0 in 6.0 % of unit-years, 4 units in 2024; 274 units are above 0 in every year.
- **Recommended for:**
  - The common evaluation recommends the plain mean of this dataset (`ntl_mean`), among the four evaluated VIIRS-like series, for levels (a cross-section in one year) and growth within an era, and it is the recommended series for levels among all eight.
  - The common evaluation does not recommend the PW mean of this dataset (`ntl_pw`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-original`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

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
W = P.pivot(index='geo_id', columns='year', values='ntl_pw')     # pick the statistic (§7)
# growth within era 2, between full years, units lit at both ends
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
print(ok.sum(), 'units; median growth', g.median())
```

```stata
use data/panel.dta, clear
generate dln = D.ln_ntl_pw           // missing across a zero
```

Do not compute `ln x(2013) − ln x(2011)` of any statistic and call it growth: see §8.1.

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
a pixel's edge are split by area). It is the weight of every people statistic in every year. The same year's
WorldPop (2015–2024) gives the check column `ntl_pw_tv`. WorldPop is a model, not a count: `pop_wp_2024` is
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
2. **Zonal statistics.** The local zonal engine (`pipelines/lib/zonal.py`) reads each year's source image once and
   computes every statistic of every unit, department and Bolivia exactly: counts, sums and means; the minimum, the
   maximum and the percentiles from one sort of each unit's pixels; the SDs; the Gini; and, with the inequality
   engine (`pipelines/lib/inequality.py`), the inequality statistics of [INEQUALITY.md](INEQUALITY.md). The statistics
   NTL4Bolivia 1.0 published (the plain and PW means, sums, pixel counts and lit-pixel statistics) keep their Earth
   Engine values, which the local engine equals within 1e-12; every other statistic is the local engine's. An
   independent implementation checks the order statistics, the SDs, the Gini and every inequality statistic, and Earth
   Engine checks the minimum, the maximum and the SDs (METHODS.md §3).

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. The statistics

### 7.1 The catalogue

| column | statistic | family | menu | evaluated |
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
| `ntl_atk05` | Atkinson (0.5) of land light | area | Explorer |  |
| `ntl_hoover` | Hoover of land light | area | Explorer |  |
| `ntl_top1` | Top 1 % share of land light | area | Explorer |  |
| `ntl_gini_lit` | Gini of land light, lit only | area | Explorer |  |
| `ntl_theil_lit` | Theil T of land light, lit only | area | Explorer |  |
| `ntl_mld_lit` | MLD of land light, lit only | area | Explorer |  |
| `ntl_pw_gini` | Gini of light among people | people | yes |  |
| `ntl_pw_cv` | CV of light among people | people | Explorer |  |
| `ntl_pw_theil` | Theil T of light among people | people | Explorer |  |
| `ntl_pw_atk05` | Atkinson (0.5) of light among people | people | Explorer |  |
| `ntl_pw_hoover` | Hoover of light among people | people | Explorer |  |
| `ntl_pw_top10` | Top 10 % share of light among people | people | Explorer |  |
| `ntl_pw_top1` | Top 1 % share of light among people | people | Explorer |  |
| `ntl_pw_gini_lit` | Gini of light among people, lit only | people | yes |  |
| `ntl_pw_theil_lit` | Theil T of light among people, lit only | people | Explorer |  |
| `ntl_pw_mld_lit` | MLD of light among people, lit only | people | Explorer |  |
| `ntl_lpp_gini` | Gini of light per person | people | yes |  |
| `ntl_lpp_theil` | Theil T of light per person | people | Explorer |  |
| `ntl_lpp_atk05` | Atkinson (0.5) of light per person | people | Explorer |  |
| `ntl_lpp_hoover` | Hoover of light per person | people | Explorer |  |
| `ntl_lpp_top10` | Top 10 % share of light per person | people | Explorer |  |
| `ntl_lpp_top1` | Top 1 % share of light per person | people | Explorer |  |
| `ntl_lpp_gini_lit` | Gini of light per person, lit only | people | Explorer |  |
| `ntl_lpp_theil_lit` | Theil T of light per person, lit only | people | Explorer |  |
| `ntl_lpp_mld_lit` | MLD of light per person, lit only | people | Explorer |  |
| `ntl_nldi` | Night Light Development Index: people against light (Elvidge et al. 2012) | people | Explorer |  |
| `n_clusters_lit` | Clusters of lit land pixels in the unit (8-connected) | area | Explorer |  |
| `primacy_light` | Share of the unit's lit light in its brightest lit cluster | area | yes |  |
| `primacy_pop` | Share of the unit's people (WorldPop 2024) in its brightest lit cluster | area | Explorer |  |
| `moran_i` | Moran's I of light over land pixels (queen contiguity inside the unit) | area | Explorer |  |
| `share_light_nopop` | Share of the unit's light in pixels with no people (WorldPop 2024) | people | Explorer |  |
| `sett_gini` | Gini of the light of the unit's lit settlements, each once | area | Explorer |  |
| `sett_theil` | Theil T of the light of the unit's lit settlements, each once | area | Explorer |  |
| `sett_pw_gini` | Gini of light per person across the settlements, weighted by people | people | Explorer |  |
| `sett_pw_theil` | Theil T of light per person across the settlements, weighted by people | people | Explorer |  |
| `sett_zipf` | Pareto (Zipf) exponent of the light of the lit settlements (5 or more) | area | Explorer |  |
| `ntl_pw_gini_tv` | Gini of light among people, yearly people | people | Explorer |  |
| `ntl_pw_cv_tv` | CV of light among people, yearly people | people | Explorer |  |
| `ntl_pw_theil_tv` | Theil T of light among people, yearly people | people | Explorer |  |
| `ntl_pw_atk05_tv` | Atkinson (0.5) of light among people, yearly people | people | Explorer |  |
| `ntl_pw_hoover_tv` | Hoover of light among people, yearly people | people | Explorer |  |
| `ntl_pw_top10_tv` | Top 10 % share of light among people, yearly people | people | Explorer |  |
| `ntl_pw_top1_tv` | Top 1 % share of light among people, yearly people | people | Explorer |  |
| `ntl_pw_gini_lit_tv` | Gini of light among people, lit only, yearly people | people | Explorer |  |
| `ntl_pw_theil_lit_tv` | Theil T of light among people, lit only, yearly people | people | Explorer |  |
| `ntl_pw_mld_lit_tv` | MLD of light among people, lit only, yearly people | people | Explorer |  |
| `ntl_lpp_gini_tv` | Gini of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_theil_tv` | Theil T of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_atk05_tv` | Atkinson (0.5) of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_hoover_tv` | Hoover of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_top10_tv` | Top 10 % share of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_top1_tv` | Top 1 % share of light per person, yearly people | people | Explorer |  |
| `ntl_lpp_gini_lit_tv` | Gini of light per person, lit only, yearly people | people | Explorer |  |
| `ntl_lpp_theil_lit_tv` | Theil T of light per person, lit only, yearly people | people | Explorer |  |
| `ntl_lpp_mld_lit_tv` | MLD of light per person, lit only, yearly people | people | Explorer |  |
| `ntl_nldi_tv` | Night Light Development Index (NLDI), yearly people | people | Explorer |  |
| `share_light_nopop_tv` | Share of the unit's light in pixels with no people, yearly people | people | Explorer |  |
| `primacy_pop_tv` | Share of the unit's people in its brightest lit cluster, yearly people | area | Explorer |  |
| `sett_pw_gini_tv` | Light per person between settlements (Gini), yearly people | people | Explorer |  |
| `sett_pw_theil_tv` | Light per person between settlements (Theil T), yearly people | people | Explorer |  |
| `pop_share_lit_tv` | Share of people (WorldPop of the year) on pixels above 0.4 nW, 2015-2024 | people | Explorer |  |

- **Family.** An **area** statistic is taken over the unit's land pixels of the year (water and salt flats left out),
  each pixel counting once and a dark pixel as 0. A **people** statistic is taken over all the unit's pixels, each
  weighted by its WorldPop 2024 population, so unpopulated pixels do not count.
- **Menu.** The website's dashboard offers the statistics marked "yes". A statistic is admitted when, in 2024, fewer
  than half of the units share one value in every series that has it (a frozen rule, `pipelines/registry.py`); among
  those admitted, the menu keeps one statistic for each question (DECISIONS D47): the two evaluated means, the total,
  the brightest pixel, light per person (census), the mean of the lit land, the share of people in lit pixels and four
  statistics of inequality inside the unit: the Gini of the light people live under (`ntl_pw_gini`), the same among
  the people with light (`ntl_pw_gini_lit`), the Gini of light per person (`ntl_lpp_gini`) and the brightest
  settlement's share of the light (`primacy_light`). The others are in the Explorer's list of all statistics: they
  restate a menu statistic (a rank correlation across the units of at least 0.9 in every series, as
  the 99th percentile, the SD and the lit share do with the plain mean), cover few years, or answer a narrower
  question. The Gini of the land (`ntl_gini`) mostly says how much of the land is dark: in 2024 the median unit's is 0.97, and it orders the units as the plain mean does, reversed
  (Spearman ρ −0.89).
- **Evaluated.** Only the plain mean and the PW mean were judged by the common evaluation (§1). The other statistics
  are described here and in `notebooks/statistics.html`, not evaluated.
- **Inequality.** The 61 inequality statistics (from `ntl_theil` on) describe how the light is spread inside
  the unit, in three views and between its settlements; [INEQUALITY.md](INEQUALITY.md) defines them, says which
  question each answers, and what they cannot tell. Those ending in `_tv` exist in 2015–2024 only.

### 7.2 Definitions

- **Percentiles of land pixels** (`ntl_p10` ... `ntl_p99`): the k-th smallest of the unit's n land-pixel values, with
  k = ⌈q·n/100⌉ (Hyndman and Fan's type 1): always an observed pixel value, never an interpolation. The minimum and
  the maximum are the smallest and the largest.
- **Percentiles of people** (`ntl_pw_p10`, `ntl_pw_p50`, `ntl_pw_p90`): the light of the q-th percentile resident: the
  smallest light value x such that the unit's WorldPop 2024 population on pixels at or below x is at least q % of the
  unit's (the lower weighted quantile).
- **SDs:** in the population form (divided by n, or by the sum of the weights), 0 for a unit with one pixel.
- **CV and Gini:** `ntl_sd` / `ntl_mean`, and the Gini of the land-pixel values with dark pixels as 0; both missing
  where the unit's light sums to 0. With the other inequality statistics, in [INEQUALITY.md](INEQUALITY.md).
- **Lit pixels:** above 0.4 nW: their number, share, total and mean light (`n_px_lit`, `share_lit`,
  `ntl_sum_lit`, `ntl_mean_lit`); the people living on them
  (`pop_lit`) and their share of the unit's people (`pop_share_lit`).
- **Light per person** (`ntl_pc_census`): the unit's total light over its census population.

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
| 9 | `ntl_mean` | Mean light over land pixels, nW/cm²/sr (dark pixels = 0) | nW/cm²/sr |
| 10 | `ntl_sum` | Total light over land pixels, nW/cm²/sr x pixel | nW/cm²/sr x pixel |
| 11 | `ntl_min` | Darkest land pixel (minimum), nW/cm²/sr | nW/cm²/sr |
| 12 | `ntl_p10` | 10th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 13 | `ntl_p25` | 25th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 14 | `ntl_p50` | Median land pixel (50th percentile), nW/cm²/sr | nW/cm²/sr |
| 15 | `ntl_p75` | 75th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 16 | `ntl_p90` | 90th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 17 | `ntl_p99` | 99th percentile of land pixels, nW/cm²/sr | nW/cm²/sr |
| 18 | `ntl_max` | Brightest land pixel (maximum), nW/cm²/sr | nW/cm²/sr |
| 19 | `ntl_pc_census` | Total light per person (census population): ntl_sum / pop_census | nW/cm²/sr x pixel per person |
| 20 | `ntl_sd` | Standard deviation of light over land pixels, nW/cm²/sr | nW/cm²/sr |
| 21 | `ntl_cv` | Coefficient of variation of land pixels: ntl_sd / ntl_mean |  |
| 22 | `ntl_gini` | Gini of light over land pixels (0 = even; near 1 = in one pixel) |  |
| 23 | `n_px_lit` | Land pixels above 0.4 nW | pixels |
| 24 | `share_lit` | Share of land pixels above 0.4 nW | share (0-1) |
| 25 | `ntl_sum_lit` | Light summed over land pixels above 0.4 nW | nW/cm²/sr x pixel |
| 26 | `ntl_mean_lit` | Mean light of land pixels above 0.4 nW (missing if none) | nW/cm²/sr |
| 27 | `ntl_pw` | Population-weighted mean light, nW/cm²/sr (WorldPop 2024 weight, fixed) | nW/cm²/sr |
| 28 | `ntl_pw_p10` | Light of the 10th-percentile person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 29 | `ntl_pw_p50` | Light of the median person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 30 | `ntl_pw_p90` | Light of the 90th-percentile person, nW/cm²/sr (WorldPop 2024) | nW/cm²/sr |
| 31 | `ntl_pw_tv` | PW mean light with the same year's WorldPop weight (2015-2024 only), nW/cm²/sr | nW/cm²/sr |
| 32 | `ntl_pw_sd` | Population-weighted SD of light among residents, nW/cm²/sr | nW/cm²/sr |
| 33 | `pop_lit` | WorldPop 2024 population on pixels above 0.4 nW | persons |
| 34 | `pop_share_lit` | Share of people (WorldPop 2024) on pixels above 0.4 nW | share (0-1) |
| 35 | `ntl_theil` | Theil T of land light |  |
| 36 | `ntl_atk05` | Atkinson (0.5) of land light |  |
| 37 | `ntl_hoover` | Hoover of land light | share (0-1) |
| 38 | `ntl_top1` | Top 1 % share of land light | share (0-1) |
| 39 | `ntl_gini_lit` | Gini of land light, lit only |  |
| 40 | `ntl_theil_lit` | Theil T of land light, lit only |  |
| 41 | `ntl_mld_lit` | MLD of land light, lit only |  |
| 42 | `ntl_pw_gini` | Gini of light among people |  |
| 43 | `ntl_pw_cv` | CV of light among people |  |
| 44 | `ntl_pw_theil` | Theil T of light among people |  |
| 45 | `ntl_pw_atk05` | Atkinson (0.5) of light among people |  |
| 46 | `ntl_pw_hoover` | Hoover of light among people | share (0-1) |
| 47 | `ntl_pw_top10` | Top 10 % share of light among people | share (0-1) |
| 48 | `ntl_pw_top1` | Top 1 % share of light among people | share (0-1) |
| 49 | `ntl_pw_gini_lit` | Gini of light among people, lit only |  |
| 50 | `ntl_pw_theil_lit` | Theil T of light among people, lit only |  |
| 51 | `ntl_pw_mld_lit` | MLD of light among people, lit only |  |
| 52 | `ntl_lpp_gini` | Gini of light per person |  |
| 53 | `ntl_lpp_theil` | Theil T of light per person |  |
| 54 | `ntl_lpp_atk05` | Atkinson (0.5) of light per person |  |
| 55 | `ntl_lpp_hoover` | Hoover of light per person | share (0-1) |
| 56 | `ntl_lpp_top10` | Top 10 % share of light per person | share (0-1) |
| 57 | `ntl_lpp_top1` | Top 1 % share of light per person | share (0-1) |
| 58 | `ntl_lpp_gini_lit` | Gini of light per person, lit only |  |
| 59 | `ntl_lpp_theil_lit` | Theil T of light per person, lit only |  |
| 60 | `ntl_lpp_mld_lit` | MLD of light per person, lit only |  |
| 61 | `ntl_nldi` | Night Light Development Index: people against light (Elvidge et al. 2012) |  |
| 62 | `n_clusters_lit` | Clusters of lit land pixels in the unit (8-connected) | clusters |
| 63 | `primacy_light` | Share of the unit's lit light in its brightest lit cluster | share (0-1) |
| 64 | `primacy_pop` | Share of the unit's people (WorldPop 2024) in its brightest lit cluster | share (0-1) |
| 65 | `moran_i` | Moran's I of light over land pixels (queen contiguity inside the unit) |  |
| 66 | `share_light_nopop` | Share of the unit's light in pixels with no people (WorldPop 2024) | share (0-1) |
| 67 | `sett_gini` | Gini of the light of the unit's lit settlements, each once |  |
| 68 | `sett_theil` | Theil T of the light of the unit's lit settlements, each once |  |
| 69 | `sett_pw_gini` | Gini of light per person across the settlements, weighted by people |  |
| 70 | `sett_pw_theil` | Theil T of light per person across the settlements, weighted by people |  |
| 71 | `sett_zipf` | Pareto (Zipf) exponent of the light of the lit settlements (5 or more) |  |
| 72 | `ntl_pw_gini_tv` | Gini of light among people, yearly people |  |
| 73 | `ntl_pw_cv_tv` | CV of light among people, yearly people |  |
| 74 | `ntl_pw_theil_tv` | Theil T of light among people, yearly people |  |
| 75 | `ntl_pw_atk05_tv` | Atkinson (0.5) of light among people, yearly people |  |
| 76 | `ntl_pw_hoover_tv` | Hoover of light among people, yearly people | share (0-1) |
| 77 | `ntl_pw_top10_tv` | Top 10 % share of light among people, yearly people | share (0-1) |
| 78 | `ntl_pw_top1_tv` | Top 1 % share of light among people, yearly people | share (0-1) |
| 79 | `ntl_pw_gini_lit_tv` | Gini of light among people, lit only, yearly people |  |
| 80 | `ntl_pw_theil_lit_tv` | Theil T of light among people, lit only, yearly people |  |
| 81 | `ntl_pw_mld_lit_tv` | MLD of light among people, lit only, yearly people |  |
| 82 | `ntl_lpp_gini_tv` | Gini of light per person, yearly people |  |
| 83 | `ntl_lpp_theil_tv` | Theil T of light per person, yearly people |  |
| 84 | `ntl_lpp_atk05_tv` | Atkinson (0.5) of light per person, yearly people |  |
| 85 | `ntl_lpp_hoover_tv` | Hoover of light per person, yearly people | share (0-1) |
| 86 | `ntl_lpp_top10_tv` | Top 10 % share of light per person, yearly people | share (0-1) |
| 87 | `ntl_lpp_top1_tv` | Top 1 % share of light per person, yearly people | share (0-1) |
| 88 | `ntl_lpp_gini_lit_tv` | Gini of light per person, lit only, yearly people |  |
| 89 | `ntl_lpp_theil_lit_tv` | Theil T of light per person, lit only, yearly people |  |
| 90 | `ntl_lpp_mld_lit_tv` | MLD of light per person, lit only, yearly people |  |
| 91 | `ntl_nldi_tv` | Night Light Development Index (NLDI), yearly people |  |
| 92 | `share_light_nopop_tv` | Share of the unit's light in pixels with no people, yearly people | share (0-1) |
| 93 | `primacy_pop_tv` | Share of the unit's people in its brightest lit cluster, yearly people | share (0-1) |
| 94 | `sett_pw_gini_tv` | Light per person between settlements (Gini), yearly people |  |
| 95 | `sett_pw_theil_tv` | Light per person between settlements (Theil T), yearly people |  |
| 96 | `pop_share_lit_tv` | Share of people (WorldPop of the year) on pixels above 0.4 nW, 2015-2024 | share (0-1) |
| 97 | `flag_mask_change` | 1 = water mask moved n_px by more than 1 % since the year before |  |
| 98 | `flag_light_pc10` | 1 = light per person above 10 x the national ratio that year |  |
| 99 | `ln_ntl_mean` | ln(ntl_mean); missing where ntl_mean = 0 |  |
| 100 | `ln_ntl_pw` | ln(ntl_pw); missing where ntl_pw = 0 |  |
| 101 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 102 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 103 | `dept` | Department |  |

Definitions:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).

- **`year`**: The year of the annual light composite, 1992 to 2024.

- **`era`**: The era of the VIIRS-like series: 1 = reconstructed from DMSP, 1992-2011; 2 = VIIRS, 2012-2024. The two eras come from different satellites; in the original dataset a change across 2011 to 2013 mixes growth with the change of source. Values: 1 = era 1: reconstructed from DMSP (1992-2011); 2 = era 2: VIIRS (2012-2024).

- **`viirs_phase`**: The input phase of the VIIRS-like series: 0 = reconstructed from DMSP (1992-2011); 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024, when the source changed its VIIRS input (a step in January 2017, largest in dim units). Values: 0 = reconstructed 1992-2011; 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024 (new input).

- **`partial_year`**: 1 in 1992 and 2012, whose VIIRS-like composites cover April to December only; 0 otherwise. Avoid them as endpoints of a growth rate (use 1993 and 2013). Values: 0 = no; 1 = yes.

- **`n_px`**: The number of the unit's land pixels: 15″ (about 464 m) pixels whose centre is in the unit that are neither permanent water in that year (JRC Yearly Water Classification, at least half of the pixel's observed area; carried from the last observed year; 2021 used for 2022-2024) nor salt flat (a fixed mask: MODIS albedo at least 0.35, NDVI below 0.10, slope below 0.5 degrees, above 3,500 m, on at least half the pixel). The members of every area statistic, and the weight that averages `ntl_mean` over units. It moves over time only with the water mask.

- **`n_px_all`**: The number of 15″ (about 464 m) pixels whose centre is in the unit, before any mask: the members of the population-weighted statistics. Constant over years.

- **`pop_wp_2024`**: The sum of the weights of the population-weighted statistics: WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area), over the pixels whose centre is in the unit; the weight that averages `ntl_pw` over units. Not census population (for that, `pop_census` in datasets/_shared/bolivia343_population_annual_census.csv).

- **`ntl_mean`**: The plain mean of the VIIRS-like light value over the unit's land pixels (`n_px`): each pixel counts once and a dark pixel counts as 0; `ntl_sum` / `n_px`. Computed in Earth Engine with `ee.Reducer.mean().unweighted()`, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_sum`**: The sum of the light value over the unit's land pixels: `ntl_mean` x `n_px`. It grows with the unit's size; to compare units, use `ntl_mean` or `ntl_pc_census`. Computed in Earth Engine, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_min`**: The smallest light value among the unit's land pixels. It is 0 in almost every unit: most units have at least one dark pixel (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p10`**: The 10th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(10 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p25`**: The 25th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(25 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p50`**: The 50th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(50 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p75`**: The 75th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(75 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p90`**: The 90th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(90 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_p99`**: The 99th percentile of the light value over the unit's land pixels: the k-th smallest value, with k = ceil(99 x n / 100) and n = `n_px` (Hyndman and Fan's type 1: always an observed pixel value, no interpolation). Most land pixels of most units are dark, so the lower percentiles are 0 in most units (DATA_GUIDE.md). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_max`**: The largest light value among the unit's land pixels: the brightest place of the unit. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_pc_census`**: `ntl_sum` divided by `pop_census`, the INE census population interpolated between censuses (datasets/_shared/bolivia343_population_annual_census.csv): light per person with the census population, not WorldPop. Its `ntl_sum` is Earth Engine's, as in NTL4Bolivia 1.0.

- **`ntl_sd`**: The standard deviation of the light value over the unit's land pixels, in the population form (the sum of squared deviations from `ntl_mean` divided by n = `n_px`, not n - 1); 0 for a unit whose land pixels are all equally bright. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_cv`**: `ntl_sd` / `ntl_mean`: the spread of the unit's land pixels relative to their mean. Missing where `ntl_mean` is 0. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_gini`**: The Gini coefficient of the light value over the unit's land pixels, dark pixels included as 0: the sum over i of (2i - n - 1) x(i), divided by n times the sum of x, where x(i) is the i-th smallest of the n = `n_px` values. 0 if every land pixel is equally bright; close to 1 if one pixel holds almost all the light. Missing where the unit's light sums to 0. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`n_px_lit`**: The number of the unit's land pixels whose value is above 0.4 nW. Computed in Earth Engine, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`share_lit`**: The share of the unit's land pixels whose value is above 0.4 nW: the count of such pixels over `n_px`. Computed in Earth Engine, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_sum_lit`**: The sum of the light value over the unit's land pixels whose value is above 0.4 nW. Computed in Earth Engine, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_mean_lit`**: The mean light of the unit's land pixels whose value is above 0.4 nW: their sum over their count. Missing where no land pixel is above 0.4 nW. Computed in Earth Engine, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_pw`**: The population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit: the sum of w x light over the sum of w, where w is WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area). The weight is fixed at 2024 for every year, so the statistic moves only with light. No water or salt mask: unpopulated pixels have no weight. Computed in Earth Engine with `ee.Reducer.mean().splitWeights()`, as in NTL4Bolivia 1.0, and checked against the local zonal engine.

- **`ntl_pw_p10`**: The light of the 10th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 10 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_pw_p50`**: The light of the 50th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 50 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_pw_p90`**: The light of the 90th-percentile resident: the smallest light value x among the unit's pixels such that the WorldPop 2024 population on pixels at or below x is at least 90 % of the unit's population (`pop_wp_2024`); the lower weighted quantile, ties in light ordered by pixel. An observed pixel value. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_pw_tv`**: As `ntl_pw`, but weighted by WorldPop R2025A population of the same year; 2015 to 2024 only (WorldPop R2025A starts in 2015), missing before, and missing in aggregates.csv (Earth Engine reduced the units only). A check of the fixed weight, not a second headline. Computed in Earth Engine only (the yearly population rasters are not shipped).

- **`ntl_pw_sd`**: The population-weighted standard deviation of the light value over the unit's pixels: the square root of the sum of w x (light - `ntl_pw`) squared over the sum of w, with the weights of `ntl_pw`. How unequal the light is among the unit's residents. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`pop_lit`**: The WorldPop 2024 population on the unit's pixels whose value is above 0.4 nW (all member pixels, no mask, as `ntl_pw`). Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`pop_share_lit`**: `pop_lit` / `pop_wp_2024`: the share of the unit's residents who live on a pixel whose value is above 0.4 nW. Computed by the local zonal engine (pipelines/lib/zonal.py) and checked against an independent implementation and, for the minimum, the maximum and the SDs, against Earth Engine (METHODS.md).

- **`ntl_theil`**: The Theil T index (generalized entropy, alpha = 1) of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_atk05`**: The Atkinson index with inequality aversion 0.5 of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_hoover`**: The Hoover (Robin Hood) index of land light. The observations are the unit's land pixels, each once, a dark pixel as 0. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_top1`**: The share of the unit's light held by its brightest hundredth of land pixels. The observations are the unit's land pixels, each once, a dark pixel as 0. 1 - L(0.99), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_gini_lit`**: The Gini coefficient of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. As `ntl_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_theil_lit`**: The Theil T index of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. As `ntl_theil` over those observations. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_mld_lit`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of land light, over the lit land pixels only (light in the source image above 0.4 nW). The observations are the unit's land pixels, each once, a dark pixel as 0. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_gini`**: The Gini coefficient of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_cv`**: The coefficient of variation of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The weighted standard deviation over the weighted mean (in an original dataset, `ntl_pw_sd` / `ntl_pw`); sensitive to the brightest places. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_theil`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_atk05`**: The Atkinson index with inequality aversion 0.5 of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_hoover`**: The Hoover (Robin Hood) index of light among people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_top10`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_top1`**: The share of the person-weighted light (people times light) held by the best-lit hundredth of the people. Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.99), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_lit`**: The Theil T index of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_theil` over those observations. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_mld_lit`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop 2024) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_atk05`**: The Atkinson index with inequality aversion 0.5 of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_hoover`**: The Hoover (Robin Hood) index of light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_top10`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_top1`**: The share of the light held by the hundredth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.99), with the Lorenz curve L linear within a step. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_lit`**: The Gini coefficient of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_lit`**: The Theil T index of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_theil` over those observations. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_mld_lit`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop 2024): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_nldi`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop 2024) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`n_clusters_lit`**: The number of clusters of the unit's lit land pixels (light in the source image above 0.4 nW): pixels touching at a side or a corner belong to one cluster, inside the unit. The settlements as the sensor sees them; 0 where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`primacy_light`**: The share of the light of the unit's lit land pixels that is in its brightest cluster (by summed light; clusters as in `n_clusters_lit`). 1 when the unit has one lit place; low when light is spread over many. Missing where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`primacy_pop`**: The share of the unit's people (WorldPop 2024, all member pixels) living in the pixels of its brightest lit cluster (`primacy_light`); where clusters tie for brightest (DMSP-like light is whole numbers, so small clusters can), the one of them with the most people. 0 where nothing is lit. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`moran_i`**: Moran's I of the light of the unit's land pixels, with the 8 neighbours of a pixel inside the unit as its neighbours (binary weights): (n / S0) sum_ij w_ij z_i z_j / sum_i z_i^2, z the deviation from the unit's land mean. Near 1 when bright pixels sit together (a compact centre); near 0 when light is scattered. Missing where the unit is all dark. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`share_light_nopop`**: The share of the light of all the unit's member pixels that falls on pixels with no people in WorldPop 2024: roads, mines, airports, industry, fires. The light the light-per-person statistics (`ntl_lpp_*`) leave out. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_gini`**: The Gini coefficient of the unit's settlements, each once, by its light: the settlements are the clusters of lit land pixels of `n_clusters_lit` (light in the source image above 0.4 nW), each with the summed light of its pixels. 0 when every settlement is as bright as the others; near 1 when one holds almost all the light. Missing with fewer than two settlements. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_theil`**: The Theil T index of the unit's settlements, each once, by its light (settlements as in `sett_gini`): the sum over the settlements of (L_c / L) ln(L_c / mean), L_c a settlement's light and L their total. 0 when all are alike; at most ln(n) for n settlements. Missing with fewer than two settlements. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_pw_gini`**: The Gini coefficient of light per person across the unit's settlements with people (as in `sett_gini`), each weighted by its people (WorldPop 2024): a settlement's value is its light over its people. How unequal the settlements are per resident; the people outside every lit settlement are left out (`pop_share_lit` says how many are lit). Missing with fewer than two settlements with people. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_pw_theil`**: The Theil T index of light per person across the unit's settlements with people (as in `sett_pw_gini`): the sum over them of (L_c / L) ln((L_c / P_c) / (L / P)), L_c and P_c a settlement's light and people (WorldPop 2024), L and P their totals. The between-settlement part of a Theil index of light per person. Missing with fewer than two settlements with people. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_zipf`**: The Pareto exponent of the light of the unit's settlements (as in `sett_gini`): minus the slope of the least-squares line of ln(rank - 1/2) on ln(light), the brightest ranked 1 (Gabaix and Ibragimov 2011). 1 is Zipf's law; below 1 the brightest settlements hold more of the light than Zipf's law says (a dominant centre); above 1 the light is spread more evenly among them. Missing with fewer than five settlements; with few its standard error is large (about the exponent times the square root of 2 / n). Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_tv`**: The Gini coefficient of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_gini`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_cv_tv`**: The coefficient of variation of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The weighted standard deviation over the weighted mean (in an original dataset, `ntl_pw_sd` / `ntl_pw`); sensitive to the brightest places. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_cv`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_tv`**: The Theil T index (generalized entropy, alpha = 1) of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_theil`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_atk05_tv`**: The Atkinson index with inequality aversion 0.5 of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_atk05`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_hoover_tv`**: The Hoover (Robin Hood) index of light among people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_hoover`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_top10_tv`**: The share of the person-weighted light (people times light) held by the best-lit tenth of the people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.9), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_top10`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_top1_tv`**: The share of the person-weighted light (people times light) held by the best-lit hundredth of the people. Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. 1 - L(0.99), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_top1`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_gini_lit_tv`**: The Gini coefficient of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_gini_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_theil_lit_tv`**: The Theil T index of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. As `ntl_pw_theil` over those observations. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_theil_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_pw_mld_lit_tv`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light among people, over the lit residents only (light in the source image above 0.4 nW). Each person (WorldPop of the same year) gets the light of the pixel they live in: the observations are the unit's pixels with people, each weighted by its people. ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_pw_mld_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_tv`**: The Gini coefficient of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). One minus twice the area under the Lorenz curve, equal values merged into one step: 0 when every observation has the same value; near 1 when almost all the light is in one place. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_gini`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_tv`**: The Theil T index (generalized entropy, alpha = 1) of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum over the observations of (a / A) ln(k / mu), with k the value, a = w k the observation's amount (w its weight), A the total and mu the weighted mean; 0 ln 0 = 0. 0 when equal; larger when the light concentrates at the top. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_theil`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_atk05_tv`**: The Atkinson index with inequality aversion 0.5 of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - (the weighted mean of the square root of the value)^2 / mu: the share of the mean that an equal distribution could give up and be as good, at this aversion; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_atk05`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_hoover_tv`**: The Hoover (Robin Hood) index of light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). The sum of w |k - mu| over 2A: the share of the light that would have to move to make it equal; 0 to 1. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_hoover`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_top10_tv`**: The share of the light held by the tenth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.9), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_top10`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_top1_tv`**: The share of the light held by the hundredth of the people with the most light per person. Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). 1 - L(0.99), with the Lorenz curve L linear within a step. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_top1`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_gini_lit_tv`**: The Gini coefficient of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_gini` over those observations: how unequal the light is among those who have some, whatever the share left dark. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_gini_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_theil_lit_tv`**: The Theil T index of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). As `ntl_lpp_theil` over those observations. Missing where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_theil_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_lpp_mld_lit_tv`**: The mean log deviation (Theil L, generalized entropy, alpha = 0) of light per person, over the lit residents only (light in the source image above 0.4 nW). Each populated pixel's light is shared equally among its residents (WorldPop of the same year): the observations are the unit's pixels with people, each weighted by its people, with the value light / people; the light of pixels with no people is left out (`share_light_nopop`). ln(mu) - the weighted mean of ln(k): sensitive to the dimmest. Missing where nothing is lit. At department and Bolivia level it splits exactly into the `_within` and `_between` columns of aggregates.csv. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_lpp_mld_lit`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`ntl_nldi_tv`**: The Night Light Development Index of Elvidge et al. (2012): the unit's pixels with people (WorldPop of the same year) or light, from dimmest to brightest (equal values merged), and one minus twice the area under the curve of their cumulative people against their cumulative light. 0 when light is spread like people; near 1 when most people live where little of the light is. A concentration index of light against people, not the Gini of one variable. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `ntl_nldi`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`share_light_nopop_tv`**: The share of the light of all the unit's member pixels that falls on pixels with no people in WorldPop of the same year: roads, mines, airports, industry, fires. The light the light-per-person statistics (`ntl_lpp_*`) leave out. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `share_light_nopop`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`primacy_pop_tv`**: The share of the unit's people (WorldPop of the same year, all member pixels) living in the pixels of its brightest lit cluster (`primacy_light`); where clusters tie for brightest (DMSP-like light is whole numbers, so small clusters can), the one of them with the most people. 0 where nothing is lit. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `primacy_pop`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_pw_gini_tv`**: The Gini coefficient of light per person across the unit's settlements with people (as in `sett_gini`), each weighted by its people (WorldPop of the same year): a settlement's value is its light over its people. How unequal the settlements are per resident; the people outside every lit settlement are left out (`pop_share_lit` says how many are lit). Missing with fewer than two settlements with people. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `sett_pw_gini`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`sett_pw_theil_tv`**: The Theil T index of light per person across the unit's settlements with people (as in `sett_pw_gini`): the sum over them of (L_c / L) ln((L_c / P_c) / (L / P)), L_c and P_c a settlement's light and people (WorldPop of the same year), L and P their totals. The between-settlement part of a Theil index of light per person. Missing with fewer than two settlements with people. With each year's people (WorldPop 2015-2024) instead of 2024's; missing before 2015. In 2024 it equals `sett_pw_theil`. Computed by the local inequality engine (pipelines/lib/inequality.py) on the zonal engine's pixels, and checked against an independent implementation for every unit, department and Bolivia in every year (INEQUALITY.md). Not evaluated (QUALITY.md).

- **`pop_share_lit_tv`**: The share of the unit's residents (WorldPop of the same year, 2015-2024) who live on a pixel whose value is above 0.4 nW: `pop_share_lit` with each year's people instead of 2024's; missing before 2015. In 2024 it equals `pop_share_lit`. The margin to read the yearly-people inequality statistics with. Computed by the local inequality engine (pipelines/lib/inequality.py) with WorldPop of the year, and checked against an independent implementation (INEQUALITY.md).

- **`flag_mask_change`**: 1 if the unit's land-pixel count `n_px` differs from the previous year's by more than 1 % (water appearing or receding); 0 otherwise and in 1992. A change in an area statistic in a flagged year may partly be a change of the area. Values: 0 = no; 1 = yes.

- **`flag_light_pc10`**: 1 if `ntl_pc_census` exceeds ten times the national ratio of light to census population that year: light without matching residents, such as industrial sites. Values: 0 = no; 1 = yes.

- **`ln_ntl_mean`**: The natural logarithm of `ntl_mean`, missing where it is 0 (a pure log, no constant added).

- **`ln_ntl_pw`**: The natural logarithm of `ntl_pw`, missing where it is 0.

- **`ine_mun_id`**: The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string.

- **`mun_name`**: The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list).

- **`dept`**: The department (one of nine) the unit belongs to.

In `panel.dta` only: **`mun_id`**, the INE code as a number, for `xtset`.

### 7.5 `data/aggregates.csv`

One row per department (`level` = `dept`, `zone` = its INE code) or Bolivia (`level` = `nation`, `zone` = `BO`) and
year, with the panel's statistics (the columns of §7.4 that describe light, and the sizes). Each value is the
statistic over all the member pixels of the zone, computed directly: Bolivia's median land pixel is the median of
all of Bolivia's land pixels, not the median of the units' medians. For the plain and PW means this equals the
average of the units weighted by `n_px` and by `pop_wp_2024`. `ntl_pw_tv` is missing there (Earth Engine reduced the
units only). An inequality statistic of a zone is computed over the zone's own pixels too: a department's
Gini is not an average of its units' Gini values. For each view, the zone's Theil T and the MLD of its lit
observations are also split into a part within units and a part between them (`<view>_theil_within`,
`<view>_theil_between`, `<view>_mld_lit_within`, `<view>_mld_lit_between`; [INEQUALITY.md](INEQUALITY.md) §2), defined
below:
- **`ntl_theil_within`**: The part of the zone's `ntl_theil` that is inequality within units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times the unit's own `ntl_theil`. `ntl_theil_within` + `ntl_theil_between` = `ntl_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_theil_between`**: The part of the zone's `ntl_theil` that is inequality between units: the sum over the zone's units of each unit's share of the zone's land light (the sum of its land pixels' light) times ln(unit mean / zone mean), the means of land light. `ntl_theil_within` + `ntl_theil_between` = `ntl_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_mld_lit_within`**: The part of the zone's `ntl_mld_lit` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit land pixels times the unit's own `ntl_mld_lit`. `ntl_mld_lit_within` + `ntl_mld_lit_between` = `ntl_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_mld_lit_between`**: The part of the zone's `ntl_mld_lit` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit land pixels times ln(zone mean / unit mean), the means of the lit observations. `ntl_mld_lit_within` + `ntl_mld_lit_between` = `ntl_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_within`**: The part of the zone's `ntl_pw_theil` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times the unit's own `ntl_pw_theil`. `ntl_pw_theil_within` + `ntl_pw_theil_between` = `ntl_pw_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_theil_between`**: The part of the zone's `ntl_pw_theil` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's people (the sum over its pixels of people times light) times ln(unit mean / zone mean), the PW means. `ntl_pw_theil_within` + `ntl_pw_theil_between` = `ntl_pw_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_mld_lit_within`**: The part of the zone's `ntl_pw_mld_lit` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit people times the unit's own `ntl_pw_mld_lit`. `ntl_pw_mld_lit_within` + `ntl_pw_mld_lit_between` = `ntl_pw_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_pw_mld_lit_between`**: The part of the zone's `ntl_pw_mld_lit` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit people times ln(zone mean / unit mean), the means of the lit observations. `ntl_pw_mld_lit_within` + `ntl_pw_mld_lit_between` = `ntl_pw_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_within`**: The part of the zone's `ntl_lpp_theil` that is inequality within units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times the unit's own `ntl_lpp_theil`. `ntl_lpp_theil_within` + `ntl_lpp_theil_between` = `ntl_lpp_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_theil_between`**: The part of the zone's `ntl_lpp_theil` that is inequality between units: the sum over the zone's units of each unit's share of the light of the zone's populated pixels times ln(unit mean / zone mean), the means of light per person. `ntl_lpp_theil_within` + `ntl_lpp_theil_between` = `ntl_lpp_theil` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_mld_lit_within`**: The part of the zone's `ntl_lpp_mld_lit` that is inequality within units: the sum over the zone's units of each unit's share of the zone's lit people times the unit's own `ntl_lpp_mld_lit`. `ntl_lpp_mld_lit_within` + `ntl_lpp_mld_lit_between` = `ntl_lpp_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).
- **`ntl_lpp_mld_lit_between`**: The part of the zone's `ntl_lpp_mld_lit` that is inequality between units: the sum over the zone's units of each unit's share of the zone's lit people times ln(zone mean / unit mean), the means of the lit observations. `ntl_lpp_mld_lit_within` + `ntl_lpp_mld_lit_between` = `ntl_lpp_mld_lit` (Shorrocks 1980), within rounding. Departments and Bolivia only (aggregates.csv).


## 8. Caveats: read before you regress

### 8.1 The seam

VIIRS-like changes satellite between 2011 and 2013, and the change is not uniform: it depends on how bright
the unit is. The median change of the log from 2011 to 2013, by the common fifth of brightness
(units above 0 at both ends):

| statistic | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|
| `ntl_mean`: median Δ ln | +1.36 | +0.44 | +0.03 | −0.12 | +0.09 |
| `ntl_mean`: units | 46 | 67 | 67 | 69 | 68 |
| `ntl_pw`: median Δ ln | +5.51 | +1.78 | +0.67 | +0.43 | +0.36 |
| `ntl_pw`: units | 39 | 67 | 66 | 69 | 68 |

Evaluation C1 compares the seam's median change in each fifth with ordinary windows of the same length inside an era.
For the plain mean it fails: the seam stands out from ordinary year-to-year change.
For the PW mean it fails: the seam stands out from ordinary year-to-year change.
A unit fixed effect does not remove a break that depends on brightness. Use growth within an era, or the reharmonized
[`viirs-like-reharmonized`](../viirs-like-reharmonized/README.md). The other statistics cross the same seam: §8.8.

### 8.2 Zeros and logs

`ntl_mean` is 0 in 3.7 % of unit-years (4.9 % in era 1, 2.0 % in era 2); within era 2, from 2013 to
2024, 329 units are above 0 at both ends; within era 1, from 1993 to 2011, 319.
`ntl_pw` is 0 in 6.0 % of unit-years (8.6 % in era 1, 2.0 % in era 2); within era 2, from 2013 to
2024, 328 units are above 0 at both ends; within era 1, from 1993 to 2011, 301.
`ln_ntl_mean` and `ln_ntl_pw` are missing at 0, so a growth rate in logs drops those units: report the sample.
Adding a constant before the log makes the result depend on the constant. Other statistics have more zeros (§7.3).

### 8.3 Nine-month years

1992 and 2012 average April to December, and 1992 is low; do not use them as endpoints of a growth rate.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. Dim units step: the median change of the log from 2016 to 2017 in the darkest fifth and the
brightest is +0.56 and +0.09 for the plain mean (against
−0.05 and +0.07 from 2015 to 2016); +0.23 and +0.01 for the PW mean (against
+0.06 and +0.07 from 2015 to 2016). Do not let a growth window start before
2017 and end after it without a dummy for 2017–2024.

### 8.5 The fixed people weight, and the moving mask

The people weight is WorldPop 2024 in every year. A people statistic is the light of the places where people live in
2024; it does not move when people move. With the same year's WorldPop instead (2015–2024, `ntl_pw_tv`), the
median absolute difference of the log of the PW mean is 0.009 in 2015 and 0.005 in 2020.

The area statistics average over the year's land pixels: 17 units have years in which the water mask
moved their pixel count by more than 1 % (`flag_mask_change` = 1, 126 unit-years). In those years an area
statistic changes partly because the area changes.

### 8.6 Small units

The smallest unit holds 59 pixels, and the fewest land pixels in any year is
59 (Tito Yupanqui). A statistic over a few dozen 15″ (about 464 m) pixels moves with a single
pixel, the maximum and the upper percentiles most; border pixels belong to the unit holding their centre.

### 8.7 Light is not only where people live

Gas flares, mines, airports and roads emit light without residents. The area statistics count every land pixel alike;
the people statistics discount unpopulated pixels. `flag_light_pc10` marks unit-years whose light per census
person exceeds ten times the national ratio.

### 8.8 The other statistics at the seam

The seam moves every statistic, not only the two evaluated ones. A descriptive check
(`pipelines/reharmonize/seam_stats.py`; METHODS.md, "Checks of the computation") sets the median unit's log change across the seam against the
25 ordinary windows of the same length:

| statistic | seam change (median Δ ln) | z among ordinary windows | rank p |
|---|---|---|---|
| `ntl_mean` | +0.09 | −0.2 | 0.731 |
| `ntl_sum` | +0.09 | −0.2 | 0.731 |
| `ntl_p99` | +0.14 | +1.1 | 0.308 |
| `ntl_max` | +0.66 | +10.6 | 0.038 |
| `ntl_sd` | +0.37 | +4.4 | 0.038 |
| `ntl_pw` | +0.69 | +5.4 | 0.038 |
| `ntl_pw_p90` | +0.56 | +4.6 | 0.038 |
| `ntl_pw_sd` | +0.72 | +8.0 | 0.038 |


`ntl_max`, `ntl_sd`, `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd` change across the seam more than in any ordinary window (p = 1/26).
Do not read a change across the seam of any of them as growth.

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
| growth within era 2 | 2013–2016 and 2017–2024 | a window across January 2017 |
| growth across the seam | the reharmonized dataset | any window spanning 2011–2013 |

The evaluation's recommendation for each purpose: [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## 10. The anomaly flags

`validation/anomalies.csv` lists unit-years that the screens of the anomaly notebooks flag on `ntl_mean` and on
`ntl_pw` (column `statistic`): spikes and dips, level shifts and trend changes, and spatial outliers (local
Moran's I after a false-discovery-rate control, and changes out of line with the neighbours'). Each flag has a robust
score, its size, a context tag (the seam, a partial year, the 2017 step, darkness, a small unit, ...; `candidate` when
none applies) and how many of four series of the same light flag the unit within a year (the columns are in
`data/variables.csv`). A flag is a reason to look, not a correction; the panel is not edited. The notebooks
(`notebooks/anomalies_ntl_mean.html`, `notebooks/anomalies_ntl_pw.html`) show how each screen works and how many flags
chance alone would give.
