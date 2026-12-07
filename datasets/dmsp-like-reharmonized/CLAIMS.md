# Claims register: DMSP-like, reharmonized (NTL4Bolivia 2.2)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 689 claims.

Every number of 1.0's documents is also reproduced by the 2.2 files (`pipelines/docs/check_v1_claims.py`).

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` |  | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 3 | README.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 4 | README.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 5 | README.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 6 | README.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 7 | README.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 8 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.664 |
| 9 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.579 |
| 10 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.729 |
| 11 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.623 |
| 12 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.523 |
| 13 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.697 |
| 14 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.149 |
| 15 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.051 |
| 16 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.236 |
| 17 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.131 |
| 18 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.037 |
| 19 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.222 |
| 20 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.198 |
| 21 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.111 |
| 22 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.278 |
| 23 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.192 |
| 24 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.102 |
| 25 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.275 |
| 26 | README.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 27 | README.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 28 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 29 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 30 | README.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 44.0 % |
| 31 | README.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 44.5 % |
| 32 | README.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.071 |
| 33 | README.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.135 |
| 34 | README.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.059 |
| 35 | README.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.098 |
| 36 | README.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 93.6 % |
| 37 | README.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.2 % |
| 38 | README.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 39 | README.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 40 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 11,319 |
| 41 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 42 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_mean_rh` | dataset files | 58 |
| 43 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 88 |
| 44 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 45 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_pw_rh` | dataset files | 60 |
| 46 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 86 |
| 47 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 9.84 |
| 48 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.34 |
| 49 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 25.59 |
| 50 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.26 |
| 51 | DATA_GUIDE.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 52 | DATA_GUIDE.md | quoted | `land_gini/dmsp-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 53 | DATA_GUIDE.md | quoted | `correlations/ntl_gini~ntl_mean/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | −0.91 |
| 54 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 98 % |
| 55 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 91 % |
| 56 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 73 % |
| 57 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 60 % |
| 58 | DATA_GUIDE.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 59 | DATA_GUIDE.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 60 | DATA_GUIDE.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 61 | DATA_GUIDE.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 62 | DATA_GUIDE.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 63 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 9.82 |
| 64 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.23 |
| 65 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.65 |
| 66 | DATA_GUIDE.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 67 | DATA_GUIDE.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 68 | DATA_GUIDE.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 69 | DATA_GUIDE.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 70 | DATA_GUIDE.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 71 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 25.59 |
| 72 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 2.29 |
| 73 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.56 |
| 74 | DATA_GUIDE.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 75 | DATA_GUIDE.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 76 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 77 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 78 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 79 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 80 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 81 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 82 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_mean_rh` | dataset files | 203 |
| 83 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_mean_rh` | dataset files | 94 |
| 84 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 85 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 86 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_pw_rh` | dataset files | 200 |
| 87 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_pw_rh` | dataset files | 92 |
| 88 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 3,895 |
| 89 | DATA_GUIDE.md | computed | `dark_units` | `ntl_mean_rh` | dataset files | 254 |
| 90 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 3,921 |
| 91 | DATA_GUIDE.md | computed | `dark_units` | `ntl_pw_rh` | dataset files | 256 |
| 92 | DATA_GUIDE.md | computed | `adj_median:2017` | `ntl_mean_rh` | dataset files | 0.948 |
| 93 | DATA_GUIDE.md | computed | `adj_median:2024` | `ntl_mean_rh` | dataset files | 0.919 |
| 94 | DATA_GUIDE.md | computed | `adj_median:2017` | `ntl_pw_rh` | dataset files | 0.957 |
| 95 | DATA_GUIDE.md | computed | `adj_median:2024` | `ntl_pw_rh` | dataset files | 0.939 |
| 96 | DATA_GUIDE.md | computed | `adj_one_unit_years` | `ntl_mean_rh` | dataset files | 728 |
| 97 | DATA_GUIDE.md | computed | `adj_one_unit_years` | `ntl_pw_rh` | dataset files | 594 |
| 98 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | `ntl_mean_rh` | dataset files | 108 |
| 99 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | `ntl_pw_rh` | dataset files | 205 |
| 100 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 101 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 102 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.6 |
| 103 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.516 |
| 104 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 105 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 106 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 107 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.6 |
| 108 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.548 |
| 109 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 110 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 111 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.05 |
| 112 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −7.6 |
| 113 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.290 |
| 114 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.14 |
| 115 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.21 |
| 116 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −90.0 |
| 117 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.129 |
| 118 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.31 |
| 119 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.07 |
| 120 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.0 |
| 121 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.258 |
| 122 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.20 |
| 123 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −2.4 |
| 124 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 125 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.5 |
| 126 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.581 |
| 127 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.11 |
| 128 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.5 |
| 129 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 130 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.1 |
| 131 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.581 |
| 132 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.25 |
| 133 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.04 |
| 134 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.8 |
| 135 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.419 |
| 136 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.23 |
| 137 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −3.3 |
| 138 | METHODS.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 139 | METHODS.md | quoted | `30s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 140 | METHODS.md | quoted | `30s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 141 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 142 | METHODS.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 143 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 144 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 145 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/dmsp_like.json` | 0.085191 |
| 146 | METHODS.md | quoted | `results/mean/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 728 |
| 147 | METHODS.md | quoted | `results/mean/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 108 |
| 148 | METHODS.md | quoted | `results/mean/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 149 | METHODS.md | quoted | `results/pw/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 594 |
| 150 | METHODS.md | quoted | `results/pw/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 205 |
| 151 | METHODS.md | quoted | `results/pw/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 152 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 153 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 154 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.272 |
| 155 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 156 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.136 |
| 157 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 158 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 159 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 160 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.031 |
| 161 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.023 |
| 162 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 93.6 % |
| 163 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 164 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 165 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 166 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 167 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 168 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 169 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.230 |
| 170 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.118 |
| 171 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.088 |
| 172 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 173 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 174 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.035 |
| 175 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.030 |
| 176 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.020 |
| 177 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 178 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 179 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 180 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 181 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 182 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 188 |
| 183 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 184 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 185 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 186 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 187 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 188 | METHODS.md | quoted | `results/dmsp-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 197 |
| 189 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 191 |
| 190 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 191 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 192 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 193 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 194 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 195 | METHODS.md | quoted | `results/dmsp-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 194 |
| 196 | METHODS.md | quoted | `results/dmsp-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 197 | METHODS.md | quoted | `results/dmsp-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 198 | METHODS.md | quoted | `results/dmsp-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.068 |
| 199 | METHODS.md | quoted | `results/dmsp-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.067 |
| 200 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.6313 |
| 201 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3161 |
| 202 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.1209 |
| 203 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0336 |
| 204 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.2969 |
| 205 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.4637 |
| 206 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0979 |
| 207 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0190 |
| 208 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 1.167 |
| 209 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 1.166 |
| 210 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.410 |
| 211 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.254 |
| 212 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.148 |
| 213 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 0.82 |
| 214 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 0.82 |
| 215 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 1.15 |
| 216 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.88 |
| 217 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.84 |
| 218 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 1.654 |
| 219 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 1.654 |
| 220 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.423 |
| 221 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.228 |
| 222 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.118 |
| 223 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 1.01 |
| 224 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 1.01 |
| 225 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.02 |
| 226 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 0.72 |
| 227 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 0.76 |
| 228 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 3,895 |
| 229 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 3,921 |
| 230 | METHODS.md | quoted | `results/dmsp-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.871 |
| 231 | METHODS.md | quoted | `results/dmsp-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.461 |
| 232 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/units_masked` |  | `pipelines/reharmonize/results/r3_identification.json` | 34 |
| 233 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.041 |
| 234 | METHODS.md | quoted | `results/dmsp-like/pw/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.008 |
| 235 | METHODS.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 236 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 237 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 238 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 239 | METHODS.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 240 | METHODS.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 241 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 242 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 243 | METHODS.md | quoted | `max of results/dmsp-like/identity/*` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.1e-12 |
| 244 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 245 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 246 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 1.5e-14 |
| 247 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 248 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 249 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 250 | INEQUALITY.md | computed | `median:2024` | `ntl_gini_rh` | dataset files | 0.972 |
| 251 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.121 |
| 252 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.546 |
| 253 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.667 |
| 254 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.819 |
| 255 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.301 |
| 256 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 1.121 |
| 257 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 258 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini_rh` | dataset files | −0.95 |
| 259 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi_rh` | dataset files | −0.95 |
| 260 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.41 |
| 261 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini_rh` | dataset files | 0.818 |
| 262 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_rh` | dataset files | 0.677 |
| 263 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini_rh` | dataset files | 0.624 |
| 264 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.622 |
| 265 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini_lit_rh` | dataset files | 0.250 |
| 266 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit_rh` | dataset files | 0.199 |
| 267 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini_lit_rh` | dataset files | 0.173 |
| 268 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.168 |
| 269 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini_rh` | dataset files | 0.927 |
| 270 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_rh` | dataset files | 0.867 |
| 271 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini_rh` | dataset files | 0.839 |
| 272 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_rh` | dataset files | 0.860 |
| 273 | INEQUALITY.md | computed | `median:1992` | `ntl_nldi_rh` | dataset files | 0.843 |
| 274 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi_rh` | dataset files | 0.612 |
| 275 | INEQUALITY.md | computed | `median:2014` | `ntl_nldi_rh` | dataset files | 0.445 |
| 276 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi_rh` | dataset files | 0.417 |
| 277 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini_lit_rh` | dataset files | 0.574 |
| 278 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit_rh` | dataset files | 0.621 |
| 279 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini_lit_rh` | dataset files | 0.594 |
| 280 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit_rh` | dataset files | 0.663 |
| 281 | INEQUALITY.md | computed | `median:1992` | `n_clusters_lit_rh` | dataset files | 0 |
| 282 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit_rh` | dataset files | 1 |
| 283 | INEQUALITY.md | computed | `median:2014` | `n_clusters_lit_rh` | dataset files | 1 |
| 284 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit_rh` | dataset files | 1 |
| 285 | INEQUALITY.md | computed | `median:1992` | `moran_i_rh` | dataset files | 0.684 |
| 286 | INEQUALITY.md | computed | `median:2013` | `moran_i_rh` | dataset files | 0.791 |
| 287 | INEQUALITY.md | computed | `median:2014` | `moran_i_rh` | dataset files | 0.818 |
| 288 | INEQUALITY.md | computed | `median:2024` | `moran_i_rh` | dataset files | 0.838 |
| 289 | INEQUALITY.md | computed | `median:1992` | `sett_gini_rh` | dataset files | 0.477 |
| 290 | INEQUALITY.md | computed | `median:2013` | `sett_gini_rh` | dataset files | 0.476 |
| 291 | INEQUALITY.md | computed | `median:2014` | `sett_gini_rh` | dataset files | 0.468 |
| 292 | INEQUALITY.md | computed | `median:2024` | `sett_gini_rh` | dataset files | 0.489 |
| 293 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.664 |
| 294 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.623 |
| 295 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.149 |
| 296 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.131 |
| 297 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 298 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 299 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.198 |
| 300 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 301 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 302 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.192 |
| 303 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 304 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 44.0 % |
| 305 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 99 % |
| 306 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 86 % |
| 307 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 54 % |
| 308 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 17 % |
| 309 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2 % |
| 310 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 87 % |
| 311 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 43 % |
| 312 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 11 % |
| 313 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 3 % |
| 314 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0 % |
| 315 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 44.5 % |
| 316 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 99 % |
| 317 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 86 % |
| 318 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 55 % |
| 319 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 17 % |
| 320 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 2 % |
| 321 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 88 % |
| 322 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 43 % |
| 323 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 12 % |
| 324 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 3 % |
| 325 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0 % |
| 326 | QUALITY.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 327 | QUALITY.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 328 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 329 | QUALITY.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 330 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 331 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 332 | QUALITY.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 333 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.654 |
| 334 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.531 |
| 335 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.750 |
| 336 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 337 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.663 |
| 338 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 339 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.762 |
| 340 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 341 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.640 |
| 342 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 343 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.732 |
| 344 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 345 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.682 |
| 346 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.540 |
| 347 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.782 |
| 348 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 349 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 350 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.530 |
| 351 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.747 |
| 352 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 353 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 354 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.451 |
| 355 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.662 |
| 356 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 357 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.532 |
| 358 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.398 |
| 359 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.651 |
| 360 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 361 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 362 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.445 |
| 363 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.673 |
| 364 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 365 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.755 |
| 366 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.632 |
| 367 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.839 |
| 368 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 369 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.796 |
| 370 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.704 |
| 371 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.854 |
| 372 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 373 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.785 |
| 374 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.709 |
| 375 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.837 |
| 376 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 377 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.211 |
| 378 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.044 |
| 379 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.357 |
| 380 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 381 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.284 |
| 382 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.056 |
| 383 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.464 |
| 384 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 385 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.331 |
| 386 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.159 |
| 387 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.472 |
| 388 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 389 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.058 |
| 390 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.184 |
| 391 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.297 |
| 392 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 393 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.138 |
| 394 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.277 |
| 395 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.035 |
| 396 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 397 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.287 |
| 398 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.128 |
| 399 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.411 |
| 400 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 401 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.303 |
| 402 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.169 |
| 403 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.414 |
| 404 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 405 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.004 |
| 406 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.124 |
| 407 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.153 |
| 408 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 409 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.736 |
| 410 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.612 |
| 411 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 412 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 413 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.700 |
| 414 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.565 |
| 415 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.797 |
| 416 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 417 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.751 |
| 418 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.659 |
| 419 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 420 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 421 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.661 |
| 422 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.517 |
| 423 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.761 |
| 424 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 425 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 426 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.483 |
| 427 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.728 |
| 428 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 429 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.572 |
| 430 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.446 |
| 431 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.670 |
| 432 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 433 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.554 |
| 434 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.412 |
| 435 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.672 |
| 436 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 437 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.619 |
| 438 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.511 |
| 439 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.713 |
| 440 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 441 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 442 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.375 |
| 443 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.674 |
| 444 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 445 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.551 |
| 446 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 447 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.658 |
| 448 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 449 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.526 |
| 450 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.402 |
| 451 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.620 |
| 452 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 453 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.186 |
| 454 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.024 |
| 455 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.334 |
| 456 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 457 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.317 |
| 458 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.088 |
| 459 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.514 |
| 460 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 461 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.321 |
| 462 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.148 |
| 463 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.471 |
| 464 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 465 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.029 |
| 466 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.197 |
| 467 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.254 |
| 468 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 469 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.200 |
| 470 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.351 |
| 471 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.018 |
| 472 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 473 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.277 |
| 474 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.110 |
| 475 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.416 |
| 476 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 477 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.382 |
| 478 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.237 |
| 479 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.497 |
| 480 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 481 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.083 |
| 482 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.219 |
| 483 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.069 |
| 484 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 485 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 486 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.73 |
| 487 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.18 |
| 488 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.12 |
| 489 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.09 |
| 490 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 491 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2.6 |
| 492 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.3 |
| 493 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.2 |
| 494 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.7 |
| 495 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 496 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 497 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.097 |
| 498 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.806 |
| 499 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.774 |
| 500 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.516 |
| 501 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 502 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 503 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.30 |
| 504 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.28 |
| 505 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.08 |
| 506 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.09 |
| 507 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 508 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 509 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 510 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.1 |
| 511 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.6 |
| 512 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 513 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 514 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 515 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.355 |
| 516 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.903 |
| 517 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 518 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 519 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 520 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.20 |
| 521 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 30 |
| 522 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 523 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.27 |
| 524 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 30 |
| 525 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.61 |
| 526 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.59 |
| 527 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.64 |
| 528 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.83 |
| 529 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.46 |
| 530 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.51 |
| 531 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.44 |
| 532 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.72 |
| 533 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.071 |
| 534 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.135 |
| 535 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 93.6 % |
| 536 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.6 % |
| 537 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 538 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.2 % |
| 539 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 540 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.032 |
| 541 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.059 |
| 542 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.098 |
| 543 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 544 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.9 % |
| 545 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.5 % |
| 546 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.2 % |
| 547 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 548 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.014 |
| 549 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 550 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 551 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 69 |
| 552 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 69 |
| 553 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 554 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 555 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 556 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 557 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 558 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 559 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 560 | DECISIONS.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 561 | DECISIONS.md | quoted | `restates/ntl_p99/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 562 | DECISIONS.md | quoted | `restates/ntl_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.93 |
| 563 | DECISIONS.md | quoted | `restates/share_lit/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 564 | DECISIONS.md | quoted | `restates/ntl_pw_p90/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 565 | DECISIONS.md | quoted | `restates/ntl_pw_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.95 |
| 566 | DECISIONS.md | quoted | `land_gini/viirs-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 567 | DECISIONS.md | quoted | `correlations/ntl_gini~ntl_mean/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.89 |
| 568 | DECISIONS.md | quoted | `correlations/ntl_cv~ntl_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.96 |
| 569 | DECISIONS.md | quoted | `restates/ntl_pw_top10/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 570 | DECISIONS.md | quoted | `restates/ntl_pw_theil/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 1.00 |
| 571 | DECISIONS.md | quoted | `correlations/ntl_pw_gini_lit~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | +0.20 |
| 572 | DECISIONS.md | quoted | `correlations/ntl_pw_gini~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.92 |
| 573 | DECISIONS.md | quoted | `correlations/ntl_lpp_gini~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.87 |
| 574 | DECISIONS.md | quoted | `correlations/primacy_light~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.45 |
| 575 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.378 |
| 576 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.668 |
| 577 | CHANGELOG.md | quoted | `results/dmsp-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 188 |
| 578 | CHANGELOG.md | quoted | `results/dmsp-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 191 |
| 579 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.991 |
| 580 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.987 |
| 581 | CHANGELOG.md | quoted | `results/dmsp-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.244 |
| 582 | CHANGELOG.md | quoted | `results/dmsp-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.172 |
| 583 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.167 |
| 584 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.092 |
| 585 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.654 |
| 586 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.997 |
| 587 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 588 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 589 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 590 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 88 |
| 591 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 592 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 593 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 594 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 86 |
| 595 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 596 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 597 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 598 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 107.87 |
| 599 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.036 |
| 600 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | El Alto |
| 601 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 226.92 |
| 602 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 0.745 |
| 603 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_mean_rh` | dataset files | 203 |
| 604 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_mean_rh` | dataset files | +0.929 |
| 605 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_pw_rh` | dataset files | 200 |
| 606 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_pw_rh` | dataset files | +0.674 |
| 607 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_mean_rh` | dataset files | – |
| 608 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_mean_rh` | dataset files | +0.73 |
| 609 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_mean_rh` | dataset files | +0.18 |
| 610 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_mean_rh` | dataset files | +0.12 |
| 611 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_mean_rh` | dataset files | +0.09 |
| 612 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_pw_rh` | dataset files | – |
| 613 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_pw_rh` | dataset files | +0.30 |
| 614 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_pw_rh` | dataset files | +0.28 |
| 615 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_pw_rh` | dataset files | +0.08 |
| 616 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_pw_rh` | dataset files | +0.09 |
| 617 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.221 |
| 618 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.058 |
| 619 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | −0.001 |
| 620 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.091 |
| 621 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | −0.087 |
| 622 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | +0.025 |
| 623 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | 0.000 |
| 624 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.079 |
| 625 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 626 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 627 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 628 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 629 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 630 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 9.84 |
| 631 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 9.82 |
| 632 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.23 |
| 633 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.65 |
| 634 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.34 |
| 635 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 636 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 637 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 638 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 639 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 640 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 25.59 |
| 641 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 25.59 |
| 642 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 2.29 |
| 643 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.56 |
| 644 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.26 |
| 645 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_max_rh` | dataset files | −0.21 |
| 646 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_mean_rh` | dataset files | +0.11 |
| 647 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.864 |
| 648 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.948 |
| 649 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 650 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 651 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 652 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.622 |
| 653 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 654 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.168 |
| 655 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.41 |
| 656 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.121 |
| 657 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.546 |
| 658 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.667 |
| 659 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.819 |
| 660 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.301 |
| 661 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 1.121 |
| 662 | AUDIT.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 663 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 664 | AUDIT.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 665 | AUDIT.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 666 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 667 | AUDIT.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 668 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 669 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 670 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 671 | AUDIT.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 672 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 673 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 674 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 675 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 676 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 677 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 678 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 679 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 680 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 681 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 682 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 683 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 684 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 685 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 686 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 687 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 688 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 689 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
