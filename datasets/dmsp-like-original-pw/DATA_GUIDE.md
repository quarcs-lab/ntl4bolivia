# Data guide: DMSP-like, original, population-weighted mean (NTL4Bolivia 1.0)

`dmsp-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · **DATA_GUIDE** · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This guide is for the user of the data: what each file and column is, where it comes from, and what to watch
before running a regression. How the numbers were computed is in [METHODS.md](METHODS.md); how good they are, in
[QUALITY.md](QUALITY.md). Every number below is listed, with its source, in [CLAIMS.md](CLAIMS.md).

## 1. At a glance

- **What:** the population-weighted mean of the DMSP-like light value over the 30″ (about 928 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year).
- **Where and when:** Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits), every year
  1992–2024: 11,319 unit-years, no gaps.
- **Column to use:** `ntl_pw` (DN).
- **Two eras:** era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS).
- **Zeros:** 44.5 % of unit-years; 60 units are 0 in 2024 and 86 are above 0 in every year.
- **Recommended for:** The common evaluation does not recommend this dataset for any of the three purposes: for each, another DMSP-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies.

## 2. How to cite, and the license

**Cite the dataset as:**

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `dmsp-like-original-pw`, version 1.0]. Nagoya University.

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
W = P.pivot(index='geo_id', columns='year', values='ntl_pw')
# growth within era 2, between full years, units lit at both ends
ok = (W[2014] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2014])
print(ok.sum(), 'units; median growth', g.median())
```

```stata
use data/panel.dta, clear
generate dln = D.ln_ntl_pw           // missing across a zero
```

Do not compute `ln ntl_pw(2014) − ln ntl_pw(2013)` and call it growth: see §8.1.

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

Rebuild instructions: [REPLICATION.md](REPLICATION.md).

## 7. Variable dictionary

### 7.1 `data/panel.csv` (and `panel.dta`)

