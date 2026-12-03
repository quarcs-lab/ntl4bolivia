#!/usr/bin/env bash
# Publishes the Bolivia 343 DMSP-like distribution package from this build pipeline into the data repository
#   quarcs-lab/data2026e-bolivia343-nlt-chiovelli2026   (default: ~/Documents/GitHub/data2026e-bolivia343-nlt-chiovelli2026)
#
# What it does, in order (version 1.0):
#   1. Pre-flight. The target must be an existing git clone: this script never creates the repository,
#      commits or pushes. The claims register must exist and report 0 FAIL, and the committed CLAIMS.md
#      must equal a fresh one. Then EVERY source in the manifest must exist BEFORE anything in the package
#      is removed.
#   2. Writes dmsp-like-via-bolivia343-boundaries/SHA256SUMS (the pipeline's data folder).
#   3. Rebuilds the package from a FIXED manifest: root documentation, data/, docs/ (the audit, both
#      notebooks as .ipynb and .html, the copy of the source paper) and code/ (build code, tools, input
#      tables). Every managed path is removed first so a file dropped from the manifest cannot linger; any
#      file in the package that this script does not manage stops the run instead of being deleted.
#   4. Rewrites the pipeline-relative paths of the copied documentation to the package layout. The .ipynb
#      files stay byte copies (tools/replicate_downstream.sh compares them with rebuilt ones); only the
#      links of their HTML renderings are rewritten.
#   5. Guards: no Stata batch log (it prints the licence serial number), and no local path of a synced
#      Google Drive in any shipped text file.
#   6. Verifies the BUILT package in its own layout: the claims register (code/, reading ../data/,
#      ../docs/AUDIT.md and the landing page README.md) must report 0 FAIL there too, and the .dta
#      cross-check must pass. A layout mistake (a frozen input altered on copy, a file left out) stops here.
#   7. Writes the package's SHA256SUMS and verifies both checksum files.
# It does NOT create the repository, commit or push.
#
# Usage (from exports/ntl-popweighted-bolivia-adm3-dmsp-like/):   ./publish_to_data2026e.sh [target-dir]
# Environment: PYTHON (default ~/miniforge3/bin/python, else python3).
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DATA="$SRC/dmsp-like-via-bolivia343-boundaries"
DST="${1:-$HOME/Documents/GitHub/data2026e-bolivia343-nlt-chiovelli2026}"
PY="${PYTHON:-$HOME/miniforge3/bin/python}"; [ -x "$PY" ] || PY=python3
[ -d "$DST" ]      || { echo "no clone at $DST: create the repository and clone it first (this script never creates it)" >&2; exit 1; }
[ -d "$DST/.git" ] || { echo "not a git repository: $DST" >&2; exit 1; }
cd "$SRC"

