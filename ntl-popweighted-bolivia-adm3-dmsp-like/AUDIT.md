# Audit of the Bolivia 343 DMSP-like night-light panel (version 1.0)

This file is the audit record of the DMSP-like twin of the Bolivia 343 panel. It holds the tests and
their decision rules, **written down before the tests ran**, the amendments to those rules, the checks
of the construction, the findings, and the cold read.

The twin is built from `projects/ee-carlosmendez777/assets/dmsp_like_econ`. That asset is the
`bloomtopcode_fix` series of Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic
Journal*, doi:10.1093/ej/ueaf134, from the authors' Zenodo release *Harmonized Nighttime Lights,
1992–2025* (doi:10.5281/zenodo.20558766, CC BY 4.0), uploaded unchanged by the owner. It is built with
the machinery of the VIIRS-like panel's version 3.x (`../ntl-popweighted-bolivia-adm3-viirs-like/`). That
machinery's own audit (its `AUDIT.md` §1–§6) is not repeated here. This file covers what changes with
the light source.

**Owner:** Carlos Mendez (Nagoya University). The owner's decisions of 2026-12-03 are binding and are
listed in `dmsp-like-via-bolivia343-boundaries/DECISIONS.md`.

---

## Contents

0. The source, and what this audit can settle
1. Pre-registered tests and decision rules
2. Construction checks (Earth Engine)
3. Results of the pre-registered tests
4. Findings
5. Cold read

---

## 0. The source, and what this audit can settle

