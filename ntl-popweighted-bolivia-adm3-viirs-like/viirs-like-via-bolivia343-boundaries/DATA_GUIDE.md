# Bolivia's 343 municipalities at night, 1992–2024: data guide

**Data set:** population-weighted nighttime lights for Bolivia's 343 municipalities / TIOCs, an annual
panel for 1992–2024.
**Version:** 3.1 (2026-12-03), a documentation release: the values are those of 3.0 (2026-12-02),
which changed values. [`CHANGELOG.md`](CHANGELOG.md) lists every change, and the v2.1 files are in the
data package's `archive/v2.1/`.
**Author:** Carlos Mendez (Nagoya University). **License:** CC BY 4.0.

This guide is the analyst's reference: what every variable is, how it was built, and what it can and
cannot tell you. Companion documents:
- [`METHODS.md`](METHODS.md): the data-and-methods text, written to be adapted into a paper;
- [`QUALITY.md`](QUALITY.md): the quality statement, fitness for use, and the limitations register;
- [`CLAIMS.md`](CLAIMS.md): every number in this guide and in METHODS, recomputed from the files;
- [`REPLICATION.md`](REPLICATION.md): how to reproduce every file, with software versions and
  provenance;
- [`DECISIONS.md`](DECISIONS.md): the design decisions, and why;
- [`references.bib`](references.bib): every source cited;
- [`AUDIT.md`](../AUDIT.md): the construction audit behind v2.0, the documentation audit of v2.1, and the
  pre-registered v3.0 audit (§6);
- [`AGENTS.md`](../AGENTS.md): orientation for AI agents and reviewers who audit or revise the data.

The Earth Engine pipeline and its teaching material are in the pipeline folder (`../README.md`).

---

## 1. At a glance

| | |
|---|---|
| **Units** | 343 municipalities / TIOCs, the INE *Censo de Población y Vivienda 2024* list: 335 municipalities, 5 indigenous autonomies, 3 TIOCs (§7) |
| **Period** | 1992–2024, annual (33 years) |
| **Rows** | 343 × 33 = **11,319**, strongly balanced: every unit in every year |
| **Unit keys** | `geo_id` (SDSN 2025 key, the merge key to the boundary files); `ine_mun_id` (official INE 2024 code, 6-digit text); `mun_id` (the same INE code as a number: the Stata panel id) |
| **Light source** | Cheng et al. (2026), annual VIIRS-like composites, release v2, 15″ grid (≈ 461 m × 427–457 m here), nW cm⁻² sr⁻¹. **Lit = radiance above 0.4 nW** (v3.0) |
| **Population** | WorldPop R2025A 2024 as the **fixed weight**, on its own 93 m grid; INE census population interpolated to every year; WorldPop R2025A of each year 2015–2024 |
| **Boundaries** | SDSN Bolivia (2025), *Límites Municipales Bolivia 2025* |
| **Two eras** | **1992–2011 reconstructed** from DMSP-OLS by a deep-learning model; **2012–2024 VIIRS**. **1992 and 2012 are April–December means.** Never difference across 2011 → 2012 (§9.1); mind the January 2017 step (§9.9) |
| **Benchmarks** | INE census population, household electricity (1992, 2001, 2012, 2024) and a household asset index (2001, 2012, 2024) on the 343 units; SDSN Bolivia's *Atlas ODS 2026*; INE department GDP 1988–2024. Validation: `../bolivia343_validation.ipynb` |

---

## 2. How to cite, and the license

**Cite the panel as:**

> Mendez, C. (2026). *Population-weighted nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 3.1]. Nagoya University.

**Cite the sources it is built from** (full entries in `references.bib`):
- **Lights.** Cheng et al. (2026), *Earth System Science Data* 18(5), 3449–3479,
  <https://doi.org/10.5194/essd-18-3449-2026>. Data: <https://doi.org/10.25442/hku.31321315.v2>.
- **Population.** Bondarenko et al. (2025), WorldPop R2025A, 100 m constrained, v1,
  <https://doi.org/10.5258/SOTON/WP00839>.
- **Census and GDP.** INE Bolivia, *Censo Nacional de Población y Vivienda* 1992, 2001, 2012 and
  *Censo de Población y Vivienda 2024*; INE, *Producto Interno Bruto Departamental* (base 1990).
- **Boundaries.** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*.
- **Benchmarks.** Andersen and Argandoña (2026), *Atlas de los ODS en Bolivia 2026*, SDSN Bolivia.
- **Processing.** Google Earth Engine (Gorelick et al., 2017).
- **The audit's DMSP-like reference.** Chiovelli et al. (2026), *The Economic Journal*,
  <https://doi.org/10.1093/ej/ueaf134>. Data: <https://doi.org/10.5281/zenodo.20558766> (the
  `bloomtopcode_fix` series, `dmsp_like_econ`). It enters the audit's diagnostics and tests only, no
  delivered variable.

**License.** The panel is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):
reuse freely, with attribution. Users must also respect the terms of the sources, read on 2026-12-02
(`QUALITY.md` L17):
- the Cheng et al. annual composites are CC BY 4.0 on their HKU Data Hub record;
- WorldPop distributes its data under CC BY 4.0;
- the SDSN boundaries and the Atlas are CC BY 4.0 per the data license of SDSN's geo4bolivia
  observatory. SDSN's own page asks for a citation of the boundaries;
- INE data are public; cite INE;
- Chiovelli et al.'s harmonized series (the audit's DMSP-like reference) is CC BY 4.0 on its Zenodo
  record (read 2026-12-03).

---

## 3. Files

In the build pipeline all of these are in `viirs-like-via-bolivia343-boundaries/`. In the data package
the data files are in `data/`, and the documentation files and `SHA256SUMS` are at the package root:

