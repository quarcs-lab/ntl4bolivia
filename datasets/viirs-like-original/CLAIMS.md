# Claims register: VIIRS-like, original (NTL4Bolivia 2.2)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-original`. The machine-readable list is
`validation/claims.json`. 468 claims.

Every number of 1.0's documents is also reproduced by the 2.2 files (`pipelines/docs/check_v1_claims.py`).

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` |  | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 3 | README.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.9 % |
| 4 | README.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.0 % |
| 5 | README.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 6 | README.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.6 % |
| 7 | README.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.0 % |
| 8 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.647 |
| 9 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.568 |
| 10 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.713 |
| 11 | README.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.619 |
| 12 | README.md | quoted | `C5/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.542 |
| 13 | README.md | quoted | `C5/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.684 |
| 14 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.019 |
| 15 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.062 |
| 16 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.102 |
| 17 | README.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.021 |
| 18 | README.md | quoted | `C4/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.063 |
| 19 | README.md | quoted | `C4/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.096 |
| 20 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.002 |
| 21 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.076 |
| 22 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.066 |
| 23 | README.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.063 |
| 24 | README.md | quoted | `C3/mean_ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.001 |
| 25 | README.md | quoted | `C3/mean_ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.126 |
| 26 | README.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | fails |
| 27 | README.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | fails |
| 28 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.76 |
| 29 | README.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1.00 |
| 30 | README.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 3.7 % |
| 31 | README.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 6.0 % |
| 32 | README.md | computed | `dlog_median:2011:2013:1` | `ntl_mean` | dataset files | +1.36 |
| 33 | README.md | computed | `dlog_median:2011:2013:5` | `ntl_mean` | dataset files | +0.09 |
| 34 | README.md | computed | `dlog_median:2011:2013:1` | `ntl_pw` | dataset files | +5.51 |
| 35 | README.md | computed | `dlog_median:2011:2013:5` | `ntl_pw` | dataset files | +0.36 |
| 36 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 11,319 |
| 37 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 38 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_mean` | dataset files | 4 |
| 39 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean` | dataset files | 294 |
| 40 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 41 | DATA_GUIDE.md | computed | `zero_units:2024` | `ntl_pw` | dataset files | 4 |
| 42 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw` | dataset files | 274 |
| 43 | DATA_GUIDE.md | quoted | `by_statistic/ntl_min/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 100 % |
| 44 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 94 % |
| 45 | DATA_GUIDE.md | quoted | `by_statistic/ntl_p90/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 72 % |
| 46 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 46 % |
| 47 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:1` | `ntl_mean` | dataset files | +1.36 |
| 48 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:2` | `ntl_mean` | dataset files | +0.44 |
| 49 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:3` | `ntl_mean` | dataset files | +0.03 |
| 50 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:4` | `ntl_mean` | dataset files | −0.12 |
| 51 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:5` | `ntl_mean` | dataset files | +0.09 |
| 52 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:1` | `ntl_mean` | dataset files | 46 |
| 53 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:2` | `ntl_mean` | dataset files | 67 |
| 54 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:3` | `ntl_mean` | dataset files | 67 |
| 55 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:4` | `ntl_mean` | dataset files | 69 |
| 56 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:5` | `ntl_mean` | dataset files | 68 |
| 57 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:1` | `ntl_pw` | dataset files | +5.51 |
| 58 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:2` | `ntl_pw` | dataset files | +1.78 |
| 59 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:3` | `ntl_pw` | dataset files | +0.67 |
| 60 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:4` | `ntl_pw` | dataset files | +0.43 |
| 61 | DATA_GUIDE.md | computed | `dlog_median:2011:2013:5` | `ntl_pw` | dataset files | +0.36 |
| 62 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:1` | `ntl_pw` | dataset files | 39 |
| 63 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:2` | `ntl_pw` | dataset files | 67 |
| 64 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:3` | `ntl_pw` | dataset files | 66 |
| 65 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:4` | `ntl_pw` | dataset files | 69 |
| 66 | DATA_GUIDE.md | computed | `dlog_n:2011:2013:5` | `ntl_pw` | dataset files | 68 |
| 67 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | fails |
| 68 | DATA_GUIDE.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | fails |
| 69 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.9 % |
| 70 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.0 % |
| 71 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_mean` | dataset files | 329 |
| 72 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_mean` | dataset files | 319 |
| 73 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.6 % |
| 74 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.0 % |
| 75 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | `ntl_pw` | dataset files | 328 |
| 76 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | `ntl_pw` | dataset files | 301 |
| 77 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.56 |
| 78 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.09 |
| 79 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | −0.05 |
| 80 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.07 |
| 81 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.23 |
| 82 | DATA_GUIDE.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.01 |
| 83 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | +0.06 |
| 84 | DATA_GUIDE.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.07 |
| 85 | DATA_GUIDE.md | computed | `tv_mad:2015` |  | dataset files | 0.009 |
| 86 | DATA_GUIDE.md | computed | `tv_mad:2020` |  | dataset files | 0.005 |
| 87 | DATA_GUIDE.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 88 | DATA_GUIDE.md | computed | `mask_flag_unit_years` |  | dataset files | 126 |
| 89 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 90 | DATA_GUIDE.md | computed | `n_px_min` |  | dataset files | 59 |
| 91 | DATA_GUIDE.md | computed | `n_px_min_unit` |  | dataset files | Tito Yupanqui |
| 92 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 93 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 94 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_mean/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.731 |
| 95 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.09 |
| 96 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | −0.2 |
| 97 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sum/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.731 |
| 98 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.14 |
| 99 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +1.1 |
| 100 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_p99/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.308 |
| 101 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.66 |
| 102 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +10.6 |
| 103 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_max/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 104 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.37 |
| 105 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.4 |
| 106 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_sd/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 107 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.69 |
| 108 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +5.4 |
| 109 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 110 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.56 |
| 111 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +4.6 |
| 112 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_p90/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 113 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/seam_median_change` |  | `pipelines/reharmonize/results/seam_stats.json` | +0.72 |
| 114 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/z` |  | `pipelines/reharmonize/results/seam_stats.json` | +8.0 |
| 115 | DATA_GUIDE.md | quoted | `results/viirs-like/by_statistic/ntl_pw_sd/original/rank_p` |  | `pipelines/reharmonize/results/seam_stats.json` | 0.038 |
| 116 | METHODS.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 117 | METHODS.md | quoted | `15s/pixels_total_ee` |  | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 118 | METHODS.md | quoted | `15s/pixels_total_exact` |  | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 119 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 120 | METHODS.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 121 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 122 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 123 | METHODS.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 124 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 125 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 126 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 127 | METHODS.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 128 | INEQUALITY.md | computed | `median:2024` | `ntl_gini` | dataset files | 0.973 |
| 129 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within` | dataset files | 0.166 |
| 130 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between` | dataset files | 0.447 |
| 131 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil` | dataset files | 0.613 |
| 132 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within` | dataset files | 0.478 |
| 133 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between` | dataset files | 0.197 |
| 134 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil` | dataset files | 0.675 |
| 135 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.92 |
| 136 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini` | dataset files | −0.95 |
| 137 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi` | dataset files | −0.94 |
| 138 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit` | dataset files | +0.20 |
| 139 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini` | dataset files | 0.826 |
| 140 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini` | dataset files | 0.794 |
| 141 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini` | dataset files | 0.756 |
| 142 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini` | dataset files | 0.686 |
| 143 | INEQUALITY.md | computed | `median:1993` | `ntl_pw_gini_lit` | dataset files | 0.241 |
| 144 | INEQUALITY.md | computed | `median:2011` | `ntl_pw_gini_lit` | dataset files | 0.305 |
| 145 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit` | dataset files | 0.317 |
| 146 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit` | dataset files | 0.364 |
| 147 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini` | dataset files | 0.907 |
| 148 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini` | dataset files | 0.872 |
| 149 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini` | dataset files | 0.767 |
| 150 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini` | dataset files | 0.743 |
| 151 | INEQUALITY.md | computed | `median:1993` | `ntl_nldi` | dataset files | 0.741 |
| 152 | INEQUALITY.md | computed | `median:2011` | `ntl_nldi` | dataset files | 0.626 |
| 153 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi` | dataset files | 0.543 |
| 154 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi` | dataset files | 0.310 |
| 155 | INEQUALITY.md | computed | `median:1993` | `ntl_lpp_gini_lit` | dataset files | 0.455 |
| 156 | INEQUALITY.md | computed | `median:2011` | `ntl_lpp_gini_lit` | dataset files | 0.544 |
| 157 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit` | dataset files | 0.342 |
| 158 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit` | dataset files | 0.500 |
| 159 | INEQUALITY.md | computed | `median:1993` | `n_clusters_lit` | dataset files | 1 |
| 160 | INEQUALITY.md | computed | `median:2011` | `n_clusters_lit` | dataset files | 1 |
| 161 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit` | dataset files | 3 |
| 162 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit` | dataset files | 8 |
| 163 | INEQUALITY.md | computed | `median:1993` | `moran_i` | dataset files | 0.783 |
| 164 | INEQUALITY.md | computed | `median:2011` | `moran_i` | dataset files | 0.814 |
| 165 | INEQUALITY.md | computed | `median:2013` | `moran_i` | dataset files | 0.690 |
| 166 | INEQUALITY.md | computed | `median:2024` | `moran_i` | dataset files | 0.749 |
| 167 | INEQUALITY.md | computed | `median:1993` | `sett_gini` | dataset files | 0.487 |
| 168 | INEQUALITY.md | computed | `median:2011` | `sett_gini` | dataset files | 0.500 |
| 169 | INEQUALITY.md | computed | `median:2013` | `sett_gini` | dataset files | 0.609 |
| 170 | INEQUALITY.md | computed | `median:2024` | `sett_gini` | dataset files | 0.662 |
| 171 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.647 |
| 172 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.619 |
| 173 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.019 |
| 174 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.021 |
| 175 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | fails |
| 176 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.76 |
| 177 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.002 |
| 178 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | fails |
| 179 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1.00 |
| 180 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.063 |
| 181 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 182 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 3.7 % |
| 183 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 19 % |
| 184 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 4 % |
| 185 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 2 % |
| 186 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 187 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 188 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 9 % |
| 189 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 1 % |
| 190 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 191 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 192 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 193 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 6.0 % |
| 194 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 35 % |
| 195 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 6 % |
| 196 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 2 % |
| 197 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 198 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 199 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 9 % |
| 200 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1 % |
| 201 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 202 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 203 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 204 | QUALITY.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 205 | QUALITY.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 206 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 207 | QUALITY.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 208 | QUALITY.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 209 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.699 |
| 210 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.623 |
| 211 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.758 |
| 212 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 213 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.637 |
| 214 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.520 |
| 215 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.730 |
| 216 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 217 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.586 |
| 218 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.481 |
| 219 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.680 |
| 220 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 221 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.713 |
| 222 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.623 |
| 223 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.778 |
| 224 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 225 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.638 |
| 226 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.535 |
| 227 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.716 |
| 228 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 229 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.561 |
| 230 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.464 |
| 231 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.650 |
| 232 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 233 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.513 |
| 234 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.388 |
| 235 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.621 |
| 236 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 237 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.490 |
| 238 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.360 |
| 239 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.604 |
| 240 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 241 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.646 |
| 242 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.541 |
| 243 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.728 |
| 244 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 245 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.781 |
| 246 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.701 |
| 247 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.840 |
| 248 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 249 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.858 |
| 250 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.810 |
| 251 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.894 |
| 252 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 253 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.129 |
| 254 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.008 |
| 255 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.248 |
| 256 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 319 |
| 257 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.090 |
| 258 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.188 |
| 259 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.014 |
| 260 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 319 |
| 261 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.004 |
| 262 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.123 |
| 263 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.115 |
| 264 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 265 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.128 |
| 266 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.002 |
| 267 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.257 |
| 268 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 269 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.139 |
| 270 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.255 |
| 271 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.019 |
| 272 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 273 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.782 |
| 274 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.715 |
| 275 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.830 |
| 276 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 277 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.732 |
| 278 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.639 |
| 279 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.806 |
| 280 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 281 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.743 |
| 282 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.659 |
| 283 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.814 |
| 284 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 285 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.748 |
| 286 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.685 |
| 287 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.795 |
| 288 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 289 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.650 |
| 290 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.552 |
| 291 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.728 |
| 292 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 293 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.576 |
| 294 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.461 |
| 295 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.676 |
| 296 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 297 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.618 |
| 298 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.506 |
| 299 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.715 |
| 300 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 301 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.577 |
| 302 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.466 |
| 303 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.682 |
| 304 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 305 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.459 |
| 306 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.353 |
| 307 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.557 |
| 308 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 309 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.452 |
| 310 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.318 |
| 311 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.557 |
| 312 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 313 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.474 |
| 314 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.351 |
| 315 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.574 |
| 316 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 317 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.120 |
| 318 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.007 |
| 319 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.241 |
| 320 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 304 |
| 321 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.079 |
| 322 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.185 |
| 323 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.019 |
| 324 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 304 |
| 325 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.059 |
| 326 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.186 |
| 327 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.070 |
| 328 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 329 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.354 |
| 330 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.237 |
| 331 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.455 |
| 332 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 333 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.105 |
| 334 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.227 |
| 335 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.021 |
| 336 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 337 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +1.36 |
| 338 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.44 |
| 339 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.03 |
| 340 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.12 |
| 341 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.09 |
| 342 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 12.8 |
| 343 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 5.3 |
| 344 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −1.0 |
| 345 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −1.9 |
| 346 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.3 |
| 347 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 7.7 |
| 348 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.038 |
| 349 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.077 |
| 350 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.231 |
| 351 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.077 |
| 352 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.654 |
| 353 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.038 |
| 354 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +5.51 |
| 355 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +1.78 |
| 356 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.67 |
| 357 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.43 |
| 358 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.36 |
| 359 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 38.9 |
| 360 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 19.1 |
| 361 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 4.3 |
| 362 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 3.1 |
| 363 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 2.5 |
| 364 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 32.3 |
| 365 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 366 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 367 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 368 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 369 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.077 |
| 370 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 371 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.24 |
| 372 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 1.00 |
| 373 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 25 |
| 374 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.64 |
| 375 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1.00 |
| 376 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.61 |
| 377 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.62 |
| 378 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.70 |
| 379 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.81 |
| 380 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.46 |
| 381 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.58 |
| 382 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.63 |
| 383 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.70 |
| 384 | QUALITY.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 385 | QUALITY.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 386 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 387 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.92 |
| 388 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 389 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 390 | CHANGELOG.md | quoted | `viirs-like/pw/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0143 |
| 391 | CHANGELOG.md | quoted | `viirs-like/pw/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.2 % |
| 392 | CHANGELOG.md | quoted | `viirs-like/pw/n` |  | `pipelines/originals/results/regression_vs_legacy.json` | 10,610 |
| 393 | CHANGELOG.md | quoted | `viirs-like/pw_above_p25/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 2.0 % |
| 394 | CHANGELOG.md | quoted | `viirs-like/total/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 395 | CHANGELOG.md | quoted | `viirs-like/total/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 3.7 % |
| 396 | CHANGELOG.md | quoted | `viirs-like/boundary/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 397 | CHANGELOG.md | quoted | `viirs-like/mask/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.6e-11 |
| 398 | CHANGELOG.md | quoted | `viirs-like/units_with_masked_pixels_2013` |  | `pipelines/originals/results/regression_vs_legacy.json` | 128 |
| 399 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 400 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 401 | EXERCISES.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 402 | EXERCISES.md | computed | `always_lit` | `ntl_mean` | dataset files | 294 |
| 403 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.9 % |
| 404 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.0 % |
| 405 | EXERCISES.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 406 | EXERCISES.md | computed | `always_lit` | `ntl_pw` | dataset files | 274 |
| 407 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.6 % |
| 408 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.0 % |
| 409 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean` | dataset files | El Alto |
| 410 | EXERCISES.md | computed | `max:2024` | `ntl_mean` | dataset files | 32.18 |
| 411 | EXERCISES.md | computed | `median:2024` | `ntl_mean` | dataset files | 0.031 |
| 412 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw` | dataset files | Potosí |
| 413 | EXERCISES.md | computed | `max:2024` | `ntl_pw` | dataset files | 83.32 |
| 414 | EXERCISES.md | computed | `median:2024` | `ntl_pw` | dataset files | 1.374 |
| 415 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_mean` | dataset files | 329 |
| 416 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_mean` | dataset files | +1.122 |
| 417 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_pw` | dataset files | 328 |
| 418 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_pw` | dataset files | +0.640 |
| 419 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_mean` | dataset files | +1.36 |
| 420 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_mean` | dataset files | +0.44 |
| 421 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_mean` | dataset files | +0.03 |
| 422 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_mean` | dataset files | −0.12 |
| 423 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_mean` | dataset files | +0.09 |
| 424 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_pw` | dataset files | +5.51 |
| 425 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_pw` | dataset files | +1.78 |
| 426 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_pw` | dataset files | +0.67 |
| 427 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_pw` | dataset files | +0.43 |
| 428 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_pw` | dataset files | +0.36 |
| 429 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.560 |
| 430 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.091 |
| 431 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | −0.053 |
| 432 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.068 |
| 433 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.226 |
| 434 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.005 |
| 435 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | +0.063 |
| 436 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.069 |
| 437 | EXERCISES.md | computed | `tv_mad:2020` |  | dataset files | 0.005 |
| 438 | EXERCISES.md | computed | `mask_flag_unit_years` |  | dataset files | 126 |
| 439 | EXERCISES.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 440 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max` | dataset files | 0.584 |
| 441 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99` | dataset files | 0.980 |
| 442 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90` | dataset files | 0.977 |
| 443 | EXERCISES.md | computed | `national:2013` | `pop_share_lit` | dataset files | 74.2 % |
| 444 | EXERCISES.md | computed | `national:2024` | `pop_share_lit` | dataset files | 81.3 % |
| 445 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.638 |
| 446 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.650 |
| 447 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini` | dataset files | 0.686 |
| 448 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.92 |
| 449 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit` | dataset files | 0.364 |
| 450 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit` | dataset files | +0.20 |
| 451 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within` | dataset files | 0.166 |
| 452 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between` | dataset files | 0.447 |
| 453 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil` | dataset files | 0.613 |
| 454 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within` | dataset files | 0.478 |
| 455 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between` | dataset files | 0.197 |
| 456 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil` | dataset files | 0.675 |
| 457 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 458 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 459 | AUDIT.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 460 | AUDIT.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 461 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 462 | AUDIT.md | quoted | `max of viirs-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 9.8e-14 |
| 463 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 464 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 465 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 466 | AUDIT.md | quoted | `results/viirs-like-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 467 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 468 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