**What the asset is** (the paper §1; the authors' code, github.com/tannerregan/world_nightlights):
- **1992–2013: DMSP-OLS**, from Li et al. (2020)'s inter-calibrated series. Two corrections are
  applied:
  - blooming is removed (Cao et al. 2019, a 7 × 7 window, by broad world region);
  - top-coded pixels (DN ≥ 55) are replaced by draws from a truncated Pareto distribution (α 1.5,
    L 55, H 2,000). The draws are assigned by the pixel's rank in the nearest year's
    radiance-calibrated DMSP.

  Values above 63 are therefore part of the design.
- **2014 onward: VIIRS turned into DMSP-like values.** EOG's annual VNL v2 `average_masked` (fires and
  background removed) is fed to an extremely randomised trees model. The model was trained on 2013,
  the only full year in which both sensors overlap, at 30″.
  - The 2013 VIIRS input is the `vcmcfg` configuration; from 2014 it is `vcmslcfg`, stray-light
    corrected (the authors' download script).
  - Values are whole digital numbers (int32), on a 30″ grid (927.66 m nominal), 34 images
    1992–2025. Probe P11 of the VIIRS-like audit measured these properties.
- **The panel uses 1992–2024** (owner's decision). 2025 is dropped, so that the span matches the
  VIIRS-like panel and every benchmark.

**What this audit can settle:** how the series behaves on Bolivia's 343 units, how it validates
against the same benchmarks as the VIIRS-like panel, and whether its two known irregularities (the
2013→2014 switch and the 2009–2010 pair) can be corrected by a test-passing adjustment.

**What it cannot settle:**
- the authors' model itself;
- the other three variants of their release (unadjusted, bloom-only, topcode-only), which the owner
  left out of scope;
- the satellites behind each DMSP year, which Li et al. (2020) inter-calibrate into one series.

---

## 1. Pre-registered tests and decision rules (v0, 2026-12-03)

### 1.1 What was seen before these rules were written

This disclosure states everything that had been examined before the rules were written.
- **The paper and the authors' code.**
- **The VIIRS-like audit's diagnostic D6:** unit sums of this asset on its own grid, with no
  population weight, in national totals.
  - Total DN is continuous at 2013→2014 (+0.2 %), while lit area jumps +27 %.
  - 2009 is −7 % and 2010 +40 %.
  - 96 units are lit in 1992 and 287 in 2024.
- **The VIIRS-like audit's tests that used this asset as a reference** (its PR6, PR7).
- **Nothing else.** No unit-level value of the DMSP-like panel had been looked at, and the panel did
  not exist.

**Seen after v0 was written and before the amendment of §1.7 (disclosed 2026-12-03).** The print-only
Code Editor checks of the two scripts showed:
- the four diagnostic tables (H, N, F, V) for three units (El Alto, Tito Yupanqui, Santa Cruz de la
  Sierra) in 2013 and 2019;
- the maximum DN of every year over Bolivia's bounding box:
  - 243 in 1992 and 640 in 2012;
  - 282–363 from 2014;
  - **54 in 2009**: no pixel in the top-coding range;
- that Earth Engine's VNL v2 covers 2013–2025, and that neither its metadata nor its catalog page names
  the input configuration of a year.

No PT or VT statistic was computed.

### 1.2 The rules

| id | question | test | decision rule |
|---|---|---|---|
| PT1 | A stricter lit threshold (the owner asked for both DN > 0 and a test-chosen threshold) | Diagnostic H: per unit-year, the coverage-weighted pixel-equivalents at each DN value 1–10 and above 10, on the light grid. Lit area at T is A_T = Σ_{d>T}. The switch change is S_T = ln A_T(2014) − ln A_T(2013), against the placebo changes 2010→11, 2011→12, 2012→13 (DMSP) and 2014→15, 2015→16, 2017→18, 2018→19 (VIIRS-derived). 2016→17 is excluded: VT-F tests it | T = the **smallest** of {1, …, 10} for which S_T lies inside [min, max] of its placebo changes **nationally and in at least 7 of the 9 departments**. If no candidate passes: the T with the smallest \|S_T − mean placebo\| / SD placebo nationally, documented as not resolving the switch. T sets `LIT_THRESHOLD_STRICT`; the strict columns ship in every year. The main definition stays DN > 0 |
| PT2 | Can the 2013→2014 switch be bridged? | The design of the VIIRS-like audit's PR6 (amendments 1 and 3), moved to this switch; §1.3 has the details | Ship the best candidate that passes **T1, T2 and T3** on held-out units, as **extra columns**; the main columns keep the authors' values. If none passes, document and ship no bridge |
| PT3 | Is 2009 a dip or 2010 a step, and can it be fixed? | §1.4 | A fix ships only if the artifact is detected in this series but not in the yardstick, and it passes its out-of-sample tests; then as extra columns. Otherwise document |
| PT4 | Does fire light reach the VIIRS-derived years? | Diagnostic F, 2014–2024: the DN sum in 30″ pixels with at least one night fire detection that year (VNP14A1 FireMask ≥ 7, night QA bit, dilated by one light pixel), and the unit's total. `fire_share` = the first over the second, an **upper bound** of fire-touched light | Material if removing that light changes the cross-sectional rank correlation of any year's `ntl_sum` by more than 0.01, or moves the 2014–2024 trend of ≥ 5 % of units by more than one serial-correlation-robust SE, or moves a department's share of national light by more than 1 point. Either way it is documented and `fire_share` ships; no value changes (the series is the authors') |
| PT5 | Non-residential light | Diagnostic N: DN light on light-grid pixels with no residents in GHS-POP R2023A (nearest 5-year epoch), every year. The method is the VIIRS-like audit's D8 | Material if it exceeds 10 % of national light in any year, or moves a department's share by more than 1 point. `ntl_sum_res` and `nonres_share` ship either way. If material, national and department statistics are reported on both totals |
| VT | Validation (sections A–F of the notebook) | §1.5 | Every statistic is reported with its sample, its SE type and a CI. The narrative is written only after the outputs are read |

### 1.3 PT2, the 2013→2014 switch, in detail

The series to bridge, D, is this panel's `ntl_sum`, in DN.

**The yardstick, Y.** Two series are continuous VIIRS across 2013→2014:
- **C:** the VIIRS-like panel's `ntl_sum` (Cheng et al. 2026, version 3.1). Its relevant columns are
  copied into `inputs/yardsticks/`.
- **V:** EOG's annual VNL v2 `average_masked`, unit sums on its own grid (diagnostic V).

**C is primary.** The decision follows from availability, not from any comparison of changes:
- Earth Engine holds no VNL image for 2012 (recorded in the VIIRS-like diagnostics script), and T1
  needs 2012;
- V's 2013 and 2014 may come from different input configurations, the same switch as the authors'
  inputs. If so, V cannot be an independent yardstick for it.

V is reported beside C for the 2013→2014 change only.

**Detection** (reported; it does not gate the decision):
- the median unit change in ln D over 2013→2014, by 2013 brightness quintile (`ntl_pw_mean`);
- against the placebo pairs of PT1;
- against Y's change mapped into DN by g (below).

**The common design:**
- **Selection and held-out halves.** A department-stratified random half of the units selects; the
  other half reports. The seed is 20261202, the same as the VIIRS-like audit, so the halves coincide.
- **Mapping g.** OLS of ln D on ln Y across units in 2013, where D is still DMSP and both are
  observed. Units with D > 0 and Y > 0, on the selection half.
- **Anchors.** Before the switch: the mean of 2012 and 2013, both DMSP and clear of 2009–2010. After
  it: the mean of 2014 and 2015.
  - A unit is bridgeable only if D > 0 in all four anchor years; the rest keep their raw values.
  - The 2017 VNL input step (VT-F) lies outside every anchor.
- **Candidates.**
  - **BR1, a unit factor.** ln f_u = b · Δln Y_u − Δln D_u, where Δ runs from the pre-switch anchor
    to the post-switch one and b is g's slope. It rescales D's 2014–2024 values: D*_t = D_t · f_u.
  - **BR2:** the same, pooled as the median ln f_u within each 2013 brightness quintile (selection
    half).
  - **BR3:** ln f_u shrunk toward the brightness × department means (empirical Bayes). The noise
    variance comes from the units' year-on-year changes, 2014–2019.

**The tests:**
- **T1, out-of-sample mapping.** g fitted in 2013 predicts ln D in 2012 from ln Y in 2012, on the
  held-out half. It passes if the 2012 R² ≥ the 2013 R² − 0.10, and the slope of observed on predicted
  lies within [0.8, 1.2]. These are the VIIRS-like audit's bars. C's 2012 is an April–December mean.
- **T2, benchmark.** On held-out units, the cross-switch change in ln light, from the 2012–13 mean to
  the 2023–24 mean, is correlated with the census changes 2012→2024 in electricity access and in the
  asset index.
  - These are partial correlations, controlling for 2012 electricity access, ln 2012–13 light, ln
    2012 census population and ln area.
  - It passes if the paired-bootstrap 95 % CI of [partial r(bridged) − partial r(raw)] lies above 0
    for **both** benchmarks (2,000 draws).
- **T3, placebo.** The same procedure is applied at a pseudo-switch inside the VIIRS-derived era:
  anchors 2018–19 → 2020–21, rescaling 2020–2024. It passes if it moves the dimmest-to-fourth-quintile
  gradient of the 2018–19 → 2020–21 change by less than 0.10 log points.

**Shipped if one passes:** `ntl_sum_br` (equal to `ntl_sum` up to 2013), the unit factor and its SE.
Per-capita and log versions are derived downstream.

### 1.4 PT3, 2009 and 2010, in detail

**Statistics.** For each unit with D > 0 in 2007–2011:
- dip_u = ln D_2009 − ½ (ln D_2008 + ln D_2010);
- step_u = ½ (ln D_2010 + ln D_2011) − ½ (ln D_2007 + ln D_2008).

**Placebo distributions.** The same statistics are centred on every other DMSP year whose window
avoids 2009–2010 and the switch:
- dip at y ∈ 1994–2012, except 2008, 2009 and 2010;
- step at y ∈ 1995–2012, except 2009, 2010 and 2011.

The national median over units is taken in each case, with units D > 0 in the window.

**The yardstick** is the reconstruction years (1992–2011) of the VIIRS-like panel (C). Its 2009 comes
from an independent processing of the DMSP record. The same statistics are computed, with C's own
placebo range, in windows that end by 2011.

**Artifact rules:**
- **A 2009 dip artifact:** D's median dip_2009 lies below its placebo minimum, **and** C's lies inside
  its own placebo range.
- **A 2010 step artifact:** D's median step_2010 lies above its placebo maximum, **and** C's lies
  inside its own range.

**Fix candidates and their tests.** Each is tested only if its artifact is detected. The halves and
seed are those of §1.3.
- **F1 (dip): log-linear interpolation of 2009 per unit**, for `ntl_sum` and `ntl_pw_mean`.
  - On held-out units, F1 must bring D's 2008–2010 path closer to C's path mapped into DN (g fitted in
    2008 on the selection half). It passes if the paired-bootstrap 95 % CI of [RMSE(F1) − RMSE(raw)]
    lies below 0.
  - **And** the same interpolation must buy less at every placebo year than at 2009: 2009's RMSE
    reduction must exceed the largest placebo-year reduction.
- **F2 (step): re-level 1992–2009** by the 2009 brightness-quintile median of
  [step_u(D) − b · step_u(C)], with b from g fitted in 2008.
  - It passes if, on held-out units, the 2001→2012 change in ln light tracks the census changes
    2001→2012 in electricity access and in the asset index better than the raw series: the
    paired-bootstrap CI above 0 for both, as in PT2's T2.
  - **And** a pseudo-step at 2005, under the same procedure, must move the dimmest-to-fourth-quintile
    gradient of the 2003–04 → 2005–06 change by less than 0.10 log points.

**Shipped if one passes:** `ntl_sum_f09` and `ntl_pw_mean_f09` (F1), or `ntl_sum_f10` (F2). Each
equals the raw value outside the years it changes.

### 1.5 VT, the validation tests

These are the VIIRS-like panel's validation rules (its AUDIT §6.2, PR8 and amendments 1 and 5),
applied to this series. Section letters follow the notebook.

- **A. Levels.**
  - A1: ln light against ln census population in 1992, 2001, 2012 and 2024, light of the census year.
    1992 is a full DMSP year here; robustness uses the next year's light.
  - A2: partial correlations with electricity access, the asset index, NBI and MPI, net of ln census
    population and ln area.
  - A3: metered residential electricity per person (Atlas, 2016 and 2024).
  - Light measures: ln `ntl_pw_mean` and ln light per census person (`ntl_sum_area` / `pop_census`).
- **B. Growth.**
  - In the DMSP era: changes 1992→2001 and 2001→2012 against the census changes (electricity access,
    ln population; assets 2001→2012).
  - In the VIIRS-derived era: 2014→2024, as endpoints and as fitted trends, against the census changes
    2012→2024 (electricity, assets, NBI, ln population).
  - Across the switch: 2012→2024, raw, and bridged if PT2 ships a bridge.
  - The partial correlations are net of the initial benchmark level, the initial light, ln population
    and ln area.
  - Department GDP: department and year fixed effects, era by era, with a wild-cluster bootstrap over
    9 clusters (Webb weights).
  - Unit trends: Prais–Winsten with a pooled AR(1), reported as the distribution of trend / residual
    SD.
- **C. The SDSN Atlas, 2012, 2024 and the change.** The VIIRS-like audit's amendment 5 rules, applied
  as written:
  - the 67 indicators, with signs fixed beforehand; the IDS is reported beside them;
  - the same two light measures, averaged over each indicator's reference years within 2012–2024;
  - levels and change;
  - province-clustered p-values, Holm within comparison × measure;
  - the same summary rule.

  2012 is DMSP and 2024 VIIRS-derived, so the change crosses the switch. The bridged series, if one
  ships, is reported beside the raw one.
- **D. The long run.**
  - 1992→2024 changes against the census changes (population, electricity).
  - The gas-field check: the four hydrocarbon units' share of national light, 1992–2000 (the
    VIIRS-like audit's R1).
- **E. Light per person and poverty:** the VIIRS-like rules for E1.
  - E2, the weight's circularity check, is **not repeated**. It concerns the WorldPop weight, which is
    identical here, and its VIIRS-like result applies.
- **F. Measurement.**
  - The lit share under DN > 0 and under T.
  - The fire check (PT4).
  - The share of light in pixels above 63 (the top-code fix), by year.
  - **The 2016→2017 step check.** Take the dimmest fifth of units by their 2014–2016 mean
    `ntl_pw_mean`. If their median 2016→2017 change lies outside the range of the VIIRS-derived
    placebo pairs (2014→15, 2015→16, 2017→18, 2018→19, 2019→20), an indicator `vnl_phase` ships
    (1 = 2014–2016, 2 = 2017–2024) and the documentation tells users to control for it. Otherwise
    nothing ships.
- **Inference.**
  - Province-clustered (113) partial correlations: the standardized residual of y regressed on that
    of x.
  - Holm within each pre-registered family.
  - Conley SEs at 50, 100 and 200 km as checks.
  - Every sample stated.
- **The anomaly notebook** runs the VIIRS-like detectors unchanged (`log(x + ε)`, era-specific noise
  scales, |z| > 5, the ×6-BIC PELT penalty, the `window-edge` tag). What is adapted:
  - **the eras:** DMSP 1992–2013, VIIRS-derived 2014–2024;
  - **the windows:** 1992–2024, 1992–2013 and 2014–2024;
  - **the context tags:** `switch` for flags in 2013–2015, and `sensor-2009` for flags in
    2008–2011. `system-step` (2016–2018) applies only if VT-F ships `vnl_phase`.

### 1.6 Freezing

*(Superseded by amendment 1, item 10.)* Before any PT or VT statistic is computed, the SHA-256 of this
section's text, from the heading of §1 to the end of §1.6, is recorded in §1.8. Benchmarks are frozen
by the SHA-256 of their files, recorded in the same place.

### 1.7 Amendments

**Amendment 1 (2026-12-03), from the independent design review, before any test ran and before the
diagnostic tables H, N, F and V were opened.** A read-only methodologist reviewed §1.2–§1.6 on paper.
It was given no statistic and no unit-level value. **Every recommendation is accepted**, for the reason
given; each changed decision rule went to the owner before the test it governs (§1.8).

**What "PI" means below:** the 95 % prediction interval of a new value drawn from the k placebo
values, m ± t(0.975, k−1) · s · √(1 + 1/k). It replaces every "[min, max] of the placebos". With seven
placebos, [min, max] admits an ordinary year only 75 % of the time, so the v0 rules failed by
construction about half the time.

1. **PT2-T2 (and F2's census test), redesigned.** Controlling for ln 2012–13 light absorbs most of a
   brightness-smooth artifact, so the gain would be about 0 against a CI of about ±0.1. The
   VIIRS-like audit's identical design failed for every candidate.
   - **Sample.** T2 uses all bridgeable units, since no candidate sees census data. The held-out
     result is reported beside it.
   - **Statistic.** The partial r of each benchmark's 2012→2024 change with Δln light (2012–13 mean →
     2023–24 mean), net of that benchmark's own 2012 level, ln 2012 census population and ln area. The
     version that also nets ln 2012–13 light is reported but does not decide.
   - **Pass bar.** The province-cluster paired-bootstrap **98.3 %** CI of r(bridged) − r(raw) lies
     above 0 for both benchmarks. That is 2,000 draws, Bonferroni over three candidates.
   - **Order.** Candidates are tried in the fixed order **BR3, BR2, BR1**; the first that passes T1–T3
     ships.
   - **F2** uses the same test on 2001→2012 changes and 2001 levels.
2. **PT3: yardstick C shares what it was meant to detect.** C's 1992–2011 values were calibrated to Li
   and Zhou's (2017) stepwise-calibrated annual DMSP (VIIRS-like METHODS §2.1). This series inherits
   that calibration through Li et al. (2020), from the same satellites. So v0's "independent
   processing" was wrong (verified against the VIIRS-like METHODS).
   - **Detection uses D alone.**
   - **C's statistic is attribution only.**
     - "Specific to D" if C's statistic lies inside its own PI.
     - "Shared with the common DMSP record" if it does not.
     - It is never evidence that a change is real.
   - **If the anomaly is shared, F1 is documented and not shipped:** no allowed yardstick covers 2009.
   - **F2 re-levels each 2007–08 brightness quintile** by its median step10 minus its median placebo
     step10. It is decided by item 1's census test and the pseudo-step of §1.4.
   - **Units with any pixel ≥ 55 DN** are reported separately, because the top-coding correction exists
     only in D.
3. **PT3: the statistics are redefined so that one break cannot count as two.** Under v0, a pure 2010
   step of size s gave dip(2009) = −s/2. Several v0 placebo windows also touched 2009–2010, and the
   sample changed with the year.
   - **The statistics:**
     - dip09 = ln D2009 − ½ (ln D2007 + ln D2008);
     - step10 = ½ (ln D2011 + ln D2012) − ½ (ln D2007 + ln D2008);
     - spike10 = ln D2010 − ½ (ln D2011 + ln D2012).
   - **Placebos** take the same shape at every year whose span, from first to last year used, avoids
     2009, 2010 and every year after 2013. For C, they also avoid 1992 and every year after 2011.
   - **Two versions of each statistic**, each against its own PI: the median over units with D > 0 in
     every year 1992–2013 (a fixed sample), and the ln of the national total.
   - **A spike** is handled as F1 applied to 2010.
   - **If a dip and a step both qualify,** F2 runs first and F1 is tested on F2's output; one set of
     columns ships. F2 also produces `ntl_pw_mean_f10`.
4. **Zeros leave brightness quintiles undefined.** The VIIRS-like audit found this series at zero in
   2013 across its whole dimmest fifth.
   - **Quintiles** are formed among the units a statistic can use: the bridgeable units for detection,
     BR2 and BR3.
   - **T3:** units with D > 0 in 2018–2021, ranked by their 2018–19 mean, with g refitted in 2019 on the
     selection half. If the held-out Q1 or Q4 has fewer than 15 units, the bottom and middle terciles
     are compared instead.
   - **A test that cannot be evaluated counts as failed.**
   - **VT-F** uses the dimmest fifth among units with D > 0 in every year 2014–2019.
   - **VT-A, VT-B and VT-E** add the fixed sample of units lit in all compared years. They also add
     the lit indicator (DN > 0; DN > T) on all 343 units, as its own Holm family.
5. **PT1, rewritten.**
   - **Pass rule.** S_T must lie inside its PI nationally and in all but two of the evaluated
     departments, with at least six evaluated.
   - **Which departments count.** A department is evaluated at T only if A_T ≥ 50 pixel-equivalents in
     every year used.
   - **A second condition:** the change in the number of units with A_T > 0 must also lie inside its
     PI.
   - **Placebos.** DMSP: 2005→06, 2006→07, 2007→08, 2011→12, 2012→13; VIIRS-derived: 2014→15,
     2015→16, 2017→18, 2018→19 (k = 9). They avoid 2009–2011, which PT3 tests.
   - **Reported, not deciding:** S_0 and S_T(2016→17).
   - The smallest passing T ∈ {1, …, 10} is chosen. The v0 fallback stands, with the PI in place of
     [min, max].
6. **VT-C: no Atlas average straddles the switch.** A slot's light averages only its reference years on
   one side of the switch: its DMSP years if it has any, otherwise its VIIRS-derived years. Each change
   is labelled switch-crossing or within-era, and the summary rule is reported for each group.
7. **Selection is kept apart from validation.** For any bridged or fixed columns, comparisons with the
   census changes used to select them are labelled "used for selection" and do not count as
   validation. The same holds for Atlas indicators built from the same census variables (electricity
   access, assets).
8. **VT-F tests the lit measures as well.** `vnl_phase` ships if, in the dimmest fifth (item 4), the
   median Δln `ntl_pw_mean` over 2016→17 lies outside its PI. So does the median Δln lit share, at
   DN > 0 or at T, among units lit in both years. The placebos are the VIIRS-derived pairs 2014→15,
   2015→16, 2017→18, 2018→19 and 2019→20.
9. **BR3's noise variance** comes from the years each anchor mean actually draws on:
   - σ²_u = ¼ · v(Δln D; 2003→04 … 2007→08, 2011→12, 2012→13)
     + ¼ · v(Δln D; 2014→15, 2015→16, 2017→18, 2018→19)
     + ½ · b² · v(Δln Y; 2013→14, 2014→15, 2015→16, 2017→18, 2018→19).
   - Where a unit's variance is undefined, its cell median is used.
10. **Smaller changes.**
    - **Freezing.** §1 is hashed through the end of §1.7. The hashes of the yardstick copies and of the
      two Earth Engine scripts are recorded with it, before any diagnostic table is opened (§1.8).
    - **PT2-T1 is a precondition, not out-of-sample evidence.** The VIIRS-like audit already ran the
      inverse regression on the same series and years (R² 0.791, slope 0.94). g fitted only above the
      lowest ln Y at which every unit is lit is reported beside it.
    - **PT2 detection becomes a gate.** The switch counts as detected if, among bridgeable units, the
      median Δln D over 2013→14 lies outside its PI. It also counts if the gap between the dimmest and
      brightest tercile (by 2012–13 mean) in that change lies outside its PI. The placebos are those of
      item 5. If neither holds, no bridge is tested, and the result is documented.
    - **`ntl_sum_br` is blank from 2014 for units that cannot be bridged,** not raw, and a flag says
      so: those are the dimmest units, where the switch is largest.
    - **PT4.** `fire_share` is an upper bound, and the series' input already removes fires. The check
      can therefore show "not material", never "material"; above a bar it reports "not excluded".

### 1.8 Freeze record and deviation log

**The owner approved amendment 1 as written on 2026-12-03,** before any test ran. The rules were then
frozen, before the four diagnostic tables H, N, F and V were opened. They were frozen in this commit of
`gee`, whose hash the next commit records, and by these SHA-256s:

| what | SHA-256 |
|---|---|
| §1 of this file, from the heading "## 1. Pre-registered tests and decision rules" up to (not including) the heading of §1.8, as UTF-8 | `c98ab6c040c92672bf26fbcff59a78a58200f7ec982f8f0774152da325de6990` |
| `ntl-popweighted-bolivia-adm3-dmsp-like.js` (the strict threshold still `null`) | `fdc055c3a8159e95adccd89b5144053662f76b8c7034877521769666b3e33991` |
| `tools/ee_diagnostics_bolivia343_dmsplike.js`, as stored (`QUEUE = false`) | `109b4bcc906cb5113291d8ca4c49fd4590e853dcd853acd4bef059919b491d76` |
| `inputs/yardsticks/viirs_like_v31_ntl.csv`, the yardstick C | `6657ba5b01d8e35b9f42be37989c2eb0313a42cfd44e62e4fa4d545920c0d895` |
| `build_bolivia343_benchmarks.py` | `5cb3b5386cb7b5cf203c39eed7e2868f4b743a4b51030cb8d5d1d8cbe7904aad` |
| the 62 copied input files under `inputs/` (except the yardstick), combined: SHA-256 over (path, file SHA-256) in sorted path order | `87d0c12cf48f7e0c2993007c75244fe45df5a83ee3fd97e86fd3eeb6419a0b1e` |

The diagnostics script ran with `QUEUE = true`, one character away from the print-only file version.

**Deviation log** (every departure from §1 as frozen, in the order it happened):
1. **The freeze commit is `87a6573`** (`gee`, pushed 2026-12-03), made before the four diagnostic tables were
   opened. Since then:
   - **the fork script changed in one code line,** `LIT_THRESHOLD_STRICT = null` → `9`, which PT1 sets as its
     rule prescribes. This was shown by a diff of the comment-stripped code against `87a6573`. The other edits
     are comments: the TRY IT records (§2).
   - **The diagnostics script and the benchmarks builder each changed in one comment line,** when the
     VIIRS-like folder was renamed `…-viirs-like/` (its v3.1.1). The builder's "run from" line was then
     pointed at this folder. Their code is unchanged; the hashes above are those of `87a6573`.
   - **§1's hash and the yardstick's are unchanged.**
2. **Clarifications c1 and c2 (PT3),** written into `tools/build_seam_tests_dmsplike.py` before it first ran:
   - **c1:** a statistic qualifies when either version (the fixed-sample median or the national total) lies
     outside its PI in the artifact's direction;
   - **c2:** F2's census test uses PT2-T2's 98.3 % CI.

   Neither mattered: no statistic qualified in either version, and F2 never ran.
3. **PT2 computed T1 and the candidate factors before the detection gate decided.** They are reported in
   the JSON and used for nothing. The gate did not fire, so no candidate was tested (§1.7 item 10).
4. **Clarification c3, and a print-only probe (PT3, amendment 1 item 2, last bullet).** The first run of the
   seam tests left out the separate report of units with any pixel ≥ 55 DN.
   - **It was added after that run, whose results had been read.** The separate report decides nothing,
     so no outcome can move; the re-run left every other entry of the report byte-identical.
   - **c3 defines the group** as units whose maximum DN is ≥ 55 in some year 2007–2012, the years the three
     statistics use.
   - **No exported table holds that maximum,** so it was read by a print-only Code Editor Run of
     `tools/ee_probe_dmsplike_max55.js`, which queues no export task. It found 17 units. The printed string
     was copied in chunks and checked against a SHA-256 computed in the page, which
     `tools/build_probe_max55.py` asserts.
5. **PT5's consequence was implemented after PT5 ran.** The rule says that if PT5 is material, national and
   department statistics are reported on both totals. PT5 came out material, so the validation notebook's
   B2 (department GDP) and D3 (national growth, department shares) were extended with residential light.
   That was done before its narrative was written.
6. **An implementation error in VT-C, fixed before any Atlas statistic existed.** The validation builder
   first clamped the Atlas reference years to 1992–2024 instead of §1.5 C's 2012–2024.
   - **The consequence:** one indicator's 2024 reference year (2025, `sdg15_1_sap`) fell outside the window,
     its sample was empty, and the first execution stopped at C1 with an error.
   - **Nothing was read:** the notebook was not saved, and no Atlas statistic had been computed.
   - **The fix:** the code now applies the frozen rule (2011 → 2012, 2025 → 2024), as the VIIRS-like builder
     does.
7. **Two interpretations in the anomaly notebook (§1.5, last bullet).** The frozen rules list the windows
   but not which detector uses which.
   - The spatial change detectors use the two era windows, 1992→2013 and 2014→2024.
   - The low-signal set of the 2024 LISA level comes from the 2014–2024 window.

   Both parallel the VIIRS-like notebook and are recorded in the code.
8. **A code-hygiene fix in the seam tests** (a pandas index-alignment warning) left the report byte-identical.
9. **An implementation error in VT-B, found by the claims register after the narrative was written.** The
   validation builder applied Holm within each WINDOW, while §1.5 and the builder's own header name the families
   by ERA (B1-DMSP, B1-VD, B1-X), so B1-DMSP's two windows were adjusted separately.
   - **The fix:** Holm now runs within each family and sample, as stated.
   - **The effect:** only B1-DMSP's adjusted p-values rise. The 1992→2001 weighted mean with Δ electricity
     goes from 0.003 to 0.007 and stays significant; nothing else in B1-DMSP was significant before or
     after. No conclusion changes.
10. **The validation's Holm families held benchmarks the frozen lists do not name** (found by the independent
    cold read, §5). The builder inherited the VIIRS-like code's benchmark lists:
    - A2 also held the asset index without TV, literacy and mobile base stations (§1.5 A2 names electricity,
      assets, NBI and MPI);
    - B1-VD and B1b also held MPI (§1.5 B names electricity, assets, NBI and ln population);
    - B1-X held MPI too. Its list is not written, so it now takes the same census changes as B1-VD.

    **The fix:** each family now holds exactly its frozen list. The inherited benchmarks are reported as their
    own families (A2x, B1x), never deciding.

    **The effect:** one verdict changes. Light per person with Δ NBI over 2014→2024 now clears Holm (p 0.039;
    0.050 with MPI in the family). Both values are reported. A2's verdicts do not change.
