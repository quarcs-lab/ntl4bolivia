# Pre-registration: the reharmonized DMSP-like series (v1.0)

**Written:** 2026-12-03, before the emulator's tuning and test tasks, the population-weighted
operator, the link, the shrinkage, any reharmonized municipal value, the calibration checks and
the external benchmark had been computed. Step 6 (`harmonize/s6_validate.py`) records this file's
SHA-256 in `outputs/validation/s6_validate.json`, so any later edit is visible.

**What had been seen when this was written** (scratch scripts, consolidated later in
`s0_diagnose.py` and `explore/`):

- **Step 1:** input checksums; zonal weights on WorldPop's 3″ cells; reproduction of the published
  panel's `ntl_sum` (national gap at most 0.002 %).
- **The 2013→2014 switch:**
  - lit-pixel overlap (Jaccard) 0.61 across it, against 0.77 (2012→2013) and 0.85 (2014→2015);
  - municipal change by brightness fifth: Q2 +0.87, Q3 +0.41, Q4 −0.07, Q5 −0.10, with no Q1
    municipality lit in 2013.
- **The 2009 gap:** no pixel reaches DN 55 in 2009 (maximum 54), against 400–600 per year in
  2006–2013. The national total falls 7 % in 2008→2009 and rises 34 % in 2009→2010.
- **A first neighbour-interpolation rule for top-coded pixels,** tried on 2006, 2011 and 2012 with
  their top-coded pixels capped at 54. It replaced every capped pixel; the rule in step 2 below,
  which also requires a top-coded neighbour, has not been run.
- **The emulator:** exploratory fits of the model in step 3 on 2014 (and on 2014 + 2015), applied
  forward to 2015, 2016 and 2017. Median absolute municipal errors were 0.10–0.14, with fifth biases
  of −0.18 to −0.01 for Q2–Q5. The raw 2013 link from those fits had fifth medians of +0.07 (Q2) to
  −0.19 (Q5).
- **DMSP's year-to-year noise** by fifth, from centred residuals over 2005–2012: σ 0.65 (Q2), 0.53
  (Q3), 0.28 (Q4), 0.14 (Q5).
- **The derived era's January 2017 change,** and three ways to treat it (none, the full V\* input
  of the reharmonized VIIRS-like product, the offset only), compared on the total light's
  2016→2017 fifth changes and the municipal step statistic κ. The offset transfer in step 2 was
  chosen on that comparison (DECISIONS M04).
- **The published package's own switch tests and quality register** (`QUALITY.md` L01–L13, the
  seam tests JSON).

**Rule:** a product is described as harmonized only for the tests it passes. Failed tests are
reported, not tuned away. Any change to a method after its tests have run is an amendment. It is
written at the end of this file with its date and reason, and the original result is kept.

## Common definitions

- **Eras:** era 1 = 1992–2013, DMSP-OLS. Era 2 = 2014–2024, VIIRS mapped to DMSP-like DN by
  Chiovelli et al.'s model ("derived").
- **X:** a municipal light statistic, either total light S (`ntl_sum`, DN × pixels) or the
  population-weighted mean PW (`ntl_pw_mean`, DN). PW uses WorldPop 2024 (R2025A, constrained,
  100 m) as fixed weights over all populated 3″ cells, with dark cells counting as zero, as the
  published panel does.
- **Brightness fifths Q1 (dimmest) … Q5:** fifths of the unit's 2011 `ntl_pw_mean` in the
  published VIIRS-like panel (v3.1.1), ties broken by order. This is the grouping of the
  reharmonized VIIRS-like product, so the two products are tested alike. DMSP itself cannot rank
  the dim units: no Q1 municipality is lit in 2013.
- **Pooling:** wherever a statistic by fifth needs at least 10 units and a fifth has fewer, that
  fifth is pooled with the next brighter one (in practice Q1 with Q2). Each pooling is recorded in
  the step's JSON.
- **Change of a fifth:** the median over units of Δln X, on the units with X > 0 at both ends.
  It is reported only for fifths with at least 10 such units.
- **Within-era one-year windows:** 1992→1993 … 2012→2013 and 2014→2015 … 2023→2024, without the
  two windows that touch 2009 (2008→2009, 2009→2010). **Derived-era windows:** 2014→2015 …
  2023→2024.
