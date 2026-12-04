#!/usr/bin/env bash
# Rebuilds every file of the Bolivia 343 DMSP-like panel (version 1.0) that lies DOWNSTREAM of Earth
# Engine, in a fresh directory, and compares each one with the shipped file. Nothing in the source tree
# is modified.
#
#   tools/replicate_downstream.sh WORKDIR
#
# Run it from either layout; the script finds its inputs itself:
#   - the build pipeline   gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/      (data in dmsp-like-via-bolivia343-boundaries/)
#   - the data package     data2026e-bolivia343-nlt-chiovelli2026/code/            (data in ../data/, notebooks in ../docs/)
#
# Inputs it takes as given (the Earth Engine deliverables; REPLICATION.md re-creates them at its Earth
# Engine level):
#   - ntl_popw_bolivia343_dmsplike_annual_panel.csv, this panel's export;
#   - pop_bolivia343_wpr2025a_2015_2024.csv and ntl_popw_bolivia343_annual_boundaries.geojson, copied
#     unchanged from the VIIRS-like panel (the same weight and the same units);
#   - the Earth Engine tables in inputs/ee_diagnostics/: H, N, F and V, the GAIA copy, and the RAW print of
#     the max-DN probe (its table is rebuilt here);
#   - the yardstick inputs/yardsticks/viirs_like_v31_ntl.csv;
# plus the committed INE tables in inputs/ine/{gdp,census}/ and the SDSN Atlas in inputs/sdsn_atlas/.
#
# Steps: (1) INE and SDSN benchmarks  (2) the max-DN probe table  (3) light diagnostics  (4) PT1, the
#        strict threshold  (5) PT4, PT5 and VT-F  (6) PT2 and PT3, the switch and 2009-2010
#        (7) anomaly notebook  (8) Stata panel  (9) Python cross-check  (10) validation notebook
#        (11) claims register, when present  (12) comparison with the shipped files.
# Step 8 needs Stata 16+; without it the shipped .dta, CSV twin and variable dictionary are copied in and
# the step is reported as SKIPPED (steps 9-11 then check the shipped files instead of rebuilt ones).
# The Stata batch log (WORKDIR/build_bolivia343_dmsplike_panel_dta.log) prints the licence serial
# number: it stays in WORKDIR; never copy it into the pipeline or a package.
#
# Environment variables: PYTHON (default python3), JUPYTER (default jupyter), STATA (a Stata batch
# binary; default: auto-detect stata-se / stata-mp / stata on PATH or in /Applications/Stata;
# STATA=none skips the Stata step even when Stata is installed).
# Expected runtime: about 2 minutes (1 min 54 s measured on the build machine, 2026-12-03, with Stata).
# Versions used for the shipped files: REPLICATION.md, and tools/requirements-bolivia343-dmsplike.txt.
set -euo pipefail

