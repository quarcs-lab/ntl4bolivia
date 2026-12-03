# Design decisions: Bolivia 343 DMSP-like population-weighted nighttime-light panel

**Dataset version 1.0 (2026-12-03).** This is the register of the choices that shaped the data set: what
was decided, by whom, why, and what it costs. Its purpose is to stop a later reviewer, human or AI, from
"fixing" a deliberate choice, and to show which choices are open to revision.

The panel is a twin of the VIIRS-like panel, version 3.1 (in the `gee` repository,
`exports/ntl-popweighted-bolivia-adm3-viirs-like/`; its data package is `data2026d-bolivia343-nlt-cheng2026`). It reuses that panel's machinery, units, weight and benchmarks, and changes the light source. The
VIIRS-like panel's own decisions D01–D47 are not repeated here. This file records what this twin decided,
and which inherited choices it relies on.

**Who decided:**
- **owner:** the data set's author (Carlos Mendez), in five recorded question rounds on 2026-12-03 before
  the work began, and in later answers on the same day;
- **build:** a rule of the build pipeline, adopted because a measurement or a pre-registered rule required
  it. The evidence is cited.

**How to change a decision.** An owner decision is reverted only with the owner's agreement. A build
decision is reverted only with a new measurement showing it wrong. Either way, record the change here (a new
row; never delete the old one), in `CHANGELOG.md`, and in `AUDIT.md` if a value changes.

Evidence refers to:
- `AUDIT.md` (§1 the pre-registered rules and their freeze record; §2 construction checks; §3 the test
  results; §4 findings);
- the validation notebook `bolivia343_dmsplike_validation.ipynb` (sections A–G) and the anomaly notebook
  `bolivia343_dmsplike_space_time_anomalies.ipynb` (sections 0–10);
- `QUALITY.md` (limitations L01–L24).

---

