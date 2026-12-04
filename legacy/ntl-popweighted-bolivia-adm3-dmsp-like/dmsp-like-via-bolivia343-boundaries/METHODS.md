# Data and methods: population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992–2024

**Dataset version 1.0 (2026-12-03).** This text is written to be adapted into the *Data* and *Methods*
sections of papers that use the panel. Citations are author–year; full entries are in
[`references.bib`](references.bib). [`CHANGELOG.md`](CHANGELOG.md) lists every change.

Every number in the documents that the claims register [`CLAIMS.md`](CLAIMS.md) lists, this one included, is
either recomputed from the shipped data files by `../verify_bolivia343_dmsplike_claims.py`, or recorded with the
Earth Engine run or source that measured it. Companion documents:
- [`QUALITY.md`](QUALITY.md): the quality statement and the limitations register (L01–L24);
- [`REPLICATION.md`](REPLICATION.md): how to reproduce every file;
- [`DECISIONS.md`](DECISIONS.md): the design decisions and their reasons (D01–D41);
- [`../AUDIT.md`](../AUDIT.md): the pre-registered tests, their rules, results and findings.

Contents:
1. Overview
2. Data sources
3. Construction
4. Variables
5. Credibility of levels and growth rates
6. Quality assurance
7. Limitations and recommended use
8. Reproducibility
9. Citation and license

---

## 1. Overview

The dataset is a strongly balanced annual panel of nighttime light for the 343 municipal-level units of
Bolivia listed by the 2024 *Censo de Población y Vivienda*, from 1992 to 2024: 343 × 33 = 11,319
unit-years. The units are 335 municipalities, 5 indigenous autonomies built on a municipality and 3
indigenous territories (TIOCs).

The light comes from the harmonized DMSP-like series of Chiovelli et al. (2026a, 2026b). The panel is a
twin of the VIIRS-like panel built from Cheng et al.'s (2026) series (Mendez, 2026). It uses the same
units, the same population weight, the same Earth Engine rules and the same benchmarks; only the light
source differs.

For each unit-year it records:
- total light, also weighted by pixel area, on residential pixels, above a strict threshold and above DN 63;
- the mean digital number (DN) of lit land, at two lit thresholds;
- the population-weighted mean DN, with a fixed and a time-varying weight;
- the pixel counts behind these measures;
- three population series;
- diagnostics of the light: the shares of non-residential and fire-touched light, and impervious surface;
- derived per-person measures, logarithms and anomaly summaries.

A validation tests the light measures against census population, household electricity and household
assets, SDSN Bolivia's municipal Atlas and INE department GDP, under rules written down before the tests
ran (`../AUDIT.md` §1).

---

## 2. Data sources

### 2.1 Nighttime lights

