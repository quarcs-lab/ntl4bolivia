# Pre-registration: tests of the reharmonized VIIRS-like series (v1.0)

**Written:** 2026-12-03, after steps 1–2 had run and **before** steps 3–6 existed: no emulated
image, no forward operator and no reharmonized municipal value had been computed when the tests
and pass bars below were fixed. Step 6 (`harmonize/s6_validate.py`) records this file's SHA-256
in `outputs/validation/s6_validate.json`, so any later edit is visible.

**What had been seen when this was written:**
- the pixel diagnostics of the seam (METHODS §2);
- steps 1–2 and their results (`s1_inputs_and_weights.json`, `s2_step2017.json`), including the
  dimmest fifth's 2016→2017 change after the step-2 corrections, which stays at the top of its
  range;
- the published panel and its claims register, in particular the brightness-graded seam (SEAM-02,
  SEAM-04) and the earlier bridge tests (BRG-01 to BRG-05).

**Rule:** a product is described as harmonized only for the tests it passes. Failed tests are
reported, not tuned away. Any change to a method after its tests have run is an amendment. It is
written at the end of this file with its date and reason, and the original result is kept.

## Common definitions

- **Brightness fifths Q1 (dimmest) … Q5:** fifths of the unit's 2011 `ntl_pw_mean` in the
  published panel, ranked with ties broken by order. This is the definition of the published
  claims SEAM-02 and SEAM-04, so raw and reharmonized results are comparable.
