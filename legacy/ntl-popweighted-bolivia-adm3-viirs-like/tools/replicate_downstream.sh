#!/usr/bin/env bash
# Rebuilds every file of the Bolivia 343 panel that lies DOWNSTREAM of Earth Engine, in a fresh
# directory, and compares each one with the shipped file. Nothing in the source tree is modified.
#
#   tools/replicate_downstream.sh WORKDIR
#
# Run it from either layout; the script finds its inputs itself:
#   - the build pipeline   gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/        (data in viirs-like-via-bolivia343-boundaries/)
#   - the data package     data2026d-bolivia343-nlt-cheng2026/code/          (data in ../data/)
#
# Inputs it takes as given (the Earth Engine deliverables; REPLICATION.md, level R5, re-creates them):
#   ntl_popw_bolivia343_annual_panel.csv, pop_bolivia343_wpr2025a_2015_2024.csv,
#   ntl_popw_bolivia343_annual_boundaries.geojson, and the Earth Engine diagnostic tables in
#   inputs/ee_diagnostics/ (v3.0)
# plus the committed INE tables in inputs/ine/{gdp,census}/ and the SDSN Atlas in inputs/sdsn_atlas/.
#
# Steps: (1) INE and SDSN benchmarks  (2) light diagnostics  (3) anomaly notebook  (4) Stata panel
#        (5) Python cross-check  (6) seam-bridge tests  (7) validation notebook  (8) claims register
#        (9) comparison with the shipped files.
# Step 4 needs Stata 16+; without it the shipped .dta and CSV twin are copied in and the step is
# reported as SKIPPED (steps 5-8 then check the shipped files instead of rebuilt ones).
#
# Environment variables: PYTHON (default python3), JUPYTER (default jupyter), STATA (a Stata batch
# binary; default: auto-detect stata-se / stata-mp / stata on PATH or in /Applications/Stata;
# STATA=none skips the Stata step even when Stata is installed).
# Expected runtime: 3-6 minutes, most of it the anomaly notebook. Versions used for the shipped
# files: REPLICATION.md, section 3.
set -euo pipefail