Light comes from the `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan's release
*Harmonized Nighttime Lights, 1992–2025* (Chiovelli et al., 2026b; Zenodo, doi:10.5281/zenodo.20558766,
CC BY 4.0), described in Chiovelli et al. (2026a). It was uploaded unchanged to Earth Engine as
`dmsp_like_econ` (DECISIONS D02). The product has:
- a 30-arc-second grid: at Bolivia's latitudes a pixel is about 922 m north–south and 855–915 m east–west;
- whole digital numbers (DN), not radiance;
- 34 annual images, 1992–2025, of which the panel uses 1992–2024 (D03).

It joins two instruments:
- **1992–2013: DMSP-OLS.** The backbone is Li et al.'s (2020) harmonized DMSP series, which integrates the
  cross-sensor calibration of Li and Zhou (2017). Two corrections are applied:
  - **Blooming** is removed with the method of Cao et al. (2019). Lit pixels next to a dark pixel are
    regressed on the inverse-squared-distance-weighted light of their 7 × 7 neighbourhood, the predicted
    spill-over is subtracted from every lit pixel, the result is smoothed over each pixel's 3 × 3
    neighbourhood, and negative values are set to zero. The correction raises the share of unlit pixels.
  - **Top coding** is corrected following Bluhm and Krause (2022). Pixels with DN ≥ 55 are ranked by the
    radiance-calibrated DMSP of the nearest year (Hsu et al., 2015), and replaced, in rank order, by draws
    from a truncated Pareto distribution with α = 1.5, L = 55 and H = 2,000. **Values above 63, the
    sensor's ceiling, therefore exist only through this correction.**
- **2014 onward: VIIRS turned into DMSP-like values.** EOG's annual VIIRS composites, VNL v2 (Elvidge et al.,
  2021), are aggregated to 30″ and mapped to DMSP DN by an extremely randomised trees model (Geurts et al.,
  2006). The model was trained on 2013, the one full year in which both sensors overlap, with features from
  the VIIRS pixels, their neighbourhoods and broad world regions. According to the authors' download script,
  the VIIRS input is the `average_masked` band (fires and background removed), in the `vcmcfg`
  configuration in 2013 and `vcmslcfg` from 2014.

The authors report the model's out-of-sample performance by training on 2012 and predicting 2013 (Chiovelli
et al., 2026a, §1.2.2). Globally the root mean square error is 1.50 DN, against 3.27 for Li et al.'s (2020)
sigmoid mapping and 1.57 for Nechaev et al.'s (2021) network. Of the pixels lit in DMSP, 95 % are predicted
lit (recall); of the pixels predicted lit, 53 % are lit in DMSP (precision). That test is the model trained on
2012 predicting 2013, globally, against blooming-corrected DMSP; the 2014–2024 values come from the model
trained on 2013. If that model behaves alike, it lights up many pixels that DMSP left dark: **one candidate
explanation** for the composition break at 2013→2014 that §5.3 measures in Bolivia. The other is the change of
the VIIRS input's configuration between 2013 (`vcmcfg`) and 2014 (`vcmslcfg`). Which one, or both, is an open
question (QUALITY §4).

The paper describes the series for 1992–2023; the release extends it to 2025 with the same model, so 2024
lies beyond the span the paper validates (QUALITY L11).

### 2.2 Population

**WorldPop.** The population weight is WorldPop's R2025A building-constrained estimate of people per
3-arc-second cell for 2024, Bolivia raster (Bondarenko et al., 2025), as served in Google Earth Engine.
R2025A places people only where buildings were detected and scales them to a UN-based national total. Its
model covariates include night-time lights, so the weight is partly built from light. The same product
supplies a yearly series for 2015–2024, the weights of the time-varying mean.

**Census.** Census population comes from INE's *Censo Nacional de Población y Vivienda* 1992, 2001 and 2012
and the *Censo de Población y Vivienda* 2024 (INE, 1992, 2001, 2012, 2024).

The population columns are byte-for-byte those of the VIIRS-like panel, which uses the same weight on the
same units (`../AUDIT.md` §2).

### 2.3 Boundaries

The unit polygons are SDSN Bolivia's *Límites Municipales Bolivia 2025* (SDSN Bolivia, 2025), matched
one-to-one to the INE 2024 codes. Lakes and salt flats belong to no unit, so all areas are land areas. The
equal-area land area (ESRI:102033) shipped with the polygons is retained.

### 2.4 Benchmarks: census, the SDSN Atlas and GDP

The benchmark files are byte-identical to the VIIRS-like panel's (DECISIONS D15). Their construction is
summarised here.

**Census population and electricity** on the 343 units of 2024:
- **2024** is tabulated natively.
- **2001 and 2012** come from INE's own re-tabulations of the census bases on the 343 units ("343
  Municipios"), read directly from their REDATAM files.
- **1992** is available only on INE's earlier 339-unit geography. It was carried to the 343 units with the
  shares of each old unit's 2001 population that INE's 343-unit re-tabulation assigns to each current unit.

National totals equal INE's: 6,420,792 (1992), 8,274,325 (2001), 10,059,856 (2012) and 11,365,333 (2024).
Household electricity access is harmonised to "electricity from any source" across four differently worded
census questions; national access rose from 55.5 % (1992) to 64.4 % (2001), 82.3 % (2012) and 89.5 %
(2024). Seven units were renumbered between INE's old and 2024 code lists, so older INE tables are joined by
name.

**Household assets.** An asset index for 2001, 2012 and 2024 combines 13 dwelling and durable-goods items
asked alike in the three censuses. Its weights are the first principal component of the pooled shares
(Filmer and Pritchett, 2001), and each census's own loadings have a Tucker congruence of at least 0.95 with
the pooled ones (Lorenzo-Seva and ten Berge, 2006). Electricity is left out; a variant without the
television is kept too.

**SDSN *Atlas ODS 2026*.** SDSN Bolivia's Atlas (Andersen and Argandoña, 2026) carries 81 municipal
indicators for the same units, at two points stored as 2012 and 2024, and a composite Sustainable
Development Index (IDS). The validation keeps every indicator that measures the municipality itself: 38 from
the 2012 and 2024 censuses and 29 from administrative records, among them residential electricity metering
(kWh per person, meters with zero use and energy poverty, for 2016 and 2024). It excludes 14: the 7
satellite-based indicators, 1 built on an undocumented municipal GDP model, and 6 modelled indicators. The
IDS combines all 81, the satellite-based ones included, so it is reported beside the 67 and never counted
among them.

**GDP.** Department GDP is INE's departmental accounts at constant 1990 prices, 1988–2024 (INE, 2025);
2017–2024 are preliminary. Non-extractive GDP is basic-price GDP minus "extraction of mines and quarries".

### 2.5 Diagnostic products and yardsticks

Used only to test the construction, never as benchmarks (`../AUDIT.md` §1–§3):
- **night fires:** NASA's VIIRS/NPP Thermal Anomalies and Fire Daily L3 product, version 2 (VNP14A1;
  Giglio, 2023), night detections only;
- **GHS-POP R2023A** (Schiavina et al., 2023), a residential population grid built without night lights;
- **GAIA**, annual impervious surface 1985–2018 (Gong et al., 2020);
- **two continuous VIIRS series, the yardsticks of the switch tests:** the VIIRS-like panel's `ntl_sum`
  (C; Mendez, 2026, version 3.1) and EOG's VNL v2 `average_masked` as served in Earth Engine (V; Elvidge
  et al., 2021).

Their unit-level tables are shipped in `../inputs/ee_diagnostics/` and `../inputs/yardsticks/`, so every
audit decision can be recomputed.

---

## 3. Construction

All light and WorldPop statistics are computed in Google Earth Engine (Gorelick et al., 2017) by one script,
`ntl-popweighted-bolivia-adm3-dmsp-like.js`, a configuration fork of the VIIRS-like panel's script whose
rules are unchanged (DECISIONS D05).

### 3.1 Two pinned grids

Every zonal reduction passes a raster's own projection and no metre scale, so that each native pixel enters
exactly once:
- the light raster's 30-arc-second grid for the whole-pixel counts;
- WorldPop's 3-arc-second grid (~93 m; 100 cells per light pixel) for every sum, every coverage-weighted
  count and everything that involves population.

All 33 annual images share one grid (asserted on every run). Asking Earth Engine for a rounded metre scale
instead would make it *sample* the 93 m population counts rather than sum them: in the classroom
configuration the population then falls from 12.33 million to 0.60 million (the script's TRY IT #8).

### 3.2 Population on its own grid

The weight is summed where WorldPop puts it, on its native grid. Each population cell reads the DN of the
light pixel that contains it, so no population is ever resampled. Population is zero, not missing, outside
Bolivia's raster and over water. On the 343 units the 2024 weight totals 12,326,588.92.

### 3.3 Zonal statistics

Let unit $i$ overlap the 93 m WorldPop cells $q$ with coverage share $c_{iq} \in (0, 1]$. Each cell lies in
one light pixel $p(q)$, with digital number $d_{p(q)t}$ in year $t$. The cell has area $a_q$ (km²), its share
of its light pixel's area is $f_q = a_q / a_{p(q)}$ (the 100 cells of a pixel add up to 1), and it holds $w_q$
people in 2024 and $w_{qt}$ in year $t$ (2015–2024). Earth Engine weights each cell in a **sum** by $c_{iq}$.
Write $\mathbf{1}_{>k} = \mathbf{1}[d_{p(q)t} > k]$. Then:

- total light: $S_{it} = \sum_q c_{iq}\, f_q\, d_{p(q)t}\, \mathbf{1}_{>0}$ (`ntl_sum`, DN × pixels). Because
  lit means DN > 0, the light of lit pixels equals the total (`ntl_sum_lit` = `ntl_sum`);
- area-weighted total light: $S^{A}_{it} = \sum_q c_{iq}\, a_q\, d_{p(q)t}\, \mathbf{1}_{>0}$
  (`ntl_sum_area`, DN × km²);
- strictly lit light: $S^{9}_{it} = \sum_q c_{iq}\, f_q\, d_{p(q)t}\, \mathbf{1}_{>9}$ (`ntl_sum_lit_t`);
- light above the sensor's ceiling: $S^{63}_{it} = \sum_q c_{iq}\, f_q\, d_{p(q)t}\, \mathbf{1}_{>63}$
  (`ntl_sum_gt63`), the light that exists only through the top-coding correction;
- coverage-weighted lit, strictly lit and observed pixels, in light-pixel equivalents:
  $N^{w}_{it} = \sum_q c_{iq} f_q \mathbf{1}_{>0}$, $N^{9w}_{it} = \sum_q c_{iq} f_q \mathbf{1}_{>9}$ and
  $V^{w}_{it} = \sum_q c_{iq} f_q \mathbf{1}[\text{observed}]$ (`n_px_lit_w`, `n_px_lit_t_w`, `n_px_valid_w`).
  The whole-pixel counts of light pixels touching the unit are also kept: lit, strictly lit, above 63 and
  observed (`n_px_lit`, `n_px_lit_t`, `n_px_gt63`, `n_px_valid`);
- mean DN of lit land: $M_{it} = S_{it} / N^{w}_{it}$, undefined when no lit light pixel touches the unit
  (`ntl_mean_lit`); and of strictly lit land, $M^{9}_{it} = S^{9}_{it} / N^{9w}_{it}$ (`ntl_mean_lit_t`);
- lit shares: $\ell_{it} = N^{w}_{it} / V^{w}_{it}$ and $\ell^{9}_{it} = N^{9w}_{it} / V^{w}_{it}$
  (`lit_share`, `lit_share_t`);
- population-weighted mean DN:
  $PW_{it} = \sum_q c_{iq}\, w_q \max(d_{p(q)t}, 0) \,/\, \sum_q c_{iq}\, w_q$ over all populated cells, dark ones
  counting as zero (`ntl_pw_mean`); and with each year's own weight,
  $PW^{TV}_{it} = \sum_q c_{iq}\, w_{qt} \max(d_{p(q)t}, 0) \,/\, \sum_q c_{iq}\, w_{qt}$, 2015–2024
  (`ntl_pw_mean_tv`).

**Two lit thresholds** (D06). DN > 0 is the main definition, the convention of DMSP work and of the source
paper. DN > 9 is the strict definition, chosen by the pre-registered test PT1 (§5.3; D27). The means and the
lit shares divide by coverage-weighted counts, so numerator and denominator weight border pixels alike.

**Blank cells are licensed explicitly:**
- a unit observed but with no light at all gets $S_{it} = 0$ (4,876 unit-years, 3,828 of them in the DMSP
  years);
- $M_{it}$ is blank where no lit pixel touches the unit (4,891 unit-years), and $M^{9}_{it}$ where no
  strictly lit pixel does (8,794);
- no unit-year is unobserved.

**Pixel area** falls from north to south: the mean area of a unit's lit pixels ranges from 0.790 km² (south)
to 0.843 km² (north) across unit-years, a 6.7 % tilt. So $S^{A}$ rather than $S$ is the right total for
comparing levels across latitude; growth rates are identical.

### 3.4 Population series

- `pop_2024`: $\sum_q c_{iq} w_q$ on WorldPop's grid, constant over time; the denominator of $PW_{it}$.
  National total 12,326,588.92.
- `pop_wp`: the same sum for each WorldPop year 2015–2024, the weights of $PW^{TV}_{it}$. Its 2024 row
  equals `pop_2024` exactly.
- `pop_census`: census counts interpolated geometrically between census dates, evaluated at 1 July, with
  $t$, $c_0$ and $c_1$ counted in days:

  $$P_i(t) = P_i(c_0)\left(\frac{P_i(c_1)}{P_i(c_0)}\right)^{\frac{t-c_0}{c_1-c_0}},$$

  with census dates 3 June 1992, 5 September 2001, 21 November 2012 and 23 March 2024. 1 July 2024 is
  extrapolated at the 2012–2024 rate.

### 3.5 Derived measures and diagnostics

- Light per person: $S_{it}/P_{it}$ for each population series (`ntl_pc`, `ntl_pc_census`, `ntl_pc_wp`).
- **Residential light:** `ntl_sum_res` $= S_{it}(1 - n_{it})$, where the non-residential share $n_{it}$
  (`nonres_share`) is the share of the unit's light, on the light grid, falling on pixels where GHS-POP
  R2023A places fewer than 0.5 residents (nearest 5-year epoch).
- **Fire-touched light,** `fire_share`, 2014–2024: the share of the unit's light on light-grid pixels with
  at least one night fire detection that year (VNP14A1, FireMask ≥ 7, the night bit), dilated by one light
  pixel. It is an **upper bound**: the series' VIIRS input already removes fires, and a pixel that saw one
  fire also carries its town's light (D32).
- `gaia_imperv_px`: GAIA impervious surface, 1992–2018.
- `flag_light_pc10`: light per census person above ten times the national level of the same year (25
  unit-years in 5 units).
- `era`: 1 for 1992–2013 (DMSP), 2 for 2014–2024 (VIIRS-derived). `vnl_phase`: 0 for 1992–2013, 1 for
  2014–2016, 2 for 2017–2024, around the January 2017 step of the VIIRS input (§5.2; D30).
- Pure logarithms $\ln x$, missing at $x = 0$ (`lnp_*`), for growth rates.
- Logarithms $\ln(x + \varepsilon)$, with $\varepsilon$ one tenth of the measure's median positive value
  (`ln_*`), used by the anomaly detectors.

### 3.6 Anomaly flags

A companion notebook screens each unit's series with the VIIRS-like panel's detectors, unchanged (D26):
- one-year reversals beyond five robust standard deviations of the era's noise, with an effect of at least
  25 %;
- structural breaks found by PELT (Killick et al., 2012; Truong et al., 2020);
- local spatial outliers (LISA; Anselin, 1995).

Each flag is tagged by what could explain it: the switch years (2013–2015), the 2009–2010 pair (2008–2011),
the January 2017 input step (2016–2018), a zero of the measure, low signal, small area, or the window edge.
The flags cover 4,622 rows (3,770 distinct flags) on 299 units, and 723 rows remain unexplained candidates.
The panel carries per-unit-year flag counts and a shortlist of 56 units whose candidates three or more of
the four measures corroborate. They are statistical leads, not explained events.

---

## 4. Variables

The panel has 65 variables:
- nine identifiers and unit types;
- three time indicators (year, era, VNL phase);
- ten light measures: the fixed- and time-varying-weight means; total light (plain, area-weighted, of lit
  pixels, residential, strictly lit, above DN 63); the mean of lit and of strictly lit land;
- seven pixel counts (lit, strictly lit, above 63 and observed, whole-pixel; lit, strictly lit and observed,
  coverage-weighted) and an observation share;
- four population variables: the fixed weight, the census series and how it was obtained, and WorldPop's
  yearly series;
- two areas;
- two lit shares and three per-person measures;
- four light diagnostics;
- thirteen logarithms;
- seven anomaly summaries.

[`DATA_GUIDE.md`](DATA_GUIDE.md) §7 has the full dictionary. Each variable's label, notes (construction,
units, missing values), source, formula and original column name are stored in the Stata file.

---

## 5. Credibility of levels and growth rates

The tests below were written down with their decision rules before they ran (`../AUDIT.md` §1), and the
rules were frozen in `gee` commit `87a6573`. Partial correlations are net of the listed controls, with
95 % intervals and p-values from province-clustered regressions of one standardised residual on the other
(113 provinces); Holm adjusts within each pre-registered family (Holm, 1979). For the regressions on census
population (§5.1), Conley (1999) standard errors at 50, 100 and 200 km and Moran's (1950) I of the residuals
are reported as checks, and the Conley errors also for the metered-electricity regressions; the partial
correlations rely on province clustering alone. Every sample is stated. The results are in
`../bolivia343_dmsplike_validation.ipynb`.

### 5.1 Levels

**Against census population**, log total light (`ntl_sum_area`) on log population, light of the census
year:

| census / light year | elasticity (SE) | R² | Spearman | units with light |
|---|---|---|---|---|
| 1992 / 1992 (DMSP) | 1.37 (0.17) | 0.43 | 0.58 | 96 |
| 2001 / 2001 (DMSP) | 1.43 (0.13) | 0.42 | 0.58 | 162 |
| 2012 / 2012 (DMSP) | 1.59 (0.08) | 0.53 | 0.69 | 216 |
| 2024 / 2024 (VIIRS-derived) | 1.48 (0.07) | 0.50 | 0.68 | 288 |

On the 96 units lit in all four census years the fit rises from R² 0.43 (1992) to 0.77 (2024). The
residuals are spatially clustered (Moran's I 0.17–0.29), and the Conley standard errors are 0.9–1.2 times
the province-clustered ones.

**Net of size**, controlling for ln population and ln area, light per census person and the weighted mean
correlate 0.41–0.51 with household electricity access and 0.52–0.67 with the asset index (censuses of 2001,
2012 and 2024), and −0.48 to −0.42 with multidimensional poverty and −0.65 to −0.48 with unmet basic needs
(the Atlas, 2012 and 2024). These 20 tests are the pre-registered family, and every one clears Holm. On the
160 units lit in 2001, 2012 and 2024 all 20 clear too, though the 2024 correlations are weaker (electricity
0.23 and 0.33, assets 0.40 and 0.54). Three benchmarks inherited from the VIIRS-like implementation form a
family of their own: the asset index without TV and literacy clear Holm, mobile base stations only in 2012
with light per person. Being lit at all (DN > 0) ranks electricity, assets, unmet basic needs and
multidimensional poverty in 2001 and 2012 (|partial r| 0.42–0.56). By 2024, when 84 % of the units are lit at
DN > 0, it barely does and is not significant (|r| 0.11–0.15, Holm p 0.05–0.10), but being lit at DN > 9 still
does (|r| 0.31–0.45).

**Against metered electricity use** (Ministry of Hydrocarbons and Energy, via the Atlas), the elasticity of
kWh per person to light is 0.27–0.33 in 2016 and 2024, with Spearman correlations of 0.45–0.71. On the units
lit in both meter years the 2024 elasticities are 0.40 (light per person) and 0.29 (weighted mean). The
2016→2024 change in consumption is not predicted by the change in light (p 0.14 and 0.48).

**Light per person and poverty.** Net of the urban share and ln area, ln light per census person correlates
−0.32 and −0.36 with multidimensional poverty, −0.35 and −0.43 with unmet basic needs and 0.40 and 0.46 with
the asset index (2012 and 2024; every Holm p < 0.001). On the 215 units lit in both years all six clear too,
weaker in 2024 (multidimensional poverty −0.22). The lit indicator ranks the same benchmarks at DN > 0 in 2012
(|r| 0.31–0.36) but not in 2024 (|r| 0.05–0.08), and at DN > 9 in both years (|r| 0.17–0.31, Holm p ≤ 0.002).

### 5.2 Growth

The change in light is correlated with the change in each benchmark, net of the benchmark's initial level,
the light measure's initial level, ln population and ln area:
- **DMSP era.** Over 1992→2001 the weighted mean tracks the change in electricity access (partial r 0.29
  [0.12, 0.46], Holm p 0.007). Over 2001→2012 nothing clears Holm (|r| ≤ 0.16).
- **VIIRS-derived era, 2014→2024.** In the pre-registered family (electricity, assets, unmet basic needs,
  ln population), light per person tracks the change in the asset index (0.23 [0.08, 0.38], Holm p 0.018)
  and in unmet basic needs (−0.24 [−0.41, −0.07], Holm p 0.039). With multidimensional poverty added to the
  family, as the VIIRS-like implementation did, the unmet-needs test would miss Holm (p 0.050); poverty itself
  never follows light and is reported outside the family. On fitted trends with a `vnl_phase` dummy, nothing
  clears Holm.
- **Across the switch, 2012→2024,** nothing clears Holm.
- **Becoming lit** (the lit indicator on all 343 units, its own family): only over 1992→2001 does becoming lit
  at DN > 0 track the change in electricity access (partial r 0.28, Holm p 3.0e-5); nothing else clears.

**Department GDP** (department and year fixed effects, nine clusters, wild-cluster restricted bootstrap with
Webb weights; Cameron et al., 2008; Webb, 2023). In 1992–2013 the elasticity of GDP to light is 0.33 (0.14),
bootstrap p 0.032, and 0.25 (0.10), p 0.044, on residential light. Non-extractive GDP is not significant, and
in 2014–2024 nothing is (p ≥ 0.58). Nine departments cannot validate unit growth.

**Unit trends** (Prais and Winsten, 1954, with a pooled AR(1)) are precise but nearly all positive: 85 % of
the units lit in every DMSP year have a significant trend, and 95–98 % of those units have a positive slope,
significant or not; in the VIIRS-derived years 81–86 % are significant and 96–97 % have a positive slope. A
significant trend shows precision, not validity.

**The January 2017 step** (rule VT-F). In the dimmest fifth of the units lit in every year 2014–2019 (40
units), the median change into 2017 is 0.242 log points for the weighted mean, outside the prediction
interval of the other VIIRS-derived years, [−0.093, 0.136]; and 0.387 for the lit share, outside
[−0.145, 0.236]. The step is in the series' VIIRS input; `vnl_phase` marks it.

### 5.3 The 2013→2014 switch and the 2009–2010 pair

**The switch changes the composition of light. The national total is continuous; unit totals are not.**
Nationally, total light moves +0.002 log points into 2014, while the lit share at DN > 0 grows 0.236 and the
mean lit DN falls 0.233. Two mechanisms are candidates, and neither is settled (§2.1; QUALITY §4): the model
lighting dim pixels that DMSP left dark, and the VIIRS input's change of configuration.
- **Bridging (rule PT2).** Among the 185 units lit in all four anchor years 2012–2015, in both this series and
  the yardstick, the median change in ln total light into 2014 is 0.017, inside its prediction interval from
  placebo year pairs, [−0.161, 0.296]. But unit totals shift by brightness: the median change is +0.418 in
  the dimmest tercile, +0.012 in the middle one and −0.100 in the brightest. Their gap, 0.518, lies inside
  its interval [−0.883, 1.176] only because one placebo pair, 2005→2006, is itself that large: without it
  the interval is [−0.384, 0.413] (a sensitivity, not pre-registered). The gate did not fire, so by rule no
  bridge was tested (D28). On the 186 units the rule's text defines (lit in this series alone) the gate
  gives the same answer: median 0.014, gap 0.471, interval [−0.89, 1.19] (D41).
- **A strict threshold (rule PT1).** No threshold from DN 1 to 10 makes the switch look like an ordinary
  year nationally, in all but two departments and in the number of lit units at once. The fallback chose
  DN > 9; it does not resolve the switch (D27).

**2009 and 2010 (rule PT3).** On the 91 units lit in every year 1992–2013:
- the 2009 dip, $\ln D_{2009} - \tfrac12(\ln D_{2007} + \ln D_{2008})$, is −0.041 at the median (national
  −0.106);
- the 2010 step, $\tfrac12(\ln D_{2011} + \ln D_{2012}) - \tfrac12(\ln D_{2007} + \ln D_{2008})$, is 0.369
  (0.466);
- the 2010 spike, $\ln D_{2010} - \tfrac12(\ln D_{2011} + \ln D_{2012})$, is −0.074 (−0.233).

Each lies inside its prediction interval from placebo DMSP years, so no fix was tested (D29). The 17 units
with a pixel in the top-coding range in 2007–2012 behave like the rest. **2009 carries no top-coding
correction in Bolivia:** no pixel exceeds DN 54 that year, so the light above DN 63 is zero, against 14.0 %
of national light in 2008 and 17.9 % in 2010.

### 5.4 The SDSN Atlas: 2012, 2024 and the change

For the 38 indicators with an expected sign, light is averaged over each indicator's own reference years
within 2012–2024, on one side of the switch. So 34 of the changes cross the switch, from DMSP light in 2012
to VIIRS-derived light in 2024:

| PW mean / light per person | 2012 | 2024 | change 2012→2024 |
|---|---|---|---|
| expected sign | 35 / 33 | 37 / 37 | 25 / 29 |
| expected sign and Holm p < 0.05 | 19 / 22 | 25 / 24 | 1 / 1 |
| median sign-aligned partial r | 0.27 / 0.27 | 0.34 / 0.29 | 0.02 / 0.06 |

Levels validate in 2012 and in 2024 alike, mostly through the census indicators; no association is
significant with the wrong sign. Changes carry no usable signal: only solid-waste collection follows the
change in light (+0.38 with the PW mean). The IDS correlates +0.36 (2012) and +0.51 (2024) with the PW mean
net of size, and +0.07 in its change.

### 5.5 The long run

Over 1992→2024, on the 96 units lit in both years, the change in light tracks neither the census change in
population nor in electricity access: partial r at most 0.20, none significant. The four gas-field units
hold 0.3–0.7 % of national light in every year examined. Non-residential light rises within each era, from
6.9 % of national light (1992) to 7.5 % (2013) in the DMSP years and from 9.1 % (2014) to 12.8 % (2024) in the
VIIRS-derived years; it also steps up at the switch (+1.54 points) and into 2017 (+0.75), so compare it within
eras. Because it is material (rule PT5), national and department statistics are reported on both totals
(D31): national light grows 1.689 log points over 1992→2013 (residential light 1.683) and 0.516 over
2014→2024 (0.474).

### 5.6 Measurement

- **Light above DN 63** is 1.2–37.9 % of national light in the DMSP years other than 2009, and 40.1–46.4 % in
  the VIIRS-derived years: in the bright cores, the series is largely modelled.
- **Fires (rule PT4).** Light in fire-touched pixels is 9.3–17.2 % of national light per year (2014–2024),
  an upper bound. Removing it moves a year's rank correlation by up to 0.025, so fires are "not excluded";
  `fire_share` ships for screening and no value changes (D32).

### 5.7 Summary

| use | verdict |
|---|---|
| cross-section levels, both eras | credible where the series sees light |
| unit growth within the DMSP era | weakly validated |
| unit growth within the VIIRS-derived era | precise, weakly validated; use fitted trends with a `vnl_phase` step |
| growth across the 2013→2014 switch, and over 1992→2024 | not validated |
| 2009 and 2010 | no artifact by the tests; 2009 has no top-coding correction |
| department growth | not testable with nine departments |
| light per census person | credible in levels |

---

## 6. Quality assurance

Version 1.0 is the result of a pre-registered audit (`../AUDIT.md`):
- **pre-registration:** every test was written down with its decision rule before it ran; one amendment,
  from an independent design review, came before any test statistic existed; the rules were frozen in
  `gee` commit `87a6573`, with the SHA-256 of the rules, the scripts, the yardstick and the 62 copied
  inputs; every departure from the frozen rules is in the deviation log (`../AUDIT.md` §1.8), and one of them
  changed a verdict: applying the frozen benchmark lists, unmet basic needs clears Holm in the VIIRS-derived
  era (§5.2);
- **print-only Earth Engine runs**, whose MUST prints all passed, and a print-only probe (`../AUDIT.md` §2);
- **five diagnostic tables** exported from Earth Engine (four for this audit, one copied), shipped so that
  every decision can be recomputed;
- **regression gates against the VIIRS-like v3.1 panel:** identical unit fields, population and areas,
  `PWObsShare` to 4.4e-16; two independent exports of the light-grid sums agree to 2.2e-16;
- **an independent cold read** of the finished package (`../AUDIT.md` §5).

The Stata build asserts every structural fact, and an independent Python script re-derives all 65
variables (86 of 86 checks pass). Every number in the documents the claims register lists (`CLAIMS.md`) is
recomputed from the data files, or recorded with the run that measured it.

---

## 7. Limitations and recommended use

1. **Dark units.** Half the DMSP-era unit-years carry no light (247 units in 1992), so log statistics rest on
   the lit subset. Read `n` with every statistic.
2. **The 2013→2014 switch** changes the composition of light: the national total is continuous, but unit
   totals shift by brightness. Never compare the lit share or the lit mean across it, at either threshold;
   analyse each era on its own, or use era × unit effects.
3. **2009** has no top-coding correction in Bolivia.
4. **The January 2017 step** of the VIIRS input: control for `vnl_phase`.
5. **Non-residential light** is 6.0–12.8 % of national light, rising within each era and stepping up at the
   switch and into 2017: report aggregates on both `ntl_sum` and `ntl_sum_res`.
6. **Modelled brightness.** Values above DN 63 are rank-assigned Pareto draws, and the VIIRS-derived years
   are model predictions; DN is not radiance.
7. **Fixed weight, and WorldPop vs census.** The weighted mean uses 2024 settlement locations in every year.
   Use census population for per-person levels.
8. **Small units and border pixels**: endpoint growth is noisy; use trends.
9. **Boundary vintage.** All years use the 2025 boundaries and the 2024 unit list.

`QUALITY.md` keeps the full register (L01–L24).

---

## 8. Reproducibility

`REPLICATION.md` gives the commands, the expected output and the last result for six levels: integrity
(`SHA256SUMS`); the claims register; a one-command rebuild of everything downstream of Earth Engine; the
census tables from INE's raw bases; the INE tables obtained by hand; and the Earth Engine export, with the
provenance of the shipped Earth Engine files and a fingerprint to compare a re-run against.

Rebuild order, from `exports/ntl-popweighted-bolivia-adm3-dmsp-like/` in the `gee` repository. The scripts
expect that pipeline layout; in the package, `code/tools/replicate_downstream.sh` assembles it in a work
directory and runs steps 2–10:
1. `ntl-popweighted-bolivia-adm3-dmsp-like.js` in the Earth Engine Code Editor: the panel CSV. The audit's
   diagnostic tables come from `tools/ee_diagnostics_bolivia343_dmsplike.js`, and the print-only probe from
   `tools/ee_probe_dmsplike_max55.js` (`inputs/ee_diagnostics/README.md`).
2. `build_bolivia343_benchmarks.py`: the census, asset, Atlas and GDP files.
3. `tools/build_light_diagnostics.py`: the light diagnostics.
4. `tools/build_threshold_test_dmsplike.py` (PT1) and `tools/build_measurement_tests_dmsplike.py` (VT-F,
   PT4, PT5).
5. `tools/build_probe_max55.py`, then `tools/build_seam_tests_dmsplike.py` (PT2, PT3).
6. `tools/build_anomaly_notebook.py`, with its narrative, then execute it: the anomaly table.
7. `build_bolivia343_dmsplike_panel_dta.do` (Stata 16+, built with 19): the `.dta`, the CSV twin, the
   codebook and the variable dictionary.
8. `check_bolivia343_dmsplike_panel_dta.py` (86 of 86 checks).
9. `tools/build_validation_notebook.py`, with its narrative, then execute it.
10. `verify_bolivia343_dmsplike_claims.py`, which must report 0 FAIL.

Software: Google Earth Engine (JavaScript API, 2026-12-03); Python 3.10.13 with pandas 2.3.3, numpy 2.1.3,
scipy 1.15.2, statsmodels 0.14.6, patsy 1.0.1, geopandas 0.14.1, libpysal 4.12.1, esda 2.7.0, giddy 2.3.6 and
ruptures 1.1.10; Stata/SE 19.

---

## 9. Citation and license

> Mendez, C. (2026). *Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 1.0]. Nagoya University.

Please also cite the sources: Chiovelli et al. (2026a, 2026b) for the light; Li et al. (2020), Cao et al.
(2019) and Bluhm and Krause (2022) for its DMSP corrections; Elvidge et al. (2021) for its VIIRS input;
Bondarenko et al. (2025); INE (1992, 2001, 2012, 2024, 2025); SDSN Bolivia (2025); Andersen and Argandoña
(2026).

The panel is released under CC BY 4.0. Users must also respect the terms of the sources (QUALITY L20):
- Chiovelli et al.'s harmonized series is CC BY 4.0 on its Zenodo record (read 2026-12-03);
- WorldPop is CC BY 4.0;
- the SDSN boundary file and the Atlas are CC BY 4.0, per the data license of SDSN's geo4bolivia
  observatory;
- INE's data are public; cite INE.
