# Claims register: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 663 claims.

Every number of 1.0's documents is also reproduced by the 2.2 files (`pipelines/docs/check_v1_claims.py`).

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` |  | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 3 | README.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 4 | README.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 5 | README.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 6 | README.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 7 | README.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 8 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.654 |
| 9 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.580 |
| 10 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.716 |
| 11 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.613 |
| 12 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.535 |
| 13 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.678 |
| 14 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.019 |
| 15 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.062 |
| 16 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.102 |
| 17 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.021 |
| 18 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.063 |
| 19 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.096 |
| 20 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.025 |
| 21 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.044 |
| 22 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.088 |
| 23 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.050 |
| 24 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.021 |
| 25 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.112 |
| 26 | README.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 27 | README.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 28 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 29 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 30 | README.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 3.7 % |
| 31 | README.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6.0 % |
| 32 | README.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.172 |
| 33 | README.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.231 |
| 34 | README.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.200 |
| 35 | README.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.235 |
| 36 | README.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.3 % |
| 37 | README.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.4 % |
| 38 | README.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 39 | README.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 40 | README.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 41 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 11,319 |
| 42 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 43 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_mean_rh` | dataset files | 4 |
| 44 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 293 |
| 45 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 46 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_pw_rh` | dataset files | 4 |
| 47 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 273 |
| 48 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 3.36 |
| 49 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.29 |
| 50 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 72.77 |
| 51 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.39 |
| 52 | DATA_GUIDE.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.0852 |
| 53 | DATA_GUIDE.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 54 | DATA_GUIDE.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 55 | DATA_GUIDE.md | quoted | `land_gini/viirs-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 56 | DATA_GUIDE.md | quoted | `correlations/ntl_gini~ntl_mean/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.89 |
| 57 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 100 % |
| 58 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 94 % |
| 59 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 72 % |
| 60 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 46 % |
| 61 | DATA_GUIDE.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 62 | DATA_GUIDE.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 63 | DATA_GUIDE.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 64 | DATA_GUIDE.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 65 | DATA_GUIDE.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 66 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.39 |
| 67 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.12 |
| 68 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.40 |
| 69 | DATA_GUIDE.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 70 | DATA_GUIDE.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 71 | DATA_GUIDE.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 72 | DATA_GUIDE.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 73 | DATA_GUIDE.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 74 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 3.75 |
| 75 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.77 |
| 76 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.50 |
| 77 | DATA_GUIDE.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 78 | DATA_GUIDE.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 79 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 80 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 81 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 82 | DATA_GUIDE.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 83 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 84 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 85 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 86 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_mean_rh` | dataset files | 329 |
| 87 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_mean_rh` | dataset files | 319 |
| 88 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 89 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 90 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_pw_rh` | dataset files | 328 |
| 91 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_pw_rh` | dataset files | 301 |
| 92 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 335 |
| 93 | DATA_GUIDE.md | computed | `dark_units` | `ntl_mean_rh` | dataset files | 36 |
| 94 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 592 |
| 95 | DATA_GUIDE.md | computed | `dark_units` | `ntl_pw_rh` | dataset files | 61 |
| 96 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 97 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.10 |
| 98 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.1 |
| 99 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.769 |
| 100 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 101 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 102 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 103 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.0 |
| 104 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.885 |
| 105 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 106 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 107 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.23 |
| 108 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +2.9 |
| 109 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.077 |
| 110 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.14 |
| 111 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +1.1 |
| 112 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.79 |
| 113 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +12.8 |
| 114 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 115 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.66 |
| 116 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +10.6 |
| 117 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.52 |
| 118 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +6.7 |
| 119 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 120 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.37 |
| 121 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.4 |
| 122 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.07 |
| 123 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.1 |
| 124 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.846 |
| 125 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.69 |
| 126 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +5.4 |
| 127 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.04 |
| 128 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.3 |
| 129 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.692 |
| 130 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.56 |
| 131 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.6 |
| 132 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.02 |
| 133 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.0 |
| 134 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.462 |
| 135 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.72 |
| 136 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +8.0 |
| 137 | METHODS.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 138 | METHODS.md | quoted | `15s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 139 | METHODS.md | quoted | `15s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 140 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 141 | METHODS.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 142 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 143 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 144 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 145 | METHODS.md | quoted | `results/c0_legacy` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085249 |
| 146 | METHODS.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 147 | METHODS.md | quoted | `results/origins/0` |  | `pipelines/reharmonize/results/viirs_like.json` | 1996 |
| 148 | METHODS.md | quoted | `results/origins/12` |  | `pipelines/reharmonize/results/viirs_like.json` | 2008 |
| 149 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.552 |
| 150 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.583 |
| 151 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.490 |
| 152 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.400 |
| 153 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.170 |
| 154 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 155 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.063 |
| 156 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.075 |
| 157 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.090 |
| 158 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.077 |
| 159 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.1 % |
| 160 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 161 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 162 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 163 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 164 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.875 |
| 165 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 1.418 |
| 166 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.855 |
| 167 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.458 |
| 168 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.198 |
| 169 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.092 |
| 170 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 171 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.107 |
| 172 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 173 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.108 |
| 174 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.5 % |
| 175 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 176 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.3 % |
| 177 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 178 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.3 % |
| 179 | METHODS.md | computed | `anchor_later` | `ntl_mean_rh` | dataset files | 10 |
| 180 | METHODS.md | computed | `anchor_later` | `ntl_pw_rh` | dataset files | 9 |
| 181 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 309 |
| 182 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 183 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 184 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 185 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 186 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 187 | METHODS.md | quoted | `results/viirs-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 317 |
| 188 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 297 |
| 189 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 190 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 191 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 192 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 193 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 194 | METHODS.md | quoted | `results/viirs-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 308 |
| 195 | METHODS.md | quoted | `results/viirs-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.968 |
| 196 | METHODS.md | quoted | `results/viirs-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.975 |
| 197 | METHODS.md | quoted | `results/viirs-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.044 |
| 198 | METHODS.md | quoted | `results/viirs-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.046 |
| 199 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.9894 |
| 200 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3688 |
| 201 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.2537 |
| 202 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0159 |
| 203 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0102 |
| 204 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 2.3170 |
| 205 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.5534 |
| 206 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0635 |
| 207 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0148 |
| 208 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0168 |
| 209 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 0.618 |
| 210 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 0.444 |
| 211 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.383 |
| 212 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.171 |
| 213 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.131 |
| 214 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 1.56 |
| 215 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 1.13 |
| 216 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 0.88 |
| 217 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.78 |
| 218 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.89 |
| 219 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 2.187 |
| 220 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 0.675 |
| 221 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.292 |
| 222 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.206 |
| 223 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.169 |
| 224 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 70.82 |
| 225 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 5.73 |
| 226 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.94 |
| 227 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 1.40 |
| 228 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 1.21 |
| 229 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 335 |
| 230 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 592 |
| 231 | METHODS.md | quoted | `results/viirs-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.079 |
| 232 | METHODS.md | quoted | `results/viirs-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.114 |
| 233 | METHODS.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 234 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 235 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 236 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 237 | METHODS.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 238 | METHODS.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 239 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 240 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 241 | METHODS.md | quoted | `max of results/viirs-like/identity/*` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.1e-11 |
| 242 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 243 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 244 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 245 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 9.1e-15 |
| 246 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 247 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 248 | INEQUALITY.md | computed | `median:2024` | `ntl_gini_rh` | dataset files | 0.976 |
| 249 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.167 |
| 250 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.449 |
| 251 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.616 |
| 252 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.455 |
| 253 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.206 |
| 254 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 0.661 |
| 255 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 256 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini_rh` | dataset files | −0.95 |
| 257 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi_rh` | dataset files | −0.94 |
| 258 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.16 |
| 259 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini_rh` | dataset files | 0.826 |
| 260 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini_rh` | dataset files | 0.794 |
| 261 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_rh` | dataset files | 0.759 |
| 262 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.691 |
| 263 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini_lit_rh` | dataset files | 0.241 |
| 264 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini_lit_rh` | dataset files | 0.305 |
| 265 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit_rh` | dataset files | 0.317 |
| 266 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.381 |
| 267 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini_rh` | dataset files | 0.907 |
| 268 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini_rh` | dataset files | 0.872 |
| 269 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_rh` | dataset files | 0.775 |
| 270 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_rh` | dataset files | 0.741 |
| 271 | INEQUALITY.md | computed | `median:1993` | `ntl_nldi_rh` | dataset files | 0.741 |
| 272 | INEQUALITY.md | computed | `median:2011` | `ntl_nldi_rh` | dataset files | 0.626 |
| 273 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi_rh` | dataset files | 0.590 |
| 274 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi_rh` | dataset files | 0.338 |
| 275 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini_lit_rh` | dataset files | 0.455 |
| 276 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini_lit_rh` | dataset files | 0.544 |
| 277 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit_rh` | dataset files | 0.342 |
| 278 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit_rh` | dataset files | 0.492 |
| 279 | INEQUALITY.md | computed | `median:1993` | `n_clusters_lit_rh` | dataset files | 1 |
| 280 | INEQUALITY.md | computed | `median:2011` | `n_clusters_lit_rh` | dataset files | 1 |
| 281 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit_rh` | dataset files | 3 |
| 282 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit_rh` | dataset files | 8 |
| 283 | INEQUALITY.md | computed | `median:1993` | `moran_i_rh` | dataset files | 0.783 |
| 284 | INEQUALITY.md | computed | `median:2011` | `moran_i_rh` | dataset files | 0.814 |
| 285 | INEQUALITY.md | computed | `median:2013` | `moran_i_rh` | dataset files | 0.653 |
| 286 | INEQUALITY.md | computed | `median:2024` | `moran_i_rh` | dataset files | 0.740 |
| 287 | INEQUALITY.md | computed | `median:1993` | `sett_gini_rh` | dataset files | 0.487 |
| 288 | INEQUALITY.md | computed | `median:2011` | `sett_gini_rh` | dataset files | 0.500 |
| 289 | INEQUALITY.md | computed | `median:2013` | `sett_gini_rh` | dataset files | 0.609 |
| 290 | INEQUALITY.md | computed | `median:2024` | `sett_gini_rh` | dataset files | 0.671 |
| 291 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.654 |
| 292 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.613 |
| 293 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.019 |
| 294 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.021 |
| 295 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 296 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 297 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.025 |
| 298 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 299 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 300 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.050 |
| 301 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 302 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 3.7 % |
| 303 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 19 % |
| 304 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 4 % |
| 305 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 2 % |
| 306 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 307 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 308 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 9 % |
| 309 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1 % |
| 310 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 311 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 312 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 313 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6.0 % |
| 314 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 35 % |
| 315 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6 % |
| 316 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 2 % |
| 317 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 318 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 319 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 9 % |
| 320 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 321 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 322 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 323 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 324 | QUALITY.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 325 | QUALITY.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 326 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 327 | QUALITY.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 328 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 329 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 330 | QUALITY.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 331 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.670 |
| 332 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.587 |
| 333 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.735 |
| 334 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 335 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.663 |
| 336 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.559 |
| 337 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.743 |
| 338 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 339 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.594 |
| 340 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.490 |
| 341 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.686 |
| 342 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 343 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.703 |
| 344 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.615 |
| 345 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.771 |
| 346 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 347 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 348 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.557 |
| 349 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.725 |
| 350 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 351 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.563 |
| 352 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.466 |
| 353 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.652 |
| 354 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 355 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.533 |
| 356 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.413 |
| 357 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.633 |
| 358 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 359 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.496 |
| 360 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.367 |
| 361 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.609 |
| 362 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 363 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.696 |
| 364 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.604 |
| 365 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.768 |
| 366 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 367 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.775 |
| 368 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.692 |
| 369 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.835 |
| 370 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 371 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.854 |
| 372 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.805 |
| 373 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.891 |
| 374 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 375 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.129 |
| 376 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.008 |
| 377 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.248 |
| 378 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 379 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.090 |
| 380 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.188 |
| 381 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.014 |
| 382 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 383 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.089 |
| 384 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.028 |
| 385 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.191 |
| 386 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 387 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.063 |
| 388 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.064 |
| 389 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.186 |
| 390 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 391 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.076 |
| 392 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.194 |
| 393 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.042 |
| 394 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 395 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.755 |
| 396 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.684 |
| 397 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.807 |
| 398 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 399 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.743 |
| 400 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.655 |
| 401 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.810 |
| 402 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 403 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.741 |
| 404 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.657 |
| 405 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.812 |
| 406 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 407 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.710 |
| 408 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.640 |
| 409 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.765 |
| 410 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 411 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 412 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.565 |
| 413 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.731 |
| 414 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 415 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.573 |
| 416 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.457 |
| 417 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.673 |
| 418 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 419 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.624 |
| 420 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.514 |
| 421 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.719 |
| 422 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 423 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.576 |
| 424 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.465 |
| 425 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.680 |
| 426 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 427 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.430 |
| 428 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.321 |
| 429 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.531 |
| 430 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 431 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.459 |
| 432 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.327 |
| 433 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.563 |
| 434 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 435 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.472 |
| 436 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.349 |
| 437 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.572 |
| 438 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 439 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.120 |
| 440 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.007 |
| 441 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.241 |
| 442 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 443 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.079 |
| 444 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 445 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.019 |
| 446 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 447 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.048 |
| 448 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.077 |
| 449 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.165 |
| 450 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 451 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.154 |
| 452 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.022 |
| 453 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.271 |
| 454 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 455 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.053 |
| 456 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 457 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.081 |
| 458 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 459 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.20 |
| 460 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.04 |
| 461 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.06 |
| 462 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.03 |
| 463 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.17 |
| 464 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.8 |
| 465 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.1 |
| 466 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.7 |
| 467 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −1.0 |
| 468 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.8 |
| 469 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.2 |
| 470 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.192 |
| 471 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.808 |
| 472 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 473 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.346 |
| 474 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 475 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.269 |
| 476 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 477 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.00 |
| 478 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 479 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.06 |
| 480 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 481 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.5 |
| 482 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.3 |
| 483 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.4 |
| 484 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.1 |
| 485 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.2 |
| 486 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.3 |
| 487 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 488 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.577 |
| 489 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.654 |
| 490 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.808 |
| 491 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.923 |
| 492 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 493 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.20 |
| 494 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.00 |
| 495 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 25 |
| 496 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.52 |
| 497 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 498 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.61 |
| 499 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.59 |
| 500 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 501 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.83 |
| 502 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.46 |
| 503 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.51 |
| 504 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.44 |
| 505 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.72 |
| 506 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.172 |
| 507 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.231 |
| 508 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.3 % |
| 509 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.1 % |
| 510 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 511 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 512 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.6 % |
| 513 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.080 |
| 514 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.200 |
| 515 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.235 |
| 516 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 517 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.8 % |
| 518 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 95.2 % |
| 519 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.4 % |
| 520 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 521 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.041 |
| 522 | QUALITY.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 523 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 524 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 525 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 526 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 34 |
| 527 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 46 |
| 528 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 529 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 530 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 531 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 532 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 533 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 534 | DECISIONS.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 535 | DECISIONS.md | quoted | `restates/ntl_p99/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 536 | DECISIONS.md | quoted | `restates/ntl_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.93 |
| 537 | DECISIONS.md | quoted | `restates/share_lit/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 538 | DECISIONS.md | quoted | `restates/ntl_pw_p90/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 539 | DECISIONS.md | quoted | `restates/ntl_pw_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.95 |
| 540 | DECISIONS.md | quoted | `land_gini/viirs-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 541 | DECISIONS.md | quoted | `correlations/ntl_gini~ntl_mean/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.89 |
| 542 | DECISIONS.md | quoted | `correlations/ntl_cv~ntl_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.96 |
| 543 | DECISIONS.md | quoted | `restates/ntl_pw_top10/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 544 | DECISIONS.md | quoted | `restates/ntl_pw_theil/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 1.00 |
| 545 | DECISIONS.md | quoted | `correlations/ntl_pw_gini_lit~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | +0.20 |
| 546 | DECISIONS.md | quoted | `correlations/ntl_pw_gini~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.92 |
| 547 | DECISIONS.md | quoted | `correlations/ntl_lpp_gini~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.87 |
| 548 | DECISIONS.md | quoted | `correlations/primacy_light~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.45 |
| 549 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.778 |
| 550 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.934 |
| 551 | CHANGELOG.md | quoted | `results/viirs-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 305 |
| 552 | CHANGELOG.md | quoted | `results/viirs-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 294 |
| 553 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.968 |
| 554 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.941 |
| 555 | CHANGELOG.md | quoted | `results/viirs-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.196 |
| 556 | CHANGELOG.md | quoted | `results/viirs-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.286 |
| 557 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.618 |
| 558 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.443 |
| 559 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 2.187 |
| 560 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.460 |
| 561 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 562 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 563 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 564 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 293 |
| 565 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 566 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 567 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 568 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 273 |
| 569 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 570 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 571 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 572 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 32.11 |
| 573 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.028 |
| 574 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | Potosí |
| 575 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 83.24 |
| 576 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 1.337 |
| 577 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_mean_rh` | dataset files | 329 |
| 578 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_mean_rh` | dataset files | +1.114 |
| 579 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_pw_rh` | dataset files | 328 |
| 580 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_pw_rh` | dataset files | +0.607 |
| 581 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_mean_rh` | dataset files | +0.20 |
| 582 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_mean_rh` | dataset files | +0.04 |
| 583 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_mean_rh` | dataset files | +0.06 |
| 584 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_mean_rh` | dataset files | +0.03 |
| 585 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_mean_rh` | dataset files | +0.17 |
| 586 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_pw_rh` | dataset files | +0.54 |
| 587 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_pw_rh` | dataset files | 0.00 |
| 588 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_pw_rh` | dataset files | +0.07 |
| 589 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_pw_rh` | dataset files | +0.06 |
| 590 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_pw_rh` | dataset files | +0.07 |
| 591 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.416 |
| 592 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.064 |
| 593 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | +0.024 |
| 594 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.072 |
| 595 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | +0.108 |
| 596 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | 0.000 |
| 597 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | +0.124 |
| 598 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.069 |
| 599 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 600 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 601 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 602 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 603 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 604 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 3.36 |
| 605 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.39 |
| 606 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.12 |
| 607 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.40 |
| 608 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.29 |
| 609 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 610 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 611 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 612 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 613 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 614 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 72.77 |
| 615 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 3.75 |
| 616 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.77 |
| 617 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.50 |
| 618 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.39 |
| 619 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_max_rh` | dataset files | +0.79 |
| 620 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_mean_rh` | dataset files | +0.10 |
| 621 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.600 |
| 622 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.979 |
| 623 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 624 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 625 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 626 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.691 |
| 627 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 628 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.381 |
| 629 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.16 |
| 630 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.167 |
| 631 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.449 |
| 632 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.616 |
| 633 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.455 |
| 634 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.206 |
| 635 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 0.661 |
| 636 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 637 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 638 | AUDIT.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 639 | AUDIT.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 640 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 641 | AUDIT.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 642 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 643 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 644 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 645 | AUDIT.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 646 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 647 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 648 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 649 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 650 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 651 | AUDIT.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 652 | AUDIT.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 653 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 654 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 655 | AUDIT.md | quoted | `results/viirs-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 656 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 657 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 658 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 659 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 660 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 661 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 662 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 663 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
