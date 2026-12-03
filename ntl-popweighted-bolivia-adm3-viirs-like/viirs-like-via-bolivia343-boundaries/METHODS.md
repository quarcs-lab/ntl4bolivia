# Data and methods: population-weighted nighttime lights for Bolivia's 343 municipalities, 1992–2024

**Dataset version 3.1 (2026-12-03; documentation only, values as in 3.0).** This text is written to be
adapted into the *Data* and *Methods*
sections of papers that use the panel. Citations are author–year; full entries are in
[`references.bib`](references.bib). Version 3.0 changed values and 3.1 corrected documentation only:
[`CHANGELOG.md`](CHANGELOG.md) lists
every change, and the v2.1 files are in the data package's `archive/v2.1/`.

Every number below is in the claims register [`CLAIMS.md`](CLAIMS.md), with the ID of its claim.
Each one is either recomputed from the shipped data files by `../verify_bolivia343_claims.py`, or
recorded with the Earth Engine probe or source that measured it. Companion documents:
- [`QUALITY.md`](QUALITY.md): the quality statement and the limitations register;
- [`REPLICATION.md`](REPLICATION.md): how to reproduce every file;
- [`DECISIONS.md`](DECISIONS.md): the design decisions and their reasons.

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
Bolivia listed by the 2024 *Censo de Población y Vivienda*. The panel runs from 1992 to 2024: 343 × 33 =
11,319 unit-years [STR-01]. The boundary file types the units from labels in their names. One unit,
Uru Chipaya (`040903`), carries no label, but INE lists it among its eight TIOC-type units, and v3.0
types it from that list. That gives 335 municipalities, 5 indigenous autonomies built on a
municipality and 3 indigenous territories (TIOCs) [STR-15, EE-14].

For each unit-year it records:
- total light, also weighted by pixel area, above the lit threshold, and on residential pixels;
- the mean radiance of lit land;
- the population-weighted mean radiance, with a fixed and a time-varying weight;
- the pixel counts behind these measures;
- three population series;
- diagnostics of the light: the shares of non-residential and fire light, impervious surface, and the
  precision of the annual value;
- derived per-person measures, logarithms and anomaly summaries.

It is accompanied by benchmarks on the same geography: INE census population, household electricity and
household assets; SDSN Bolivia's municipal Atlas; and INE department GDP. A validation of the light
measures is tested against them.

---

## 2. Data sources

### 2.1 Nighttime lights

Light comes from the annual composites (release v2) of the global VIIRS-like monthly nighttime light
dataset of Cheng et al. (2026a; data: Cheng et al., 2026b). The product has:
- a 15-arc-second grid: at Bolivia's latitudes a pixel is about 461 m north–south and 427–457 m
  east–west, 0.197–0.211 km² from south to north;
- radiance in nW cm⁻² sr⁻¹;
- coverage from 1992 to 2024.

It joins two sources:
- **1992–2011: reconstructed from DMSP-OLS.** The Earth Observation Group's monthly DMSP-OLS
  composites, from April 1992, were gap-filled and calibrated to the stepwise-calibrated annual DMSP
  series of Li and Zhou (2017). A deep super-resolution network (NightNet) then translated them into
  VIIRS-like images. NightNet was trained on the 2013 overlap and also uses Landsat reflectance and
  GAIA impervious-surface fractions. The monthly reconstructions were corrected over time against VIIRS
  months of 2012–2013 (following Chen et al., 2021).
- **2012–2024: VIIRS.** The Earth Observation Group's monthly VIIRS composites (Elvidge et al., 2017,
  2021), outlier-capped at a global threshold. Gap-filling applies only poleward of 33°, never in
  Bolivia (9.7–22.9° S).

Each annual composite is the mean of its monthly images. Because the monthly inputs begin in April of
both 1992 and 2012, **the 1992 and 2012 values average April–December only**. For 2012, a direct
comparison with the authors' monthly series shows the annual value matches the April–December mean far
better than the January–December mean: mean absolute pixel difference 0.0004 against 0.0042 (AUDIT.md,
probe P2). For 1992, the monthly series holds only those nine months (probe P2b).

The authors report the following validation:

| comparison | pixel R² | city R² |
|---|---|---|
| reconstruction vs VIIRS, 2012 overlap months | 0.65 (RMSE 14.27) | 0.96 |
| 2012 annual vs the EOG annual | 0.72 | 0.98 |
| against radiance-calibrated DMSP (1996–2010) | | 0.94–0.96 |

They also report no evident abrupt shift in global totals across the sensor change. They note that the
reconstruction underestimates very bright cores and does not model viewing geometry or stray light. In
the journal's open review, one referee judged the reconstructed decades speculative.

### 2.2 Population

