# Claims register: DMSP-like, reharmonized (NTL4Bolivia 2.0)

`dmsp-like-reharmonized` · NTL4Bolivia 2.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 613 claims.

Every number of 1.0's documents is also reproduced by the 2.0 files (`pipelines/docs/check_v1_claims.py`).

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
| 51 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 98 % |
| 52 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 91 % |
| 53 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 73 % |
| 54 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/dmsp-like` |  | `pipelines/originals/results/stats_menu.json` | 60 % |
| 55 | DATA_GUIDE.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 56 | DATA_GUIDE.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 57 | DATA_GUIDE.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 58 | DATA_GUIDE.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 59 | DATA_GUIDE.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 60 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 9.82 |
| 61 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.23 |
| 62 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.65 |
| 63 | DATA_GUIDE.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 64 | DATA_GUIDE.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 65 | DATA_GUIDE.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 66 | DATA_GUIDE.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 67 | DATA_GUIDE.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 68 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 25.59 |
| 69 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 2.29 |
| 70 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.56 |
| 71 | DATA_GUIDE.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 72 | DATA_GUIDE.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 73 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 74 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 75 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 76 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 77 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 78 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 79 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_mean_rh` | dataset files | 203 |
| 80 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_mean_rh` | dataset files | 94 |
| 81 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 82 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 83 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | `ntl_pw_rh` | dataset files | 200 |
| 84 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | `ntl_pw_rh` | dataset files | 92 |
| 85 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 3,895 |
| 86 | DATA_GUIDE.md | computed | `dark_units` | `ntl_mean_rh` | dataset files | 254 |
| 87 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 3,921 |
| 88 | DATA_GUIDE.md | computed | `dark_units` | `ntl_pw_rh` | dataset files | 256 |
| 89 | DATA_GUIDE.md | computed | `adj_median:2017` | `ntl_mean_rh` | dataset files | 0.948 |
| 90 | DATA_GUIDE.md | computed | `adj_median:2024` | `ntl_mean_rh` | dataset files | 0.919 |
| 91 | DATA_GUIDE.md | computed | `adj_median:2017` | `ntl_pw_rh` | dataset files | 0.957 |
| 92 | DATA_GUIDE.md | computed | `adj_median:2024` | `ntl_pw_rh` | dataset files | 0.939 |
| 93 | DATA_GUIDE.md | computed | `adj_one_unit_years` | `ntl_mean_rh` | dataset files | 728 |
| 94 | DATA_GUIDE.md | computed | `adj_one_unit_years` | `ntl_pw_rh` | dataset files | 594 |
| 95 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | `ntl_mean_rh` | dataset files | 108 |
| 96 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | `ntl_pw_rh` | dataset files | 205 |
| 97 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 98 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 99 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.6 |
| 100 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.516 |
| 101 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 102 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 103 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 104 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.6 |
| 105 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.548 |
| 106 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 107 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.4 |
| 108 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.05 |
| 109 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −7.6 |
| 110 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.290 |
| 111 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.14 |
| 112 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.21 |
| 113 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −90.0 |
| 114 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.129 |
| 115 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.31 |
| 116 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.07 |
| 117 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.0 |
| 118 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.258 |
| 119 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.20 |
| 120 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −2.4 |
| 121 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 122 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.5 |
| 123 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.581 |
| 124 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.11 |
| 125 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.5 |
| 126 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.01 |
| 127 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.1 |
| 128 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.581 |
| 129 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.25 |
| 130 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.04 |
| 131 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.8 |
| 132 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.419 |
| 133 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.23 |
| 134 | DATA_GUIDE.md | quoted | `results/dmsp-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −3.3 |
| 135 | METHODS.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 136 | METHODS.md | quoted | `30s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 137 | METHODS.md | quoted | `30s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 138 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 139 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 140 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 141 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/dmsp_like.json` | 0.085191 |
| 142 | METHODS.md | quoted | `results/mean/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 728 |
| 143 | METHODS.md | quoted | `results/mean/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 108 |
| 144 | METHODS.md | quoted | `results/mean/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 145 | METHODS.md | quoted | `results/pw/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 594 |
| 146 | METHODS.md | quoted | `results/pw/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 205 |
| 147 | METHODS.md | quoted | `results/pw/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 148 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 149 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 150 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.272 |
| 151 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 152 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.136 |
| 153 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 154 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 155 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 156 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.031 |
| 157 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.023 |
| 158 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 93.6 % |
| 159 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 160 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 161 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 162 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 163 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 164 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 165 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.230 |
| 166 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.118 |
| 167 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.088 |
| 168 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 169 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 170 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.035 |
| 171 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.030 |
| 172 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.020 |
| 173 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 174 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 175 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 176 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 177 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 178 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 188 |
| 179 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 180 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 181 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 182 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 183 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 184 | METHODS.md | quoted | `results/dmsp-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 197 |
| 185 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 191 |
| 186 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 187 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 188 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 189 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 190 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 191 | METHODS.md | quoted | `results/dmsp-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 194 |
| 192 | METHODS.md | quoted | `results/dmsp-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 193 | METHODS.md | quoted | `results/dmsp-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 194 | METHODS.md | quoted | `results/dmsp-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.068 |
| 195 | METHODS.md | quoted | `results/dmsp-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.067 |
| 196 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.6313 |
| 197 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3161 |
| 198 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.1209 |
| 199 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0336 |
| 200 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.2969 |
| 201 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.4637 |
| 202 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0979 |
| 203 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0190 |
| 204 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 1.167 |
| 205 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 1.166 |
| 206 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.410 |
| 207 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.254 |
| 208 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.148 |
| 209 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 0.82 |
| 210 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 0.82 |
| 211 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 1.15 |
| 212 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.88 |
| 213 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.84 |
| 214 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 1.654 |
| 215 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 1.654 |
| 216 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.423 |
| 217 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.228 |
| 218 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.118 |
| 219 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 1.01 |
| 220 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 1.01 |
| 221 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.02 |
| 222 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 0.72 |
| 223 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 0.76 |
| 224 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 3,895 |
| 225 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 3,921 |
| 226 | METHODS.md | quoted | `results/dmsp-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.871 |
| 227 | METHODS.md | quoted | `results/dmsp-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.461 |
| 228 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/units_masked` |  | `pipelines/reharmonize/results/r3_identification.json` | 34 |
| 229 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.041 |
| 230 | METHODS.md | quoted | `results/dmsp-like/pw/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.008 |
| 231 | METHODS.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 232 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 233 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 234 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 235 | METHODS.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 236 | METHODS.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 237 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 238 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 239 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 240 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 241 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 1.5e-14 |
| 242 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 243 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 244 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 245 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.664 |
| 246 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.623 |
| 247 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.149 |
| 248 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.131 |
| 249 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 250 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 251 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.198 |
| 252 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 253 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 254 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.192 |
| 255 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 256 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 44.0 % |
| 257 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 99 % |
| 258 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 86 % |
| 259 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 54 % |
| 260 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 17 % |
| 261 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2 % |
| 262 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 87 % |
| 263 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 43 % |
| 264 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 11 % |
| 265 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 3 % |
| 266 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0 % |
| 267 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 44.5 % |
| 268 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 99 % |
| 269 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 86 % |
| 270 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 55 % |
| 271 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 17 % |
| 272 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 2 % |
| 273 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 88 % |
| 274 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 43 % |
| 275 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 12 % |
| 276 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 3 % |
| 277 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0 % |
| 278 | QUALITY.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 279 | QUALITY.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 280 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 281 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 282 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 283 | QUALITY.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 284 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.654 |
| 285 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.531 |
| 286 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.750 |
| 287 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 288 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.663 |
| 289 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 290 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.762 |
| 291 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 292 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.640 |
| 293 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 294 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.732 |
| 295 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 296 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.682 |
| 297 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.540 |
| 298 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.782 |
| 299 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 300 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 301 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.530 |
| 302 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.747 |
| 303 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 304 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 305 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.451 |
| 306 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.662 |
| 307 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 308 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.532 |
| 309 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.398 |
| 310 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.651 |
| 311 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 312 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 313 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.445 |
| 314 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.673 |
| 315 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 316 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.755 |
| 317 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.632 |
| 318 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.839 |
| 319 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 320 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.796 |
| 321 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.704 |
| 322 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.854 |
| 323 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 324 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.785 |
| 325 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.709 |
| 326 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.837 |
| 327 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 328 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.211 |
| 329 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.044 |
| 330 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.357 |
| 331 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 332 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.284 |
| 333 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.056 |
| 334 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.464 |
| 335 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 336 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.331 |
| 337 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.159 |
| 338 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.472 |
| 339 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 340 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.058 |
| 341 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.184 |
| 342 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.297 |
| 343 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 344 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.138 |
| 345 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.277 |
| 346 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.035 |
| 347 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 348 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.287 |
| 349 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.128 |
| 350 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.411 |
| 351 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 352 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.303 |
| 353 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.169 |
| 354 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.414 |
| 355 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 356 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.004 |
| 357 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.124 |
| 358 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.153 |
| 359 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 360 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.736 |
| 361 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.612 |
| 362 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 363 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 364 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.700 |
| 365 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.565 |
| 366 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.797 |
| 367 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 368 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.751 |
| 369 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.659 |
| 370 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 371 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 372 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.661 |
| 373 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.517 |
| 374 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.761 |
| 375 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 376 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 377 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.483 |
| 378 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.728 |
| 379 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 380 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.572 |
| 381 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.446 |
| 382 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.670 |
| 383 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 384 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.554 |
| 385 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.412 |
| 386 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.672 |
| 387 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 388 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.619 |
| 389 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.511 |
| 390 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.713 |
| 391 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 392 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 393 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.375 |
| 394 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.674 |
| 395 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 396 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.551 |
| 397 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 398 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.658 |
| 399 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 400 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.526 |
| 401 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.402 |
| 402 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.620 |
| 403 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 404 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.186 |
| 405 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.024 |
| 406 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.334 |
| 407 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 408 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.317 |
| 409 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.088 |
| 410 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.514 |
| 411 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 412 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.321 |
| 413 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.148 |
| 414 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.471 |
| 415 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 416 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.029 |
| 417 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.197 |
| 418 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.254 |
| 419 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 420 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.200 |
| 421 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.351 |
| 422 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.018 |
| 423 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 424 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.277 |
| 425 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.110 |
| 426 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.416 |
| 427 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 428 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.382 |
| 429 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.237 |
| 430 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.497 |
| 431 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 432 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.083 |
| 433 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.219 |
| 434 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.069 |
| 435 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 436 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 437 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.73 |
| 438 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.18 |
| 439 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.12 |
| 440 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.09 |
| 441 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 442 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2.6 |
| 443 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.3 |
| 444 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.2 |
| 445 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.7 |
| 446 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 447 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 448 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.097 |
| 449 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.806 |
| 450 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.774 |
| 451 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.516 |
| 452 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 453 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 454 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.30 |
| 455 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.28 |
| 456 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.08 |
| 457 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.09 |
| 458 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 459 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 460 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 461 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.1 |
| 462 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.6 |
| 463 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 464 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 465 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 466 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.355 |
| 467 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.903 |
| 468 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 469 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 470 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 471 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.20 |
| 472 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 30 |
| 473 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 474 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.27 |
| 475 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 30 |
| 476 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.61 |
| 477 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.59 |
| 478 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.64 |
| 479 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.83 |
| 480 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.46 |
| 481 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.51 |
| 482 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.44 |
| 483 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.72 |
| 484 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.071 |
| 485 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.135 |
| 486 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 93.6 % |
| 487 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.6 % |
| 488 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 489 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.2 % |
| 490 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 491 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.032 |
| 492 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.059 |
| 493 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.098 |
| 494 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 495 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.9 % |
| 496 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.5 % |
| 497 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.2 % |
| 498 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 499 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.014 |
| 500 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 501 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 502 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 69 |
| 503 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 69 |
| 504 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 505 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 506 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 507 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 508 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 509 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 510 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.378 |
| 511 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.668 |
| 512 | CHANGELOG.md | quoted | `results/dmsp-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 188 |
| 513 | CHANGELOG.md | quoted | `results/dmsp-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 191 |
| 514 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.991 |
| 515 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.987 |
| 516 | CHANGELOG.md | quoted | `results/dmsp-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.244 |
| 517 | CHANGELOG.md | quoted | `results/dmsp-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.172 |
| 518 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.167 |
| 519 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.092 |
| 520 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.654 |
| 521 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.997 |
| 522 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 523 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 524 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 525 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 88 |
| 526 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 527 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 528 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 529 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 86 |
| 530 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 531 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 532 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 533 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 107.87 |
| 534 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.036 |
| 535 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | El Alto |
| 536 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 226.92 |
| 537 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 0.745 |
| 538 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_mean_rh` | dataset files | 203 |
| 539 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_mean_rh` | dataset files | +0.929 |
| 540 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_pw_rh` | dataset files | 200 |
| 541 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_pw_rh` | dataset files | +0.674 |
| 542 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_mean_rh` | dataset files | – |
| 543 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_mean_rh` | dataset files | +0.73 |
| 544 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_mean_rh` | dataset files | +0.18 |
| 545 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_mean_rh` | dataset files | +0.12 |
| 546 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_mean_rh` | dataset files | +0.09 |
| 547 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_pw_rh` | dataset files | – |
| 548 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_pw_rh` | dataset files | +0.30 |
| 549 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_pw_rh` | dataset files | +0.28 |
| 550 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_pw_rh` | dataset files | +0.08 |
| 551 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_pw_rh` | dataset files | +0.09 |
| 552 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.221 |
| 553 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.058 |
| 554 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | −0.001 |
| 555 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.091 |
| 556 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | −0.087 |
| 557 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | +0.025 |
| 558 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | 0.000 |
| 559 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.079 |
| 560 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 561 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 562 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 563 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 564 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 565 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 9.84 |
| 566 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 9.82 |
| 567 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.23 |
| 568 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.65 |
| 569 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.34 |
| 570 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 571 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 572 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 573 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 574 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 575 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 25.59 |
| 576 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 25.59 |
| 577 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 2.29 |
| 578 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.56 |
| 579 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.26 |
| 580 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_max_rh` | dataset files | −0.21 |
| 581 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_mean_rh` | dataset files | +0.11 |
| 582 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.864 |
| 583 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.948 |
| 584 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 585 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 586 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 587 | AUDIT.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 588 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 589 | AUDIT.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 590 | AUDIT.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 591 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 592 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 593 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 594 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 595 | AUDIT.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 596 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 597 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 598 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 599 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 600 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 601 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 602 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 603 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 604 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 605 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 606 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 607 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 608 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 609 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 610 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 611 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 612 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 613 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