| file | what it is |
|---|---|
| **`ntl_popw_bolivia343_annual_panel.dta`** | **The analysis panel.** 11,319 × 60, `.dta` format 118, which opens in Stata 14 and later. `xtset mun_id year`, labelled, annotated, signed (`datasignature`) |
| **`ntl_popw_bolivia343_annual_panel_full.csv`** | **The same 60 variables as CSV**, for R / Python. Value labels are written as codes |
| `ntl_popw_bolivia343_annual_panel_codebook.pdf` / `.log` | The codebook: `describe`, every note and characteristic, `codebook`, `xtdescribe`, `xtsum` |
| `ntl_popw_bolivia343_annual_panel_variables.csv` | **Machine-readable variable dictionary**, one row per variable: type, format, label, value label, units, source, formula, CSV name, ε, notes. Written from the saved `.dta` |
| `DATA_GUIDE.md`, `METHODS.md`, `QUALITY.md`, `CLAIMS.md`, `REPLICATION.md`, `DECISIONS.md`, `references.bib`, `CHANGELOG.md` | Documentation |
| `SHA256SUMS` | SHA-256 of every file (`shasum -a 256 -c SHA256SUMS`) |
| `ntl_popw_bolivia343_annual_panel.csv` | The panel as delivered by Earth Engine (22 columns, original names) |
| `pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year, 2015–2024, as delivered by Earth Engine: `Population` (native 93 m sum), `PopPixels` |
| `bolivia343_light_diagnostics.csv` | Unit × year diagnostics of the light (v3.0): the non-residential and fire shares, GAIA impervious surface, the monthly precision. Built by `../tools/build_light_diagnostics.py` from the audit's Earth Engine tables |
| `bolivia343_population_annual_census.csv` | Census population by unit and year, 1992–2024 (interpolated, §6.3) |
| `bolivia343_census_benchmarks.csv` | Unit × census year: population, households, households with electricity, on the 343 units |
| `bolivia343_census_assets.csv` | Unit × census year (2001, 2012, 2024): household assets and housing conditions, and the asset index (v3.0) |
| `bolivia343_sdsn_atlas_benchmarks.csv` | Unit × Atlas indicator × year: 68 SDSN *Atlas ODS 2026* indicators (67 benchmarks and the composite IDS), each with its classification, expected sign and reference years (v3.0) |
| `bolivia_dept_gdp_ine.csv` | Department × year real GDP, 1988–2024: total, basic prices, extractive, non-extractive |
| `bolivia343_seam_bridge_tests.json` | The seam-bridge tests and their verdict (v3.0; no bridge passed) |
| `bolivia343_anomalies.csv` | One row per anomaly flag and window (4,075 rows; 3,408 distinct flags), from the space-time notebook |
| `ntl_popw_bolivia343_annual_boundaries.geojson` | The 343 polygons (UTF-8): `geo_id`, `ine_mun_id`, names, `unit_type`, `Population`, both areas |
| `ntl_popw_bolivia343_annual_boundaries.shp/.shx/.dbf/.prj/.cpg` | The same as a Shapefile. **Its `.dbf` is Latin-1** although the `.cpg` says UTF-8 |

Built by, in the pipeline folder (`../`):
- `ntl-popweighted-bolivia-adm3-viirs-like.js` (Earth Engine): the panel CSV, the WorldPop series and the
  boundary files;
- `build_bolivia343_benchmarks.py`: the census, asset, Atlas and GDP files, from the sources'
  own tables (`../inputs/`);
- `tools/build_light_diagnostics.py`: the light diagnostics;
- `build_bolivia343_panel_dta.do`: the `.dta`, its CSV twin and the codebook;
- `check_bolivia343_panel_dta.py`: an independent 78-point cross-check;
- `tools/build_seam_bridge.py`: the seam-bridge tests;
- `verify_bolivia343_claims.py`: the claims register (`CLAIMS.md`);
- `bolivia343_space_time_anomalies.ipynb` (anomaly table) and `bolivia343_validation.ipynb` (credibility);
  the data package ships both as HTML in `docs/`.

---

## 4. Quick start

Run from the folder that holds the data files (`data/` in the data package).

```stata
use "ntl_popw_bolivia343_annual_panel.dta", clear
xtdescribe                       // xtset mun_id year: 343 x 33, strongly balanced
notes                            // how every variable was built
notes ntl_mean_lit               // ... or one variable
char list ntl_pw_mean[]          // its CSV name, units, source, formula

* Growth on the full VIIRS years, pure logs: one common trend and a step for the January 2017
* input change (viirs_phase), within units (unit fixed effects)
xtreg lnp_ntl_sum c.year i.viirs_phase if era == 2 & partial_year == 0, fe vce(cluster mun_id)

