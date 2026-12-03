# Changelog: Bolivia 343 population-weighted nighttime-light panel

Versions follow `MAJOR.MINOR`. A MAJOR version changes the value or the meaning of a delivered
variable; a MINOR version only adds or documents (`../AGENTS.md` §4 has the release protocol). Each entry says what changed, why, and how to
recover the previous value where that is possible. The audits behind v2.0 and v3.0 are in `../AUDIT.md`.

---

## 3.1.1 — 2026-12-03 (rename only: values and files unchanged)

**No value changes, and no data file was rebuilt.** A patch number, outside the usual `MAJOR.MINOR`
scheme, because nothing was added or documented: the build folder and its Earth Engine script were
renamed so that the VIIRS-like panel and its DMSP-like twin (`gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/`)
read as a pair.

- `gee/exports/ntl-popweighted-bolivia-adm3/` → `gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/`.
- `ntl-popweighted-bolivia-adm3.js` → `ntl-popweighted-bolivia-adm3-viirs-like.js`. Its content is
  unchanged, so both SHA-256 fingerprints in REPLICATION §6 and claim EE-21 still hold.
- Every live path, run instruction and link now uses the new names. The scripts that read version
  1.0 and 2.1 from git (`verify_bolivia343_claims.py`, `tools/replicate_downstream.sh`,
  `publish_to_data2026d.sh`) keep the **old** path on purpose: commits `8650ebd` and `009576e`
  hold the folder under that name.
- **Still the old name, until the next Stata build:** the `.dta`'s label, `char [source]` and dataset
  notes, and the codebook (`_codebook.log`/`.pdf`) and variable dictionary (`_variables.csv`) written
  with it, still say `ntl-popweighted-bolivia-adm3.js` and version 3.1. The do-file already writes the
  new names; it was not re-run, so the data files and `SHA256SUMS` are byte-identical to 3.1.

---

## 3.1 — 2026-12-03 (documentation release: values unchanged)

**No value changes.** Every data file carries the values of 3.0. The `.dta` was rebuilt only so that
its label and notes name version 3.1; its data signature is unchanged.

