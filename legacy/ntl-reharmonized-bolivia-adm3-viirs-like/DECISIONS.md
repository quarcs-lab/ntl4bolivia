# Decisions (v1.1)

Each entry says:
- **Decision:** what was chosen;
- **Why:** the reason;
- **Rejected:** what else was considered;
- **Evidence:** where the evidence is.

Entries marked **post hoc** were made, or revised, after the data for that step had been looked at.
Section numbers (§) refer to METHODS.md.

---

**H01: Pixel level inside an era, municipal level across the seam.**

- **Decision:**
  - The January 2017 change is corrected on pixels.
  - The 2011→2012 seam is bridged by a factor per municipality.
- **Why:**
  - Inside the VIIRS era, the same sensor observes the same pixels, and the 2017 change is a shift
    of their values (§4).
  - Across the seam, the two eras place dim light in different pixels (lit Jaccard 0.51, against
    0.70–0.77 within an era), so pixel values do not correspond.
  - The error is a stable property of each municipality's settlement pattern, with a within-fifth
    IQR of up to 2.0 log points (§2, §7.1).
- **Rejected:**
  - **Time-series smoothing of pixels or units across 2011–2012:** it blends two different maps,
    and it cannot tell a level shift from growth.
  - **Correction by brightness fifth or brightness curve alone:** it leaves the within-fifth spread.
- **Evidence:** `s0_diagnose.json`; `links.csv`.

**H02: The 2017 step is a constant additive offset, c0, on pixels with V > 0 from 2017 (post hoc
revision).**

- **Decision:**
  - c0 is the median of a split-year per-pixel step over the brightness bins where placebo steps
    are within ±0.05 nW.
  - B ∈ [0.05, 1): c0 = 0.0852.
- **Why:**
  - Per-pixel steps are flat across the identification bins (0.071–0.091), so an offset fits.
  - Cross-fitting on halves of the units gives 0.081–0.089, with held-out residuals of 0.01 nW or
    less.
- **Revision:** the first version estimated a brightness-dependent step c(B) in every bin. In bright
  bins it gave steps of several nW, with placebo steps of the same size, which is a misfit of the
  linear trend and not a step. It was replaced by the constant c0, before any later step existed.
  Also, the first placebo fit classed pixels by a year it also fitted (2015), so regression to the
  mean leaked into the placebo. It now classes by 2013 and fits 2014–2024. The main fit was
  split-year from the start: class by the mean of 2013 and 2015, fit on the even years.
- **Rejected:** a multiplicative step. The step in nW does not grow with brightness in the
  identified range.
- **Evidence:** `s2_step2017.json` (`bins`, `c0_cross_fitted`); figure 3.

**H03: One detection floor for the whole VIIRS era, F = 0.18 nW.**

- **Decision:**
  - **Rule:** the smallest 0.01-nW value at or above every year's 0.1 % quantile of positive values
    after the offset.
  - **Application:** values below F are set to 0 in every VIIRS year, 2012–2024.
- **Why:** EOG's background mask tightens over the era: the minimum positive value is 0.05 to 2016
  and 0.148 in 2017, and the 0.1 % quantile reaches 0.175 by 2023. A detection limit that changes
  over time adds spurious growth.
- **Cost:**
  - It removes 0.9–1.2 % of 2012–2016 light.
  - It makes Q1's 2016→2017 change larger: +0.42 against +0.28 at F = 0.05, where the 2016 level
    still counts light that 2017 could not record.
- **Rejected:** a higher floor. Q1's V-1 test passes only from F = 0.5, where Q1 keeps 29 % of its
  2013 light.
- **Evidence:** `explore_x1_floor.json`.

**H04: Brightness fifths from the published 2011 `ntl_pw_mean`.**

- **Why:**
  - It is the definition of the published seam claims (SEAM-02, SEAM-04), so the old and new results
    are comparable.
  - It is measured before the VIIRS era. (Corrected after the 2026-12 audit: the earlier wording
    said its noise is therefore independent of the years being tested. It is not: 2011 is the first
    year of the seam window and the last of the 2001→2011 window, so units dim in 2011 partly by
    chance are selected into Q1. The audit measured the effect: fifths formed on 2010 or the
    2005–2009 mean give the same raw seam (Q1 +1.36, +1.35), but Q1's reconstruction change
    2001→2011 depends on the grouping; METHODS §8.6.)