## 1. Scope and source

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D01 | **A full twin of the VIIRS-like v3.0 package**: the Earth Engine script with its courseware (README, PRIMER, EXERCISES, TRY ITs re-measured live), the panel CSV, a Stata `.dta` with codebook and an independent cross-check, the anomaly notebook, the validation notebook, a claims register, AUDIT / QUALITY / DECISIONS / METHODS / DATA_GUIDE / REPLICATION / CHANGELOG, a clean-room rebuild and an independent cold read | owner, 2026-12-03 | One documented, auditable data set per light source | The build reruns every step of the VIIRS-like package on a new source |
| D02 | **Light: `projects/ee-carlosmendez777/assets/dmsp_like_econ`**, which is the `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan's (2026) Zenodo release *Harmonized Nighttime Lights, 1992–2025* (doi:10.5281/zenodo.20558766, CC BY 4.0), uploaded unchanged | owner's statement, 2026-12-03 | The authors' preferred series: de-bloomed and top-coding corrected DMSP through 2013, VIIRS turned into DMSP-like values from 2014 | The provenance is the owner's statement; the file was not re-downloaded. Its integer type, grid and image count were measured (AUDIT §0, §2) |
| D03 | **Years 1992–2024 only.** The asset's 2025 image is dropped (`END = '2025-01-01'`) | owner, 2026-12-03 | The span matches the VIIRS-like panel and every benchmark | 33 years, 11,319 rows; 2025 is not in the panel |
| D04 | **The VIIRS-like panel's units and boundaries** (343 units of INE's 2024 list, SDSN Bolivia's 2025 limits, one unit list for all years, Uru Chipaya typed `indigenous_autonomy`) and **annual grain** | owner, 2026-12-03 (inherited: VIIRS-like D01, D02, D40) | One geography for both twins; the asset is annual | Earlier years describe today's territories (L17) |
| D05 | **The VIIRS-like v3.0 Earth Engine design, unchanged**: every reduction pinned to a source's own projection; light sums and coverage-weighted counts on WorldPop's 93 m sub-grid; the weighted mean on WorldPop's native grid; a fixed WorldPop R2025A 2024 weight and a time-varying mean for 2015–2024; population zero-filled outside the raster | owner, 2026-12-03 (inherited: VIIRS-like D06, D07, D33–D36) | Rules already audited, so the twin differs only by its light source | The population columns are identical to the VIIRS-like panel's (AUDIT §2); the panel task took 16 min and 59,853.88 EECU-seconds |
| D06 | **Two lit definitions.** The main one is DN > 0 (`n_px_lit`, `lit_share`, `ntl_mean_lit`). A stricter threshold, chosen by a pre-registered test aimed at the 2013→2014 switch, ships as extra columns (`*_t`) | owner, 2026-12-03 | DN > 0 is the convention of DMSP work and of the source paper; a strict set lets users test sensitivity | The strict threshold did not resolve the switch (D27, L03) |
| D07 | **Light above DN 63 ships as extra columns** (`n_px_gt63`, `ntl_sum_gt63`) | build proposal in the approved plan, not vetoed, 2026-12-03 | Raw DMSP saturates at 63, so this light exists only through the top-coding correction; its share says how much of a unit's light is modelled | Two more columns. They are zero everywhere in 2009 (L04) |

## 2. Tests and benchmarks

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D08 | **The 2013→2014 switch and 2009–2010 are tested under pre-registered rules.** A bridge or a fix ships only if it passes, and then only as extra columns. The main columns always keep the authors' values | owner, 2026-12-03 | An adjustment must earn its place out of sample; the authors' series stays intact | Nothing passed, so nothing ships (D28, D29) |
| D09 | **Yardsticks of the switch tests:** internal tests (placebo years, unit trends, census changes) plus two continuous VIIRS series, the VIIRS-like v3.1 panel (C, primary) and EOG's VNL v2 in Earth Engine (V, secondary). Not NOAA's per-satellite DMSP-OLS | owner, 2026-12-03 | C and V are continuous across 2013→2014; per-satellite DMSP adds no information about a VIIRS-era switch | C shares the Li and Zhou (2017) DMSP calibration with this series, so in the 2009–2010 tests it only attributes (AUDIT §1.7, item 2) |
| D10 | **Validation against the same benchmarks as the VIIRS-like v3.0 panel:** INE census population, household electricity and the household asset index (1992, 2001, 2012, 2024); INE department GDP; SDSN Bolivia's *Atlas ODS 2026* in 2012, in 2024 and for the change. **No** head-to-head comparison with the VIIRS-like panel, **no** test of the adjusted against the unadjusted series, **no** spatial-scale test | owner, 2026-12-03 | The twin is validated on its own terms, against benchmarks that share nothing with satellites | The documents report this panel's results only; the VIIRS-like panel appears as the machinery's origin and as yardstick C |
| D11 | **The VIIRS-like v3.0 protocol:** every decision rule written into `AUDIT.md` before its test ran; partial correlations net of size with province-clustered inference; Holm within each pre-registered family | owner, 2026-12-03 | The protocol that made the VIIRS-like audit credible | The rules were amended once, by an independent design review, before any test ran, and frozen in `gee` commit `87a6573` (AUDIT §1.7–§1.8) |
| D12 | **Diagnostics: all that apply.** Non-residential light (a new Earth Engine table N), a fire check for 2014–2024 (table F), GAIA impervious surface (copied from the VIIRS-like inputs), the gas-field check. No monthly precision: the series has no monthly release | owner, 2026-12-03 | The same screening as the VIIRS-like panel, where the source allows it | `fire_share`, `nonres_share`, `ntl_sum_res`, `gaia_imperv_px` ship; there is no `month_rse` |

## 3. Distribution

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D13 | **Own copies of every input, with SHA-256** (boundaries, INE census and GDP, the SDSN Atlas, the WorldPop series, GAIA) | owner, 2026-12-03 | The package must stand alone | The copies are byte-identical to the VIIRS-like folder's; the 62 frozen at the rule freeze are hashed together (`../inputs/README.md`) |
| D14 | **Names:** data folder `dmsp-like-via-bolivia343-boundaries/`; product files carry `dmsplike` (`ntl_popw_bolivia343_dmsplike_annual_panel.csv/.dta`); Stata variable names identical to the VIIRS-like panel's wherever the concept is the same; version 1.0 | owner, 2026-12-03 | Users can run the same code on both twins | A few VIIRS-like variables have no counterpart here (D24) |
| D15 | **Byte-identical shared files keep their VIIRS-like names**: the boundary GeoJSON, the WorldPop series and the five benchmark files | build, flagged in the approved plan, 2026-12-03 | They carry no light data; a new name would suggest a new content | Their names lack the `dmsplike` token; AUDIT §2 asserts their identity |
| D16 | **The VIIRS-like Stata conventions:** English labels, notes and characteristics; format 118 (Stata 14+); `mun_id` = numeric INE code; plain `.` for missing; a full CSV twin; CSV names kept in `char [csv_name]` | owner, 2026-12-03 (inherited: VIIRS-like D25) | Same as the VIIRS-like panel | — |
| D17 | **Publish to a new private package repository**, `quarcs-lab/data2026e-bolivia343-nlt-chiovelli2026`. Ask the owner before creating it and before every commit and push | owner, 2026-12-03 | A self-contained package for reviewers | — |
| D18 | **The paper's text copy** (`docs/chiovelli2026.md`) is committed in `gee` and shipped in the package's `docs/` | owner, 2026-12-03 | The source's construction is documented next to the data | — |
| D19 | **License CC BY 4.0; credit "Mendez (2026), Nagoya University", with no URL** while the repositories are private | owner, 2026-12-03 (inherited: VIIRS-like D28) | — | Add a URL or DOI when the package becomes public |
| D20 | **The owner's earlier Code Editor app** on this asset is reference only: not changed, not added to the repository | owner, 2026-12-03 | — | Its label "DN 0–63" does not describe this asset, whose values exceed 63 by design (L10) |
| D21 | **The VIIRS-like panel's citation of this source** is a documentation release numbered **3.1**, not 3.0.1, per its MAJOR.MINOR protocol | owner, 2026-12-03 | The VIIRS-like audit used this asset as a reference and had left its provenance open | VIIRS-like CHANGELOG 3.1 |

## 4. Construction

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D22 | **Values stay in digital numbers (DN).** `ntl_sum` is DN × pixels, `ntl_sum_area` DN × km², the means are DN. No conversion to radiance | build, 2026-12-03 | The source publishes DN; any radiance mapping would be a model of ours | Levels have no physical unit (L09) |
| D23 | **`ntl_sum_lit` equals `ntl_sum` by construction** (lit = DN > 0 is all positive light). The column is kept so the schema matches the VIIRS-like panel's; the Stata build asserts the equality | build, 2026-12-03 | Same code runs on both twins | A redundant column |
| D24 | **Era coding: `era` = 1 for 1992–2013 (DMSP), 2 for 2014–2024 (VIIRS-derived).** No partial-year indicator, because every composite is a full year. The VIIRS-like variables with no counterpart are dropped: its VIIRS-phase and partial-year indicators, its monthly-precision diagnostics and its fire-excess share. They are replaced by `vnl_phase` (D30) and `fire_share` (D32) | build, 2026-12-03 | The source has two instruments and no partial year | 65 variables |
| D25 | **One nesting bound needs a tolerance of 1e-8, not 1e-12:** `ntl_sum_lit_t ≤ ntl_sum`. In Colcapirhua every lit pixel is strictly lit, so both sums cover the same pixels, yet the two Earth Engine reductions differ by up to 4.2e-9 (relative) in 10 unit-years | build, 2026-12-03 | Floating point, not a different pixel set (AUDIT §2) | The bound in the Stata build and in the cross-check is 1e-8 (L16) |
| D26 | **The VIIRS-like anomaly detectors, unchanged:** `ln(x + ε)`, era-specific robust noise scales, one-year reversals at robust z > 5 with an effect ≥ 25 %, PELT with a 6·σ²·ln T penalty, the `window-edge` tag, per-person light on census population. Adapted only in the eras (DMSP, VIIRS-derived), the windows (1992–2024, 1992–2013, 2014–2024) and the context tags (`switch` for 2013–2015, `sensor-2009` for 2008–2011, `system-step` for 2016–2018) | build, pre-registered (AUDIT §1.5) | Comparable screening on both twins | 4,622 flag rows, 723 candidates, a shortlist of 56 units (anomaly notebook §9) |

## 5. The pre-registered audit

Every row below applies a rule written into `AUDIT.md` §1 before its test ran, and frozen in `gee` commit
`87a6573`, or brings the code back to such a rule. D38–D41 came after the claims register and the
independent cold read found the code departing from the frozen text; each is in the deviation log of
`AUDIT.md` §1.8. D41's sensitivity is the one result here that no rule asked for, and it decides nothing.

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D27 | **Strict threshold T = 9 (DN > 9),** chosen by PT1's fallback | build (rule PT1), 2026-12-03 | No candidate T in 1–10 passed all three conditions; the fallback takes the T with the smallest standardised national change (\|z\| = 0.04) | Documented as **not** resolving the switch (AUDIT §3; L03) |
| D28 | **No bridge across 2013→2014** | build (rule PT2), 2026-12-03 | The detection gate did not fire: among the 185 bridgeable units (lit in all four anchor years in both this series and the yardstick) the median Δln total light into 2014 is 0.017, inside its prediction interval [−0.161, 0.296], and the dim-to-bright tercile gap, 0.518, inside [−0.883, 1.176]. By rule no candidate was tested | The lit measures are not comparable across the switch, and unit totals shift by brightness (dimmest tercile +0.418, brightest −0.100); the gap's interval is wide because of one placebo pair (D41; L02) |
| D29 | **No fix of 2009 or 2010** | build (rule PT3), 2026-12-03 | dip09, step10 and spike10 lie inside their prediction intervals, in both versions | 2009 keeps its missing top-coding correction (L04) |
| D30 | **`vnl_phase` ships** (0 = 1992–2013, 1 = 2014–2016, 2 = 2017–2024), and the anomaly notebook's `system-step` tag is on | build (rule VT-F), 2026-12-03 | In the dimmest fifth (40 units) the median Δln weighted mean into 2017 is 0.242, outside [−0.093, 0.136]; the lit share's 0.387 lies outside [−0.145, 0.236] | Users control for it in VIIRS-derived-era work (L06) |
| D31 | **Residential totals are reported:** `ntl_sum_res` and `nonres_share` ship, and national and department statistics are reported on both totals | build (rule PT5), 2026-12-03 | Non-residential light reaches 12.8 % of national light in 2024 and moves Potosí's share by 1.53 points: material | The validation notebook's B2 and D3 carry both totals (L07) |
| D32 | **`fire_share` ships, and no value changes** | build (rule PT4), 2026-12-03 | Removing fire-touched light moves a year's rank correlation by up to 0.025, so the verdict is "not excluded". The share is an upper bound: the series' VIIRS input already removes fires | `fire_share` is a screening variable, not a correction (L08) |
| D33 | **Clarifications c1 and c2 of PT3,** written into the test script before it first ran: c1, a statistic qualifies when either of its two versions lies outside its prediction interval in the artifact's direction; c2, F2's census test uses the 98.3 % interval of PT2-T2 | build, 2026-12-03 | The frozen text did not say how the two versions combine, nor F2's level | Neither mattered: nothing qualified, and F2 never ran (AUDIT §1.8, deviation log 2) |
| D34 | **Clarification c3, and a print-only probe:** "units with any pixel ≥ 55 DN" (amendment 1, item 2) are units whose maximum DN is ≥ 55 in some year 2007–2012. No exported table holds that maximum, so a print-only Code Editor run of `../tools/ee_probe_dmsplike_max55.js` read it (17 units) | build, 2026-12-03, after the first run of the seam tests | The separate report the rule asks for; it decides nothing | Added after that run's results had been read; the re-run left every other entry of the report byte-identical (AUDIT §1.8, deviation log 4) |
| D35 | **The Atlas reference years are clamped to 2012–2024**, as the frozen rule says (2011 → 2012, 2025 → 2024), and then kept on one side of the switch | build, 2026-12-03 | The builder first clamped to 1992–2024; one indicator's 2025 reference year left an empty sample and stopped the first execution before any Atlas statistic existed | Nothing was read before the fix (AUDIT §1.8, deviation log 6) |
| D36 | **Two interpretations in the anomaly notebook:** the spatial change detectors use the two era windows, 1992→2013 and 2014→2024; the low-signal set of the 2024 LISA level comes from the 2014–2024 window | build, 2026-12-03 | The frozen rules list the windows but not which detector uses which; both choices parallel the VIIRS-like notebook | Recorded in the notebook's code (AUDIT §1.8, deviation log 7) |
| D37 | **PT5's consequence was implemented after PT5 ran:** the validation notebook's B2 (department GDP) and D3 (national growth, department shares) report residential light beside all light | build, 2026-12-03 | The rule says "if material, report both totals" | Done before the validation narrative was written (AUDIT §1.8, deviation log 5) |
| D38 | **Holm runs within each pre-registered family and sample;** B1-DMSP pools its two windows (1992→2001, 2001→2012) | build, 2026-12-03, after the claims register found it | The first execution adjusted within each window, while `../AUDIT.md` §1.5 and the builder name the growth families by era | Only B1-DMSP's adjusted p-values rise; the weighted mean with Δ electricity over 1992→2001 goes from 0.003 to 0.007 and stays significant (AUDIT §1.8, deviation log) |
| D39 | **The Holm families follow the frozen benchmark lists.** A2 is electricity, assets, unmet basic needs and multidimensional poverty; the growth families are electricity, assets, unmet basic needs and ln population. The benchmarks the code had inherited from the VIIRS-like implementation are reported as families of their own: the asset index without TV, literacy and mobile base stations (A2x), and multidimensional poverty for growth (B1x) | build, 2026-12-03, after the independent cold read | The frozen text lists the benchmarks explicitly; the inherited, longer lists changed the families' size | One verdict changes: light per person with Δ unmet basic needs over 2014→2024 clears Holm (0.039; 0.050 with poverty in the family). Both values are reported (AUDIT §1.8, deviation log) |
| D40 | **The pre-registered fixed samples and lit-indicator families that had not run now run:** A2 and A3 on the units lit in every compared year, E1 on the 215 units lit in 2012 and 2024, and the lit indicator (DN > 0; DN > 9) as its own Holm family for growth (B1c) and for light per person (E1b) | build, 2026-12-03, after the independent cold read | Amendment 1, item 4 asks for them; the first implementation left them out | No verdict changes. Becoming lit at DN > 0 tracks Δ electricity over 1992→2001 (0.28), and nothing else in B1c; in E1b, DN > 0 ranks poverty and assets in 2012 but not in 2024, DN > 9 in both years (AUDIT §1.8, deviation log) |
| D41 | **PT2's report gains three entries; the decision is unchanged:** the tercile medians behind the gap; a sensitivity, not pre-registered, of the gap's interval without its widest placebo pair; and clarification c4, that "bridgeable" also requires the yardstick C > 0 in the anchors, which the bridge factor needs | build, 2026-12-03, after the independent cold read | The rule's text defines bridgeable units by this series alone, which the code did not match (Mapiri drops out), and "no break in totals" overstated what the gate shows | On the 186 units the text defines, the gate gives the same answer (median 0.014, gap 0.471, interval [−0.89, 1.19]). Without the 2005→2006 placebo pair the gap's interval is [−0.384, 0.413], and the observed gap, 0.518, would lie outside it (AUDIT §1.8, deviation log) |