**WorldPop.** The population weight is WorldPop's R2025A building-constrained estimate of people per
3-arc-second cell for 2024, Bolivia raster (Bondarenko et al., 2025), as served in Google Earth Engine.
R2025A places people only where buildings were detected and scales them to a UN-based national total.
Its model covariates include night-time lights (WorldPop's R2025A release statement), so the weight is
partly built from light; §5 tests whether that matters. The same product supplies a yearly series for
2015–2024, which v3.0 also uses as a time-varying weight.

**Census.** Census population comes from INE's *Censo Nacional de Población y Vivienda* 1992, 2001 and
2012 and the *Censo de Población y Vivienda* 2024 (INE, 1992, 2001, 2012, 2024), processed with
REDATAM (§2.4).

### 2.3 Boundaries

The unit polygons are SDSN Bolivia's *Límites Municipales Bolivia 2025* (SDSN Bolivia, 2025), matched
one-to-one to the INE 2024 codes. Lakes and salt flats belong to no unit, so all areas are land areas.
The equal-area land area (ESRI:102033) shipped with the polygons is retained.

### 2.4 Benchmarks: census, the SDSN Atlas and GDP

**Census population and electricity.** We built municipal tables for the four censuses on the 343
units of 2024:
- **2024** is tabulated natively.
- **2001 and 2012** come from INE's own re-tabulations of the census bases on the 343 units ("343
  Municipios"). We read their dwelling-to-person pointers and packed variables directly, and reproduce
  the national totals exactly.
- **1992** is available only on INE's earlier 339-unit geography. We carried it to the 343 units with
  the shares of each old unit's 2001 population that INE's 343-unit re-tabulation assigns to each
  current unit. These shares cover the four units created after 2001 (one of them from two parents)
  and five border adjustments.

Two features of INE's code lists matter for anyone joining older INE tables. Seven units were
renumbered between the old and the 2024 lists:
- four around Lake Titicaca: Huarina, Santiago de Huata, Huatajata, Chua Cocani;
- three in Santa Cruz: San Julián, San Antonio de Lomerío, San Ramón.

We matched them by name, and the build re-checks each pair's names on every run. Thirty-five further
units carry updated official names. National totals equal
INE's: 6,420,792 (1992), 8,274,325 (2001), 10,059,856 (2012) and 11,365,333 (2024).

Household electricity access is the share of occupied private dwellings with electricity. The question
changed between censuses:
- 1992: has electricity;
- 2001: uses electricity for lighting;
- 2012 and 2024: the source of the electricity (public grid, own generator, solar, other, none).

We harmonise to "electricity from any source". The grid-only share is kept for 2012 and 2024. National
access rose from 55.5 % (1992) to 64.4 % (2001), 82.3 % (2012) and 89.5 % (2024).

**Household assets (v3.0).** From the same 2001 and 2012 bases and INE's 2024 online tabulation, we
count, per unit, the households holding each asset and housing condition. An asset index combines the
items worded alike in all three censuses: television, car, motorcycle, bicycle, earth floor, brick or
block walls, straw roof, piped network water, water inside the dwelling, toilet, sewer, cooking with gas
or electricity, and a separate kitchen. Its weights are the first principal component of the pooled
2001/2012/2024 shares (Filmer and Pritchett, 2001), so the index is comparable across censuses; each
census's own loadings must have a Tucker congruence of at least 0.95 with the pooled ones (Lorenzo-Seva
and ten Berge, 2006), and do. Electricity is left out, being a separate benchmark; a variant without the
television, whose use needs electricity, is kept too.

**SDSN *Atlas ODS 2026* (v3.0).** SDSN Bolivia's *Atlas de los ODS en Bolivia 2026* (Andersen and
Argandoña, 2026) carries 81 municipal indicators for the same 343 units, at two points stored as 2012
and 2024, and a composite Sustainable Development Index (IDS). We take its 16 tables unchanged from the
author's Geo Development Observatory of Bolivia (`geo4bolivia`) and join them on the SDSN unit key,
never on the Atlas's INE code, which predates the seven renumberings above. We keep every indicator
that measures the municipality itself:
- 38 from the 2012 and 2024 censuses (poverty, basic services, education, housing, connectivity,
  work);
- 29 from administrative records, among them residential electricity metering from the Ministry of
  Hydrocarbons and Energy: kWh per person, meters with zero use and energy poverty, for 2016 and 2024.

We exclude 14:
- the 7 satellite-based indicators;
- 1 built on an undocumented municipal GDP model;
- 6 modelled indicators, whose municipal values vary only through urbanization or spread a department
  survey rate.

The IDS combines all 81, the satellite-based ones included, so it is reported beside the 67 and not
counted among them. Each value describes its own reference years (the meters 2016 and 2024; several
indicators are three-year averages), and light is averaged over those years. The classification, the
expected signs and the reference years are listed in `inputs/sdsn_atlas/README.md`.

**GDP.** Department GDP is INE's departmental accounts at constant 1990 prices, 1988–2024, with each
department's activity breakdown (INE, 2025); 2017–2024 are preliminary. Non-extractive GDP is
basic-price GDP minus "extraction of mines and quarries" (hydrocarbons and mining).

### 2.5 Diagnostic products (v3.0 audit)

The v3.0 audit used five further products, only to test the construction (`AUDIT.md` §6), never as
benchmarks:
- **night fires:** NASA's VIIRS/NPP Thermal Anomalies and Fire Daily L3 product, version 2 (VNP14A1;
  Giglio, 2023), night detections only;
- **EOG's annual VIIRS composites** (VNL v2; Elvidge et al., 2021), as served in Earth Engine, for
  comparison;
- **GHS-POP R2023A** (Schiavina et al., 2023), a residential population grid built without night
  lights;
- **GAIA**, annual impervious surface 1985–2018 (Gong et al., 2020), the reconstruction's own
  land-cover input;
