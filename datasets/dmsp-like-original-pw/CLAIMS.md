# Claims register: DMSP-like, original, population-weighted mean (NTL4Bolivia 1.0)

`dmsp-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-original-pw`. The machine-readable list is
`validation/claims.json`. 208 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 44.5 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.627 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.526 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.700 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.131 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.037 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.222 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.212 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.116 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.297 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-pw.json` | passes |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-pw.json` | 0.10 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-original-pw.json` | 44.5 % |
| 17 | README.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 18 | README.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.19 |
| 19 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 20 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 44.5 % |
| 21 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 60 |
| 22 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 86 |
| 23 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 24 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.45 |
| 25 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.32 |
| 26 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:4` | dataset files | −0.16 |
| 27 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.19 |
| 28 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:1` | dataset files | 0 |
| 29 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:2` | dataset files | 12 |
| 30 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:3` | dataset files | 44 |
| 31 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:4` | dataset files | 61 |
| 32 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:5` | dataset files | 68 |
| 33 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-pw.json` | passes |
| 34 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-pw.json` | 0.10 |
| 35 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 36 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 37 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | dataset files | 200 |
| 38 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | dataset files | 92 |
| 39 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.20 |
| 40 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.04 |
| 41 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | dataset files | 0.00 |
| 42 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.08 |
| 43 | DATA_GUIDE.md | computed | `tv_mad:2015` | dataset files | 0.005 |
| 44 | DATA_GUIDE.md | computed | `tv_mad:2020` | dataset files | 0.003 |
| 45 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 46 | METHODS.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 47 | METHODS.md | quoted | `30s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 48 | METHODS.md | quoted | `30s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 49 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 50 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 51 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 52 | METHODS.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 53 | METHODS.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 54 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.627 |
| 55 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.131 |
| 56 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-original-pw.json` | passes |
| 57 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-original-pw.json` | 0.10 |
| 58 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.212 |
| 59 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 60 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-original-pw.json` | 44.5 % |
| 61 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/dmsp-like-original-pw.json` | 99 % |
| 62 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/dmsp-like-original-pw.json` | 86 % |
| 63 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/dmsp-like-original-pw.json` | 55 % |
| 64 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/dmsp-like-original-pw.json` | 17 % |
| 65 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/dmsp-like-original-pw.json` | 2 % |
| 66 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/dmsp-like-original-pw.json` | 88 % |
| 67 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/dmsp-like-original-pw.json` | 43 % |
| 68 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/dmsp-like-original-pw.json` | 12 % |
| 69 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/dmsp-like-original-pw.json` | 3 % |
| 70 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/dmsp-like-original-pw.json` | 0 % |
| 71 | QUALITY.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 72 | QUALITY.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 73 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.745 |
| 74 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.620 |
| 75 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.828 |
| 76 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/dmsp-like-original-pw.json` | 160 |
| 77 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.721 |
| 78 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.591 |
| 79 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.815 |
| 80 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 208 |
| 81 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.752 |
| 82 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.660 |
| 83 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.821 |
| 84 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 283 |
| 85 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.663 |
| 86 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.518 |
| 87 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.759 |
| 88 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/dmsp-like-original-pw.json` | 160 |
| 89 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.627 |
| 90 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.481 |
| 91 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.723 |
| 92 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 208 |
| 93 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.574 |
| 94 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.449 |
| 95 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.671 |
| 96 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 283 |
| 97 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.582 |
| 98 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.448 |
| 99 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.693 |
| 100 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 208 |
| 101 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.618 |
| 102 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.508 |
| 103 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.712 |
| 104 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 283 |
| 105 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.544 |
| 106 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.373 |
| 107 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.670 |
| 108 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/dmsp-like-original-pw.json` | 160 |
| 109 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.546 |
| 110 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.417 |
| 111 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.653 |
| 112 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 208 |
| 113 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.529 |
| 114 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.405 |
| 115 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.624 |
| 116 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 283 |
| 117 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.186 |
| 118 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.024 |
| 119 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.334 |
| 120 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 158 |
| 121 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.317 |
| 122 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.088 |
| 123 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.514 |
| 124 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/dmsp-like-original-pw.json` | 92 |
| 125 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.321 |
| 126 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.148 |
| 127 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.471 |
| 128 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 158 |
| 129 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.029 |
| 130 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | −0.197 |
| 131 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.254 |
| 132 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/dmsp-like-original-pw.json` | 92 |
| 133 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | −0.200 |
| 134 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | −0.351 |
| 135 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | −0.018 |
| 136 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` | `evaluation/results/dmsp-like-original-pw.json` | 158 |
| 137 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.307 |
| 138 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.153 |
| 139 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.433 |
| 140 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 206 |
| 141 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.384 |
| 142 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | 0.236 |
| 143 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.501 |
| 144 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 206 |
| 145 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | −0.053 |
| 146 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` | `evaluation/results/dmsp-like-original-pw.json` | −0.196 |
| 147 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` | `evaluation/results/dmsp-like-original-pw.json` | 0.090 |
| 148 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` | `evaluation/results/dmsp-like-original-pw.json` | 206 |
| 149 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/dmsp-like-original-pw.json` | n/a |
| 150 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/dmsp-like-original-pw.json` | +0.45 |
| 151 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/dmsp-like-original-pw.json` | +0.32 |
| 152 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/dmsp-like-original-pw.json` | −0.16 |
| 153 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/dmsp-like-original-pw.json` | −0.19 |
| 154 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/dmsp-like-original-pw.json` | n/a |
| 155 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/dmsp-like-original-pw.json` | 1.8 |
| 156 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/dmsp-like-original-pw.json` | 1.2 |
| 157 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/dmsp-like-original-pw.json` | −1.1 |
| 158 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/dmsp-like-original-pw.json` | −3.0 |
| 159 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/dmsp-like-original-pw.json` | n/a |
| 160 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | n/a |
| 161 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | 0.258 |
| 162 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | 0.323 |
| 163 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | 0.323 |
| 164 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | 0.129 |
| 165 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/dmsp-like-original-pw.json` | n/a |
| 166 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/dmsp-like-original-pw.json` | 0.10 |
| 167 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/dmsp-like-original-pw.json` | 0.27 |
| 168 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/dmsp-like-original-pw.json` | 30 |
| 169 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.46 |
| 170 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.58 |
| 171 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.63 |
| 172 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.70 |
| 173 | QUALITY.md | computed | `zero_share` | dataset files | 44.5 % |
| 174 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 175 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 176 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 177 | CHANGELOG.md | quoted | `dmsp-like/pw/median_abs` | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 178 | CHANGELOG.md | quoted | `dmsp-like/pw/share_abs_gt_0.10` | `pipelines/originals/results/regression_vs_legacy.json` | 8.3 % |
| 179 | CHANGELOG.md | quoted | `dmsp-like/pw/n` | `pipelines/originals/results/regression_vs_legacy.json` | 6,283 |
| 180 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 181 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 182 | EXERCISES.md | computed | `zero_share` | dataset files | 44.5 % |
| 183 | EXERCISES.md | computed | `always_lit` | dataset files | 86 |
| 184 | EXERCISES.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 185 | EXERCISES.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 186 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 187 | EXERCISES.md | computed | `max:2024` | dataset files | 227.27 |
| 188 | EXERCISES.md | computed | `median:2024` | dataset files | 0.864 |
| 189 | EXERCISES.md | computed | `dlog_n:2014:2024` | dataset files | 200 |
| 190 | EXERCISES.md | computed | `dlog_median:2014:2024` | dataset files | +0.744 |
| 191 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 192 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.45 |
| 193 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.32 |
| 194 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | dataset files | −0.16 |
| 195 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | dataset files | −0.19 |
| 196 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.205 |
| 197 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.043 |
| 198 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | 0.000 |
| 199 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.079 |
| 200 | EXERCISES.md | computed | `tv_mad:2020` | dataset files | 0.003 |
| 201 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-original-pw.json` | 0.627 |
| 202 | AUDIT.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 203 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 204 | AUDIT.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 205 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 206 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 207 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 208 | AUDIT.md | quoted | `results/dmsp-like-original-pw/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
