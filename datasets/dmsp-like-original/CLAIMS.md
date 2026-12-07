# Claims register: DMSP-like, original (NTL4Bolivia 2.2)

`dmsp-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-original`. The machine-readable list is
`validation/claims.json`. 491 claims.

Every number of 1.0's documents is also reproduced by the 2.2 files (`pipelines/docs/check_v1_claims.py`).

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
| 119 | METHODS.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 120 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 121 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 122 | METHODS.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 123 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 124 | METHODS.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 125 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 126 | METHODS.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 127 | INEQUALITY.md | computed | `median:2024` | `ntl_gini` | dataset files | 0.972 |
| 128 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_within` | dataset files | 0.121 |
| 129 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil_between` | dataset files | 0.543 |
| 130 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_pw_theil` | dataset files | 0.664 |
| 131 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within` | dataset files | 0.831 |
| 132 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between` | dataset files | 0.294 |
| 133 | INEQUALITY.md | computed | `agg:BO:2024` | `ntl_lpp_theil` | dataset files | 1.125 |
| 134 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.96 |
| 135 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_lpp_gini` | dataset files | −0.95 |
| 136 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_nldi` | dataset files | −0.95 |
| 137 | INEQUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit` | dataset files | +0.41 |
| 138 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini` | dataset files | 0.818 |
| 139 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini` | dataset files | 0.677 |
| 140 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini` | dataset files | 0.624 |
| 141 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini` | dataset files | 0.622 |
| 142 | INEQUALITY.md | computed | `median:1992` | `ntl_pw_gini_lit` | dataset files | 0.250 |
| 143 | INEQUALITY.md | computed | `median:2013` | `ntl_pw_gini_lit` | dataset files | 0.199 |
| 144 | INEQUALITY.md | computed | `median:2014` | `ntl_pw_gini_lit` | dataset files | 0.173 |
| 145 | INEQUALITY.md | computed | `median:2024` | `ntl_pw_gini_lit` | dataset files | 0.168 |
| 146 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini` | dataset files | 0.927 |
| 147 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini` | dataset files | 0.867 |
| 148 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini` | dataset files | 0.839 |
| 149 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini` | dataset files | 0.860 |
| 150 | INEQUALITY.md | computed | `median:1992` | `ntl_nldi` | dataset files | 0.843 |
| 151 | INEQUALITY.md | computed | `median:2013` | `ntl_nldi` | dataset files | 0.612 |
| 152 | INEQUALITY.md | computed | `median:2014` | `ntl_nldi` | dataset files | 0.445 |
| 153 | INEQUALITY.md | computed | `median:2024` | `ntl_nldi` | dataset files | 0.417 |
| 154 | INEQUALITY.md | computed | `median:1992` | `ntl_lpp_gini_lit` | dataset files | 0.574 |
| 155 | INEQUALITY.md | computed | `median:2013` | `ntl_lpp_gini_lit` | dataset files | 0.621 |
| 156 | INEQUALITY.md | computed | `median:2014` | `ntl_lpp_gini_lit` | dataset files | 0.594 |
| 157 | INEQUALITY.md | computed | `median:2024` | `ntl_lpp_gini_lit` | dataset files | 0.663 |
| 158 | INEQUALITY.md | computed | `median:1992` | `n_clusters_lit` | dataset files | 0 |
| 159 | INEQUALITY.md | computed | `median:2013` | `n_clusters_lit` | dataset files | 1 |
| 160 | INEQUALITY.md | computed | `median:2014` | `n_clusters_lit` | dataset files | 1 |
| 161 | INEQUALITY.md | computed | `median:2024` | `n_clusters_lit` | dataset files | 1 |
| 162 | INEQUALITY.md | computed | `median:1992` | `moran_i` | dataset files | 0.684 |
| 163 | INEQUALITY.md | computed | `median:2013` | `moran_i` | dataset files | 0.791 |
| 164 | INEQUALITY.md | computed | `median:2014` | `moran_i` | dataset files | 0.818 |
| 165 | INEQUALITY.md | computed | `median:2024` | `moran_i` | dataset files | 0.838 |
| 166 | INEQUALITY.md | computed | `median:1992` | `sett_gini` | dataset files | 0.477 |
| 167 | INEQUALITY.md | computed | `median:2013` | `sett_gini` | dataset files | 0.476 |
| 168 | INEQUALITY.md | computed | `median:2014` | `sett_gini` | dataset files | 0.468 |
| 169 | INEQUALITY.md | computed | `median:2024` | `sett_gini` | dataset files | 0.489 |
| 170 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.675 |
| 171 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 172 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.149 |
| 173 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.131 |
| 174 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | passes |
| 175 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 176 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.195 |
| 177 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | passes |
| 178 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 179 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.212 |
| 180 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 181 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 44.0 % |
| 182 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 99 % |
| 183 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 86 % |
| 184 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 54 % |
| 185 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 17 % |
| 186 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 2 % |
| 187 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 87 % |
| 188 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 43 % |
| 189 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 11 % |
| 190 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 3 % |
| 191 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0 % |
| 192 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 44.5 % |
| 193 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 99 % |
| 194 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 86 % |
| 195 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 55 % |
| 196 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 17 % |
| 197 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 2 % |
| 198 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 88 % |
| 199 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 43 % |
| 200 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 12 % |
| 201 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 3 % |
| 202 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0 % |
| 203 | QUALITY.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 204 | QUALITY.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 205 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 206 | QUALITY.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 207 | QUALITY.md | quoted | `30s/units_differing` |  | `datasets/_shared/membership/summary.json` | 49 |
| 208 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.680 |
| 209 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.561 |
| 210 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.772 |
| 211 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 212 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.685 |
| 213 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.554 |
| 214 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.783 |
| 215 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 216 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.632 |
| 217 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.518 |
| 218 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.725 |
| 219 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 220 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.703 |
| 221 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.571 |
| 222 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.797 |
| 223 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 224 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 225 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.546 |
| 226 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.757 |
| 227 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 228 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.566 |
| 229 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.452 |
| 230 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.660 |
| 231 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 232 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.559 |
| 233 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.429 |
| 234 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 235 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 236 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.560 |
| 237 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.437 |
| 238 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.668 |
| 239 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 240 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.768 |
| 241 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.657 |
| 242 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.844 |
| 243 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 159 |
| 244 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.806 |
| 245 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.723 |
| 246 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.859 |
| 247 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 212 |
| 248 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.799 |
| 249 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.726 |
| 250 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.849 |
| 251 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 285 |
| 252 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.211 |
| 253 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.044 |
| 254 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.357 |
| 255 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 256 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.284 |
| 257 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.056 |
| 258 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.464 |
| 259 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 94 |
| 260 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.331 |
| 261 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.159 |
| 262 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.472 |
| 263 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 264 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.058 |
| 265 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.184 |
| 266 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.297 |
| 267 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 94 |
| 268 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.138 |
| 269 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.277 |
| 270 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.035 |
| 271 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 157 |
| 272 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.278 |
| 273 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.118 |
| 274 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.403 |
| 275 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 276 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.334 |
| 277 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.195 |
| 278 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.442 |
| 279 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 280 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.027 |
| 281 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.152 |
| 282 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.115 |
| 283 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 210 |
| 284 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.745 |
| 285 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.620 |
| 286 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.828 |
| 287 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 288 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.721 |
| 289 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.591 |
| 290 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.815 |
| 291 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 292 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.752 |
| 293 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.660 |
| 294 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.821 |
| 295 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 296 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.663 |
| 297 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.518 |
| 298 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.759 |
| 299 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 300 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 301 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.481 |
| 302 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.723 |
| 303 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 304 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.574 |
| 305 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.449 |
| 306 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.671 |
| 307 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 308 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.582 |
| 309 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.448 |
| 310 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.693 |
| 311 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 312 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.618 |
| 313 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.508 |
| 314 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.712 |
| 315 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 316 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.544 |
| 317 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.373 |
| 318 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.670 |
| 319 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 160 |
| 320 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.546 |
| 321 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.417 |
| 322 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.653 |
| 323 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 208 |
| 324 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.529 |
| 325 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.405 |
| 326 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.624 |
| 327 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 283 |
| 328 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.186 |
| 329 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.024 |
| 330 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.334 |
| 331 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 332 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.317 |
| 333 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.088 |
| 334 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.514 |
| 335 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 92 |
| 336 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.321 |
| 337 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.148 |
| 338 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.471 |
| 339 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 340 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.029 |
| 341 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.197 |
| 342 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.254 |
| 343 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 92 |
| 344 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.200 |
| 345 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.351 |
| 346 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.018 |
| 347 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 158 |
| 348 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.307 |
| 349 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.153 |
| 350 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.433 |
| 351 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 352 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.384 |
| 353 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.236 |
| 354 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.501 |
| 355 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 356 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.053 |
| 357 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.196 |
| 358 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.090 |
| 359 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 206 |
| 360 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 361 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.83 |
| 362 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.41 |
| 363 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | +0.06 |
| 364 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.10 |
| 365 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 366 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 3.0 |
| 367 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 1.3 |
| 368 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −0.1 |
| 369 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | −1.9 |
| 370 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 371 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 372 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.097 |
| 373 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.290 |
| 374 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.935 |
| 375 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.161 |
| 376 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | n/a |
| 377 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 378 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | +0.45 |
| 379 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | +0.32 |
| 380 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.16 |
| 381 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −0.19 |
| 382 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 383 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 1.8 |
| 384 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 1.2 |
| 385 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −1.1 |
| 386 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | −3.0 |
| 387 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 388 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 389 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.258 |
| 390 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.323 |
| 391 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.323 |
| 392 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.129 |
| 393 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | n/a |
| 394 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.10 |
| 395 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.20 |
| 396 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 30 |
| 397 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.10 |
| 398 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.27 |
| 399 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 30 |
| 400 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.61 |
| 401 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.62 |
| 402 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.70 |
| 403 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.81 |
| 404 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.46 |
| 405 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.58 |
| 406 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.63 |
| 407 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.70 |
| 408 | QUALITY.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 409 | QUALITY.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 410 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 411 | QUALITY.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.96 |
| 412 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 413 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 414 | CHANGELOG.md | quoted | `dmsp-like/pw/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 415 | CHANGELOG.md | quoted | `dmsp-like/pw/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.3 % |
| 416 | CHANGELOG.md | quoted | `dmsp-like/pw/n` |  | `pipelines/originals/results/regression_vs_legacy.json` | 6,283 |
| 417 | CHANGELOG.md | quoted | `dmsp-like/total/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 418 | CHANGELOG.md | quoted | `dmsp-like/total/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 7.3 % |
| 419 | CHANGELOG.md | quoted | `dmsp-like/boundary/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0029 |
| 420 | CHANGELOG.md | quoted | `dmsp-like/mask/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0e+00 |
| 421 | CHANGELOG.md | quoted | `dmsp-like/units_with_masked_pixels_2013` |  | `pipelines/originals/results/regression_vs_legacy.json` | 95 |
| 422 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 423 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 424 | EXERCISES.md | computed | `zero_share` | `ntl_mean` | dataset files | 44.0 % |
| 425 | EXERCISES.md | computed | `always_lit` | `ntl_mean` | dataset files | 88 |
| 426 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 51.6 % |
| 427 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 28.9 % |
| 428 | EXERCISES.md | computed | `zero_share` | `ntl_pw` | dataset files | 44.5 % |
| 429 | EXERCISES.md | computed | `always_lit` | `ntl_pw` | dataset files | 86 |
| 430 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 52.0 % |
| 431 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 29.5 % |
| 432 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean` | dataset files | El Alto |
| 433 | EXERCISES.md | computed | `max:2024` | `ntl_mean` | dataset files | 108.16 |
| 434 | EXERCISES.md | computed | `median:2024` | `ntl_mean` | dataset files | 0.040 |
| 435 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw` | dataset files | El Alto |
| 436 | EXERCISES.md | computed | `max:2024` | `ntl_pw` | dataset files | 227.27 |
| 437 | EXERCISES.md | computed | `median:2024` | `ntl_pw` | dataset files | 0.864 |
| 438 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_mean` | dataset files | 203 |
| 439 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_mean` | dataset files | +1.072 |
| 440 | EXERCISES.md | computed | `dlog_n:2014:2024` | `ntl_pw` | dataset files | 200 |
| 441 | EXERCISES.md | computed | `dlog_median:2014:2024` | `ntl_pw` | dataset files | +0.744 |
| 442 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_mean` | dataset files | – |
| 443 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_mean` | dataset files | +0.83 |
| 444 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_mean` | dataset files | +0.41 |
| 445 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_mean` | dataset files | +0.06 |
| 446 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_mean` | dataset files | −0.10 |
| 447 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | `ntl_pw` | dataset files | – |
| 448 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | `ntl_pw` | dataset files | +0.45 |
| 449 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | `ntl_pw` | dataset files | +0.32 |
| 450 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | `ntl_pw` | dataset files | −0.16 |
| 451 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | `ntl_pw` | dataset files | −0.19 |
| 452 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.280 |
| 453 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.086 |
| 454 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | −0.001 |
| 455 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.091 |
| 456 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.205 |
| 457 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.043 |
| 458 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | 0.000 |
| 459 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.079 |
| 460 | EXERCISES.md | computed | `tv_mad:2020` |  | dataset files | 0.003 |
| 461 | EXERCISES.md | computed | `mask_flag_unit_years` |  | dataset files | 134 |
| 462 | EXERCISES.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 463 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max` | dataset files | 0.855 |
| 464 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99` | dataset files | 0.951 |
| 465 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90` | dataset files | 0.977 |
| 466 | EXERCISES.md | computed | `national:2014` | `pop_share_lit` | dataset files | 71.5 % |
| 467 | EXERCISES.md | computed | `national:2024` | `pop_share_lit` | dataset files | 77.6 % |
| 468 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_mean.json` | 0.674 |
| 469 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/dmsp-like-original/ntl_pw.json` | 0.627 |
| 470 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini` | dataset files | 0.622 |
| 471 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.96 |
| 472 | EXERCISES.md | computed | `median:2024` | `ntl_pw_gini_lit` | dataset files | 0.168 |
| 473 | EXERCISES.md | computed | `rho:2024:pop_share_lit` | `ntl_pw_gini_lit` | dataset files | +0.41 |
| 474 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_within` | dataset files | 0.121 |
| 475 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil_between` | dataset files | 0.543 |
| 476 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_pw_theil` | dataset files | 0.664 |
| 477 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_within` | dataset files | 0.831 |
| 478 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil_between` | dataset files | 0.294 |
| 479 | EXERCISES.md | computed | `agg:BO:2024` | `ntl_lpp_theil` | dataset files | 1.125 |
| 480 | AUDIT.md | quoted | `30s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 481 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 482 | AUDIT.md | quoted | `dmsp-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 483 | AUDIT.md | quoted | `dmsp-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 1.7e-12 |
| 484 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 485 | AUDIT.md | quoted | `max of dmsp-like/inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal.json` | 7.7e-14 |
| 486 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 487 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 488 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 489 | AUDIT.md | quoted | `results/dmsp-like-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 490 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 491 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
