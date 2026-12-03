# Quality statement and limitations register: Bolivia 343 population-weighted nighttime lights

**Dataset version 3.1 (2026-12-03; documentation only, values as in 3.0).** This document states, in one place:
- how good the data are;
- what they can and cannot be used for;
- every known limitation, with its evidence and its status.

It is written for external reviewers and for whoever audits the next version, human or AI.

**Bracketed IDs are evidence:**
- `[LEV-01]` and the like are claims in `CLAIMS.md`. Each one is recomputed from the shipped files by
  `verify_bolivia343_claims.py`, or recorded with its source when it was measured in Earth Engine.
- `[A3]` and `[P2]` are findings and probes in `AUDIT.md`.
- `[D07]` is a decision in `DECISIONS.md`.

The paper-ready version of §2 is `METHODS.md` §5–§7.

---

## 1. Fitness for use

| use | verdict | evidence |
|---|---|---|
| Cross-sectional **levels**, 2012–2024 | **credible** | R² 0.60 (2013) and 0.73 (2024) against census population [VAL-01]; net of size, partial r 0.46–0.70 with electricity and assets and −0.69 to −0.50 with poverty [VAL-04, VAL-18]; metered electricity use, Spearman 0.42–0.67 [VAL-06]; the SDSN Atlas: of 38 signed indicators, 37 have the expected sign in 2012 and 34–35 in 2024, 27–30 of them significant, median sign-aligned partial r 0.33–0.39 [VAL-20] |
| Cross-sectional levels, 1992–2011 | **indicative** | R² 0.32–0.47 against population [LEV-01]; electricity ρ 0.68–0.77 [LEV-05]; where DMSP sees no light, the reconstruction barely ranks electricity (ρ 0.12–0.17) [VAL-11] |
| Unit-level **growth**, 2013–2024 | **precise, weakly validated**: use fitted trends with a `viirs_phase` step | partial r ≈ 0.2 with changes in assets and unmet basic needs; with province-clustered errors and Holm, one or two pairs are significant, and which ones depends on endpoints or fitted trends [VAL-07, VAL-28]; the Atlas's changes: 27–34 of 38 right-signed, 4–5 significant, no better on trends [VAL-20, VAL-29]; Prais–Winsten trends significant for 89 % of the 328 units lit every year, but 97 % positive [VAL-09]; residual SD 0.10–0.27 [GRO-07]; endpoint noise 0.3–0.8 log points [GRO-09]; the January 2017 step [VAL-10, STEP-03] |
| Unit-level growth, 1992–2011 | **unvalidated** | changes track neither census population nor electricity [VAL-12]; residual SD 0.26–0.41 [GRO-07]; gas flaring dominates 1992–1994 [VAL-13]; the convergence sign depends on the log transform [LOG-04] |
| Anything that spans **2011 → 2012** | **not credible** without era-specific unit effects | brightness-dependent jumps of about one log point [SEAM-02], [SEAM-04]–[SEAM-08]; no bridge passes its tests [BRG-01] |
| Department-level growth | **not testable** with nine departments | wild-bootstrap p 0.12–0.51 [VAL-08]; long-difference r 0.26 and 0.41–0.48 [GRO-05] |
| Per-person levels with WorldPop (`ntl_pc`, `ntl_pc_wp`) | **not credible unit by unit** | WorldPop / census 0.52–1.89 (5–95 %) [POP-07]; departments −46 % to +48 % [POP-08] |
| Per-person levels with the census (`ntl_pc_census`) | **credible**, and preferred | net of urbanization, partial r −0.49 to −0.41 with poverty and 0.44–0.51 with assets [VAL-14] |
| Light growth as a **population-growth** proxy | **no** | R² ≤ 0.03 in every within-era window [GRO-01] |

---

## 2. Quality dimensions

### 2.1 Completeness

