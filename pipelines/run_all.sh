#!/usr/bin/env bash
# NTL4Bolivia 2.2: rebuild the six datasets: the four annual ones (two series, original and reharmonized) and the
# two monthly VIIRS-like ones (original and reharmonized), each with every zonal statistic of pipelines/registry.py,
# the inequality statistics of 2.2 included.
#
#   ./run_all.sh --ee           everything, from Earth Engine (needs `earthengine authenticate` and access
#                               to the project's assets); refreshes datasets/_shared/ee_exports
#   ./run_all.sh --downstream   everything after Earth Engine, from the cached exports in
#                               datasets/_shared/ee_exports and the shared rasters (no credentials)
#
# --downstream runs, in order: the benchmarks; the two original datasets (every statistic from the local
# engine, checked against Earth Engine's cached reductions and an independent implementation; the 1.0 columns
# unchanged; the comparison with the legacy panels); the reharmonization of both series (links, sensitivities, the
# regression gate, the R1-R7 results; the two reharmonized datasets from the two link families, with every
# statistic that scales with light; the pixel rasters and their check; the 1.0 columns unchanged); the common
# evaluation (frozen criteria and amendment 1; = 1.0 with the frozen labels put back); the monthly datasets
# (the original panel, its checks, the frozen seam check of amendment 2, the reharmonized panel and its seam); the
# dictionaries; the Stata files (if Stata is found); the notebooks; the documents and their claims; the
# release scan and SHA256SUMS. NTL4B_WORKERS=<n> sets the processes of the four steps that take --workers (the
# independent checks and the monthly panels; default 4; the monthly check with the inequality reference takes about
# ten hours at 12). Earth Engine checks of the reharmonized images (ee/reharmonized_ee.py
# check, check-assets, compare-cogs, check-monthly) need credentials and are part of --ee.
set -euo pipefail
cd "$(dirname "$0")"
unset VIRTUAL_ENV
uv sync --frozen
MODE="${1:---downstream}"
W="${NTL4B_WORKERS:-4}"
py() { echo "== $*"; uv run python "$@"; }

if [ "$MODE" = "--ee" ]; then
  py lib/grid.py                                  # the grids match the source COGs
  py ee/probes/p3_worldpop.py                     # Earth Engine's WorldPop 2024 = the committed raster
  py ee/probes/p6_reducers.py                     # how Earth Engine defines min, max, SD and the PW moments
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
  echo "  uv run python ee/originals.py --force && uv run python ee/originals.py --stats --force"
  echo "  uv run python ee/js_parity.py && uv run python ee/js_parity.py --stats && ./run_all.sh --downstream"
  echo "and, after --downstream, the reharmonized images in Earth Engine:"
  echo "  uv run python ee/reharmonized_ee.py check --force && uv run python ee/reharmonized_ee.py export"
  echo "  (when exported) uv run python ee/reharmonized_ee.py check-assets && uv run python ee/reharmonized_ee.py compare-cogs"
  echo "The monthly datasets (2.1), before --downstream:"
  echo "  uv run python ee/probes/p7_monthly_sources.py           # what the months hold where VIIRS saw no clear night"
  echo "  uv run python ../rasters/fetch_rasters.py --monthly     # the 393 monthly images over Bolivia"
  echo "  uv run python originals/provenance_monthly.py           # the asset = HKU's files, on a sample of months (~2 GB download)"
  echo "  uv run python ee/originals.py --monthly && uv run python ee/originals.py --monthly --stats"
  echo "  uv run python ee/flags_monthly.py                       # clouds (VCMCFG cf_cvg) and fires (FIRMS)"
  echo "  uv run python ee/js_parity.py --monthly && uv run python ee/js_parity.py --monthly --stats"
  echo "and after --downstream:"
  echo "  uv run python ee/reharmonized_ee.py check-monthly       # the reharmonized months built in Earth Engine"
  exit 0
fi