11. **Tests that amendment 1 item 4 added had not been run** (found by the cold read). The fixed sample of
    units lit in all compared years was missing from A2, A3 and E1. The lit indicator, its own Holm family,
    was missing from VT-B and VT-E. All of them now run (A2, A3, B1c, E1, E1b).
    - **A2, A3 and E1 on their fixed samples:** every test keeps its sign. A2 and E1 still clear Holm
      everywhere; the 2024 correlations are their weakest.
    - **B1c:** becoming lit tracks the change in electricity access over 1992→2001 (DN > 0), and nothing else.
    - **E1b:** the lit indicator ranks poverty and assets in 2012; in 2024 only at DN > 9.
    - **B1's fixed sample equals its full sample by construction:** a log change needs light at both ends.
12. **PT2's report gained three entries that decide nothing** (prompted by the cold read).
    - **Clarification c4:** the rule's text defines "bridgeable" by D alone, but the bridge factor also needs
      the yardstick's change, so the code requires C > 0 as well. That drops one unit (Mapiri). On the 186
      units the text defines, the gate gives the same verdict (median 0.014, gap 0.471).
    - **The tercile medians behind the gap:** +0.418 (dimmest), +0.012, −0.100 (brightest).
    - **A sensitivity, not pre-registered:** without the widest placebo pair (2005→2006), the gap's interval
      would be [−0.384, 0.413], and the observed gap of 0.518 would lie outside it.