- 343 units × 33 years = 11,319 rows, strongly balanced, no duplicate keys [STR-01].
- No unit-year is unobserved: `n_px_valid > 0` everywhere [STR-05].
- **Missing by definition, and only there:**
  - `ntl_mean_lit` in the 2,394 unit-years where no pixel exceeds the 0.4 nW lit threshold [STR-05];
  - pure logs where the measure is 0 (388 unit-years for `ntl_sum`; 696 for `ntl_pw_mean`) [STR-06],
    and `ln_ntl_mean_lit` where `ntl_mean_lit` is missing;
  - `pop_wp`, `ntl_pw_mean_tv`, `ntl_pc_wp` and `lnp_ntl_pc_wp` before 2015 (WorldPop's series
    starts in 2015);
  - the light diagnostics outside their source's years (`fire_excess_share` and `month_rse` before
    2012, `gaia_imperv_px` after 2018), and where the unit has no light on the light grid
    (`nonres_share` and `ntl_sum_res` in 389 unit-years, 2 of them with a positive total;
    `fire_excess_share` and `month_rse` in 83 VIIRS-era unit-years, the same 83) [DIAG-01, DIAG-02].
- No Earth Engine column has a blank outside these definitions [STR-05].

### 2.2 Internal consistency

Three independent layers assert the structure, so a broken invariant stops a build instead of shipping:

| layer | what it asserts | where |
|---|---|---|
| Earth Engine MUST-prints | one grid for all 33 images; unique keys; non-null fields; the population chain conserves; the native-grid weight total; the time-varying weight equals the fixed one in 2024; the yearly WorldPop series reproduces the weight exactly | `ntl-popweighted-bolivia-adm3-viirs-like.js`, every Run |
| Stata build | 60 `assert` statements: row counts, constancy within units, the v3.0 mean identity, the lit threshold, census, diagnostics and anomaly merges, `datasignature`, format 118 | `build_bolivia343_panel_dta.do` |
| Python cross-check | re-derives all 60 variables from the source CSVs: **78 of 78 checks pass** | `check_bolivia343_panel_dta.py` |

**Further invariants in the claims register:**
- constant within units [STR-10];
- `pw_obs_share` = 1 [STR-11];
- the v3.0 mean identity, `ntl_mean_lit = ntl_sum_lit / n_px_lit_w` above 0.4 nW [STR-16];
- era coding [STR-13];
- the log definitions [LOG-02].

### 2.3 Construction accuracy

**The v3.0 audit** [AUDIT.md §6] was pre-registered: every test was written down with its decision rule
before it ran. It combined a fresh-eyes independent review, a desk audit of every build script,
print-only Earth Engine probes and eight diagnostic tables. Four changes of value followed:
- lit = radiance above 0.4 nW, the VIIRS detection floor [D29];
- light summed on WorldPop's 93 m sub-grid [D36];
- the weight and the weighted mean on WorldPop's native grid [D33];
- Uru Chipaya typed from INE's list [D40].

Several things were tested and, by rule, left unchanged: fires (not material), the seam (no bridge
passed), the weight year, and the reconstruction.

**Regression gate, v2.1 → v3.0** [CHG-01–CHG-08]:
- every key, every identity column, `N_Valid` and both areas are identical to v2.1, and `PWObsShare` agrees
  to its last binary digit (4.4 × 10⁻¹⁶);
- the changed columns move by the amounts in `METHODS.md` §6.

**Earlier versions.** The v2.0 audit fixed one value defect, the border bias of `ntl_mean_lit` and
`lit_share` (low by 4 % at the median) [A3, MEAS-03]. v2.1 corrected the documentation only
(`AUDIT.md` §5).

### 2.4 External validity: the benchmarks

