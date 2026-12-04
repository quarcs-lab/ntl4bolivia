# code/: the build code of the Bolivia 343 DMSP-like panel (version 1.0)

These files are copied unchanged from the build pipeline, `gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/`.
They expect the pipeline's layout, with the data in `dmsp-like-via-bolivia343-boundaries/` beside them.

**What runs in place, in this package's layout:**
- `check_bolivia343_dmsplike_panel_dta.py` finds `../data/` itself, and so does the claims verifier
  `verify_bolivia343_dmsplike_claims.py` (`REPLICATION.md` gives its exact command).
- `tools/replicate_downstream.sh WORKDIR` assembles the pipeline layout in `WORKDIR` from `../data/`,
  `../docs/` and this folder. It rebuilds everything downstream of Earth Engine and compares the results with
  the shipped files:
  - tables cell by cell;
  - the `.dta` as a table;
  - the notebooks by their printed outputs.

**Reading pipeline paths here.** The pipeline's README follows below this table. In it, and in the primer
and exercises:
- the folder `dmsp-like-via-bolivia343-boundaries/` means `../data/` (data) or the package root
  (documentation);
- `AUDIT.md` and the two notebooks mean the files in `../docs/`;
- the READMEs under `inputs/` are byte copies, because 62 of the input files were hashed when the audit's
  rules were frozen (`AUDIT.md` §1.8) and the claims register re-checks that hash. Their `../AUDIT.md` and
  `../../AUDIT.md` are the package's `docs/AUDIT.md`.

| file | what it does |
|---|---|
| `ntl-popweighted-bolivia-adm3-dmsp-like.js` | The Earth Engine script that wrote the panel CSV. Runs in the Earth Engine Code Editor only; `REPLICATION.md` |
| `tools/ee_diagnostics_bolivia343_dmsplike.js` | The audit's Earth Engine diagnostic exports H (DN histogram), N (non-residential light), F (night fires) and V (VNL v2), in `inputs/ee_diagnostics/` |
| `tools/ee_probe_dmsplike_max55.js` | The print-only probe of each unit's maximum DN over 2007–2012 (the separate report of PT3) |
| `build_bolivia343_benchmarks.py` | INE census and GDP tables (`inputs/ine/`) and the SDSN Atlas (`inputs/sdsn_atlas/`) → the five benchmark CSVs |
| `tools/build_probe_max55.py` | The probe's printed string → `inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv` |
| `tools/build_light_diagnostics.py` | The diagnostic tables → `bolivia343_dmsplike_light_diagnostics.csv` |
| `tools/build_threshold_test_dmsplike.py` | PT1, the strict lit threshold → `bolivia343_dmsplike_threshold_test.json` |
| `tools/build_measurement_tests_dmsplike.py` | PT4 (fires), PT5 (non-residential light) and VT-F (the 2017 step) → `bolivia343_dmsplike_measurement_tests.json` |
| `tools/build_seam_tests_dmsplike.py` | PT2 (the 2013→2014 switch) and PT3 (2009–2010) → `bolivia343_dmsplike_seam_tests.json` |
| `build_bolivia343_dmsplike_panel_dta.do`, `build_bolivia343_dmsplike_panel_dta_notes.do` | The Stata panel, its CSV twin, the codebook and the variable dictionary (Stata 16+); the second file holds the labels, units, sources, formulas and notes |
| `check_bolivia343_dmsplike_panel_dta.py` | Independent re-derivation of every derived variable, and the data signature stored in the `.dta` |
| `verify_bolivia343_dmsplike_claims.py` | The claims register: every documented number recomputed (`CLAIMS.md`) |
| `tools/replicate_downstream.sh`, `tools/compare_outputs.py` | One-command rebuild and comparison (replication level R2) |
| `tools/redatam_counts.py`, `tools/redatam_households.py` | Readers for INE's REDATAM census bases: persons and electricity; household assets |
| `tools/build_anomaly_notebook.py`, `tools/anomaly_notebook_narrative.py` | The space-time and anomaly notebook (writes `bolivia343_dmsplike_anomalies.csv`) |
| `tools/build_validation_notebook.py`, `tools/validation_notebook_narrative.py` | The validation notebook |
| `tools/requirements-bolivia343-dmsplike.txt` | Pinned Python packages |
| `inputs/README.md` | Provenance and SHA-256 of the copied and exported inputs |
| `inputs/ine/` | The INE input tables (census and GDP), their provenance and SHA-256 (`inputs/ine/README.md`). The raw REDATAM archives are not included; their URLs and hashes are |
| `inputs/sdsn_atlas/` | The SDSN *Atlas ODS 2026* tables used as benchmarks, with provenance and SHA-256 |
| `inputs/ee_diagnostics/` | The Earth Engine tables H, N, F and V; the GAIA table copied from the VIIRS-like audit; and the probe's raw print and its table |
| `inputs/yardsticks/` | Yardstick C of the switch tests: the light columns of the VIIRS-like Bolivia 343 panel, version 3.1 |
| `inputs/boundaries/` | The boundary source (SDSN Bolivia 2025), the cleaning script and its QA report, INE's code list, and the zip uploaded to Earth Engine (`inputs/boundaries/README.md`) |
| `publish_to_data2026e.sh` | The script that built this package from the pipeline, including the path rewrites applied to the documents |
| `README.md` (below), `PRIMER.md`, `EXERCISES.md` | The pipeline's own documentation and teaching material: Earth Engine concepts, the script's design, and the live record of the TRY IT runs |
