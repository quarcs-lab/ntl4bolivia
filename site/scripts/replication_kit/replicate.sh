#!/usr/bin/env bash
# Rebuild the six NTL4Bolivia 2.2 datasets (four annual, two monthly) and the evaluation from the cached Earth Engine
# results, then compare every output with the published one. Ends with REPRODUCED or NOT REPRODUCED. See README.md.
set -euo pipefail
cd "$(dirname "$0")"
unset VIRTUAL_ENV
command -v uv >/dev/null || { echo "uv is needed: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
[ -d rasters ] && [ -d datasets/_shared/ee_exports ] || { echo "the inputs are missing: unzip the -inputs.zip file here too"; exit 1; }

# 0. the large files the kit lists but does not carry (the monthly datasets', the yearly WorldPop rasters): fetched
#    and checked (once)
uv run --project pipelines --frozen python -I fetch_monthly.py

# 1. keep the published outputs aside, once (a second run must not take rebuilt files for published ones)
if [ ! -d published ]; then
  echo "== keeping a copy of the published outputs in published/"
  mkdir -p published
  cp -R datasets published/datasets
  cp -R evaluation published/evaluation
  cp FINDINGS.md published/FINDINGS.md
  # the pipeline's recorded results (pipelines/**/results/*.json)
  find pipelines \( -name .venv -o -name work \) -prune -o -path '*/results/*.json' -print | while read -r f; do
    mkdir -p "published/$(dirname "$f")" && cp "$f" "published/$f"
  done
fi

# 2. the pipeline downstream of Earth Engine (the reharmonization takes most of the time)
touch .run_started
start=$(date +%s)
(cd pipelines && bash run_all.sh --downstream)
echo "== rebuilt in $(( ($(date +%s) - start) / 60 )) min"

# 3. the renderers write only files that change: render every document and dictionary again and check them
(cd pipelines && uv run --frozen python docs/variables.py --check && uv run --frozen python docs/render.py --check)

# 4. the comparison, in the pipeline's locked environment
uv run --project pipelines --frozen python -I compare_outputs.py published . .run_started
