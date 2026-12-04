# Changelog

## v1.0.1 (2026-12-04): documents corrected after the 2026-12 audit

No method, product value, test or pre-registered result changes; outputs and SHA256SUMS are
unchanged. An independent technical audit (`AUDIT_2026-12.md`; `audit/2026-12/`) reran the
pipeline (every output reproduced) and recomputed the main results in separate code. Corrected:

1. **README:** the status table and "Read before use": "calibrated" → the bars pass pooled, with
   the dim fifths' shortfall; shrinkage and the B-1s failure; the 2009 cause; growth of sums under
   the two anchors; seven extreme links; the pre-registration's timing.
2. **METHODS:** Summary, §1.1, §1.3, §1.5, §2.3, §3, §4.1, §4.2, §5.1, §5.5, §6.1–§6.3, §7, §8.2,
   §8.4, §9.1, §10 (items 2, 4, 10; new 12–13), §11, §12 (new "Errata of v1.0.1").
3. **DECISIONS:** M01, M05 and M09 corrected; new M15.

## v1.0 (2026-12-03): first version, not yet released

This is the order in which the work was done, all on 2026-12-03. METHODS §12 explains why the order
matters.

### 1. Diagnosis (exploratory)

These were scratch scripts, later consolidated as `s0_diagnose.py`.

- **Pixel agreement** across the 2013→2014 switch (Jaccard 0.61 against 0.77 and 0.85 inside each
  era).
- **Municipal changes by brightness fifth:** Q2 +0.87 to Q5 −0.10 at the switch; no Q1 unit lit by
  DMSP in 2013.
- **The 2009 gap:** no pixel at DN ≥ 55.
- **The derived era's January 2017 step:** Q3 +0.39, κ identified in Q2 and Q3.
- **DMSP's year-to-year noise** by fifth.

### 2. Exploration of design choices

- **x1** (`explore/x1_step2017_options.py`): three treatments of the 2017 step. The offset transfer
  was chosen (DECISIONS M04).
- **x2** (`explore/x2_emulator_forward.py`): an isotonic map against the tree emulator, both applied
  forward to 2015–2017. The trees were chosen (DECISIONS M03).
- **A first 2009 rule,** which replaced every capped pixel, was tried on mimicked years. The
  pre-registered rule adds an adjacent-year condition and a DN ≥ 45 margin.

### 3. PREREGISTRATION.md v1.0

Written before the emulator's tuning and test tasks, the population weights, the link, the
shrinkage, any reharmonized value, the calibration checks and the external benchmark. It fixes:

- the 2009 rule and its check TC-1;
- the offset transfer and its reported checks;
- the emulator, its tasks and bars EM-1 to EM-4;
- the link, its variance, the shrinkage and the products;
- the tests B-1, B-1s, B-2, B-3, LC-1 and NC-1, and the external benchmark.

### 4. Steps 1–6, each run once as pre-registered

- **Step 1:** the input checksums, the zonal weights and the population weights (WorldPop 2024,
  from the reharmonized VIIRS-like product's `inputs/`). The published `ntl_sum` and `ntl_pw_mean`
  are reproduced.
- **Step 2:** TC-1 passes on all three mimicked years. 359 pixels are repaired in 2009.
- **Step 3:** EM-1, EM-3 and EM-4 pass. EM-2 fails on two of three test tasks. The emulated 2013
  and the offset transfer are computed.
- **Step 4:** 199 identified total-light links and 196 population-weighted ones.
- **Step 5:** the panel, 11,319 rows and 39 columns, and its dictionary.
- **Step 6:**
  - B-1, B-2, B-3, LC-1 and NC-1 pass, for both measures where defined.
  - B-1s fails in Q3, for both measures.
  - V-1d passes; κ is no longer identified.
  - The census benchmark shows no gain.
- **Fixes during the first runs:**
  - pandas 3 keeps NaN in `stack()`, which made σ_ε NaN; fixed with `.stack().dropna()` (steps 0
    and 4);
  - κ's placebo band was set by a single Q1 unit; it is now computed over fifths with at least 10
    units, as the pre-registration's κ definition states.

### 5. Documentation and checks

- **Figure 2:** two annotations overlapped the lines and each other; they were moved.
- **Step 1:** the recorded count of checked inputs omitted WorldPop (71 instead of 72); corrected.
- **Provenance:** every step's JSON now records the scipy and scikit-learn versions.
- **Documents:** README, METHODS, DECISIONS, REPLICATION, this changelog, and `run_all.sh`.
- **Clean rebuild** from the inputs (`work/` and `outputs/` deleted) to check that every product is
  reproduced. The result is in REPLICATION.md §5.
- **METHODS §1.5 (2026-12-04),** "Global calibration and the country scale". It states:
  - how Chiovelli et al. train, test and validate the join, and at what scale;
  - why those checks leave the municipal switch untested;
  - what Bolivia's national total and fifths show at the switch.

  The Summary points to it. No method, test or number changes.
