#!/usr/bin/env bash
# Publishes the Bolivia 343 distribution package from this build pipeline into the data repository
#   quarcs-lab/data2026d-bolivia343-nlt-cheng2026   (default: ~/Documents/GitHub/data2026d-bolivia343-nlt-cheng2026)
#
# What it does, in order (version 3.1):
#   1. Pre-flight: the claims register must have 0 FAIL, and the committed CLAIMS.md must equal a fresh one.
#      Then EVERY source in the manifest must exist, including the archived files in git, BEFORE anything
#      in the package is removed (v2.1 removed first and checked as it copied, so a missing file left a
#      half-rebuilt package).
#   2. Writes viirs-like-via-bolivia343-boundaries/SHA256SUMS (the pipeline's data folder).
#   3. Rebuilds the package from a FIXED manifest: root documentation, data/, docs/, code/ (build code,
#      INE and SDSN input tables, Earth Engine diagnostic tables), archive/v1.0/ (git commit 8650ebd) and
#      archive/v2.1/ (git commit 009576e). Every managed path is removed first so a file dropped from the
#      manifest cannot linger; any file in the package that this script does not manage stops the run
#      instead of being deleted.
#   4. Rewrites the pipeline-relative paths of the copied documentation to the package layout.
#   5. Writes the package's SHA256SUMS and verifies both checksum files.
# It does NOT commit or push.
#
# Usage (from exports/ntl-popweighted-bolivia-adm3-viirs-like/):   ./publish_to_data2026d.sh [target-dir]
# Environment: PYTHON (default ~/miniforge3/bin/python, else python3).
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DATA="$SRC/viirs-like-via-bolivia343-boundaries"
DST="${1:-$HOME/Documents/GitHub/data2026d-bolivia343-nlt-cheng2026}"
PY="${PYTHON:-$HOME/miniforge3/bin/python}"; [ -x "$PY" ] || PY=python3
[ -d "$DST/.git" ] || { echo "not a git repository: $DST" >&2; exit 1; }
cd "$SRC"

# --- 1. pre-flight ------------------------------------------------------------------------------------
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
"$PY" verify_bolivia343_claims.py --markdown "$TMP/CLAIMS.md" > "$TMP/claims.out" 2>&1 \
  || { tail -5 "$TMP/claims.out"; echo "claims register has FAILs: fix them before publishing" >&2; exit 1; }
cmp -s "$TMP/CLAIMS.md" "$DATA/CLAIMS.md" \
  || { echo "CLAIMS.md is stale: run  $PY verify_bolivia343_claims.py --markdown $DATA/CLAIMS.md" >&2; exit 1; }
grep '^CLAIMS:' "$TMP/claims.out"

# --- 2. the pipeline's checksum file (files git would track in the data folder) -----------------------
( cd "$DATA" && git ls-files -co --exclude-standard . | grep -v '^SHA256SUMS$' | LC_ALL=C sort \
    | while read -r f; do shasum -a 256 "$f"; done > SHA256SUMS )

# --- 3. the package -----------------------------------------------------------------------------------
ROOT_DOCS=(METHODS.md DATA_GUIDE.md QUALITY.md REPLICATION.md DECISIONS.md CLAIMS.md CHANGELOG.md references.bib)
DATA_FILES=(
  ntl_popw_bolivia343_annual_panel.dta
  ntl_popw_bolivia343_annual_panel_full.csv
  ntl_popw_bolivia343_annual_panel_variables.csv
  ntl_popw_bolivia343_annual_panel_codebook.pdf
  ntl_popw_bolivia343_annual_panel_codebook.log
  ntl_popw_bolivia343_annual_panel.csv
  pop_bolivia343_wpr2025a_2015_2024.csv
  bolivia343_population_annual_census.csv
  bolivia343_census_benchmarks.csv
  bolivia_dept_gdp_ine.csv
  bolivia343_anomalies.csv
  bolivia343_light_diagnostics.csv
  bolivia343_census_assets.csv
  bolivia343_sdsn_atlas_benchmarks.csv
  bolivia343_seam_bridge_tests.json
  ntl_popw_bolivia343_annual_boundaries.geojson
  ntl_popw_bolivia343_annual_boundaries.shp
  ntl_popw_bolivia343_annual_boundaries.shx
  ntl_popw_bolivia343_annual_boundaries.dbf
  ntl_popw_bolivia343_annual_boundaries.prj
  ntl_popw_bolivia343_annual_boundaries.cpg
)
CODE_FILES=(ntl-popweighted-bolivia-adm3-viirs-like.js build_bolivia343_benchmarks.py build_bolivia343_panel_dta.do
            check_bolivia343_panel_dta.py verify_bolivia343_claims.py)