- **Change of a fifth:** the median over units of Δln S (S a unit's total light), on the units
  with S > 0 at both ends.
- **Within-era two-year windows:** 1993→1995 … 2009→2011 (17 windows) and 2013→2015 … 2022→2024
  (10 windows). Windows that start or end in a partial year (1992, 2012) are excluded.
- **Within-era range:** for a fifth, the minimum and maximum of its change over those windows.
- **Gradient:** change of Q1 minus change of Q4. This is the statistic of the v3.0 bridge tests:
  raw 2011→2013, 1.40 on their held-out half.
- **Halves:** the department-stratified random halves of the v3.0 audit (seed 20261202), used
  wherever a parameter is estimated on one part of the units and checked on the other.

## Step 3: the emulator (DMSP → reconstruction)

**Candidates:**
- **E0, persistence:** the base year's reconstruction is carried forward unchanged.
- **E1, multiplicative carry-forward:**
  R̂[p,τ] = R[p,b] · (D̃[p,τ] + k) / (D̃[p,b] + k), with D̃ the DMSP-like image on the 15″ grid,
  blurred by σs.
- **E2, additive increment:** R̂[p,τ] = max(R[p,b] + h(D̃[p,τ]) − h(D̃[p,b]), 0), with h the
  isotonic conditional mean of R given D̃ over the training years.
- **E3:** E1 where R[p,b] > 0, E2 where R[p,b] = 0.
- **Grid:** k ∈ {1, 3, 10} and σs ∈ {0, 1, 2} px.

**Tuning task:** base 2007 → targets 2008 and 2009; h is fitted on 1993–2007. The selected
candidate minimises the mean, over the two targets, of the median absolute municipal error
|ln Ŝ − ln S|.

**Test task:** base 2009 → targets 2010 and 2011; h is fitted on 1993–2009.

**Bars (test task, horizon 2, target 2011), all required:**
- **EM-1:** median absolute municipal error ≤ 0.10.
- **EM-2:** the median error of every fifth lies within ±0.10.
- **EM-3:** the median absolute error is below E0's.
- **EM-4:** the national total is within ±5 %.

**If the emulator fails:** steps 4–6 still run, and the failure is carried into every conclusion
that depends on the operator.

## Step 4: the forward operator H

**Form:** H(V) = T(K ∗ V), where:
- K is a normalised Gaussian mixture, (1 − w)·G(σ1) + w·G(σ2);
- T is a monotone (isotonic) map fitted as the binned conditional mean of the emulated 2013
  reconstruction given K ∗ V*₂₀₁₃.

**Kernel grid:** σ1 ∈ {0, 0.5, 1, 1.5, 2, 2.5, 3} px and (w, σ2) ∈ {(0, –), (0.1, 5), (0.2, 5),
(0.1, 10), (0.2, 10), (0.3, 10)}. The selection minimises the pixel-level squared error of
ln(x + 0.05) inside Bolivia, in 2013.

**Out-of-sample bars:** H is fitted on 2013 and applied to V*₂₀₁₂. Ŝ is compared with the
municipal sums of the emulated 2012 reconstruction, on units positive in both.
- **OP-1:** R² of ln S ≥ 0.80.
- **OP-2:** the slope of observed on predicted lies in [0.8, 1.2].
- **OP-3:** the median error of every fifth lies within ±0.15.

## Steps 5–6: the products

**A** is the *consistent* series on the reconstruction's scale: the reconstruction for 1992–2011,
H(V*) for 2012–2024. **B** is the *VIIRS-scale* series: V* for 2012–2024, and before that the
reconstruction times a per-unit link factor estimated on 2013–2016 and shrunk hierarchically
(METHODS §7).

**Seam tests: primary, all required for "harmonized across 2011→2012":**
- **A-1:** for every fifth, A's 2011→2013 change lies within that fifth's within-era range of A.
- **A-2:** A's 2011→2013 gradient lies within the range of A's within-era gradients.
- **A-3:** A's national 2011→2013 change lies within the range of A's within-era national
  two-year changes.
- **B-1, B-2:** A-1 and A-2 applied to B, with B's own within-era ranges.

**Within-VIIRS test, required for "harmonized across 2016→2017":**
- **A-4:** for every fifth, A's 2016→2017 change lies within the range of its other one-year
  changes from 2013→2014 to 2023→2024.
- **V-1 (the same test for V\*):** reported. Step 2 already shows that it fails for Q1.

**Synthetic back-cast, required for B's link and intervals:**
- **Setup:** inside the VIIRS era, link on W′ = 2021–2024 and back-cast 2013–2020 from A. The
  truth is S of V*. The hierarchical model and its intervals are refitted on W′.
- **SB-1:** median absolute log error ≤ 0.15 at every horizon from 1 to 8 years.
- **SB-2:** coverage of the 95 % intervals ≥ 0.85 over all unit-years.

**External benchmark (reported, no bar: its power is known to be low, BRG-03):**
- partial correlation of Δln S over 2001→2013 with the census changes 2001→2012 in electricity
  coverage and in the asset index;
- controls: 2001 electricity, ln S₂₀₀₁, ln population 2012 and ln area, as in the v3.0 bridge
  test T2;
- computed for raw, A and B, with paired-bootstrap 95 % CIs of the differences (2,000 draws,
  seed 20261202).

**Reported without bars:**
- A's and B's seam gradients against the raw 1.40;
- the cross-seam pixel overlap (Jaccard) of A;
- the share of B's pre-2012 unit-years taken from the prior only;
- A's within-VIIRS growth against V*'s, by fifth.

## Amendments

### Amendment 1 (2026-12-03, after step 3's tests ran): an emulator check within one satellite

**Result of record:** the emulator failed EM-1, EM-2 and EM-4 on the pre-registered test task
(2009 → 2011):
- median absolute municipal error 0.200;
- fifth biases up to +0.149;
- national error +5.4 %.

It passed EM-3: it beats persistence, whose error is 0.227.

**Why a second check:** the DMSP record changes satellite in 2010 (F16 → F18). The test task
crosses that change; the application (2011 → 2012, 2013) does not.

**Added check:** base 2010 → target 2011, both F18, with the same bars. It is reported next to the
pre-registered test and does not replace it.

**Outcome:** it fails as well, at a smaller error:
- median absolute error 0.167 against persistence's 0.253;
- fifth biases from −0.175 to +0.045;
- national error −5.0 %.

**Conclusion carried forward:** the reconstruction's year-to-year municipal changes are only partly
driven by DMSP. Any quantity calibrated on the emulated 2012–2013 images carries a municipal error
of about 0.17–0.20 log points, which the products must state as uncertainty.

### Amendment 2 (2026-12-03, after step 4's tests ran): link through the emulated overlap year

**Result of record:** the forward operator H passed OP-1 (R² 0.815) and OP-2 (slope 1.065), and
failed OP-3. Its fifth errors against the emulated 2012 are:
- +0.95 (Q1), +0.03 (Q2), −0.34 (Q3), −0.42 (Q4), −0.14 (Q5);
- in sample (2013) they are already +1.13, +0.26, −0.21, −0.22, −0.01.

That is the seam's own brightness-graded pattern. H reproduces the reconstruction's national total
(H(V*)/V* = 0.98–1.00) but not its allocation among municipalities.

**What was tried:** a two-scale operator, T conditioned on local and neighbourhood brightness at
2–15 km. It was explored on 2013 in a scratch script and did not remove the pattern: Q1's in-sample
error stays at +0.80 to +1.07.

**Interpretation:** the reconstruction has persistent, municipality-specific allocation errors.
Its land-cover inputs and DMSP's detection limits put light where VIIRS sees little, and miss
scattered dim light. These errors are not a function of VIIRS, so no operator applied to VIIRS
can reproduce them. They are, however, present in the emulated 2013 image, which carries each
municipality's own reconstruction level forward from 2011.

**Amended product B′ (the reharmonized series):**
- 2012–2024: S\*[i,t], the municipal total of V\*.
- 1992–2011: R[i,t] · L[i], where ln L̂[i] = ln S\*[i,2013] − ln Ŝ[i,2013], and Ŝ is the municipal
  total of the emulated 2013 reconstruction.
- **Hierarchical shrinkage:**
  - model: ln L̂[i] = x[i]′β + u[i] + ε[i], with u ~ N(0, τ²) and ε ~ N(0, σ²_Q);
  - x: brightness-fifth and department dummies;
  - σ²_Q: the emulator's horizon-2 error variance by fifth, on the tuning task (2007 → 2009),
    robust (1.4826·MAD)²;
  - τ² and β: iterative weighted least squares with a method-of-moments τ²;
  - posterior: L[i] = exp(w·ln L̂ + (1 − w)·x′β) with w = τ²/(τ² + σ²) and posterior
    variance (1/τ² + 1/σ²)⁻¹;
  - municipalities without an identified link take the prior, with variance τ² + x′Var(β̂)x.
- **Intervals:** 95 %, exp(±1.96 sd) around L[i].
- **Unit-years with R = 0:** missing, flagged as below the reconstruction's detection.
- **Reconstruction-scale twin:** S\*/L for 2012–2024, R for 1992–2011.

**Tests of B′:**
- B-1 and B-2 as pre-registered.
- **LC-1:** calibration of σ_Q on the held-out emulator tasks (test 2009 → 2011, Amendment 1
  2010 → 2011). The share of municipalities with |error| ≤ 1.96·σ_Q must be ≥ 0.85.
- The external benchmark as pre-registered.
- **Known weakness:** B′'s 2011→2013 change is the emulator's predicted change, so B-1 and B-2 test
  only that the link creates no abnormal jump. The link's accuracy is what LC-1 tests.

**The pre-registered products stay:** A and the H-linked B are still computed and tested by
`s6_validate.py`, and their results are reported next to B′'s.

### Erratum to Amendment 2 (2026-12-03, wording only: no method, test or result changes)

Amendment 2 says that "H reproduces the reconstruction's national total (H(V*)/V* = 0.98–1.00)".
The ratio in brackets is right, but it shows that H keeps **V\*'s** national total. Against the
emulated reconstruction, H's national total is +8.3 % in sample (2013) and −2.6 % out of sample
(2012) (`s4_operator.json`: `in_sample_2013`, `out_of_sample_2012`, `national_rel`). The in-sample
excess comes from interpolating T linearly in ln U between the centres of the wide top bins
(METHODS §6).

### Amendment 3 (2026-12-03, for v1.1, written before any of its analyses ran): the population-weighted mean, and a check against Cheng et al.'s own January–March 2012 reconstruction

**Status of v1.0:** every v1.0 method, test and result stands unchanged. This amendment adds a
second reharmonized measure and one new check. When it was written, the WorldPop grid had not been
downloaded and no monthly file of Cheng et al. had been read.

**(a) Check CM: Cheng et al.'s own January–March 2012 reconstruction.**

*Why a substitute:* v1.0 (DECISIONS H06) planned to replace the emulated 2013 with Cheng et al.'s
own 2012–2013 reconstruction. Their public release (HKU Data Hub, doi:10.25442/hku.31321315.v2)
has no such file:
- the annual reconstruction ends in 2011;
- the monthly reconstruction runs from April 1992 to March 2012, so the only reconstructed months
  after 2011 are January–March 2012 (`SVDNB_npp_simulated_201201..03.tif`, in `2012.zip`);
- VIIRS starts in April 2012, so no month is covered by both.

The direct test is therefore impossible. What can be tested is whether the emulator's 2011→2012
prediction points the way the reconstruction itself moved.

*Data:* the monthly reconstructions of January–March 2011 (`2011.zip`) and January–March 2012
(`2012.zip`), cropped to the VIIRS-like Bolivia window after checking that the grids align. R_Q1,y
is the mean of the three months.

*Statistics, on units with every quantity > 0:*
- actual change: a[i] = ln S(R_Q1,2012)[i] − ln S(R_Q1,2011)[i];
- emulator's predicted change: p[i] = ln Ŝ₂₀₁₂[i] − ln S(R₂₀₁₁)[i], from step 3's application
  (`work/emulated/recon_hat_2012.tif`);
- persistence's predicted change: 0.

*Bar:*
- **CM-1:** median |p − a| < median |a|, that is, the emulator beats persistence.

*Reported:* the fifth medians of p − a; the correlation of p and a; the national changes; and, as
a sanity check, the correlation across units of ln S(R_Q1,2011) with the annual ln S(R₂₀₁₁).

*Caveat, fixed now:* a is a first-quarter change and p an annual one, with Cheng et al.'s annual
temporal calibration applied only to the annual files. So no bar is set on the size of the
error.

**(b) The population-weighted mean (`ntl_pw_rh`).**

*Weights:* WorldPop 2024 (R2025A, constrained, 100 m; doi:10.5258/SOTON/WP00839), the weights of
the published `ntl_pw_mean`.
- Each populated 3″ cell goes to the unit containing its centre and reads the light pixel
  containing its centre.
- PW[i](x) = Σ_q w_q · x[p(q)] / Σ_q w_q over the unit's cells, with dark pixels counting as 0.
- **Reproduction check (reported):** the operator applied to the source rasters against the
  published `ntl_pw_mean`.

*Product:*
- 2012–2024: PW(V\*_t).
- 1992–2011: PW(R_t) · L_pw[i], with ln L̂_pw[i] = ln PW(V\*₂₀₁₃)[i] − ln PW(R̂₂₀₁₃)[i].
- σ²_pw,Q: the emulator's PW errors on the tuning task (2007 → 2009, horizon 2), robust
  (1.4826·MAD)², by fifth.
- Shrinkage, intervals, the prior for unidentified units and the reconstruction-scale twin: as for
  `ntl_sum_rh` (Amendment 2).
- Unit-years with PW(R_t) = 0 are missing and flagged.

*Tests, with the same definitions and windows as for total light:*
- **B-1pw, B-2pw:** B-1 and B-2 applied to `ntl_pw_rh`;
- **LC-1pw:** LC-1 with the PW errors of the held-out tasks (test 2009 → 2011, Amendment 1
  2010 → 2011) and σ_pw,Q, bar 0.85;
- **V-1pw (reported):** V-1 for PW(V\*);
- **External benchmark (reported):** the pre-registered benchmark with Δln PW over 2001→2013, and
  ln PW₂₀₀₁ (raw) in place of ln S₂₀₀₁ among the controls.
