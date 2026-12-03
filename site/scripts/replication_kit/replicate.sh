#!/usr/bin/env bash
# Rebuild both reharmonized NTL4Bolivia panels from the original data, then compare them with the
# published outputs. About 13 minutes; peak memory about 7 GB. See README.md.
set -euo pipefail
cd "$(dirname "$0")"
V=ntl-reharmonized-bolivia-adm3-viirs-like
D=ntl-reharmonized-bolivia-adm3-dmsp-like

command -v uv >/dev/null || { echo "uv is needed: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }

# 1. keep the published outputs aside, once (a second run must not take rebuilt files for published ones)
if [ ! -d published ]; then
  echo "== keeping a copy of the published outputs in published/"
  mkdir -p published
  cp -R "$V/outputs" "published/$V"
  cp -R "$D/outputs" "published/$D"
fi

# 2-3. the VIIRS-like package first: the DMSP-like package reads its 2017 offset and corrected images
start=$(date +%s)
(cd "$V" && ./run_all.sh)
(cd "$D" && ./run_all.sh)
echo "== both packages rebuilt in $(( ($(date +%s) - start) / 60 )) min"

# 4. the comparison, in the VIIRS-like package's locked environment (numpy and rasterio are there)
uv run --project "$V" --frozen python -I compare_outputs.py published .