MANAGED_TOP=(README.md LICENSE CITATION.cff CLAUDE.md AGENTS.md SHA256SUMS "${ROOT_DOCS[@]}" data docs code archive)
DOC_FILES=(AUDIT.md bolivia343_validation.html bolivia343_space_time_anomalies.html docs/cheng2026_mvnl_essd.md)
PUB_FILES=(publish/data2026d_README.md publish/LICENSE publish/CITATION.cff publish/package_CLAUDE.md publish/code_README.md)
# The OLD folder name on purpose: commits 8650ebd and 009576e predate the v3.1.1 rename.
ARCH=exports/ntl-popweighted-bolivia-adm3/viirs-like-via-bolivia343-boundaries
V1_FILES=(ntl_popw_bolivia343_annual_panel.csv bolivia343_anomalies.csv)
V21_FILES=(ntl_popw_bolivia343_annual_panel.csv pop_bolivia343_wpr2025a_2015_2024.csv ntl_popw_bolivia343_annual_panel.dta
           ntl_popw_bolivia343_annual_panel_full.csv ntl_popw_bolivia343_annual_panel_variables.csv
           bolivia343_anomalies.csv ntl_popw_bolivia343_annual_boundaries.geojson)

# Every source must exist BEFORE anything in the package is removed.
MISSING=()
for f in "${ROOT_DOCS[@]}" "${DATA_FILES[@]}"; do [ -f "$DATA/$f" ] || MISSING+=("$DATA/$f"); done
for f in "${CODE_FILES[@]}" "${DOC_FILES[@]}" "${PUB_FILES[@]}" AGENTS.md README.md PRIMER.md EXERCISES.md \
         tools/replicate_downstream.sh tools/requirements-bolivia343.txt inputs/ine/README.md; do
  [ -f "$f" ] || MISSING+=("$f"); done
for d in inputs/ine/gdp inputs/ine/census inputs/boundaries inputs/sdsn_atlas inputs/ee_diagnostics; do
  [ -d "$d" ] || MISSING+=("$d/"); done