- **Ties:** broken by order (`rank(method='first')`).

**H05: Pixels dark in both 2013 and 2015 (B < 0.05) are not used to estimate c0.**

- **Why:** their median "step" is −0.17. It mixes newly detected pixels, pixels masked out, and
  noise at the floor. It is a mask effect, not an offset.

**H06: DMSP is the transfer standard across the seam, through an emulator of the reconstruction.**

- **Decision:** the candidates, tuning task, test task and bars are those in PREREGISTRATION step 3.
  The selected emulator is E2 (additive isotonic increment) with σs = 1 px.
- **Why:** DMSP is the only instrument observed continuously through 2011–2013. The reconstruction
  is a function of DMSP, so its response to DMSP changes can be learned on 1993–2011.
- **Result:** the emulator failed EM-1, EM-2 and EM-4, and beat persistence (EM-3). Amendment 1
  added a within-F18 check, which also fails.
- **How the failure is used:** it is carried as uncertainty (H12), not tuned away.
- **Not used:** Cheng et al.'s own DMSP-based reconstruction of 2012–2013, which would be a better
  overlap if it can be obtained from their data release. It is not among the local inputs, and
  fetching it is a download, which needs the owner's approval. It is the first candidate for v1.1
  (METHODS §10, item 8).
- **v1.1:** the release turned out not to contain a reconstructed 2012 or 2013 (PREREGISTRATION
  Amendment 3). Check CM uses the only reconstructed months after 2011 instead (H18).

**H07: Municipal 2017 step: correct only if identified beyond a pooled placebo band (post hoc
revision).**

- **Rule:** a municipal correction is applied only if some fifth's median step |κ_Q| exceeds the
  largest absolute placebo median, at 2015 or 2020, over all fifths (0.127).
- **Result:** none does, so no municipal correction is applied.
- **Revision:** the first rule compared each fifth with its own placebo. It flagged Q2
  (κ = 0.038), whose own placebos happened to be near zero, although Q1 and Q3–Q5 showed placebos of
  up to 0.127. A band taken from one fifth's two placebo years is too noisy. The rule was changed to
  the pooled band before any product was built.

**H08: The pre-registered forward operator H = T(K ∗ V) is kept as a reported failure. A two-scale
operator is not adopted.**

- **Result:** H passes OP-1 and OP-2 but fails OP-3, with fifth errors of +0.95 to −0.42 out of
  sample.
- **Two-scale exploration:** a T conditioned on local and neighbourhood brightness (1.9–15 km)
  leaves Q1's in-sample error at +0.80 to +1.07, with a worse pixel MSE.
- **Conclusion:** the reconstruction's municipal allocation is not a function of VIIRS (§6).
- **Evidence:** `s4_operator.json`; `explore_x2_twoscale.json`.

**H09: Link through the emulated overlap year 2013 (Amendment 2).**

- **Decision:** ln L̂[i] = ln S\*[i,2013] − ln Ŝ[i,2013].
- **Why 2013:** it is the only full year in which both the VIIRS value and an estimate of the
  reconstruction exist.
- **Rejected:**
  - **2012:** a partial year on the VIIRS side. Its link sits a median 0.18 lower (MAD 0.13).
  - **Averaging 2012 and 2013:** it mixes a partial year in, and the two links are not independent:
    both carry the same 2011 base.

**H10: No floor on H's output.**

- **Why:** H is an expected value. Flooring it at 0.05, as the reconstruction is floored, would
  remove expected light from dim pixels and bias municipal totals down. H is used only for the
  pre-registered products A and B.

**H11: Reconstruction-era unit-years with R = 0 are missing on the VIIRS scale.**

- **Decision:** they are left missing and flagged (`flag_rh_missing`, 307 unit-years).
- **Why:** zero in the reconstruction means "below DMSP's detection". The link is a ratio, so it
  cannot turn a zero into a level.
- **Rejected:** imputing them from the VIIRS-era level or from neighbours. That would put a model's
  guess where the data are silent. Users can impute with their own assumptions.

**H12: Measurement variance of the link from the emulator's out-of-sample errors.**

