# code/: the build code of the Bolivia 343 panel (version 3.1.1)

These files are copied unchanged from the build pipeline, `gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/`.
They expect the pipeline's layout, with the data in `viirs-like-via-bolivia343-boundaries/` beside them.

**What runs in place, in this package's layout:**
- `verify_bolivia343_claims.py` and `check_bolivia343_panel_dta.py` find `../data/` themselves;
- `tools/replicate_downstream.sh WORKDIR` assembles the pipeline layout in `WORKDIR` from `../data/`
  and this folder, rebuilds everything downstream of Earth Engine, and compares the results with
  `../data/`.

**Reading pipeline paths here.** The pipeline's README follows below this table. In it and in the
primer and exercises, the folder `viirs-like-via-bolivia343-boundaries/` means `../data/` (data) or
the package root (documentation), and `AUDIT.md` means `../docs/AUDIT.md`.

| file | what it does |
|---|---|
| `ntl-popweighted-bolivia-adm3-viirs-like.js` | The Earth Engine script (v3.0) that wrote the panel CSV, the WorldPop series and the boundary files. Runs in the Earth Engine Code Editor only; `REPLICATION.md` §6 |
| `tools/ee_diagnostics_bolivia343.js` | The v3.0 audit's Earth Engine diagnostic exports D1–D8 (`inputs/ee_diagnostics/`) |
| `build_bolivia343_benchmarks.py` | INE census and GDP tables (`inputs/ine/`) and the SDSN Atlas (`inputs/sdsn_atlas/`) → the five benchmark CSVs |
| `tools/build_light_diagnostics.py` | The diagnostic tables → `bolivia343_light_diagnostics.csv` |
| `tools/build_seam_bridge.py` | The pre-registered seam-bridge tests → `bolivia343_seam_bridge_tests.json` |
| `build_bolivia343_panel_dta.do` | The Stata panel, its CSV twin, the codebook and the variable dictionary (Stata 16+) |
| `check_bolivia343_panel_dta.py` | Independent re-derivation of all 60 variables, and the data signature stored in the `.dta` |
| `verify_bolivia343_claims.py` | The claims register: every documented number recomputed (`CLAIMS.md`) |
| `tools/replicate_downstream.sh`, `tools/compare_outputs.py` | One-command rebuild and comparison (replication level R2) |
| `tools/redatam_counts.py`, `tools/redatam_households.py` | Readers for INE's REDATAM census bases: persons and electricity; household assets (level R3) |
| `tools/build_anomaly_notebook.py`, `tools/anomaly_notebook_narrative.py` | The space-time and anomaly notebook (writes `bolivia343_anomalies.csv`) |
| `tools/build_validation_notebook.py`, `tools/validation_notebook_narrative.py` | The validation notebook |
| `tools/audit_probes/*.js` | The print-only Earth Engine probes: P1–P6 (v2.0 audit) and P7–P12b (v3.0 audit) |
| `tools/requirements-bolivia343.txt` | Pinned Python packages |
| `inputs/ine/` | The INE input tables (census and GDP), their provenance and SHA-256 (`inputs/ine/README.md`). The raw REDATAM archives are not included; their URLs and hashes are |
| `inputs/sdsn_atlas/` | The SDSN *Atlas ODS 2026* tables used as benchmarks, with provenance and SHA-256 |
| `inputs/ee_diagnostics/` | The Earth Engine diagnostic tables D1–D8 of the v3.0 audit, with provenance and SHA-256; the claims register recomputes every audit decision from them |
| `inputs/boundaries/` | The boundary source (SDSN Bolivia 2025), the cleaning script and its QA report, INE's code list, and the zip uploaded to Earth Engine (`inputs/boundaries/README.md`) |
| `publish_to_data2026d.sh` | The script that built this package from the pipeline, including the path rewrites applied to the documents |
| `README.md` (below), `PRIMER.md`, `EXERCISES.md` | The pipeline's own documentation and teaching material: Earth Engine concepts, the script's design, the live verification record (TRY IT runs, cited as EE-11 and EE-12 in `CLAIMS.md`) |

