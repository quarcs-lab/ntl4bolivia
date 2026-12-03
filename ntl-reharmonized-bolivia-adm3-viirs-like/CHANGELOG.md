# Changelog

## v1.0 (2026-12-03): first version, not yet released

This is the order in which the work was done, all on 2026-12-03. METHODS §12 explains why the order
matters.

### 1. Diagnosis (exploratory)

These were scratch scripts, later consolidated as `s0_diagnose.py`.

- **Pixel agreement across the seam:**
  - correlation, lit-pixel overlap and calibration curves;
  - what DMSP sees, by VIIRS brightness;
  - whether the January 2017 change is additive.
- **Conclusion:** across the seam the two eras disagree about where the dim light is. In 2017 the
  same pixels shift.

### 2. Steps 1–2

- **Step 1.** Input checksums; zonal weights on the 93 m sub-grid; reproduction of the published
  panel.
- **Step 2.** The January 2017 offset, the common floor, and the municipal step check.
  - **Post-hoc revisions** before any later step existed: DECISIONS H02 (constant offset instead of
    a brightness curve; the placebo's classing year) and H07 (pooled placebo band).
  - **Floor exploration:** `explore/x1_floor.py` (DECISIONS H03).

### 3. PREREGISTRATION.md v1.0

Written after steps 1–2 and before steps 3–6. It fixes:

- the emulator, operator and product designs;
- every test and its bar;
- the external benchmark.

### 4. Step 3, the emulator

- **Result:** it fails EM-1, EM-2 and EM-4 and passes EM-3.
- **Amendment 1:** a within-satellite check (F18, 2010→2011). It fails too, at a smaller error.

### 5. Step 4, the forward operator

- **Result:** it passes OP-1 and OP-2 and fails OP-3, with fifth errors that repeat the seam's own
  pattern.
- **Two-scale variant explored** (`explore/x2_twoscale.py`): not adopted.
- **Amendment 2:** the link through the emulated 2013 (product B′), its shrinkage and variance, and
  test LC-1. It states, before validation, that B′'s seam tests are weak by construction.
- **Step 3 rerun** to save each unit's emulator errors (`work/emulator_unit_errors.csv`). The
  selected emulator and its results did not change.

### 6. Steps 5–6

- **Step 5:** products A, B and B′; the links; the V\* rasters; the variable dictionary.
- **Step 6:** every pre-specified test; the external benchmark; the figures.
- **Results:**
  - A and B fail their seam tests.
  - B′ passes B-1, B-2 and LC-1.
  - V-1 fails (Q1, Q2).
  - SB-1 passes and SB-2 fails.

### 7. Documentation and checks

- **Code:**
  - `s0_diagnose.py` recomputes the diagnosis with the step-1 mask and DMSP resampled to the 15″
    grid. The scratch version compared DMSP on an approximately aligned 30″ grid.
  - The scratch explorations became `explore/x1_floor.py` and `explore/x2_twoscale.py`, which record
    their results.
- **Erratum to Amendment 2,** wording only: H keeps V\*'s national total, not the reconstruction's.
- **Documents:** README, METHODS, DECISIONS, REPLICATION, this changelog, and `run_all.sh`.
- **Clean rebuild** from the inputs (`work/` and `outputs/` deleted) to check that every product is
  reproduced. The result is in REPLICATION.md §5.
