# Decisions (v1.0.1)

Each entry says:
- **Decision:** what was chosen;
- **Why:** the reason;
- **Rejected:** what else was considered;
- **Evidence:** where the evidence is.

Entries marked **exploration** were made after the data for that step had been looked at, before
PREREGISTRATION.md was written. Section numbers (§) refer to METHODS.md. Files are under
`outputs/validation/`.

---

**M01: Anchor on the derived (VIIRS-based) scale; publish the DMSP scale as a twin.**

- **Decision:** era 1 (1992–2013) is rescaled to the derived scale of 2014–2024, and
  `ntl_sum_rh_ds` / `ntl_pw_rh_ds` give the same series on the DMSP scale.
- **Why:**
  - The VIIRS-like product anchors on its VIIRS era too, so the two products are built alike.
  - The derived era's year-to-year changes are far less noisy than DMSP's (§2.1, §2.5).
  - Users of 2014–2024 keep the published values, apart from the 2017 correction.
- **Rejected:** the DMSP scale as the main series. It is kept as the twin, because the national
  level of era 1 depends on which year's mapping defines the derived scale (§5.5). Each unit's
  growth is the same under both anchors; the growth of sums is not (corrected after the 2026-12
  audit: national 2014→2024 +0.489 against +0.588).
- **Evidence:** `s0_diagnose.json`; `s3_emulator.json` (application); `s5_products.json`
  (national).

**M02: Link per municipality across the switch, not per pixel and not per fifth.**

- **Decision:** one factor per unit, estimated through an emulated overlap year (§6).
- **Why:**
  - Across the switch, the lit pixels overlap little (Jaccard 0.61, against 0.77 and 0.85 inside
    each era), so pixel values do not correspond.
  - The raw links spread widely within each fifth (IQR 1.39 log points in Q2, 0.24 in Q5), so a
    fifth-level correction would leave most of the error.
- **Rejected:** a pixel-level mapping of DMSP to the derived scale; a correction by brightness
  fifth or brightness curve.
- **Evidence:** `s0_diagnose.json` (agreement); `s4_link.json` (raw links).

**M03: The emulator is extremely randomized trees on 13 neighbourhood features, trained backward one
year (exploration).**

- **Decision:** the model of §5.1, trained on year t + 1 to emulate year t, on the VIIRS-like
  series' VIIRS era.
- **Why:**
  - Exploration x2 fitted both candidates on 2014 and applied them forward to 2015–2017. The trees
    had a median municipal error of 0.10–0.14 and fifth biases of −0.18 to −0.01.
  - The best isotonic map (blur σ 1.5 px) had 0.15–0.20, with Q2 biases of +0.42 to +0.73.
  - Backward training matches the application, which emulates 2013 from a model of 2014.
- **Rejected:**
  - an isotonic (monotone) map of blurred VIIRS, at four blur widths;
  - Chiovelli et al.'s own model and inputs: the repository does not hold the VNL v2 annual
    composites, and the VIIRS-like series' VIIRS era is on hand, checked and on a nested grid.
- **Evidence:** `explore_x2_emulator_forward.json`; the pre-registered tasks in `s3_emulator.json`.

**M04: Treat the January 2017 step by transferring the VIIRS-like product's offset only
(exploration).**

- **Decision:** X^c = X · X_g(V_t − c0)/X_g(V_t) for t ≥ 2017, with c0 = 0.08525 nW/cm²/sr (§4.2).
- **Why:** exploration x1 compared three treatments on total light:

  | treatment | Q3 2016→2017 change within range | κ identified | changes 2014–2016 |
  |---|---|---|---|
  | none | no (+0.39 against +0.29) | yes (Q2 0.354, Q3 0.382; band 0.233) | no |
  | full corrected input V\* | yes | yes (Q3 0.260; band 0.223) | yes (median 2014 factors 0.86–1.00) |
  | offset only | yes | no (Q3 0.187; band 0.202) | no |

  The offset transfer is the smallest change that removes the step.
- **Rejected:** no treatment; the full corrected input V\*, which also applies the VIIRS-like
  product's common floor to every derived year.
- **κ's rule** (the step at 2017 in a per-unit linear trend over 2014–2024, against placebo steps at
  2015 and 2020) follows the VIIRS-like product. Its band uses fifths with at least 10 units, because
  a single Q1 unit otherwise sets the band.