[ $# -eq 1 ] || { echo "usage: $0 WORKDIR" >&2; exit 2; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"
if   [ -d "$HERE/viirs-like-via-bolivia343-boundaries" ]; then SHIP="$HERE/viirs-like-via-bolivia343-boundaries"
elif [ -d "$HERE/../data" ];                                then SHIP="$(cd "$HERE/../data" && pwd)"
else echo "cannot find the data folder next to $HERE" >&2; exit 2; fi

W="$1"
if [ -e "$W" ] && [ -n "$(ls -A "$W" 2>/dev/null)" ]; then echo "WORKDIR must be new or empty: $W" >&2; exit 2; fi
mkdir -p "$W"; W="$(cd "$W" && pwd)"
PY="${PYTHON:-python3}"; JUP="${JUPYTER:-jupyter}"
if [ "${STATA:-}" = none ]; then
  STATA=""
elif [ -z "${STATA:-}" ]; then
  for c in stata-se stata-mp stata /Applications/Stata/StataSE.app/Contents/MacOS/stata-se \
           /Applications/Stata/StataMP.app/Contents/MacOS/stata-mp; do
    if command -v "$c" >/dev/null 2>&1; then STATA="$(command -v "$c")"; break; fi
  done
fi

D="$W/viirs-like-via-bolivia343-boundaries"
mkdir -p "$D" "$W/tools" "$W/inputs/ine"
for f in build_bolivia343_benchmarks.py build_bolivia343_panel_dta.do check_bolivia343_panel_dta.py \
         verify_bolivia343_claims.py; do cp "$HERE/$f" "$W/$f"; done
# The Earth Engine script is not run here; it is copied so that the register can check its code
# fingerprint (claim EE-21), as it does in the pipeline.
cp "$HERE/ntl-popweighted-bolivia-adm3-viirs-like.js" "$W/ntl-popweighted-bolivia-adm3-viirs-like.js"
cp "$HERE"/tools/*.py "$W/tools/"
cp -R "$HERE/inputs/ine/gdp" "$HERE/inputs/ine/census" "$W/inputs/ine/"
cp -R "$HERE/inputs/sdsn_atlas" "$HERE/inputs/ee_diagnostics" "$W/inputs/"
for f in ntl_popw_bolivia343_annual_panel.csv pop_bolivia343_wpr2025a_2015_2024.csv \
         ntl_popw_bolivia343_annual_boundaries.geojson; do cp "$SHIP/$f" "$D/$f"; done

cd "$W"
log() { printf '\n=== %s\n' "$*"; }
log "1/9 INE and SDSN benchmarks"; "$PY" build_bolivia343_benchmarks.py
log "2/9 light diagnostics";   "$PY" tools/build_light_diagnostics.py
log "3/9 anomaly notebook"
"$PY" tools/anomaly_notebook_narrative.py narr_anomaly.json
"$PY" tools/build_anomaly_notebook.py bolivia343_space_time_anomalies.ipynb narr_anomaly.json
"$JUP" nbconvert --to notebook --execute --inplace bolivia343_space_time_anomalies.ipynb
STATA_STATUS=rebuilt
if [ -n "${STATA:-}" ]; then
  log "4/9 Stata panel ($STATA)"
  "$STATA" -b do build_bolivia343_panel_dta.do
  if grep -q '^r([0-9]*);' build_bolivia343_panel_dta.log; then
    echo "Stata stopped with an error: see $W/build_bolivia343_panel_dta.log" >&2; exit 1; fi
else
  log "4/9 Stata panel: SKIPPED (no Stata found, or STATA=none). The shipped .dta is checked instead of a rebuilt one."
  cp "$SHIP/ntl_popw_bolivia343_annual_panel.dta" "$SHIP/ntl_popw_bolivia343_annual_panel_full.csv" \
     "$SHIP/ntl_popw_bolivia343_annual_panel_variables.csv" "$D/"
  STATA_STATUS=skipped
fi
log "5/9 Python cross-check";  "$PY" check_bolivia343_panel_dta.py
log "6/9 seam-bridge tests";   "$PY" tools/build_seam_bridge.py
log "7/9 validation notebook"
"$PY" tools/validation_notebook_narrative.py narr_validation.json
"$PY" tools/build_validation_notebook.py bolivia343_validation.ipynb narr_validation.json
"$JUP" nbconvert --to notebook --execute --inplace bolivia343_validation.ipynb
# The archived versions the claims register reads: the package's archive/, else git (gee repository).
ARCHARGS=()
if [ -d "$HERE/../archive/v1.0" ] && [ -d "$HERE/../archive/v2.1" ]; then                   # the data package
  ARCHARGS=(--v1 "$HERE/../archive/v1.0/ntl_popw_bolivia343_annual_panel_v1.0.csv" --v21 "$HERE/../archive/v2.1")
elif git -C "$HERE" rev-parse >/dev/null 2>&1; then                                       # the gee repository
  # The OLD folder name on purpose: commits 8650ebd and 009576e predate the v3.1.1 rename.
  mkdir -p "$W/archive_v1" "$W/archive_v21"; S=exports/ntl-popweighted-bolivia-adm3/viirs-like-via-bolivia343-boundaries
  if git -C "$HERE" show "8650ebd:$S/ntl_popw_bolivia343_annual_panel.csv" > "$W/archive_v1/ntl_popw_bolivia343_annual_panel_v1.0.csv" 2>/dev/null &&
     git -C "$HERE" show "8650ebd:$S/bolivia343_anomalies.csv" > "$W/archive_v1/bolivia343_anomalies_v1.0.csv" 2>/dev/null; then
    ARCHARGS+=(--v1 "$W/archive_v1/ntl_popw_bolivia343_annual_panel_v1.0.csv"); fi
  ok21=1
  for f in ntl_popw_bolivia343_annual_panel.csv pop_bolivia343_wpr2025a_2015_2024.csv ntl_popw_bolivia343_annual_panel_full.csv \
           bolivia343_anomalies.csv; do
    git -C "$HERE" show "009576e:$S/$f" > "$W/archive_v21/${f%.*}_v2.1.${f##*.}" 2>/dev/null || ok21=0
  done
  [ $ok21 -eq 1 ] && ARCHARGS+=(--v21 "$W/archive_v21")
fi
log "8/9 claims register";     "$PY" verify_bolivia343_claims.py --data "$D" --markdown "$W/CLAIMS.md" ${ARCHARGS[@]+"${ARCHARGS[@]}"}

log "9/9 comparison with the shipped files ($SHIP)"
FAIL=0
COMPARE=(bolivia343_census_benchmarks.csv bolivia343_population_annual_census.csv bolivia_dept_gdp_ine.csv
         bolivia343_census_assets.csv bolivia343_sdsn_atlas_benchmarks.csv bolivia343_light_diagnostics.csv
         bolivia343_anomalies.csv bolivia343_seam_bridge_tests.json)
if [ "$STATA_STATUS" = rebuilt ]; then
  COMPARE+=(ntl_popw_bolivia343_annual_panel_full.csv ntl_popw_bolivia343_annual_panel.dta ntl_popw_bolivia343_annual_panel_variables.csv)
fi
for f in "${COMPARE[@]}"; do
  "$PY" tools/compare_outputs.py "$SHIP/$f" "$D/$f" || FAIL=1
done
echo
if [ "$STATA_STATUS" = rebuilt ]; then
  echo "Stata step: rebuilt. The codebook log/PDF carry run dates and are not compared."
else
  echo "Stata step: SKIPPED. The .dta, its CSV twin and the variable dictionary were NOT rebuilt or compared;"
  echo "steps 5-8 used the shipped .dta and CSV twin instead."
fi
echo "Validation-notebook numbers are checked by the claims register (step 8), not by file comparison."
[ $FAIL -eq 0 ] && echo "REPLICATION: every compared file matches." || { echo "REPLICATION: differences above." >&2; exit 1; }