py benchmarks/build_bolivia343_benchmarks.py      # census, GDP, assets, SDSN atlas -> datasets/_shared
py originals/assemble.py                          # the two original datasets; engine = Earth Engine
py originals/check_zonal.py --workers "$W"       # the engine = an independent implementation (every year)
py originals/summarize_stats.py                   # what the statistics look like (the documents quote it)
py originals/inequality_candidates.py             # the inequality candidates left out, and why (2.2; D41)
py regression/v1_columns.py check --only original # the 1.0 columns, unchanged
py originals/regression_vs_legacy.py              # what changed from the legacy panels, and why
py ee/probes/p4_salt.py                           # salt-flat evidence (from the downloaded candidates)
py ee/probes/p5_jrc_nodata.py                     # JRC no-data and water pixels by year (if work/ has the shares)

# the reharmonization (the emulators and backtests take hours; stage caches in work/)
rh() { echo "== reharmonize/$*"; (cd reharmonize && uv run --project .. python "$@"); }
rh run_viirs.py                                   # the VIIRS-like links, both families (work/reharmonize/products)
rh run_viirs.py --fft-1e-3                        # R6 sensitivity (no products)
rh run_dmsp.py                                    # the DMSP-like links, both families (c0 from the VIIRS-like run)
rh run_dmsp.py --fft-1e-3                         # R6 sensitivity (no products)
rh gate.py                                        # the ported code with legacy options = the legacy links
rh compare_legacy.py                              # the new links against the legacy packages'
rh summarize_r.py                                 # results/r1 ... r7
rh assemble_rh.py                                 # the two reharmonized datasets: every scaled statistic, on each family's image
rh rasters.py                                     # pixel rasters (COGs, 1.0's bytes) = every scaled statistic of the panels
rh seam_stats.py                                  # every scaled statistic at the seam (descriptive; not evaluated)
py regression/v1_columns.py check                 # every 1.0 column, unchanged (originals and reharmonized)

py ../evaluation/run.py                           # the common evaluation (frozen criteria, amendment 1; = 1.0)

# the monthly datasets (2.1): the four annual datasets above are not read or written again
py originals/assemble_monthly.py --workers "$W"  # the original monthly panel; engine = Earth Engine, every month
py originals/check_zonal_monthly.py --workers "$W" # the engine = an independent implementation (every month; hours)
py originals/monthly_vs_annual.py                 # the months against the annual dataset (descriptive)
py ../evaluation/monthly.py                       # the frozen seam check (amendment 2) and its verdict
rh run_viirs.py --monthly                         # the links of both families, re-fit on the yearly means of the months
rh assemble_rh_monthly.py --workers "$W"         # the reharmonized monthly panel, with its gates
rh seam_stats_monthly.py                          # the seam of every monthly run, by fifth (descriptive)
py regression/v21_columns.py check                # every 2.1 column of the six datasets, unchanged (2.2)
py originals/menu_evidence.py                     # the dashboard's menu: the frozen rule and the curation (D22, D35, D47)
py stata/build_dta.py --if-available             # panel.dta + codebook.pdf, then their check (needs Stata)
py notebooks/build_validation.py --all            # validation notebooks, one per evaluated statistic (executed)
py notebooks/build_anomaly.py --all               # anomaly notebooks and validation/anomalies.csv (after validation)
py notebooks/build_overview.py --all              # the statistics notebook of each dataset
py notebooks/check_v1.py                          # the evaluated statistics' notebook numbers = 1.0's
py notebooks/build_monthly.py --all               # the months notebook of each monthly dataset
py notebooks/build_inequality.py --all            # the inequality notebook of each dataset (2.2)
py docs/variables.py                              # variables.csv of the six datasets and _shared
py docs/check_v1_claims.py                        # every number of 1.0's documents, reproduced (AUDIT quotes it)
py docs/render.py                                 # the documents of the six datasets, _shared/README.md, FINDINGS.md
py docs/verify_claims.py                          # every number of the documents, re-derived
py docs/release_check.py scan                     # no home paths, e-mail addresses or Stata licence text
py docs/release_check.py sums                     # SHA256SUMS of each dataset (last)
echo "done"
