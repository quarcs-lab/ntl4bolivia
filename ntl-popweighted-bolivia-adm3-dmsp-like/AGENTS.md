# AGENTS.md: orientation for AI agents and reviewers

This file is for whoever audits or revises the Bolivia 343 DMSP-like nighttime-light data set next, whether an
AI agent or a person. Read it before touching anything. It applies in both places the files live:
- **the build pipeline**, `gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/` (where the files are made);
- **the data package**, `data2026e-bolivia343-nlt-chiovelli2026/` (what is published).

The path map between the two is in `REPLICATION.md` §2.

**Current version: 1.0 (2026-12-03),** the first release: a pre-registered audit release whose rules were
frozen in `gee` commit `87a6573` before any test ran (`AUDIT.md` §1). No test changed a value of the source:
every main column carries the authors' values (`CHANGELOG.md` 1.0).

**This panel has a twin.** The VIIRS-like panel (`gee` repository, `exports/ntl-popweighted-bolivia-adm3-viirs-like/`,
version 3.1) has the same units, weight, rules, benchmarks and variable names, and a different light source.
The owner decided that the two are **not compared head to head** (DECISIONS D10): the VIIRS-like panel enters
this one only as the origin of its machinery and as yardstick C of the switch tests.

**Owner:** Carlos Mendez (Nagoya University). The owner decides; you propose.

---

## 1. Read in this order

| # | document | why |
|---|---|---|
| 1 | this file | rules, map and protocol |
| 2 | `QUALITY.md` | what the data are good for, every known limitation (L01–L24), open questions |
| 3 | `METHODS.md` | how the data were built, with formulas; the credibility results |
| 4 | `DECISIONS.md` | the choices that are deliberate (D01–D41); do not "fix" them |
| 5 | `AUDIT.md` | the pre-registered rules and their amendment (§1), the freeze record and deviation log (§1.8), the construction checks (§2), the test results (§3), the findings (§4), the cold read (§5) |
| 6 | `CLAIMS.md` | every documented number, recomputed; the verifier is `verify_bolivia343_dmsplike_claims.py` |
| 7 | `REPLICATION.md` | how to reproduce each file; software versions; provenance; hazards |
| 8 | `DATA_GUIDE.md` | the analyst's reference and the full variable dictionary |
| 9 | `CHANGELOG.md` | what changed between versions |
| 10 | `docs/chiovelli2026.md` | the source paper's text: how the light was made |

In the pipeline, documents 2–4 and 6–9 are in `dmsp-like-via-bolivia343-boundaries/`, and `AUDIT.md` is in the
pipeline folder itself. In the package they are at the root, with `AUDIT.md` and the paper under `docs/`.

---

## 2. Ground rules

1. **Never edit a data file by hand.** Every data file is written by a script (`REPLICATION.md` §4). Change
   the script and rebuild.
2. **Every number in the documentation must be in the claims register.** If you add or change a number in
   any document the register lists (METHODS, DATA_GUIDE, AUDIT, CHANGELOG, QUALITY, DECISIONS, REPLICATION,
   the README, PRIMER, EXERCISES, the package landing page) or in a notebook narrative:
   - add or adjust a claim in `verify_bolivia343_dmsplike_claims.py`;
   - regenerate `CLAIMS.md`.

   A release has 0 FAIL. Round once, from the full-precision value: a value printed at four decimals and
   rounded again is the commonest error (1.2468 % printed as 0.0125 becomes a wrong "1.3 %"). The same
   applies to the Stata notes in `build_bolivia343_dmsplike_panel_dta_notes.do`. State the sample of every
   statistic: in this series half the DMSP-era unit-years are dark, so logs rest on a lit subset.
3. **Respect the decisions.** A row of `DECISIONS.md` marked "owner" changes only with the owner's agreement.
   A row marked "build" changes only with a new measurement that shows it wrong. Add a row; never delete one.
4. **Respect the pre-registration.** `AUDIT.md` §1, up to (not including) §1.8, is frozen: its SHA-256 is in
   §1.8. Never edit it. A departure from a frozen rule goes into the deviation log of §1.8, with what was done,
   when, and whether results had been seen.