13. **A1's next-year robustness uses 2023 light for the 2024 census.** The panel ends in 2024 by the owner's
    decision (the asset's 2025 is excluded), so there is no next year to use.

---

## 2. Construction checks (Earth Engine)

**The delivery script.** X2, the panel export, ran from a copy of `ntl-popweighted-bolivia-adm3-dmsp-like.js`
pasted into the Code Editor:
- file SHA-256 `b8419391a3ce7b1fa11a02076e688aa2277d696a150e7091ca30fa38e38bcdf8`, with
  `LIT_THRESHOLD_STRICT = 9`;
- code SHA-256, with comments stripped,
  `106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229`.

The shipped script has the same code hash: every later edit is a comment.

**Every MUST print passed on a print-only Run of that code** (`VERIFY_ASSETS = true`, so no task queued):

| check | value |
|---|---|
| band precision over the 33 composites | `["int"]` |
| lowest minimum DN, any year | 0 |
| minimum DN among strictly lit pixels (DN > 9), latest year | 10 |
| native scale; claimed / native | 927.66 m; 1.078 |
| composites, span, period uniqueness | 33, 1992→2024, 33 = 33 |
| chunk manifest; invariants | one chunk 1992–2024; 33 = 33 = 33 |
| total population (WorldPop R2025A 2024) | 12,326,588.92, identical to the VIIRS-like panel's |
| population series 2024 row − fixed weight; `PWMeanTV_NTL` − `PWMean_NTL` in 2024 | 0; 0 |
| geometry gate | 9.7e-12 |
| units; distinct `geo_id`; distinct INE codes | 343; 343; 343 |

**The maximum DN of each year over the units' bounding box** (a RECORDED print; above 63 is the top-coding
correction at work):