- **Gradient:** the change of Q2 minus the change of Q5. Q1 has no unit lit in 2013.
- **Units for errors:** e = ln X̂ − ln X for each unit with both values > 0.
- **Robust variance:** (1.4826 · MAD)², MAD the median absolute deviation from the median.

## Step 2: within-era corrections

**2009 top-coding repair (pixel level).** For every pixel p with D₂₀₀₉[p] ≥ 45 and
max(D₂₀₀₈[p], D₂₀₁₀[p]) ≥ 55:

  D\*₂₀₀₉[p] = max(D₂₀₀₉[p], √(D₂₀₀₈[p] · D₂₀₁₀[p])).

Every other pixel and year is unchanged.

- **TC-1 (pre-registered check; the rule has not been run):** mimic 2009 in 2006, 2011 and 2012.
  Cap that year's pixels ≥ 55 at 54, apply the rule with the year's own neighbours, and compare
  municipal totals with the true year. Bars: on each of the three years, national error within
  ±10 %, and median |e| ≤ 0.05 over the municipalities that contain a capped pixel.

**January 2017 offset transfer (municipal level).** The reharmonized VIIRS-like product estimates
the January 2017 change of the VIIRS input as an additive offset, c0 = 0.0852 nW/cm²/sr on pixels
with V > 0 (its `s2_step2017.json`). The derived era maps VIIRS to DN with a non-linear model, so
the offset is carried through an emulator g of that model (step 3; the application model, trained
on 2014). For t ≥ 2017 and X ∈ {S, PW}:

  X^c[i,t] = X[i,t] · X_g(V_t − c0)[i] / X_g(V_t)[i],

where X_g(·)[i] is the unit statistic of g's output and V_t − c0 is applied to positive pixels on
the 15″ grid before averaging to 30″. The factor is 1 where X_g(V_t)[i] = 0, and for t ≤ 2016.

- **V-1d (reported; seen in exploration for S, not for PW):** for each fifth with at least 10
  units, the corrected 2016→2017 change lies within the range of its other derived-era one-year
  changes.
- **κ (reported; seen for S):** the per-unit step at 2017 in a linear trend model over 2014–2024,
  median by fifth, against the band of placebo steps at 2015 and 2020 (the largest absolute fifth
  median, over fifths with at least 10 units).

## Step 3: the emulator g (VIIRS → derived DN)

**Inputs:** V is the VIIRS era of the VIIRS-like series (Cheng et al., EOG monthly composites
averaged to years), averaged onto the DMSP-like 30″ grid. The derived values are Chiovelli et al.'s
DN, computed from EOG's VNL v2 annual composites, a related but different product. So g is an
emulator, not their model.

**Features (13 per pixel):**
- V and ln(V + 0.05);
- ln(K_σ ∗ V + 0.05) for Gaussian blurs σ ∈ {1, 2, 4, 8} px;
- ln(max over a k × k window of V + 0.05) for k ∈ {3, 7, 15};
- the share of pixels with V > 0.4 in k × k windows, k ∈ {7, 15}.

**Model:** extremely randomized trees (scikit-learn `ExtraTreesRegressor`, 60 trees,
`min_samples_leaf` 5, `max_features` 0.6, `random_state` 1), trained on every Bolivian pixel of
year t + 1 to emulate year t (backward, horizon 1, as in the application).

**Tuning task:** train 2015 → emulate 2014. Its unit errors give the emulator variance
σ²_emu,Q by fifth (robust; pooled as above), separately for S and PW.

**Test tasks:** train 2016 → 2015, train 2019 → 2018, train 2024 → 2023.

**Bars (each test task, all required for "emulator accurate"):**
- **EM-1:** median |e| ≤ 0.10.
- **EM-2:** the median e of every fifth with at least 10 units lies within ±0.10.
- **EM-3:** the median |e| is below persistence's (X̂_t = X_{t+1}).
- **EM-4:** the national total is within ±5 %.

These bars are evaluated for S, and reported for PW.

**Application:** train 2014 → emulate 2013, giving Ŝ₂₀₁₃ and PŴ₂₀₁₃.

**If the emulator fails:** the later steps still run, and the failure is carried into every
conclusion that depends on it.

## Step 4: the link and the products

**Link (per unit, separately for S and PW):**

  ln L̂[i] = ln X̂[i,2013] − ln D-X[i,2013],

