# Claims register: VIIRS-like, original, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-original-pw`. The machine-readable list is
`validation/claims.json`. 195 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 6.0 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.619 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.542 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.684 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.021 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.063 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.096 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.063 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.001 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.126 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-pw.json` | fails |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-original-pw.json` | 1.00 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/viirs-like-original-pw.json` | 6.0 % |
| 17 | README.md | computed | `dlog_median:2011:2013:1` | dataset files | +5.51 |
| 18 | README.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.36 |
| 19 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 20 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 6.0 % |
| 21 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 4 |
| 22 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 274 |
| 23 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:1` | dataset files | +5.51 |
| 24 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:2` | dataset files | +1.78 |
| 25 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.67 |
| 26 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:4` | dataset files | +0.43 |
| 27 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.36 |
| 28 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:1` | dataset files | 39 |
| 29 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:2` | dataset files | 67 |
| 30 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:3` | dataset files | 66 |
| 31 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:4` | dataset files | 69 |
| 32 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:5` | dataset files | 68 |
| 33 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-pw.json` | fails |
| 34 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 35 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 36 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | dataset files | 328 |
| 37 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | dataset files | 301 |
| 38 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.23 |
| 39 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.01 |
| 40 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | dataset files | +0.06 |
| 41 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.07 |
| 42 | DATA_GUIDE.md | computed | `tv_mad:2015` | dataset files | 0.009 |
| 43 | DATA_GUIDE.md | computed | `tv_mad:2020` | dataset files | 0.005 |
| 44 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 45 | METHODS.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 46 | METHODS.md | quoted | `15s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 47 | METHODS.md | quoted | `15s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 48 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 49 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 50 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 51 | METHODS.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 52 | METHODS.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 53 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.619 |
| 54 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.021 |
| 55 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/viirs-like-original-pw.json` | fails |
| 56 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-original-pw.json` | 1.00 |
| 57 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-original-pw.json` | 0.063 |
| 58 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 59 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/viirs-like-original-pw.json` | 6.0 % |
| 60 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/viirs-like-original-pw.json` | 35 % |
| 61 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/viirs-like-original-pw.json` | 6 % |
| 62 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/viirs-like-original-pw.json` | 2 % |
| 63 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/viirs-like-original-pw.json` | 0 % |
| 64 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/viirs-like-original-pw.json` | 0 % |
| 65 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/viirs-like-original-pw.json` | 9 % |
| 66 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/viirs-like-original-pw.json` | 1 % |
| 67 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/viirs-like-original-pw.json` | 0 % |
| 68 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/viirs-like-original-pw.json` | 0 % |
| 69 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/viirs-like-original-pw.json` | 0 % |
| 70 | QUALITY.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 71 | QUALITY.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 72 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.782 |
| 73 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.715 |
| 74 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.830 |
| 75 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/viirs-like-original-pw.json` | 314 |
| 76 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.732 |
| 77 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.639 |
| 78 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.806 |
| 79 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/viirs-like-original-pw.json` | 327 |
| 80 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.743 |
| 81 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.659 |
| 82 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.814 |
| 83 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/viirs-like-original-pw.json` | 339 |
| 84 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.748 |
| 85 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.685 |
| 86 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.795 |
| 87 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/viirs-like-original-pw.json` | 314 |
| 88 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.650 |
| 89 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.552 |
| 90 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.728 |
| 91 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/viirs-like-original-pw.json` | 327 |
| 92 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.576 |
| 93 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.461 |
| 94 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.676 |
| 95 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/viirs-like-original-pw.json` | 339 |
| 96 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.618 |
| 97 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.506 |
| 98 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.715 |
| 99 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/viirs-like-original-pw.json` | 327 |
| 100 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.577 |
| 101 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.466 |
| 102 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.682 |
| 103 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/viirs-like-original-pw.json` | 339 |
| 104 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.459 |
| 105 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.353 |
| 106 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.557 |
| 107 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/viirs-like-original-pw.json` | 314 |
| 108 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.452 |
| 109 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.318 |
| 110 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.557 |
| 111 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/viirs-like-original-pw.json` | 327 |
| 112 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.474 |
| 113 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.351 |
| 114 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.574 |
| 115 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/viirs-like-original-pw.json` | 339 |
| 116 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.120 |
| 117 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.007 |
| 118 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.241 |
| 119 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/viirs-like-original-pw.json` | 304 |
| 120 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/viirs-like-original-pw.json` | −0.079 |
| 121 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.185 |
| 122 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.019 |
| 123 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/viirs-like-original-pw.json` | 304 |
| 124 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` | `evaluation/results/viirs-like-original-pw.json` | −0.059 |
| 125 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.186 |
| 126 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.070 |
| 127 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` | `evaluation/results/viirs-like-original-pw.json` | 303 |
| 128 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.354 |
| 129 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | 0.237 |
| 130 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.455 |
| 131 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` | `evaluation/results/viirs-like-original-pw.json` | 303 |
| 132 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/viirs-like-original-pw.json` | −0.105 |
| 133 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/viirs-like-original-pw.json` | −0.227 |
| 134 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/viirs-like-original-pw.json` | 0.021 |
| 135 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` | `evaluation/results/viirs-like-original-pw.json` | 303 |
| 136 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-original-pw.json` | +5.51 |
| 137 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/viirs-like-original-pw.json` | +1.78 |
| 138 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/viirs-like-original-pw.json` | +0.67 |
| 139 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/viirs-like-original-pw.json` | +0.43 |
| 140 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/viirs-like-original-pw.json` | +0.36 |
| 141 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/viirs-like-original-pw.json` | 38.9 |
| 142 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/viirs-like-original-pw.json` | 19.1 |
| 143 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/viirs-like-original-pw.json` | 4.3 |
| 144 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/viirs-like-original-pw.json` | 3.1 |
| 145 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/viirs-like-original-pw.json` | 2.5 |
| 146 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/viirs-like-original-pw.json` | 32.3 |
| 147 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.038 |
| 148 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.038 |
| 149 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.038 |
| 150 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.038 |
| 151 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.077 |
| 152 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/viirs-like-original-pw.json` | 0.038 |
| 153 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/viirs-like-original-pw.json` | 0.64 |
| 154 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/viirs-like-original-pw.json` | 1.00 |
| 155 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.46 |
| 156 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.58 |
| 157 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.63 |
| 158 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.70 |
| 159 | QUALITY.md | computed | `zero_share` | dataset files | 6.0 % |
| 160 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 161 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 162 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 163 | CHANGELOG.md | quoted | `viirs-like/pw/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0143 |
| 164 | CHANGELOG.md | quoted | `viirs-like/pw/share_abs_gt_0.10` | `pipelines/originals/results/regression_vs_legacy.json` | 8.2 % |
| 165 | CHANGELOG.md | quoted | `viirs-like/pw/n` | `pipelines/originals/results/regression_vs_legacy.json` | 10,610 |
| 166 | CHANGELOG.md | quoted | `viirs-like/pw_above_p25/share_abs_gt_0.10` | `pipelines/originals/results/regression_vs_legacy.json` | 2.0 % |
| 167 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 168 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 169 | EXERCISES.md | computed | `zero_share` | dataset files | 6.0 % |
| 170 | EXERCISES.md | computed | `always_lit` | dataset files | 274 |
| 171 | EXERCISES.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 172 | EXERCISES.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 173 | EXERCISES.md | computed | `max_unit:2024` | dataset files | Potosí |
| 174 | EXERCISES.md | computed | `max:2024` | dataset files | 83.32 |
| 175 | EXERCISES.md | computed | `median:2024` | dataset files | 1.374 |
| 176 | EXERCISES.md | computed | `dlog_n:2013:2024` | dataset files | 328 |
| 177 | EXERCISES.md | computed | `dlog_median:2013:2024` | dataset files | +0.640 |
| 178 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | dataset files | +5.51 |
| 179 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | dataset files | +1.78 |
| 180 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.67 |
| 181 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | dataset files | +0.43 |
| 182 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.36 |
| 183 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.226 |
| 184 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.005 |
| 185 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | +0.063 |
| 186 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.069 |
| 187 | EXERCISES.md | computed | `tv_mad:2020` | dataset files | 0.005 |
| 188 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-original-pw.json` | 0.650 |
| 189 | AUDIT.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 190 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 191 | AUDIT.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 192 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 193 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 194 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 195 | AUDIT.md | quoted | `results/viirs-like-original-pw/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