| years | maximum DN |
|---|---|
| 1992–1999 | 243, 103, 69, 191, 163, 322, 268, 425 |
| 2000–2008 | 466, 535, 420, 310, 157, 191, 115, 201, 146 |
| **2009** | **54**: no pixel reaches the top-coding range (≥ 55) |
| 2010–2013 | 264, 438, 640, 517 |
| 2014–2024 (VIIRS-derived) | 321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363 |

**The exports** (each approved by the owner before it started):
- **X1, the four diagnostic tables** H (DN histogram), N (non-residential), F (fires) and V (VNL v2) have
  11,319, 11,319, 3,773 and 4,116 rows. `tools/build_light_diagnostics.py` asserts that the N and F totals
  equal H's.
- **X2, the panel:** task `QEVQMUCEVCIDQOZXGM4FV7MC`, started 2026-12-03 10:21:22 +0900, completed in 16 min on
  attempt 1, 59,853.88 EECU-seconds. The file has SHA-256
  `c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a` and 2,856,158 bytes.

**Regression gates on the delivered panel:**
- **Shape:** 11,319 rows × 28 columns, 343 units × 33 years, no duplicate (`geo_id`, `year`).
- **Unit fields** (`ine_mun_id`, names, department, unit type, date) are identical to the VIIRS-like v3.1
  panel's. `Population`, `Area_km2` and `AreaEA_km2` are identical too (max |Δ| = 0), and `PWObsShare` agrees
  to 4.4e-16. Same weight, same grid, same units.
