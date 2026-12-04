# Changelog

## v1.1.1 (2026-12-04): documents corrected after the 2026-12 audit

No method, product value, test or pre-registered result changes; outputs and SHA256SUMS are
unchanged. An independent technical audit (`AUDIT_2026-12.md`; `audit/2026-12/`) reran the
pipeline (every output reproduced) and recomputed the main results in separate code. Corrected:

1. **README:** the status table and "Read before use": the seam tests pass by construction; LC-1
   passes pooled but the intervals are too narrow (factors by fifth); the benchmark's asset gain does
   not survive a multiple-comparison correction; CM-1 is within noise; the dimmest fifth's era-1
   light grows the least of any fifth, and whether it falls depends on the grouping year.
2. **METHODS:** Summary, §1, §4.3–§4.5, §5.2, §5.5, §6, §8.2–§8.7, §10 (items 1, 2, 4, 5, 6, 8; new
   11–13), §11, §12 (new "Errata of v1.1.1").
3. **DECISIONS:** H04, H13 and H18 corrected; new H21.
4. **`inputs/README.md`:** Cheng et al.'s released files, not their publication.
5. **`harmonize/common.py`:** the blur's comment no longer calls the 10⁻⁹ threshold round-off. Code
   unchanged.

## v1.1 (2026-12-03): the population-weighted mean and check CM, not yet released

Every v1.0 method, test and number is unchanged. This was checked after the rebuild: the v1.0
columns of the panel and the v1.0 keys of every step's JSON are identical (REPLICATION.md §5).

1. **PREREGISTRATION Amendment 3,** written before any of its analyses ran, and before WorldPop or
   any monthly file had been downloaded. It defines:
   - (a) check CM against Cheng et al.'s January–March 2012 reconstruction, the substitute for the
     direct test that v1.0 planned (their release has no reconstructed 2012 or 2013);
   - (b) the population-weighted mean `ntl_pw_rh`, its link, its variance and its tests.
2. **Downloads** (`inputs/README.md`, with the owner's approval):
   - WorldPop 2024 for Bolivia (28.8 MB);
   - Cheng et al.'s monthly reconstruction for January–March 2011 and 2012: six members of two zips,
     about 1.6 GB read by HTTP range requests and cropped to Bolivia (0.8–0.9 MB each);
   - the fetcher and its range reader are in `inputs/cheng_monthly/`.
3. **Step 1:** the WorldPop checksum and the population weights. The published `ntl_pw_mean` is
   reproduced (median gap 0.02 %).
4. **Step 3:** the unit-error file gains the emulator's PW errors. The emulator and its results are
   unchanged.
5. **Step 5:** the PW link and 12 new panel columns, after v1.0's 28. The links file gains the PW
   columns.
6. **Step 6:** B-1pw and B-2pw pass, V-1pw passes, LC-1pw fails (0.80), and the PW external
   benchmark is reported. New fig. 6. Its title first named the wrong window and its y label was
   clipped; both were corrected and the step rerun.
7. **Step 7 (new):** check CM passes, narrowly (0.249 against 0.268). New fig. 7.
8. **Documents:** README, METHODS (§3, §5.5, §7.6, §8.7, §10–12), DECISIONS (H06 and H14 updated;
   H18–H20), REPLICATION, `run_all.sh` (step 7), `inputs/README.md`.
9. **Clean rebuild** from the inputs.
10. **Documents (2026-12-04):**
    - METHODS gains §1.5, "Global calibration and the country scale". It states:
      - how Cheng et al. train, calibrate and evaluate the join, and at what scale;
      - why those checks leave the municipal join untested;
      - what Bolivia's national total and dimmest fifth show at the seam.
    - The Summary points to it.
    - No method, test or number changes.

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
