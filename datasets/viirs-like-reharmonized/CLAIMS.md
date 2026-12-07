# Claims register: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized`. The machine-readable list is
`validation/claims.json`. 645 claims.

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
| 138 | METHODS.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 139 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 140 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 141 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 142 | METHODS.md | quoted | `results/c0_legacy` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085249 |
| 143 | METHODS.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 144 | METHODS.md | quoted | `results/origins/0` |  | `pipelines/reharmonize/results/viirs_like.json` | 1996 |
| 145 | METHODS.md | quoted | `results/origins/12` |  | `pipelines/reharmonize/results/viirs_like.json` | 2008 |
| 146 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.552 |
| 147 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.583 |
| 148 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.490 |
| 149 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.400 |
| 150 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.170 |
| 151 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 152 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.063 |
| 153 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.075 |
| 154 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.090 |
| 155 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.077 |
| 156 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.1 % |
| 157 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 158 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 159 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 160 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 161 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.875 |
| 162 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 1.418 |
| 163 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.855 |
| 164 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.458 |
| 165 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.198 |
| 166 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/1` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.092 |
| 167 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/2` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 168 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/3` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.107 |
| 169 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/4` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 170 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/5` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 0.108 |
| 171 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/1/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.5 % |
| 172 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/2/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 173 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/3/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 95.3 % |
| 174 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/4/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 175 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/5/inside` |  | `pipelines/reharmonize/results/r1_error_scales.json` | 94.3 % |
| 176 | METHODS.md | computed | `anchor_later` | `ntl_mean_rh` | dataset files | 10 |
| 177 | METHODS.md | computed | `anchor_later` | `ntl_pw_rh` | dataset files | 9 |
| 178 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 309 |
| 179 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 180 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 181 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 182 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 183 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 184 | METHODS.md | quoted | `results/viirs-like/mean/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 317 |
| 185 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 297 |
| 186 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 187 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 188 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 189 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 190 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 191 | METHODS.md | quoted | `results/viirs-like/pw/identified_legacy_rule` |  | `pipelines/reharmonize/results/r3_identification.json` | 308 |
| 192 | METHODS.md | quoted | `results/viirs-like/mean/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.968 |
| 193 | METHODS.md | quoted | `results/viirs-like/pw/corr_one_vs_multi` |  | `pipelines/reharmonize/results/r4_anchor.json` | 0.975 |
| 194 | METHODS.md | quoted | `results/viirs-like/mean/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.044 |
| 195 | METHODS.md | quoted | `results/viirs-like/pw/df_correction` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.046 |
| 196 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.9894 |
| 197 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3688 |
| 198 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.2537 |
| 199 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0159 |
| 200 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0102 |
| 201 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/1` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 2.3170 |
| 202 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/2` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.5534 |
| 203 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/3` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0635 |
| 204 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/4` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0148 |
| 205 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/5` |  | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0168 |
| 206 | METHODS.md | computed | `link_sd_median:1` | `ntl_mean_rh` | dataset files | 0.618 |
| 207 | METHODS.md | computed | `link_sd_median:2` | `ntl_mean_rh` | dataset files | 0.444 |
| 208 | METHODS.md | computed | `link_sd_median:3` | `ntl_mean_rh` | dataset files | 0.383 |
| 209 | METHODS.md | computed | `link_sd_median:4` | `ntl_mean_rh` | dataset files | 0.171 |
| 210 | METHODS.md | computed | `link_sd_median:5` | `ntl_mean_rh` | dataset files | 0.131 |
| 211 | METHODS.md | computed | `link_ratio_median:1` | `ntl_mean_rh` | dataset files | 1.56 |
| 212 | METHODS.md | computed | `link_ratio_median:2` | `ntl_mean_rh` | dataset files | 1.13 |
| 213 | METHODS.md | computed | `link_ratio_median:3` | `ntl_mean_rh` | dataset files | 0.88 |
| 214 | METHODS.md | computed | `link_ratio_median:4` | `ntl_mean_rh` | dataset files | 0.78 |
| 215 | METHODS.md | computed | `link_ratio_median:5` | `ntl_mean_rh` | dataset files | 0.89 |
| 216 | METHODS.md | computed | `link_sd_median:1` | `ntl_pw_rh` | dataset files | 2.187 |
| 217 | METHODS.md | computed | `link_sd_median:2` | `ntl_pw_rh` | dataset files | 0.675 |
| 218 | METHODS.md | computed | `link_sd_median:3` | `ntl_pw_rh` | dataset files | 0.292 |
| 219 | METHODS.md | computed | `link_sd_median:4` | `ntl_pw_rh` | dataset files | 0.206 |
| 220 | METHODS.md | computed | `link_sd_median:5` | `ntl_pw_rh` | dataset files | 0.169 |
| 221 | METHODS.md | computed | `link_ratio_median:1` | `ntl_pw_rh` | dataset files | 70.82 |
| 222 | METHODS.md | computed | `link_ratio_median:2` | `ntl_pw_rh` | dataset files | 5.73 |
| 223 | METHODS.md | computed | `link_ratio_median:3` | `ntl_pw_rh` | dataset files | 1.94 |
| 224 | METHODS.md | computed | `link_ratio_median:4` | `ntl_pw_rh` | dataset files | 1.40 |
| 225 | METHODS.md | computed | `link_ratio_median:5` | `ntl_pw_rh` | dataset files | 1.21 |
| 226 | METHODS.md | computed | `dark_unit_years` | `ntl_mean_rh` | dataset files | 335 |
| 227 | METHODS.md | computed | `dark_unit_years` | `ntl_pw_rh` | dataset files | 592 |
| 228 | METHODS.md | quoted | `results/viirs-like/mean/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.079 |
| 229 | METHODS.md | quoted | `results/viirs-like/pw/max_abs_diff_ln_L` |  | `pipelines/reharmonize/results/r6_blur.json` | 0.114 |
| 230 | METHODS.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 231 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 232 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 233 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 234 | METHODS.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 235 | METHODS.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | yes |
| 236 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 237 | METHODS.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 238 | METHODS.md | quoted | `max of results/viirs-like/identity/*` |  | `pipelines/reharmonize/results/assemble_rh.json` | 1.1e-11 |
| 239 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 240 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 241 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 242 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/max_rel_diff_vs_panel` |  | `pipelines/reharmonize/results/rasters.json` | 9.1e-15 |
| 243 | METHODS.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 244 | METHODS.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 245 | INEQUALITY.md | computed | `median:2024` | `ntl_gini_rh` | dataset files | 0.976 |
| 246 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.167 |
| 247 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.449 |
| 248 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.616 |
| 249 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.455 |
| 250 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.206 |
| 251 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 0.661 |
| 252 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 253 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini_rh` | dataset files | −0.95 |
| 254 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi_rh` | dataset files | −0.94 |
| 255 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.16 |
| 256 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini_rh` | dataset files | 0.826 |
| 257 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini_rh` | dataset files | 0.794 |
| 258 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_rh` | dataset files | 0.759 |
| 259 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.691 |
| 260 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini_lit_rh` | dataset files | 0.241 |
| 261 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini_lit_rh` | dataset files | 0.305 |
| 262 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit_rh` | dataset files | 0.317 |
| 263 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.381 |
| 264 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini_rh` | dataset files | 0.907 |
| 265 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini_rh` | dataset files | 0.872 |
| 266 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_rh` | dataset files | 0.775 |
| 267 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_rh` | dataset files | 0.741 |
| 268 | INEQUALITY.md | computed | `median:1993` | `ntl_nldi_rh` | dataset files | 0.741 |
| 269 | INEQUALITY.md | computed | `median:2011` | `ntl_nldi_rh` | dataset files | 0.626 |
| 270 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi_rh` | dataset files | 0.590 |
| 271 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi_rh` | dataset files | 0.338 |
| 272 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini_lit_rh` | dataset files | 0.455 |
| 273 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini_lit_rh` | dataset files | 0.544 |
| 274 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit_rh` | dataset files | 0.342 |
| 275 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit_rh` | dataset files | 0.492 |
| 276 | INEQUALITY.md | computed | `median:1993` | `n_clusters_lit_rh` | dataset files | 1 |
| 277 | INEQUALITY.md | computed | `median:2011` | `n_clusters_lit_rh` | dataset files | 1 |
| 278 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit_rh` | dataset files | 3 |
| 279 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit_rh` | dataset files | 8 |
| 280 | INEQUALITY.md | computed | `median:1993` | `moran_i_rh` | dataset files | 0.783 |
| 281 | INEQUALITY.md | computed | `median:2011` | `moran_i_rh` | dataset files | 0.814 |
| 282 | INEQUALITY.md | computed | `median:2013` | `moran_i_rh` | dataset files | 0.653 |
| 283 | INEQUALITY.md | computed | `median:2024` | `moran_i_rh` | dataset files | 0.740 |
| 284 | INEQUALITY.md | computed | `median:1993` | `sett_gini_rh` | dataset files | 0.487 |
| 285 | INEQUALITY.md | computed | `median:2011` | `sett_gini_rh` | dataset files | 0.500 |
| 286 | INEQUALITY.md | computed | `median:2013` | `sett_gini_rh` | dataset files | 0.609 |
| 287 | INEQUALITY.md | computed | `median:2024` | `sett_gini_rh` | dataset files | 0.671 |
| 288 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.654 |
| 289 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.613 |
| 290 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.019 |
| 291 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.021 |
| 292 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | passes |
| 293 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 294 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.025 |
| 295 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | fails |
| 296 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 297 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.050 |
| 298 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 299 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 3.7 % |
| 300 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 19 % |
| 301 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 4 % |
| 302 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 2 % |
| 303 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 304 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 305 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 9 % |
| 306 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1 % |
| 307 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 308 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 309 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0 % |
| 310 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6.0 % |
| 311 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 35 % |
| 312 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 6 % |
| 313 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 2 % |
| 314 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 315 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 316 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 9 % |
| 317 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 318 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1 % |
| 319 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 320 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0 % |
| 321 | QUALITY.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 322 | QUALITY.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 323 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 324 | QUALITY.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 325 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 326 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 327 | QUALITY.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 328 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.670 |
| 329 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.587 |
| 330 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.735 |
| 331 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 332 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.663 |
| 333 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.559 |
| 334 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.743 |
| 335 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 336 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.594 |
| 337 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.490 |
| 338 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.686 |
| 339 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 340 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.703 |
| 341 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.615 |
| 342 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.771 |
| 343 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 344 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 345 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.557 |
| 346 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.725 |
| 347 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 348 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.563 |
| 349 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.466 |
| 350 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.652 |
| 351 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 352 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.533 |
| 353 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.413 |
| 354 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.633 |
| 355 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 356 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.496 |
| 357 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.367 |
| 358 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.609 |
| 359 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 360 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.696 |
| 361 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.604 |
| 362 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.768 |
| 363 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 324 |
| 364 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.775 |
| 365 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.692 |
| 366 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.835 |
| 367 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 325 |
| 368 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.854 |
| 369 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.805 |
| 370 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.891 |
| 371 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 339 |
| 372 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.129 |
| 373 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.008 |
| 374 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.248 |
| 375 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 376 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.090 |
| 377 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.188 |
| 378 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.014 |
| 379 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 319 |
| 380 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.089 |
| 381 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.028 |
| 382 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.191 |
| 383 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 384 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.063 |
| 385 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.064 |
| 386 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.186 |
| 387 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 388 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.076 |
| 389 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.194 |
| 390 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.042 |
| 391 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 309 |
| 392 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.755 |
| 393 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.684 |
| 394 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.807 |
| 395 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 396 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.743 |
| 397 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.655 |
| 398 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.810 |
| 399 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 400 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.741 |
| 401 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.657 |
| 402 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.812 |
| 403 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 404 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.710 |
| 405 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.640 |
| 406 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.765 |
| 407 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 408 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 409 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.565 |
| 410 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.731 |
| 411 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 412 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.573 |
| 413 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.457 |
| 414 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.673 |
| 415 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 416 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.624 |
| 417 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.514 |
| 418 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.719 |
| 419 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 420 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.576 |
| 421 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.465 |
| 422 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.680 |
| 423 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 424 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.430 |
| 425 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.321 |
| 426 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.531 |
| 427 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 314 |
| 428 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.459 |
| 429 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.327 |
| 430 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.563 |
| 431 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 325 |
| 432 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.472 |
| 433 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.349 |
| 434 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.572 |
| 435 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 339 |
| 436 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.120 |
| 437 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.007 |
| 438 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.241 |
| 439 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 440 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.079 |
| 441 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 442 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.019 |
| 443 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 304 |
| 444 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.048 |
| 445 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.077 |
| 446 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.165 |
| 447 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 448 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.154 |
| 449 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.022 |
| 450 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.271 |
| 451 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 452 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.053 |
| 453 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.185 |
| 454 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.081 |
| 455 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 302 |
| 456 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.20 |
| 457 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.04 |
| 458 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.06 |
| 459 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.03 |
| 460 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | +0.17 |
| 461 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.8 |
| 462 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.1 |
| 463 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −0.7 |
| 464 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | −1.0 |
| 465 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.8 |
| 466 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.2 |
| 467 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.192 |
| 468 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.808 |
| 469 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 470 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.346 |
| 471 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.462 |
| 472 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.269 |
| 473 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.54 |
| 474 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.00 |
| 475 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 476 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.06 |
| 477 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | +0.07 |
| 478 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.5 |
| 479 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.3 |
| 480 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.4 |
| 481 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.1 |
| 482 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | −0.2 |
| 483 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 3.3 |
| 484 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 485 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.577 |
| 486 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.654 |
| 487 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.808 |
| 488 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.923 |
| 489 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.038 |
| 490 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.20 |
| 491 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 1.00 |
| 492 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 25 |
| 493 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.52 |
| 494 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 1.00 |
| 495 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.61 |
| 496 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.59 |
| 497 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.64 |
| 498 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.83 |
| 499 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.46 |
| 500 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.51 |
| 501 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.44 |
| 502 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.72 |
| 503 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.172 |
| 504 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.231 |
| 505 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.3 % |
| 506 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.1 % |
| 507 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 508 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 95.0 % |
| 509 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 94.6 % |
| 510 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.080 |
| 511 | QUALITY.md | quoted | `C8/median_abs_error` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.200 |
| 512 | QUALITY.md | quoted | `C8/median_abs_error_persistence` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.235 |
| 513 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 514 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.8 % |
| 515 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 95.2 % |
| 516 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.4 % |
| 517 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 94.5 % |
| 518 | QUALITY.md | quoted | `C10/pooled_within_fifth` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.041 |
| 519 | QUALITY.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 520 | QUALITY.md | computed | `fifth_size:1` |  | dataset files | 69 |
| 521 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 34 |
| 522 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 46 |
| 523 | QUALITY.md | computed | `unidentified:1` | `ntl_mean_rh` | dataset files | 34 |
| 524 | QUALITY.md | computed | `unidentified:1` | `ntl_pw_rh` | dataset files | 46 |
| 525 | QUALITY.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 526 | QUALITY.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 527 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 528 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 529 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 530 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 531 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.778 |
| 532 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_ln_L_new_legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.934 |
| 533 | CHANGELOG.md | quoted | `results/viirs-like/mean/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 305 |
| 534 | CHANGELOG.md | quoted | `results/viirs-like/pw/identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 294 |
| 535 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.968 |
| 536 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_raw_ln_L_hat_identified_in_both` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.941 |
| 537 | CHANGELOG.md | quoted | `results/viirs-like/mean/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.196 |
| 538 | CHANGELOG.md | quoted | `results/viirs-like/pw/median_abs_diff_ln_L` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.286 |
| 539 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.618 |
| 540 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.443 |
| 541 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/new` |  | `pipelines/reharmonize/results/compare_legacy.json` | 2.187 |
| 542 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/legacy` |  | `pipelines/reharmonize/results/compare_legacy.json` | 0.460 |
| 543 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 544 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 545 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.7 % |
| 546 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 293 |
| 547 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.9 % |
| 548 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.0 % |
| 549 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.0 % |
| 550 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 273 |
| 551 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.6 % |
| 552 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.1 % |
| 553 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean_rh` | dataset files | El Alto |
| 554 | EXERCISES.md | computed | `max:2024` | `ntl_mean_rh` | dataset files | 32.11 |
| 555 | EXERCISES.md | computed | `median:2024` | `ntl_mean_rh` | dataset files | 0.028 |
| 556 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw_rh` | dataset files | Potosí |
| 557 | EXERCISES.md | computed | `max:2024` | `ntl_pw_rh` | dataset files | 83.24 |
| 558 | EXERCISES.md | computed | `median:2024` | `ntl_pw_rh` | dataset files | 1.337 |
| 559 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_mean_rh` | dataset files | 329 |
| 560 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_mean_rh` | dataset files | +1.114 |
| 561 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_pw_rh` | dataset files | 328 |
| 562 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_pw_rh` | dataset files | +0.607 |
| 563 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_mean_rh` | dataset files | +0.20 |
| 564 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_mean_rh` | dataset files | +0.04 |
| 565 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_mean_rh` | dataset files | +0.06 |
| 566 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_mean_rh` | dataset files | +0.03 |
| 567 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_mean_rh` | dataset files | +0.17 |
| 568 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_pw_rh` | dataset files | +0.54 |
| 569 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_pw_rh` | dataset files | 0.00 |
| 570 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_pw_rh` | dataset files | +0.07 |
| 571 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_pw_rh` | dataset files | +0.06 |
| 572 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_pw_rh` | dataset files | +0.07 |
| 573 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean_rh` | dataset files | +0.416 |
| 574 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean_rh` | dataset files | +0.064 |
| 575 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean_rh` | dataset files | +0.024 |
| 576 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean_rh` | dataset files | +0.072 |
| 577 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw_rh` | dataset files | +0.108 |
| 578 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw_rh` | dataset files | 0.000 |
| 579 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw_rh` | dataset files | +0.124 |
| 580 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw_rh` | dataset files | +0.069 |
| 581 | EXERCISES.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 35 |
| 582 | EXERCISES.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 583 | EXERCISES.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 584 | EXERCISES.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 585 | EXERCISES.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 586 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 3.36 |
| 587 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.39 |
| 588 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.12 |
| 589 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.40 |
| 590 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.29 |
| 591 | EXERCISES.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 23 |
| 592 | EXERCISES.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 593 | EXERCISES.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 594 | EXERCISES.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 595 | EXERCISES.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 596 | EXERCISES.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 72.77 |
| 597 | EXERCISES.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 3.75 |
| 598 | EXERCISES.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.77 |
| 599 | EXERCISES.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.50 |
| 600 | EXERCISES.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.39 |
| 601 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_max_rh` | dataset files | +0.79 |
| 602 | EXERCISES.md | computed | `dlog_median:2011:2013` | `ntl_mean_rh` | dataset files | +0.10 |
| 603 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max_rh` | dataset files | 0.600 |
| 604 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99_rh` | dataset files | 0.979 |
| 605 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90_rh` | dataset files | 0.978 |
| 606 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | 0.653 |
| 607 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | 0.658 |
| 608 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_rh` | dataset files | 0.691 |
| 609 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 610 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit_rh` | dataset files | 0.381 |
| 611 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.16 |
| 612 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within_rh` | dataset files | 0.167 |
| 613 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between_rh` | dataset files | 0.449 |
| 614 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_rh` | dataset files | 0.616 |
| 615 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within_rh` | dataset files | 0.455 |
| 616 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between_rh` | dataset files | 0.206 |
| 617 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_rh` | dataset files | 0.661 |
| 618 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 619 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 620 | AUDIT.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 621 | AUDIT.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 622 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 623 | AUDIT.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 624 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 625 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 626 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 627 | AUDIT.md | quoted | `results/viirs-like/passed` |  | `pipelines/reharmonize/results/gate.json` | passes |
| 628 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 629 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 630 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 631 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 632 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 633 | AUDIT.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 634 | AUDIT.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 635 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh.json` | 2.0e-14 |
| 636 | AUDIT.md | quoted | `results/viirs-like/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh.json` | 9.1e-15 |
| 637 | AUDIT.md | quoted | `results/viirs-like-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 638 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 639 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 640 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 641 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 642 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/files` |  | `pipelines/reharmonize/results/rasters.json` | 33 |
| 643 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/megabytes` |  | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 644 | rasters/README.md | quoted | `results/viirs-like-reharmonized/mean/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
| 645 | rasters/README.md | quoted | `results/viirs-like-reharmonized/pw/equal` |  | `pipelines/reharmonize/results/rasters.json` | passes |
