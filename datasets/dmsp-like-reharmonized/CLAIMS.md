# Claims register: DMSP-like, reharmonized (NTL4Bolivia 2.2)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 671 claims.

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
| 139 | METHODS.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 140 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 141 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 142 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/dmsp_like.json` | 0.085191 |
| 143 | METHODS.md | quoted | `results/mean/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 728 |
| 144 | METHODS.md | quoted | `results/mean/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 108 |
| 145 | METHODS.md | quoted | `results/mean/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 146 | METHODS.md | quoted | `results/pw/set_to_one_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 594 |
| 147 | METHODS.md | quoted | `results/pw/floored_unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 205 |
| 148 | METHODS.md | quoted | `results/pw/unit_years` |  | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 149 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 150 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 151 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.272 |
| 152 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 153 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.136 |
| 154 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 155 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 156 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 157 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.031 |
| 158 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.023 |
| 159 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 93.6 % |
| 160 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 161 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 162 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 163 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 164 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 165 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 166 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.230 |
| 167 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.118 |
| 168 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.088 |
| 169 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 170 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 171 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.035 |
| 172 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.030 |
| 173 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.020 |
| 174 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 175 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 176 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 177 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 178 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 179 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 188 |
| 180 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 181 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 182 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 183 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 184 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 185 | METHODS.md | quoted | `results/dmsp-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 197 |
| 186 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 191 |
| 187 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 188 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 189 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 190 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 191 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 192 | METHODS.md | quoted | `results/dmsp-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 194 |
| 193 | METHODS.md | quoted | `results/dmsp-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 194 | METHODS.md | quoted | `results/dmsp-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 195 | METHODS.md | quoted | `results/dmsp-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.068 |
| 196 | METHODS.md | quoted | `results/dmsp-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.067 |
| 197 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.6313 |
| 198 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3161 |
| 199 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.1209 |
| 200 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0336 |
| 201 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.2969 |
| 202 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.4637 |
| 203 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0979 |
| 204 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0190 |
| 205 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 1.167 |
| 206 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 1.166 |
| 207 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.410 |
| 208 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.254 |
| 209 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.148 |
| 210 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 0.82 |
| 211 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 0.82 |
| 212 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 1.15 |
| 213 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.88 |
| 214 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.84 |
| 215 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 1.654 |
| 216 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 1.654 |
| 217 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.423 |
| 218 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.228 |
| 219 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.118 |
| 220 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 1.01 |
| 221 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 1.01 |
| 222 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.02 |
| 223 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 0.72 |
| 224 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 0.76 |
| 225 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 3,895 |
| 226 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 3,921 |
| 227 | METHODS.md | quoted | `results/dmsp-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.871 |
| 228 | METHODS.md | quoted | `results/dmsp-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.461 |
| 229 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/units_masked` |  | `pipelines/reharmonize/results/r3_identification.json` | 34 |
| 230 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.041 |
| 231 | METHODS.md | quoted | `results/dmsp-like/pw/fire_sensitivity/median_abs_change_ln_L_other_units` |  | `pipelines/reharmonize/results/r3_identification.json` | 0.008 |
| 232 | METHODS.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 233 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 234 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 235 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 236 | METHODS.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 237 | METHODS.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 238 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 239 | METHODS.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 240 | METHODS.md | quoted | `max of results/dmsp-like/identity/*` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.1e-12 |
| 241 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 242 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 243 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 1.5e-14 |
| 244 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 245 | METHODS.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 246 | METHODS.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 247 | INEQUALITY.md | computed | `median:2024` | `ntl_gini_rh` | dataset files | 0.972 |
| 248 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.121 |
| 249 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.546 |
| 250 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.667 |
| 251 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.819 |
| 252 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.301 |
| 253 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 1.121 |
| 254 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 255 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini_rh` | dataset files | −0.95 |
| 256 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi_rh` | dataset files | −0.95 |
| 257 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.41 |
| 258 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini_rh` | dataset files | 0.818 |
| 259 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_rh` | dataset files | 0.677 |
| 260 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini_rh` | dataset files | 0.624 |
| 261 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.622 |
| 262 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini_lit_rh` | dataset files | 0.250 |
| 263 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit_rh` | dataset files | 0.199 |
| 264 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini_lit_rh` | dataset files | 0.173 |
| 265 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.168 |
| 266 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini_rh` | dataset files | 0.927 |
| 267 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_rh` | dataset files | 0.867 |
| 268 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini_rh` | dataset files | 0.839 |
| 269 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_rh` | dataset files | 0.860 |
| 270 | INEQUALITY.md | computed | `median:1992` | `ntl_nldi_rh` | dataset files | 0.843 |
| 271 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi_rh` | dataset files | 0.612 |
| 272 | INEQUALITY.md | computed | `median:2014` | `ntl_nldi_rh` | dataset files | 0.445 |
| 273 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi_rh` | dataset files | 0.417 |
| 274 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini_lit_rh` | dataset files | 0.574 |
| 275 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit_rh` | dataset files | 0.621 |
| 276 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini_lit_rh` | dataset files | 0.594 |
| 277 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit_rh` | dataset files | 0.663 |
| 278 | INEQUALITY.md | computed | `median:1992` | `n_clusters_lit_rh` | dataset files | 0 |
| 279 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit_rh` | dataset files | 1 |
| 280 | INEQUALITY.md | computed | `median:2014` | `n_clusters_lit_rh` | dataset files | 1 |
| 281 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit_rh` | dataset files | 1 |
| 282 | INEQUALITY.md | computed | `median:1992` | `moran_i_rh` | dataset files | 0.684 |
| 283 | INEQUALITY.md | computed | `median:2013` | `moran_i_rh` | dataset files | 0.791 |
| 284 | INEQUALITY.md | computed | `median:2014` | `moran_i_rh` | dataset files | 0.818 |
| 285 | INEQUALITY.md | computed | `median:2024` | `moran_i_rh` | dataset files | 0.838 |
| 286 | INEQUALITY.md | computed | `median:1992` | `sett_gini_rh` | dataset files | 0.477 |
| 287 | INEQUALITY.md | computed | `median:2013` | `sett_gini_rh` | dataset files | 0.476 |
| 288 | INEQUALITY.md | computed | `median:2014` | `sett_gini_rh` | dataset files | 0.468 |
| 289 | INEQUALITY.md | computed | `median:2024` | `sett_gini_rh` | dataset files | 0.489 |
| 290 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.664 |
| 291 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.623 |
| 292 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.149 |
| 293 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.131 |
| 294 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | passes |
| 295 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 296 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.198 |
| 297 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | passes |
| 298 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 299 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.192 |
| 300 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 301 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 44.0 % |
| 302 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 99 % |
| 303 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 86 % |
| 304 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 54 % |
| 305 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 17 % |
| 306 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2 % |
| 307 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 87 % |
| 308 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 43 % |
| 309 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 11 % |
| 310 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 3 % |
| 311 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0 % |
| 312 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 44.5 % |
| 313 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 99 % |
| 314 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 86 % |
| 315 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 55 % |
| 316 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 17 % |
| 317 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 2 % |
| 318 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 88 % |
| 319 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 43 % |
| 320 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 12 % |
| 321 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 3 % |
| 322 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0 % |
| 323 | QUALITY.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 324 | QUALITY.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 325 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 326 | QUALITY.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 327 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 328 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 329 | QUALITY.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 330 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.654 |
| 331 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.531 |
| 332 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.750 |
| 333 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 334 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.663 |
| 335 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 336 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.762 |
| 337 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 338 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.640 |
| 339 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.529 |
| 340 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.732 |
| 341 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 342 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.682 |
| 343 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.540 |
| 344 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.782 |
| 345 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 346 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 347 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.530 |
| 348 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.747 |
| 349 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 350 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 351 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.451 |
| 352 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.662 |
| 353 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 354 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.532 |
| 355 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.398 |
| 356 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.651 |
| 357 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 358 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.567 |
| 359 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.445 |
| 360 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.673 |
| 361 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 362 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.755 |
| 363 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.632 |
| 364 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.839 |
| 365 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 159 |
| 366 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.796 |
| 367 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.704 |
| 368 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.854 |
| 369 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 212 |
| 370 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.785 |
| 371 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.709 |
| 372 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.837 |
| 373 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 285 |
| 374 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.211 |
| 375 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.044 |
| 376 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.357 |
| 377 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 378 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.284 |
| 379 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.056 |
| 380 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.464 |
| 381 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 382 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.331 |
| 383 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.159 |
| 384 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.472 |
| 385 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 386 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.058 |
| 387 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.184 |
| 388 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.297 |
| 389 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94 |
| 390 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.138 |
| 391 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.277 |
| 392 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.035 |
| 393 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 157 |
| 394 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.287 |
| 395 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.128 |
| 396 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.411 |
| 397 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 398 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.303 |
| 399 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.169 |
| 400 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.414 |
| 401 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 402 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.004 |
| 403 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | −0.124 |
| 404 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.153 |
| 405 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 210 |
| 406 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.736 |
| 407 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.612 |
| 408 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 409 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 410 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.700 |
| 411 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.565 |
| 412 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.797 |
| 413 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 414 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.751 |
| 415 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.659 |
| 416 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.820 |
| 417 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 418 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.661 |
| 419 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.517 |
| 420 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.761 |
| 421 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 422 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 423 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.483 |
| 424 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.728 |
| 425 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 426 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.572 |
| 427 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.446 |
| 428 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.670 |
| 429 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 430 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.554 |
| 431 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.412 |
| 432 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.672 |
| 433 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 434 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.619 |
| 435 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.511 |
| 436 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.713 |
| 437 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 438 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 439 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.375 |
| 440 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.674 |
| 441 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 160 |
| 442 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.551 |
| 443 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 444 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.658 |
| 445 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 208 |
| 446 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.526 |
| 447 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.402 |
| 448 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.620 |
| 449 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 283 |
| 450 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.186 |
| 451 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.024 |
| 452 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.334 |
| 453 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 454 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.317 |
| 455 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.088 |
| 456 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.514 |
| 457 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 458 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.321 |
| 459 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.148 |
| 460 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.471 |
| 461 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 462 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.029 |
| 463 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.197 |
| 464 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.254 |
| 465 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 92 |
| 466 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.200 |
| 467 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.351 |
| 468 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.018 |
| 469 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 158 |
| 470 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.277 |
| 471 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.110 |
| 472 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.416 |
| 473 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 474 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.382 |
| 475 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.237 |
| 476 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.497 |
| 477 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 478 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.083 |
| 479 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.219 |
| 480 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.069 |
| 481 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 206 |
| 482 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 483 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.73 |
| 484 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.18 |
| 485 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.12 |
| 486 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | +0.09 |
| 487 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 488 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 2.6 |
| 489 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.3 |
| 490 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.2 |
| 491 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.7 |
| 492 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 493 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 494 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.097 |
| 495 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.806 |
| 496 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.774 |
| 497 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.516 |
| 498 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | n/a |
| 499 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 500 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.30 |
| 501 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.28 |
| 502 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.08 |
| 503 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | +0.09 |
| 504 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 505 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 506 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 1.0 |
| 507 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.1 |
| 508 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.6 |
| 509 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 510 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 511 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.419 |
| 512 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.355 |
| 513 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.903 |
| 514 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.548 |
| 515 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | n/a |
| 516 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.10 |
| 517 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.20 |
| 518 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 30 |
| 519 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.10 |
| 520 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.27 |
| 521 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 30 |
| 522 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.61 |
| 523 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.59 |
| 524 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.64 |
| 525 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.83 |
| 526 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.46 |
| 527 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.51 |
| 528 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.44 |
| 529 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.72 |
| 530 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.071 |
| 531 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.135 |
| 532 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 93.6 % |
| 533 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.6 % |
| 534 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 535 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.2 % |
| 536 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 94.9 % |
| 537 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.032 |
| 538 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.059 |
| 539 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.098 |
| 540 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 541 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.9 % |
| 542 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.5 % |
| 543 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 94.2 % |
| 544 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 95.1 % |
| 545 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | −0.014 |
| 546 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 155 |
| 547 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 152 |
| 548 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 69 |
| 549 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 69 |
| 550 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 551 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 552 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 553 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 554 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 555 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 556 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 557 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.378 |
| 558 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.668 |
| 559 | CHANGELOG.md | quoted | `results/dmsp-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 188 |
| 560 | CHANGELOG.md | quoted | `results/dmsp-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 191 |
| 561 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.991 |
| 562 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.987 |
| 563 | CHANGELOG.md | quoted | `results/dmsp-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.244 |
| 564 | CHANGELOG.md | quoted | `results/dmsp-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.172 |
| 565 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.167 |
| 566 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.092 |
| 567 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 1.654 |
| 568 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.997 |
| 569 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 570 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 571 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 44.0 % |
| 572 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 88 |
| 573 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 51.6 % |
| 574 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 28.9 % |
| 575 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 44.5 % |
| 576 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 86 |
| 577 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 52.0 % |
| 578 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 29.5 % |
| 579 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 580 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 107.87 |
| 581 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.036 |
| 582 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | El Alto |
| 583 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 226.92 |
| 584 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 0.745 |
| 585 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_mean_rh` | dataset files | 203 |
| 586 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_mean_rh` | dataset files | +0.929 |
| 587 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_pw_rh` | dataset files | 200 |
| 588 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_pw_rh` | dataset files | +0.674 |
| 589 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_mean_rh` | dataset files | – |
| 590 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_mean_rh` | dataset files | +0.73 |
| 591 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_mean_rh` | dataset files | +0.18 |
| 592 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_mean_rh` | dataset files | +0.12 |
| 593 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_mean_rh` | dataset files | +0.09 |
| 594 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_pw_rh` | dataset files | – |
| 595 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_pw_rh` | dataset files | +0.30 |
| 596 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_pw_rh` | dataset files | +0.28 |
| 597 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_pw_rh` | dataset files | +0.08 |
| 598 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_pw_rh` | dataset files | +0.09 |
| 599 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.221 |
| 600 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.058 |
| 601 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | −0.001 |
| 602 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.091 |
| 603 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | −0.087 |
| 604 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | +0.025 |
| 605 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | 0.000 |
| 606 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.079 |
| 607 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 0 |
| 608 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 12 |
| 609 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 45 |
| 610 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 63 |
| 611 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 612 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 9.84 |
| 613 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 9.82 |
| 614 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.23 |
| 615 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.65 |
| 616 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.34 |
| 617 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 0 |
| 618 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 13 |
| 619 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 46 |
| 620 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 64 |
| 621 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 622 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 25.59 |
| 623 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 25.59 |
| 624 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 2.29 |
| 625 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.56 |
| 626 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.26 |
| 627 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_max_rh` | dataset files | −0.21 |
| 628 | EXERCISES.md | computed | `dlog_median:2013:2014` | `ntl_mean_rh` | dataset files | +0.11 |
| 629 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.864 |
| 630 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.948 |
| 631 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 632 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | 0.659 |
| 633 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-reharmonized/ntl_pw.json` | 0.632 |
| 634 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.622 |
| 635 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.96 |
| 636 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.168 |
| 637 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.41 |
| 638 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.121 |
| 639 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.546 |
| 640 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.667 |
| 641 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.819 |
| 642 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.301 |
| 643 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 1.121 |
| 644 | AUDIT.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 645 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 646 | AUDIT.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 647 | AUDIT.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 648 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 649 | AUDIT.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 650 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 651 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 652 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 653 | AUDIT.md | quoted | `results/dmsp-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 654 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 655 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 656 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 657 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 658 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 659 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 660 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 661 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.5e-14 |
| 662 | AUDIT.md | quoted | `results/dmsp-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 7.5e-15 |
| 663 | AUDIT.md | quoted | `results/dmsp-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 664 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 665 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 666 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 667 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 668 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 669 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 670 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 671 | rasters/README.md | quoted | `results/dmsp-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