* Light per person with a population that changes every year (census-based)
xtline ntl_pc_census if dept_code == 9, overlay legend(off)    // Pando
```

`mun_id` displays with its leading zero (`%06.0f`). `year` carries Stata's yearly format `%ty`, so
`pandas.read_stata` turns it into a date unless you pass `convert_dates=False`.

**Python or R from the CSVs.**
- Read `geo_id` and `ine_mun_id` as **text**. A numeric read silently drops `ine_mun_id`'s leading
  zero.
- In pandas, add `float_precision='round_trip'` to reproduce the values exactly: the default fast
  parser is off by up to 1e-13 (relative).

---

## 5. The sources

### 5.1 Lights: Cheng et al. (2026), annual VIIRS-like composites v2

The authors build a 1992–2024 global monthly series at 15 arc-seconds (≈ 500 m) and its annual
composites. This panel uses the **annual** composites, release v2, uploaded unchanged to Earth Engine
as `projects/ee-carlosmendez777/assets/viirs_like_annual` (band `b1`, 32-bit float, radiance in
nW cm⁻² sr⁻¹; one grid for all 33 years, verified).

**1992–2011: reconstructed, not observed.**
- The input is EOG's monthly DMSP-OLS composites (DN 0–63, ≈ 1 km) from **April 1992**, gap-filled and
  calibrated to the stepwise-calibrated annual DMSP series (Li & Zhou, 2017).
- A super-resolution network, *NightNet*, maps each month to a VIIRS-like image. It was trained on
  2013, the year the sensors overlap fully. Its inputs also include Landsat surface reflectance and
  the GAIA impervious-surface fraction. **Part of the reconstructed spatial detail therefore comes from
  land cover, not from light.**
- The monthly reconstructions are corrected over time against EOG VIIRS months of 2012–2013. Each year
  is the mean of its months. **1992 averages April–December only.**

**2012–2024: VIIRS.**
- These are EOG's monthly VIIRS day/night-band composites, with anomalously large values capped at a
  global threshold. The high-latitude gap-filling applies only poleward of 33°, so never here.
- Each year is the mean of its months. **VIIRS monthly data begin in April 2012, so 2012 averages
  April–December only.**
- The paper does not describe removing fires or gas flares from the monthly composites. v3.0 measured
  both: night fires are not material, but gas flares and other non-residential light are (§9.10).

**Validation reported by the authors.**

| comparison | pixel scale | city scale |
|---|---|---|
| monthly reconstruction vs EOG VIIRS, 2012 overlap | mean R² 0.65, RMSE 14.27 | mean R² 0.96 |
| 2012 annual vs EOG annual | R² 0.72 | R² 0.98 |

- Against radiance-calibrated DMSP in six years between 1996 and 2010, the city-level R² is
  0.94–0.96.
- Pixel-level R² is somewhat lower in South America than elsewhere (about 0.60–0.76 across continents).
- The authors report "no evident abrupt shifts" in global totals across the sensor change.

**Limitations reported by the authors:**
- land only;
- residual uncertainty at very high latitudes;
- underestimated bright cores;
- no explicit modelling of viewing geometry or stray light.

In the journal's public review, Referee #1 judged the 1992–2011 values speculative. The editor accepted
the revised paper.

### 5.2 Population: three series, never spliced

| series | variable | what it is | use it for |
|---|---|---|---|
| WorldPop R2025A **2024**, fixed | `pop_2024` | the weight raster summed over the unit on its own 93 m grid | the denominator of `ntl_pw_mean`; nothing else (§9.4) |
| INE **census**, every year | `pop_census` | counts of 1992, 2001, 2012, 2024 on the 343 units, interpolated to 1 July | per-person measures and their growth |
| WorldPop R2025A **of each year**, 2015–2024 | `pop_wp` | the same raster family, year by year, on the same grid | the weights of `ntl_pw_mean_tv`; comparison with the weight |

R2025A places people only where buildings were detected, scales them to a UN-based national total, and
is an "alpha" release (WorldPop may revise it). Its 2024 total on the 343 units is **12,326,589, 8.5 %
above the 2024 census** (11,365,333). Department totals differ from the census by −46 % to +48 % (§9.4).

### 5.3 Boundaries: SDSN Bolivia 2025

These are the 343 units of the INE 2024 census list, cleaned and checked before upload (valid
geometry, 0 m² overlap). **Lakes and salt flats belong to no unit** (Salar de Uyuni, Poopó, Uru Uru,
the Titicaca and Coipasa notches), so every area is a *land* area. **Names are not keys**: eight names are shared by 17 units in different departments (San Pedro by three).

### 5.4 Census, Atlas and GDP benchmarks

**Census.** INE's REDATAM bases provide the counts:
- 2001 and 2012 come from INE's own re-tabulations on the 343 units;
- 1992 from INE's 339-unit base, shared out to today's units with 2001 shares;
- 2024 is native.

`bolivia343_census_benchmarks.csv` also carries household electricity, harmonised across four
differently worded questions to "the dwelling has electricity from any source". `METHODS.md` §2.4
has the details, including seven municipal codes that INE renumbered.

**Household assets (v3.0).** `bolivia343_census_assets.csv` holds, for 2001, 2012 and 2024, the share of
households with each asset and housing condition, and an **asset index**: the first principal
component of 13 items asked alike in all three censuses, with weights pooled over them so the index is
comparable across censuses. Electricity access is not among the items; `asset_index_noelec` also drops
the television (`METHODS.md` §2.4).

**SDSN *Atlas ODS 2026* (v3.0).** `bolivia343_sdsn_atlas_benchmarks.csv` holds 68 of the Atlas's
indicators for the 343 units at its two points (stored as 2012 and 2024), one row per unit, indicator
and point (46,648 rows; 346 values missing in the source):
- **67 benchmarks:** every indicator that measures the municipality itself, 38 from the 2012 and 2024
  censuses (`kind = census`) and 29 from administrative records (`administrative`), among them
  residential electricity metering (kWh per person, meters with zero use, energy poverty);
- **the composite IDS** (`index_sdg`, `kind = composite`). It combines all 81 Atlas indicators,
  including 7 satellite-based ones, so it is not independent of satellite data: the validation reports
  it beside the 67, not among them.

The 14 indicators left out (satellite-based, modelled, or of undocumented method) are listed with
their reasons in `../inputs/sdsn_atlas/README.md`. Columns: `indicator`, `title`, `sdg`, `kind`,
`family`, `expected_sign` (+1 better conditions, −1 deprivation, 0 no prior; fixed before testing),
`source`, `atlas_year`, `value`, and the reference years the value describes: `ref_period` as the Atlas
words it, `ref_start`, `ref_end`, and `ref_year` (the single year, or the midpoint of an average; the
metering values describe 2016 and 2024). Join on `geo_id`, never on the Atlas's own municipal code,
which is pre-2024 for seven units.

**GDP.** INE's department accounts at constant 1990 prices, with each department's activity breakdown.
2017–2024 are preliminary.

---

## 6. How the panel was built

### 6.1 Earth Engine (`ntl-popweighted-bolivia-adm3-viirs-like.js`, v3.0, exported 2026-12-02)

1. **Two grids.** The light raster's own 15″ grid for the whole-pixel counts, and WorldPop's 3″ grid
   (~93 m; 5 × 5 cells per light pixel) for everything that involves population or a sum. Every
   reduction is pinned to the grid's projection with no metre scale.
2. **Light on the 93 m sub-grid** (v3.0). Each light pixel is split into its 25 cells, and a unit takes
   the cells it covers, coverage-weighted at its boundary. A border pixel's light therefore goes to
   the side where its cells lie.
3. **Population on its own grid** (v3.0). WorldPop is summed where it is; each cell reads the radiance
   of the light pixel that holds it. Zero outside the raster and over water.
4. **One zonal reduction per year.** Every **sum** weights a boundary cell by the share of it inside
   the polygon. Every whole-pixel **count** counts a light pixel fully. Summing a constant 1 under each
   mask gives the **coverage-weighted counts** that match the sums.
5. **Lit = radiance above 0.4 nW** (v3.0) for the lit counts, the lit share and the lit mean. Totals
   and the weighted mean keep all positive light.
6. **Delivered columns** (CSV names in brackets):
   - `ntl_sum` [`Sum_NTL`] = Σ coverage × radiance over pixels with radiance > 0;
   - `ntl_sum_area` [`SumArea_NTL`] = Σ coverage × radiance × area (km²) over the same pixels;
   - `ntl_sum_lit` [`SumLit_NTL`] = Σ coverage × radiance over pixels above 0.4 nW (v3.0);
   - `n_px_lit` [`N_Lit`], `n_px_valid` [`N_Valid`] = whole-pixel counts of lit and observed light
     pixels;
   - `n_px_lit_w` [`N_LitW`], `n_px_valid_w` [`N_ValidW`] = coverage-weighted counts of the same;
   - `ntl_mean_lit` [`Mean_NTL`] = `ntl_sum_lit / n_px_lit_w`, blank when no pixel is lit (v3.0);
   - `ntl_pw_mean` [`PWMean_NTL`] = Σ(pop × max(radiance, 0)) / Σ pop over all populated cells, with
     the 2024 weight;
   - `ntl_pw_mean_tv` [`PWMeanTV_NTL`] = the same with each year's own weight, 2015–2024 (v3.0);
   - `pw_obs_share` [`PWObsShare`], `pop_2024` [`Population`], `area_geod_km2` [`Area_km2`],
     `area_ea_km2` [`AreaEA_km2`].

   The v3.0 re-export reproduces every v2.1 column it did not change: exactly, and `PWObsShare` to its last
   binary digit (4.4 × 10⁻¹⁶; CHANGELOG 3.0).
7. **The WorldPop series.** The same sum for each year 2015–2024. Its 2024 row equals `pop_2024`
   exactly.
8. **The boundary files.** The 343 polygons with their attributes, including `unit_type` with Uru
   Chipaya corrected from INE's list.

### 6.2 Benchmarks (`build_bolivia343_benchmarks.py`)

The script reads INE's tables and the Atlas, maps them to the 343 units, interpolates census
population, builds the asset index, and parses the department GDP tables. It asserts every national
total against INE's, the Atlas's 343 keys and names, and the asset index's congruence across censuses.

### 6.3 Census population in every year

Population is interpolated geometrically between census dates (3 Jun 1992, 5 Sep 2001, 21 Nov 2012,
23 Mar 2024) and evaluated at 1 July, with t, c₀ and c₁ counted in days:

P(t) = P(c₀) · (P(c₁)/P(c₀))^((t − c₀)/(c₁ − c₀))

1 July 2024 lies 100 days after the last census and is extrapolated at the 2012–2024 rate
(`pop_census_method = 2`).

### 6.4 The Stata build (`build_bolivia343_panel_dta.do`)

The build:
- renames the columns and adds identifiers, era flags, populations, derived measures, the light
  diagnostics and anomaly counts;
- writes labels, notes and characteristics;
- asserts every structural fact along the way.

`check_bolivia343_panel_dta.py` then re-derives every column independently: 78 of 78 checks pass.

---

## 7. Variable dictionary

A **pixel** is one 15″ light cell: about 461 m north–south and 457 m (north) to 427 m (south) east–west
here, so 0.211 km² in the north and 0.197 km² in the south. Light is summed on WorldPop's 93 m cells,
25 to a pixel, so the counts below are in **pixel-equivalents**. nW/cm²/sr means nW cm⁻² sr⁻¹; **lit**
means radiance above 0.4 nW/cm²/sr (v3.0). "Missing" means Stata system missing (`.`). The 60 variables,
in panel order:

### Identifiers

| variable | type | content | from |
|---|---|---|---|
| `mun_id` | long | **Panel id**: the INE 2024 code as a number; displays with its leading zero (`%06.0f`) | `real(ine_mun_id)` |
| `geo_id` | str11 | SDSN 2025 key `BO-dd-pp-mm`, **the merge key to the boundary files**. Its department digits follow SDSN order, not INE order | EE |
| `ine_mun_id` | str6 | Official INE 2024 code, IDEP(2) + IPROV(2) + IMUN(2), text with its leading zero | EE |
| `mun_name`, `mun_name_ascii` | str | Official name, with accents / ASCII | EE |
| `dept`, `dept_code` | str, byte | Department; INE code 1 Chuquisaca … 9 Pando (labelled) | EE / first 2 digits of `ine_mun_id` |
| `unit_type`, `unit_type_code` | str, byte | 1 Municipality (335), 2 Indigenous autonomy on a municipality (5), 3 TIOC (3). Typed from labels in the unit names, and corrected once from INE's list: Uru Chipaya (`040903`), whose name carries no label, is an autonomy (v3.0) | EE |

### Time, era and partial years

| variable | content |
|---|---|
| `year` | Year of the annual composite, 1992–2024 (`%ty`) |
| `era` | 1 = reconstructed 1992–2011; 2 = VIIRS 2012–2024 |
| `viirs_phase` | 0 = 1992–2011; 1 = 2012–2016; 2 = 2017–2024, around the January 2017 step (§9.9; v3.0) |
| `partial_year` | 1 in **1992 and 2012**: April–December means |
| `viirs_partial_yr` | 1 in 2012 only |

### Light measures

| variable | units | definition | missing |
|---|---|---|---|
| `ntl_pw_mean` | nW/cm²/sr | **Population-weighted mean radiance**: Σ(pop × radiance) / Σ pop over all populated 93 m cells, dark ones as 0, 2024 weights | never |
| `ntl_pw_mean_tv` | nW/cm²/sr | The same, with **each year's own** WorldPop weight (v3.0). Equal to `ntl_pw_mean` in 2024 | before 2015 |
| `ntl_sum` | nW/cm²/sr × pixels | **Total light**: Σ coverage × radiance over pixels with radiance > 0. Extensive | never (0 if dark: 388 unit-years) |
| `ntl_sum_area` | nW/cm²/sr × km² | **Total light, area-weighted**: the same with each cell's area. Removes a 6.6 % north–south tilt in levels; identical growth | never |
| `ntl_sum_lit` | nW/cm²/sr × pixels | **Light above the lit threshold**: the same sum over pixels above 0.4 nW (v3.0). Free of the rising detection floor | never |
| `ntl_sum_res` | nW/cm²/sr × pixels | **Residential light** = `ntl_sum × (1 − nonres_share)`: the light on pixels where GHS-POP places residents (v3.0) | 2 unit-years (§9.10) |
| `ntl_mean_lit` | nW/cm²/sr | **Mean radiance of lit land** = `ntl_sum_lit / n_px_lit_w`, above 0.4 nW wherever defined (v3.0; v2.x: `ntl_sum / n_px_lit_w` with lit = > 0) | 2,394 unit-years with `n_px_lit = 0` |

### Pixel counts and coverage

| variable | definition |
|---|---|
| `n_px_lit` | Lit pixels (> 0.4 nW), **whole-pixel** count on the light grid: a pixel counts once even if a sliver of it is inside |
| `n_px_valid` | Pixels with a valid observation, whole-pixel count. Minimum 89 |
| `n_px_lit_w` | Lit pixels, **coverage-weighted** pixel-equivalents inside the unit, on the 93 m sub-grid. × pixel area ≈ lit land area. It can exceed `n_px_lit` by at most 0.08 |
| `n_px_valid_w` | Observed pixels, coverage-weighted. `n_px_valid` exceeds it by 0.5–44 % (median 4.6 %) |
| `pw_obs_share` | Share of the unit's population on observed pixels: 1 everywhere |

### Population and areas

| variable | definition |
|---|---|
| `pop_2024` | WorldPop R2025A 2024 summed on its own 93 m grid, constant within a unit. National 12,326,588.92. The weight of `ntl_pw_mean` |
| `pop_census` | Census-based population of the year (§6.3). National, 1 July: 6.43 M (1992), 8.23 M (2001), 9.99 M (2012), 11.40 M (2024) |
| `pop_census_method` | 1 interpolated; 2 extrapolated (2024 only) |
| `pop_wp` | WorldPop R2025A of the year, same grid, 2015–2024 (missing before). Equals `pop_2024` in 2024. (v2.x's `pop_wp_native` is gone: `pop_wp` is that native sum now) |
| `area_ea_km2` | Land area, equal-area (source). **Use for densities** |
| `area_geod_km2` | Earth Engine geodesic area, 0.25–0.41 % above `area_ea_km2`. Never mix the two |

### Derived measures

| variable | definition |
|---|---|
| `lit_share` | `n_px_lit_w / n_px_valid_w`: share of the unit's land that is lit, above 0.4 nW (v3.0) |
| `ntl_pc` | `ntl_sum / pop_2024`: light per person, **fixed** 2024 population (its time path is `ntl_sum`'s) |
| `ntl_pc_census` | `ntl_sum / pop_census`: light per person, census population of the year. **Preferred** per-person measure (§9.4) |
| `ntl_pc_wp` | `ntl_sum / pop_wp`, 2015–2024 |

### Light diagnostics (v3.0; `bolivia343_light_diagnostics.csv`)

| variable | definition | missing |
|---|---|---|
| `nonres_share` | Share of the unit's light (light grid) on pixels where GHS-POP R2023A places fewer than 0.5 residents: gas fields and flares, mines, industry, transport, and glow on empty land (§9.10) | where the unit has no light on the light grid |
| `fire_excess_share` | Share of the unit's light (light grid) that is night-fire excess (VIIRS night fire detections, 2012–2024) | before 2012; where the unit has no light on the light grid (83 VIIRS-era unit-years) |
| `gaia_imperv_px` | GAIA impervious surface, in pixel-equivalents of GAIA's ~30 m grid, 1992–2018: the reconstruction's own land-cover input | after 2018 |
| `month_n` | Monthly composites behind the annual value: 12, and 9 in 1992 and 2012 | never |
| `month_rse` | 2012–2024: precision of the annual value, SD / (√`month_n` × mean) of the unit's monthly light totals; an upper bound, because seasonality counts as noise. Median 0.053 | before 2012, because many reconstructed months are gap-filled copies (90 unit-years have twelve identical months); where the unit has no light (the same 83 unit-years as `fire_excess_share`) |
| `flag_light_pc10` | 1 where light per census person exceeds ten times the national level of the year: 52 unit-years in 10 units, gas fields above all | never |

### Logarithms

| variable | definition |
|---|---|
| `ln_ntl_pw_mean`, `ln_ntl_pc`, `ln_ntl_mean_lit`, `ln_lit_share` | ln(x + ε), ε = 0.1 × the median positive value over the panel (0.0505, 0.00055, 0.119, 0.00077; `char [epsilon]`). **Built for the anomaly detectors; do not use for growth** (§9.6) |
| `lnp_ntl_sum`, `lnp_ntl_pw_mean`, `lnp_ntl_pc`, `lnp_ntl_pc_census`, `lnp_ntl_pc_wp`, `lnp_ntl_mean_lit`, `lnp_lit_share` | **Pure logs** ln(x), missing where x = 0 (388 unit-years for `ntl_sum`; 696 for `ntl_pw_mean`). **Use these for growth rates and convergence** |

### Anomaly flags (see §10)

| variable | definition |
|---|---|
| `anom_n` | Anomaly flags at this unit-year (distinct measure × kind) |
| `anom_n_cand` | … not explained by any context tag |
| `anom_n_spike`, `anom_n_break`, `anom_n_spatial` | … by family |
| `anom_corrob` | Largest number of the 4 measures flagging this unit within ±1 year (0 = none) |
| `anom_shortlist` | 1 for the **35 units** with a VIIRS-era candidate that 3+ measures corroborate |

---

## 8. Panel structure and analysis windows

- `xtset mun_id year, yearly`: strongly balanced, 343 × 33.
- **Recommended windows:**

  | window | Stata | use |
  |---|---|---|
  | 2013–2024 | `era == 2 & partial_year == 0` | the cleanest: full VIIRS years |
  | 2017–2024 | `viirs_phase == 2` | after the January 2017 step, for dim units (§9.9) |
  | 2012–2024 | `era == 2` | the VIIRS era, when the April–December 2012 mean is acceptable |
  | 1993–2011 | `era == 1 & partial_year == 0` | only within itself; noisier, and 1992 is low (§9.2, §9.5) |

- **Never** compare a level, or measure a growth rate, across 2011 → 2012, **in any measure** (§9.1).
  In a pooled panel, give each unit era-specific effects (or restrict the sample); a two-way fixed
  effects model does not absorb the seam.
- **Estimate growth as a fitted trend, not as a two-year difference** (§9.5), and control for
  `viirs_phase` in VIIRS-era work.

---

## 9. Caveats: read before you regress

### 9.1 The 2011 → 2012 seam is a source change, and it is not uniform

Nationally, 2011 → 2012, with lit = above 0.4 nW:

| | Δln | relative |
|---|---|---|
| lit share | −0.140 | −13 % |
| mean lit radiance | +0.226 | ×1.25 |
| **total light** | **+0.052** | **+5 %** |
| population-weighted radiance | +0.237 | +27 % |

The national total barely moves (consistent with the paper's "no abrupt shift"). Counting every
positive pixel as lit, as v2.x did, the lit share halved and the lit mean doubled; most of that was
the reconstruction's faint light below 0.4 nW. But **unit by unit the break depends on how dim the unit
was**. By quintile of 2011 `ntl_pw_mean`, median Δln into 2012 (pure logs):

| | Q1 dimmest | Q2 | Q3 | Q4 | Q5 brightest | typical year |
|---|---|---|---|---|---|---|
| `ntl_sum` | **+1.16** | +0.29 | −0.18 | −0.27 | −0.11 | 0.05–0.08 |
| `ntl_pc_census` | **+1.15** | +0.29 | −0.22 | −0.28 | −0.13 | 0.03–0.07 |
| `ntl_pw_mean` | **+5.36** | +1.56 | +0.62 | +0.25 | +0.23 | 0.04–0.05 |
| `lit_share` | +0.97 | +0.19 | −0.27 | −0.49 | −0.17 | 0.05–0.13 |
| `ntl_mean_lit` | −0.06 | +0.46 | +0.33 | +0.27 | +0.16 | −0.01 to 0.01 |
| units behind the medians, of 68–69 | 48 (`ntl_sum`, `ntl_pc_census`); 36 (`ntl_pw_mean`); **6** (`lit_share`, `ntl_mean_lit`) | 66; 65; 44 | 66–67 | 68 | 69 | |

A pure log needs the measure to be positive in both years, so the dimmest fifth's medians stand on
fewer units, and for the lit share and the lit mean on only 6 of 69. On `ln_ntl_pw_mean` (ln(x + ε)),
which keeps all 69, the dimmest fifth rises 0.94 (×2.6) [SEAM-10].

So **no measure bridges the seam for a cross-section**, and no bridge survives its tests: none can
reach the dimmest fifth, where the DMSP reference is zero (`bolivia343_seam_bridge_tests.json`;
`METHODS.md` §5.3). A growth or β-convergence regression that spans 2011 → 2012 manufactures
convergence.

### 9.2 1992 and 2012 are nine-month years — and 1992 is low

Over Bolivia, an April–December mean runs **1–6 % above** the full-year mean of the same year
(measured: 2011 +5.1 %, 2013 +6.0 %, 2020 +1.1 %), so growth measured *from* 2012 is slightly
understated. **1992 behaves differently** (AUDIT.md §6.3, R3): the median unit's total light rises
0.21 log points into 1993, against 0.04 in a typical reconstructed year. Growth measured from 1992 is
therefore *overstated*; start reconstructed-era growth in 1993. 2012 is also a one-year reversal in
129 unit-measures of the anomaly notebook (17 of them `lit_share` dips).

### 9.3 The weight is fixed at 2024

`ntl_pw_mean` is a fixed-weight (Laspeyres-type) index: light at the places where the **2024**
population lives. It cannot see migration, and in 1992 it weights by where people will live thirty
years later.
- For 2015–2024, `ntl_pw_mean_tv` uses each year's own weight. The two differ by −3.1 % to +0.3 % (5th
  to 95th percentile of unit-years, 2015–2023). The year of the fixed weight barely moves any trend:
  none of 328 moves by more than one SE under a 2015 or 2020 weight (A6-07).
- The weight's *method* matters more: an unconstrained WorldPop raster changes big-city
  `ntl_pw_mean` by 23–64 % (`../README.md` §5.6).
- WorldPop R2025A lists night lights among its covariates. A GHS-POP weight, which does not, ranks
  units almost identically (Spearman 0.98–0.99) and gives a weighted mean a median 28–40 % *higher*,
  so there is no sign that the covariate inflates it. GHS-POP differs from WorldPop in more than that
  covariate, so this bounds the problem rather than isolating it. Compare `ntl_pw_mean` across units
  and over time, not as an absolute level.

### 9.4 WorldPop and the census disagree, unit by unit

Measured on the 2024 census:
- **National:** WorldPop is +8.5 %.
- **Per unit:** the WorldPop / census ratio is 0.52–1.89 across the central 90 % of units.
- **By department:**

  | department | WorldPop vs census |
  |---|---|
  | Pando | −46 % |
  | Oruro | −31 % |
  | Beni | +25 % |
  | Potosí | +48 % |

- **Growth:** WorldPop's 2015 → 2024 change correlates only 0.18 with the census-based change.

**Consequence:**
- `ntl_pc` and `ntl_pc_wp` per-person **levels** are unreliable unit by unit; use `ntl_pc_census`.
  Net of urbanization it ranks the Atlas's poverty measures and the asset index (partial r −0.49 to
  −0.41 and 0.44–0.51; validation §E).
- `ntl_pw_mean` is far less exposed, because a ratio within a unit cancels an error in the unit's
  total. Only WorldPop's pattern of settlements within each municipality matters (§9.3).

### 9.5 Noise: unit-level growth is a trend, not a difference

The year-to-year noise around a unit's trend (residual SD of ln `ntl_sum`):

| window | smallest fifth of units by lit area | largest fifth |
|---|---|---|
| 2013–2024 | 0.27 | 0.10 |
| 1992–2011 | 0.41 | 0.26 |

These are computed on the units lit in every year of the window (328 of 343 over 2013–2024, 307 over
1992–2011). The excluded units are the darkest, so the small-unit figures are lower bounds. A two-year
difference is distinguishable from noise only above about 0.8 log points for small units, and 0.3 for
large ones.

Fitted trends are precise: Prais–Winsten trends over 2013–2024 (pooled AR(1)) are significant for 89 %
of those 328 units. But 97 % of them are positive. A common upward drift, from the January 2017 step
(§9.9) and from changes in lighting technology, makes trends significant without making them
informative. Their validity rests on the benchmark tests (validation §B: partial r ≈ 0.2 with the
changes in assets and unmet basic needs; with province-clustered errors and Holm, one or two pairs are
significant, and which ones depends on endpoints or fitted trends; validation §C: the Atlas's changes,
median r 0.10). Fit trends or use multi-year averages, and control for `viirs_phase`.

### 9.6 Logs: use pure logs for growth

The `ln_*` variables add a pooled ε that is sized for the VIIRS era. 40 % of 1992–2011 `ntl_pw_mean`
values sit below it, where the transform flattens growth. Over 1993→2011 (full years), on the same 301
units positive in both years:

| `ntl_pw_mean` | ln(x + ε) | pure log |
|---|---|---|
| median growth per year | 0.038 | 0.060 |
| β-convergence slope | +0.001 (none) | −0.013 (convergence) |

Use the `lnp_*` variables, and state the sample: pure logs drop zero-light unit-years, which cluster
in the 1990s.

### 9.7 Border pixels and small units

- `ntl_mean_lit` and `lit_share` are coverage-consistent: numerator and denominator weight border
  pixels alike. v1.0's mean was biased low: by 4 % at the median, and by more than 20 % in 6 % of lit
  unit-years (fixed in v2.0).
- Light is summed on WorldPop's 93 m cells (v3.0), so a border pixel's light goes to the side where its
  cells lie, instead of being split by Earth Engine's coverage weights on the light grid.
- **Unit totals add up.** Each unit's coverage-weighted pixel count, times the cell area at its
  latitude, matches its own area to within −0.15 % to +0.07 % [PART-01], so neighbours do not double
  count. (v2.x read the 0.3–0.6 % by which unit totals exceed one reduction over the units' union as an
  overlap; it is the union reduction that falls short.)
- In **156 unit-years less than one pixel-equivalent of lit land lies inside the unit**
  (`0 < n_px_lit_w < 1`). There `ntl_mean_lit` is the radiance of a pixel mostly *outside* the unit;
  consider dropping them. One of them (Pasorapa, 1997) has a lit sliver of 0.0055 pixel-equivalents but
  no whole lit pixel, so its `ntl_mean_lit` is blank.
- Light blooms across borders at ~460 m resolution. A small unit's light partly belongs to its
  neighbour (Tito Yupanqui, 12.9 km², touches 89 pixels).

### 9.8 The pixel-area tilt of `ntl_sum`

`ntl_sum` adds pixel *values*. Pixels are 6.6 % larger in the north than in the south (correlation
with latitude 0.99), so for **level** comparisons across latitude prefer `ntl_sum_area`. Ranks barely
change (Spearman 0.99994), and growth is unaffected.

### 9.9 Inside the VIIRS era: a step in January 2017

The dim units' light steps up in January 2017 (AUDIT.md §6.3, R2). Take the dimmest fifth of units by
their 2013–2016 lit mean:
- their median Δln `ntl_sum` is **+0.57 into 2017**, against +0.09 in a typical VIIRS year;
- EOG's own masked annual product steps by +0.70 in the same year, so the step is upstream of this
  panel;
- **the lit measures step in every unit**, because the step lifts dim pixels across the 0.4 nW lit
  threshold. Nationally the lit share rises 41 % into 2017 and the mean lit radiance falls 25 %, as
  newly lit dim pixels enter it. The median unit's lit share rises 0.47 log points and its lit mean
  falls 0.18, against +0.07 and +0.01 in a typical year; the lit mean falls least in the dimmest fifth
  (−0.01) and most in the brightest (−0.25) [STEP-03]. Under v2.1's "any positive radiance" the
  median unit's lit share did not step (+0.04, against +0.05).

**Control for `viirs_phase`** with every light measure, never compare `lit_share` or `ntl_mean_lit`
across 2016 → 2017, or use 2017–2024; the anomaly screen tags 2016–2018 `system-step`.

### 9.10 Part of the light is not residential

Light on pixels where GHS-POP places no residents is **38 %** of national light at its 1994 peak,
**7 %** in 2012 and **14 %** in 2024. It is gas fields and flares, mines, transport and industry, and
glow spilling from towns onto empty neighbouring pixels. Four hydrocarbon-field units hold 26 %, 41 %
and 44 % of national light in 1992, 1993 and 1994. So:
- report national and department aggregates on both `ntl_sum` and `ntl_sum_res` (residential light);
- in per-person work, flag or drop `flag_light_pc10` unit-years (light per census person above ten
  times the national level);
- night fires are **not** material (0.15–0.67 % of national light); `fire_excess_share` marks the
  gas-flaring unit-years where they are.

`nonres_share` is measured on the ~464 m light grid. In 2 unit-years the unit has a positive total on
the 93 m sub-grid but no light on the light grid: there the share, and `ntl_sum_res`, are blank.

### 9.11 What was not tested

- **Whether the non-residential light is activity or glow** (QUALITY L13).
- **Why 1992 is low** (QUALITY L03), and whether the January 2017 step can be bridged (L25).
- **Whether another lit threshold avoids the 2017 step** without reintroducing the floor's drift
  (QUALITY §4).
- **Which border allocation is closer** for the units the 93 m sub-grid moves (QUALITY L08).
- **The reconstructed era against products other than `dmsp_like_econ`** (out of scope, D17).

### 9.12 The reconstructed era is partly land cover — but adds population information

NightNet's inputs include Landsat reflectance and impervious surfaces (§5.1), so regressing 1992–2011
light on urban extent is partly circular. Against the 1992 and 2001 censuses (light of 1993 and 2001),
the reconstruction ranks population better than the DMSP-like reference of Chiovelli et al. (2026)
(ρ 0.60 vs 0.51 in 1993), but
electricity access worse (0.60 vs 0.68). Where DMSP sees no light, it still ranks population (ρ 0.43)
but barely electricity (0.17). GAIA's impervious growth adds nothing to the reference's 1993→2011
change (A6-15). Its 1993→2001 changes track neither census population nor electricity (validation
§D).

---

## 10. The anomaly flags

`../bolivia343_space_time_anomalies.ipynb` screens every unit's series in four measures (on ln(x + ε),
which suits detection). It runs over three windows (1992–2024, 2012–2024, 2013–2024) with three
detectors:
- **spikes and dips:** a one-year reversal of at least 25 %, beyond 5 robust SDs of the era's noise;
- **level shifts and trend changes:** `ruptures` PELT, segments of at least 3 years, penalty
  6·σ²·ln T, kept for a jump of at least 25 % or a slope change of at least 0.08 per year;
- **spatial outliers:** LISA high-low / low-high on the 2024 level and on the VIIRS-era change, or a
  change out of line with the neighbours.

**Context tags** (a flag with none is a **candidate**):

| tag | meaning |
|---|---|
| `seam` | the flag falls in 2011–2013 |
| `system-step` | the flag falls in 2016–2018, within a year of the January 2017 step (v3.0) |
| `dark/zero` | the measure is zero within ±1 year: no light at all (`ntl_pw_mean`, light per person), or no pixel above 0.4 nW (`ntl_mean_lit`, `lit_share`) |
| `low-signal` | median `n_px_lit` < 25 over the window; since v3.0 counts only pixels above 0.4 nW, this tag is stricter than in v2.x |
| `small-unit` | the unit is among the smallest 10 % by area |
| `window-edge` | a break at the first or last admissible year |

**How the panel counts flags.** A flag is one distinct (measure × kind) at a unit-year:
- a flag found in several windows counts **once**;
- it is a candidate if any window left it untagged.

2,052 unit-years carry a flag, and 561 a candidate.

**The shortlist** (`anom_shortlist = 1`): **35 units** with a VIIRS-era candidate that three or more
measures corroborate. La Paz has the most (8). It is led by Mapiri, Reyes, Caracollo, San Pedro de
Quemes, Bolpebra and Sabaya. v2.1's shortlist had 99 units. 40 of those that left now have their
corroborated flags only in 2016–2018 (the `system-step` tag), and 21 are now `low-signal`. 14 lost
their corroboration when the measures changed (the anomaly notebook, §9).

These are statistical leads, not explained events: ground-truth them before treating any as one.

---

## 11. Merging the geometry

The panel carries no geometry; merge on `geo_id` (many-to-one).

**Stata** (tested 2026-12-02, Stata 19), with the Shapefile parts in the working directory (`data/` in
the data package):

```stata
spshape2dta ntl_popw_bolivia343_annual_boundaries, saving(bolivia343) replace
use "ntl_popw_bolivia343_annual_panel.dta", clear
merge m:1 geo_id using bolivia343, keepusing(_ID _CX _CY) assert(match) nogenerate
xtset _ID year
spset, modify coordsys(latlong, kilometers)   // _CX/_CY are lon/lat
spmatrix create contiguity W if year == 2024
```

- Take only `_ID _CX _CY` from the Shapefile: its Latin-1 `.dbf` garbles the names.
- The contiguity matrix has 1 island (Coipasa) and 5.5 neighbours on average.

**Python / R.** Read the GeoJSON (UTF-8) and join on `geo_id`, for example with `engine='pyogrio'` in
geopandas. For a Shapefile, pass `encoding='latin1'`. Use `area_ea_km2` for areas.

**INE tables.** Join 2024 INE tables on `ine_mun_id` as text. Older INE tables (1992/2001/2012 online)
renumber seven units: use `bolivia343_census_benchmarks.csv`, or join them by name.

---

## 12. Summary statistics

All unit-years; medians in brackets.

| variable | 1992–2011 mean [median] | 2012–2024 mean [median] | max |
|---|---|---|---|
| `ntl_pw_mean` | 1.43 [0.15] | 3.98 [0.97] | 83.4 |
| `ntl_sum` | 459 [30] | 1,037 [108] | 67,145 |
| `ntl_sum_area` | 93.5 [6.2] | 211 [22] | 13,680 |
| `ntl_mean_lit` | 1.87 [1.19] | 2.03 [1.19] | 41.8 |
| `lit_share` | 0.031 [0.0013] | 0.069 [0.010] | 1 |
| `ntl_pc_census` | 0.0134 [0.0038] | 0.0190 [0.0112] | 1.72 |

Per unit (2024):

| variable | median | range |
|---|---|---|
| `pop_census` (1 July 2024, extrapolated) | 12,451 | 886 – 1,615,234 |
| `pop_2024` (WorldPop) | 11,937 | 406 – 2,120,730 |
| `area_ea_km2` | 1,083 | 12.9 – 70,954 |

Units by department:

| La Paz | Santa Cruz | Cochabamba | Potosí | Oruro | Chuquisaca | Beni | Pando | Tarija |
|---|---|---|---|---|---|---|---|---|
| 87 | 56 | 48 | 42 | 35 | 29 | 20 | 15 | 11 |

---

## 13. References

Full entries are in [`references.bib`](references.bib); the data-and-methods text is in
[`METHODS.md`](METHODS.md). A copy of the Cheng et al. paper is in `../docs/cheng2026_mvnl_essd.md`.
