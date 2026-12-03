# Bolivia's 343 municipalities at night, DMSP-like, 1992–2024: data guide

**Data set:** population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities / TIOCs, an
annual panel for 1992–2024.
**Version:** 1.0 (2026-12-03), the first release. [`CHANGELOG.md`](CHANGELOG.md) lists every change.
**Author:** Carlos Mendez (Nagoya University). **License:** CC BY 4.0.

This guide is the analyst's reference: what every variable is, how it was built, and what it can and cannot
tell you. Companion documents:
- [`METHODS.md`](METHODS.md): the data-and-methods text, written to be adapted into a paper;
- [`QUALITY.md`](QUALITY.md): the quality statement, fitness for use, and the limitations register
  (L01–L24);
- [`CLAIMS.md`](CLAIMS.md): the claims register. Every number in the documents it lists, this guide and METHODS
  among them, is recomputed from the files or recorded with the run that measured it;
- [`REPLICATION.md`](REPLICATION.md): how to reproduce every file, with software versions and provenance;
- [`DECISIONS.md`](DECISIONS.md): the design decisions, and why (D01–D41);
- [`references.bib`](references.bib): every source cited;
- [`AUDIT.md`](../AUDIT.md): the pre-registered tests, their rules, results and findings;
- [`AGENTS.md`](../AGENTS.md): orientation for AI agents and reviewers who audit or revise the data.

The Earth Engine pipeline and its teaching material are in the pipeline folder (`../README.md`). This panel
has a twin built from a VIIRS-like source on the same units (`gee` repository,
`exports/ntl-popweighted-bolivia-adm3-viirs-like/`; data package `data2026d-bolivia343-nlt-cheng2026`);
the two share their units, weight, benchmarks and variable names.

---

## 1. At a glance

| | |
|---|---|
| **Units** | 343 municipalities / TIOCs, the INE *Censo de Población y Vivienda 2024* list: 335 municipalities, 5 indigenous autonomies, 3 TIOCs |
| **Period** | 1992–2024, annual (33 years) |
| **Rows** | 343 × 33 = **11,319**, strongly balanced: every unit in every year |
| **Unit keys** | `geo_id` (SDSN 2025 key, the merge key to the boundary file); `ine_mun_id` (official INE 2024 code, 6-digit text); `mun_id` (the same INE code as a number: the Stata panel id) |
| **Light source** | Chiovelli et al. (2026), *Harmonized Nighttime Lights*, file `bloomtopcode_fix`: 30″ grid (≈ 922 m × 855–915 m here), **digital numbers (DN), not radiance**. **Lit = DN > 0**; a strict set uses DN > 9 |
| **Two eras** | **1992–2013 DMSP-OLS**, de-bloomed and top-coding corrected; **2014–2024 VIIRS turned into DMSP-like values** by a model trained on 2013. The switch changes the composition of light (the national total is continuous; unit totals shift by brightness): never compare the lit measures across 2013 → 2014 (§9.1); mind 2009 (§9.2) and the January 2017 step (§9.3) |
| **Population** | WorldPop R2025A 2024 as the **fixed weight**, on its own 93 m grid; INE census population interpolated to every year; WorldPop R2025A of each year 2015–2024 |
| **Boundaries** | SDSN Bolivia (2025), *Límites Municipales Bolivia 2025* |
| **Benchmarks** | INE census population, household electricity (1992, 2001, 2012, 2024) and a household asset index (2001, 2012, 2024); SDSN Bolivia's *Atlas ODS 2026*; INE department GDP 1988–2024. Validation: `../bolivia343_dmsplike_validation.ipynb` |

---

## 2. How to cite, and the license

**Cite the panel as:**

> Mendez, C. (2026). *Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 1.0]. Nagoya University.

**Cite the sources it is built from** (full entries in `references.bib`):
- **Lights.** Chiovelli, G., Michalopoulos, S., Papaioannou, E. and Regan, T. (2026), *Illuminating the
  Global South*, *The Economic Journal*, <https://doi.org/10.1093/ej/ueaf134>. Data: *Harmonized Nighttime
  Lights, 1992–2025*, <https://doi.org/10.5281/zenodo.20558766> (the `bloomtopcode_fix` file).
- **Its corrections and inputs.** Li et al. (2020), the DMSP series; Cao et al. (2019), the blooming
  correction; Bluhm and Krause (2022), the top-coding correction; Elvidge et al. (2021), the VIIRS input.
- **Population.** Bondarenko et al. (2025), WorldPop R2025A, 100 m constrained, v1,
  <https://doi.org/10.5258/SOTON/WP00839>.
- **Census and GDP.** INE Bolivia, *Censo Nacional de Población y Vivienda* 1992, 2001, 2012 and *Censo de
  Población y Vivienda 2024*; INE, *Producto Interno Bruto Departamental* (base 1990).
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Benchmarks.** Andersen and Argandoña (2026), *Atlas de los ODS en Bolivia 2026*, SDSN Bolivia.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).

**License.** The panel is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse
freely, with attribution. Users must also respect the terms of the sources (`QUALITY.md` L20):
- Chiovelli et al.'s harmonized series is CC BY 4.0 on its Zenodo record (read 2026-12-03);
- WorldPop distributes its data under CC BY 4.0;
- the SDSN boundaries and the Atlas are CC BY 4.0 per the data license of SDSN's geo4bolivia observatory;
  SDSN's own page asks for a citation of the boundaries;