identified where both are positive. D-X is the published statistic of the DMSP 2013 image (2013
needs no repair).

**Variance of a unit's link:** σ²_i = σ²_emu,Q(i) + σ²_ε,Q(i).
- σ²_emu,Q is the emulator variance from the tuning task.
- σ²_ε,Q is DMSP's transient year noise. It enters because one DMSP year (2013) anchors the link.
  It is estimated from centred residuals e_t = ln X_t − (ln X_{t−1} + ln X_{t+1})/2 over centres
  1994–2012, without 2008–2010, on units with X > 0 in all three years: σ²_ε,Q = robust variance
  / 1.5.

**Hierarchical shrinkage:**
- model: ln L̂[i] = x[i]′β + u[i] + ε[i], u ~ N(0, τ²), ε ~ N(0, σ²_i);
- x: an intercept, fifth dummies after pooling, and department dummies;
- estimation as in the reharmonized VIIRS-like product (`common.shrink`): β by weighted least
  squares, τ² by the method of moments, iterated;
- posterior mean w·ln L̂ + (1 − w)·x′β with w = τ²/(τ² + σ²), posterior variance
  (1/τ² + 1/σ²)⁻¹;
- units without an identified link take the prior x′β, with variance τ² + x′Var(β̂)x.

**Products (municipal):**
- **`ntl_sum_rh`, on the derived scale:** S^c for 2014–2024. For 1992–2013, S^r · L[i], where S^r
  is the DMSP total after the 2009 repair and L[i] the posterior link. The 95 % interval is
  exp(±1.96 sd) around L[i].
- **Missing values:** unit-years with S^r = 0 are missing and flagged. Zero in DMSP means below its
  detection, and a ratio cannot turn a zero into a level.
- **`ntl_sum_rh_ds`, on the DMSP scale:** `ntl_sum_rh` / L[i] in every year. That is S^r for
  1992–2013 and S^c / L[i] for 2014–2024.
- **`ntl_pw_rh` and `ntl_pw_rh_ds`:** the same construction for PW, with its own link, variance
  and shrinkage.

## Steps 5–6: tests

**Seam tests, required for "harmonized across 2013→2014" (for S, and for PW separately):**
- **B-1:** for each fifth with at least 10 units, the 2013→2014 change of the rh series lies within
  the fifth's range over the within-era one-year windows of the same series.
- **B-1s (strict):** the same against the derived-era windows only. The rh change is a change of
  the derived scale, and DMSP's one-year changes are much noisier.
- **B-2:** the 2013→2014 gradient (Q2 − Q5) lies within the range of the within-era gradients.
- **B-3:** the national 2013→2014 change of S lies within the range of the within-era national
  one-year changes (S only).

**Known weakness:** rh's 2013→2014 change is the emulator's predicted one-year change of the
derived scale (ln X^c₂₀₁₄ − ln X̂₂₀₁₃) plus nothing else. So B-1 to B-3 only test that the link
creates no abnormal jump. The link's accuracy is what LC-1 and NC-1 test, and the external
benchmark is the only test against an outside measure.

**Calibration of the link's variance (for S, and for PW separately):**
- **LC-1:** on the three test tasks pooled, the share of unit errors with |e| ≤ 1.96·σ_emu,Q is at
  least 0.85.
- **NC-1:** σ_ε,Q is re-estimated on centres 1994–2007 only. On the held-out centres 2011 and 2012,
  the share of units with |e_t| ≤ 1.96·σ_ε,Q·√1.5 is at least 0.85.

**External benchmark (reported, no bar):**
- partial correlation of Δln X over 2012→2024, a window that crosses the switch, with the census
  changes 2012→2024 in electricity coverage and in the household-asset index;
- controls: electricity coverage 2012, the raw ln X₂₀₁₂, ln census population 2024 and ln area;
- computed for raw and rh, for S and PW, with paired-bootstrap 95 % CIs of the differences (2,000
  draws, seed 20261202).

**Reported without bars:**
- the raw and rh seam changes and gradients;
- the share of era-1 unit-years on a prior link, and the number of unit-years made missing;
- the national effect of the 2009 repair and of the offset transfer;
- the reproduction of the published `ntl_pw_mean` by the population-weighted operator.

## Amendments

(None yet.)