All benchmarks are independent of the satellite data: census population, household electricity and a
household asset index; SDSN Bolivia's municipal Atlas, every indicator that measures the municipality
(38 from the censuses, 29 from administrative records, including metered residential electricity);
and department GDP [D43, D45]. The Atlas's composite index (IDS) is reported beside them, not counted
among them, because some of its inputs are satellite-based. The results are in §1. Three consequences:
- **Levels are good, growth rates are weakly validated.** Light tracks how big, how electrified and
  how well-off a municipality is, also net of size, in 2012 and in 2024 alike [VAL-20]. Its VIIRS-era
  growth correlates with changes in assets and unmet needs at about 0.2 [VAL-07, VAL-28], and with
  changes in the Atlas indicators at a median 0.10 [VAL-20], but not with population growth [GRO-01]
  or with metered consumption [VAL-06]. All inference is province-clustered (113 provinces).
- **The reconstructed era (1992–2011) is weaker on every benchmark** than the VIIRS era, and its
  changes are unvalidated [VAL-12]. Part of its spatial detail comes from land cover (Landsat reflectance,
  impervious surface), which is an input to the reconstruction model [L02].
- **Department GDP has no power** with nine departments [VAL-08].

### 2.5 Temporal comparability

- **The 2011 → 2012 seam is a change of source.**
  - Nationally, with lit = above 0.4 nW, it is a modest composition shift: lit share −13 %, mean lit
    radiance ×1.25, total light +5 % [SEAM-01].
  - Unit by unit it depends on brightness. The dimmest fifth jumps +1.16 log points in total light
    and the fourth fifth falls −0.27 [SEAM-02].
  - Documented, not bridged: no bridge passed its out-of-sample tests [D20, D37, BRG-01].
- **The January 2017 step.** Dim units' total light steps up into 2017 by a median 0.57 log points,
  and EOG's own product steps too [VAL-10]. Lifted across the 0.4 nW threshold, dim pixels make the
  lit share and the lit mean step in every unit (+41 % and −25 % nationally) [STEP-03].
  `viirs_phase` marks it [L25].
- **Partial years.** 1992 and 2012 average April–December only. Such a mean runs 1–6 % above the
  full-year mean over Bolivia [EE-03]. 1992 is moreover anomalously low [L03].
- **Detection floor.** Within the VIIRS era the smallest positive annual value rises, to the 0.4 nW
  bin by 2022 [A6-08, VAL-16]. The lit measures count only light above 0.4 nW, which keeps the floor's
  drift out of them [D29], though not the January 2017 step (L25).

### 2.6 Spatial accuracy

- **Border pixels.**
  - Light is summed on WorldPop's 93 m sub-grid, so a border pixel's light goes to the side where its
    cells lie [D36].
  - **Unit totals add up.** Each unit's coverage-weighted pixel count, times the area of a cell at its
    latitude, equals its equal-area area to within −0.15 % to +0.07 %, and 1.0000 for all 343 together
    [PART-01]. So neighbours do not double count shared border pixels. Unit totals exceed one reduction
    over the units' union by 0.3–0.6 % [EE-05], but that is the union reduction falling short: v2.x read
    it as an overlap, and the v3.0 cold read corrected that reading (`AUDIT.md` §6.7, CR5).
  - In 156 unit-years less than one pixel-equivalent of lit land lies inside the unit [STR-07].
- **Small units.**
  - Population is summed on WorldPop's own grid, so no unit's headcount is resampled [D33].
  - Light blooms across borders at ~460 m resolution.
- **Pixel area.** Pixels are 0.211 km² in the north and 0.197 km² in the south [MEAS-01]. `ntl_sum`
  therefore tilts levels by 6.6 % [MEAS-07]; `ntl_sum_area` removes the tilt [D11].
- **Boundaries.** One 2025 boundary set and the 2024 unit list for all years [D01, D02].

### 2.7 Provenance and reproducibility

- **Earth Engine files.** The v3.0 Earth Engine files were exported on 2026-12-02 by the script whose
  comment-stripped code has SHA-256 `c8af09f3…0554125` [EE-21] (`REPLICATION.md` §6).
- **Downstream rebuild.** Every file downstream of Earth Engine is rebuilt from scratch by
  `../tools/replicate_downstream.sh`; the last result is in `REPLICATION.md` §5.