- INE data are public; cite INE.

---

## 3. Files

In the build pipeline all of these are in `dmsp-like-via-bolivia343-boundaries/`. In the data package the
data files are in `data/`, and the documentation files and `SHA256SUMS` are at the package root:

| file | what it is |
|---|---|
| **`ntl_popw_bolivia343_dmsplike_annual_panel.dta`** | **The analysis panel.** 11,319 × 65, `.dta` format 118, which opens in Stata 14 and later. `xtset mun_id year`, labelled, annotated, signed (`datasignature`) |
| **`ntl_popw_bolivia343_dmsplike_annual_panel_full.csv`** | **The same 65 variables as CSV**, for R / Python. Value labels are written as codes |
| `ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf` / `.log` | The codebook: `describe`, every note and characteristic, `codebook`, `xtdescribe`, `xtsum` |
| `ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv` | **Machine-readable variable dictionary**, one row per variable: type, format, label, value label, units, source, formula, CSV name, ε, notes. Written from the saved `.dta` |
| `DATA_GUIDE.md`, `METHODS.md`, `QUALITY.md`, `CLAIMS.md`, `REPLICATION.md`, `DECISIONS.md`, `references.bib`, `CHANGELOG.md` | Documentation |
| `SHA256SUMS` | SHA-256 of every file (`shasum -a 256 -c SHA256SUMS`) |
| `ntl_popw_bolivia343_dmsplike_annual_panel.csv` | The panel as delivered by Earth Engine (28 columns, original names) |
| `pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year, 2015–2024, as delivered by Earth Engine: `Population` (native 93 m sum), `PopPixels`. Byte-identical to the VIIRS-like panel's file |
| `bolivia343_dmsplike_light_diagnostics.csv` | Unit × year diagnostics of the light: the non-residential and fire shares, GAIA impervious surface. Built by `../tools/build_light_diagnostics.py` from the audit's Earth Engine tables |
| `bolivia343_population_annual_census.csv` | Census population by unit and year, 1992–2024 (interpolated, §6.3) |
| `bolivia343_census_benchmarks.csv` | Unit × census year: population, households, households with electricity, on the 343 units |
| `bolivia343_census_assets.csv` | Unit × census year (2001, 2012, 2024): household assets and housing conditions, and the asset index |
| `bolivia343_sdsn_atlas_benchmarks.csv` | Unit × Atlas indicator × year: 68 SDSN *Atlas ODS 2026* indicators (67 benchmarks and the composite IDS), each with its classification, expected sign and reference years |
| `bolivia_dept_gdp_ine.csv` | Department × year real GDP, 1988–2024: total, basic prices, extractive, non-extractive |
| `bolivia343_dmsplike_threshold_test.json` | The strict-threshold test PT1 and its verdict |
| `bolivia343_dmsplike_seam_tests.json` | The switch and 2009–2010 tests PT2 and PT3, and their verdicts |
| `bolivia343_dmsplike_measurement_tests.json` | The fire, non-residential and 2017-step tests PT4, PT5 and VT-F |
| `bolivia343_dmsplike_anomalies.csv` | One row per anomaly flag and window (4,622 rows; 3,770 distinct flags), from the space-time notebook |
| `ntl_popw_bolivia343_annual_boundaries.geojson` | The 343 polygons (UTF-8): `geo_id`, `ine_mun_id`, names, `unit_type`, `Population`, both areas. The VIIRS-like panel's file, byte-identical |

The five benchmark files, the WorldPop series and the boundary file are byte-identical to the VIIRS-like
panel's and keep their names (DECISIONS D15).

Built by, in the pipeline folder (`../`):
- `ntl-popweighted-bolivia-adm3-dmsp-like.js` (Earth Engine): the panel CSV;
- `build_bolivia343_benchmarks.py`: the census, asset, Atlas and GDP files, from the sources' own tables
  (`../inputs/`);
- `tools/build_light_diagnostics.py`: the light diagnostics;
- `tools/build_threshold_test_dmsplike.py`, `tools/build_seam_tests_dmsplike.py`,
  `tools/build_measurement_tests_dmsplike.py`: the pre-registered tests;
- `build_bolivia343_dmsplike_panel_dta.do`: the `.dta`, its CSV twin and the codebook;
- `check_bolivia343_dmsplike_panel_dta.py`: an independent 86-point cross-check;
- `verify_bolivia343_dmsplike_claims.py`: the claims register (`CLAIMS.md`);
- `bolivia343_dmsplike_space_time_anomalies.ipynb` (anomaly table) and `bolivia343_dmsplike_validation.ipynb`
  (credibility); the data package ships both as HTML in `docs/`.

---

## 4. Quick start

Run from the folder that holds the data files (`data/` in the data package).

```stata
use "ntl_popw_bolivia343_dmsplike_annual_panel.dta", clear
xtdescribe                       // xtset mun_id year: 343 x 33, strongly balanced
notes                            // how every variable was built
notes ntl_mean_lit               // ... or one variable
char list ntl_pw_mean[]          // its CSV name, units, source, formula

* Growth within the VIIRS-derived era, pure logs: a common trend and a step for the January 2017
* input change (vnl_phase), within units (unit fixed effects)
xtreg lnp_ntl_sum c.year i.vnl_phase if era == 2, fe vce(cluster mun_id)