# --- 1. pre-flight ------------------------------------------------------------------------------------
REGISTER=verify_bolivia343_dmsplike_claims.py
[ -f "$REGISTER" ]       || { echo "the claims register $REGISTER is missing: publish only a verified package" >&2; exit 1; }
[ -f "$DATA/CLAIMS.md" ] || { echo "$DATA/CLAIMS.md is missing: run  $PY $REGISTER --markdown $DATA/CLAIMS.md" >&2; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
"$PY" "$REGISTER" --markdown "$TMP/CLAIMS.md" > "$TMP/claims.out" 2>&1 \
  || { tail -5 "$TMP/claims.out"; echo "claims register has FAILs (or did not run): fix them before publishing" >&2; exit 1; }
# Belt and braces: a register that exits 0 must not report a FAIL either.
NFAIL="$(grep -Eo '[0-9]+ FAIL' "$TMP/CLAIMS.md" | head -1 | grep -Eo '^[0-9]+' || true)"
[ -z "$NFAIL" ] || [ "$NFAIL" -eq 0 ] || { echo "CLAIMS.md reports $NFAIL FAIL: fix them before publishing" >&2; exit 1; }
cmp -s "$TMP/CLAIMS.md" "$DATA/CLAIMS.md" \
  || { echo "CLAIMS.md is stale: run  $PY $REGISTER --markdown $DATA/CLAIMS.md" >&2; exit 1; }
grep '^CLAIMS:' "$TMP/claims.out" || true

# --- the manifest -------------------------------------------------------------------------------------
ROOT_DOCS=(METHODS.md DATA_GUIDE.md QUALITY.md REPLICATION.md DECISIONS.md CLAIMS.md CHANGELOG.md references.bib)
DATA_FILES=(
  ntl_popw_bolivia343_dmsplike_annual_panel.dta
  ntl_popw_bolivia343_dmsplike_annual_panel_full.csv
  ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv
  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf
  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.log
  ntl_popw_bolivia343_dmsplike_annual_panel.csv
  pop_bolivia343_wpr2025a_2015_2024.csv
  bolivia343_population_annual_census.csv
  bolivia343_census_benchmarks.csv
  bolivia_dept_gdp_ine.csv
  bolivia343_census_assets.csv
  bolivia343_sdsn_atlas_benchmarks.csv
  bolivia343_dmsplike_anomalies.csv
  bolivia343_dmsplike_light_diagnostics.csv
  bolivia343_dmsplike_threshold_test.json
  bolivia343_dmsplike_measurement_tests.json
  bolivia343_dmsplike_seam_tests.json
  ntl_popw_bolivia343_annual_boundaries.geojson
)
CODE_FILES=(ntl-popweighted-bolivia-adm3-dmsp-like.js build_bolivia343_benchmarks.py
            build_bolivia343_dmsplike_panel_dta.do build_bolivia343_dmsplike_panel_dta_notes.do
            check_bolivia343_dmsplike_panel_dta.py "$REGISTER")
DOC_FILES=(AUDIT.md
           bolivia343_dmsplike_validation.ipynb bolivia343_dmsplike_validation.html
           bolivia343_dmsplike_space_time_anomalies.ipynb bolivia343_dmsplike_space_time_anomalies.html
           docs/chiovelli2026.md)
PUB_FILES=(publish/data2026e_README.md publish/LICENSE publish/CITATION.cff publish/package_CLAUDE.md publish/code_README.md)
OTHER_FILES=(AGENTS.md README.md PRIMER.md EXERCISES.md tools/replicate_downstream.sh
             tools/requirements-bolivia343-dmsplike.txt tools/compare_outputs.py
             inputs/README.md inputs/ine/README.md)
INPUT_DIRS=(inputs/ine/gdp inputs/ine/census inputs/boundaries inputs/sdsn_atlas inputs/ee_diagnostics inputs/yardsticks)
MANAGED_TOP=(README.md LICENSE CITATION.cff CLAUDE.md AGENTS.md SHA256SUMS "${ROOT_DOCS[@]}" data docs code)

# Every source must exist BEFORE anything in the package is removed.
MISSING=()
for f in "${ROOT_DOCS[@]}" "${DATA_FILES[@]}"; do [ -f "$DATA/$f" ] || MISSING+=("$DATA/$f"); done
for f in "${CODE_FILES[@]}" "${DOC_FILES[@]}" "${PUB_FILES[@]}" "${OTHER_FILES[@]}"; do [ -f "$f" ] || MISSING+=("$f"); done
for d in "${INPUT_DIRS[@]}"; do [ -d "$d" ] || MISSING+=("$d/"); done
if [ ${#MISSING[@]} -gt 0 ]; then
  echo "manifest sources missing; the package was NOT touched:" >&2; printf '  %s\n' "${MISSING[@]}" >&2; exit 1; fi
# Version 1.0 ships no bridge and no 2009 fix (AUDIT.md §3). A test that passed after a rebuild would have
# written extra columns that this manifest does not carry: stop rather than publish without them.
for f in bolivia343_dmsplike_seam_bridge.csv; do
  [ ! -e "$DATA/$f" ] || { echo "$DATA/$f exists but is not in the manifest: add it before publishing" >&2; exit 1; }; done

# Refuse to touch anything this script does not manage (checked before ANY file is written).
UNMANAGED=$(cd "$DST" && for f in * .[!.]*; do [ -e "$f" ] || continue; [ "$f" = .git ] && continue
              skip=0; for m in "${MANAGED_TOP[@]}"; do [ "$f" = "$m" ] && skip=1; done; [ $skip -eq 0 ] && echo "$f"; done || true)
if [ -n "$UNMANAGED" ]; then echo "unmanaged files in $DST (move them, or add them to the manifest):" >&2; echo "$UNMANAGED" >&2; exit 1; fi

# --- 2. the pipeline's checksum file (files git would track in the data folder) -----------------------
( cd "$DATA" && git ls-files -co --exclude-standard . | grep -v '^SHA256SUMS$' | LC_ALL=C sort \
    | while read -r f; do shasum -a 256 "$f"; done > SHA256SUMS )

# --- 3. the package -----------------------------------------------------------------------------------
for m in "${MANAGED_TOP[@]}"; do rm -rf "${DST:?}/$m"; done
mkdir -p "$DST/data" "$DST/docs" "$DST/code/tools" "$DST/code/inputs/ine"

cp publish/data2026e_README.md "$DST/README.md"
cp publish/LICENSE              "$DST/LICENSE"
cp publish/CITATION.cff         "$DST/CITATION.cff"
cp publish/package_CLAUDE.md    "$DST/CLAUDE.md"
cp AGENTS.md                    "$DST/AGENTS.md"
for f in "${ROOT_DOCS[@]}";  do cp "$DATA/$f" "$DST/$f"; done
for f in "${DATA_FILES[@]}"; do cp "$DATA/$f" "$DST/data/$f"; done
for f in "${DOC_FILES[@]}";  do cp "$f" "$DST/docs/$(basename "$f")"; done

for f in "${CODE_FILES[@]}" publish_to_data2026e.sh PRIMER.md EXERCISES.md; do cp "$f" "$DST/code/$f"; done
# code/README.md = what code/ holds (publish/code_README.md), then the pipeline's own README unchanged.
{ cat publish/code_README.md; printf '\n---\n\n# The build pipeline'"'"'s README, as in the gee repository\n\n'; cat README.md; } > "$DST/code/README.md"
cp tools/*.py tools/*.js tools/replicate_downstream.sh tools/requirements-bolivia343-dmsplike.txt "$DST/code/tools/"
cp inputs/README.md     "$DST/code/inputs/README.md"
cp inputs/ine/README.md "$DST/code/inputs/ine/README.md"
cp -R inputs/ine/gdp inputs/ine/census "$DST/code/inputs/ine/"
cp -R inputs/boundaries inputs/sdsn_atlas inputs/ee_diagnostics inputs/yardsticks "$DST/code/inputs/"
find "$DST/code" -name '__pycache__' -type d -prune -exec rm -rf {} +
find "$DST/code" -name '.DS_Store' -type f -delete
chmod +x "$DST/code/tools/replicate_downstream.sh" "$DST/code/publish_to_data2026e.sh"
# code/inputs/ is copied BYTE FOR BYTE, READMEs included: 62 of its files were hashed when the rules were
# frozen (AUDIT.md §1.8), and the claims register re-checks that hash (AUD-06) in the package too. Their
# pipeline paths (`../AUDIT.md`, `../../AUDIT.md`) are explained in code/README.md instead of rewritten.

# --- 4. rewrite pipeline-relative paths to the package layout -----------------------------------------
for f in "${ROOT_DOCS[@]}"; do
  [ "$f" = references.bib ] && continue
  sed -i '' \
    -e 's#](\.\./AUDIT\.md)#](docs/AUDIT.md)#g'            -e 's#`\.\./AUDIT\.md`#`docs/AUDIT.md`#g' \
    -e 's#](\.\./AGENTS\.md)#](AGENTS.md)#g'               -e 's#`\.\./AGENTS\.md`#`AGENTS.md`#g' \
    -e 's#](\.\./\(bolivia343_dmsplike_[a-z_]*\.ipynb\))#](docs/\1)#g' -e 's#](\.\./\(bolivia343_dmsplike_[a-z_]*\.html\))#](docs/\1)#g' \
    -e 's#`\.\./\(bolivia343_dmsplike_[a-z_]*\.ipynb\)`#`docs/\1`#g' -e 's#`\.\./\(bolivia343_dmsplike_[a-z_]*\.html\)`#`docs/\1`#g' \
    -e 's#`\(bolivia343_dmsplike_validation\.ipynb\)`#`docs/\1`#g' -e 's#`\(bolivia343_dmsplike_validation\.html\)`#`docs/\1`#g' \
    -e 's#`\(bolivia343_dmsplike_space_time_anomalies\.ipynb\)`#`docs/\1`#g' \
    -e 's#`\(bolivia343_dmsplike_space_time_anomalies\.html\)`#`docs/\1`#g' \
    -e 's#](\.\./docs/chiovelli2026\.md)#](docs/chiovelli2026.md)#g' -e 's#`\.\./docs/chiovelli2026\.md`#`docs/chiovelli2026.md`#g' \
    -e 's#](\.\./#](code/#g' \
    -e 's#`\.\./#`code/#g' \
    "$DST/$f"
done
# The notebook HTMLs sit in docs/: point their few relative links at the package's files.
for h in "$DST/docs/bolivia343_dmsplike_validation.html" "$DST/docs/bolivia343_dmsplike_space_time_anomalies.html"; do
  sed -i '' \
    -e 's#href="dmsp-like-via-bolivia343-boundaries/\([A-Z_]*\.md\)"#href="../\1"#g' \
    -e 's#href="docs/chiovelli2026\.md"#href="chiovelli2026.md"#g' \
    -e 's#href="ntl-popweighted-bolivia-adm3-dmsp-like\.js"#href="../code/ntl-popweighted-bolivia-adm3-dmsp-like.js"#g' "$h"
done
# docs/AUDIT.md keeps the pipeline's paths; say how they map.
"$PY" - "$DST/docs/AUDIT.md" <<'EOF'
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
note = ("> **In the data package**, the paths in this audit are those of the build pipeline. Scripts, `tools/` and\n"
        "> `inputs/` are in `../code/`; `dmsp-like-via-bolivia343-boundaries/` is the package root for the\n"
        "> documents and `../data/` for the data files; the notebooks are in this folder.\n\n")
i = s.index('\n') + 1
open(p, 'w', encoding='utf-8').write(s[:i] + '\n' + note + s[i:].lstrip('\n'))
EOF

# --- 5. guards -------------------------------------------------------------------------------------------
LOGS="$(cd "$DST" && find . -path ./.git -prune -o -type f -name 'build_*.log' -print)"
[ -z "$LOGS" ] || { echo "a Stata batch log was copied into the package (it prints the licence serial): $LOGS" >&2; exit 1; }
# The patterns are split with adjacent quotes so that this script, which ships in code/, does not match itself.
PERSONAL="$(grep -rIl --exclude-dir=.git -e 'Google''Drive-' -e 'Cloud''Storage/' -e '@g''mail\.com' "$DST" || true)"
[ -z "$PERSONAL" ] || { echo "a personal path or address is in the package; remove it at the source:" >&2; echo "$PERSONAL" >&2; exit 1; }

# --- 6. verify the built package in its own layout -------------------------------------------------------
( cd "$DST" && "$PY" code/"$REGISTER" --markdown "$TMP/CLAIMS_package.md" > "$TMP/claims_package.out" 2>&1 ) \
  || { grep -E '^(CLAIMS|FAILED):' "$TMP/claims_package.out" || tail -5 "$TMP/claims_package.out"
       echo "the claims register FAILs in the package layout (it passed in the pipeline): fix the layout" >&2; exit 1; }
echo "package layout: $(grep '^CLAIMS:' "$TMP/claims_package.out")"
( cd "$DST" && "$PY" code/check_bolivia343_dmsplike_panel_dta.py > "$TMP/check_package.out" 2>&1 ) \
  || { tail -5 "$TMP/check_package.out"; echo "the .dta cross-check fails in the package layout" >&2; exit 1; }
echo "package layout: $(tail -1 "$TMP/check_package.out")"
# Running them leaves nothing behind (both write only to $TMP); make sure of it before hashing.
find "$DST/code" -name '__pycache__' -type d -prune -exec rm -rf {} +

# --- 7. the package's checksum file, then verify both ---------------------------------------------------
( cd "$DST" && find . -path ./.git -prune -o -type f ! -name SHA256SUMS -print | sed 's#^\./##' | LC_ALL=C sort \
    | while read -r f; do shasum -a 256 "$f"; done > SHA256SUMS )
( cd "$DATA" && shasum -a 256 -c --quiet SHA256SUMS ) && echo "pipeline SHA256SUMS verified"
( cd "$DST"  && shasum -a 256 -c --quiet SHA256SUMS ) && echo "package SHA256SUMS verified"
echo "published to $DST: $(cd "$DST" && find . -path ./.git -prune -o -type f -print | wc -l | tr -d ' ') files"
( cd "$DST" && git status --short | head -40 )