[ $# -eq 1 ] || { echo "usage: $0 WORKDIR" >&2; exit 2; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"
if   [ -d "$HERE/dmsp-like-via-bolivia343-boundaries" ]; then
  LAYOUT=pipeline; SHIP="$HERE/dmsp-like-via-bolivia343-boundaries"; NBSHIP="$HERE"
elif [ -d "$HERE/../data" ]; then
  LAYOUT=package;  SHIP="$(cd "$HERE/../data" && pwd)";            NBSHIP="$(cd "$HERE/../docs" && pwd)"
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

# --- assemble the pipeline layout in WORKDIR ----------------------------------------------------------
D="$W/dmsp-like-via-bolivia343-boundaries"
mkdir -p "$D" "$W/tools" "$W/inputs" "$W/docs" "$W/publish"
for f in build_bolivia343_benchmarks.py build_bolivia343_dmsplike_panel_dta.do \
         build_bolivia343_dmsplike_panel_dta_notes.do check_bolivia343_dmsplike_panel_dta.py; do
  cp "$HERE/$f" "$W/$f"; done
# The Earth Engine scripts are not run here. They are copied so that the claims register can check their
# code fingerprints (the fork script, and tools/ee_diagnostics_bolivia343_dmsplike.js for AUD-05).
cp "$HERE/ntl-popweighted-bolivia-adm3-dmsp-like.js" "$W/ntl-popweighted-bolivia-adm3-dmsp-like.js"
cp "$HERE"/tools/*.py "$HERE"/tools/*.js "$HERE"/tools/requirements-bolivia343-dmsplike.txt "$W/tools/"
# The WHOLE inputs/ tree: the builders need ine/, sdsn_atlas/, ee_diagnostics/ and yardsticks/, and the
# register hashes the 62 inputs frozen with the rules (AUD-06), boundaries/ and ine/README.md among them.
# Two things are left out while copying: INE's raw REDATAM archives (inputs/ine/raw/, git-ignored where
# present; not needed), and the probe TABLE, which step 2 rebuilds from the probe's raw print.
PROBE=inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv
mkdir -p "$W/inputs/ine" "$W/inputs/ee_diagnostics"
for e in "$HERE"/inputs/*; do
  case "$(basename "$e")" in ine|ee_diagnostics) ;; *) cp -R "$e" "$W/inputs/" ;; esac
done
for e in "$HERE"/inputs/ine/*; do
  [ "$(basename "$e")" = raw ] || cp -R "$e" "$W/inputs/ine/"
done
for e in "$HERE"/inputs/ee_diagnostics/*; do
  [ "$(basename "$e")" = "$(basename "$PROBE")" ] || cp -R "$e" "$W/inputs/ee_diagnostics/"
done
for f in ntl_popw_bolivia343_dmsplike_annual_panel.csv pop_bolivia343_wpr2025a_2015_2024.csv \
         ntl_popw_bolivia343_annual_boundaries.geojson; do cp "$SHIP/$f" "$D/$f"; done

cd "$W"
log() { printf '\n=== %s\n' "$*"; }
log "1/12 INE and SDSN benchmarks";            "$PY" build_bolivia343_benchmarks.py
log "2/12 the max-DN probe table";             "$PY" tools/build_probe_max55.py
log "3/12 light diagnostics";                  "$PY" tools/build_light_diagnostics.py
log "4/12 PT1, the strict threshold";          "$PY" tools/build_threshold_test_dmsplike.py
log "5/12 PT4, PT5 and VT-F";                  "$PY" tools/build_measurement_tests_dmsplike.py
log "6/12 PT2 and PT3 (switch, 2009-2010)";    "$PY" tools/build_seam_tests_dmsplike.py
log "7/12 anomaly notebook"
"$PY" tools/anomaly_notebook_narrative.py narr_anomaly.json
"$PY" tools/build_anomaly_notebook.py bolivia343_dmsplike_space_time_anomalies.ipynb narr_anomaly.json
"$JUP" nbconvert --to notebook --execute --inplace bolivia343_dmsplike_space_time_anomalies.ipynb
STATA_STATUS=rebuilt
if [ -n "${STATA:-}" ]; then
  log "8/12 Stata panel ($STATA)"
  "$STATA" -b do build_bolivia343_dmsplike_panel_dta.do
  if grep -q '^r([0-9]*);' build_bolivia343_dmsplike_panel_dta.log; then
    echo "Stata stopped with an error: see $W/build_bolivia343_dmsplike_panel_dta.log" >&2; exit 1; fi
else
  log "8/12 Stata panel: SKIPPED (no Stata found, or STATA=none). The shipped .dta is checked instead of a rebuilt one."
  cp "$SHIP/ntl_popw_bolivia343_dmsplike_annual_panel.dta" "$SHIP/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv" \
     "$SHIP/ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv" "$D/"
  STATA_STATUS=skipped
fi
log "9/12 Python cross-check";                 "$PY" check_bolivia343_dmsplike_panel_dta.py
log "10/12 validation notebook"
"$PY" tools/validation_notebook_narrative.py narr_validation.json
"$PY" tools/build_validation_notebook.py bolivia343_dmsplike_validation.ipynb narr_validation.json
"$JUP" nbconvert --to notebook --execute --inplace bolivia343_dmsplike_validation.ipynb

# --- 11. the claims register reads the documents too: lay them out as in the pipeline ------------------
# The register looks for everything next to itself: AUDIT.md, README.md, PRIMER.md and EXERCISES.md in
# WORKDIR, the data documents in the data folder, docs/chiovelli2026.md, and the package landing page in
# publish/data2026e_README.md. It runs to the end even when a claim FAILs: its result is reported after
# the file comparison, and a FAIL makes the replication fail without hiding the comparison.
CLAIMS_STATUS=skipped; CLAIMS_RC=0
if [ -f "$HERE/verify_bolivia343_dmsplike_claims.py" ]; then
  cp "$HERE/verify_bolivia343_dmsplike_claims.py" "$W/"
  if [ "$LAYOUT" = pipeline ]; then
    cp "$SHIP"/*.md "$D/" 2>/dev/null || true; cp "$SHIP"/*.bib "$D/" 2>/dev/null || true
    for f in "$HERE"/*.md; do cp "$f" "$W/"; done
    cp "$HERE"/docs/* "$W/docs/"
    cp "$HERE"/publish/*.md "$W/publish/"
  else
    # The package: the data documents and the landing page README.md sit at its root, AUDIT.md in docs/,
    # the primer and exercises in code/.
    for f in METHODS.md DATA_GUIDE.md QUALITY.md REPLICATION.md DECISIONS.md CLAIMS.md CHANGELOG.md references.bib; do
      if [ -f "$HERE/../$f" ]; then cp "$HERE/../$f" "$D/"; fi; done
    for f in AGENTS.md; do if [ -f "$HERE/../$f" ]; then cp "$HERE/../$f" "$W/"; fi; done
    for f in PRIMER.md EXERCISES.md; do if [ -f "$HERE/$f" ]; then cp "$HERE/$f" "$W/"; fi; done
    if [ -f "$HERE/../docs/AUDIT.md" ]; then cp "$HERE/../docs/AUDIT.md" "$W/AUDIT.md"; fi
    if [ -f "$HERE/../docs/chiovelli2026.md" ]; then cp "$HERE/../docs/chiovelli2026.md" "$W/docs/"; fi
    if [ -f "$HERE/../README.md" ]; then cp "$HERE/../README.md" "$W/publish/data2026e_README.md"; fi
    # code/README.md = what code/ holds, then the pipeline's README; keep the pipeline's part.
    "$PY" - "$HERE/README.md" "$W/README.md" <<'EOF'
import sys
t = open(sys.argv[1], encoding='utf-8').read()
key = "# The build pipeline's README, as in the gee repository\n\n"
open(sys.argv[2], 'w', encoding='utf-8').write(t.split(key, 1)[1] if key in t else t)
EOF
  fi
  log "11/12 claims register"
  # The Stata step rewrote the .dta and the codebook with this run's timestamp: tell the register (REP-01).
  REBUILT_STATA=0; [ -n "$STATA" ] && REBUILT_STATA=1
  BOLIVIA343_REBUILT_STATA="$REBUILT_STATA" "$PY" verify_bolivia343_dmsplike_claims.py --data "$D" --markdown "$W/CLAIMS.md" > "$W/claims.out" 2>&1 || CLAIMS_RC=$?
  grep -E '^(CLAIMS|FAILED):' "$W/claims.out" || tail -5 "$W/claims.out"
  CLAIMS_STATUS=run
else
  log "11/12 claims register: SKIPPED (verify_bolivia343_dmsplike_claims.py is not in $HERE)"
fi

# --- 12. comparison ------------------------------------------------------------------------------------
log "12/12 comparison with the shipped files ($SHIP)"
FAIL=0
COMPARE=(bolivia343_census_benchmarks.csv bolivia343_population_annual_census.csv bolivia_dept_gdp_ine.csv
         bolivia343_census_assets.csv bolivia343_sdsn_atlas_benchmarks.csv bolivia343_dmsplike_light_diagnostics.csv
         bolivia343_dmsplike_threshold_test.json bolivia343_dmsplike_measurement_tests.json
         bolivia343_dmsplike_seam_tests.json bolivia343_dmsplike_anomalies.csv)
if [ "$STATA_STATUS" = rebuilt ]; then
  COMPARE+=(ntl_popw_bolivia343_dmsplike_annual_panel_full.csv ntl_popw_bolivia343_dmsplike_annual_panel.dta
            ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv)
fi
for f in "${COMPARE[@]}"; do
  "$PY" tools/compare_outputs.py "$SHIP/$f" "$D/$f" || FAIL=1
done
"$PY" tools/compare_outputs.py "$HERE/$PROBE" "$W/$PROBE" || FAIL=1
# A pass of PT2 or PT3 would have written extra columns; v1.0 ships none, and a rebuild must not either.
for f in bolivia343_dmsplike_seam_bridge.csv; do
  if [ -e "$D/$f" ] || [ -e "$SHIP/$f" ]; then
    if [ -e "$D/$f" ] && [ -e "$SHIP/$f" ]; then "$PY" tools/compare_outputs.py "$SHIP/$f" "$D/$f" || FAIL=1
    else echo "DIFFERENT (presence)    $f: exists in only one of the two folders"; FAIL=1; fi
  fi
done
# The notebooks: the markdown cells and every code cell's printed output (stdout and text results) must
# match. A cell's stdout is compared as ONE string: the kernel may deliver the same text in one chunk or in
# several (measured: "...pixels." + "\n" in one run, "...pixels.\n" in another). stderr is left out: its
# warnings name per-run kernel temp files. Figures are counted, not compared.
for nb in bolivia343_dmsplike_space_time_anomalies.ipynb bolivia343_dmsplike_validation.ipynb; do
  "$PY" - "$NBSHIP/$nb" "$W/$nb" <<'EOF' || FAIL=1
import json, sys
def view(p):
    nb = json.load(open(p, encoding='utf-8'))
    md, out, figs, errs = [], [], 0, 0
    for i, c in enumerate(nb['cells']):
        src = ''.join(c['source'])
        if c['cell_type'] == 'markdown':
            md.append(src)
            continue
        stdout, results = '', []
        for o in c.get('outputs', []):
            t = o.get('output_type')
            if t == 'stream' and o.get('name') == 'stdout':
                stdout += ''.join(o['text'])
            elif t in ('execute_result', 'display_data'):
                d = o.get('data', {})
                if 'image/png' in d:
                    figs += 1
                elif 'text/plain' in d:
                    results.append(''.join(d['text/plain']))
            elif t == 'error':
                errs += 1
        out.append((src, (stdout, results)))
    return md, out, figs, errs
a, b = view(sys.argv[1]), view(sys.argv[2])
name = sys.argv[1].rsplit('/', 1)[-1]
if b[3]:
    print(f'DIFFERENT (errors)      {name}: the rebuilt notebook has {b[3]} error output(s)'); sys.exit(1)
if a[0] != b[0]:
    k = next(i for i, (x, y) in enumerate(zip(a[0], b[0] + [None] * len(a[0]))) if x != y)
    print(f'DIFFERENT (markdown)    {name}: markdown cell {k} differs'); sys.exit(1)
if [s for s, _ in a[1]] != [s for s, _ in b[1]]:
    print(f'DIFFERENT (code)        {name}: the code cells differ'); sys.exit(1)
bad = [i for i, ((_, x), (_, y)) in enumerate(zip(a[1], b[1])) if x != y]
if bad:
    print(f'DIFFERENT (outputs)     {name}: printed output differs in code cell(s) {bad[:10]}'); sys.exit(1)
print(f'EQUAL (outputs)         {name}  ({len(a[0])} markdown cells, {len(a[1])} code cells, '
      f'{a[2]} figures shipped / {b[2]} rebuilt, figures not compared)')
EOF
done
echo
if [ "$STATA_STATUS" = rebuilt ]; then
  echo "Stata step: rebuilt. The codebook log and PDF carry run dates and are not compared."
else
  echo "Stata step: SKIPPED. The .dta, its CSV twin and the variable dictionary were NOT rebuilt or compared;"
  echo "steps 9-11 used the shipped files instead."
fi
if [ "$CLAIMS_STATUS" = run ]; then
  echo "Claims register: run on the rebuilt files (output: $W/CLAIMS.md; console: $W/claims.out)."
  grep -E '^(CLAIMS|FAILED):' "$W/claims.out" || true
else
  echo "Claims register: SKIPPED (not present)."
fi
echo "The notebooks' HTML exports are not rebuilt; they are nbconvert renderings of the notebooks compared above."
if [ $FAIL -eq 0 ]; then echo "REPLICATION: every compared file matches."; else echo "REPLICATION: differences above." >&2; fi
if [ "$CLAIMS_RC" -ne 0 ]; then echo "CLAIMS REGISTER: FAILs above (exit $CLAIMS_RC)." >&2; fi
[ $FAIL -eq 0 ] && [ "$CLAIMS_RC" -eq 0 ] || exit 1
