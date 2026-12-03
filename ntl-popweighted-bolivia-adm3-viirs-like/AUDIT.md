# Construction audit of the Bolivia 343 night-light panel (v1.0 → v2.0), the documentation audit of v2.1, and the v3.0 audit

**Date:** 2026-12-02. **Scope:** everything that turns the source rasters and boundaries into the
delivered panel: the Earth Engine script, the delivered CSVs, the Stata build, the anomaly notebook
and the documentation. **Purpose:** to establish how far the levels and growth rates can be trusted,
fix what is wrong, and record the evidence. The credibility benchmarks are in
`bolivia343_validation.ipynb`, and the user-facing summary in
`viirs-like-via-bolivia343-boundaries/METHODS.md` §5–§6.

**Method:**
1. **Desk review.** A line-by-line review of `ntl-popweighted-bolivia-adm3-viirs-like.js`,
   `build_bolivia343_panel_dta.do` and the notebooks. Every claim was re-derived from the delivered
   files.
2. **Independent review.** A second reviewer worked read-only, without the author's conclusions.
   Every one of its findings was re-measured before acceptance; one count it reported was corrected.
3. **Print-only Earth Engine probes** (P1–P6) in the Code Editor. They queued no task.
4. **Re-export and regression gate.** The v2.0 panel was re-exported, and every unchanged column was
   compared with v1.0.

Probe scripts:
- `tools/audit_probes/probes_bolivia343.js` (P1–P5);
- `probes2_bolivia343.js` (P2b, P3b, P5b/P5c);
- `probes3_bolivia343.js` (P6).

