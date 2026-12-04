#!/usr/bin/env bash
# NTL4Bolivia 2.0: rebuild the eight datasets.
#
#   ./run_all.sh --ee           everything, from Earth Engine (needs `earthengine authenticate` and access
#                               to the project's assets); refreshes datasets/_shared/ee_exports
#   ./run_all.sh --downstream   everything after Earth Engine, from the cached exports in
#                               datasets/_shared/ee_exports and the shared rasters (no credentials)
#
# --downstream runs, in order: the benchmarks; the four original datasets (with the local twin and the
# comparison with the legacy panels); the reharmonization of both series (links, sensitivities, the
# regression gate, the R1-R7 results, the pixel products and their check); the common evaluation; the
# dictionaries; the Stata files (if Stata is found); the notebooks; the documents and their claims; the
# release scan and SHA256SUMS. Earth Engine checks of the reharmonized images (ee/reharmonized_ee.py
# check, check-assets, compare-cogs) need credentials and are part of --ee.
set -euo pipefail
cd "$(dirname "$0")"
unset VIRTUAL_ENV
uv sync --frozen
MODE="${1:---downstream}"
py() { echo "== $*"; uv run python "$@"; }

if [ "$MODE" = "--ee" ]; then
  py lib/grid.py                                  # the grids match the source COGs
  py ee/probes/p3_worldpop.py                     # Earth Engine's WorldPop 2024 = the committed raster
  py ee/membership.py                             # labels + Earth Engine's exceptions (fingerprints equal)
  # batch exports (Earth Engine queue; follow them with `uv run python ee/aux_rasters.py status`):
  py ee/aux_rasters.py submit                     # population (2024) and the 15" water masks
  py ee/aux_rasters.py submit_pop                 # population 2015-2024 (the time-varying PW check)
  py ee/aux_rasters.py submit_salt                # salt candidate A on both grids; rule B on MODIS's grid
  py ee/aux_rasters.py submit_water30_stage1      # 30" water: yearly shares in four batches (one stage runs out of memory)
  echo "When every task is COMPLETED (status), run in order:"
  echo "  uv run python ee/aux_rasters.py submit_saltB            # rule B's share of each light pixel"
  echo "  uv run python ee/aux_rasters.py submit_water30_stage2   # the carry rule on the 30\" shares"
  echo "then, when those are COMPLETED:"
  echo "  uv run python ee/aux_rasters.py download && uv run python ee/aux_rasters.py download_salt"
  echo "  uv run python ee/originals.py --force && uv run python ee/js_parity.py && ./run_all.sh --downstream"
  echo "and, after --downstream, the reharmonized images in Earth Engine:"
  echo "  uv run python ee/reharmonized_ee.py check --force && uv run python ee/reharmonized_ee.py export"
  echo "  (when exported) uv run python ee/reharmonized_ee.py check-assets && uv run python ee/reharmonized_ee.py compare-cogs"
  exit 0
fi

py benchmarks/build_bolivia343_benchmarks.py      # census, GDP, assets, SDSN atlas -> datasets/_shared
py originals/assemble.py                          # the four original datasets; local twin = Earth Engine
py originals/regression_vs_legacy.py              # what changed from the legacy panels, and why
py ee/probes/p4_salt.py                           # salt-flat evidence (from the downloaded candidates)
py ee/probes/p5_jrc_nodata.py                     # JRC no-data and water pixels by year (if work/ has the shares)

# the reharmonization (the emulators and backtests take hours; stage caches in work/)
rh() { echo "== reharmonize/$*"; (cd reharmonize && uv run --project .. python "$@"); }
rh run_viirs.py                                   # viirs-like-reharmonized-{mean,pw}
rh run_viirs.py --fft-1e-3                        # R6 sensitivity (no products)
rh run_dmsp.py                                    # dmsp-like-reharmonized-{mean,pw} (c0 from the VIIRS-like run)
rh run_dmsp.py --fft-1e-3                         # R6 sensitivity (no products)
rh gate.py                                        # the ported code with legacy options = the legacy links
rh compare_legacy.py                              # the new links against the legacy packages'
rh summarize_r.py                                 # results/r1 ... r7
rh rasters.py                                     # pixel products (COGs) = the panels

py ../evaluation/run.py                           # the common evaluation (frozen criteria)
py stata/build_dta.py --if-available             # panel.dta + codebook.pdf, then their check (needs Stata)
py notebooks/build_validation.py --all            # validation notebooks (executed; .ipynb and .html)
py notebooks/build_anomaly.py --all               # anomaly notebooks and validation/anomalies.csv (after validation)
py docs/variables.py                              # variables.csv of the eight datasets and _shared
py docs/render.py                                 # the documents of the eight datasets and _shared/README.md
py docs/verify_claims.py                          # every number of the documents, re-derived
py docs/release_check.py scan                     # no home paths, e-mail addresses or Stata licence text
py docs/release_check.py sums                     # SHA256SUMS of each dataset (last)
echo "done"