* Growth within the DMSP era, on its own
xtreg lnp_ntl_sum c.year if era == 1, fe vce(cluster mun_id)

* Light per person with a population that changes every year (census-based)
xtline ntl_pc_census if dept_code == 9, overlay legend(off)    // Pando
```

`mun_id` displays with its leading zero (`%06.0f`). `year` carries Stata's yearly format `%ty`.

```r
library(haven)
p <- read_dta("ntl_popw_bolivia343_dmsplike_annual_panel.dta")
# or the CSV twin, keeping the two keys as text
library(readr)
p <- read_csv("ntl_popw_bolivia343_dmsplike_annual_panel_full.csv",
              col_types = cols(geo_id = col_character(), ine_mun_id = col_character()))
```

```python
import pandas as pd
p = pd.read_stata("ntl_popw_bolivia343_dmsplike_annual_panel.dta", convert_dates=False)
# or the CSV twin: keys as text, and the exact float parser
p = pd.read_csv("ntl_popw_bolivia343_dmsplike_annual_panel_full.csv",
                dtype={"geo_id": str, "ine_mun_id": str}, float_precision="round_trip")
```

- Read `geo_id` and `ine_mun_id` as **text**. A numeric read silently drops `ine_mun_id`'s leading zero.
- In pandas, `float_precision='round_trip'` reproduces the values exactly: the default fast parser is off by
  up to 1e-13 (relative). `convert_dates=False` keeps `year` a number instead of a date.

---

## 5. The sources

### 5.1 Lights: Chiovelli et al. (2026), harmonized DMSP-like series

The light is the `bloomtopcode_fix` file of the authors' Zenodo release, uploaded unchanged to Earth Engine
(`projects/ee-carlosmendez777/assets/dmsp_like_econ`): 34 annual images, 1992–2025, of which the panel uses
1992–2024. Values are whole digital numbers on a 30-arc-second grid. METHODS §2.1 has the full description;
in short:
- **1992–2013, DMSP-OLS** (Li et al., 2020), with two corrections:
  - **blooming removed** (Cao et al., 2019): light that spills from bright pixels onto their neighbours is
    estimated and subtracted, which leaves more pixels dark;
  - **top coding corrected** (Bluhm and Krause, 2022): pixels with DN ≥ 55 are replaced, in the rank order
    of the radiance-calibrated DMSP, by draws from a truncated Pareto distribution between 55 and 2,000. **A
    value above 63, the sensor's ceiling, comes from this correction, not from an observation.**
- **2014–2024, VIIRS-derived:** EOG's annual VIIRS composites (VNL v2, fires and background removed) are
  mapped to DMSP-like DN by an extremely randomised trees model trained on 2013. In the authors' out-of-sample
  test (the model trained on 2012 predicting 2013, globally), 53 % of the pixels it predicts lit are lit in
  DMSP (Chiovelli et al., 2026, §1.2.2). If the 2013 model behaves alike, it lights up many pixels that DMSP
  left dark: one candidate explanation of the jump in lit area at the switch. The other is the change of the
  VIIRS input's configuration between 2013 (`vcmcfg`) and 2014 (`vcmslcfg`). Which one, or both, is open
  (QUALITY §4; §9.1).

### 5.2 Population: three series, never spliced

- `pop_2024`: WorldPop R2025A 2024, Bolivia raster, building-constrained, summed on its own ~93 m grid. It is
  the fixed weight of `ntl_pw_mean`. National total 12,326,588.92.
- `pop_census`: census population interpolated to 1 July of every year (§6.3).
- `pop_wp`: WorldPop R2025A of each year 2015–2024, on the same grid, the weights of `ntl_pw_mean_tv`.

The three are never spliced: WorldPop and the census disagree, unit by unit (§9.6).

### 5.3 Boundaries: SDSN Bolivia 2025

SDSN Bolivia's *Límites Municipales Bolivia 2025*, 343 units matched one-to-one to the INE 2024 codes. Lakes
and salt flats are holes, not units. The source's equal-area land area is kept as `area_ea_km2`.

### 5.4 Census, Atlas and GDP benchmarks

The benchmark files are byte-identical to the VIIRS-like panel's. METHODS §2.4 describes them:
- census population and electricity access on the 343 units, 1992, 2001, 2012 and 2024 (national totals
  6,420,792; 8,274,325; 10,059,856; 11,365,333);
- a household asset index, 2001, 2012 and 2024;
- the SDSN *Atlas ODS 2026*: 67 municipal indicators (38 census, 29 administrative) and the composite IDS,
  at two points stored as 2012 and 2024;
- INE department GDP, 1988–2024, total and non-extractive.

---

## 6. How the panel was built

### 6.1 Earth Engine (`ntl-popweighted-bolivia-adm3-dmsp-like.js`, version 1.0, exported 2026-12-03)

1. **Two grids.** The light raster's own 30″ grid for the whole-pixel counts, and WorldPop's 3″ grid (~93 m;
   10 × 10 cells per light pixel) for everything that involves population or a sum. Every reduction is pinned
   to the grid's projection with no metre scale.
2. **Light on the 93 m sub-grid.** Each light pixel is split into its 100 cells, and a unit takes the cells
   it covers, coverage-weighted at its boundary. A border pixel's light therefore goes to the side where its
   cells lie.
3. **Population on its own grid.** WorldPop is summed where it is; each cell reads the DN of the light pixel
   that holds it. Zero outside the raster and over water.
4. **One zonal reduction per year.** Every **sum** weights a boundary cell by the share of it inside the
   polygon. Every whole-pixel **count** counts a light pixel fully. Summing a constant 1 under each mask gives
   the **coverage-weighted counts** that match the sums.
5. **Two lit thresholds.** Lit = DN > 0 for the main lit counts, lit share and lit mean; strictly lit = DN > 9
   for the `_t` set. Totals and the weighted means keep all positive light.
6. **Delivered columns** (CSV names in brackets):
   - `ntl_sum` [`Sum_NTL`] = Σ coverage × DN over pixels with DN > 0;
   - `ntl_sum_area` [`SumArea_NTL`] = Σ coverage × DN × area (km²) over the same pixels;
   - `ntl_sum_lit` [`SumLit_NTL`] = the same as `ntl_sum` (lit = DN > 0);
   - `ntl_sum_lit_t` [`SumLit_NTL_T`] = Σ coverage × DN over pixels with DN > 9;
   - `ntl_sum_gt63` [`SumGt63_NTL`] = Σ coverage × DN over pixels with DN > 63;
   - `n_px_lit` [`N_Lit`], `n_px_lit_t` [`N_LitT`], `n_px_gt63` [`N_Gt63`], `n_px_valid` [`N_Valid`] =
     whole-pixel counts;
   - `n_px_lit_w` [`N_LitW`], `n_px_lit_t_w` [`N_LitTW`], `n_px_valid_w` [`N_ValidW`] = coverage-weighted
     counts;
   - `ntl_mean_lit` [`Mean_NTL`] = `ntl_sum_lit / n_px_lit_w`, and `ntl_mean_lit_t` [`Mean_NTL_T`] =
     `ntl_sum_lit_t / n_px_lit_t_w`, blank when no pixel is (strictly) lit;
   - `ntl_pw_mean` [`PWMean_NTL`] = Σ(pop × max(DN, 0)) / Σ pop over all populated cells, 2024 weight;
   - `ntl_pw_mean_tv` [`PWMeanTV_NTL`] = the same with each year's own weight, 2015–2024;
   - `pw_obs_share` [`PWObsShare`], `pop_2024` [`Population`], `area_geod_km2` [`Area_km2`], `area_ea_km2`
     [`AreaEA_km2`].
7. **The WorldPop series.** The same population sum for each year 2015–2024. Its 2024 row equals `pop_2024`
   exactly. The file is the VIIRS-like panel's, byte-identical, because the weight and the units are the same.

### 6.2 Benchmarks (`build_bolivia343_benchmarks.py`)

The script reads INE's tables and the Atlas, maps them to the 343 units, interpolates census population,
builds the asset index, and parses the department GDP tables. It asserts every national total against INE's,
the Atlas's 343 keys and names, and the asset index's congruence across censuses. Its five outputs are
byte-identical to the VIIRS-like panel's (`../AUDIT.md` §2).

### 6.3 Census population in every year

Population is interpolated geometrically between census dates (3 Jun 1992, 5 Sep 2001, 21 Nov 2012, 23 Mar
2024) and evaluated at 1 July, with t, c₀ and c₁ counted in days:

P(t) = P(c₀) · (P(c₁)/P(c₀))^((t − c₀)/(c₁ − c₀))

1 July 2024 lies 100 days after the last census and is extrapolated at the 2012–2024 rate
(`pop_census_method = 2`). National totals at 1 July: 6.43 million (1992), 8.23 million (2001), 9.99 million
(2012), 11.40 million (2024).

### 6.4 The Stata build (`build_bolivia343_dmsplike_panel_dta.do`)

The build:
- renames the columns and adds identifiers, era and VNL-phase indicators, populations, derived measures, the
  light diagnostics and anomaly counts;
- writes labels, notes and characteristics;
- asserts every structural fact along the way.

`check_bolivia343_dmsplike_panel_dta.py` then re-derives every column independently: 86 of 86 checks pass.

### 6.5 The pre-registered tests

Every adjustment the panel could have made was put to a test written down before it ran (`../AUDIT.md` §1).
None of them changed a value:
- **PT1**, a strict lit threshold: no threshold resolves the switch; DN > 9 was chosen by the fallback rule
  and ships as extra columns;
- **PT2**, a bridge across 2013 → 2014: the switch was not detected in total light, so no bridge was tested;
- **PT3**, a fix of 2009 or 2010: nothing qualified;
- **PT4**, fires: "not excluded", so `fire_share` ships as a screening variable;
- **PT5**, non-residential light: material, so `ntl_sum_res` and `nonres_share` ship and aggregates are
  reported on both totals;
- **VT-F**, the January 2017 step: found, so `vnl_phase` ships.

---

## 7. Variable dictionary

A **pixel** is one 30″ light cell: about 922 m north–south and 915 m (north) to 855 m (south) east–west here,
so roughly 0.84 km² in the north and 0.79 km² in the south. Light is summed on WorldPop's 93 m cells, 100 to a
pixel, so the coverage-weighted counts are in **pixel-equivalents**. **DN** is the source's digital number;
**lit** means DN > 0 and **strictly lit** DN > 9. "Missing" means Stata system missing (`.`). The 65
variables, in panel order:

### Identifiers

| variable | type | content | from |
|---|---|---|---|
| `mun_id` | long | **Panel id**: the INE 2024 code as a number; displays with its leading zero (`%06.0f`) | `real(ine_mun_id)` |
| `geo_id` | str11 | SDSN 2025 key `BO-dd-pp-mm`, **the merge key to the boundary file**. Its department digits follow SDSN order, not INE order | EE |
| `ine_mun_id` | str6 | Official INE 2024 code, IDEP(2) + IPROV(2) + IMUN(2), text with its leading zero | EE |
| `mun_name`, `mun_name_ascii` | str | Official name, with accents / ASCII | EE |
| `dept`, `dept_code` | str, byte | Department; INE code 1 Chuquisaca … 9 Pando (labelled) | EE / first 2 digits of `ine_mun_id` |
| `unit_type`, `unit_type_code` | str, byte | 1 Municipality (335), 2 Indigenous autonomy on a municipality (5), 3 TIOC (3). Uru Chipaya (`040903`) is typed from INE's list | EE |

### Time and era

| variable | content |
|---|---|
| `year` | Year of the annual composite, 1992–2024 (`%ty`) |
| `era` | 1 = DMSP-OLS, 1992–2013; 2 = VIIRS-derived, 2014–2024 |
| `vnl_phase` | 0 = 1992–2013; 1 = 2014–2016; 2 = 2017–2024, around the January 2017 step of the VIIRS input (§9.3) |

Every composite is a full calendar year: there is no partial-year indicator.

### Light measures

| variable | units | definition | missing |
|---|---|---|---|
| `ntl_pw_mean` | DN | **Population-weighted mean DN**: Σ(pop × DN) / Σ pop over all populated 93 m cells, dark ones as 0, 2024 weights | never (0 in 4,962 unit-years) |
| `ntl_pw_mean_tv` | DN | The same, with **each year's own** WorldPop weight. Equal to `ntl_pw_mean` in 2024 | before 2015 |
| `ntl_sum` | DN × pixels | **Total light**: Σ coverage × DN over pixels with DN > 0. Extensive | never (0 if dark: 4,876 unit-years) |
| `ntl_sum_area` | DN × km² | **Total light, area-weighted**: the same with each cell's area. Removes a 6.7 % north–south tilt in levels; identical growth | never |
| `ntl_sum_lit` | DN × pixels | Light of lit pixels: **equal to `ntl_sum`**, since lit = DN > 0. Kept for schema parity with the VIIRS-like panel | never |
| `ntl_sum_res` | DN × pixels | **Residential light** = `ntl_sum × (1 − nonres_share)`: the light on pixels where GHS-POP places residents | 15 unit-years (§9.8) |
| `ntl_sum_lit_t` | DN × pixels | **Light of strictly lit pixels**, DN > 9 | never |
| `ntl_sum_gt63` | DN × pixels | **Light above DN 63**, the sensor's ceiling: light that exists only through the top-coding correction (§9.12) | never (0 in every unit in 2009) |
| `ntl_mean_lit` | DN | **Mean DN of lit land** = `ntl_sum_lit / n_px_lit_w` | 4,891 unit-years with `n_px_lit = 0` |
| `ntl_mean_lit_t` | DN | **Mean DN of strictly lit land** = `ntl_sum_lit_t / n_px_lit_t_w` | 8,794 unit-years with `n_px_lit_t = 0` |

### Pixel counts and coverage

| variable | definition |
|---|---|
| `n_px_lit`, `n_px_lit_t`, `n_px_gt63` | Lit (DN > 0), strictly lit (DN > 9) and above-63 pixels, **whole-pixel** counts on the light grid: a light pixel counts once if Earth Engine gives it any weight in the unit on the light grid |
| `n_px_valid` | Pixels with a valid observation, whole-pixel count. Minimum 29 |
| `n_px_lit_w`, `n_px_lit_t_w` | Lit and strictly lit pixels, **coverage-weighted** pixel-equivalents inside the unit, on the 93 m sub-grid. They can exceed the whole-pixel counts by at most 0.06 |
| `n_px_valid_w` | Observed pixels, coverage-weighted. `n_px_valid` exceeds it by 1.0–88 % (median 9.1 %): on a coarse grid many pixels straddle the border |
| `pw_obs_share` | Share of the unit's population on observed pixels: 1 everywhere |

### Population and areas

| variable | definition |
|---|---|
| `pop_2024` | WorldPop R2025A 2024 summed on its own 93 m grid, constant within a unit. National 12,326,588.92. The weight of `ntl_pw_mean` |
| `pop_census` | Census-based population of the year (§6.3) |
| `pop_census_method` | 1 interpolated; 2 extrapolated (2024 only) |
| `pop_wp` | WorldPop R2025A of the year, same grid, 2015–2024 (missing before). Equals `pop_2024` in 2024 |
| `area_ea_km2` | Land area, equal-area (source). **Use for densities** |
| `area_geod_km2` | Earth Engine geodesic area, 0.25–0.41 % above `area_ea_km2`. Never mix the two |

### Derived measures

| variable | definition |
|---|---|
| `lit_share` | `n_px_lit_w / n_px_valid_w`: share of the unit's land that is lit (DN > 0) |
| `lit_share_t` | `n_px_lit_t_w / n_px_valid_w`: share strictly lit (DN > 9) |
| `ntl_pc` | `ntl_sum / pop_2024`: light per person, **fixed** 2024 population (its time path is `ntl_sum`'s) |
| `ntl_pc_census` | `ntl_sum / pop_census`: light per person, census population of the year. **The preferred per-person measure** (§9.6) |
| `ntl_pc_wp` | `ntl_sum / pop_wp`, 2015–2024 |

### Light diagnostics (`bolivia343_dmsplike_light_diagnostics.csv`)

| variable | definition | missing |
|---|---|---|
| `nonres_share` | Share of the unit's light (light grid) on pixels where GHS-POP R2023A places fewer than 0.5 residents: gas fields and flares, mines, industry, transport, and glow on empty land (§9.10) | where the unit has no light on the light grid (4,891 unit-years) |
| `fire_share` | 2014–2024: share of the unit's light (light grid) on pixels with at least one night fire detection that year (VNP14A1, dilated one pixel). **An upper bound** (§9.11) | before 2014; where the unit has no light on the light grid (1,059 VIIRS-derived unit-years) |
| `gaia_imperv_px` | GAIA impervious surface, in pixel-equivalents of GAIA's ~30 m grid, 1992–2018 | after 2018 |
| `flag_light_pc10` | 1 where light per census person exceeds ten times the national level of the year: 25 unit-years in 5 units (Porongo, Colpa Bélgica, Lagunillas and Santa Rosa del Sara in Santa Cruz; San Pedro in Pando) | never |

### Logarithms

| variable | definition |
|---|---|
| `ln_ntl_pw_mean`, `ln_ntl_pc`, `ln_ntl_mean_lit`, `ln_lit_share` | ln(x + ε), ε = 0.1 × the median positive value over the panel (0.133, 0.00056, 0.222, 0.00199; `char [epsilon]`): the anomaly notebook's transform, applied in the panel. The detectors compute their own inputs from the panel CSV, and per person they use **census** population, whereas `ln_ntl_pc` is light per WorldPop-2024 person (not credible unit by unit, QUALITY §1). **Do not use for growth** (§9.4) |
| `lnp_ntl_sum`, `lnp_ntl_pw_mean`, `lnp_ntl_pc`, `lnp_ntl_pc_census`, `lnp_ntl_pc_wp`, `lnp_ntl_mean_lit`, `lnp_lit_share` | **Pure logs** ln(x), missing where x = 0 (4,876 unit-years for `ntl_sum`; 4,962 for `ntl_pw_mean`). **Use these for growth rates and convergence** |
| `lnp_ntl_mean_lit_t`, `lnp_lit_share_t` | Pure logs of the strict measures, missing where they are missing or 0 |

### Anomaly flags (see §10)

| variable | definition |
|---|---|
| `anom_n` | Anomaly flags at this unit-year (distinct measure × kind) |
| `anom_n_cand` | … not explained by any context tag |
| `anom_n_spike`, `anom_n_break`, `anom_n_spatial` | … by family |
| `anom_corrob` | Largest number of the 4 measures flagging this unit within ±1 year (0 = none) |
| `anom_shortlist` | 1 for the **56 units** with a candidate, in either era, that 3+ measures corroborate |

---

## 8. Panel structure and analysis windows

- `xtset mun_id year, yearly`: strongly balanced, 343 × 33.
- **Recommended windows:**

  | window | Stata | use |
  |---|---|---|
  | 2014–2024 | `era == 2` | the VIIRS-derived era; control for `vnl_phase` |
  | 2017–2024 | `vnl_phase == 2` | after the January 2017 step, for dim units (§9.3) |
  | 1992–2013 | `era == 1` | the DMSP era, within itself; noisier (§9.7) |

- **Never** compare the lit share or the lit mean across 2013 → 2014 (§9.1). For totals, no break was
  detected, but changes that cross the switch do not validate either: in a pooled panel, give each unit
  era-specific effects (or restrict the sample). A two-way fixed effects model does not absorb the switch.
- **Estimate growth as a fitted trend, not as a two-year difference** (§9.7), and control for `vnl_phase` in
  VIIRS-derived-era work.

---

## 9. Caveats: read before you regress

### 9.1 The 2013 → 2014 switch changes the composition of light; unit totals shift too

Nationally, total light moves +0.002 log points into 2014, while the lit share at DN > 0 rises 0.236 and the
mean lit DN falls 0.233 (`../bolivia343_dmsplike_space_time_anomalies.ipynb` §1b). Two mechanisms are
candidates, neither settled (§5.1; QUALITY L02): the model lighting dim pixels that DMSP left dark, and the
VIIRS input's change of configuration.
- **The national total is continuous, but unit totals are not.** Among the 185 units lit in all four anchor
  years 2012–2015, in both this series and the yardstick, the median change in ln total light into 2014 is
  +0.418 in the dimmest tercile, +0.012 in the middle and −0.100 in the brightest (`../AUDIT.md` §3, PT2).
- The pre-registered gate on total light did not fire, so nothing was bridged. But its interval for the
  dim-to-bright gap is wide because of one placebo pair (2005→2006); without that pair the gap, 0.518, would
  lie outside its interval [−0.384, 0.413] (a sensitivity, not pre-registered).
- No strict threshold from DN 1 to 10 resolves the switch; DN > 9 is the fallback choice (PT1).
- So: never compare `lit_share`, `n_px_lit*`, `ntl_mean_lit` or their strict twins across the switch, and do
  not expect cross-switch changes in any measure to validate (QUALITY L02).

### 9.2 2009 carries no top-coding correction

The correction replaces pixels with DN ≥ 55. In 2009 no pixel in Bolivia exceeds 54, so nothing is replaced:
the light above DN 63 is zero in every unit, against 14.0 % of national light in 2008 and 17.9 % in 2010. The
pre-registered test PT3 found no artifact in totals, so the year is kept as published. Do not read
`ntl_sum_gt63` or `n_px_gt63` in 2009 (QUALITY L04).

### 9.3 Inside the VIIRS-derived era: a step in January 2017

In the dimmest fifth of units, the median change into 2017 is 0.242 log points for `ntl_pw_mean` and 0.387
for the lit share, outside the range of the other VIIRS-derived years. The step is in the series' VIIRS
input. Control for `vnl_phase` with every light measure, or start dim units' windows in 2017 (QUALITY L06).

### 9.4 Dark units, and logs

Half the DMSP-era unit-years carry no light: 247 of 343 units are dark in 1992, and 55 still are in 2024.
- Pure logs (`lnp_*`) drop dark unit-years; the ε-logs (`ln_*`) keep them but compress dim growth.
- So pure-log statistics rest on the lit subset: state `n` with every one.
- For dark units, the lit indicator (any lit pixel-equivalent) is the measure that varies.

### 9.5 The weight is fixed at 2024

`ntl_pw_mean` weights every year by where people lived in 2024: a fixed-weight index that cannot see
migration. `ntl_pw_mean_tv` uses each year's own weight for 2015–2024.

### 9.6 WorldPop and the census disagree, unit by unit

WorldPop 2024 over census population ranges from 0.51 to 1.89 across units (5th–95th percentile), and from
−46.7 % (Pando) to +47.4 % (Potosí) across departments. Nationally WorldPop is 8.1 % above the census
population interpolated to 1 July 2024 (11,402,123), and 8.5 % above the 23 March 2024 count (11,365,333). **Use
`pop_census` for per-person measures** (`ntl_pc_census`).

### 9.7 Noise: unit-level growth is a trend, not a difference

One-year noise is two to three times larger in the DMSP years (robust scale of the weighted mean 0.205,
against 0.079 in the VIIRS-derived years; anomaly notebook §6). The national composition shifts into 2004
and 1993 are larger than the switch. Estimate growth as a fitted trend over a long window, never as the
difference of two years.

### 9.8 Border pixels and small units

- A 30″ pixel is about 0.8 km², so many pixels straddle a unit's border; the coverage weights on the 93 m
  sub-grid allocate them.
- In 162 unit-years less than one pixel-equivalent of lit land lies inside a lit unit, so its lit mean is the
  DN of a pixel mostly outside it.
- In 15 unit-years a unit catches a sliver of a light pixel that Earth Engine gives no weight in the unit on
  the light grid (`n_px_lit = 0`,
  `n_px_lit_w` up to 0.038): treat them as dark. Their `ntl_sum_res` is missing, because `nonres_share` is
  measured on the light grid.

### 9.9 The pixel-area tilt of `ntl_sum`

Pixels shrink from north to south: the mean area of a unit's lit pixels ranges from 0.790 km² (south) to
0.843 km² (north) across unit-years, a 6.7 % tilt. Use `ntl_sum_area` to compare levels across latitude;
growth rates are identical.

### 9.10 Part of the light is not residential

Light on pixels without GHS-POP residents is 6.0 % (1995) to 12.8 % (2024) of national light, above 10 % in
9 of the 33 years: gas fields and flares, mines, transport, and glow spilling onto empty land. It rises
within each era, 6.9 % → 7.5 % over 1992–2013 and 9.1 % → 12.8 % over 2014–2024, and steps up at the switch
(+1.54 points) and into 2017 (+0.75): compare it within eras, never across the switch. The
pre-registered test PT5 found it material, so **report national and department aggregates on both `ntl_sum`
and `ntl_sum_res`**. Potosí holds 5.9 % of national light in 2024, but 4.4 % of residential light.

### 9.11 Fires: a screening variable

`fire_share` is an upper bound: 9.3–17.2 % of national light per year lies in fire-touched pixels, but the
series' VIIRS input already removes fires, and a pixel that saw one fire also carries its town's light. Use
it to screen units, never to correct them (QUALITY L08).

### 9.12 DN, and values above 63

- DN is a relative brightness scale, not radiance: compare units and years, not physical quantities.
- Raw DMSP saturates at 63. Values above it are rank-assigned draws from a fitted distribution. Light above
  DN 63 is 1.2–37.9 % of national light in the DMSP years other than 2009, and 40.1–46.4 % in the
  VIIRS-derived years. In the bright cores, the series is largely modelled: `ntl_sum_gt63 / ntl_sum` says how
  much (QUALITY L10).
- The source paper describes 1992–2023; 2024 lies beyond it (QUALITY L11).

---

## 10. The anomaly flags

`bolivia343_dmsplike_anomalies.csv` holds one row per anomaly flag and window: 4,622 rows on 299 units, 3,770
distinct flags (`../bolivia343_dmsplike_space_time_anomalies.ipynb` §9). The detectors are the VIIRS-like
panel's, unchanged (DECISIONS D26):
- **spikes and dips:** a one-year reversal of at least 25 % beyond 5 robust standard deviations of the era's
  one-year noise;
- **level shifts and trend changes:** PELT with a 6·σ²·ln T penalty, segments of at least three years;
- **spatial outliers:** LISA high-low and low-high outliers, and changes out of line with the neighbours'.

They run on four measures (`ntl_pw_mean`, light per census person, `ntl_mean_lit`, `lit_share`) in three
windows: 1992–2024, 1992–2013 and 2014–2024.

**Context tags** explain a flag away before it is called a candidate: `switch` (2013–2015), `sensor-2009`
(2008–2011), `system-step` (2016–2018), `dark/zero`, `low-signal`, `small-unit` and `window-edge`. 723 rows
remain candidates. 56 units carry a candidate that three or more measures corroborate: the shortlist
(`anom_shortlist`). The panel's `anom_*` variables count the flags per unit-year.

**Flags are statistical leads, not events.** Verify any flag before treating it as one (QUALITY L22).

---

## 11. Merging the geometry

The polygons are in `ntl_popw_bolivia343_annual_boundaries.geojson` (UTF-8), keyed by `geo_id`:

```python
import geopandas as gpd, pandas as pd
g = gpd.read_file("ntl_popw_bolivia343_annual_boundaries.geojson", engine="pyogrio")
p = pd.read_csv("ntl_popw_bolivia343_dmsplike_annual_panel_full.csv",
                dtype={"geo_id": str, "ine_mun_id": str}, float_precision="round_trip")
