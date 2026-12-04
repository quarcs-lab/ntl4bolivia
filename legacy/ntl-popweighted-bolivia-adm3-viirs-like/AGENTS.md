# AGENTS.md: orientation for AI agents and reviewers

This file is for whoever audits or revises the Bolivia 343 population-weighted nighttime-light data
set next, whether an AI agent or a person. Read it before touching anything. It applies in both
places the files live:
- **the build pipeline**, `gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/` (where the files are made);
- **the data package**, `data2026d-bolivia343-nlt-cheng2026/` (what is published).

The path map between the two is in `REPLICATION.md` §2.

**Current version: 3.1.1 (2026-12-03),** which only renames this folder and its script (they were
`ntl-popweighted-bolivia-adm3/` and `ntl-popweighted-bolivia-adm3.js`; `CHANGELOG.md` 3.1.1). Before it, **3.1 (2026-12-03)** was a documentation release that cites the audit's DMSP-like
reference series (Chiovelli et al. 2026; `CHANGELOG.md` 3.1). The values are those of **3.0
(2026-12-02)**, an audit release that **changed values**: the lit threshold, the
93 m sub-grid for light sums, the native WorldPop grid for the weighted mean, one unit type; plus new
variables, diagnostics and benchmarks (`AUDIT.md` §6, `CHANGELOG.md` 3.0). The 2.1 files are kept in
the package's `archive/v2.1/`.

**Owner:** Carlos Mendez (Nagoya University). The owner decides; you propose.

---

## 1. Read in this order

| # | document | why |
|---|---|---|
| 1 | this file | rules, map and protocol |
| 2 | `QUALITY.md` | what the data are good for, every known limitation (L01–L26), open questions |
| 3 | `METHODS.md` | how the data were built, with formulas; the credibility results |
| 4 | `DECISIONS.md` | the choices that are deliberate (D01–D47); do not "fix" them |
| 5 | `AUDIT.md` | the v2.0 construction audit (A1–A14, probes P1–P6), the v2.1 documentation audit, and the v3.0 audit (§6: pre-registered rules, findings R1–R7 and B1–B12, probes P7–P12b, diagnostics D1–D8, decisions, and the cold read CR1–CR18 in §6.7) |
| 6 | `CLAIMS.md` | every documented number, recomputed; the verifier is `verify_bolivia343_claims.py` |
| 7 | `REPLICATION.md` | how to reproduce each file; software versions; provenance; hazards |
| 8 | `DATA_GUIDE.md` | the analyst's reference and the full variable dictionary |
| 9 | `CHANGELOG.md` | what changed between versions |

In the pipeline, documents 2–4 and 6–9 are in `viirs-like-via-bolivia343-boundaries/`, and `AUDIT.md`
is in the pipeline folder itself. In the package they are at the root, with `AUDIT.md` under `docs/`.

---

## 2. Ground rules

1. **Never edit a data file by hand.** Every data file is written by a script (`REPLICATION.md` §4).
   Change the script and rebuild.
2. **Every number in the documentation must be in the claims register.** If you add or change a
   number in METHODS, DATA_GUIDE, AUDIT, CHANGELOG, QUALITY or the validation narrative:
   - add or adjust a claim in `verify_bolivia343_claims.py`;
   - regenerate `CLAIMS.md`.

   A release has 0 FAIL. Round once, from the full-precision value: v2.1 found four numbers in v2.0
   that had been rounded twice (0.675 printed as 0.68). The same applies to the Stata notes in
   `build_bolivia343_panel_dta.do` (claim DOC-02). State the sample of every statistic: v2.1's
   independent review found trend statistics computed on 328 of 343 units without saying so.
3. **Respect the decisions.** A row of `DECISIONS.md` marked "owner" changes only with the owner's
   agreement. A row marked "build" changes only with a new measurement that shows it wrong. Add a row;
   never delete one.