- **Evidence:** `explore_x1_step2017_options.json`; V-1d and κ in `s6_validate.json`.

**M05: Repair 2009 at the pixel level, from the neighbouring years.**

- **Decision:** for pixels with D₂₀₀₉ ≥ 45 and max(D₂₀₀₈, D₂₀₁₀) ≥ 55, D\*₂₀₀₉ = max(D₂₀₀₉,
  √(D₂₀₀₈·D₂₀₁₀)) (§4.1).
- **Why:**
  - The source's top-coding correction is missing in 2009, so its brightest pixels stay at the
    ceiling (maximum 54). (Corrected after the 2026-12 audit: the earlier text gave the missing
    2009 radiance-calibrated composite as the cause, but the source ranks pixels by the nearest
    year's composite; the cause is not documented.)
  - The pixels top-coded in 2008 or 2010 sit at that ceiling in 2009 (median 54, 5th percentile
    48).
  - The geometric mean is the log-linear interpolation; the max never lowers a pixel.
- **Rejected:**
  - **leaving 2009 as published** (the published package keeps it and documents it as QUALITY L04):
    the national total dips 7 % and then rises 40 %;
  - **interpolating 2009 at the municipal level:** it would replace real 2009 changes in every unit;
  - **a first rule that replaced every capped pixel,** tried before the pre-registration on mimicked
    years: the adjacent-year condition and the ≥ 45 margin were added so that only pixels top-coded
    in an adjacent year are treated.
- **Evidence:** `s0_diagnose.json` (gap_2009); `s2_repair2009.json` (TC-1).

**M06: The link's variance adds DMSP's year noise to the emulator's error.**

- **Decision:** σ²_i = σ²_emu,Q + σ²_ε,Q (§6.2).
- **Why:**
  - One DMSP year (2013) anchors the link, so that year's transient noise enters it in full.
  - In dim fifths that noise (σ_ε 0.53–0.56) is larger than the emulator's error (σ_emu 0.26–0.32).
- **Rejected:**
  - **the emulator's error alone:** it would state intervals far too narrow for dim units;
  - **anchoring on a mean of 2011–2013:** it would need emulation at horizons of two and three years,
    whose errors were not measured, and it would mix growth into the link.
- **Evidence:** `s4_link.json`; NC-1 in `s6_validate.json`.

**M07: Brightness fifths from the VIIRS-like panel's 2011 population-weighted mean.**

- **Decision:** the VIIRS-like product's grouping.
- **Why:**
  - DMSP cannot rank the dim units: all 69 Q1 units are dark in DMSP 2013.
  - The same grouping lets the two products' tests be compared.
- **Rejected:** fifths of DMSP 2013 or of the derived 2014 values.
- **Evidence:** `s0_diagnose.json` (dark units by fifth).

**M08: Pool a fifth with fewer than 10 units into the next brighter one.**

- **Decision:** wherever a statistic by fifth needs at least 10 units (the emulator and noise
  variances, the shrinkage design, the test bands), a smaller fifth is pooled upward. In practice,
  Q1 with Q2.
- **Why:** a robust variance or median from fewer than 10 units is unstable.
- **Rejected:** dropping Q1, which would leave its prior links without a group; a single variance
  for all fifths, which hides the gradient.
- **Evidence:** `design_groups` and `sigma2_*` in `s3_emulator.json` and `s4_link.json`.

**M09: Shrink the links toward pooled-fifth and department means.**

- **Decision:** the design is an intercept, pooled-fifth dummies and department dummies (Beni the
  base). β is estimated by weighted least squares, τ² by the method of moments (§6.3).
- **Why:**
  - The links depend on brightness: the fifth effects are about −0.6 to −0.75.
  - They also depend on region: department effects of +0.18 to +1.18 against Beni.
  - Units without an identified link need a prior that reflects both.
- **Found later** (2026-12 audit): seven identified links rest on a 2013 total below 1 DN·px. They
  raise τ² from 0.26 to 1.06 and widen the department effects (+0.28 to +0.68 without them), so
  they set the priors and their s.d. (METHODS §6.3). The model is kept as pre-registered.
- **Rejected:** shrinkage toward one national mean; covariates such as area or population, which
  were not pre-registered.
- **Evidence:** `s4_link.json` (beta, beta_se, tau2).

**M10: A unit-year that DMSP sees as dark has no derived-scale value.**

- **Decision:** era-1 unit-years with X^r = 0 are missing and flagged. The DMSP-scale twin keeps
  them as zeros.
- **Why:** zero in DMSP means below its detection. A ratio cannot turn a zero into a level, and the
  derived era lights many pixels that DMSP left dark.
- **Rejected:**
  - **zero on the derived scale:** it states a level the data do not identify;
  - **imputation** from the prior or from neighbouring years: not identified, and it would create
    growth.
- **Evidence:** `missing_unit_years` in `s5_products.json`.

**M11: The population-weighted mean uses fixed WorldPop 2024 weights, cell by cell, as the published
panel does.**

- **Decision:** each populated 3″ WorldPop cell goes to the unit containing its centre and reads
  the light pixel containing its centre. Dark cells count as zero.
- **Why:**
  - The operator must reproduce the published `ntl_pw_mean`, and it does (median gap 0.02 %, 95th
    percentile 0.85 %).
  - The same operator can then be applied to the emulator's output.
- **Rejected:** coverage-share weights on the 3″ grid. They are not needed, because the 30″ grid
  nests the 3″ grid exactly.
- **Evidence:** `s1_inputs_and_weights.json`.

**M12: Test the switch against within-era windows, and add a strict derived-era test.**

- **Decision:**
  - B-1 and B-2 use every within-era one-year window except the two that touch 2009.
  - B-1s compares the rh change with the derived-era windows only.
- **Why:**
  - The rh change across the switch is a change of the derived scale, while DMSP's one-year changes
    are noisy and make the bands wide.
  - B-1s is the sharper test, and it was pre-registered as such.
- **Rejected:** two-year windows, as in the VIIRS-like product. Here the switch lies between two
  observed years, so one-year windows compare like with like.
- **Evidence:** PREREGISTRATION.md (steps 5–6); `s6_validate.json`.

**M13: Leave the derived era as published, apart from the 2017 transfer, with no interval.**

- **Decision:** the era-2 bounds equal the value.
- **Why:** the derived era is the anchor. The offset c0 is an estimate of the VIIRS-like product,
  which states no interval for it.
- **Rejected:** propagating an interval for c0 through the emulator. There is no stated
  uncertainty to propagate.
- **Evidence:** METHODS §10, limitation 7.

**M14: The external benchmark is census change, 2012→2024.**

- **Decision:** the partial correlation of Δln X over 2012→2024 with census changes in electricity
  coverage and a household-asset index. Controls: electricity 2012, raw ln X₂₀₁₂, ln census
  population 2024, ln area. A paired bootstrap of the raw-against-rh difference.
- **Why:**
  - 2012 and 2024 are census years.
  - The window crosses the switch, so the link changes the growth being tested.
  - The same benchmark design as the VIIRS-like product.
- **Rejected:** a 2001→2012 window, which lies inside era 1, where the link does not change growth.
- **Evidence:** `s6_validate.json` (external).

## Added in v1.0.1

**M15: Correct the documents after the 2026-12 audit; change no method, value or pre-registered
result.**

- **Decision:** the statements the audit found wrong or overstated are corrected in README,
  METHODS (listed in §12, "Errata of v1.0.1") and DECISIONS (M01, M05, M09). The products, the tests
  and their bars are unchanged.
- **Why:**
  - The audit reproduced every output (`AUDIT_2026-12.md`). What it found concerns what the results
    mean: the intervals' coverage, the effect of shrinkage on the switch tests, seven extreme links,
    aggregate growth under the two anchors, and statements about the source.
  - A minimum light for identification, a heavy-tailed shrinkage model or a smoothed DMSP anchor
    would change pre-registered methods. They are recommendations for a future version with an
    amendment, with their measured effects (METHODS §6.3, §8.2, §10).
- **Rejected:** editing PREREGISTRATION.md, whose SHA-256 step 6 records; its wording is corrected in
  METHODS §12.
- **Evidence:** `AUDIT_2026-12.md`; `audit/2026-12/results/*.json`.