- **Totals:** the national `Sum_NTL`, summed on WorldPop's 93 m sub-grid, exceeds the light-grid sum of H by
  0.020–0.026 % in every year. The sub-grid moves border light between units, not in or out of the country.
- **Two exports agree:** H's light-grid sums agree with the VIIRS-like audit's independent diagnostic D6 of
  the same asset to 2.2e-16 (relative) in every one of the 11,319 unit-years. Their lit pixel-equivalents agree
  to 6.8e-13.
- **The benchmarks:** the builder, copied unchanged except for the path of the unit key table, writes its five
  outputs byte-identical to the VIIRS-like panel's.

**Downstream:**
- **The Stata build** passes every assertion. One bound needed a tolerance of 1e-8 rather than 1e-12: in
  Colcapirhua every lit pixel is strictly lit, so `SumLit_NTL_T` and `Sum_NTL` cover the same pixels, yet the
  two Earth Engine reductions differ by up to 4.2e-9 (relative) in 10 unit-years.
- **The independent cross-check** `check_bolivia343_dmsplike_panel_dta.py` passes 86 of 86.

**The courseware Runs** (CLASS_MODE, print-only) are recorded in the script's TRY IT comments and in README
§2.6. The classroom panel works on the 30″ source with the 93 m sub-grid: 8 units × 12 years, 96 rows, with a
chart.