- **Checksums.** Every shipped file has a SHA-256 in `SHA256SUMS`.

---

## 3. Limitations register

**Status codes:**
- **documented:** known, quantified where possible, not changed by decision;
- **mitigated:** a variable or rule removes most of it;
- **untested:** the effect has not been measured.

| id | limitation | affects | size, direction | evidence | what users should do | status | test that would settle it |
|---|---|---|---|---|---|---|---|
| L01 | **Two sources joined at 2012**: DMSP-based reconstruction 1992–2011, VIIRS 2012–2024 | every light measure; any comparison across 2011→2012 | brightness-dependent: +1.16 (dimmest fifth) to −0.27 log points in `ntl_sum`; +5.4 in `ntl_pw_mean`; no bridge reaches the dimmest fifth | SEAM-01–09, BRG-01–05, A1 | stay within an era, or use era × unit effects | documented (D20; confirmed by test, D37) | — |
| L02 | **The reconstructed era is model output**, partly informed by land cover; noisier than VIIRS, and its changes are unvalidated | 1992–2011 | levels R² 0.32–0.47 vs 0.58–0.73; residual SD 0.26–0.41 vs 0.10–0.27; 1993→2001 changes track neither census population (partial r −0.04) nor electricity (0.11, p 0.06). Against `dmsp_like_econ` it ranks population better (ρ 0.60 vs 0.51 in 1993) and electricity a little worse (0.60 vs 0.68) | LEV-01, GRO-07, VAL-11, VAL-12, A6-14, A6-15 | treat 1992–2011 as indicative; avoid regressing it on urban extent | documented (PR7, D38) | — |
| L03 | **Partial years**: 1992 and 2012 are April–December means; 1992 is moreover anomalously low | `partial_year == 1` rows; growth measured from 1992 | an April–December mean is 1–6 % above the full-year mean; the median unit's total light rises 0.21 log points into 1993, against 0.04 in a typical reconstructed year | EE-03, EE-04, A5, AUDIT §6.3 R3 | exclude them from growth windows (`partial_year == 0`); start reconstructed-era growth in 1993 | documented | compare April–December of 1992 and 1993 month by month (QUALITY §4) |
| L04 | **Fixed weight**: `ntl_pw_mean` weights every year by where people lived in 2024 | `ntl_pw_mean`, `ln(p)_ntl_pw_mean`, `ntl_pc` | small for trends: under a fixed 2020 or 2015 weight, 0 of 328 trends 2013–2024 move by more than one SE (median \|Δ\|/SE 0.006 and 0.010); the time-varying weight differs from the fixed one by −3.1 % to +0.3 % (5th–95th percentile of unit-years, 2015–2023) | A6-07, POP-22, D07, D34, D35 | read it as a fixed-weight index; `ntl_pw_mean_tv` (2015–2024) shows reallocation; use `ntl_pc_census` for changing populations | mitigated (v3.0: D34, D35) | — |
| L05 | **WorldPop disagrees with the census** unit by unit | `pop_2024`, `pop_wp*`, `ntl_pc`, `ntl_pc_wp` | national +8.5 %; units 0.52–1.89; departments −46 % to +48 %; growth correlation 0.18 | POP-06–09, A8 | per-person measures on `pop_census` | mitigated (`pop_census`, D13) | — |
| L06 | **WorldPop's settlement pattern, and its night-light covariate**: R2025A lists night-time lights among its covariates, so the weight is partly built from light | `ntl_pw_mean` | no sign that it inflates the weighted mean: a GHS-POP 2020 weight (no night-light covariate) ranks units almost identically (ρ 0.989 and 0.984) and gives a **higher** mean, median +0.336 log points in 2013 and +0.338 in 2024. GHS-POP differs from WorldPop in more than that covariate, so the comparison bounds the problem without isolating it | A6-05, AUDIT §6.3 R6 | prefer rank- and change-based uses of `ntl_pw_mean`; quote the GHS-POP comparison in robustness checks | documented (v3.0) | — |
| L07 | **Small units and border pixels** | units under ~100 km², `ntl_mean_lit`, endpoint growth | 156 sliver unit-years (lit land under one pixel-equivalent); endpoint noise 0.8 log points in the smallest fifth, a lower bound because the 15 units dark in some VIIRS year are left out | STR-07, GRO-09, GRO-17 | drop sliver unit-years; use trends | documented | — |
| L08 | **Border allocation**: how a light pixel on a shared border is split between neighbours (v2.x read the units' excess over one union reduction as overlapping coverage weights) | unit totals of border units | no double counting: coverage-weighted counts match each unit's own area (−0.15 % to +0.07 %; 1.0000 in total), so the 0.3–0.6 % excess over the union is the union reduction falling short. The 93 m sub-grid moves 56 of 339 lit units by more than 1 % in 2024 (−9.4 % to +5.0 %); which allocation is closer for them is untested | PART-01, EE-05, EE-19, A9, A6-17, D36 | unit totals may be added up | documented (v3.0 cold read, CR5) | compare both allocations with an exact polygon–pixel intersection for the 56 units (§4) |
| L09 | **Population resampling to the light grid** moved small units' headcounts | v2.x `pop_2024`, `pop_wp` | v2.x: −7.8 % to +14.4 %, and the weighted mean −62.7 % to +37.2 % (1st–99th percentile of unit-years) | A6-06, A7, CHG-03 | — | resolved (v3.0: D33, population and the weighted mean on WorldPop's native grid) | — |
| L10 | **Pixel-area tilt** of `ntl_sum` | `ntl_sum` levels across latitude | 6.6 % north–south; ranks barely move (ρ 0.99994) | MEAS-02, MEAS-07, A6 | `ntl_sum_area` for level comparisons | mitigated (D11) | — |
| L11 | **`ln(x + ε)` compresses dim growth** | `ln_*` variables, 1992–2011 | 1993→2011, same 301 units: median growth 0.038 vs 0.060; β-slope +0.001 vs −0.013 | LOG-03, LOG-04, A2 | use `lnp_*` for growth and convergence | mitigated (D19) | — |
| L12 | **Rising detection floor** within the VIIRS era | `lit_share`, `n_px_lit*`, `ntl_mean_lit`; dimly, `ntl_sum` | the department-level 1st percentile of positive light reaches the 0.4 nW bin by 2022; light at or below 0.4 nW is 2.79 % of national light in 2016 and 1.99 % in 2024, but 50.8 % and 17.7 % of lit pixel-equivalents | A6-08, A6-09, AUDIT §6.5 PR1 | v3.0's lit measures count only radiance > 0.4 nW (D29); `ntl_sum` still carries the faint light, which predicts the benchmarks (D30): use `ntl_sum_lit` for a floor-free total | mitigated (v3.0: D29, D30) | — |
| L13 | **Non-residential light: gas fields, flares, mines, transport, and glow spilling onto empty land**; night fires | every light total; national and department aggregates above all in 1992–2000 | light on pixels with no GHS-POP residents is 37.8 % of national light at its 1994 peak, 7.0 % in 2012 and 14.3 % in 2024, and moves a department's share by up to 6.0 points; four hydrocarbon units hold 25.9–44.1 % of national light in 1992–94. Night-fire excess is 0.15–0.67 % of national light (not material) | A6-01, A6-12, A6-16, AUDIT §6.3 R1 | report aggregates on both `ntl_sum` and `ntl_sum_res`; drop or flag `flag_light_pc10` unit-years in per-person work; `fire_excess_share` marks gas-flaring unit-years | mitigated (v3.0: D31, D39) | — |
| L14 | **Boundary vintage**: 2024 units for every year | all years before 2024 | units created after 1992 are carried back as territories | D01, D02 | describe results as "today's territories" | documented | — |
| L15 | **Census harmonisation** | `pop_census` 1992; electricity 1992 and 2001; 2024 extrapolation | 1992 counts of split units rest on 2001 shares; four question wordings; 2024 is 100 days beyond the census | D14–D16, METHODS §2.4 | treat 1992 values of split units and 1992/2001 electricity as approximate | documented | — |
| L16 | **Department GDP**: 9 departments; 2017–2024 preliminary; extraction | GDP validation | elasticity SEs 0.15 and 0.26; wild-cluster bootstrap p 0.12–0.51 | VAL-08, GRO-05, GRO-06 | read as consistency checks, not estimates | documented | update when INE revises the preliminary years |
| L17 | **Licenses of the sources** (read 2026-12-02): the Cheng et al. data set is CC BY 4.0 on its HKU Data Hub record (doi:10.25442/hku.31321315.v2; versions 3 and 4 followed); WorldPop R2025A is CC BY 4.0 in the Earth Engine catalog; the SDSN boundaries are for "libre uso público con fines académicos y técnicos" with a mandatory citation per SDSN's own page, and CC BY 4.0 per `geo4bolivia`'s data license; the SDSN Atlas is CC BY 4.0; GHS-POP is reusable with acknowledgement; Chiovelli et al.'s harmonized series (the audit's DMSP-like reference `dmsp_like_econ`, Zenodo doi:10.5281/zenodo.20558766) is CC BY 4.0 (read 2026-12-03) | redistribution of the boundaries and derived rasters | — | LICENSE, `references.bib` | cite every source; keep the SDSN citation | documented (v3.0) | — |
| L18 | **Earth Engine assets live in the author's project**. `viirs_like_annual` is shared "anyone can read"; the boundary asset's sharing was not verified | replication level R5 | — | REPLICATION.md §6 | follow the rebuild-the-assets route in REPLICATION.md §6 | open | ask the owner to share `bolivia/bolivia343`, or re-upload the shipped Shapefile |
| L19 | **Anomaly flags are statistical leads**, calibrated on this panel and not ground-truthed | `anom_*`, `bolivia343_anomalies.csv` | 3,408 distinct flags (4,075 rows, one per flag and window); 35 shortlisted units | ANOM-01–06, D21–D24, D41, D44 | verify any flag before treating it as an event | documented | field or press verification of the shortlist |
| L20 | **Annual vs monthly releases**: the annual composite differs slightly from the mean of the authors' monthly asset | all years | sums −2.0 % (2011), +0.9 % (2013), +0.1 % (2020) | A13, EE-02 | — | documented | — |
| L21 | **WorldPop R2025A is labelled an alpha release** and may be revised | `pop_2024`, `pop_wp*` | — | METHODS §2.2 | cite the release; re-run R5 if WorldPop revises it | documented | — |
| L22 | **Values changed between versions**: v2.0 changed `ntl_mean_lit`, `lit_share` and the anomaly counts of v1.0; v3.0 changed every light measure, the population columns and the anomaly table of v2.1 | users of earlier versions | v2.0: `ntl_mean_lit` +4 % at the median; v3.0: `CHANGELOG.md` 3.0 | MEAS-03, MEAS-05, CHG-01–08, CHANGELOG | recover v2.1 values from `archive/v2.1/`, v1.0 values with the formulas in CHANGELOG 2.0 | documented | — |
| L23 | **Not every documented number is machine-checked**: the anomaly notebook's narrative beyond its headline counts, and the live Earth Engine TRY IT records in the pipeline README | those documents | — | CLAIMS.md scope | — | open (v3.0 brought the validation narrative fully under the register, VAL-*) | extend `verify_bolivia343_claims.py` |
| L24 | **Unit types follow name labels**, corrected once from INE's list: INE counts eight TIOC-type units, and the eighth, Uru Chipaya (`040903`), carries no label in its name. v3.0 types it `indigenous_autonomy` (335 / 5 / 3) | `unit_type`, `unit_type_code` | one unit | STR-15, EE-14, D40 | — | resolved (v3.0: D40) | — |
| L25 | **A step in January 2017 inside the VIIRS era**, brightness-graded and upstream of this panel (EOG's own masked annual product steps too) | VIIRS-era growth of dim units; anything spanning 2016→2017 | dimmest fifth (by 2013–16 lit radiance), median Δln into 2017: `ntl_sum` +0.57, against +0.09 in a typical VIIRS year; EOG `average_masked` +0.70. The step also lifts dim pixels across the 0.4 nW lit threshold, so **`lit_share` and `ntl_mean_lit` step in every unit**: nationally +41 % and −25 %; median unit +0.47 and −0.18 log points, against +0.07 and +0.01 in a typical year; the lit mean falls least in the dimmest fifth (−0.01) and most in the brightest (−0.25). Under v2.1's lit = any positive radiance, the median unit's lit share did not step (+0.04 against +0.05) | VAL-10, STEP-01, STEP-03, STEP-04h, A6-02, AUDIT §6.3 R2, §6.7 CR1 | control for `viirs_phase` with every light measure; never compare `lit_share` or `ntl_mean_lit` across 2016→2017; or use 2017–2024 | documented (v3.0) | locate the step month by month; test thresholds against it (QUALITY §4) |
| L26 | **The lit mean is composition-sensitive** in the cities (and LED retrofits may add to it) | VIIRS-era growth of the brightest units; `ntl_mean_lit` | big cities' lit means fall over 2013→2024 while their total light rises: La Paz 15.70 → 13.95 and Sucre 8.85 → 5.58 nW/cm²/sr. Most of La Paz's fall is the January 2017 step (17.29 → 14.85, L25); Sucre's lit share triples (0.089 → 0.298), so newly lit dim pixels pull its mean down. LED retrofits, to whose blue light VIIRS is blind, may contribute; the panel cannot separate them | CITY-01, STEP-03, A6-04, AUDIT §6.3 R5, §6.7 CR1 | do not read a falling lit mean as falling activity; use totals or the weighted mean for city growth | documented (v3.0) | — |

---

## 4. Open questions for the next audit, in priority order

The v3.0 audit settled the questions this section listed in v2.1: the detection floor (L12), fires and
flares (L13), the reconstructed era against a DMSP reference (L02), the fixed weight (L04, L06) and the
licenses (L17); `AUDIT.md` §6 has the evidence. What remains:

1. **The January 2017 step (L25).**
   - Locate it month by month in the shipped unit-month table (diagnostic D5), then probe the monthly
     asset around January 2017 for a few dim units.
   - It decides whether VIIRS-era growth of dim units can be bridged across 2016→2017 or only split.
2. **Glow or activity (L13).**
   - Split the light on pixels without residents by distance to the nearest residential pixel.
   - It decides how much of `nonres_share` is economic activity and how much is overglow.
3. **The low 1992 (L03).**
   - Compare the reconstruction's April–December months of 1992 and 1993, unit by unit (D5 again).
4. **The reconstructed era beyond `dmsp_like_econ` (L02).** Out of scope by decision D17; the owner
   would have to reopen it.
5. **Coverage of the claims register (L23).** Bring the anomaly narrative and the README's TRY IT table
   under `verify_bolivia343_claims.py`.
6. **The lit threshold against the 2017 step (L25).** T = 0.4 nW was chosen by a pre-registered rule
   about the detection floor (D29). It turns the 2017 lift of dim pixels into a lit-share step that
   v2.1's "any positive radiance" did not show. Test whether a higher or a phase-specific threshold
   removes the step without reintroducing the floor's drift; adopting one is a value change (v3.x).
7. **Border allocation (L08).** For the 56 units the 93 m sub-grid moves by more than 1 %, compare the
   light-grid and sub-grid allocations with an exact polygon–pixel intersection, to learn which is
   closer.

How to run each check without starting an unapproved export is in `AGENTS.md` §5.