4. **Ask the owner before any of these:**
   - starting an Earth Engine export task (it spends the owner's quota and writes to their Drive);
   - downloading a file;
   - publishing an Earth Engine app;
   - committing or pushing;
   - making the package public.

   Print-only Earth Engine runs (`CLASS_MODE = true` or `VERIFY_ASSETS = true`) queue nothing and are
   safe.
5. **Privacy.**
   - A Stata batch log prints the licence serial number in its header: never commit
     `build_bolivia343_panel_dta.log`. The codebook log is written by `log using` and is safe.
   - Do not put the owner's e-mail address in any file.
6. **Measure before you claim.** Prefer an assertion in a script (an Earth Engine `MUST` print, a
   Stata `assert`, a check in `check_bolivia343_panel_dta.py`, a claim) over a sentence that warns. If
   something was not measured, say so ("untested"), as `QUALITY.md` does.

---

## 3. The build, as a graph

```
Earth Engine assets ──► ntl-popweighted-bolivia-adm3-viirs-like.js ──► ntl_popw_bolivia343_annual_panel.csv  (22 cols)
 viirs_like_annual        (Code Editor, export tasks)        pop_bolivia343_wpr2025a_2015_2024.csv
 bolivia/bolivia343                                           ntl_popw_bolivia343_annual_boundaries.*
 WorldPop R2025A    ──► tools/ee_diagnostics_bolivia343.js ─► inputs/ee_diagnostics/ (D1–D8, v3.0 audit)
 (+ VNP14A1, GHS-POP,                                                 │
  GAIA, dmsp_like_econ)                                               ▼
INE tables (inputs/ine/) ─► build_bolivia343_benchmarks.py ─► bolivia343_census_benchmarks.csv
 (raw RAR ─► tools/redatam_counts.py,                         bolivia343_population_annual_census.csv
             tools/redatam_households.py)                     bolivia_dept_gdp_ine.csv
SDSN Atlas (inputs/sdsn_atlas/) ──►        (same script)   ─► bolivia343_census_assets.csv, bolivia343_sdsn_atlas_benchmarks.csv
inputs/ee_diagnostics/ ─► tools/build_light_diagnostics.py ─► bolivia343_light_diagnostics.csv
                                                                      │
panel CSV + boundaries ─► tools/build_anomaly_notebook.py ─► bolivia343_space_time_anomalies.ipynb ─► bolivia343_anomalies.csv
                                                                      │
all of the above ─► build_bolivia343_panel_dta.do ─► .dta (60 vars), _full.csv, _codebook.log/.pdf, _variables.csv
                                                                      │
                     check_bolivia343_panel_dta.py ◄──────────────────┤
                     tools/build_seam_bridge.py ─► bolivia343_seam_bridge_tests.json
                     tools/build_validation_notebook.py ─► bolivia343_validation.ipynb / .html
                     verify_bolivia343_claims.py ─► CLAIMS.md
                     publish_to_data2026d.sh ─► the data package (+ SHA256SUMS)
```

`tools/replicate_downstream.sh` runs everything below the Earth Engine line in a scratch directory
and compares the results with the shipped files.

---

## 4. Revision protocol

1. **Write the finding first.** Add it to `AUDIT.md`: a new section for a new audit, with an id,
   evidence, severity and resolution. A limitation goes into the `QUALITY.md` register; a reversed
   choice gets a new row in `DECISIONS.md`.
2. **Choose the version** (`CHANGELOG.md` explains the scheme):
   - **MAJOR** (3.0) if a delivered variable changes its value or meaning;
   - **MINOR** (2.2) if variables or files are only added, or the documentation is corrected.

   Update the version in:
   - `build_bolivia343_panel_dta.do` (header, `local version`, data label, citation note);
   - `check_bolivia343_panel_dta.py` (label check);
   - the headers of every document;
   - `publish/LICENSE`, `publish/CITATION.cff` and `publish/data2026d_README.md`.
3. **Rebuild only what changed, in dependency order** (§3):
   - Earth Engine (owner's approval) → benchmarks → light diagnostics → anomaly notebook → do-file →
     check → seam bridge → validation notebook → claims.
   - Each notebook is rebuilt from its builder and its narrative file in `tools/`. Write the narrative
     only after reading the executed outputs.
4. **Verify:**
   - `check_bolivia343_panel_dta.py`: every check passes (it prints N of N);
   - `verify_bolivia343_claims.py`: 0 FAIL;
   - `tools/replicate_downstream.sh <scratch>`: every compared file matches, or the differences are
     exactly the intended ones;
   - `node --check ntl-popweighted-bolivia-adm3-viirs-like.js` after any script edit.
5. **Update the documents** that state anything you changed:
   - METHODS, DATA_GUIDE, QUALITY, REPLICATION (versions, results of the last run), CHANGELOG;
   - the pipeline `README.md` §10 and §13;
   - the repository-level `README.md`, `exports/README.md` and `CLAUDE.md` (gee only).

   Then regenerate `CLAIMS.md`.
6. **Publish:** run `./publish_to_data2026d.sh` from the pipeline folder. It copies the fixed
   manifest, rewrites the relative paths, writes `SHA256SUMS` in both places, and verifies them. Then
   commit both repositories (owner's approval).

---

## 5. Running the open checks of `QUALITY.md` §4 safely

The v3.0 audit ran the checks this section listed in v2.1: the detection floor, fires and flares, the
reconstructed era and the fixed weight (`AUDIT.md` §6). These are the questions that remain:

| check | how, without an unapproved export |
|---|---|
| the January 2017 step (L25) | local first: `inputs/ee_diagnostics/diag_v3_bolivia343_D5_unitmonth.csv` holds every unit's light in every month; locate the step month by month for the dimmest fifth. Then a print-only probe of the monthly asset on a few dim units, 2016-07 to 2017-06 |
| glow vs genuine non-residential light (L13) | print-only probe: split the light on pixels without GHS-POP residents by distance to the nearest residential pixel (glow within ~1 km, activity beyond). A full table is a diagnostic export and needs the owner's approval |
| the low 1992 (L03) | local: D5 has the reconstruction's monthly values; compare April–December 1992 with April–December 1993, unit by unit |
| the reconstructed era beyond `dmsp_like_econ` (L02) | out of scope by decision D17; would need the owner to reopen it |
| claims coverage (L23) | local: extend `verify_bolivia343_claims.py` to the anomaly notebook's narrative and the README's TRY IT table |

---

## 6. Where things are (build pipeline)

| path | what |
|---|---|
| `ntl-popweighted-bolivia-adm3-viirs-like.js` | the Earth Engine script (v3.0): CONFIG block, MUST prints, export tasks; also courseware (TRY IT markers) |
| `tools/ee_diagnostics_bolivia343.js` | the v3.0 audit's diagnostic exports D1–D8 (print-only unless `QUEUE = true`) |
| `build_bolivia343_benchmarks.py` | INE census and GDP, household assets and the SDSN Atlas → benchmark CSVs |
| `tools/build_light_diagnostics.py` | the diagnostic tables → `bolivia343_light_diagnostics.csv` (non-residential and fire shares, GAIA, monthly precision) |
| `tools/build_seam_bridge.py` | the pre-registered seam-bridge tests → `bolivia343_seam_bridge_tests.json` |
| `build_bolivia343_panel_dta.do` | the Stata panel, CSV twin, codebook, variable dictionary |
| `check_bolivia343_panel_dta.py` | independent re-derivation of all 60 variables, and the stored data signature |
| `verify_bolivia343_claims.py` | the claims register |
| `tools/replicate_downstream.sh`, `tools/compare_outputs.py` | the R2 replication and its file comparison |
| `tools/redatam_counts.py`, `tools/redatam_households.py` | the INE REDATAM readers (persons and electricity; household assets) |
| `tools/build_*_notebook.py`, `tools/*_narrative.py` | notebook builders and their narratives |
| `tools/audit_probes/*.js` | the Earth Engine probes P1–P6 (v2.0) and P7–P12b (v3.0); print-only |
| `tools/requirements-bolivia343.txt` | pinned Python packages |
| `inputs/ine/` | INE input tables and their provenance (`raw/` is not committed) |
| `inputs/sdsn_atlas/` | the SDSN *Atlas ODS 2026* tables used as benchmarks, with their provenance |
| `inputs/ee_diagnostics/` | the Earth Engine diagnostic tables of the v3.0 audit, with their provenance |
| `inputs/boundaries/` | the boundary source, its cleaning script and QA report, and the zip uploaded to Earth Engine |
| `publish/`, `publish_to_data2026d.sh` | the package's README, LICENSE, CITATION.cff, and the publish script |
| `README.md`, `PRIMER.md`, `EXERCISES.md` | the pipeline's documentation and courseware for teaching the Earth Engine pipeline (shipped in the package's `code/`) |
| `viirs-like-via-bolivia343-boundaries/` | the data files and the dataset documentation |