- **Decision:**
  - σ²_Q = (1.4826·MAD)² of the unit errors at horizon 2, on the tuning task (2007 → 2009), by
    brightness fifth.
  - The test task and Amendment 1's task are kept for checking calibration (LC-1).
- **Why:**
  - Horizon 2 matches the link (2011 → 2013).
  - MAD is robust to the few units with extreme errors.
  - The variance differs strongly by fifth (σ from 0.11 to 0.51).
- **Rejected:** the year-to-year variance of the ratio within a window. Test SB-2 shows it gives
  intervals that cover only 29 % of outcomes.

**H13: Empirical-Bayes shrinkage toward fifth and department means. Intervals cover the link only.**

- **Decision:** a normal–normal model, with β by weighted least squares and τ² by the method of
  moments (`common.shrink`).
- **Why:**
  - Unit links are noisy where the emulator is weakest (dim units), and shrinkage borrows strength
    from similar units.
  - Department dummies capture regional patterns of the reconstruction. The link is lowest in Beni.
- **Uncertainty not included:**
  - **β.** The posterior variance of identified units does not include the uncertainty of β. Its
    effect is small because identified units put little weight on the prior: it would raise their
    s.d. by 0.2 % at the median and 1.5 % at most (2026-12 audit). (The earlier reason, that the
    s.e. of the fifth effects, about 0.20, is small next to σ_Q of 0.11–0.51, was wrong for the
    bright fifths.) Prior-only units do include it.
  - **Time variation.** The intervals do not include variation of the link over time (METHODS §10,
    item 1).

**H14: Not treated in v1.0: the DMSP-like panel, `ntl_pw_mean`, and other WorldPop-weighted
measures.**

- **Why:**
  - The population-weighted measures need WorldPop's 3″ grid. Getting it would mean a download or an
    Earth Engine export, which need the owner's approval.
  - The DMSP-like panel has its own seam, of a different nature (VIIRS-derived after 2013), and
    needs its own diagnosis.
- **v1.1:** `ntl_pw_mean` is reharmonized (H19). The DMSP-like panel is treated in its own package,
  `../ntl-reharmonized-bolivia-adm3-dmsp-like/`.

**H15: Lit-area and lit-mean measures are not linked across the seam.**

- **Why:** a lit pixel in the reconstruction and a lit pixel in VIIRS are different objects (§2.1),
  so no single factor maps one onto the other.
- **What is provided instead:**
  - the source rasters' lit measures, unchanged (`lit_share_raw`, `ntl_mean_lit_raw`);
  - V\*-based measures for 2012–2024 (`lit_share_v`, `ntl_mean_lit_v`).

**H16: The pre-registration is internal.**

- **What it is:** PREREGISTRATION.md was written by the analyst in the same session as the
  analysis, after steps 1–2 and before steps 3–6. It was not deposited externally.
- **Protection:**
  - Step 6 records its SHA-256.
  - Amendments and one wording erratum are appended, never edited in place.
  - Git protects it from the first commit onward.
- **How to describe it:** in a paper, as a pre-specified analysis plan with documented amendments.

**H17: Fixed numerical settings.**

| setting | value | why |
|---|---|---|
| sub-grid | 5 × 5 at 3″ | WorldPop's grid; reproduces the published panel |
| lit threshold | 0.4 nW | the published panel's (its decision D29) |
| floor of reconstruction and emulator | 0.05 nW | the reconstruction's own minimum, 0.0501 |
| log offsets in pixel metrics | ln(x + 0.05) for kernel selection and emulator correlation; ln(x + 0.1) for the diagnostics | a floor-sized offset; not used in any product |
| placebo tolerance | ±0.05 nW | about half the size of the step to be identified |
| random seed | 20261202 | the published v3.0 audit's; department-stratified halves and the bootstrap |

---

## Added in v1.1

**H18: Check CM against Cheng et al.'s January–March 2012, in place of the direct test.**

- **Decision:** compare the emulator's 2011→2012 prediction with the reconstruction's own change
  from January–March 2011 to January–March 2012. Bar CM-1: the emulator beats persistence. No bar
  on the size of the error (PREREGISTRATION Amendment 3(a); METHODS §5.5). The bar has no margin
  for sampling noise; the 2026-12 audit's bootstrap CI of the difference, [−0.059, +0.007],
  includes 0 (METHODS §8.7).