for f in "${V1_FILES[@]}";  do git cat-file -e "8650ebd:$ARCH/$f" 2>/dev/null || MISSING+=("git 8650ebd:$f"); done
for f in "${V21_FILES[@]}"; do git cat-file -e "009576e:$ARCH/$f" 2>/dev/null || MISSING+=("git 009576e:$f"); done
if [ ${#MISSING[@]} -gt 0 ]; then
  echo "manifest sources missing; the package was NOT touched:" >&2; printf '  %s\n' "${MISSING[@]}" >&2; exit 1; fi

# Refuse to touch anything this script does not manage.
UNMANAGED=$(cd "$DST" && for f in * .[!.]*; do [ -e "$f" ] || continue; [ "$f" = .git ] && continue
              skip=0; for m in "${MANAGED_TOP[@]}"; do [ "$f" = "$m" ] && skip=1; done; [ $skip -eq 0 ] && echo "$f"; done || true)
if [ -n "$UNMANAGED" ]; then echo "unmanaged files in $DST (move them, or add them to the manifest):" >&2; echo "$UNMANAGED" >&2; exit 1; fi
for m in "${MANAGED_TOP[@]}"; do rm -rf "${DST:?}/$m"; done
mkdir -p "$DST/data" "$DST/docs" "$DST/code/tools/audit_probes" "$DST/code/inputs/ine" "$DST/archive/v1.0" "$DST/archive/v2.1"

cp publish/data2026d_README.md "$DST/README.md"
cp publish/LICENSE              "$DST/LICENSE"
cp publish/CITATION.cff         "$DST/CITATION.cff"
cp publish/package_CLAUDE.md    "$DST/CLAUDE.md"
cp AGENTS.md                    "$DST/AGENTS.md"
for f in "${ROOT_DOCS[@]}";  do cp "$DATA/$f" "$DST/$f"; done
for f in "${DATA_FILES[@]}"; do cp "$DATA/$f" "$DST/data/$f"; done

cp AUDIT.md                                   "$DST/docs/AUDIT.md"
cp bolivia343_validation.html                 "$DST/docs/bolivia343_validation.html"
cp bolivia343_space_time_anomalies.html       "$DST/docs/bolivia343_space_time_anomalies.html"
cp docs/cheng2026_mvnl_essd.md                "$DST/docs/cheng2026_mvnl_essd.md"

for f in "${CODE_FILES[@]}" publish_to_data2026d.sh PRIMER.md EXERCISES.md; do cp "$f" "$DST/code/$f"; done
# code/README.md = what code/ holds (publish/code_README.md), then the pipeline's own README unchanged.
{ cat publish/code_README.md; printf '\n---\n\n# The build pipeline'"'"'s README, as in the gee repository\n\n'; cat README.md; } > "$DST/code/README.md"
cp tools/*.py tools/*.js tools/replicate_downstream.sh tools/requirements-bolivia343.txt "$DST/code/tools/"
cp tools/audit_probes/*.js "$DST/code/tools/audit_probes/"
cp inputs/ine/README.md "$DST/code/inputs/ine/README.md"
cp -R inputs/ine/gdp inputs/ine/census "$DST/code/inputs/ine/"
cp -R inputs/boundaries inputs/sdsn_atlas inputs/ee_diagnostics "$DST/code/inputs/"
chmod +x "$DST/code/tools/replicate_downstream.sh" "$DST/code/publish_to_data2026d.sh"
# The pipeline's AUDIT.md sits in docs/ in the package.
sed -i '' -e 's#`\.\./\.\./AUDIT\.md`#`../../../docs/AUDIT.md`#g' "$DST/code/inputs/ine/README.md"

for f in "${V1_FILES[@]}"; do git show "8650ebd:$ARCH/$f" > "$DST/archive/v1.0/${f%.*}_v1.0.${f##*.}"; done
for f in "${V21_FILES[@]}"; do git show "009576e:$ARCH/$f" > "$DST/archive/v2.1/${f%.*}_v2.1.${f##*.}"; done
cat > "$DST/archive/v1.0/README.md" <<'EOF'
# Version 1.0 files (2026-12-01/02)

Kept for the v1.0 → v2.0 regression claims (REG-01 to REG-03 in `CLAIMS.md`), which
`code/verify_bolivia343_claims.py` recomputes from them. Do not use them for analysis: v1.0's
`Mean_NTL` and lit share are biased low at unit borders (`CHANGELOG.md`, 2.0).

- `ntl_popw_bolivia343_annual_panel_v1.0.csv`: the v1.0 Earth Engine panel, 11,319 × 17.
- `bolivia343_anomalies_v1.0.csv`: the v1.0 anomaly table, 4,338 flags.

Both are byte copies of the files in the `gee` repository at commit `8650ebd`.
EOF
cat > "$DST/archive/v2.1/README.md" <<'EOF'
# Version 2.1 files (2026-12-02)

Version 3.0 changed values (`CHANGELOG.md`, 3.0; `docs/AUDIT.md` §6): the lit threshold, the 93 m
sub-grid for light sums, the native WorldPop grid for the weighted mean and `pop_2024`, and one unit
type. These are the version 2.1 deliverables. They keep every v2.1 value recoverable, and they let
`code/verify_bolivia343_claims.py` recompute the claims that describe version 2.x (the v2.0 audit,
AUDIT §1–§5) from the data those claims describe. Do not use them for new analysis.

- `ntl_popw_bolivia343_annual_panel_v2.1.csv`: the v2.1 Earth Engine panel, 11,319 × 20.
- `pop_bolivia343_wpr2025a_2015_2024_v2.1.csv`: the v2.1 WorldPop series (light grid and native).
- `ntl_popw_bolivia343_annual_panel_v2.1.dta`, `ntl_popw_bolivia343_annual_panel_full_v2.1.csv`,
  `ntl_popw_bolivia343_annual_panel_variables_v2.1.csv`: the v2.1 Stata panel (51 variables), its CSV
  twin and its variable dictionary.
- `bolivia343_anomalies_v2.1.csv`: the v2.1 anomaly table.
- `ntl_popw_bolivia343_annual_boundaries_v2.1.geojson`: the v2.1 boundary layer.

All are byte copies of the files in the `gee` repository at commit `009576e`.
EOF

# --- 4. rewrite pipeline-relative paths to the package layout -----------------------------------------
GEE='gee/exports/ntl-popweighted-bolivia-adm3-viirs-like'
for f in "${ROOT_DOCS[@]}"; do
  [ "$f" = references.bib ] && continue
  sed -i '' \
    -e 's#](\.\./AUDIT\.md)#](docs/AUDIT.md)#g'            -e 's#`\.\./AUDIT\.md`#`docs/AUDIT.md`#g' \
    -e 's#](\.\./AGENTS\.md)#](AGENTS.md)#g'               -e 's#`\.\./AGENTS\.md`#`AGENTS.md`#g' \
    -e 's#`\.\./bolivia343_validation\.ipynb`#`docs/bolivia343_validation.html`#g' \
    -e 's#`\.\./bolivia343_space_time_anomalies\.ipynb`#`docs/bolivia343_space_time_anomalies.html`#g' \
    -e 's#`\.\./docs/cheng2026_mvnl_essd\.md`#`docs/cheng2026_mvnl_essd.md`#g' \
    -e 's#`bolivia343_validation\.ipynb`#`docs/bolivia343_validation.html`#g' \
    -e 's#`bolivia343_space_time_anomalies\.ipynb`#`docs/bolivia343_space_time_anomalies.html`#g' \
    -e 's#`\.\./#`code/#g' \
    "$DST/$f"
done
# The notebook HTMLs sit in docs/: point their few relative links at the package's files.
sed -i '' -e 's#href="viirs-like-via-bolivia343-boundaries/METHODS\.md"#href="../METHODS.md"#g' "$DST/docs/bolivia343_validation.html"
sed -i '' -e 's#href="docs/cheng2026_mvnl_essd\.md"#href="cheng2026_mvnl_essd.md"#g' \
          -e 's#href="ntl-popweighted-bolivia-adm3-viirs-like\.js"#href="../code/ntl-popweighted-bolivia-adm3-viirs-like.js"#g' "$DST/docs/bolivia343_space_time_anomalies.html"
# docs/AUDIT.md keeps the pipeline's paths; say how they map.
"$PY" - "$DST/docs/AUDIT.md" <<'EOF'
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
note = ("> **In the data package**, the paths in this audit are those of the build pipeline. Scripts and\n"
        "> `tools/` are in `../code/`; `viirs-like-via-bolivia343-boundaries/` is the package root for the\n"
        "> documents and `../data/` for the data files; the notebooks are the HTML files in this folder.\n\n")
i = s.index('\n') + 1
open(p, 'w', encoding='utf-8').write(s[:i] + '\n' + note + s[i:].lstrip('\n'))
EOF

# --- 5. the package's checksum file, then verify both ---------------------------------------------------
( cd "$DST" && find . -path ./.git -prune -o -type f ! -name SHA256SUMS -print | sed 's#^\./##' | LC_ALL=C sort \
    | while read -r f; do shasum -a 256 "$f"; done > SHA256SUMS )
( cd "$DATA" && shasum -a 256 -c --quiet SHA256SUMS ) && echo "pipeline SHA256SUMS verified"
( cd "$DST"  && shasum -a 256 -c --quiet SHA256SUMS ) && echo "package SHA256SUMS verified"
echo "published to $DST: $(cd "$DST" && find . -path ./.git -prune -o -type f -print | wc -l | tr -d ' ') files"
( cd "$DST" && git status --short | head -40 )
