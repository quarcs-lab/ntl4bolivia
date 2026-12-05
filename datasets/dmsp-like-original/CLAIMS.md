# Claims register: DMSP-like, original (NTL4Bolivia 2.0)

`dmsp-like-original` · NTL4Bolivia 2.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-original`. The machine-readable list is
`validation/claims.json`. 434 claims.

Every number of 1.0's documents is also reproduced by the 2.0 files (`pipelines/docs/check_v1_claims.py`).

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` |  | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 3 | README.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 51.6 % |
| 4 | README.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 28.9 % |
| 5 | README.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 6 | README.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 52.0 % |
| 7 | README.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 29.5 % |
| 8 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.675 |
| 9 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.594 |
| 10 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.739 |
| 11 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 12 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.526 |
| 13 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.700 |
| 14 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.149 |
| 15 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.051 |
| 16 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.236 |
| 17 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.131 |
| 18 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.037 |
| 19 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.222 |
| 20 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.195 |
| 21 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.107 |
| 22 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.273 |
| 23 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.212 |
| 24 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.116 |
| 25 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.297 |
| 26 | README.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | passes |
| 27 | README.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | passes |
| 28 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 29 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 30 | README.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 44.0 % |
| 31 | README.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 44.5 % |
| 32 | README.md | computed | `dlog_median:2013:2014:1` | `ntl_mean` | dataset files | – |
| 33 | README.md | computed | `dlog_median:2013:2014:5` | `ntl_mean` | dataset files | −0.10 |
| 34 | README.md | computed | `dlog_median:2013:2014:1` | `ntl_pw` | dataset files | – |
| 35 | README.md | computed | `dlog_median:2013:2014:5` | `ntl_pw` | dataset files | −0.19 |
| 36 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 11,319 |
| 37 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 38 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_mean` | dataset files | 58 |
| 39 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean` | dataset files | 88 |
| 40 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 41 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_pw` | dataset files | 60 |
| 42 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw` | dataset files | 86 |
| 43 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 98 % |
| 44 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 91 % |
| 45 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 73 % |
| 46 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 60 % |
| 47 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:1` | `ntl_mean` | dataset files | – |
| 48 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:2` | `ntl_mean` | dataset files | +0.83 |
| 49 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:3` | `ntl_mean` | dataset files | +0.41 |
| 50 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:4` | `ntl_mean` | dataset files | +0.06 |
| 51 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:5` | `ntl_mean` | dataset files | −0.10 |
| 52 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:1` | `ntl_mean` | dataset files | 0 |
| 53 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:2` | `ntl_mean` | dataset files | 13 |
| 54 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:3` | `ntl_mean` | dataset files | 45 |
| 55 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:4` | `ntl_mean` | dataset files | 61 |
| 56 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:5` | `ntl_mean` | dataset files | 68 |
| 57 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:1` | `ntl_pw` | dataset files | – |
| 58 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:2` | `ntl_pw` | dataset files | +0.45 |
| 59 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:3` | `ntl_pw` | dataset files | +0.32 |
| 60 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:4` | `ntl_pw` | dataset files | −0.16 |
| 61 | DATA_GUIDE.md | computed | `dlog_median:2013:2014:5` | `ntl_pw` | dataset files | −0.19 |
| 62 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:1` | `ntl_pw` | dataset files | 0 |
| 63 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:2` | `ntl_pw` | dataset files | 12 |
| 64 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:3` | `ntl_pw` | dataset files | 44 |
| 65 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:4` | `ntl_pw` | dataset files | 61 |
| 66 | DATA_GUIDE.md | computed | `dlog_n:2013:2014:5` | `ntl_pw` | dataset files | 68 |
| 67 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | passes |
| 68 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 69 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | passes |
| 70 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 71 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 51.6 % |
| 72 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 28.9 % |
| 73 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_mean` | dataset files | 203 |
| 74 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_mean` | dataset files | 94 |
| 75 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 52.0 % |
| 76 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 29.5 % |
| 77 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_pw` | dataset files | 200 |
| 78 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_pw` | dataset files | 92 |
| 79 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.28 |
| 80 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.09 |
| 81 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | 0.00 |
| 82 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.09 |
| 83 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.20 |
| 84 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.04 |
| 85 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | 0.00 |
| 86 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.08 |
| 87 | DATA_GUIDE.md | computed | `tv_mad:2015` |  | dataset files | 0.005 |
| 88 | DATA_GUIDE.md | computed | `tv_mad:2020` |  | dataset files | 0.003 |
| 89 | DATA_GUIDE.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 90 | DATA_GUIDE.md | computed | `mask_flag_unit_years` |  | dataset files | 134 |
| 91 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 92 | DATA_GUIDE.md | computed | `n_px_min` |  | dataset files | 14 |
| 93 | DATA_GUIDE.md | computed | `n_px_min_unit` |  | dataset files | Tito Yupanqui |
| 94 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 95 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 96 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.806 |
| 97 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 98 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 99 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.806 |
| 100 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.14 |
| 101 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.129 |
| 102 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.31 |
| 103 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.032 |
| 104 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.20 |
| 105 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −2.4 |
| 106 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.097 |
| 107 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.11 |
| 108 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.5 |
| 109 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.290 |
| 110 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.25 |
| 111 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.161 |
| 112 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.23 |
| 113 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −3.3 |
| 114 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.129 |
| 115 | METHODS.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 116 | METHODS.md | quoted | `30s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 117 | METHODS.md | quoted | `30s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 118 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 119 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 120 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 121 | METHODS.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 122 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 123 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 124 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 125 | METHODS.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 126 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.675 |
| 127 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 128 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.149 |
| 129 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.131 |
| 130 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | passes |
| 131 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 132 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.195 |
| 133 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | passes |
| 134 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 135 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.212 |
| 136 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 137 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 44.0 % |
| 138 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 99 % |
| 139 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 86 % |
| 140 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 54 % |
| 141 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 17 % |
| 142 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 2 % |
| 143 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 87 % |
| 144 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 43 % |
| 145 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 11 % |
| 146 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 3 % |
| 147 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0 % |
| 148 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 44.5 % |
| 149 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 99 % |
| 150 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 86 % |
| 151 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 55 % |
| 152 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 17 % |
| 153 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 2 % |
| 154 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 88 % |
| 155 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 43 % |
| 156 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 12 % |
| 157 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 3 % |
| 158 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0 % |
| 159 | QUALITY.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 160 | QUALITY.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 161 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 162 | QUALITY.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 163 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.680 |
| 164 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.561 |
| 165 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.772 |
| 166 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 167 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.685 |
| 168 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.554 |
| 169 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.783 |
| 170 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 171 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.632 |
| 172 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.518 |
| 173 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.725 |
| 174 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 175 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.703 |
| 176 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.571 |
| 177 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.797 |
| 178 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 179 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 180 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.546 |
| 181 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.757 |
| 182 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 183 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.566 |
| 184 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.452 |
| 185 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.660 |
| 186 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 187 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.559 |
| 188 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.429 |
| 189 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 190 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 191 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.560 |
| 192 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.437 |
| 193 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.668 |
| 194 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 195 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.768 |
| 196 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.657 |
| 197 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.844 |
| 198 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 199 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.806 |
| 200 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.723 |
| 201 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.859 |
| 202 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 203 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.799 |
| 204 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.726 |
| 205 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.849 |
| 206 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 207 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.211 |
| 208 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.044 |
| 209 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.357 |
| 210 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 211 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.284 |
| 212 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.056 |
| 213 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.464 |
| 214 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 94 |
| 215 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.331 |
| 216 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.159 |
| 217 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.472 |
| 218 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 219 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.058 |
| 220 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.184 |
| 221 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.297 |
| 222 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 94 |
| 223 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.138 |
| 224 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.277 |
| 225 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.035 |
| 226 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 227 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.278 |
| 228 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.118 |
| 229 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.403 |
| 230 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 231 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.334 |
| 232 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.195 |
| 233 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.442 |
| 234 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 235 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.027 |
| 236 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.152 |
| 237 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.115 |
| 238 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 239 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.745 |
| 240 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.620 |
| 241 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.828 |
| 242 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 243 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.721 |
| 244 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.591 |
| 245 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.815 |
| 246 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 247 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.752 |
| 248 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.660 |
| 249 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.821 |
| 250 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 251 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.663 |
| 252 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.518 |
| 253 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.759 |
| 254 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 255 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 256 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.481 |
| 257 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.723 |
| 258 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 259 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.574 |
| 260 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.449 |
| 261 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.671 |
| 262 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 263 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.582 |
| 264 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.448 |
| 265 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.693 |
| 266 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 267 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.618 |
| 268 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.508 |
| 269 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.712 |
| 270 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 271 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.544 |
| 272 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.373 |
| 273 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.670 |
| 274 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 275 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.546 |
| 276 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.417 |
| 277 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.653 |
| 278 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 279 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.529 |
| 280 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.405 |
| 281 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.624 |
| 282 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 283 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.186 |
| 284 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.024 |
| 285 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.334 |
| 286 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 287 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.317 |
| 288 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.088 |
| 289 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.514 |
| 290 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 92 |
| 291 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.321 |
| 292 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.148 |
| 293 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.471 |
| 294 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 295 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.029 |
| 296 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.197 |
| 297 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.254 |
| 298 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 92 |
| 299 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.200 |
| 300 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.351 |
| 301 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.018 |
| 302 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 303 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.307 |
| 304 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.153 |
| 305 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.433 |
| 306 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 307 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.384 |
| 308 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.236 |
| 309 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.501 |
| 310 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 311 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.053 |
| 312 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.196 |
| 313 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.090 |
| 314 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 315 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 316 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.83 |
| 317 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.41 |
| 318 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.06 |
| 319 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.10 |
| 320 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 321 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 3.0 |
| 322 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 1.3 |
| 323 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.1 |
| 324 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −1.9 |
| 325 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 326 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 327 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.097 |
| 328 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.290 |
| 329 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.935 |
| 330 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.161 |
| 331 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 332 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 333 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | +0.45 |
| 334 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | +0.32 |
| 335 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.16 |
| 336 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.19 |
| 337 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 338 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 1.8 |
| 339 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 1.2 |
| 340 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −1.1 |
| 341 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −3.0 |
| 342 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 343 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 344 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.258 |
| 345 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.323 |
| 346 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.323 |
| 347 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.129 |
| 348 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 349 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 350 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.20 |
| 351 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 30 |
| 352 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 353 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.27 |
| 354 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 30 |
| 355 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.61 |
| 356 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.62 |
| 357 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.70 |
| 358 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.81 |
| 359 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.46 |
| 360 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.58 |
| 361 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.63 |
| 362 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.70 |
| 363 | QUALITY.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 364 | QUALITY.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 365 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 366 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 367 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 368 | CHANGELOG.md | quoted | `dmsp-like/pw/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 369 | CHANGELOG.md | quoted | `dmsp-like/pw/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.3 % |
| 370 | CHANGELOG.md | quoted | `dmsp-like/pw/n` |  | `pipelines/originals/results/regression_vs_legacy.json` | 6,283 |
| 371 | CHANGELOG.md | quoted | `dmsp-like/total/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 372 | CHANGELOG.md | quoted | `dmsp-like/total/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 7.3 % |
| 373 | CHANGELOG.md | quoted | `dmsp-like/boundary/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0029 |
| 374 | CHANGELOG.md | quoted | `dmsp-like/mask/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0e+00 |
| 375 | CHANGELOG.md | quoted | `dmsp-like/units_with_masked_pixels_2013` |  | `pipelines/originals/results/regression_vs_legacy.json` | 95 |
| 376 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 377 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 378 | EXERCISES.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 379 | EXERCISES.md | computed | `always_lit` | `ntl_mean` | dataset files | 88 |
| 380 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 51.6 % |
| 381 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 28.9 % |
| 382 | EXERCISES.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 383 | EXERCISES.md | computed | `always_lit` | `ntl_pw` | dataset files | 86 |
| 384 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 52.0 % |
| 385 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 29.5 % |
| 386 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean` | dataset files | El Alto |
| 387 | EXERCISES.md | computed | `max:2024` | `ntl_mean` | dataset files | 108.16 |
| 388 | EXERCISES.md | computed | `median:2024` | `ntl_mean` | dataset files | 0.040 |
| 389 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw` | dataset files | El Alto |
| 390 | EXERCISES.md | computed | `max:2024` | `ntl_pw` | dataset files | 227.27 |
| 391 | EXERCISES.md | computed | `median:2024` | `ntl_pw` | dataset files | 0.864 |
| 392 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_mean` | dataset files | 203 |
| 393 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_mean` | dataset files | +1.072 |
| 394 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_pw` | dataset files | 200 |
| 395 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_pw` | dataset files | +0.744 |
| 396 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_mean` | dataset files | – |
| 397 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_mean` | dataset files | +0.83 |
| 398 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_mean` | dataset files | +0.41 |
| 399 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_mean` | dataset files | +0.06 |
| 400 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_mean` | dataset files | −0.10 |
| 401 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_pw` | dataset files | – |
| 402 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_pw` | dataset files | +0.45 |
| 403 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_pw` | dataset files | +0.32 |
| 404 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_pw` | dataset files | −0.16 |
| 405 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_pw` | dataset files | −0.19 |
| 406 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.280 |
| 407 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.086 |
| 408 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | −0.001 |
| 409 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.091 |
| 410 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.205 |
| 411 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.043 |
| 412 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | 0.000 |
| 413 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.079 |
| 414 | EXERCISES.md | computed | `tv_mad:2020` |  | dataset files | 0.003 |
| 415 | EXERCISES.md | computed | `mask_flag_unit_years` |  | dataset files | 134 |
| 416 | EXERCISES.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 417 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max` | dataset files | 0.855 |
| 418 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99` | dataset files | 0.951 |
| 419 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90` | dataset files | 0.977 |
| 420 | EXERCISES.md | computed | `national:2014` | `pop_share_lit` | dataset files | 71.5 % |
| 421 | EXERCISES.md | computed | `national:2024` | `pop_share_lit` | dataset files | 77.6 % |
| 422 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 423 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 424 | AUDIT.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 425 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 426 | AUDIT.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 427 | AUDIT.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 428 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 429 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 430 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 431 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 432 | AUDIT.md | quoted | `results/dmsp-like-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 433 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 434 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
