#!/usr/bin/env bash
# Rebuild the reharmonized DMSP-like panel from its inputs (REPLICATION.md).
# Needs the reharmonized VIIRS-like package (its WorldPop input, its January-2017 offset c0 and its
# V* rasters for exploration x1): run ../ntl-reharmonized-bolivia-adm3-viirs-like/run_all.sh first.
set -euo pipefail
cd "$(dirname "$0")"
uv sync --frozen                                  # the locked environment (uv.lock)

run() { echo "== $1"; uv run python "harmonize/$1.py"; }
run s1_inputs_and_weights     # checksums, zonal and population weights, reproduction of the published panel
run s0_diagnose               # the diagnosis of METHODS §2 (needs step 1's weights)
run s2_repair2009             # the 2009 top-coding repair and its check TC-1 -> work/dmsp_2009_repaired.tif
run s3_emulator               # the emulator of the VIIRS -> DN model; tasks; 2013; offset transfer -> work/
run s4_link                   # the link through the emulated 2013, its variance and shrinkage
run s5_products               # the reharmonized panel and its dictionary
run s6_validate               # pre-registered tests, external benchmark, figures
run explore/x1_step2017_options   # exploration behind DECISIONS M04
run explore/x2_emulator_forward   # exploration behind DECISIONS M03

# checksums of everything published under outputs/ (the JSON files carry a run timestamp)
(cd outputs && find . -type f ! -name SHA256SUMS ! -name '.DS_Store' | LC_ALL=C sort | sed 's|^\./||' \
  | xargs shasum -a 256 > SHA256SUMS)
echo "done: outputs/SHA256SUMS"