m = g[["geo_id", "geometry"]].merge(p[p.year == 2024], on="geo_id", validate="1:1")
```

```r
library(sf); library(dplyr)
g <- st_read("ntl_popw_bolivia343_annual_boundaries.geojson")
m <- left_join(g["geo_id"], filter(p, year == 2024), by = "geo_id")
```

In Stata, convert the GeoJSON to a Shapefile first (for example `ogr2ogr -f "ESRI Shapefile"
bolivia343.shp ntl_popw_bolivia343_annual_boundaries.geojson`), then `spshape2dta` and `merge m:1 geo_id`.
The GeoJSON holds 343 features, Polygons and MultiPolygons.

---

## 12. Summary statistics

Over all unit-years of each era (zeros included; `ntl_mean_lit` and `nonres_share` where defined):

| variable | era | n | mean | median | max | share of zeros |
|---|---|---|---|---|---|---|
| `ntl_sum` (DN × pixels) | DMSP | 7,546 | 334.6 | 0 | 37,824.7 | 50.7 % |
| | VIIRS-derived | 3,773 | 866.6 | 46.0 | 55,589.3 | 27.8 % |
| `ntl_pw_mean` (DN) | DMSP | 7,546 | 3.07 | 0 | 148.97 | 51.3 % |
| | VIIRS-derived | 3,773 | 6.82 | 0.50 | 226.20 | 28.9 % |
| `ntl_mean_lit` (DN) | DMSP | 3,714 | 4.88 | 2.34 | 82.88 | — |
| | VIIRS-derived | 2,714 | 5.09 | 2.13 | 121.47 | — |
| `lit_share` | DMSP | 7,546 | 0.042 | 0 | 1 | 50.7 % |
| | VIIRS-derived | 3,773 | 0.102 | 0.011 | 1 | 27.8 % |
| `ntl_sum_gt63` (DN × pixels) | DMSP | 7,546 | 76.2 | 0 | 21,565.8 | 98.1 % |
| | VIIRS-derived | 3,773 | 375.9 | 0 | 41,893.9 | 94.8 % |
| `nonres_share` | DMSP | 3,714 | 0.221 | 0.154 | 1 | 13.1 % |
| | VIIRS-derived | 2,714 | 0.299 | 0.259 | 1 | 7.2 % |

The minimum of `ntl_mean_lit` is 1 DN, the smallest lit value; every other minimum is 0.

---

## 13. References

Full entries are in [`references.bib`](references.bib):
- Andersen, L. E. and Argandoña, F. (2026). *Atlas de los ODS en Bolivia 2026*. SDSN Bolivia.
- Bluhm, R. and Krause, M. (2022). Top lights: Bright cities and their contribution to economic development.
  *Journal of Development Economics* 157.
- Bondarenko, M. et al. (2025). WorldPop R2025A, constrained, v1. doi:10.5258/SOTON/WP00839.
- Cao, X. et al. (2019). A simple self-adjusting model for correcting the blooming effects in DMSP-OLS
  nighttime light images. *Remote Sensing of Environment* 224, 401–411.
- Chiovelli, G., Michalopoulos, S., Papaioannou, E. and Regan, T. (2026a). Illuminating the Global South.
  *The Economic Journal*. doi:10.1093/ej/ueaf134.
- Chiovelli, G., Michalopoulos, S., Papaioannou, E. and Regan, T. (2026b). *Harmonized Nighttime Lights,
  1992–2025*. Zenodo. doi:10.5281/zenodo.20558766.
- Elvidge, C. D. et al. (2021). Annual time series of global VIIRS nighttime lights derived from monthly
  averages: 2012 to 2019. *Remote Sensing* 13, 922.
- Gorelick, N. et al. (2017). Google Earth Engine. *Remote Sensing of Environment* 202, 18–27.
- INE (1992, 2001, 2012, 2024). *Censos de Población y Vivienda*. INE (2025). *PIB departamental*.
- Li, X., Zhou, Y., Zhao, M. and Zhao, X. (2020). A harmonized global nighttime light dataset 1992–2018.
  *Scientific Data* 7, 168.
- SDSN Bolivia (2025). *Límites Municipales Bolivia 2025*.