## 3. Results of the pre-registered tests

| id | result | decision | file |
|---|---|---|---|
| PT1 | At DN > 0 the switch grows the national lit area 0.236 log points, outside its PI [−0.189, 0.224]. No T in 1–10 passes all three conditions. T = 1–4 fail in three or four departments. T = 9 and 10 pass nationally and in all but two departments, but the number of strictly lit units falls by 14 and 7, outside its PIs | **fallback: T = 9** (\|z\| = 0.04), documented as not resolving the switch; the strict columns ship, and DN > 0 stays the main definition | `bolivia343_dmsplike_threshold_test.json` |
| PT2 | Detection gate: among the 185 bridgeable units, the median Δln D into 2014 is 0.017, inside [−0.161, 0.296]. The dim-to-bright tercile gap is 0.518, inside [−0.883, 1.176]. T1, the precondition, would pass (2012 R² 0.79 vs 0.82 in 2013; slope 0.93). Reported, not deciding: the tercile medians are +0.418, +0.012 and −0.100; without the 2005→2006 placebo pair the gap's interval would be [−0.384, 0.413] (a sensitivity); the 186-unit sample of the rule's text gives the same verdict (item 12) | **not detected: no candidate tested, no bridge ships** | `bolivia343_dmsplike_seam_tests.json` |
| PT3 | Over the 91 units lit 1992–2013: dip09 −0.041 (national −0.106), step10 0.369 (0.466) and spike10 −0.074 (−0.233), each inside its PI. C's own dip statistic lies inside its interval ("specific to D": an attribution only, and moot, since D's dip does not qualify); the step and spike are not evaluable for C. The 17 top-coding-range units lie inside their own PIs (c3) | **nothing qualifies: no fix tested, none ships** | same |
| PT4 | Upper bound: 9.3–17.2 % of national light per year (2014–2024). Removing it moves a year's rank correlation by up to 0.025, 31.4 % of 194 trends by > 1 SE, and a department share by 4.64 points | **not excluded**; `fire_share` ships, no value changes | `bolivia343_dmsplike_measurement_tests.json` |
| PT5 | Non-residential light reaches 12.8 % of national light (2024), and moves Potosí's share by 1.53 points | **material**; `ntl_sum_res` and `nonres_share` ship; both totals reported (validation B2, D3) | same |
| VT-F | Dimmest fifth (40 units), into 2017: median Δln PW mean 0.242, outside [−0.093, 0.136]; lit share 0.387, outside [−0.145, 0.236]. The strict lit share (3 units) lies inside | **`vnl_phase` ships** | same |
| VT A–E | Levels validate, also on the fixed samples. Growth barely does within eras (three tests clear Holm under the frozen families), and not at all across the switch | as reported (items 10–11) | `bolivia343_dmsplike_validation.ipynb` §G |

## 4. Findings

