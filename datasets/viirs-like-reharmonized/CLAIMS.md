# Claims register: VIIRS-like, reharmonized (NTL4Bolivia 2.0)

`viirs-like-reharmonized` · NTL4Bolivia 2.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 587 claims.

Every number of 1.0's documents is also reproduced by the 2.0 files (`pipelines/docs/check_v1_claims.py`).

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
| 54 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 100 % |
| 55 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 94 % |
| 56 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 72 % |
| 57 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 46 % |
| 58 | DATA_GUIDE.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 59 | DATA_GUIDE.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 60 | DATA_GUIDE.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 61 | DATA_GUIDE.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 62 | DATA_GUIDE.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 63 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.39 |
| 64 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.12 |
| 65 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.40 |
| 66 | DATA_GUIDE.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 67 | DATA_GUIDE.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 68 | DATA_GUIDE.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 69 | DATA_GUIDE.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 70 | DATA_GUIDE.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 71 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 3.75 |
| 72 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.77 |
| 73 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.50 |
| 74 | DATA_GUIDE.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 75 | DATA_GUIDE.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 76 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 77 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 78 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 79 | DATA_GUIDE.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 80 | DATA_GUIDE.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 81 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 82 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 83 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_mean_rh` | dataset files | 329 |
| 84 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_mean_rh` | dataset files | 319 |
| 85 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 86 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 87 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_pw_rh` | dataset files | 328 |
| 88 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_pw_rh` | dataset files | 301 |
| 89 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 335 |
| 90 | DATA_GUIDE.md | computed | `dark_units` | `ntl_mean_rh` | dataset files | 36 |
| 91 | DATA_GUIDE.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 592 |
| 92 | DATA_GUIDE.md | computed | `dark_units` | `ntl_pw_rh` | dataset files | 61 |
| 93 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 94 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.10 |
| 95 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.1 |
| 96 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.769 |
| 97 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 98 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 99 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.11 |
| 100 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.0 |
| 101 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.885 |
| 102 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 103 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 104 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.23 |
| 105 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +2.9 |
| 106 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.077 |
| 107 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.14 |
| 108 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +1.1 |
| 109 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.79 |
| 110 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +12.8 |
| 111 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 112 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.66 |
| 113 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +10.6 |
| 114 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.52 |
| 115 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +6.7 |
| 116 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 117 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.37 |
| 118 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.4 |
| 119 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.07 |
| 120 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.1 |
| 121 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.846 |
| 122 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.69 |
| 123 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +5.4 |
| 124 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.04 |
| 125 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.3 |
| 126 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.692 |
| 127 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.56 |
| 128 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.6 |
| 129 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.02 |
| 130 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −1.0 |
| 131 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/reharmonized/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.462 |
| 132 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.72 |
| 133 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +8.0 |
| 134 | METHODS.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 135 | METHODS.md | quoted | `15s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 136 | METHODS.md | quoted | `15s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 137 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 138 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 139 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 140 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 141 | METHODS.md | quoted | `results/c0_legacy` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085249 |
| 142 | METHODS.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 143 | METHODS.md | quoted | `results/origins/0` |  | `pipelines/reharmonize/results/viirs_like.json` | 1996 |
| 144 | METHODS.md | quoted | `results/origins/12` |  | `pipelines/reharmonize/results/viirs_like.json` | 2008 |
| 145 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.552 |
| 146 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.583 |
| 147 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.490 |
| 148 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.400 |
| 149 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.170 |
| 150 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 151 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.063 |
| 152 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.075 |
| 153 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.090 |
| 154 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.077 |
| 155 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.1 % |
| 156 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 157 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 158 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 159 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 160 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.875 |
| 161 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 1.418 |
| 162 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.855 |
| 163 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.458 |
| 164 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.198 |
| 165 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.092 |
| 166 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 167 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.107 |
| 168 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 169 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.108 |
| 170 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.5 % |
| 171 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 172 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.3 % |
| 173 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 174 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.3 % |
| 175 | METHODS.md | computed | `anchor_later` | `ntl_mean_rh` | dataset files | 10 |
| 176 | METHODS.md | computed | `anchor_later` | `ntl_pw_rh` | dataset files | 9 |
| 177 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 309 |
| 178 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 179 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 180 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 181 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 182 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 183 | METHODS.md | quoted | `results/viirs-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 317 |
| 184 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 297 |
| 185 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 186 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 187 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 188 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 189 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 190 | METHODS.md | quoted | `results/viirs-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 308 |
| 191 | METHODS.md | quoted | `results/viirs-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.968 |
| 192 | METHODS.md | quoted | `results/viirs-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.975 |
| 193 | METHODS.md | quoted | `results/viirs-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.044 |
| 194 | METHODS.md | quoted | `results/viirs-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.046 |
| 195 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.9894 |
| 196 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3688 |
| 197 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.2537 |
| 198 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0159 |
| 199 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0102 |
| 200 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 2.3170 |
| 201 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.5534 |
| 202 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0635 |
| 203 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0148 |
| 204 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0168 |
| 205 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 0.618 |
| 206 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 0.444 |
| 207 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.383 |
| 208 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.171 |
| 209 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.131 |
| 210 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 1.56 |
| 211 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 1.13 |
| 212 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 0.88 |
| 213 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.78 |
| 214 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.89 |
| 215 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 2.187 |
| 216 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 0.675 |
| 217 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.292 |
| 218 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.206 |
| 219 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.169 |
| 220 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 70.82 |
| 221 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 5.73 |
| 222 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.94 |
| 223 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 1.40 |
| 224 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 1.21 |
| 225 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 335 |
| 226 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 592 |
| 227 | METHODS.md | quoted | `results/viirs-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.079 |
| 228 | METHODS.md | quoted | `results/viirs-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.114 |
| 229 | METHODS.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 230 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 231 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 232 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 233 | METHODS.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 234 | METHODS.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 235 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 236 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 237 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 238 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 239 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 240 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 9.1e-15 |
| 241 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 242 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 243 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.654 |
| 244 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.613 |
| 245 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.019 |
| 246 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.021 |
| 247 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 248 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 249 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.025 |
| 250 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 251 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 252 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.050 |
| 253 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 254 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 3.7 % |
| 255 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 19 % |
| 256 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 4 % |
| 257 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 2 % |
| 258 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 259 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 260 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 9 % |
| 261 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1 % |
| 262 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 263 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 264 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 265 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6.0 % |
| 266 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 35 % |
| 267 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6 % |
| 268 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 2 % |
| 269 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 270 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 271 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 9 % |
| 272 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 273 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 274 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 275 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 276 | QUALITY.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 277 | QUALITY.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 278 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 279 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 280 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 281 | QUALITY.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 282 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.670 |
| 283 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.587 |
| 284 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.735 |
| 285 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 286 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.663 |
| 287 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.559 |
| 288 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.743 |
| 289 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 290 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.594 |
| 291 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.490 |
| 292 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.686 |
| 293 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 294 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.703 |
| 295 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.615 |
| 296 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.771 |
| 297 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 298 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 299 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.557 |
| 300 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.725 |
| 301 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 302 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.563 |
| 303 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.466 |
| 304 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.652 |
| 305 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 306 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.533 |
| 307 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.413 |
| 308 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.633 |
| 309 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 310 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.496 |
| 311 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.367 |
| 312 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.609 |
| 313 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 314 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.696 |
| 315 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.604 |
| 316 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.768 |
| 317 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 318 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.775 |
| 319 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.692 |
| 320 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.835 |
| 321 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 322 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.854 |
| 323 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.805 |
| 324 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.891 |
| 325 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 326 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.129 |
| 327 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.008 |
| 328 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.248 |
| 329 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 330 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.090 |
| 331 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.188 |
| 332 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.014 |
| 333 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 334 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.089 |
| 335 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.028 |
| 336 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.191 |
| 337 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 338 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.063 |
| 339 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.064 |
| 340 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.186 |
| 341 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 342 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.076 |
| 343 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.194 |
| 344 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.042 |
| 345 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 346 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.755 |
| 347 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.684 |
| 348 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.807 |
| 349 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 350 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.743 |
| 351 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.655 |
| 352 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.810 |
| 353 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 354 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.741 |
| 355 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.657 |
| 356 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.812 |
| 357 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 358 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.710 |
| 359 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.640 |
| 360 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.765 |
| 361 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 362 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 363 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.565 |
| 364 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.731 |
| 365 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 366 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.573 |
| 367 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.457 |
| 368 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.673 |
| 369 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 370 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.624 |
| 371 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.514 |
| 372 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.719 |
| 373 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 374 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.576 |
| 375 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.465 |
| 376 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.680 |
| 377 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 378 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.430 |
| 379 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.321 |
| 380 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.531 |
| 381 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 382 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.459 |
| 383 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.327 |
| 384 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.563 |
| 385 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 386 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.472 |
| 387 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.349 |
| 388 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.572 |
| 389 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 390 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.120 |
| 391 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.007 |
| 392 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.241 |
| 393 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 394 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.079 |
| 395 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 396 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.019 |
| 397 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 398 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.048 |
| 399 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.077 |
| 400 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.165 |
| 401 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 402 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.154 |
| 403 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.022 |
| 404 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.271 |
| 405 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 406 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.053 |
| 407 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 408 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.081 |
| 409 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 410 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.20 |
| 411 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.04 |
| 412 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.06 |
| 413 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.03 |
| 414 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.17 |
| 415 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.8 |
| 416 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.1 |
| 417 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.7 |
| 418 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −1.0 |
| 419 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.8 |
| 420 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.2 |
| 421 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.192 |
| 422 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.808 |
| 423 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 424 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.346 |
| 425 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 426 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.269 |
| 427 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 428 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.00 |
| 429 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 430 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.06 |
| 431 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 432 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.5 |
| 433 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.3 |
| 434 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.4 |
| 435 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.1 |
| 436 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.2 |
| 437 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.3 |
| 438 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 439 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.577 |
| 440 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.654 |
| 441 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.808 |
| 442 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.923 |
| 443 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 444 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.20 |
| 445 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.00 |
| 446 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 25 |
| 447 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.52 |
| 448 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 449 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.61 |
| 450 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.59 |
| 451 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 452 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.83 |
| 453 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.46 |
| 454 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.51 |
| 455 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.44 |
| 456 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.72 |
| 457 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.172 |
| 458 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.231 |
| 459 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.3 % |
| 460 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.1 % |
| 461 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 462 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 463 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.6 % |
| 464 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.080 |
| 465 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.200 |
| 466 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.235 |
| 467 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 468 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.8 % |
| 469 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 95.2 % |
| 470 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.4 % |
| 471 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 472 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.041 |
| 473 | QUALITY.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 474 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 475 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 476 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 477 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 34 |
| 478 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 46 |
| 479 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 480 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 481 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 482 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 483 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 484 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.778 |
| 485 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.934 |
| 486 | CHANGELOG.md | quoted | `results/viirs-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 305 |
| 487 | CHANGELOG.md | quoted | `results/viirs-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 294 |
| 488 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.968 |
| 489 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.941 |
| 490 | CHANGELOG.md | quoted | `results/viirs-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.196 |
| 491 | CHANGELOG.md | quoted | `results/viirs-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.286 |
| 492 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.618 |
| 493 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.443 |
| 494 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 2.187 |
| 495 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.460 |
| 496 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 497 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 498 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 499 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 293 |
| 500 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 501 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 502 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 503 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 273 |
| 504 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 505 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 506 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 507 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 32.11 |
| 508 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.028 |
| 509 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | Potosí |
| 510 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 83.24 |
| 511 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 1.337 |
| 512 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_mean_rh` | dataset files | 329 |
| 513 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_mean_rh` | dataset files | +1.114 |
| 514 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_pw_rh` | dataset files | 328 |
| 515 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_pw_rh` | dataset files | +0.607 |
| 516 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_mean_rh` | dataset files | +0.20 |
| 517 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_mean_rh` | dataset files | +0.04 |
| 518 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_mean_rh` | dataset files | +0.06 |
| 519 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_mean_rh` | dataset files | +0.03 |
| 520 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_mean_rh` | dataset files | +0.17 |
| 521 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_pw_rh` | dataset files | +0.54 |
| 522 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_pw_rh` | dataset files | 0.00 |
| 523 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_pw_rh` | dataset files | +0.07 |
| 524 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_pw_rh` | dataset files | +0.06 |
| 525 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_pw_rh` | dataset files | +0.07 |
| 526 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.416 |
| 527 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.064 |
| 528 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | +0.024 |
| 529 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.072 |
| 530 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | +0.108 |
| 531 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | 0.000 |
| 532 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | +0.124 |
| 533 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.069 |
| 534 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 535 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 536 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 537 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 538 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 539 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 3.36 |
| 540 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.39 |
| 541 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.12 |
| 542 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.40 |
| 543 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.29 |
| 544 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 545 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 546 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 547 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 548 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 549 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 72.77 |
| 550 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 3.75 |
| 551 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.77 |
| 552 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.50 |
| 553 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.39 |
| 554 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_max_rh` | dataset files | +0.79 |
| 555 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_mean_rh` | dataset files | +0.10 |
| 556 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.600 |
| 557 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.979 |
| 558 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 559 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 560 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 561 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 562 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 563 | AUDIT.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 564 | AUDIT.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 565 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 566 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 567 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 568 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 569 | AUDIT.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 570 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 571 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 572 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 573 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 574 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 575 | AUDIT.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 576 | AUDIT.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 577 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 578 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 579 | AUDIT.md | quoted | `results/viirs-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 580 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 581 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 582 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 583 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 584 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 585 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 586 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 587 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
