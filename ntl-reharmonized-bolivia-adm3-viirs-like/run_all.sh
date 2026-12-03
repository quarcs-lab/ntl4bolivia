#!/usr/bin/env bash
# Rebuild the reharmonized VIIRS-like panel from its inputs (REPLICATION.md).
# About 6 minutes on an Apple-silicon laptop; peak memory about 7 GB.
set -euo pipefail
cd "$(dirname "$0")"
uv sync --frozen                                  # the locked environment (uv.lock)

run() { echo "== $1"; uv run python "harmonize/$1.py"; }
run s1_inputs_and_weights     # checksums, zonal and population weights, reproduction of the published panel
run s0_diagnose               # the seam diagnosis of METHODS §2 (needs step 1's weights)
run s2_step2017               # January-2017 offset and common floor -> work/vstar
run s3_emulator               # DMSP-based emulation of the reconstruction in 2012-2013 -> work/emulated
run s4_operator               # forward operator H (pre-registered products A and B) -> work/a
run s5_products               # the reharmonized panel, its dictionary, the links, the V* rasters
run s6_validate               # pre-registered tests, external benchmark, figures
run s7_cheng_monthly          # v1.1 check CM against Cheng et al.'s January-March 2012 (inputs/cheng_monthly)
run explore/x1_floor          # exploration behind DECISIONS H03
run explore/x2_twoscale       # exploration behind PREREGISTRATION Amendment 2 / DECISIONS H08

# checksums of everything published under outputs/ (the JSON files carry a run timestamp)
(cd outputs && find . -type f ! -name SHA256SUMS ! -name '.DS_Store' | LC_ALL=C sort | sed 's|^\./||' \
  | xargs shasum -a 256 > SHA256SUMS)
echo "done: outputs/SHA256SUMS"