- **Why:**
  - The release has no reconstructed 2012 or 2013 year, and no month that VIIRS also covers.
  - January–March 2012 is the only reconstruction after 2011.
  - Comparing the same months of 2011 removes the seasonal cycle.
- **Rejected:**
  - **comparing January–March 2012 with the annual 2011:** it mixes a season with a year (the
    first quarter of 2011 is 86 % of the annual nationally);
  - **using January–March 2012 as the link's overlap:** three months of a year that VIIRS covers
    only from April are not an overlap.
  - **a bar on the error's size:** a first-quarter change and an annual one differ by construction,
    and only the annual files are calibrated to the 2013 annual composite. (Corrected after the
    2026-12 audit: the earlier wording said only the annual files carry Cheng et al.'s temporal
    calibration, but their monthly files are corrected month by month against VIIRS months of
    2012–2013.)
- **Evidence:** `s7_cheng_monthly.json`; `inputs/cheng_monthly/fetch_log.json`.

**H19: The population-weighted mean gets its own link, built like total light's.**

- **Decision:** ln L̂_pw = ln PW(V\*₂₀₁₃) − ln PW(R̂₂₀₁₃), with σ²_pw,Q from the emulator's PW
  errors on the tuning task. Shrinkage, intervals, prior and twin as for total light (METHODS §7.6).
- **Why:**
  - PW weights the pixels where people live, which the two eras light very differently.
  - The PW links differ from the total-light links: by a median of 4.4 log points in Q1 (+5.55 against +1.19).
  - The same construction keeps the two measures comparable, and lets the same tests apply.
- **Rejected:**
  - **scaling PW by the total-light link:** it ignores where in the unit the light falls;
  - **a PW from the reharmonized pixels:** there are no reharmonized era-1 pixels, only unit
    factors.
- **Result:** B-1pw and B-2pw pass. LC-1pw fails (0.80): the stated intervals are too narrow.
- **Evidence:** `s5_products.json` (link_pw); `s6_validate.json` (pw).

**H20: Download only what is needed, keep it small, and record its checksums.**

- **Decision:**
  - **WorldPop:** the 28.8 MB Bolivia grid is downloaded directly, not exported from Earth Engine.
  - **Cheng et al.:** only the six monthly members are read, by HTTP range requests, and only their
    Bolivia windows are kept (0.8–0.9 MB each).
  - **Checks:** each kept file is checked against its SHA-256 before use (`inputs/README.md`).
- **Why:**
  - A direct download spends no Earth Engine quota and writes nothing to the owner's Drive.
  - It is the grid behind the published panel's weight; the reproduction check confirms it
    (METHODS §3).
  - The two zips are 5.2 GB; the six members are 1.6 GB compressed.
- **Rejected:** an Earth Engine export of WorldPop; downloading the full zips.
- **Evidence:** `inputs/README.md`; `s1_inputs_and_weights.json`.

## Added in v1.1.1

**H21: Correct the documents after the 2026-12 audit; change no method, value or pre-registered
result.**

- **Decision:** the statements that the audit found wrong or overstated are corrected in README,
  METHODS (listed in §12, "Errata of v1.1.1"), DECISIONS (H04, H13, H18) and `inputs/README.md`.
  The products, the tests and their bars are unchanged.
- **Why:**
  - The audit reproduced every output (`AUDIT_2026-12.md`). What it found concerns what the results
    mean: the intervals' calibration, the power of the seam tests, the benchmark, and the wording
    about Cheng et al.'s release.
  - Changing the shrinkage model (τ² by fifth), the anchor (a multi-year VIIRS mean) or the blur's
    zero threshold would change pre-registered methods. They are recorded as recommendations for a
    future version with its own amendment, with their measured effects (METHODS §5.2, §10).
- **Rejected:**
  - **editing PREREGISTRATION.md:** step 6 records its SHA-256; its wording is corrected in METHODS
    §12 instead, as for the earlier erratum;
  - **widening the published interval columns:** the factors are estimated on four held-out tasks
    and would become a new, untested method; §11 gives them as guidance.
- **Evidence:** `AUDIT_2026-12.md`; `audit/2026-12/results/*.json`.