1. **The 2013→2014 switch changes the composition of light, and unit totals with it.**
   - **The national total is continuous:** it moves +0.002 log points into 2014, and PT2's gate does not fire.
   - **The gate decides little:** its interval is wide because of one placebo pair; without it, the observed
     gap would lie outside (item 12).
   - **Unit totals shift by brightness:** the median change is +0.418 in the dimmest tercile of the 185
     bridgeable units and −0.100 in the brightest.
   - **The lit measures break:** the lit area at DN > 0 grows 0.236 log points, and the mean lit DN falls
     (the anomaly notebook decomposes it).
   - **No threshold up to DN 10 resolves it** (PT1).

   So neither the lit measures nor unit totals are comparable across the switch, with or without the strict
   columns. Cross-switch changes do not validate either (VT-B1-X, C1, D1).
2. **2009 carries no top-coding correction in Bolivia.** No pixel exceeds 54 DN in 2009 (§2). The light above
   DN 63 is therefore 0 in 2009, against 14.0 % of national light in 2008 and 17.9 % in 2010. PT3 finds no
   artifact against the DMSP years' own noise, so nothing is changed. But measures driven by the brightest
   cores (`SumGt63_NTL`, `N_Gt63`) are not comparable in 2009.
3. **The January 2017 VNL step reaches this series through its VIIRS input** (VT-F). `vnl_phase` ships;
   control for it in VIIRS-derived-era work.
4. **Non-residential light is material and grows within each era:** from 6.9 % to 7.5 % of national light in
   the DMSP era (1992–2013), and from 9.1 % to 12.8 % in the VIIRS-derived era (2014–2024) (PT5). It also
   jumps at the switch (+1.5 points) and into 2017 (+0.8), so it is never compared across either. Report
   national and department statistics on both totals.
5. **Validation** (notebook §G):
   - levels are credible wherever the series sees light;
   - unit growth is weakly validated within each era;
   - growth across the switch, and over 1992–2024, is not validated.
6. **Coverage is the binding limit in the DMSP years.** The series sees light in 96 units in 1992 and in 288
   in 2024. A pure log drops the rest; use the lit indicator or the ε-logs for them.

## 5. Cold read

**How it was done (2026-12-03).** An independent reviewer read the package cold, as an external replicator would.
- It was given only the folder, and no conclusion.
- It had read-only access and its own scratch space.
- It ran `tools/replicate_downstream.sh` without Stata and recomputed what it could.

It reported 13 findings. Each was re-measured before anything changed; none was rebutted. The rule-versus-code
findings are deviation-log items 10–12. Every document fix is listed in CHANGELOG 1.0, under "Corrections
before release".

| # | finding | verification | outcome |
|---|---|---|---|
| 1 | The validation's Holm families held benchmarks the frozen lists do not name (A2: asset index without TV, literacy, base stations; B1-VD and B1b: MPI), and this changed a verdict | code lists against §1.5; Holm recomputed on both families | **fixed** (item 10): frozen families decide, extras are their own families; Δ NBI with light per person clears (0.039, against 0.050) |
| 2 | The fixed-sample and lit-indicator tests of amendment 1 item 4 were never run for A2, A3, B and E, while the notebook said every test ran | code read against item 4 | **fixed** (item 11): all now run; no verdict reverses |
| 3 | "The switch changes composition, not totals" holds nationally but not by unit | tercile medians +0.418 / +0.012 / −0.100; the gap's interval without the 2005→06 pair is [−0.384, 0.413] | **fixed**: wording in every document; reported in PT2 (item 12) |
| 4 | A causal mechanism for the switch was asserted beyond the evidence | the 53 % precision is the 2012-trained model on 2013; the input configuration also changes | **fixed**: two candidate explanations, an open question (QUALITY §4) |
| 5 | Non-residential growth "6.9 → 12.8 %" was compared across the switch | +0.62 points within the DMSP era, +3.71 within the VIIRS-derived one; steps of +1.54 and +0.75 | **fixed**: reported within each era |
| 6 | The anomaly notebook attributed the full window's extra breaks to the switch | 30 units break only in the full window; 65 breaks over 1995–2022; 5 of those units in 2013–2015 | **fixed**: the attribution is dropped, and a display-only print gives the comparison |
| 7 | The documents claimed claims-register coverage it did not yet have; deviation counts, the pixel-area tilt and the WorldPop denominators disagreed between documents | the register's scope note; the tilt measured at 0.790–0.843 km² (6.7 %); +8.5 % against the census count, +8.1 % against 1 July | **fixed**: the register covers every listed document; no counts; one tilt; both denominators stated |
| 8 | The bridgeable sample also requires the yardstick C > 0, which the rule's text does not say | Mapiri dropped; the 186-unit gate gives median 0.014, gap 0.471, not detected | **logged** as clarification c4 (item 12); the verdict is unchanged |
| 9 | METHODS §5.1 gave the wrong years for MPI and NBI, omitted base stations, and did not say a result was non-significant | the Atlas has 2012 and 2024 only | **fixed** |
| 10 | "95–98 % of them positive" used the wrong denominator | the share is of all units, not of significant trends | **fixed** |
| 11 | `ln_ntl_pc` was described as the anomaly detectors' input | the detectors use census population | **fixed** in DATA_GUIDE and the Stata notes |
| 12 | Replication commands: layout-specific scripts, a Stata placeholder that aborts, the `.dta` called byte-identical, `python` for `python3`, "three commands" listing five | each read against the scripts | **fixed**; the SHA-256 table is regenerated at release |
| 13 | Smaller points: the Conley and Moran scope, the `n_px_lit` rule, A1's 2023 robustness year, the PT1 fallback wording, the PT3 attribution wording, the TRY IT #8 source, the paper copy's licence | each checked | **fixed**, or logged (item 13); the licence is for the owner to confirm |

**The lesson, again.** The claims register and the cross-check passed while findings 1 and 2 stood, because
both compare the documents with the code that ran. Only a reader holding the frozen rules against that code
could see that the code had drifted from the rules. The VIIRS-like audit learned the same about methods; here
it held for the test families themselves.
