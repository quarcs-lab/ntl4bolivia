# Claims register: VIIRS-like, original, plain mean (NTL4Bolivia 1.0)

`viirs-like-original-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-original-mean`. The machine-readable list is
`validation/claims.json`. 200 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 3.7 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | 0.647 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.568 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.713 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | 0.019 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.062 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.102 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | −0.002 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.076 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.066 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-mean.json` | fails |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-original-mean.json` | 0.76 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/viirs-like-original-mean.json` | 3.7 % |
| 17 | README.md | computed | `dlog_median:2011:2013:1` | dataset files | +1.36 |
| 18 | README.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.09 |
| 19 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 20 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 3.7 % |
| 21 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 4 |
| 22 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 294 |
| 23 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:1` | dataset files | +1.36 |
| 24 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:2` | dataset files | +0.44 |
| 25 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.03 |
| 26 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:4` | dataset files | −0.12 |
| 27 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.09 |
| 28 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:1` | dataset files | 46 |
| 29 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:2` | dataset files | 67 |
| 30 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:3` | dataset files | 67 |
| 31 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:4` | dataset files | 69 |
| 32 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:5` | dataset files | 68 |
| 33 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-mean.json` | fails |
| 34 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 35 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 36 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | dataset files | 329 |
| 37 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | dataset files | 319 |
| 38 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.56 |
| 39 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.09 |
| 40 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | dataset files | −0.05 |
| 41 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.07 |
| 42 | DATA_GUIDE.md | computed | `mask_flag_units` | dataset files | 17 |
| 43 | DATA_GUIDE.md | computed | `mask_flag_unit_years` | dataset files | 126 |
| 44 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 45 | DATA_GUIDE.md | computed | `n_px_min` | dataset files | 59 |
| 46 | DATA_GUIDE.md | computed | `n_px_min_unit` | dataset files | Tito Yupanqui |
| 47 | METHODS.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 48 | METHODS.md | quoted | `15s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 49 | METHODS.md | quoted | `15s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 50 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 51 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 52 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 53 | METHODS.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 54 | METHODS.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 55 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | 0.647 |
| 56 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | 0.019 |
| 57 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-mean.json` | fails |
| 58 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-original-mean.json` | 0.76 |
| 59 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-original-mean.json` | −0.002 |
| 60 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 61 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/viirs-like-original-mean.json` | 3.7 % |
| 62 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/viirs-like-original-mean.json` | 19 % |
| 63 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/viirs-like-original-mean.json` | 4 % |
| 64 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/viirs-like-original-mean.json` | 2 % |
| 65 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/viirs-like-original-mean.json` | 0 % |
| 66 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/viirs-like-original-mean.json` | 0 % |
| 67 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/viirs-like-original-mean.json` | 9 % |
| 68 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/viirs-like-original-mean.json` | 1 % |
| 69 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/viirs-like-original-mean.json` | 0 % |
| 70 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/viirs-like-original-mean.json` | 0 % |
| 71 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/viirs-like-original-mean.json` | 0 % |
| 72 | QUALITY.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 73 | QUALITY.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 74 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.699 |
| 75 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.623 |
| 76 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.758 |
| 77 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/viirs-like-original-mean.json` | 324 |
| 78 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.637 |
| 79 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.520 |
| 80 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.730 |
| 81 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/viirs-like-original-mean.json` | 327 |
| 82 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.586 |
| 83 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.481 |
| 84 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.680 |
| 85 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/viirs-like-original-mean.json` | 339 |
| 86 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.713 |
| 87 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.623 |
| 88 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.778 |
| 89 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/viirs-like-original-mean.json` | 324 |
| 90 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.638 |
| 91 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.535 |
| 92 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.716 |
| 93 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/viirs-like-original-mean.json` | 327 |
| 94 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.561 |
| 95 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.464 |
| 96 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.650 |
| 97 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/viirs-like-original-mean.json` | 339 |
| 98 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.513 |
| 99 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.388 |
| 100 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.621 |
| 101 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/viirs-like-original-mean.json` | 327 |
| 102 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.490 |
| 103 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.360 |
| 104 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.604 |
| 105 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/viirs-like-original-mean.json` | 339 |
| 106 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.646 |
| 107 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.541 |
| 108 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.728 |
| 109 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/viirs-like-original-mean.json` | 324 |
| 110 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.781 |
| 111 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.701 |
| 112 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.840 |
| 113 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/viirs-like-original-mean.json` | 327 |
| 114 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.858 |
| 115 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.810 |
| 116 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.894 |
| 117 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/viirs-like-original-mean.json` | 339 |
| 118 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.129 |
| 119 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/viirs-like-original-mean.json` | 0.008 |
| 120 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.248 |
| 121 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/viirs-like-original-mean.json` | 319 |
| 122 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/viirs-like-original-mean.json` | −0.090 |
| 123 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.188 |
| 124 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.014 |
| 125 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/viirs-like-original-mean.json` | 319 |
| 126 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.004 |
| 127 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.123 |
| 128 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.115 |
| 129 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` | `evaluation/results/viirs-like-original-mean.json` | 311 |
| 130 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.128 |
| 131 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.002 |
| 132 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | 0.257 |
| 133 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` | `evaluation/results/viirs-like-original-mean.json` | 311 |
| 134 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/viirs-like-original-mean.json` | −0.139 |
| 135 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/viirs-like-original-mean.json` | −0.255 |
| 136 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/viirs-like-original-mean.json` | −0.019 |
| 137 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` | `evaluation/results/viirs-like-original-mean.json` | 311 |
| 138 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-original-mean.json` | +1.36 |
| 139 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/viirs-like-original-mean.json` | +0.44 |
| 140 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/viirs-like-original-mean.json` | +0.03 |
| 141 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/viirs-like-original-mean.json` | −0.12 |
| 142 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/viirs-like-original-mean.json` | +0.09 |
| 143 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/viirs-like-original-mean.json` | 12.8 |
| 144 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/viirs-like-original-mean.json` | 5.3 |
| 145 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/viirs-like-original-mean.json` | −1.0 |
| 146 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/viirs-like-original-mean.json` | −1.9 |
| 147 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/viirs-like-original-mean.json` | −0.3 |
| 148 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/viirs-like-original-mean.json` | 7.7 |
| 149 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.038 |
| 150 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.077 |
| 151 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.231 |
| 152 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.077 |
| 153 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.654 |
| 154 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/viirs-like-original-mean.json` | 0.038 |
| 155 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/viirs-like-original-mean.json` | 0.24 |
| 156 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/viirs-like-original-mean.json` | 1.00 |
| 157 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/viirs-like-original-mean.json` | 25 |
| 158 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.61 |
| 159 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.62 |
| 160 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.70 |
| 161 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.81 |
| 162 | QUALITY.md | computed | `zero_share` | dataset files | 3.7 % |
| 163 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 164 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 165 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 166 | CHANGELOG.md | quoted | `viirs-like/total/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 167 | CHANGELOG.md | quoted | `viirs-like/total/share_abs_gt_0.10` | `pipelines/originals/results/regression_vs_legacy.json` | 3.7 % |
| 168 | CHANGELOG.md | quoted | `viirs-like/boundary/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 169 | CHANGELOG.md | quoted | `viirs-like/mask/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 8.6e-11 |
| 170 | CHANGELOG.md | quoted | `viirs-like/units_with_masked_pixels_2013` | `pipelines/originals/results/regression_vs_legacy.json` | 128 |
| 171 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 172 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 173 | EXERCISES.md | computed | `zero_share` | dataset files | 3.7 % |
| 174 | EXERCISES.md | computed | `always_lit` | dataset files | 294 |
| 175 | EXERCISES.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 176 | EXERCISES.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 177 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 178 | EXERCISES.md | computed | `max:2024` | dataset files | 32.18 |
| 179 | EXERCISES.md | computed | `median:2024` | dataset files | 0.031 |
| 180 | EXERCISES.md | computed | `dlog_n:2013:2024` | dataset files | 329 |
| 181 | EXERCISES.md | computed | `dlog_median:2013:2024` | dataset files | +1.122 |
| 182 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | dataset files | +1.36 |
| 183 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | dataset files | +0.44 |
| 184 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.03 |
| 185 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | dataset files | −0.12 |
| 186 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.09 |
| 187 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.560 |
| 188 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.091 |
| 189 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | −0.053 |
| 190 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.068 |
| 191 | EXERCISES.md | computed | `mask_flag_unit_years` | dataset files | 126 |
| 192 | EXERCISES.md | computed | `mask_flag_units` | dataset files | 17 |
| 193 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-original-mean.json` | 0.638 |
| 194 | AUDIT.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 195 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 196 | AUDIT.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 197 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 198 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 199 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 200 | AUDIT.md | quoted | `results/viirs-like-original-mean/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