- **`dmsp_like_econ`**, the harmonised DMSP-like series of Chiovelli et al. (2026a, 2026b): the
  `bloomtopcode_fix` file of their Zenodo release, uploaded unchanged to Earth Engine by the owner.
  Through 2013 it is Li et al. (2020) DMSP, de-bloomed and with top-coded pixels replaced; from 2014
  it is VIIRS (EOG's annual VNL v2) downgraded to DMSP-like values by extremely randomised trees
  trained on 2013. It is in digital numbers, not radiance.

Their unit-level tables are shipped in `code/inputs/ee_diagnostics/`, so every audit decision can be
recomputed.

---

## 3. Construction

All light and WorldPop statistics are computed in Google Earth Engine (Gorelick et al., 2017) by one
script, `ntl-popweighted-bolivia-adm3-viirs-like.js`.

### 3.1 Two pinned grids

Every zonal reduction passes a raster's own projection and no metre scale, so that each native pixel
enters exactly once: the light raster's 15-arc-second grid for the light-pixel counts, and WorldPop's
3-arc-second grid for everything that involves population (v3.0). All 33 annual images share one grid,
and so do the ten WorldPop years used (both asserted on every run). This matters: asking for a rounded
500 m instead moved small units' population by +1 % to +19 % when the population sat on the light grid
(v2.x), and on WorldPop's own grid it would make Earth Engine *sample* the 93 m counts rather than sum
them, losing 95 % of the people (TRY IT #8, measured).

### 3.2 Population on its own grid

The weight is summed where WorldPop puts it, on its native ~93 m grid (v3.0; decision D33). Each
population cell reads the radiance of the light pixel that contains it, so no population is ever
resampled. Population is zero, not missing, outside Bolivia's raster and over water. On the 343 units
the 2024 weight totals 12,326,589, against 12,328,820 in the raster: the 2,231 people of the difference
(0.02 %) lie on lakes and salt flats or beyond the boundary file [POP-19]. Until v2.1 the weight was
first moved to the light grid by a population-conserving round trip; that step moved small units by
−7.8 % to +14.4 % and the weighted mean by −62.7 % to +37.2 % (1st and 99th percentiles of unit-years;
AUDIT.md §6.5, rule PR3), and was dropped.

### 3.3 Zonal statistics

Let unit $i$ overlap the 93 m WorldPop cells $q$ with coverage share $c_{iq} \in (0, 1]$. Each cell
lies in one light pixel $p(q)$, with radiance $r_{p(q)t}$ in year $t$; it has area $a_q$ (km²), its
share of its light pixel's area is $f_q = a_q / a_{p(q)}$ (the 25 cells of a pixel add up to 1), and it
holds $w_q$ people in 2024 and $w_{qt}$ in year $t$ (2015–2024). Earth Engine weights each cell in a
**sum** by $c_{iq}$. Let $T = 0.4$ nW cm⁻² sr⁻¹ be the lit threshold (v3.0; decision D29). Then:

- total light: $S_{it} = \sum_q c_{iq}\, f_q\, r_{p(q)t}\, \mathbf{1}[r_{p(q)t} > 0]$ (`ntl_sum`);
- area-weighted total light: $S^{A}_{it} = \sum_q c_{iq}\, a_q\, r_{p(q)t}\, \mathbf{1}[r_{p(q)t} > 0]$
  (`ntl_sum_area`);
- light above the threshold: $S^{T}_{it} = \sum_q c_{iq}\, f_q\, r_{p(q)t}\, \mathbf{1}[r_{p(q)t} > T]$
  (`ntl_sum_lit`);
- coverage-weighted lit and observed light pixels: $N^{w}_{it} = \sum_q c_{iq}\, f_q\, \mathbf{1}[r_{p(q)t} > T]$
  and $V^{w}_{it} = \sum_q c_{iq}\, f_q\, \mathbf{1}[\text{observed}]$ (`n_px_lit_w`, `n_px_valid_w`), in
  light-pixel equivalents; the whole-pixel counts of light pixels touching the unit, $|L_{it}|$ with
  $r > T$ and $|V_{it}|$, are also kept (`n_px_lit`, `n_px_valid`);
- mean radiance of lit land: $M_{it} = S^{T}_{it} / N^{w}_{it}$, undefined when no light pixel above $T$
  touches the unit (`ntl_mean_lit`);
- lit share: $\ell_{it} = N^{w}_{it} / V^{w}_{it}$ (`lit_share`);
- population-weighted mean radiance:
  $PW_{it} = \sum_q c_{iq}\, w_q \max(r_{p(q)t}, 0) \,/\, \sum_q c_{iq}\, w_q$ over all populated cells,
  dark ones counting as zero (`ntl_pw_mean`); and with each year's own weight,
  $PW^{TV}_{it} = \sum_q c_{iq}\, w_{qt} \max(r_{p(q)t}, 0) \,/\, \sum_q c_{iq}\, w_{qt}$, 2015–2024
  (`ntl_pw_mean_tv`).

Totals and the weighted means keep all positive light, because the light below $T$ still predicts the
benchmarks once the light above it is controlled for (decision D30). The mean and the lit share use the
coverage-weighted counts, so numerator and denominator weight border pixels alike. Version 1.0 divided
by whole-pixel counts, which biased the mean down by 4 % at the median and by more than 20 % in 6 % of
lit unit-years (corrected in v2.0; AUDIT.md, A3). On the 93 m sub-grid a border light pixel's light
goes to the side where its cells lie, instead of being split by Earth Engine's coverage weights on the
light grid (decision D36). Neither allocation double counts: unit totals add up to the national total
[PART-01].

Blank cells are licensed explicitly:
- a unit observed but with no light at all gets $S_{it} = 0$ (388 unit-years) [STR-06];
- $M_{it}$ is blank where no pixel above $T$ touches the unit (2,394 unit-years) [STR-05];
- no unit-year is unobserved.

Pixel area falls from north to south on this grid: the lit pixels of the northernmost units are
6.6 % larger than those of the southernmost [MEAS-07]. So $S^{A}$ rather than $S$ is the right total for
comparing levels across latitude; growth rates are identical.

### 3.4 Population series

- `pop_2024`: $\sum_q c_{iq} w_q$ on WorldPop's grid, constant over time. It is the denominator of
  $PW_{it}$. National total 12,326,588.92 [POP-01].
- `pop_wp`: the same sum for each WorldPop year 2015–2024, the weights of $PW^{TV}_{it}$. Its 2024 row
  equals `pop_2024` exactly [POP-10]. (Version 2.x summed the weight on the light grid and shipped the
  native sum separately as `pop_wp_native`; v3.0's `pop_wp` *is* the native sum.)
- `pop_census`: census counts interpolated geometrically between census dates, evaluated at 1 July,
  with $t$, $c_0$ and $c_1$ counted in days [POP-20]:

  $$P_i(t) = P_i(c_0)\left(\frac{P_i(c_1)}{P_i(c_0)}\right)^{\frac{t-c_0}{c_1-c_0}},$$

  with census dates 3 June 1992, 5 September 2001, 21 November 2012 and 23 March 2024. 1 July 2024 is
  extrapolated at the 2012–2024 rate.

### 3.5 Derived measures and diagnostics

- Light per person: $S_{it}/P_{it}$ for each population series (`ntl_pc`, `ntl_pc_census`,
  `ntl_pc_wp`).
- **Residential light** (v3.0): `ntl_sum_res` $= S_{it}(1 - n_{it})$, where the non-residential share
  $n_{it}$ (`nonres_share`) is the share of the unit's light, on the light grid, falling on pixels where
  GHS-POP R2023A places fewer than 0.5 residents. GHS-POP is built without night lights; the nearest
  5-year epoch is used.
- **Light diagnostics** (v3.0), from the audit's Earth Engine tables (§2.5):
  - `fire_excess_share`, the night-fire excess as a share of light, 2012–2024;
  - `gaia_imperv_px`, GAIA impervious surface, 1992–2018;
  - `month_n`, the number of monthly composites behind the annual value (12; 9 in 1992 and 2012);
  - `month_rse`, 2012–2024, the relative standard error of the annual value from its months,
    SD/(√n · mean), treating the months as independent draws. It is blank before 2012, because many
    reconstructed months are gap-filled copies (90 unit-years have twelve identical months), so their
    spread is not sampling precision [DIAG-02];
  - `flag_light_pc10`: light per census person above ten times the national level of the same year.
- `viirs_phase`: 0 before 2012, 1 for 2012–2016, 2 for 2017–2024, around the January 2017 input step
  (§5.2).
- Pure logarithms $\ln x$, missing at $x = 0$ (`lnp_*`), for growth rates.
- Logarithms $\ln(x + \varepsilon)$ with $\varepsilon$ one tenth of the measure's median positive
  value (`ln_*`), used by the anomaly detectors.
- Indicators for era (1992–2011 / 2012–2024) and for the partial years 1992 and 2012.

### 3.6 Anomaly flags

A companion notebook screens each unit's series for anomalies:
- one-year reversals beyond five robust standard deviations of the era's noise;
- structural breaks found by PELT (Killick et al., 2012; Truong et al., 2020);
- local spatial outliers (LISA; Anselin, 1995).

Each flag is tagged by what could explain it: the seam years, the January 2017 input step, a zero of
the measure within a year, low signal, small area, or the window edge. The panel carries per-unit-year
flag counts and a shortlist of 35 units whose VIIRS-era candidates three or more measures corroborate
[ANOM-01]. They are statistical leads, not explained events.

---

## 4. Variables

The panel has 60 variables [STR-02]:
- nine identifiers and unit types;
- five time and era indicators (year, era, VIIRS phase, the two partial-year flags);
- seven light measures: the fixed- and time-varying-weight means, total light (plain, area-weighted,
  above the threshold, residential) and the mean of lit land;
- four pixel counts and an observation share;
- four population variables: the fixed weight, the census series and how it was obtained, and
  WorldPop's yearly series;
- two areas;
- the lit share and three per-person measures;
- six light diagnostics;
- eleven logarithms;
- seven anomaly summaries.

[`DATA_GUIDE.md`](DATA_GUIDE.md) §7 has the full dictionary. Each variable's label, notes (construction,
units, missing values), source, formula and original column name are stored in the Stata file.

---

## 5. Credibility of levels and growth rates

We benchmark the light measures against data that share nothing with the satellite product: census
population, household electricity and household assets; SDSN Bolivia's municipal Atlas, including
metered residential electricity; and department GDP. The tests, and the rule each must pass, were
written down before they ran (`../AUDIT.md` §6.2). The validation notebook (`bolivia343_validation.ipynb`)
executes them.

**Inference.**
- Municipal regressions cluster standard errors on INE's 113 provinces, with Conley (1999)
  spatial-HAC errors at 50, 100 and 200 km and Moran's I of the residuals as checks.
- The nine-department GDP regressions use a wild-cluster restricted bootstrap with Webb weights (Cameron
  et al., 2008; Webb, 2023).
- Unit trends use Prais–Winsten estimation with a pooled AR(1) coefficient (Prais and Winsten, 1954).
- Partial correlations are tested by regressing one standardised residual on the other, with
  province-clustered errors (normal approximation); the slope equals the partial correlation.
- p-values are Holm-adjusted within each family of tests (Holm, 1979).

Logs are pure logs, so units without light drop out, and every sample is stated. **Light years:** 1993
stands in for the 1992 census, because 1992 is an anomalously low April–December year; 2013 stands in
for the 2012 census, because 2012 averages April–December only.

### 5.1 Levels

**Across municipalities, light tracks census population closely in the VIIRS era and loosely in the
reconstructed era.** The cross-sectional elasticity of total light to census population is 1.1–1.4
[LEV-03], and its fit rises over time [LEV-01, LEV-02, VAL-01]:

| census year | R², light of the census year | R², light of 1993 / 2013 | Spearman ρ, census year |
|---|---|---|---|
| 1992 | 0.32 | 0.36 | 0.55 |
| 2001 | 0.47 | | 0.64 |
| 2012 | 0.58 | 0.60 | 0.71 |
| 2024 | 0.73 | | 0.79 |

The residuals are spatially clustered (Moran's I 0.26–0.45, p = 0.001) [VAL-03]. The Conley standard
errors are 0.89–1.25 times the province-clustered ones [VAL-02], so the inference does not depend on
the error model.

**Net of size, light ranks development.** Light per census person and the population-weighted mean are
partially correlated with each benchmark, controlling for ln population and ln area, in 2001, 2012
and 2024 [VAL-04]:
- household electricity access: 0.46 to 0.62;
- the asset index: 0.56 to 0.70;
- the Atlas's multidimensional poverty, 2012 and 2024: −0.53 to −0.50;
- unsatisfied basic needs: −0.69 to −0.55;
- literacy: 0.31 to 0.41.

All 30 tests have a Holm-adjusted p below 0.001 (the largest 0.0003) [VAL-04]. Mobile base stations,
the one infrastructure benchmark, correlate at 0.27–0.31 in 2012 but at only 0.15 (Holm p 0.018) and
0.03 (0.63) in 2024 [VAL-05]. §5.6 extends these level tests to every Atlas indicator.

**Electricity access, directly.** The population-weighted mean ranks units by household electricity
access, with Spearman ρ 0.68 (1992), 0.77 (2001), 0.67 (2012) and 0.61 (2024), and R² between 0.36 and
0.48 [LEV-05, LEV-06]. With lit defined above 0.4 nW, the lit share is an access proxy of similar
strength (ρ 0.41–0.69) [LEV-07].

**Metered consumption.** Residential electricity use per person, from the national meter database, has
an elasticity of 0.51 (SE 0.06) to light per person in 2016 and 0.59 (0.10) in 2024. Spearman ρ is
0.42–0.67 across the two years and the two light measures [VAL-06].

**Departments.** Across the nine departments, light and real GDP correlate at 0.95–0.99 in every year
[LEV-08]. That is largely a size effect.

### 5.2 Growth

- **Municipal light growth is not a population-growth proxy.** Across municipalities, growth in light
  is unrelated to census population growth in every within-era window (R² ≤ 0.03, |ρ| ≤ 0.10)
  [GRO-01].
- **Within the VIIRS era, light growth carries real but weak signal.** The change in light over
  2013→2024 is set against the 2012→2024 change in each benchmark, with controls for the benchmark's
  initial level, initial light per person, ln population and ln area (329 units) [VAL-07]:
  - the asset index: partial r 0.21 for light per person (Holm p 0.0006) and 0.22 for the weighted
    mean (Holm p 0.22);
  - unsatisfied basic needs: −0.19 (Holm p 0.009) and −0.18 (0.32);
  - electricity access: 0.10 and 0.14, neither significant;
  - multidimensional poverty: no relation.

  An endpoint difference spans the January 2017 step (below). On fitted 2013–2024 trends with a dummy
  for 2017–2024 instead (328 units; not pre-registered), the correlations are of the same size, at most
  0.21 in absolute value, and only the weighted mean against assets is significant (0.21 [0.08, 0.34],
  Holm p 0.016) [VAL-28]. Which pairs reach significance thus depends on how the change is measured;
  that the signal is weak and right-signed does not.

  Without controls, the rank correlation of the change in electricity access with the change in light
  is 0.28 for the weighted mean and 0.41 for the lit share over 2012→2024, and 0.16 and 0.25 within
  the reconstruction (1992→2001) [GRO-02]. Metered consumption does not track light: the elasticity of
  its 2016→2024 change is 0.15 (SE 0.10, p 0.12) [VAL-06].
- **Department GDP cannot validate growth either way.** With department and year fixed effects and
  nine clusters, the elasticity of GDP to light (the department sum of `ntl_sum_area`) is 0.28 (SE
  0.15) for 1993–2011 and 0.33 (SE 0.26) for 2013–2024. The wild-cluster bootstrap p-values are 0.12
  and 0.49; for non-extractive GDP, 0.51 and 0.44 [VAL-08]. These magnitudes are of the order reported
  in the literature (Henderson et al., 2012), but nine departments cannot separate them from zero. The
  correlations of long differences across departments are 0.26 for 1992→2011 and 0.41–0.48 for the
  VIIRS era [GRO-05]. Extraction is the main wedge: Tarija's GDP fell between 2013 and 2024 while its
  light rose [GRO-06].
- **Noise.** A linear trend is fitted to each unit's log total light.
  - **Sample:** the units lit in every year of the window, 328 of 343 over 2013–2024 and 307 over
    1992–2011 [GRO-17]. The excluded units are the darkest; in the smallest fifth by lit area only 56
    (2013–2024) and 40 (1992–2011) of 69 remain. The noise figures for small units are therefore lower
    bounds.
  - **Residual standard deviation:** over 2013–2024 it is 0.27 in the smallest fifth of units by lit
    area and 0.10 in the largest. Over 1992–2011 the figures are 0.41 and 0.26 [GRO-07].
  - A difference between two single years is therefore distinguishable from noise only above about
    0.8 log points for small units, and 0.3 for large ones [GRO-09].
- **Trends: precise, but nearly all positive.** Prais–Winsten trends over 2013–2024 (pooled AR(1)
  0.38) are significant for 89 % of the 328 units in `ntl_sum_area`, but 97 % are positive. For the
  weighted mean the figures are 70 % and 91 % [VAL-09]. A common upward drift (below, and LED
  retrofits) makes trends significant without making them informative. Trend-based growth is the right
  estimator, but its validity rests on the benchmark tests above, not on its significance.
- **The January 2017 step.** In the dimmest fifth of units (by 2013–2016 lit radiance), total light
  rises a median 0.57 log points into 2017, against −0.11 to 0.25 in every other VIIRS year. EOG's own
  fire-masked annual product steps by 0.70 in the same year [VAL-10], so the step is upstream of this
  panel. It also lifts dim pixels across the 0.4 nW lit threshold, so the lit measures step in every
  unit: nationally the lit share rises 41 % and the mean lit radiance falls 25 %; the median unit's lit
  share rises 0.47 log points and its lit mean falls 0.18, against +0.07 and +0.01 in a typical year
  [STEP-03]. Control for `viirs_phase` with every light measure, or start VIIRS-era windows in 2017.

### 5.3 The 2011–2012 seam

The change of source is, nationally, a modest composition shift [SEAM-01]:

| 2011→2012 | Δ log |
|---|---|
| lit share (above 0.4 nW) | −0.140 (−13 %) |
| mean lit radiance | +0.226 (×1.25) |
| total light | +0.052 (+5 %) |
| population-weighted mean | +0.237 (+27 %) |

The national total barely moves, which is consistent with the source paper. (With any positive pixel
counted as lit, as in v2.x, the lit share fell 48 % and the mean lit radiance doubled: most of that was
faint reconstructed light below 0.4 nW.) But the shift depends strongly on how dim a unit was. By
quintile of 2011 population-weighted brightness, the median change in log total light into 2012 is
[SEAM-02, SEAM-03]:
- **+1.16** in the dimmest fifth (the 48 of its 69 units lit in both years);
- **−0.27** in the fourth (68 units);
- against 0.05–0.08 in a typical year.

Light per person behaves the same way (+1.15 and −0.28), and the population-weighted mean of the
dimmest fifth jumps by 5.4 log points, a median over the 36 units with a positive mean in both years;
on $\ln(x + \varepsilon)$, which keeps all 69, it rises 0.94 [SEAM-10]. For the lit share and the lit
mean only 6 of the dimmest fifth's units are lit in both years, too few for a median.

**No bridge survives its tests.** Three bridges were tried, each rescaling the reconstruction through
Chiovelli et al.'s harmonised DMSP series (`dmsp_like_econ`) across 2011→2013: a unit factor, a factor per
brightness quintile, and a shrunken unit factor. They were judged on held-out units [BRG-01–BRG-05]:
- The mapping fitted in 2013 predicts 2012 (R² 0.79, slope 0.94).
- No bridge improves the cross-seam correlation with census changes in electricity and assets.
- None can reach the dimmest fifth of units, where the seam is largest, because the DMSP series is zero
  there in 2013.

**No measure is comparable across 2011→2012 for a cross-section of municipalities.** Growth or
convergence regressions that span it manufacture convergence. We use within-era windows (2013–2024,
or 2012–2024; 1992–2011 only within itself), or era-specific unit effects.

### 5.4 Choice of logarithm

The $\ln(x + \varepsilon)$ transform uses a single $\varepsilon$ pooled over both eras. 40 % of
1992–2011 population-weighted values lie below it [LOG-03], and there it compresses growth. Over
1993→2011 (full years only), on the same 301 units positive in both years [LOG-04]:
- median annual growth is 0.038 on that scale, against 0.060 in pure logs;
- the β-convergence slope (annualised growth on the initial log level) is +0.001 on that scale (no
  convergence), against −0.013 in pure logs (convergence).

Growth and convergence results should therefore use pure logs, stating that zero-light unit-years drop
out.

### 5.5 Population denominators and weights

WorldPop and the census disagree substantially at the unit level:
- the national 2024 total is 8.5 % higher in WorldPop [POP-06];
- the ratio of WorldPop to the census is 0.52–1.89 across the central 90 % of units [POP-07];
- department totals differ by −46 % (Pando) to +48 % (Potosí) [POP-08];
- WorldPop's 2015–2024 change correlates only 0.18 with the census-based change [POP-09].

Per-person **levels** should therefore use census population (`ntl_pc_census`); per person and net of
urbanization, it ranks the Atlas's poverty measures (partial r −0.49 to −0.41) and household assets
(0.44 to 0.51) [VAL-14].

The population-weighted mean is less exposed: it is a ratio within a unit, so it depends on WorldPop's
settlement pattern inside each municipality, not on the unit's total. Two checks of that pattern:
- **Its night-light covariate.** A weight built without night lights (GHS-POP) ranks units almost
  identically (Spearman 0.98–0.99), but its weighted mean is a median 28–40 % higher, because it places
  people in brighter cells [VAL-15]. Compare `ntl_pw_mean` across units and over time, not as an
  absolute level.
- **Migration.** With each year's own weight (`ntl_pw_mean_tv`, 2015–2024), the weighted mean differs
  from the fixed-weight one by −3.1 % to +0.3 % (5th to 95th percentile of unit-years, 2015–2023;
  median −0.5 %) [POP-22].

### 5.6 The SDSN Atlas: 2012, 2024 and the change

The Atlas runs the same test on levels in 2012, on levels in 2024 and on the change between them, across
far more aspects of development than the census benchmarks [VAL-19–VAL-29]. The design was fixed before
it ran (`../AUDIT.md` §6.2, amendment 5):
- **Indicators:** the 67 of §2.4. Expected signs were fixed beforehand for 38 (+ better conditions,
  − deprivation), and none for the other 29.
- **Light** is averaged over each indicator's reference years, within 2012–2024.
- **Levels:** the partial correlation with ln light per census person and with ln `ntl_pw_mean`, net of
  ln census population and ln area, with the raw Spearman ρ beside it.
- **Change:** the partial correlation of the indicator's 2012→2024 change with the change in ln light,
  net of the indicator's and the light measure's starting levels, ln population and ln area.
- **Inference:** province-clustered p-values, Holm-adjusted within each comparison and light measure
  over the 67.

| 38 signed indicators (weighted mean / light per person) | 2012 | 2024 | change 2012→2024 |
|---|---|---|---|
| expected sign | 37 / 37 | 35 / 34 | 27 / 34 |
| expected sign and Holm p < 0.05 | 27 / 30 | 29 / 30 | 4 / 5 |
| median sign-aligned partial r | 0.38 / 0.34 | 0.39 / 0.33 | 0.10 / 0.11 |

- **Levels validate in both years.** No level association is significant with the wrong sign
  [VAL-20]. The census indicators carry most of the signal: with the weighted mean, 20 of 24 (2012) and
  21 of 24 (2024) have the expected sign and a significant association, at a median sign-aligned r of
  0.43 and 0.48; for the 14 administrative ones the counts are 7 and 8 (0.21 and 0.25) [VAL-21].
- **Changes barely do.** Most changes have the expected sign, but few can be told from zero, and they
  concern services and connectivity [VAL-25]:
  - with the weighted mean: internet access (+0.32), solid-waste collection (+0.31), and municipal own
    revenue and spending on waste (+0.20 each);
  - with light per person: adequate housing (+0.29), internet (+0.27), waste collection (+0.25), basic
    services (+0.16) and unsatisfied basic needs (−0.26).

  One change is significant with the wrong sign: children in the civil registry, −0.25 with the
  weighted mean [VAL-20]. Poverty, literacy and education rank with light in both years, but their
  changes do not follow it.
- **The IDS** correlates +0.53 (2012) and +0.49 (2024) with the weighted mean net of size (Spearman 0.65
  and 0.56). Its change correlates +0.08 (p 0.12) with the weighted mean and +0.16 (p 0.0003) with light
  per person [VAL-24].
- **Robustness.** With 2013 light for the 2012 references, the partial correlations move by a median
  0.008 (levels) and 0.009 (change) [VAL-27]. With fitted 2012–2024 trends (a dummy for 2017–2024) in
  place of the change in mean light, 30 and 34 changes have the expected sign, 4 and 1 are significant,
  and the median sign-aligned r is 0.09 and 0.07 [VAL-29].

### 5.7 The long run

- **Levels in the reconstruction.** Against the 1992 and 2001 censuses (light of 1993 and 2001), the
  reconstruction ranks population better than the DMSP series (ρ 0.60 and 0.68, against 0.51 and 0.63),
  and electricity a little worse (0.60 and 0.65, against 0.68 and 0.69). In the units where DMSP sees no
  light, it still ranks population (0.43, 0.38) but barely electricity (0.17, 0.12) [VAL-11].
- **Changes in the reconstruction** do not track the census. The partial correlation of the 1993→2001
  change in light with the 1992→2001 change in population is −0.04, and with the change in electricity
  access 0.11 (p 0.06) [VAL-12].
- **Gas flaring dominates the early 1990s.** Four gas-field units hold 26 % of national light in 1992,
  41 % in 1993 and 44 % in 1994, and less than 9 % from 2003 on. National light grows 0.40 log points
  into 1993, but 0.17 without them. Nationally, the light on pixels without residents is 32–38 % of all
  light in 1992–1994, 7 % in 2012 and 14 % in 2024 [VAL-13].

### 5.8 Summary

| use | assessment |
|---|---|
| cross-section levels, 2012–2024 | **credible**: R² 0.60 (2013) and 0.73 (2024) against population; net of size, partial r 0.46–0.70 with electricity and assets and −0.69 to −0.50 with poverty; metered use ρ 0.42–0.67; the Atlas: 34–37 of 38 signed indicators with the expected sign, 27–30 significant, in 2012 and in 2024 |
| cross-section levels, 1992–2011 | **loose**: R² 0.32–0.47; prefer 1993 to 1992 |
| unit growth, 2013–2024 | **precise, weakly validated**: partial r ≈ 0.2 with changes in assets and unmet needs, significant for one or two pairs; the Atlas's changes, median r 0.10, 4–5 of 38 significant; trends with a `viirs_phase` step, never endpoints |
| unit growth, 1992–2011 | **unvalidated**: changes track neither population nor electricity; gas flaring dominates 1992–1994 |
| anything spanning 2011→2012 | **not credible**: no bridge passes; era-specific unit effects only |
| department growth | **not testable** with nine departments (bootstrap p 0.12–0.51) |
| light per person and poverty | **credible in levels**, on census population |

---

## 6. Quality assurance

Version 3.0 is the result of a pre-registered audit (`../AUDIT.md` §6). It combined:
- **pre-registration:** every test was written down with its decision rule before it ran, and four
  dated amendments record what changed in the rules and why;
- **an independent fresh-eyes review**, verified finding by finding (R1–R7);
- **a desk audit** of every build script (B1–B12);
- **print-only Earth Engine probes** (P7–P12b);
- **an independent cold read** of the finished package, verified finding by finding (CR1–CR18,
  `../AUDIT.md` §6.7);
- **eight diagnostic tables** exported from Earth Engine (D1–D8, one cancelled), shipped so that every
  decision can be recomputed;
- **a re-export, with a regression gate against v2.1.**

The regression gate [CHG-01–CHG-08]:
- Every key, every identity column, `N_Valid` and both areas are identical to v2.1, `PWObsShare` agrees
  to its last binary digit (4.4 × 10⁻¹⁶), and only Uru Chipaya's unit type changed.
- Total light moves by −5.3 % to +9.3 % (1st to 99th percentile of unit-years): this is the sub-grid
  partition.
- The weighted mean moves by −62.7 % to +37.2 %: this is the native grid.
- Unit population moves by −2.0 % to +5.4 %, and the national total from 12,318,542.30 to
  12,326,588.92.
- The lit threshold blanks `Mean_NTL` in 2,394 unit-years, against 389.

The Stata build asserts every structural fact, and an independent Python script re-derives all 60
variables (78 of 78 checks pass). Every number in this text and in the data guide is recomputed from
the data files by the claims register (`CLAIMS.md`). Version 2.1's checks still hold: the clean-room
rebuild of everything downstream of Earth Engine (`REPLICATION.md`), and the re-read of INE's raw census
bases.

The probes of the v2.0 audit established the asset's identity (32-bit radiance, one grid, years
correctly attributed) and that 2012 and 1992 are April–December means. They also found that the sum
over units exceeds one reduction over the units' union by 0.3–0.6 % [EE-05], which v2.x read as
overlapping coverage weights. The v3.0 cold read refuted that reading: each unit's coverage-weighted
pixel count, times the cell area at its latitude, matches its own equal-area area to within −0.15 % to
+0.07 %, and 1.0000 over all 343 [PART-01]. So unit totals add up, and the union reduction is what falls
short (`../AUDIT.md` §6.7, CR5).

---

## 7. Limitations and recommended use

1. **Two sources, one seam.** 1992–2011 is a model-based reconstruction from DMSP-OLS, partly informed
   by land cover; 2012–2024 is VIIRS. Do not compare levels or measure growth across 2011→2012 in any
   measure (§5.3). Prefer 2013–2024 for VIIRS-era dynamics.
2. **Partial and anomalous years.** 1992 and 2012 are April–December means; over Bolivia these run
   1–6 % above full-year means. 1992 is moreover anomalously low, so start reconstructed-era growth in
   1993.
3. **The January 2017 step** in dim units' light is upstream processing, not activity (§5.2). It also
   makes the lit share and the lit mean step in every unit. Control for `viirs_phase` with every light
   measure.
4. **Non-residential light.** Gas flares, mines, industry, transport and the glow of towns on empty
   pixels are 7–38 % of national light, depending on the year (§5.7). Use `ntl_sum_res` and
   `nonres_share` beside `ntl_sum`, and `flag_light_pc10` for per-person work.
5. **The lit mean is composition-sensitive.** When dim pixels become lit, the mean falls even as total
   light rises: the lit radiance of the large cities falls over 2013–2024, most of it at the 2017 step.
   Changing lamps (LED) may add to it (QUALITY L26).
6. **Fixed weight.** The population-weighted mean uses 2024 settlement locations in every year: a
   fixed-weight index that cannot see migration. `ntl_pw_mean_tv` shows the difference for 2015–2024
   (§5.5).
7. **WorldPop vs census.** Use census population for per-person levels (§5.5).
8. **Small units.** Endpoint growth is noisy (§5.2), and light blooms across borders at this resolution.
   In 156 unit-years less than one pixel-equivalent of lit land lies inside the unit, so its lit mean
   is the radiance of a pixel mostly outside it [STR-07].
9. **Measured, not adjusted:** night fires (0.15–0.67 % of national light; `fire_excess_share`), and the
   rising VIIRS detection floor, which the 0.4 nW threshold keeps out of the lit measures.
10. **Boundary vintage.** All years use the 2025 boundaries and the 2024 unit list. Earlier years
    describe today's territories, not the municipalities that existed then.

`QUALITY.md` keeps the full register (L01–L26).

---

## 8. Reproducibility

`REPLICATION.md` gives the commands, the expected output and the last result for six levels:
- integrity (`SHA256SUMS`);
- the claims register;
- a one-command rebuild of everything downstream of Earth Engine;
- the census tables from INE's raw bases;
- the INE tables obtained by hand;
- the Earth Engine export, with the provenance of the shipped Earth Engine files and a fingerprint to
  compare a re-run against.

The build code ships with the data package (`code/`).

Rebuild order, all from `exports/ntl-popweighted-bolivia-adm3-viirs-like/` in the `gee` repository (`code/` in
the package):

1. `ntl-popweighted-bolivia-adm3-viirs-like.js` in the Earth Engine Code Editor (v3.0). It writes the panel CSV,
   the WorldPop series and the boundary files. The audit's diagnostic tables come from
   `tools/ee_diagnostics_bolivia343.js` (`inputs/ee_diagnostics/README.md`).
2. `build_bolivia343_benchmarks.py`. It reads the INE tables in `inputs/ine/` and the Atlas in
   `inputs/sdsn_atlas/`; the 2001 and 2012 bases are read with `tools/redatam_counts.py`.
3. `tools/build_light_diagnostics.py`.
4. `tools/build_anomaly_notebook.py`, with its narrative, then execute it. This writes the anomaly
   table.
5. `build_bolivia343_panel_dta.do` (Stata 16+, built with 19). It writes the `.dta`, the CSV twin, the
   codebook and the variable dictionary.
6. `check_bolivia343_panel_dta.py` (78 of 78 checks).
7. `tools/build_seam_bridge.py`.
8. `tools/build_validation_notebook.py`, with its narrative, then execute it.
9. `verify_bolivia343_claims.py`, which must report 0 FAIL.

Software: Google Earth Engine (JavaScript API, 2026-12-02); Python 3.10.13 with pandas 2.3.3, numpy
2.1.3, scipy 1.15.2, statsmodels 0.14.6, patsy 1.0.1, geopandas 0.14.1, libpysal 4.12.1, esda 2.7.0,
giddy 2.3.6 and ruptures 1.1.10 (all pins in `../tools/requirements-bolivia343.txt`); Stata/SE 19.0.

---

## 9. Citation and license

> Mendez, C. (2026). *Population-weighted nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 3.1]. Nagoya University.

Please also cite the sources: Cheng et al. (2026a, 2026b); Bondarenko et al. (2025); INE (1992, 2001,
2012, 2024, 2025); SDSN Bolivia (2025); Andersen and Argandoña (2026). The audit's DMSP-like reference
series is Chiovelli et al. (2026a, 2026b).

The panel is released under CC BY 4.0. Users must also respect the terms of the sources, read on
2026-12-02 (QUALITY L17):
- the Cheng et al. annual composites are CC BY 4.0 on their HKU Data Hub record;
- WorldPop is CC BY 4.0;
- the SDSN boundary file and the Atlas are CC BY 4.0, per the data license of SDSN's geo4bolivia
  observatory;
- INE's data are public; cite INE;
- Chiovelli et al.'s harmonised series, the audit's DMSP-like reference, is CC BY 4.0 on its Zenodo
  record (read 2026-12-03).