5. **Ask the owner before any of these:**
   - starting an Earth Engine export task (it spends the owner's quota and writes to their Drive);
   - downloading a file;
   - publishing an Earth Engine app;
   - creating the package repository, committing or pushing;
   - making the package public.

   Print-only Earth Engine runs (`CLASS_MODE = true` or `VERIFY_ASSETS = true`, the diagnostics script with
   `QUEUE = false`, the probe `tools/ee_probe_dmsplike_max55.js`) queue nothing and are safe.
6. **Privacy.**
   - A Stata batch log prints the licence serial number in its header: never commit
     `build_bolivia343_dmsplike_panel_dta.log`. The codebook log is written by `log using` and is safe.
   - Do not put the owner's e-mail address, or a path that contains it, in any file.
7. **Measure before you claim.** Prefer an assertion in a script (an Earth Engine `MUST` print, a Stata
   `assert`, a check in `check_bolivia343_dmsplike_panel_dta.py`, a claim) over a sentence that warns. If
   something was not measured, say so ("untested"), as `QUALITY.md` does.

---

## 3. The build, as a graph

```
Earth Engine assets ──► ntl-popweighted-bolivia-adm3-dmsp-like.js ──► ntl_popw_bolivia343_dmsplike_annual_panel.csv (28 cols)
 dmsp_like_econ                (Code Editor, export task X2)
 bolivia/bolivia343  ──► tools/ee_diagnostics_bolivia343_dmsplike.js ─► inputs/ee_diagnostics/ (H, N, F, V; task X1)
 WorldPop R2025A     ──► tools/ee_probe_dmsplike_max55.js (print-only) ─► inputs/ee_diagnostics/probe_…_max_2007_2012.txt
 (+ VNP14A1, GHS-POP,                                                         │
  VNL v2)                                                                     ▼
VIIRS-like v3.1 panel (copied unchanged) ─► pop_bolivia343_wpr2025a_2015_2024.csv, ntl_popw_bolivia343_annual_boundaries.geojson,
                                            inputs/yardsticks/viirs_like_v31_ntl.csv (yardstick C), inputs/ee_diagnostics/diag_v3_bolivia343_D6_gaia.csv
INE tables (inputs/ine/), Atlas (inputs/sdsn_atlas/) ─► build_bolivia343_benchmarks.py ─► the five benchmark CSVs
inputs/ee_diagnostics/ ─► tools/build_light_diagnostics.py ─► bolivia343_dmsplike_light_diagnostics.csv
                          tools/build_threshold_test_dmsplike.py ─► bolivia343_dmsplike_threshold_test.json (PT1)
                          tools/build_measurement_tests_dmsplike.py ─► bolivia343_dmsplike_measurement_tests.json (PT4, PT5, VT-F)
                          tools/build_probe_max55.py ─► inputs/ee_diagnostics/probe_…_max_2007_2012.csv
                          tools/build_seam_tests_dmsplike.py ─► bolivia343_dmsplike_seam_tests.json (PT2, PT3)
panel CSV + boundaries ─► tools/build_anomaly_notebook.py ─► bolivia343_dmsplike_space_time_anomalies.ipynb ─► bolivia343_dmsplike_anomalies.csv
                                                                      │
all of the above ─► build_bolivia343_dmsplike_panel_dta.do ─► .dta (65 vars), _full.csv, _codebook.log/.pdf, _variables.csv
                                                                      │
                     check_bolivia343_dmsplike_panel_dta.py ◄──────────┤ (86 checks)
                     tools/build_validation_notebook.py ─► bolivia343_dmsplike_validation.ipynb / .html
                     verify_bolivia343_dmsplike_claims.py ─► CLAIMS.md
                     publish_to_data2026e.sh ─► the data package (+ SHA256SUMS)
```

`tools/replicate_downstream.sh` runs everything below the Earth Engine line in a scratch directory and
compares the results with the shipped files.

**Order matters at one point:** the measurement tests (VT-F) decide whether `vnl_phase` ships, and the
anomaly notebook's `system-step` tag and the do-file depend on that decision.

---

## 4. Revision protocol

1. **Write the finding first.** Add it to `AUDIT.md`: a new section for a new audit, with an id, evidence,
   severity and resolution. A limitation goes into the `QUALITY.md` register; a reversed choice gets a new row
   in `DECISIONS.md`. A new test gets its decision rule written down **before** it runs.
2. **Choose the version** (`CHANGELOG.md` explains the scheme):
   - **MAJOR** (2.0) if a delivered variable changes its value or meaning;
   - **MINOR** (1.1) if variables or files are only added, or the documentation is corrected.

   Update the version in:
   - `build_bolivia343_dmsplike_panel_dta.do` (header, `local version`, data label, citation note);
   - `check_bolivia343_dmsplike_panel_dta.py` (label check);
   - the headers of every document;
   - `publish/LICENSE`, `publish/CITATION.cff` and `publish/data2026e_README.md`.
3. **Rebuild only what changed, in dependency order** (§3):
   - Earth Engine (owner's approval) → benchmarks → light diagnostics → PT1 → PT4, PT5, VT-F → probe table →
     PT2, PT3 → anomaly notebook → do-file → check → validation notebook → claims.
   - Each notebook is rebuilt from its builder and its narrative file in `tools/`. Write the narrative only
     after reading the executed outputs.
4. **Verify:**
   - `check_bolivia343_dmsplike_panel_dta.py`: every check passes (it prints N of N);
   - `verify_bolivia343_dmsplike_claims.py`: 0 FAIL;
   - `tools/replicate_downstream.sh <scratch>`: every compared file matches, or the differences are exactly the
     intended ones;
   - `node --check ntl-popweighted-bolivia-adm3-dmsp-like.js` after any script edit. A comment-only edit keeps
     the code SHA-256 of `REPLICATION.md` §6.1; check it.
5. **Update the documents** that state anything you changed:
   - METHODS, DATA_GUIDE, QUALITY, REPLICATION (versions, results of the last run), CHANGELOG;
   - the pipeline `README.md`;
   - the repository-level `README.md`, `exports/README.md` and `CLAUDE.md` (gee only).

   Then regenerate `CLAIMS.md`.
6. **Publish:** run `./publish_to_data2026e.sh` from the pipeline folder. It refuses to run without a current
   `CLAIMS.md` with 0 FAIL, copies a fixed manifest, rewrites the relative paths, writes `SHA256SUMS` in both
   places, and verifies them. Then commit both repositories (owner's approval).

---

## 5. Running the open checks of `QUALITY.md` §4 safely

| check | how, without an unapproved export |
|---|---|
| the switch, pixel by pixel (L02) | local first: table H (`inputs/ee_diagnostics/diag_dmsplike_bolivia343_H_hist.csv`) has every unit's lit pixel-equivalents by DN value, 1992–2024. Then a print-only probe of the 2013 and 2014 images over a few units |
| 2009 beyond Bolivia (L04) | print-only probe: the asset's 2009 maximum over a wider box (South America). No export needed |
| glow vs genuine non-residential light (L07) | print-only probe: split the light on pixels without GHS-POP residents by distance to the nearest residential pixel. A full table is a diagnostic export and needs the owner's approval |
| 2024 (L11) | desk: read the authors' release notes for a validation of 2024–2025 |
| claims coverage (L24) | local: extend `verify_bolivia343_dmsplike_claims.py` |

---

## 6. Where things are (build pipeline)

| path | what |
|---|---|
| `ntl-popweighted-bolivia-adm3-dmsp-like.js` | the Earth Engine script (v1.0): CONFIG block, MUST prints, export task; also courseware (TRY IT markers) |
| `tools/ee_diagnostics_bolivia343_dmsplike.js` | the audit's diagnostic exports H, N, F, V (print-only unless `QUEUE = true`) |
| `tools/ee_probe_dmsplike_max55.js`, `tools/build_probe_max55.py` | the print-only probe of each unit's maximum DN over 2007–2012, and its table |
| `build_bolivia343_benchmarks.py` | INE census and GDP, household assets and the SDSN Atlas → benchmark CSVs |
| `tools/build_light_diagnostics.py` | the diagnostic tables → `bolivia343_dmsplike_light_diagnostics.csv` |
| `tools/build_threshold_test_dmsplike.py`, `tools/build_measurement_tests_dmsplike.py`, `tools/build_seam_tests_dmsplike.py` | the pre-registered tests PT1; PT4, PT5, VT-F; PT2, PT3 |
| `build_bolivia343_dmsplike_panel_dta.do`, `build_bolivia343_dmsplike_panel_dta_notes.do` | the Stata panel, CSV twin, codebook, variable dictionary; the notes |
| `check_bolivia343_dmsplike_panel_dta.py` | independent re-derivation of all 65 variables, and the stored data signature |
| `verify_bolivia343_dmsplike_claims.py` | the claims register |
| `tools/replicate_downstream.sh`, `tools/compare_outputs.py` | the R2 replication and its file comparison |
| `tools/redatam_counts.py`, `tools/redatam_households.py` | the INE REDATAM readers |
| `tools/build_*_notebook.py`, `tools/*_narrative.py` | notebook builders and their narratives |
| `tools/requirements-bolivia343-dmsplike.txt` | pinned Python packages |
| `inputs/` | the input tables and their provenance (`inputs/README.md`) |
| `docs/chiovelli2026.md` | the source paper's text |
| `publish/`, `publish_to_data2026e.sh` | the package's README, LICENSE, CITATION.cff, and the publish script |
| `README.md`, `PRIMER.md`, `EXERCISES.md` | the pipeline's documentation and courseware |
| `dmsp-like-via-bolivia343-boundaries/` | the data files and the dataset documentation |