**How to read §1–§5 after v3.0.** Sections 1–5 are the record of the v2.0 and v2.1 audits, kept as
they were. Their numbers describe the **version-2.1 files** (in the data package's `archive/v2.1/`),
and the claims they cite are recomputed on those files: where a v2.1 number differs from its v3.0
value, the claim carries the suffix `h` (for example [POP-19h]). The v3.0 audit is §6.

---

## 1. Findings

| id | area | finding | severity | resolution in v2.0 |
|---|---|---|---|---|
| A1 | seam / docs | "`ntl_pc` has no 2012 level break" holds only nationally. Unit by unit the break is brightness-dependent in **every** measure: median Δln `ntl_sum` into 2012 is +1.17 in the dimmest fifth and −0.27 in the fourth, against 0.05–0.08 in a typical year | documentation error that would bias growth work | docs corrected everywhere; the seam rules table is in METHODS §5.3 |
| A2 | transform | `ln(x + ε)` uses a pooled ε sized for the VIIRS era. 40 % of 1992–2011 `ntl_pw_mean` values lie below it. Median growth 1992→2011 is 0.045/yr vs 0.077/yr in pure logs, and the 1992–2011 β-slope flips from −0.013 to +0.007 | changes conclusions | pure logs `lnp_*` added and recommended; the notebook's σ/β statements re-checked and corrected; `ln_*` kept for the detectors |
| A3 | Earth Engine | `Mean_NTL = lit_sum / lit_count` divides a **coverage-weighted** sum by a **whole-pixel** count. P6 measured on Colcapirhua: weighted 142.96 vs counted 174 pixels. v1 means were low by 4 % at the median, by more than 20 % in 6 % of lit unit-years, and up to ×255 in sliver cases. `lit_share` had the same mismatch | defect, changes values | new bands give coverage-weighted counts `N_LitW` / `N_ValidW`; `Mean_NTL` and `lit_share` redefined; v1 values recoverable |
| A4 | Stata | Spatial-change anomaly types carry their window in the string, so a flag found in both VIIRS windows was counted twice: 69 of 130 distinct flags in v1 | minor defect | window stripped before the de-duplication; the Python check mirrors it |
| A5 | docs / data | **1992 is also an April–December mean**: the reconstruction's monthly inputs start in April 1992. P2b: the monthly asset holds 9 months for 1992, and the annual value is close to their mean. Docs said 2012 was "the only partial year" | documentation error | `partial_year` added (1992, 2012); docs corrected; partial-year bias measured (P2) |
| A6 | measure | `Sum_NTL` adds pixel values, and 15″ pixels shrink southwards: northern pixels are 6.6 % larger than southern ones (correlation of pixel area with latitude 0.99). Southern units' levels are overstated relative to northern ones | bias in levels only | `SumArea_NTL` (radiance × km²) added |
| A7 | population | The light-grid resampling conserves the national total but moves single small units: −7.8 % to +14.4 % vs a native 100 m sum (P4; 40 smallest units; Tito Yupanqui −6.7 %) | bias in small-unit population levels | native sum `PopNative` exported in the yearly series (`pop_wp_native`); documented |
| A8 | population | WorldPop R2025A 2024 vs census 2024: national +8.4 %; unit ratios 0.52–1.89 (5–95 %, WorldPop's native sum); department totals −46 % (Pando) to +48 % (Potosí); 2015→2024 growth correlation 0.18 | per-person levels unreliable | census population interpolated to every year (`pop_census`); `ntl_pc_census` recommended |
| A9 | Earth Engine | Coverage weights of neighbouring units overlap. Σ over the 343 units of a constant image = 5,221,840 pixel-equivalents vs 5,206,740 over their union (+0.29 %, P3b); for light the excess is +0.37 %, +0.48 % and +0.55 % in 1995, 2012 and 2024 (P3). Polygon areas sum exactly to the union | small, documented | documented (an Earth Engine property; per-unit coverage matches the equal-area area to −0.06 %). **v3.0 cold read (§6.7, CR5): the reading is wrong.** Each unit's coverage-weighted count matches its own area (−0.15 % to +0.07 %, PART-01), so the units do not overlap; the excess is the union reduction falling short |
| A10 | INE codes | Seven units were renumbered between INE's 1992/2001 online code list and the 2024 list (Lake Titicaca: Huarina, Santiago de Huata, Huatajata, Chua Cocani; Santa Cruz: San Julián, San Antonio de Lomerío, San Ramón). Joining by code misassigns them | trap for users | handled by name in `build_bolivia343_benchmarks.py`; documented |
| A11 | reproducibility | The anomaly notebook's builder and narrative lived only in a session scratchpad | reproducibility gap | committed as `tools/build_anomaly_notebook.py` and `tools/anomaly_notebook_narrative.py` |
| A12 | docs | README called the series "thirty-three years on one instrument family"; the do-file said the reconstruction "lights many more dim pixels than VIIRS" (true only for 2011 vs 2012: mean lit share 0.081 in 1992–2011 vs 0.096 in 2012–2024 and 0.098 in 2013–2024); README suggested `N_Lit / AreaEA_km2` as an electrification measure (whole-pixel counts inflate it) | documentation errors | corrected |
| A13 | source | Annual vs mean of the monthly asset over Bolivia (P2): sums differ by −2.0 % (2011), +0.9 % (2013) and +0.1 % (2020). 2012 matches the April–December mean (mean |Δ| 0.0004) far better than the January–December one (0.0042) | consistent with the paper; the monthly asset may be a slightly different release | recorded |
| A14 | source | Detection floor: no annual value in (0, 0.05] in any probed year. The reconstruction has 42–51 k pixels in (0.05, 0.1]; VIIRS 2012/2013 has 9 k / 5 k; 2018 and 2024 have none, and 2024 has only 51 in (0.1, 0.25]. The floor rises within the VIIRS era (P5; monthly minimum positive 0.05 in all probed months, P5c) | may move the lit share within VIIRS | documented as untested-for-impact |

**Not tested, by decision:** fires and gas flares; comparisons with other satellite products.

---

## 2. Checks that passed

**Earth Engine logic.** These were reviewed by both reviewers and confirmed by probes or data:
- **Asset.** `viirs_like_annual` has 33 images, `system:index` `viirs_like_annual_1992 … _2024`,
  `system:time_start` on 1 January of each year, band `b1`, 32-bit float. Its grid is EPSG:4326 at
  0.0041666667°, origin −180.0020833° / 75.0020833° (pixel centres on round degrees). Native scale is
  463.83 m. There is no scale factor, and the values are radiance (P1).
- **One grid.** All 33 images share one CRS and transform, asserted by a new always-on print.
  `ntlProj` taken from the first image is therefore exact for every year.
- **Reducer keys.** `lit_sum`, `lit_count`, `raw_count`, `popXntl_sum`, `popObs_sum` from the
  multi-band stack, and `pop_sum` / `lit_pop_sum` from the two-band table, all populated. The new keys
  `litw_sum`, `validw_sum` and `litArea_sum` follow the same rule.
- **Masks and licensing.** The lit mask is `raw > 0`. `max(0)` is idle (no negative pixel), and
  `unmask(0, false)` is in place. Blanks are licensed explicitly: `Mean_NTL` is blank exactly in the
  389 unit-years with `N_Lit = 0`.
- **Population chain.** Zero-filled, pinned, conserving. The national raster total is 12,328,820 vs
  12,318,542 on the units (−0.08 %). v2.1 corrected the cause: 2,231 people (0.02 %) lie outside the
  343 polygons, and 8,047 (0.07 %) are lost between the native-resolution sum over the polygons and the
  light-grid sum [POP-19h]. The new yearly chain reproduces the panel's
  2024 `Population` with a relative difference of exactly 0 (MUST-print).
- **Export selectors** are explicit, and the 20 columns are in the documented order.

**Regression gate (v2.0 re-export vs v1.0).**
- Every v1.0 column except `Mean_NTL` is identical to within 6.7 × 10⁻¹⁶ relative. `N_Lit`,
  `N_Valid`, `Population` and the areas are bit-identical.
- `Mean_NTL` (v1) = `Sum_NTL / N_Lit` and `Mean_NTL` (v2) = `Sum_NTL / N_LitW`, both to 1e-12.

**Delivered data.**
- Keys are unique and the panel balanced (343 × 33).
- `N_Valid`, `Population` and the areas are constant within each unit.
- `PWObsShare` = 1 to within 6e-16.
- `Mean_NTL` = `Sum_NTL / N_LitW`.
- The 389 dark unit-years are exactly the blanks.

**Stata build and cross-check.**
- Every assertion in `build_bolivia343_panel_dta.do` passes. `check_bolivia343_panel_dta.py`
  re-derives all 51 variables: 63 of 63 checks pass.
- The `.dta` is format 118. It opens in Stata 18.0 with `datasignature confirm` and is strongly
  balanced.
- The CSV twin equals the `.dta` to 1e-15. Stata's default `export delimited` writes doubles with too
  few digits (measured: up to 5e-12 relative), so the build sets a 17-significant-digit format and
  exports with `datafmt`.

**Benchmarks** (`build_bolivia343_benchmarks.py`).
- Census national totals equal INE's for all four censuses.
- The 2001 and 2012 343-unit bases are read directly with `tools/redatam_counts.py`. The R package
  `redatamx` 1.3.0 segfaults on them on macOS. The decoding was validated three ways:
  - the not-applicable count, 312,749, equals the base's own record report;
  - the person pointer ends at 8,274,325;
  - aggregating the 343 units to the 339-unit geography reproduces INE's online 2001 table exactly for
    327 of 339 units, and the 12 others are fully explained by the documented transfers.
- The department GDP tables agree with INE's national-by-department table to 1e-6.

---

## 3. Probe record

**P1. Asset identity.**

| | annual (`viirs_like_annual`) | monthly (`viirs_like_monthly`) |
|---|---|---|
| images | 33, 1992–2024 | 393, 1992-04 → 2024-12 |
| band | `b1`, float32 | `b1`, float32 |
| grid | 15″ | same grid |

**P2. Annual vs the mean of the monthly asset**, sums over unit pixels:

| year | annual | mean of 12 months | mean Apr–Dec | mean abs. pixel difference (12 / Apr–Dec) |
|---|---|---|---|---|
| 2011 | 214,790 | 219,248 | 230,429 | 0.0035 / 0.0065 |
| 2012 | 226,249 | 220,273 | 224,226 | 0.0042 / **0.0004** |
| 2013 | 257,044 | 254,838 | 270,060 | 0.0004 / 0.0038 |
| 2020 | 382,022 | 381,593 | 385,900 | 0.00008 / 0.0029 |

An April–December mean exceeds the full-year mean by +5.1 % (2011), +6.0 % (2013) and +1.1 % (2020).

**P2b. 1992.** The monthly asset holds 9 months (April–December). Annual sum 83,939 vs their mean
86,663; mean abs. difference 0.0018.

**P3 / P3b. Partition.**

| quantity | sum over the 343 units | over their union | excess |
|---|---|---|---|
| light 1995 | 119,688 | 119,249 | +0.37 % |
| light 2012 | 226,155 | 225,071 | +0.48 % |
| light 2024 | 447,918 | 445,466 | +0.55 % |
| constant image (pixel-equivalents) | 5,221,840 | 5,206,740 | +0.29 % |
| area (km²) | 1,072,370 | 1,072,370 | 0 |

**P4. Population conservation.**
- The BOL raster totals 12,328,820 (2024).
- Per unit, light-grid vs native 100 m over the 40 smallest units: median −0.2 %, mean |Δ| 1.45 %,
  range −7.8 % to +14.4 %.
- From the v2.0 series (all 343 units, 2024): median −0.03 %, range −7.75 % to +14.43 %, and 5 units
  beyond ±5 %.

**P5. Pixels inside the units by annual radiance bin:**

| year | (0, 0.05] | (0.05, 0.1] | (0.1, 0.25] | (0.25, 0.5] | (0.5, 1] | > 1 |
|---|---|---|---|---|---|---|
| 1995 | 0 | 42,722 | 23,746 | 10,788 | 7,639 | 13,643 |
| 2011 | 0 | 51,406 | 38,835 | 18,333 | 12,087 | 22,132 |
| 2012 | 0 | 9,076 | 21,497 | 14,122 | 10,329 | 19,651 |
| 2013 | 0 | 4,912 | 25,001 | 17,592 | 12,669 | 22,226 |
| 2018 | 0 | 0 | 13,629 | 37,370 | 25,587 | 32,672 |
| 2024 | 0 | 0 | 51 | 49,167 | 49,677 | 46,241 |

**P5c.** The monthly minimum positive value is 0.05 in every probed month (1995, 2005, 2011, 2012, 2013,
2018, 2024).

**P6. Coverage weights, unit by unit (2024):**

| unit | coverage-weighted pixels | whole pixels | Σ pixel area | equal-area area |
|---|---|---|---|---|
| Colcapirhua | 142.96 | 174 | 29.189 km² | 29.206 km² |
| Sucre | 8,302.6 | 8,704 | 1,680.6 km² | 1,680.7 km² |
| Tito Yupanqui | 62.7 | 89 | — | — |

Identical with `reduceRegion` and with `crs` + `crsTransform`.

---

## 4. What v2.0 does not settle

- **Fires and gas flares** in the VIIRS monthly composites; not tested, by decision.
- **The detection floor (A14):** its effect on lit share within the VIIRS era would need a fixed-threshold
  re-export (for example lit = radiance > 0.25) to measure.
- **WorldPop's within-unit settlement pattern**, on which `ntl_pw_mean` relies.
- **Licenses** of the Cheng et al. dataset and of the SDSN boundary file.
- **The reconstructed era's credibility** beyond the benchmarks here. Comparisons with the raw DMSP
  stable lights or other harmonised products were outside the chosen scope.

These are now entries L12, L13, L06, L17 and L02 of the limitations register in
`viirs-like-via-bolivia343-boundaries/QUALITY.md`, which ranks them in §4, with the test that would
settle each one.

---

## 5. Documentation audit (v2.1, 2026-12-02)

### 5.1 The claims register and the clean-room rebuild

**Scope:** every number stated in the dataset documentation, and whether the files can be rebuilt by
someone else. **Method:**
1. **A claims register.** `verify_bolivia343_claims.py` recomputes each documented number from the
   shipped data files, following the documented definition rather than the notebook code. It then
   compares the result with the printed value at its printed rounding. A first run found 10 FAILs;
   each was traced to its cause. Reading the documents against the register found the rest (V9–V11).
2. **A clean-room rebuild.** `tools/replicate_downstream.sh` rebuilds every file downstream of Earth
   Engine in a scratch directory and compares it with the shipped one.
3. **A raw-input rebuild.** The 2001 and 2012 census tables were re-read from INE's RAR archives (R3).
4. **Provenance.** The author's session record was checked:
   - the text pasted into the Code Editor for the export run was copied from the file after its last
     edit (a comment-only edit, 17 seconds before the copy);
   - nothing changed the file afterwards.

   The code that ran is therefore byte-identical to the committed file (`e10d86f`, SHA-256
   `60e82ec9…`). The session record itself is not shipped.

**Findings:**

| id | where | finding | cause | resolution |
|---|---|---|---|---|
| V1 | METHODS §5.1, validation §B | Electricity ρ in 1992 printed 0.68; the value is 0.6749 | rounded twice (0.6749 → 0.675 → 0.68) | 0.67 [LEV-05h] |
| V2 | METHODS §5.2, README §13.2, validation §C, §H | Long-difference r, 1992→2011, printed 0.27; the value is 0.2645 | rounded twice | 0.26 [GRO-05] |
| V3 | METHODS §5.5, DATA_GUIDE §9.4, A8, README §6.2, validation §D | Department totals "−46 % (Pando) to +47 % (Potosí)" mixed two population variables: −46 % is the native sum, +47 % the light-grid weight | inconsistent source | native sum throughout: Pando −46 %, Potosí +48 % [POP-08]; the unit ratio is stated to be native [POP-07] |
| V4 | validation §D | Oruro's median unit ratio printed 0.64; the value is 0.6349 | rounded twice | 0.63 [POP-15] |
| V5 | validation §F | `lit_share`, 4th quintile, Δ 2011→2012 printed −0.77; the value is −0.7648 | rounded twice | −0.76 [SEAM-07h] |
| V6 | A12 | "0.096 in 2013–2024": 0.096 is the 2012–2024 mean | wrong window | 0.096 (2012–2024), 0.098 (2013–2024) [MEAS-06h] |
| V7 | METHODS §2.1, DATA_GUIDE §1/§7, `.dta` char | "about 464 m × 445 m", "0.198–0.211 km²": 464 m is Earth Engine's nominal (equatorial) scale | nominal size, not the ellipsoidal one | 461 m N–S × 427–457 m E–W; 0.197–0.211 km² [MEAS-01] |
| V8 | DATA_GUIDE §5.3 | "nine [names] repeat across departments" | ambiguous count | eight names shared by 17 units [GEO-02] |
| V9 | `.dta` dataset note | "its 14 v1.0 columns other than Mean_NTL" | miscount | 16 of 17 [REG-01] |
| V10 | README §2.6/§7.2, EXERCISES E8/E9 | TRY IT #10 values and E8 ratios used v1.0's `Mean_NTL` | not updated in v2.0 | v2.0 values beside the v1.0 ones [COURSE-02, COURSE-03] |
| V11 | validation §G | "0.1975 km² in the north and 0.2105 km² in the south": the two are swapped (northern pixels are the larger), though the conclusion drawn was right | transcription | swapped back, with the two units named [GEO-05]; "6.6 % smaller in the south" restated as "6.6 % larger in the north" (max/min − 1) |

Not defects, but corrected in the claim definitions: the tolerance of the ε claim (printed to three
significant digits), the per-unit `pop_census` statistics (1 July 2024, extrapolated, not the census
count), and the area check (Earth Engine's union area is geodesic).

**Checks that passed:**
- **R2 clean-room rebuild:** the three benchmark CSVs, the anomaly table and the CSV twin are
  byte-identical; the `.dta` is identical value by value (same data signature); 63 of 63
  cross-checks pass.
- **R3:** both REDATAM tables are byte-identical to the committed ones.
- **The anomaly notebook is deterministic** (seed 20261201): its re-execution reproduced the 4,296
  flags byte for byte.
- **v1.0 → v2.0 regression and shortlist changes:** recomputed from the v1.0 files in git history
  [REG-01–03].

**Not covered:** the anomaly notebook's narrative beyond its headline counts, and the live Earth
Engine TRY IT records in the pipeline README (`QUALITY.md` L23).


### 5.2 Independent review (v2.1, 2026-12-02)

**How it was run.**
- A second reviewer read the published package cold, with no account of the author's conclusions. It
  ran R0 and R1 and recomputed numbers of its own choosing with its own code.
- Every finding was re-measured before it was accepted. All twelve were confirmed, at least in part.
- The reviewer recomputed 14 numbers independently; they all agreed with the documents, apart from
  the sample and design issues below.

| id | finding | verified | resolution |
|---|---|---|---|
| IR1 | The trend and noise statistics silently use only the units lit in every year (328 of 343 for 2013–2024, 307 for 1992–2011); the dropped units are the darkest | yes: 328 / 307; smallest fifth keeps 54 and 42 of 69 | sample stated in METHODS §5.2, DATA_GUIDE §9.5 and QUALITY; small-unit noise called a lower bound; 94 % restated as "of 328" (90 % of 343) [GRO-08, GRO-17h] |
| IR2 | METHODS said all SEs are heteroskedasticity-robust; the GDP SEs are clustered on 9 departments. The GDP and light variables were not named | yes | METHODS §5.2 states the clustering, GDP at market prices (non-extractive at basic prices) and Σ `ntl_sum_area` |
| IR3 | Stata notes contradicted the documents: the `era` note gave ε-log seam figures (0.49 / −0.26); the `mun_name` note said "nine names"; the 2012 reversals were "mostly lit-share dips" (89 of 182) | yes | notes corrected; claim DOC-02 now checks nine notes against recomputed values. "Mostly" also corrected in DATA_GUIDE §9.2 |
| IR4 | The 336 / 4 / 3 unit types were presented as INE's list; they come from labels in the names, and INE counts 335 municipalities and 8 TIOCs | yes (boundary QA report) | METHODS §1, DATA_GUIDE §1/§7 and the note corrected; limitation L24 [STR-15h, EE-14] |
| IR5 | The −0.08 % gap between the weight and the raster was blamed on water and salt flats; 0.07 % is the resampling to the light grid | yes: 2,231 + 8,047 people | METHODS §3.2 and §2 above corrected [POP-19h] |
| IR6 | The ε-log comparison (A2) started from the partial year 1992 and compared 343 units with 306 | yes: on the same 306 units the ε median is 0.051 | restated on 1993→2011, same 303 units: 0.039 vs 0.061, β +0.001 vs −0.013; the conclusion holds [LOG-04h, LOG-05] |
| IR7 | The provenance wording contradicted itself ("pasted from the hashed file" vs "an edit after the paste") | yes: the AUDIT wording was wrong | §5.1 item 4 corrected; REPLICATION §6.1 says the session record is not shipped |
| IR8 | REPLICATION said R0–R3 need nothing beyond the package (R3 needs a 290 MB download); `bsdtar -C` needs an existing folder; DECISIONS gave the archives as 1.4 GB (that is extracted) | yes | corrected |
| IR9 | The README's three reviewer commands fail on a clean machine (`python` and `jupyter` absent; no setup step). Without Stata, R2 copied the shipped `.dta` and reported it IDENTICAL. `compare_outputs.py`'s path was wrong from the package root | yes | setup step added; R2 no longer compares files it did not rebuild; paths given for both layouts; `check_bolivia343_panel_dta.py` now runs in the package layout |
| IR10 | Paths and links that point nowhere: DATA_GUIDE's file locations, `.ipynb` names, `../../AUDIT.md`, links inside the notebook HTMLs, Stata `use` without `data/`, DECISIONS citing D11 for the code bridge. EE-14 marked RECORDED although its file is shipped | yes | publish script rewrites the extra paths and the HTML links; location notes added; D01 cites A10; the double count is now claim REG-04 (69 of 130, recomputed) |
| IR11 | Inconsistent statements: R² 0.60–0.73 vs 0.59–0.73; partition excess 0.3–0.6 % vs 0.4–0.6 %; "three" vs "four" population series; "unit-specific trends" for a pooled-trend `xtreg … fe` | yes | made consistent |
| IR12 | Evidence a replicator cannot reach: the pipeline README (TRY IT records EE-11/EE-12), the boundary source and its cleaning, the publish script; the interpolation's time unit (days) | yes | the package now ships the pipeline README, primer and exercises, the boundary source, cleaning script and QA report (`code/inputs/boundaries/`) and the publish script; METHODS states days [POP-20] |
---

## 6. The v3.0 audit (opened 2026-12-02): pre-registration, findings, probes and decisions

**Status: closed with the v3.0 release (2026-12-02).** The release protocol of `AGENTS.md` §4 says to write a finding before acting on
it. This section goes further: it states every test and its **decision rule before the test is
run**, so no result can choose its own criterion. Amendments are dated and kept, never overwritten
(§6.2.1).

**Scope** (owner, 2026-12-02): the Earth Engine construction, the downstream build, the validation
design, and the documentation and verification tooling. **Reopened decisions:**
- D07/D08: the population weight, its year and its grid;
- D09: "lit" means radiance > 0;
- D17: other satellite products, only for a fire/flare test and mask, the seam-bridge calibration
  and the reconstruction test;
- D20: the seam.

**Values may change.** The release becomes **v3.0**, and the v2.1 values stay recoverable from
`archive/v2.1/` of the data package.

**Owner rules for the release:**
- every Earth Engine export task is approved one at a time;
- operational blockers hold the release;
- a seam bridge ships only if it passes an out-of-sample test.

**Method:**
1. An independent fresh-eyes review by a read-only reviewer that is not given the author's leads
   (ids **R1…**). Every finding is re-measured before it is accepted.
2. A desk audit of every script and document (ids **B1…**).
3. Print-only Earth Engine probes **P7–P13** (`tools/audit_probes/probes4_bolivia343.js`, …) and
   diagnostic tables exported with the owner's approval. (As run: P7, P8a, P9a, P11, P12a, P12b; the
   rest were replaced by the diagnostic exports, §6.4.)
4. New benchmarks: census household assets 2001/2012/2024, and the SDSN Bolivia *Atlas ODS 2026*
   (non-circular indicators only).
5. Seam-bridge candidates **BR1/BR2** with out-of-sample tests **T1–T3**.
6. Better inference: wild-cluster bootstrap, spatial HAC, and serial-correlation-robust trends.

### 6.1 Leads recorded before any test (2026-12-02)

These came out of the planning reads. They are hypotheses until §6.3 records them as findings.
- **The VIIRS era is not fire-filtered.**
  - The source paper (§3.4) builds 2012–2024 as the plain mean of EOG monthly composites
    (gap-filled poleward of 33°, outlier-capped, clipped at ≥ 0).
  - Bolivia's lowlands burn heavily (2019, 2020, 2024), and 2024 is the panel's endpoint.
  - Smoke may also *attenuate* the light of lowland towns in the burning season.
- **The detection floor rises within the VIIRS era** (A14), and the paper does not explain it.
- **The reconstruction is calibrated to EOG's 2013 annual composite**, while 2012–2024 is the
  monthly mean. The paper does not say which band was used, so a different reference on each side
  of 2012 is a candidate mechanism for the brightness-dependent seam (L01).
- **The `dmsp_like_econ` preset in the script is stale.** It says "DN 0–63, Chiovelli et al.,
  native scale unverified, scale 500". The asset was replaced on 2026-06-16 by the de-saturated and
  de-bloomed `bloomtopcode_fix` series (int32), and its provenance is undocumented.
  - *Settled in version 3.1 (2026-12-03):* the asset is the `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic Journal*, doi:10.1093/ej/ueaf134,
    from the authors' Zenodo release *Harmonized Nighttime Lights, 1992–2025*
    (doi:10.5281/zenodo.20558766, CC BY 4.0), uploaded unchanged (the owner's statement). Its
    1992–2013 images are Li et al. (2020) DMSP, de-bloomed and top-code-fixed; from 2014 they are
    VIIRS (EOG's annual VNL v2 `average_masked`) downgraded by extremely randomised trees trained on
    2013.
- **L24.** INE's list names the eighth TIOC: Uru Chipaya (`040903`). The boundary file types it
  `municipality`.
- **SDSN's 2026 boundaries** keep the 343 units. Their shapes differ from the 2025 set by a median of
  0.09 % of area, and by up to 1.7 % for lakeshore and salt-flat units. The 2026 file and the
  *Atlas ODS 2026* carry the **pre-2024 INE codes** for the seven A10 units. The Atlas's `geo_id` is
  identical to the panel's (343 of 343, names equal), so it is joined on `geo_id`.
- **Validation inference.**
  - Municipal regressions are HC1 only.
  - The GDP fixed-effects SEs use 9 clusters (CR1).
  - **The unit-trend t-statistics behind GRO-08 ("94 % significant") use iid SEs on 12 annual
    points**, so serial correlation is ignored.
- **Tooling.**
  - `build_bolivia343_benchmarks.py` has no runtime name matching (EE-16 says it does).
  - It splits 1992 households with 2001 *population* shares.
  - The publish script wipes managed paths before checking its manifest.
  - The do-file imports the EE CSV positionally.
  - Nothing checks the data signature.
  - The anomaly notebook's per-capita measure uses the fixed WorldPop weight.

### 6.2 Pre-registered tests and decision rules (v0, 2026-12-02)

| id | question | test | decision rule |
|---|---|---|---|
| PR1 | Does the rising VIIRS floor move the delivered measures? (D09, L12) | P7: histogram and percentiles of positive annual values in every year. A diagnostic table of sub-threshold light per unit-year for each candidate threshold | T = the smallest of {0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5} nW that is ≥ every VIIRS year's 1st percentile of positive values. Apply T in **all years** to every light measure if sub-T light moves VIIRS-era trends of the dimmest-fifth units, or the lit share, by more than their noise. Otherwise apply T to the lit share, lit counts and lit mean only |
| PR2 | Is fire light material? (D17, L13) | P8: VNP14A1 fire pixel-months on the light grid, with the monthly asset; fire share f per unit-year, 2012–2024; cross-check against EOG VNL `average` vs `average_masked` | Material if any unit-year has f > 10 %, or if removing fire light changes the 2013–2024 trend of ≥ 5 % of units by more than one SE. If material: **M3** (subtract each fire pixel-month's excess over the pixel's non-fire median of that year); M1 (rebuild from the monthly asset) only if M3 fails. A `FireShare` column ships either way |
| PR3 | Native-grid population support? (D08) | P9: the PW mean on WorldPop's 92.77 m grid, light nearest-neighbour, vs the light grid; cost | Adopt if a batch export can carry it (exact by construction). The test quantifies the change |
| PR4 | Which year for the fixed weight? (D07) | P10: PW under fixed 2015 / 2020 / 2024 weights | Keep 2024 if Spearman ≥ 0.99 and the median \|Δ trend\| < 0.1 SE. Otherwise use the year whose fixed weight best tracks the time-varying PW over 2015–2024 (minimax) |
| PR5 | Sub-grid partition? (A9, L08) | P12: Σ units vs union at 93 m vs the light grid | Adopt sub-grid light sums if they cut the overlap by ≥ 50 % at acceptable cost. Otherwise document |
| PR6 | Seam bridge (D20, L01) | BR1 unit chain-link through `dmsp_like_econ` 2011→2013; BR2 the same pooled by 2011 brightness quintile; tests T1 (brightness gradient of the 2011→2013 change falls ≥ 75 % and lies within the placebo-year range), T2 (cross-seam changes correlate better with census Δ benchmarks than raw, bootstrap CI > 0), T3 (placebo inside the reconstruction) | Ship the best candidate that passes **all three** on held-out units. If none passes, document and ship without a bridge |
| PR7 | Does the reconstruction add information beyond DMSP? (L02) | A horse race of 1992–2011 levels and 1992→2001 changes, reconstruction vs `dmsp_like_econ`, against the census benchmarks | Documented; no value changes on this test |
| PR8 | Validation design | Levels, VIIRS-era growth, long-run and per-capita tests against census population, electricity, assets and the non-circular Atlas indicators (electricity metering first). Wild-cluster bootstrap (9 departments), spatial HAC, serial-correlation-robust trends | Every statistic is reported with its sample, its SE type and a CI. The narrative is written only after the outputs are read |

#### 6.2.1 Amendments

**Amendment 1 (2026-12-02), from the independent design review**, written before any decision test
ran. A read-only methodologist reviewed §6.2 v0. Each recommendation below is **accepted** unless
marked otherwise, with the reason given.

- **PR6 (bridge), redesigned.**
  - **T1 as written cannot fail.** BR1/BR2 force the bridged 2011→2013 change to equal the
    reference's own change, so a falling brightness gradient is built in.
  - `dmsp_like_econ` (D) is in DN, not radiance, and DN responds to radiance in a
    brightness-dependent way.
  - **New T1 (a genuine out-of-sample test):**
    - fit a cross-sectional mapping g from D to VIIRS radiance across units in 2013;
    - test g on 2012, where both are observed;
    - chain in g(D) units, never in DN.
  - **Anchors:** multi-year means, 2010–2011 before the seam and 2013–2014 after it (never 2009).
  - **Shrinkage:** unit factors are pulled toward brightness × department means (empirical Bayes).
    BR3 = the shrunk factor.
  - **Units where D is about 0 in both anchors** are flagged "not bridgeable" and left unbridged.
  - **T2** uses partial correlations controlling for 2001 electricity, 2001 light, ln population
    and ln area. It anchors on 2013, not the partial year 2012, and drops Δpopulation (no power
    within eras). It compares the two correlations with a paired bootstrap, against the within-era
    benchmarks.
  - **Selection and reporting are split:** candidates are selected on a department-stratified
    random half of units (seed 20261202) and reported on the other half.
  - **The same diagnostics run on D's own 2013→2014 seam.**
  - **A shipped bridge** is a set of extra columns, with each unit's factor and its SE.
- **B0, tested BEFORE any statistical bridge (new).**
  - The reconstruction was trained against EOG's 2013 annual **median** composite (paper §2.3,
    §3.4), while each VIIRS-era annual value is the **mean** of the monthly composites (fires
    included, no background masking).
  - B0 = each VIIRS-era year taken as the **median of the authors' monthly values**, plus the common
    threshold T.
  - It faces the same seam tests as the bridges. If it removes most of the seam signature and
    passes T2 at least as well as the mean, it becomes the VIIRS-era definition. That is a "rebuild
    from monthly", which the owner allowed if a test shows it is needed and better.
- **New probe P2c: zero months.**
  - The paper gap-fills 0/nodata months only poleward of 33°, never in Bolivia.
  - P2c counts the zero months in persistently lit pixels, by month and department.
  - If zeros stand for missing data (clouds), the annual means of cloudy units and years are biased
    low. B0 and a "mean over non-zero months" variant then enter the PR1/PR2 comparison.
- **PR2 (fires), redesigned.**
  - **Ephemeral light** per pixel-year = mean − median of the monthly values. It is attributed to
    fire only where a **night-time** fire detection lies within one light pixel. VNP14A1 pools day
    and night at 1 km, so it is used only through its day/night QA bits, or replaced by a night-only
    product.
  - **The affected value is replaced** by the same months of the adjacent years, not by deleting
    months.
  - **Materiality** is tied to the paper's uses. Fire light is material if correcting it
    - changes the cross-sectional rank correlation of any year's level by more than 0.01, or
    - moves the 2013–2024 trend of ≥ 5 % of units by more than one serial-correlation-robust SE, or
    - moves a department's share of national light by more than 1 point.

    The old "any unit-year with f > 10 %" rule is dropped: it fires trivially.
  - **Smoke attenuation** of lowland towns in burning seasons is measured (the Aug–Oct dip in
    unaffected urban pixels) and documented; it cannot be corrected without an aerosol product.
  - **Gas flares:** a flare-site overlay if a public list exists; otherwise documented.
- **PR1 (threshold), made numerical.**
  - The floor is taken as the maximum over year × department of the 1st percentile of positive
    values. The step-up years are identified from P7.
  - **The lit share, lit counts and lit mean** use T in all years.
  - **Totals and the PW mean** use T in all years if, era by era, light below T does not predict
    electricity, assets or population once light above T is controlled for (no coefficient
    significant at 5 % after Holm). Otherwise those measures keep all positive light.
  - A sensitivity curve over T ∈ [0, 1] nW ships in the validation notebook.
- **PR3/PR4 (weights).**
  - The native grid is adopted on accuracy grounds, after checking that WorldPop's 3″ grid nests
    5 × 5 in the 15″ light grid. The per-unit change is reported.
  - PR4 tests **trends**: the share of units whose 2013–2024 trend changes by more than one
    serial-correlation-robust SE (threshold 5 %), not a level Spearman, which passes almost surely.
    The minimax tie-break is kept, with its trade-off stated: it sees 2015–2024 only, while the
    weight serves 1992–2014 too.
  - **A decomposition ships:** PW change = light growth at the fixed weight + population
    reallocation (time-varying − fixed).
  - **Circularity check:** whether WorldPop R2025A uses VIIRS night lights as a covariate is read
    from its documentation. If it does, a weight built without night lights (GHS-POP) is run as a
    **diagnostic** (not delivered), and the limitation is documented.
- **PR5 (partition).** The ≥ 50 % rule cannot fail (P12a already measured −80 % on a La Paz
  cluster). It is judged unit by unit and folded into the native-grid work. The exact-coverage
  recomputation with `exactextract` is **not** adopted: it needs a new download and install, and
  the sub-grid already settles the question.
- **PR7 (reconstruction).**
  - The two series share the Li et al. backbone, so the horse race compares two transforms of one
    input.
  - The land-cover content is measured by regressing the reconstruction's 1992→2011 change on D's
    change and on the change in GAIA impervious surface, the reconstruction's own input. This uses
    the D17 opening the owner allowed for the reconstruction test.
  - Results are stratified by whether DMSP detects light in the unit. 2001 is the primary benchmark
    year.
  - The consequence is fixed in advance: documentation only, no value change.
- **PR8 (inference).**
  - **Unit trends:** Prais–Winsten with a pooled AR(1) coefficient and a small-sample correction
    (fixed-b HAC as a check). Reported as the distribution of trend / residual SD, not the share of
    |t| > 2.
  - **Main clustering:** provinces (113). Wild-cluster bootstrap on the 9 departments (Webb
    weights) and Conley SEs at 50, 100 and 200 km as checks.
  - **Holm** within each pre-registered family of tests.
- **Additions:**
  - a per-unit-year **precision** column (SD/√n of the monthly values, and n);
  - a **drift check** on bright pixels that are stable in time;
  - a **variant-suitability table** for the paper's four uses;
  - a v2.1 → v3.0 comparison gate on every changed column;
  - a **deviation log** (this subsection).
- **Not adopted:** the "ship D on the 343 units if it wins" consequence (outside the owner's scope),
  and a household-level IRT asset model (the REDATAM reads are municipal tabulations; a pooled
  municipal PCA with a Tucker-congruence check ≥ 0.95 is used instead).
**Amendment 2 (2026-12-02), after the fresh-eyes review (§6.3, R1–R7) and before the tests below
ran.** Recorded in the order the evidence arrived.
- **PR9 (new): non-residential light** (review finding R1, the hydrocarbon units).
  - Test: light in light-grid pixels that hold no residents in GHS-POP R2023A (the nearest 5-year
    epoch; GHS-POP uses no night-light covariate and allocates people to *residential* built-up only),
    per unit-year, all years (diagnostic D8).
  - Rule: material if non-residential light exceeds 10 % of national light in any year, or moves
    any department's share of light by more than 1 point.
  - If material, v3.0 keeps `ntl_sum` as **total** light and adds residential light and the
    non-residential share as new variables. National and department statistics are then reported on
    both.
  - A transparent unit-year flag, light per census person above 10× the national level, ships
    either way as a robustness indicator.
- **PR2 decided before PR9 ran:** night-time fire light is **not material** under the amended rule
  (§6.5). VIIRS night thermal anomalies in Bolivia are mostly persistent gas flares; the
  `fire_excess_share` diagnostic ships either way.
- **New limitation, measured before any fix:** a 2016→2017 step in dim units inside the VIIRS era
  (R2). It is present in EOG's own masked annual product too, so it is upstream processing. A VIIRS
  phase indicator ships, and it is documented; no adjustment is pre-registered for it.
**Amendment 3 (2026-12-02), before any bridge test ran: numerical pass bars for PR6.** Amendment 1
left the new T1 without a bar. All tests run on the held-out half of units: department-stratified,
seed 20261202, selection on the other half.
- **Anchors.**
  - Before the seam: the mean of 2010 and 2011 (both F18 in the DMSP reference D; never 2009).
  - After the seam: **2013** for both series, the last year in which D is still DMSP-based (D turns
    VIIRS-derived in 2014).
  - A unit is bridgeable only if D > 0 at both anchors (measured: 197 of 343 units).
- **Mapping g.** OLS of ln(VIIRS light) on ln(D) across units in 2013.
- **T1 (out-of-sample mapping).** g fitted in 2013 must predict 2012. Pass if the 2012 R² ≥ the 2013
  R² − 0.10 and the 2012 slope of observed on predicted lies within [0.8, 1.2].
- **T2 (benchmark).**
  - The cross-seam change in ln light, 2001→2013, is correlated with the census changes 2001→2012
    in electricity access and in the asset index.
  - These are partial correlations, controlling for 2001 electricity, ln 2001 light, ln population
    and ln area.
  - Pass if the paired-bootstrap 95 % CI of [partial r(bridged) − partial r(raw)] lies above 0 for
    **both** benchmarks (2,000 draws).
- **T3 (placebo).**
  - The same procedure, with D as the reference, is applied to a pseudo-seam at 2002 inside the
    reconstruction: anchors 2000–01 and 2003, rescaling 1992–2001.
  - Pass if it moves the dimmest-to-fourth-quintile gradient of the 2001→2003 change by less than 0.10
    log points.
- **Candidates:**
  - BR1: a unit factor;
  - BR2: a factor per 2011 brightness quintile;
  - BR3: the unit factor shrunk toward brightness × department means (empirical Bayes; noise
    variance from the units' 2003–2011 year-on-year changes).
- **Outcome.** Ship the best candidate that passes all three, as extra columns (`ntl_sum_bridged`, the
  factor and its SE). Otherwise document the result and ship no bridge.
**Amendment 4 (2026-12-02), before the partition diagnostic D7 was read, and before the anomaly
notebook was re-run.**
- **PR5 made concrete.** Move every LIGHT sum (Sum_NTL, SumArea_NTL, SumLit_NTL and the
  coverage-weighted counts) onto the 93 m sub-grid that already carries the weighted mean if, in
  2024, the sub-grid changes Sum_NTL by more than 1 % for at least 5 % of units. Otherwise keep the
  light grid and document the measured overlap.
- **Anomaly screening (D21–D24, a build decision, changed on evidence):**
  - per-person light uses census population, the recommended denominator (QUALITY §1), instead of
    the fixed WorldPop weight;
  - flags within one year of the January 2017 input step (2016–2018) get the context tag
    `system-step`, as seam years get `seam`, and so leave the shortlist.

  Every other detector parameter is unchanged.
- **Execution order:** audit the monthly asset (P2c) → T → fires and B0 → grid and weights → seam →
  reconstruction → validation. **Every variant goes into one diagnostics export** (separate columns)
  before any decision. Benchmarks and this pre-registration are frozen (git hash recorded) before T2
  and the validation tests run.

**Amendment 5 (2026-12-02, owner request, after the other validation tests had run, before this one
ran): the SDSN Atlas, indicator by indicator, in 2012, in 2024 and in the change.** The owner asked for
the Atlas to be a key validation: the same comparison for 2012, for 2024 and for the change between
them. The design, fixed before any of it was computed:
- **Indicators.** Every Atlas indicator that measures the municipality itself (`inputs/sdsn_atlas/README.md`
  lists them, with their sources, reference years and expected signs):
  - 38 from the 2012 and 2024 censuses;
  - 29 from administrative records (electricity meters, health notifications, education statistics,
    the financial and telecom regulators, municipal finance, agricultural statistics, and others).

  Excluded:
  - the 7 satellite-based indicators (as before);
  - `sdg8_9_pbt`, whose municipal GDP model is undocumented;
  - 6 modelled indicators: the four EDSA nutrition indicators, whose municipal values vary only
    through urbanization, and the two mortality rates, which distribute a department survey rate.

  The Atlas's composite, the IDS, is reported beside them. 7 of its 81 indicators are satellite-based,
  and one is the AR-LAT tourism share; none uses night lights as documented.
- **Expected signs**, fixed now: + where the indicator measures better living conditions, − where it
  measures deprivation, none where no direction is expected (gender parities, labour participation,
  inequality ratios, disease notifications, agriculture, violence, budgets). They are listed in the
  inputs README.
- **Light.** Two measures: ln light per census person (`ntl_sum_area` / `pop_census`) and ln
  `ntl_pw_mean`. Each is averaged over the indicator's own reference years, within 2012–2024. 2011 is
  dropped from a 2011–2013 average, and a 2025 reference uses 2024. The census years are 2012 and 2024:
  the 2012 composite averages April–December, and the census was taken in November.
- **Statistics.**
  - Levels, in each slot: Spearman ρ, and the partial correlation net of ln census population and ln
    area.
  - Change: the partial correlation of the change in the indicator with the change in ln light. It is
    net of the indicator's initial level, the initial value of the same light measure, ln census
    population and ln area.
  - p-values come from province-clustered regressions of the residualised variables, with Holm
    adjustment within each family (comparison × light measure).
- **Summary rule.** For each comparison and light measure: the share of the signed indicators whose
  association has the expected sign, and the share where it also has a Holm-adjusted p below 0.05.
- **Robustness.** 2013 light instead of 2012 for the comparisons whose reference year is 2012.

**Deviation log (after the tests ran).** What was done differently from §6.2 and its amendments, and
why. Nothing here changed a pre-registered decision rule.
- **Two pre-registered checks were not run.**
  - The fixed-b HAC check of the unit trends: the Prais–Winsten result with a pooled AR(1) and t(10)
    critical values is the one reported (VAL-09).
  - The drift check on bright, temporally stable pixels: it needs pixel-level data that no diagnostic
    exported, and no lit site in Bolivia is known to be stable (city centres changed lamps, L26; flares
    vary). The comparison with EOG's independent annual product (validation §B4, VAL-10) stands in
    for it.
- **Two anomaly tags kept their meaning by a rule written after the run (D44).** Writing the v3.0
  anomaly narrative showed that the 0.4 nW threshold (D29) had silently changed two tags.
  - `dark/zero` keyed on `N_Lit = 0`, which since D29 means "no pixel above 0.4 nW", not "no light".
    It now uses each measure's own zero: no light at all for `PWMean_NTL` and per-person light, no lit
    pixel for `Mean_NTL` and `LitShare`. This changed the tags of 382 flags (784 → 402 tagged); the
    shortlist did not change.
  - `low-signal` (median `N_Lit` < 25) now counts pixels above 0.4 nW: 171 units over 1992–2024
    instead of 36, and 86 instead of 16 over 2012–2024. It was kept, because pixels below the floor
    are not signal (L12).

  The shortlist falls from 99 to 35 units: 40 of those leaving now have their corroborated flags only
  in 2016–2018 (`system-step`, D41), 21 are now `low-signal`, 14 lost their corroboration when the
  measures changed, and 11 join.
- **The anomaly notebook's national "mean lit radiance"** divided total light by the lit count. It
  now divides the light above the threshold (`SumLit_NTL`), like `Mean_NTL`.
- **The notebook's robust z of the median unit change is undefined for `LitShare`** under the
  threshold, because the median unit's lit share does not move in most years. It now reports a blank
  instead of numbers near 10⁸.
- **`month_rse` for 2012** at first averaged the monthly asset's 12 months; but the asset also holds
  reconstructed January–March 2012, which the annual 2012 value does not use. It now uses April–December,
  9 months, as for 1992.

### 6.3 Findings

The findings come from two sources: an independent review (ids R…) and the author's desk audit
(ids B…). Each was re-measured before it was accepted.

#### 6.3.1 Independent review (R1–R7)

A read-only reviewer read the v2.1 package cold. It followed the reading order of `AGENTS.md`, was not
given the leads of §6.1, and recomputed everything from the shipped files. It found **no
computational defect** in the Earth Engine script or the Stata build. Its findings concern what the
data contain and how they were validated. The numbers below are the re-measurements, on the v2.1
files (claims A6-01 to A6-05).

| id | finding | re-measured evidence | severity | resolution |
|---|---|---|---|---|
| R1 | **Hydrocarbon-field light dominates national light in the reconstructed era** | Four units hold 1.08 % of the 2024 census population: Yapacaní, Entre Ríos (Cochabamba), Colpa Bélgica and Buena Vista. They carry 25.9 %, 41.0 % and 44.1 % of national `ntl_sum` in 1992, 1993 and 1994. Without them, the national Δln 1992→1993 is 0.167, not 0.396. The DMSP-based reference `dmsp_like_econ` puts only 0.30–0.72 % of its light there over 1992–2000 (A6-01) | major, for national and department aggregates of 1992–2011 | PR9 (§6.5): residential light, the non-residential share and `flag_light_pc10` ship; QUALITY L13 restated |
| R2 | **A brightness-graded step in January 2017**, inside the VIIRS era | Dimmest fifth (by the 2013–2016 mean of `ntl_mean_lit`), median Δln 2016→2017: `ntl_mean_lit` +0.498 against +0.004 in a typical VIIRS year; `ntl_sum` +0.589 against +0.081. EOG's own masked annual product steps too (+0.767 `average_masked`, +0.771 `median_masked`), so the step is upstream of this panel (A6-02) | moderate, for VIIRS-era growth of dim units | QUALITY L25; `viirs_phase`; anomaly tag `system-step` (amendment 4). Under the lit threshold of PR1 the step leaves the lit mean (−0.038) but not the light above the threshold (+0.712) |
| R3 | **1992 is anomalously low**, so growth measured from 1992 is overstated (v2.1 said "slightly understated") | Median unit Δln of `ntl_sum` 1992→1993 is +0.206, with 70 % of units rising, against +0.038 in a typical reconstructed year (A6-03) | moderate, for growth from 1992 | restated in QUALITY L03 and METHODS; reconstructed-era growth benchmarks start in 1993 |
| R4 | **The department-GDP verdict is not supported**: nine clusters, CR1 standard errors, normal reference | The validation notebook (§B2) reports wild-cluster bootstrap p-values (Webb weights) for every elasticity | major, for the GDP statements | PR8: bootstrap p-values and Fisher CIs; the verdict is restated |
| R5 | **"94 % of units have a significant 2013–2024 trend" shows precision, not validity** | On v2.1, 93.6 % of the 328 units lit in every year have \|t\| > 2 under iid SEs, but 96.6 % of the trends are positive, so a common drift (R2, LED retrofits) produces them too. Big-city lit means are flat or falling: La Paz 12.73 → 13.21 and Sucre 6.64 → 5.23 nW/cm²/sr, 2013 → 2024 (A6-04) | moderate | PR8: Prais–Winsten trends; unit-level growth rated "precise, weakly validated"; LED in QUALITY L26 |
| R6 | **The weight may be circular**: WorldPop R2025A lists night-time lights among its covariates (WorldPop, *Global2 Release Statement R2025A v1*) | A GHS-POP 2020 weight, which uses no night-light covariate, gives a *higher* weighted mean: median +0.336 log points in 2013 and +0.338 in 2024, with ρ 0.989 and 0.984 across units (A6-05). No sign that the covariate inflates `ntl_pw_mean`; GHS-POP differs in more than the covariate, so this bounds the problem without isolating it (cold read, CR13) | documented | QUALITY L06; the GHS-POP comparison in the validation notebook (§E) |
| R7 | **Register gaps** | REPLICATION.md said "of 117" while the register held 127 claims; DOC-01 checked only the three counts | minor | DOC-01 checks the total too; every table states its sample |

#### 6.3.2 Desk audit (B1–B12)

| id | finding | severity | resolution |
|---|---|---|---|
| B1 | The seven renumbered INE codes were bridged by a hard-coded map, while claim EE-16 credited "name matching" | minor | `build_bolivia343_benchmarks.py` now asserts, at run time, that each pair's 1992 and 2024 names agree |
| B2 | The 1992 household counts of split units were shared out with 2001 *population* shares, not household shares | minor: the rates of the pieces are unchanged | documented in METHODS §2.4 |
| B3 | `NEW_PIECES` in the benchmark builder was never used | trivial | it is now asserted against the flows the build uses |
| B4 | `publish_to_data2026d.sh` removed the managed paths *before* checking its manifest, so a missing file left a half-rebuilt package | moderate, for release safety | every source, including the archived files in git, is checked first |
| B5 | The do-file imported the Earth Engine CSV positionally (`stringcols(1 2 8)`, `r(k) == 20`) | moderate: a moved column would be misread silently | the exact column order is asserted by name |
| B6 | Nothing compared the `.dta`'s stored data signature with the documented one | minor | `check_bolivia343_panel_dta.py` reads the signature from the file; a claim ties it to REPLICATION.md |
| B7 | The anomaly notebook's per-person measure divided by the fixed WorldPop weight, whose unit-level per-person levels QUALITY rates "not credible" | moderate, for the per-person flags | census population (amendment 4) |
| B8 | Validation inference: HC1 only for municipal regressions; nine-cluster CR1 for GDP; unit-trend t-statistics with iid SEs on 12 points; the trend sample unstated | major, for the validation verdicts | PR8 |
| B9 | The script's `dmsp_like_econ` preset described a superseded asset | minor (courseware) | corrected from probe P11 (§6.4) |
| B10 | Uru Chipaya (`040903`) was typed `municipality` (QUALITY L24) | minor | typed from INE's list, in the Earth Engine script |
| B11 | Packages used by the audit tools were not pinned | minor | `tools/requirements-bolivia343.txt` updated |
| B12 | `check_bolivia343_panel_dta.py` hard-coded the version label | trivial | one version constant |

### 6.4 Probe and export record

**Print-only probes** (`tools/audit_probes/probes4_bolivia343.js`, `probes5_bolivia343.js`; they
queue nothing):

| id | question | result |
|---|---|---|
| P7 | percentiles of positive light, every year | the 33-year form hung in the Code Editor for more than 20 minutes; superseded by export D1 |
| P8a | fire overlay on a few units | superseded by D3 |
| P9a | native-grid weighted mean on a few units | superseded by D4 |
| P11 | identity of `dmsp_like_econ` | 34 images 1992–2025, band `b1`, int32, EPSG:4326 at 30″ (native 927.66 m). DMSP-based through 2013, VIIRS-derived from 2014 (recorded in the script's preset) |
| P12a | the partition on a La Paz cluster | the 93 m sub-grid cuts the gap between the units' sum and the union's reduction by about 80 % (amendment 1). Read then as a neighbour overlap; the cold read showed the gap is the union reduction falling short (§6.7, CR5) |
| P12b | the partition for every unit, 2024 | 293 of 343 units returned (one request of 50 units did not); 47 of them moved by more than 1 %, enough to decide PR5. The delivered panel then measured every unit: of the 339 units lit in 2024, 56 move by more than 1 %, from −9.4 % (San Pedro) to +5.0 % (Turco), and the national total does not move (A6-17) |

**Diagnostic exports** (`tools/ee_diagnostics_bolivia343.js`, each started with the owner's approval,
2026-12-02). The tables are in `inputs/ee_diagnostics/` and ship in the package, so every decision
below can be recomputed from them (claims A6-…). Their cost is in REPLICATION §6.

| id | table | content |
|---|---|---|
| D1 | `D1_annual` | light and lit pixel-equivalents at or below ten thresholds (0.05–1 nW), every unit-year |
| D2 | `D2_monthly` | the monthly composition of each annual value: mean and median of the months, with and without zero months; zero months in persistently lit pixels |
| D3 | `D3_fire` | night fires (VNP14A1 v002, FireMask ≥ 7, night flag), dilated one light pixel; the M3 excess over each pixel's non-fire median; EOG VNL annual bands |
| D4 | `D4_pwnative_*` | the weighted mean on WorldPop's native grid under fixed 2024, 2020 and 2015 weights, the time-varying weight and GHS-POP; the light-grid chain as a regression check (three tasks) |
| D5 | `D5_unitmonth` | every unit's light in every month, April 1992 – December 2024 |
| D6 | `D6_dmsplike`, `D6_gaia` | `dmsp_like_econ` unit sums 1992–2025; GAIA impervious pixels by year of conversion |
| D7 | — | the partition on the sub-grid, per unit and for the union. **Cancelled** after more than two hours of running with almost no computation; PR5 had been decided on P12b, and the delivered panel measures it for every unit (A6-17) |
| D8 | `D8_nonresidential` | light on pixels with no residents in GHS-POP (nearest 5-year epoch), and under the WorldPop 2024 weight |

**Regression checks** (claim A6-18). D1's light-grid totals reproduce the v2.1 `ntl_sum` to better
than 1e-15 (relative) and its lit pixel-equivalents the v2.1 `n_px_lit_w` to better than 1e-11; D4's
light-grid chain reproduces the v2.1 `ntl_pw_mean` to better than 1e-13. So every diagnostic sits on
the same chain as the panel it audits.

### 6.5 Decisions taken under §6.2

Each decision applies the rule of §6.2 as amended in §6.2.1, which was written before the test ran.
Each becomes a row of `DECISIONS.md` (D29–D47).

| rule | evidence | decision | row |
|---|---|---|---|
| **PR1**, the threshold | The largest department-year 1st percentile of positive light in the VIIRS years falls in the 0.4 nW bin, first in 2022. Light at or below 0.4 nW is 2.79 % of national light in 2016 and 1.99 % in 2024, but 50.8 % and 17.7 % of lit pixel-equivalents (A6-08) | **T = 0.4 nW/cm²/sr** for the lit counts, the lit share and the lit mean, in all years | D29 |
| **PR1**, totals | Given the light above T, the light below it still predicts the benchmarks: ln census population in the reconstructed era (Holm p 0.046 in 1992 and 2001), and electricity access and the asset index in the VIIRS era (Holm p 0.029 for 2012, below 0.001 otherwise; A6-09) | **totals and the weighted mean keep all positive light**; the light above T ships as `SumLit_NTL` | D30 |
| **B0** and P2c | Taking VIIRS years as the median of their months barely moves the seam gradient: 1.50 annual, 1.47 (B0a), 1.28 (median in both eras). Light above 0.4 nW in both eras halves it, to 0.69 (A6-11). Zero months are rare in persistently lit pixels (0.96–1.12 per pixel-year in 2013–2016, 0.08–0.15 in 2017–2023, 0.36 in 2024), and the mean over non-zero months is at most 1.004 × the annual value (A6-10) | **B0 rejected**: the annual composites stay the VIIRS-era definition | D32 |
| **PR2**, fire | National fire excess is 0.15–0.67 % of light. 49 unit-years exceed 10 %, the largest 91.7 % (A6-12, a gas-flaring unit of the Chaco). The smallest yearly rank correlation, raw vs corrected, is 0.996 (bar 0.99). One of 328 trends moves by more than one SE (bar 5 %). No department share moves by more than 0.38 points (bar 1) | **not material**: no mask; `fire_excess_share` ships as a diagnostic | D31 |
| **PR3**, the grid | Native-grid vs light-grid `ntl_pw_mean`: −62.7 % at the 1st percentile of unit-years, +37.2 % at the 99th, median −0.05 %; 183 units move by more than 5 % in some year (A6-06). A batch export carried it | **adopted**: the weighted mean and `pop_2024` use WorldPop's native grid | D33 |
| **PR4**, the weight year | Under a fixed 2020 or 2015 weight, 0 of 328 trends move by more than one SE; median \|Δ\|/SE 0.006 and 0.010 (A6-07) | **2024 kept** | D34 |
| owner, the time-varying weight | Time-varying vs fixed weight, unit-years 2015–2023 (2024 is equal by construction): −3.1 % at the 5th percentile, −0.48 % median, +0.29 % at the 95th (A6-07, POP-22) | **`PWMeanTV_NTL` ships** for 2015–2024, blank before | D35 |
| **PR5**, the partition | P12b (§6.4): 47 of the 293 units probed moved by more than 1 % in 2024, where the rule needed 18 of 343. On the delivered panel, 56 of the 339 units lit in 2024 move by more than 1 % (−9.4 % to +5.0 %; A6-17) | **adopted**: every light sum and coverage-weighted count is taken on the 93 m sub-grid. The rule's premise, a neighbour overlap, was later refuted (§6.7, CR5); the decision stands as taken | D36 |
| **PR6**, the bridge | On the v3.0 panel (`bolivia343_seam_bridge_tests.json`; BRG-01–05): T1 passes (the mapping fitted in 2013 predicts 2012 on the held-out half, R² 0.791, slope 0.94). T2 fails for all three candidates: no paired-bootstrap CI of the gain in partial r lies above 0 for both benchmarks. T3 passes for BR1 and BR3 (shift 0.096 < 0.10, resting on the one held-out unit of the dimmest 2001 quintile with a placebo factor) and cannot be evaluated for BR2. No candidate reaches the dimmest fifth by 2011 brightness: `dmsp_like_econ` is zero there in 2013 | **no bridge** (owner rule) | D37 |
| **PR7**, the reconstruction | Against the 1992 and 2001 censuses, the reconstruction ranks population better than `dmsp_like_econ` (ρ 0.599 vs 0.508 in 1992; 0.677 vs 0.635 in 2001) but electricity worse (0.599 vs 0.678; 0.645 vs 0.694). Given D, it adds nothing for electricity (p 0.76 and 0.063; A6-14). GAIA impervious growth adds nothing to D for the 1993→2011 change: R² 0.245 → 0.250, p 0.53 (A6-15) | **documented** (QUALITY L02); no value changes, as pre-registered | D38 |
| **PR9**, non-residential light | Light on pixels with no GHS-POP residents is 37.8 % of national light at its 1994 peak, 7.0 % in 2012 and 14.3 % in 2024, and above 10 % in 25 of 33 years. It moves a department's share by up to 6.0 points (Santa Cruz, 1993), and by more than 1 point in 29 years (A6-16). Under the WorldPop weight the 2024 share is 8.4 % | **material**: `ntl_sum` stays total light; residential light, the non-residential share and `flag_light_pc10` ship | D39 |
| L24 | INE's list counts eight TIOC-type units; the eighth, Uru Chipaya (`040903`), carries no label in its name | **typed `indigenous_autonomy`** in the Earth Engine script (`UNIT_TYPE_OVERRIDE`) | D40 |
| amendment 4 | B7 and R2 | **anomaly screening**: per-person light on census population; `system-step` tag for 2016–2018 | D41 |
| **PR8**, validation | B8 and R4 | **redesigned**: province clusters, Conley SEs, Moran's I, wild-cluster bootstrap, Prais–Winsten trends, Holm within families, samples stated | D42 |
| benchmarks | owner, 2026-12-02 | **new benchmarks**: census asset index 2001/2012/2024 (pooled PCA, Tucker congruence); SDSN *Atlas ODS 2026*, joined on `geo_id` | D43 |
| anomaly tags | the deviation log above | **`dark/zero` per measure; `low-signal` on pixels above 0.4 nW** | D44 |
| amendment 5, the Atlas | Of 38 signed indicators (weighted mean / light per person): expected sign 37 / 37 in 2012, 35 / 34 in 2024, 27 / 34 for the change; significant with the expected sign 27 / 30, 29 / 30 and 4 / 5; median sign-aligned partial r 0.38 / 0.34, 0.39 / 0.33 and 0.10 / 0.11. No level is significant with the wrong sign; one change is (VAL-20) | **levels validated in 2012 and 2024; changes weakly** | D45 |
| cold read, CR2 | iid partial-correlation tests ignored the spatial clustering of A4 | **province-clustered partial-correlation tests** | D46 |
| cold read, CR7 | 90 reconstructed unit-years with twelve identical months | **`month_rse` 2012–2024 only** | D47 |

### 6.6 The v3.0 re-export: regression gate against v2.1

The panel was re-exported on 2026-12-02 (task `ntl_popw_bolivia343_annual_panel`, 35 min, 59,904
EECU-seconds), with the WorldPop series and both boundary files. Every column was compared with v2.1
(claims CHG-01–CHG-08, A6-17):

| column(s) | v2.1 → v3.0 | cause |
|---|---|---|
| keys, identity columns, `N_Valid`, `Area_km2`, `AreaEA_km2` | identical | — |
| `PWObsShare` | within 4.4 × 10⁻¹⁶ (its last binary digit) | native-grid arithmetic |
| `unit_type` | `040903` only | D40 |
| `Sum_NTL`, `SumArea_NTL` | −5.3 % to +9.3 % (1st–99th percentile of unit-years); in 2024, 56 of 339 lit units by more than 1 % (−9.4 % to +5.0 %); 2 unit-years from 0 to positive, 1 from positive to 0 | D36 (sub-grid) |
| `PWMean_NTL` | −62.7 % to +37.2 %; 43 unit-years from positive to 0 | D33 (native grid) |
| `Population` | −2.0 % to +5.4 % per unit; national 12,318,542.30 → 12,326,588.92 | D33 |
| `N_Lit`, `N_LitW`, `Mean_NTL` | lit now above 0.4 nW: 2,005 unit-years lose every lit pixel; blank `Mean_NTL` 389 → 2,394; where both exist, `Mean_NTL` rises a median 141 % | D29 |
| `N_ValidW` | still constant within each unit (to 4 × 10⁻¹⁶); it moves by −0.03 % to +0.14 % | D36 |
| added | `SumLit_NTL`, `PWMeanTV_NTL` | D29, D35 |

**Edge cases found by the gate, documented rather than re-exported:**
- 22 unit-years have `N_LitW` above `N_Lit`, by at most 0.080: the sub-grid's edge rounding.
- One unit-year (Pasorapa, 1997) has a lit sliver of 0.0055 pixel-equivalents but no whole lit pixel,
  so its `Mean_NTL` is blank.

The Stata build asserts both (`MAX_W_OVER`, `N_SLIVER0`).

### 6.7 The cold read of the finished package (2026-12-02)

An independent reviewer, given only the package and no conclusions, read it cold (as in v2.1, §5.2). It
reported 18 findings. Each was re-measured before it was accepted, as the plan requires. **No data value
changed except `month_rse` (CR7)**; the rest are inference, documentation and register fixes.

| id | finding | verified | resolution |
|---|---|---|---|
| CR1 | The January 2017 step also moves the lit measures, in every unit; "v3.0's lit mean no longer steps" held only for the dimmest fifth's median | **yes**: into 2017 the national lit share rises 41 % and the lit mean falls 25 %; the median unit's lit share +0.47 log points (typical +0.07), lit mean −0.18 (typical +0.01); under v2.1's lit = any positive radiance the median unit's lit share did not step (+0.04 against +0.05) [STEP-03, STEP-04h]. The city lit-mean falls of L26 are mostly this step and the arrival of dim lit pixels (La Paz 17.29 → 14.85 into 2017; Sucre's lit share 0.089 → 0.298) [CITY-01] | QUALITY L25, L26 and §2.5, METHODS §5.2 and §7, DATA_GUIDE §9.9, validation §B4 and §F1, the Stata notes of `lit_share`, `ntl_mean_lit` and `viirs_phase` restated. The threshold was chosen by a pre-registered rule about the floor and is kept; whether another threshold avoids the step is a new open question (QUALITY §4, item 6) |
| CR2 | The notebook's partial correlations used iid t-tests, not province clusters (A2, B1, E1, D2) | **yes**: clustered, the VIIRS-era growth tests of the weighted mean fail Holm (0.22, 0.32, 0.32) while light per person survives against assets and unmet needs (0.0006, 0.009); the 30 level tests' largest Holm p is 0.0003, not below 10⁻⁷ [VAL-04, VAL-07] | `partial_r` (notebook) and `pcorr` (register) test the slope of the standardised residuals with province-clustered errors (D46); every affected statement restated |
| CR3 | `CLAIMS.md` and `SHA256SUMS` were stale against the working files; REPLICATION carried placeholders | yes (mid-revision state) | regenerated at release; `publish_to_data2026d.sh` refuses a stale `CLAIMS.md`; REPLICATION filled from the final R2 run |
| CR4 | Growth was validated only on endpoint differences, which span the 2017 step | yes | added, not pre-registered: the same tests on fitted trends with a 2017–2024 dummy (validation B1b, C6). Same size of correlation; one census pair significant (the weighted mean with Δ assets, 0.21, Holm p 0.016); the Atlas's changes no better [VAL-28, VAL-29] |
| CR5 | The "neighbour overlap" of coverage weights does not exist; the union reduction undercounts | **yes**: each unit's coverage-weighted count × cell area matches its own equal-area area to −0.15 % to +0.07 %, and 1.0000 in total [PART-01] | A9, L08, D36, P12a, METHODS §3.3 and §6, DATA_GUIDE §9.7 restated. The sub-grid decision (PR5, D36) stands as taken under its rule; which border allocation is closer for the 56 units it moves is a new open question (QUALITY §4, item 7) |
| CR6 | The seam's quintile medians rest on few units in the dimmest fifth (6 for the lit measures, 36 for the weighted mean, 48 for totals), and "×2.6" is on ln(x + ε) | **yes** [SEAM-10] | the unit counts and the transform are stated in METHODS §5.3, DATA_GUIDE §9.1, README §11 and the anomaly notebook |
| CR7 | `month_rse`: 90 zeros, 60 values where the annual total is zero, and undocumented blanks | **yes**: the 90 zeros are reconstructed unit-years whose twelve monthly values are identical (gap-filled copies) | `month_rse` is now 2012–2024 only and blank where the unit has no light (D47; 4,376 values) [DIAG-01, DIAG-02]; QUALITY §2.1 lists every blank of the diagnostics |
| CR8 | The Atlas's IDS includes satellite-based inputs, against "no kept indicator uses satellite data"; DATA_GUIDE §5.4 listed 7 indicators where the file holds 68 | yes | the IDS is reported beside the 67 benchmarks, never counted among them; METHODS §2.4, D43, DATA_GUIDE §3 and §5.4 restated |
| CR9 | The anomaly notebook said 1992 is low "not in the median unit", against STEP-02 | yes | corrected (+0.21 log points into 1993, against +0.04) |
| CR10 | "4,075 flags" are rows, one per flag and window | yes: 3,408 distinct flags | stated as rows everywhere |
| CR11 | Two fire-share definitions (0.917 and 0.89) | yes: the notebook divided the light-grid excess by the sub-grid total | the notebook and the register use the shipped light-grid share (Huacaya 2019, 0.917) [VAL-17] |
| CR12 | Two ranges for the time-varying weight (−2.9 to +0.25 %; −3.1 to +0.3 %) | yes: 2015–2024 vs 2015–2023, and 2024 is equal by construction | 2015–2023 everywhere [A6-07, POP-22] |
| CR13 | "The circularity does not inflate `ntl_pw_mean`" is stronger than the GHS-POP comparison allows | yes | softened: no sign of inflation; the comparison bounds the problem without isolating the covariate (L06, R6, DATA_GUIDE §9.3) |
| CR14 | The BRG claims transcribe the bridge report | partly: the report is a file the claims read | noted in the register: R2 re-runs the bridge script and compares its report byte for byte |
| CR15 | Stale cross-references (D24's 99 units, D06 after D33/D36, the DECISIONS header, R6 → L04, probe and CHG ranges) | yes | corrected |
| CR16 | README facts (unit types 336 / 4 / 3 without v3.0's retyping; boundary inputs "outside this repo"), stale comments in the Earth Engine script, the `ntl_sum_area` note, EE-12's date | yes | corrected; the script's comments only (its code hash is unchanged, EE-21) |
| CR17 | REPLICATION: R3 omitted `redatam_households.py`; R1's package needs stated two ways; `replicate_downstream.sh` named the wrong step | yes | corrected |
| CR18 | The quick-start `xtreg` ignores the 2017 step | yes | `i.viirs_phase` added (DATA_GUIDE §4, package README) |
