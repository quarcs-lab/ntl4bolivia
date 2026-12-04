# Claims register: DMSP-like, original, plain mean (NTL4Bolivia 1.0)

`dmsp-like-original-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-original-mean`. The machine-readable list is
`validation/claims.json`. 213 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 44.0 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.675 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.594 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.739 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.149 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.051 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.236 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.195 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.107 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.273 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-mean.json` | passes |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-mean.json` | 0.10 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-original-mean.json` | 44.0 % |
| 17 | README.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 18 | README.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.10 |
| 19 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 20 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 44.0 % |
| 21 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 58 |
| 22 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 88 |
| 23 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 24 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.83 |
| 25 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.41 |
| 26 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:4` | dataset files | +0.06 |
| 27 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.10 |
| 28 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:1` | dataset files | 0 |
| 29 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:2` | dataset files | 13 |
| 30 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:3` | dataset files | 45 |
| 31 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:4` | dataset files | 61 |
| 32 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:5` | dataset files | 68 |
| 33 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-mean.json` | passes |
| 34 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-mean.json` | 0.10 |
| 35 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 36 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 37 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | dataset files | 203 |
| 38 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | dataset files | 94 |
| 39 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.28 |
| 40 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.09 |
| 41 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | dataset files | 0.00 |
| 42 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.09 |
| 43 | DATA_GUIDE.md | computed | `mask_flag_units` | dataset files | 17 |
| 44 | DATA_GUIDE.md | computed | `mask_flag_unit_years` | dataset files | 134 |
| 45 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 46 | DATA_GUIDE.md | computed | `n_px_min` | dataset files | 14 |
| 47 | DATA_GUIDE.md | computed | `n_px_min_unit` | dataset files | Tito Yupanqui |
| 48 | METHODS.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 49 | METHODS.md | quoted | `30s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 50 | METHODS.md | quoted | `30s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 51 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 52 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 53 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 54 | METHODS.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 55 | METHODS.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 56 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.675 |
| 57 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.149 |
| 58 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-mean.json` | passes |
| 59 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-mean.json` | 0.10 |
| 60 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.195 |
| 61 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 62 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-original-mean.json` | 44.0 % |
| 63 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/dmsp-like-original-mean.json` | 99 % |
| 64 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/dmsp-like-original-mean.json` | 86 % |
| 65 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/dmsp-like-original-mean.json` | 54 % |
| 66 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/dmsp-like-original-mean.json` | 17 % |
| 67 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/dmsp-like-original-mean.json` | 2 % |
| 68 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/dmsp-like-original-mean.json` | 87 % |
| 69 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/dmsp-like-original-mean.json` | 43 % |
| 70 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/dmsp-like-original-mean.json` | 11 % |
| 71 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/dmsp-like-original-mean.json` | 3 % |
| 72 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/dmsp-like-original-mean.json` | 0 % |
| 73 | QUALITY.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 74 | QUALITY.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 75 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.680 |
| 76 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.561 |
| 77 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.772 |
| 78 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/dmsp-like-original-mean.json` | 159 |
| 79 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.685 |
| 80 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.554 |
| 81 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.783 |
| 82 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 212 |
| 83 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.632 |
| 84 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.518 |
| 85 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.725 |
| 86 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 285 |
| 87 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.703 |
| 88 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.571 |
| 89 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.797 |
| 90 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/dmsp-like-original-mean.json` | 159 |
| 91 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.674 |
| 92 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.546 |
| 93 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.757 |
| 94 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 212 |
| 95 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.566 |
| 96 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.452 |
| 97 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.660 |
| 98 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 285 |
| 99 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.559 |
| 100 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.429 |
| 101 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.674 |
| 102 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 212 |
| 103 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.560 |
| 104 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.437 |
| 105 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.668 |
| 106 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 285 |
| 107 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.768 |
| 108 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.657 |
| 109 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.844 |
| 110 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/dmsp-like-original-mean.json` | 159 |
| 111 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.806 |
| 112 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.723 |
| 113 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.859 |
| 114 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 212 |
| 115 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.799 |
| 116 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.726 |
| 117 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.849 |
| 118 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 285 |
| 119 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.211 |
| 120 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.044 |
| 121 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.357 |
| 122 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 157 |
| 123 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.284 |
| 124 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.056 |
| 125 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.464 |
| 126 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/dmsp-like-original-mean.json` | 94 |
| 127 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.331 |
| 128 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.159 |
| 129 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.472 |
| 130 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 157 |
| 131 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.058 |
| 132 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | −0.184 |
| 133 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.297 |
| 134 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/dmsp-like-original-mean.json` | 94 |
| 135 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | −0.138 |
| 136 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | −0.277 |
| 137 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.035 |
| 138 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` | `evaluation/results/dmsp-like-original-mean.json` | 157 |
| 139 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.278 |
| 140 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.118 |
| 141 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.403 |
| 142 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 210 |
| 143 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.334 |
| 144 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | 0.195 |
| 145 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.442 |
| 146 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 210 |
| 147 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | −0.027 |
| 148 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-mean.json` | −0.152 |
| 149 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-mean.json` | 0.115 |
| 150 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` | `evaluation/results/dmsp-like-original-mean.json` | 210 |
| 151 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/dmsp-like-original-mean.json` | n/a |
| 152 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/dmsp-like-original-mean.json` | +0.83 |
| 153 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/dmsp-like-original-mean.json` | +0.41 |
| 154 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/dmsp-like-original-mean.json` | +0.06 |
| 155 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/dmsp-like-original-mean.json` | −0.10 |
| 156 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/dmsp-like-original-mean.json` | n/a |
| 157 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/dmsp-like-original-mean.json` | 3.0 |
| 158 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/dmsp-like-original-mean.json` | 1.3 |
| 159 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/dmsp-like-original-mean.json` | −0.1 |
| 160 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/dmsp-like-original-mean.json` | −1.9 |
| 161 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/dmsp-like-original-mean.json` | n/a |
| 162 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | n/a |
| 163 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | 0.097 |
| 164 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | 0.290 |
| 165 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | 0.935 |
| 166 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | 0.161 |
| 167 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/dmsp-like-original-mean.json` | n/a |
| 168 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/dmsp-like-original-mean.json` | 0.10 |
| 169 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/dmsp-like-original-mean.json` | 0.20 |
| 170 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/dmsp-like-original-mean.json` | 30 |
| 171 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.61 |
| 172 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.62 |
| 173 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.70 |
| 174 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.81 |
| 175 | QUALITY.md | computed | `zero_share` | dataset files | 44.0 % |
| 176 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 177 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 178 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 179 | CHANGELOG.md | quoted | `dmsp-like/total/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 180 | CHANGELOG.md | quoted | `dmsp-like/total/share_abs_gt_0.10` | `pipelines/originals/results/regression_vs_legacy.json` | 7.3 % |
| 181 | CHANGELOG.md | quoted | `dmsp-like/boundary/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0029 |
| 182 | CHANGELOG.md | quoted | `dmsp-like/mask/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0e+00 |
| 183 | CHANGELOG.md | quoted | `dmsp-like/units_with_masked_pixels_2013` | `pipelines/originals/results/regression_vs_legacy.json` | 95 |
| 184 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 185 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 186 | EXERCISES.md | computed | `zero_share` | dataset files | 44.0 % |
| 187 | EXERCISES.md | computed | `always_lit` | dataset files | 88 |
| 188 | EXERCISES.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 189 | EXERCISES.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 190 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 191 | EXERCISES.md | computed | `max:2024` | dataset files | 108.16 |
| 192 | EXERCISES.md | computed | `median:2024` | dataset files | 0.040 |
| 193 | EXERCISES.md | computed | `dlog_n:2014:2024` | dataset files | 203 |
| 194 | EXERCISES.md | computed | `dlog_median:2014:2024` | dataset files | +1.072 |
| 195 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 196 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.83 |
| 197 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.41 |
| 198 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | dataset files | +0.06 |
| 199 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.10 |
| 200 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.280 |
| 201 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.086 |
| 202 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | −0.001 |
| 203 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.091 |
| 204 | EXERCISES.md | computed | `mask_flag_unit_years` | dataset files | 134 |
| 205 | EXERCISES.md | computed | `mask_flag_units` | dataset files | 17 |
| 206 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-original-mean.json` | 0.674 |
| 207 | AUDIT.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 208 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 209 | AUDIT.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 210 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 211 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 212 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 213 | AUDIT.md | quoted | `results/dmsp-like-original-mean/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