- **The audit's DMSP-like reference series is cited.** `dmsp_like_econ`, the DMSP reference of the
  v3.0 audit (diagnostic D6; tests PR6 and PR7), is the `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic Journal*, doi:10.1093/ej/ueaf134,
  from the authors' Zenodo release *Harmonized Nighttime Lights, 1992–2025*
  (doi:10.5281/zenodo.20558766, CC BY 4.0), uploaded unchanged by the owner. Version 3.0 called it
  "the owner's" (or "the author's") series and its provenance undocumented. No delivered variable
  uses it.
  - Corrected in METHODS §2 and §9, DATA_GUIDE §2 and §9.12, QUALITY L17 (its license),
    `references.bib` (two new entries), the validation notebook (§D1), `inputs/ee_diagnostics/README.md`,
    the package's LICENSE and CITATION.cff, and a dated note in AUDIT §6.
  - The script's preset gets a comment above it. The exported note string is unchanged, so the code
    fingerprint (REPLICATION §6.1, claim EE-21) holds.
- **Stale statements corrected:** the pipeline README's header and status still described v2.1, and
  its preset table still listed `dmsp_like_econ` as never run (probe P11 measured it in v3.0).

---

## 3.0 — 2026-12-02 (audit release: values change)

**Values change.** Version 3.0 is the outcome of the v3.0 audit (`../AUDIT.md` §6). Every change below
applies a decision rule that was written down before its test ran (AUDIT §6.2 and its dated
amendments); the deviation log of §6.2 lists what was done differently. The version 2.1 files are kept
in the package's `archive/v2.1/`, so every v2.1 value stays recoverable.

### Changed values

Measured by the regression gate against v2.1 (AUDIT §6.6; claims CHG-01–CHG-08):

| variable (CSV name) | what changed | why | size of the change |
|---|---|---|---|
| `n_px_lit`, `n_px_lit_w`, `lit_share`, `ntl_mean_lit` (`N_Lit`, `N_LitW`, `Mean_NTL`) | "lit" now means radiance **above 0.4 nW/cm²/sr**, not above 0, in every year; `ntl_mean_lit` = `ntl_sum_lit / n_px_lit_w` | the VIIRS detection floor rises to the 0.4 nW bin by 2022 (D29) | 2,005 unit-years lose every lit pixel; blank `ntl_mean_lit` 389 → 2,394; where both exist, `ntl_mean_lit` rises a median 141 % |
| `ntl_sum`, `ntl_sum_area`, `n_px_lit_w`, `n_px_valid_w` (`Sum_NTL`, `SumArea_NTL`, `N_LitW`, `N_ValidW`) | taken on WorldPop's **93 m sub-grid**: a border light pixel's light goes to the side where its cells lie | rule PR5 (D36), adopted to remove an overlap of Earth Engine's coverage weights; the cold read later showed there was none (AUDIT §6.7, CR5) | `ntl_sum` −5.3 % to +9.3 % (1st–99th percentile of unit-years); in 2024, 56 of 339 lit units by more than 1 % |
| `ntl_pw_mean`, `pop_2024` (`PWMean_NTL`, `Population`) | summed on WorldPop's **native 3″ grid**, each cell reading the radiance of its light pixel, instead of the light-grid density round trip | exact by construction (D33) | `ntl_pw_mean` −62.7 % to +37.2 %; `pop_2024` −2.0 % to +5.4 % per unit, national 12,318,542.30 → 12,326,588.92 |
| `pop_wp` | the WorldPop series is the native-grid sum | the same grid as `pop_2024` (D33) | v2.1's `pop_wp_native` |
| `unit_type`, `unit_type_code` | Uru Chipaya (`040903`) is `indigenous_autonomy` | INE's list (D40, L24) | 1 unit: 335 / 5 / 3 |
| `anom_*`, `bolivia343_anomalies.csv` | per-person light on census population; flags in 2016–2018 tagged `system-step`; `dark/zero` uses each measure's own zero; `low-signal` counts pixels above 0.4 nW | D41, D44 | 4,296 → 4,075 rows (3,408 distinct flags); shortlist 99 → 35 units |
| `pw_obs_share` (`PWObsShare`) | — | native-grid arithmetic | within 4.4 × 10⁻¹⁶ |

### Added

- **Variables (`.dta`: 51 → 60):**
  - `ntl_sum_lit` (`SumLit_NTL`): light above the threshold;
  - `ntl_pw_mean_tv` (`PWMeanTV_NTL`): the weighted mean with each year's own WorldPop weight,
    2015–2024 (D35);
  - `ntl_sum_res`: residential light, and `nonres_share`, the share of light on pixels with no
    GHS-POP residents (D39);
  - `fire_excess_share`: the night-fire excess share, 2012–2024 (D31);
  - `gaia_imperv_px`: GAIA impervious surface, 1992–2018;
  - `month_n`, `month_rse`: the number of monthly composites and, for 2012–2024, the precision of the
    annual value (D47);
  - `viirs_phase`: around the January 2017 step (L25);
  - `flag_light_pc10`: light per census person above ten times the national level (D39).
- **Files:** `bolivia343_light_diagnostics.csv`, `bolivia343_census_assets.csv` (asset index 2001 /
  2012 / 2024), `bolivia343_sdsn_atlas_benchmarks.csv` (SDSN *Atlas ODS 2026*),
  `bolivia343_seam_bridge_tests.json`. In `code/`: the diagnostic tables (`inputs/ee_diagnostics/`),
  the Atlas tables (`inputs/sdsn_atlas/`), the census asset and housing tables (`inputs/ine/census/`),
  and the tools that use them.
- **Validation** rebuilt on the pre-registered tests (D42): province-clustered and Conley standard
  errors, Moran's I, a wild-cluster bootstrap for the nine departments, Prais–Winsten trends, Holm
  adjustments, and the new benchmarks (asset index, Atlas poverty, metered electricity). Every number
  in its narrative is a claim (VAL-01–VAL-29, BRG-01–BRG-05).
- **The SDSN Atlas validation** (owner's request, pre-registered as amendment 5; D45; validation §C,
  METHODS §5.6): every Atlas indicator that measures the municipality, 38 from the censuses and 29
  administrative, tested in 2012, in 2024 and for the change, with expected signs fixed beforehand. Levels
  validate in both years (37 and 35 of 38 signed indicators right-signed with the weighted mean, 27 and
  29 significantly); changes barely do (27 right-signed, 4 significant, median r 0.10). All 16 Atlas
  tables now ship in `inputs/sdsn_atlas/`.
- **The claims register** now also verifies the v2.x audit record on the v2.1 files (claims with the
  suffix h) and checks 17 numeric Stata notes (DOC-02): 191 PASS, 0 FAIL, 19 RECORDED, of 210 claims.

### The cold read (AUDIT §6.7)

An independent reviewer read the finished package cold; all 18 findings were re-measured before being
acted on. Changes:
- **`month_rse`** is now 2012–2024 only and blank where the unit has no light (D47): many reconstructed
  months are gap-filled copies. 4,376 values remain.
- **Inference:** every partial correlation's p-value and interval are province-clustered (D46), not iid.
  The level tests stay below Holm p 0.001; of the VIIRS-era growth tests, only light per person against
  Δ assets and Δ unmet needs clears Holm.
- **Added tests** (not pre-registered): growth on fitted trends with a 2017–2024 dummy (validation B1b,
  C6). They agree with the endpoints: a weak, right-signed signal.
- **Corrected statements:**
  - the January 2017 step also makes the lit share and the lit mean step in every unit (L25, L26);
  - the coverage weights do not overlap: the union reduction falls short (L08, A9, D36);
  - the seam's dimmest-fifth medians rest on few units (SEAM-10);
  - the Atlas's IDS contains satellite-based inputs and is reported beside the benchmarks (D43, D45);
  - one fire-share definition (light grid);
  - one range for the time-varying weight (2015–2023);
  - softer wording on the weight's night-light covariate (L06);
  - anomaly rows versus distinct flags;
  - stale cross-references, README facts and replication steps; the quick start now controls for
    `viirs_phase`.

### Not changed, by test

- No fire mask: night-fire light is 0.15–0.67 % of national light (D31).
- The annual composites stay the VIIRS-era definition (D32).
- The fixed weight stays 2024 (D34).
- No seam bridge: no candidate passed its out-of-sample tests (D37).
- The reconstructed era is documented, not replaced (D38).

### Removed

- `pop_wp_native` (`PopNative`), now the same as `pop_wp`.

### Recovering version 2.1

The 2.1 files are in `archive/v2.1/`. No v3.0 variable can be turned back into its 2.1 value by a
formula, because the grids changed; read the archived files instead.

The `.dta` data signature is `11319:60(61445):3507446523:2232619645`.

---

## 2.1 — 2026-12-02 (documentation and reproducibility release)

**No data value changed.**
- The CSV files are byte-identical to 2.0.
- The `.dta` was rebuilt for its notes and label. Its data signature is unchanged:
  `11319:51(38731):1988960684:3184299354`.

### Added

- **`CLAIMS.md` and `../verify_bolivia343_claims.py`: a claims register.** Every number stated in
  METHODS, DATA_GUIDE, AUDIT, this changelog and the validation narrative is recomputed from the
  shipped data files and compared with the documented value: 110 PASS, 0 FAIL, 17 RECORDED, of 127
  claims. The 17 are Earth Engine probes and external figures, with their sources named.
- **`QUALITY.md`:** the quality statement, a fitness-for-use table, and a limitations register
  (L01–L24) giving each limitation's size, evidence, status and the test that would settle it, plus
  the open questions for the next audit.
- **`REPLICATION.md`:**
  - six replication levels (R0 integrity to R5 Earth Engine), with commands, expected output and
    the result of the last run;
  - exact software versions;
  - the provenance of the Earth Engine files (script SHA-256, commit, assets) and a fingerprint of
    the Earth Engine panel;
  - known hazards.
- **`DECISIONS.md`:** the design decisions D01–D28, each with who decided, why, and what it costs.
- **`../AGENTS.md`:** orientation for AI agents and reviewers: reading order, ground rules, the build
  graph and the revision protocol.
- **`../tools/replicate_downstream.sh`** (with `../tools/compare_outputs.py`): rebuilds every file
  downstream of Earth Engine in a scratch directory and compares it with the shipped one. Run
  2026-12-02: every compared file matches (`REPLICATION.md` §5).
- **`../tools/requirements-bolivia343.txt`:** pinned Python packages.
- **`../inputs/boundaries/`:** the SDSN source of the boundaries, the cleaning script, its QA report,
  INE's code list and the zip uploaded to Earth Engine (copied from `quarcs-lab/data-quarcs`).
- **`ntl_popw_bolivia343_annual_panel_variables.csv`:** a machine-readable variable dictionary. It is
  written by the do-file from the saved `.dta`, one row per variable: type, label, units, source,
  formula, CSV name, ε and notes.
- **`SHA256SUMS`:** checksums of every shipped file.
- **In the data package:**
  - `code/`: the build scripts and the INE input tables;
  - `archive/v1.0/`: the v1.0 Earth Engine panel and anomaly table, for the regression claims;
  - `CITATION.cff`;
  - `AGENTS.md`.

### Corrected documentation

These numbers were found wrong by the claims register (`../AUDIT.md` §5):
- Electricity access vs `ntl_pw_mean`, Spearman ρ in 1992: **0.67**, not 0.68.
- Long-difference correlation of department GDP and light, 1992→2011: **0.26**, not 0.27.
- WorldPop vs census, Potosí's department total: **+48 %**, not +47 %. The unit and department
  comparisons are now stated to use WorldPop's native-resolution sum. The range is "−46 % to +48 %",
  not "±47 %".
- Validation narrative: Oruro's median unit ratio is **0.63**, not 0.64; the 2011→2012 change in
  `lit_share` for the fourth brightness quintile is **−0.76**, not −0.77.
- `AUDIT.md` A12: 0.096 is the mean lit share of **2012–2024**; the 2013–2024 mean is 0.098.
- **Pixel size.**
  - A 15″ pixel in Bolivia is about **461 m north–south by 427–457 m east–west**, and
    **0.197–0.211 km²** (WGS84 ellipsoid).
  - v2.0 said "464 m × 445 m" and 0.198–0.211 km².
  - The `.dta` characteristic `[units]` of the pixel counts is corrected.
- **Names:** eight names are shared by 17 units in different departments (San Pedro by three), not
  "nine repeat".
- **Validation narrative, §G:** the northern and southern pixel areas were swapped. Northern units'
  lit pixels are 0.2105 km² and southern ones 0.1975 km²: northern pixels are 6.6 % larger.
- **A `.dta` dataset note:** every v1.0 column other than `Mean_NTL` is **16 of 17**, not "14".
- `DATA_GUIDE.md` §12: the per-unit `pop_census` statistics are for 1 July 2024 (extrapolated).
- **Courseware** (pipeline `README.md` §2.6, §7.2; `EXERCISES.md` E8, E9): the TRY IT #10 values and
  the E8 ratios used v1.0's `Mean_NTL`. They now give the v2.0 values (La Paz 2013 12.73 → 1.97; E8
  ratios 3.33, 2.16, 1.66) beside the v1.0 ones.

### Corrected after an independent review of the package (`../AUDIT.md` §5.2)

- **Samples.** The noise and trend statistics use only the units lit in every year (328 of 343 for
  2013–2024; 307 for 1992–2011). This is now stated, and the small-unit noise is called a lower bound.
  94 % of the 328 have a significant trend, 90 % of all 343.
- **Standard errors.** The GDP elasticities' SEs are clustered by department, not HC1. The GDP and
  light variables are named.
- **Log transform.** The ε-log comparison is restated on full years and one sample (1993→2011, 303
  units): median growth 0.039 vs 0.061, β +0.001 vs −0.013. The v2.0 figures (0.045 / 0.077,
  +0.007 / −0.013) started from the partial year 1992 and compared different samples.
- **Population gap.** The −0.08 % between the weight and the raster is 0.02 % people outside the
  polygons and 0.07 % lost in the resampling to the light grid, not "people on water and salt flats".
- **Unit types.** 336 / 4 / 3 come from labels in the unit names; INE's classification counts 335
  municipalities and 8 TIOCs (limitation L24).
- **Stata notes** (the `.dta` was rebuilt again; its data signature is unchanged):
  - `era`: the seam figures are now in pure logs (+1.17 / −0.27);
  - `mun_name`: eight names, not nine;
  - `viirs_partial_yr`: 89 of the 182 reversals are lit-share dips, not "mostly";
  - `ntl_sum_area`: 6.6 %;
  - `ln_ntl_pw_mean`: the 1993→2011 design;
  - `unit_type_code`: the source of the types.
- **Smaller fixes.** The census interpolation counts time in days. The 2012–2024 levels R² is
  0.60–0.73 throughout. The partition excess is 0.4–0.6 % for light. The Stata quick start fits a
  common trend within units, not "unit-specific trends". The REDATAM archives are 290 MB (1.4 GB
  extracted). R3 needs a download.
- **Reproducibility tooling.**
  - `check_bolivia343_panel_dta.py` runs in the package layout.
  - `replicate_downstream.sh` no longer reports copied files as rebuilt when Stata is absent.
  - REPLICATION.md has a setup step.
  - The v1.0 double count is recomputed (REG-04).
  - Claims DOC-01 and DOC-02 check that the documents and the Stata notes state the recomputed values.
- **The package now also ships:**
  - the pipeline's README, primer and exercises (`code/`), so the Earth Engine TRY IT records are
    reachable;
  - the boundary source, the cleaning script and its QA report (`code/inputs/boundaries/`);
  - the publish script, with its path rewrites. Links inside the notebook HTMLs are rewritten for
    `docs/`.

### Not changed

Every data value, variable name and file name of 2.0.

---

## 2.0 — 2026-12-02 (audit release)

### Changed values

| variable (CSV name) | v1.0 | v2.0 | why | v1.0 value from v2.0 |
|---|---|---|---|---|
| `ntl_mean_lit` (`Mean_NTL`) | `ntl_sum / n_px_lit` | `ntl_sum / n_px_lit_w` | The coverage-weighted sum was divided by a whole-pixel count, biasing the mean down by 4 % at the median, by more than 20 % in 6 % of lit unit-years, and far more where only a sliver of a lit pixel lies inside (AUDIT A3) | `ntl_sum / n_px_lit` |
| `lit_share` | `n_px_lit / n_px_valid` | `n_px_lit_w / n_px_valid_w` | Same mismatch. The median unit-year moves by +0.4 % (5–95 %: −17 % to +6 %) | `n_px_lit / n_px_valid` |
| `ln_ntl_mean_lit`, `ln_lit_share` | as above | follow the new definitions; ε recomputed (0.0420, 0.00238) | — | — |
| `anom_*` | counted a spatial-change flag found in both VIIRS windows twice | each flag counts once (AUDIT A4) | In v1.0, 69 of the 130 distinct spatial-change flags were found in both VIIRS windows and counted twice | — |
| `anom_*`, `anom_shortlist`, `bolivia343_anomalies.csv` | 4,338 flags; shortlist 101 | 4,296 flags; shortlist **99** | The anomaly notebook was re-run on the v2.0 `ntl_mean_lit` and `lit_share`. Calamarca, Quirusillas, Teoponte and Villa Abecia leave the shortlist; Humanata and Yotala join | — |

Every other v1.0 column was re-exported from Earth Engine and reproduces v1.0 to within 7 × 10⁻¹⁶
(relative); counts, populations and areas are bit-identical.

### Added

- **Earth Engine panel columns:**
  - `SumArea_NTL` → `ntl_sum_area`: radiance × pixel area, removing a 6.6 % north–south tilt in
    levels (A6);
  - `N_LitW` / `N_ValidW` → `n_px_lit_w` / `n_px_valid_w`: coverage-weighted pixel counts (A3).
- **Population:**
  - `pop_census` and `pop_census_method`: INE census population of 1992, 2001, 2012 and 2024 on the
    343 units, interpolated to every year (A8);
  - `pop_wp` and `pop_wp_native`: WorldPop R2025A of each year 2015–2024, on the light grid and at
    native resolution (A7);
  - `ntl_pc_census` and `ntl_pc_wp`: light per person for each population.
- **Pure logs** `lnp_ntl_sum`, `lnp_ntl_pw_mean`, `lnp_ntl_pc`, `lnp_ntl_pc_census`, `lnp_ntl_pc_wp`,
  `lnp_ntl_mean_lit`, `lnp_lit_share`, for growth and convergence. The `ln_*` (x + ε) variables
  compress growth in the dim 1990s (A2).
- `partial_year`: 1992 and 2012 are April–December means (A5). `viirs_partial_yr` is kept.
- **Files:**
  - `ntl_popw_bolivia343_annual_panel_full.csv`: a CSV twin of the `.dta`;
  - `pop_bolivia343_wpr2025a_2015_2024.csv`, `bolivia343_population_annual_census.csv`,
    `bolivia343_census_benchmarks.csv` (population and household electricity) and
    `bolivia_dept_gdp_ine.csv`;
  - `METHODS.md`, `references.bib`, this changelog, `../AUDIT.md`;
  - `../bolivia343_validation.ipynb` / `.html`.
- **Build:**
  - `../build_bolivia343_benchmarks.py` and `../tools/redatam_counts.py` (INE inputs);
  - the two notebook builders, now committed under `../tools/` (they lived outside the repository in
    v1.0, A11).

### Corrected documentation

- "`ntl_pc` is the one measure without a 2012 level break" holds only nationally. Unit by unit, every
  measure breaks in a brightness-dependent way at 2012 (A1).
- "2012 is the only partial year": 1992 is one too (A5).
- "The reconstructed era lights many more dim pixels than VIIRS" was true only for 2011 vs 2012.
- `ntl_mean_lit`'s border bias was described as "slight" (A3).
- The anomaly-count note claimed a flag found in several windows counts once; that is now true (A4).
- The space-time notebook's 1990s "divergence" is a property of the ε transform; it is convergence in
  pure logs (A2).

### Not changed

- `ntl_sum`, `ntl_pw_mean`, `pop_2024`, the pixel counts, both areas and the boundary files.
- The `ln_*` variables keep their names and their ε rule.

---

## 1.0 — 2026-12-01 / 2026-12-02

- **2026-12-01:** first delivery of the Earth Engine panel CSV (17 columns), the GeoJSON and Shapefile
  boundaries, and the space-time anomaly notebook.
- **2026-12-02:** the documented Stata panel (34 variables), the data guide, and the three-window
  re-run of the notebook.