| # | variable | label | units |
|---|---|---|---|
| 1 | `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) |  |
| 2 | `year` | Calendar year of the annual composite |  |
| 3 | `era` | Satellite era: 1 = DMSP-OLS (1992-2013), 2 = derived from VIIRS (2014-2024) |  |
| 4 | `vnl_phase` | Input phase: 0 = DMSP 1992-2013, 1 = 2014-2016, 2 = 2017-2024 |  |
| 5 | `ntl_pw` | Population-weighted mean light, DN (WorldPop 2024 weight, fixed) | DN |
| 6 | `ntl_pw_tv` | PW mean light with the same year's WorldPop weight (2015-2024 only), DN | DN |
| 7 | `pop_wp_2024` | WorldPop 2024 population on the unit's light pixels (sum of weights) | persons |
| 8 | `n_px_all` | All pixels whose centre is in the unit (no mask) | pixels |
| 9 | `ln_ntl_pw` | ln(ntl_pw); missing where ntl_pw = 0 |  |
| 10 | `ine_mun_id` | INE 2024 municipal code (6 digits, string) |  |
| 11 | `mun_name` | Municipality or TIOC name (Spanish, with accents) |  |
| 12 | `dept` | Department |  |

Definitions:
- **`geo_id`**: The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC).

- **`year`**: The year of the annual light composite, 1992 to 2024.

- **`era`**: The era of the DMSP-like series: 1 = DMSP-OLS, 1992-2013; 2 = derived from VIIRS, 2014-2024. The two eras come from different satellites; in the original datasets a change across 2013 to 2014 mixes growth with the change of source. Values: 1 = era 1: DMSP-OLS (1992-2013); 2 = era 2: derived from VIIRS (2014-2024).

- **`vnl_phase`**: The input phase of the DMSP-like series: 0 = DMSP-OLS (1992-2013); 1 = derived from VIIRS 2014-2016; 2 = derived from VIIRS 2017-2024, when the VIIRS input changed (a step in January 2017). Values: 0 = DMSP-OLS 1992-2013; 1 = derived 2014-2016; 2 = derived 2017-2024 (new input).

- **`ntl_pw`**: The population-weighted mean of the DMSP-like light value over the 30″ (about 928 m) pixels whose centre is in the unit: sum of w x light over sum of w, where w is WorldPop R2025A 2024 population summed into each light pixel (edge cells split by area). The weight is fixed at 2024 for every year, so the measure moves only with light. No water or salt mask: unpopulated pixels have no weight. Computed in Earth Engine with `ee.Reducer.mean().splitWeights()` and checked against a local twin.

- **`ntl_pw_tv`**: As `ntl_pw`, but weighted by WorldPop R2025A population of the same year; 2015 to 2024 only (WorldPop R2025A starts in 2015), missing before. A check of the fixed weight, not a second headline.

- **`pop_wp_2024`**: The sum of the weights of `ntl_pw`: WorldPop R2025A 2024 population on the light pixels whose centre is in the unit. It is not census population (for that, see `pop_census` in the shared auxiliaries).

- **`n_px_all`**: The number of 30″ (about 928 m) pixels whose centre is in the unit, before any mask: the members over which the population-weighted mean is taken. Constant over years.

- **`ln_ntl_pw`**: The natural logarithm of `ntl_pw`, missing where it is 0.

- **`ine_mun_id`**: The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string.

- **`mun_name`**: The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list).

- **`dept`**: The department (one of nine) the unit belongs to.

In `panel.dta` only: **`mun_id`**, the INE code as a number, for `xtset`.


## 8. Caveats: read before you regress

### 8.1 The seam

DMSP-like changes satellite between 2013 and 2014, and the change is not uniform: it depends on how bright
the unit is. The median change of ln `ntl_pw` from 2013 to 2014, by the common fifth of brightness
(units above 0 at both ends):

| fifth | 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|
| median Δ ln | – | +0.45 | +0.32 | −0.16 | −0.19 |
| units | 0 | 12 | 44 | 61 | 68 |

Evaluation C1 compares the seam's median change in each fifth with ordinary windows of the same length inside an era.
For this dataset it passes, but its power to detect a graded seam of 0.5 log points is only
0.10: the pass does not show that the seam is harmless, and the table above shows large changes in the dim
fifths. A unit fixed effect does not remove a
break that depends on brightness. Use growth within an era, or the reharmonized [`dmsp-like-reharmonized-pw`](../dmsp-like-reharmonized-pw/README.md).

### 8.2 Zeros and logs

44.5 % of unit-years are 0 (52.0 % in era 1, 29.5 % in era 2). `ln_ntl_pw` is missing there, so a
growth rate in logs drops those units. Within era 2, from 2014 to 2024, 200 units are above 0 at both ends; within era 1,
from 1992 to 2013, 92. Report the sample. Adding a constant before the log makes the
result depend on the constant.

### 8.3 The 2009 composite

DMSP-OLS 2009 is top-coded in some bright cores (values stuck near the ceiling); the reharmonized datasets repair it.
Check results that hinge on 2009.

### 8.4 The January 2017 step

In January 2017 the source's VIIRS input changed. Dim units step: the median change of ln `ntl_pw` from 2016 to 2017 is
+0.20 in the darkest fifth and +0.04 in the brightest, against
0.00 and +0.08 from 2015 to 2016. Do not let a growth window start before
2017 and end after it without a dummy for 2017–2024.

### 8.5 The fixed weight

The weight is WorldPop 2024 in every year. The measure is the light of the places where people live in 2024; it
does not move when people move. With the same year's WorldPop instead (2015–2024, `ntl_pw_tv`), the median absolute
difference of the log is 0.005 in 2015 and 0.003 in 2020.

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
| growth within era 2 | 2014–2016 and 2017–2024 | a window across January 2017 |
| growth across the seam | the reharmonized dataset | any window spanning 2013–2014 |

The evaluation's recommendation for each purpose: [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## 10. The anomaly flags

`validation/anomalies.csv` lists unit-years that the screens of the anomaly notebook flag on `ntl_pw`: spikes and
dips, level shifts and trend changes, and spatial outliers (local Moran's I after a false-discovery-rate control, and
changes out of line with the neighbours'). Each flag has a robust score, its size, a context tag (the seam, a partial
year, the 2017 step, darkness, a small unit, ...; `candidate` when none applies) and how many of four series of the
same light flag the unit within a year (the columns are in §7). A flag is a reason to look, not a correction; the
panel is not edited. The notebook (`notebooks/anomalies.html`) shows how each screen works and how many flags chance
alone would give.
