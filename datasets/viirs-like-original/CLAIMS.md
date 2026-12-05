# Claims register: VIIRS-like, original (NTL4Bolivia 2.0)

`viirs-like-original` · NTL4Bolivia 2.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`) and, for a fact about a statistic, the column it is computed on; `verify_claims.py`
  re-derives each one with separate code (the csv module, no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-original`. The machine-readable list is
`validation/claims.json`. 411 claims.

Every number of 1.0's documents is also reproduced by the 2.0 files (`pipelines/docs/check_v1_claims.py`).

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
| 120 | METHODS.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 121 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 122 | METHODS.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 123 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 124 | METHODS.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_max/max_rel` |  | `pipelines/originals/results/check_ee.json` | 0.0e+00 |
| 125 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 126 | METHODS.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 127 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.647 |
| 128 | QUALITY.md | quoted | `C5/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.619 |
| 129 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.019 |
| 130 | QUALITY.md | quoted | `C4/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.021 |
| 131 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | fails |
| 132 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.76 |
| 133 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.002 |
| 134 | QUALITY.md | quoted | `C1/passes` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | fails |
| 135 | QUALITY.md | quoted | `C2/power/0.5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1.00 |
| 136 | QUALITY.md | quoted | `C3/mean_rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.063 |
| 137 | QUALITY.md | computed | `rows` |  | dataset files | 11,319 |
| 138 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 3.7 % |
| 139 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 19 % |
| 140 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 4 % |
| 141 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 2 % |
| 142 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 143 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 144 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 9 % |
| 145 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 1 % |
| 146 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 147 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 148 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0 % |
| 149 | QUALITY.md | quoted | `C7/overall` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 6.0 % |
| 150 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 35 % |
| 151 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 6 % |
| 152 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 2 % |
| 153 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 154 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 155 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 9 % |
| 156 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1 % |
| 157 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 158 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 159 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0 % |
| 160 | QUALITY.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 161 | QUALITY.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 162 | QUALITY.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 163 | QUALITY.md | quoted | `15s/units_differing` |  | `datasets/_shared/membership/summary.json` | 91 |
| 164 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.699 |
| 165 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.623 |
| 166 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.758 |
| 167 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 168 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.637 |
| 169 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.520 |
| 170 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.730 |
| 171 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 172 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.586 |
| 173 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.481 |
| 174 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.680 |
| 175 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 176 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.713 |
| 177 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.623 |
| 178 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.778 |
| 179 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 180 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.638 |
| 181 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.535 |
| 182 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.716 |
| 183 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 184 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.561 |
| 185 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.464 |
| 186 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.650 |
| 187 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 188 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.513 |
| 189 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.388 |
| 190 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.621 |
| 191 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 192 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.490 |
| 193 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.360 |
| 194 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.604 |
| 195 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 196 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.646 |
| 197 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.541 |
| 198 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.728 |
| 199 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 324 |
| 200 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.781 |
| 201 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.701 |
| 202 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.840 |
| 203 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 327 |
| 204 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.858 |
| 205 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.810 |
| 206 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.894 |
| 207 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 339 |
| 208 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.129 |
| 209 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.008 |
| 210 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.248 |
| 211 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 319 |
| 212 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.090 |
| 213 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.188 |
| 214 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.014 |
| 215 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 319 |
| 216 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.004 |
| 217 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.123 |
| 218 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.115 |
| 219 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 220 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.128 |
| 221 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.002 |
| 222 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.257 |
| 223 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 224 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.139 |
| 225 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.255 |
| 226 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.019 |
| 227 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 311 |
| 228 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.782 |
| 229 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.715 |
| 230 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.830 |
| 231 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 232 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.732 |
| 233 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.639 |
| 234 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.806 |
| 235 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 236 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.743 |
| 237 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.659 |
| 238 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.814 |
| 239 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 240 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.748 |
| 241 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.685 |
| 242 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.795 |
| 243 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 244 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.650 |
| 245 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.552 |
| 246 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.728 |
| 247 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 248 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.576 |
| 249 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.461 |
| 250 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.676 |
| 251 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 252 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.618 |
| 253 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.506 |
| 254 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.715 |
| 255 | QUALITY.md | quoted | `C5/rho/ids 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 256 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.577 |
| 257 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.466 |
| 258 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.682 |
| 259 | QUALITY.md | quoted | `C5/rho/ids 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 260 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.459 |
| 261 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.353 |
| 262 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.557 |
| 263 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 314 |
| 264 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.452 |
| 265 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.318 |
| 266 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.557 |
| 267 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 327 |
| 268 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.474 |
| 269 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.351 |
| 270 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.574 |
| 271 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 339 |
| 272 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.120 |
| 273 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.007 |
| 274 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.241 |
| 275 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 304 |
| 276 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.079 |
| 277 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.185 |
| 278 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.019 |
| 279 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 304 |
| 280 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.059 |
| 281 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.186 |
| 282 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.070 |
| 283 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 284 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.354 |
| 285 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.237 |
| 286 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.455 |
| 287 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 288 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.105 |
| 289 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | −0.227 |
| 290 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.021 |
| 291 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 303 |
| 292 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +1.36 |
| 293 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.44 |
| 294 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.03 |
| 295 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.12 |
| 296 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | +0.09 |
| 297 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 12.8 |
| 298 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 5.3 |
| 299 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −1.0 |
| 300 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −1.9 |
| 301 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | −0.3 |
| 302 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 7.7 |
| 303 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.038 |
| 304 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.077 |
| 305 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.231 |
| 306 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.077 |
| 307 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.654 |
| 308 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.038 |
| 309 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +5.51 |
| 310 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +1.78 |
| 311 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.67 |
| 312 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.43 |
| 313 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | +0.36 |
| 314 | QUALITY.md | quoted | `C1/by_fifth/1/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 38.9 |
| 315 | QUALITY.md | quoted | `C1/by_fifth/2/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 19.1 |
| 316 | QUALITY.md | quoted | `C1/by_fifth/3/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 4.3 |
| 317 | QUALITY.md | quoted | `C1/by_fifth/4/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 3.1 |
| 318 | QUALITY.md | quoted | `C1/by_fifth/5/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 2.5 |
| 319 | QUALITY.md | quoted | `C1/gradient/z` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 32.3 |
| 320 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 321 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 322 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 323 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 324 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.077 |
| 325 | QUALITY.md | quoted | `C1/gradient/rank_p` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.038 |
| 326 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.24 |
| 327 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 1.00 |
| 328 | QUALITY.md | quoted | `C1/ordinary_windows` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 25 |
| 329 | QUALITY.md | quoted | `C2/power/0.25` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.64 |
| 330 | QUALITY.md | quoted | `C2/power/1.0` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 1.00 |
| 331 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.61 |
| 332 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.62 |
| 333 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.70 |
| 334 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.81 |
| 335 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.46 |
| 336 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.58 |
| 337 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.63 |
| 338 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.70 |
| 339 | QUALITY.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 340 | QUALITY.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 341 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` |  | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 342 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 343 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 344 | CHANGELOG.md | quoted | `viirs-like/pw/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0143 |
| 345 | CHANGELOG.md | quoted | `viirs-like/pw/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.2 % |
| 346 | CHANGELOG.md | quoted | `viirs-like/pw/n` |  | `pipelines/originals/results/regression_vs_legacy.json` | 10,610 |
| 347 | CHANGELOG.md | quoted | `viirs-like/pw_above_p25/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 2.0 % |
| 348 | CHANGELOG.md | quoted | `viirs-like/total/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0041 |
| 349 | CHANGELOG.md | quoted | `viirs-like/total/share_abs_gt_0.10` |  | `pipelines/originals/results/regression_vs_legacy.json` | 3.7 % |
| 350 | CHANGELOG.md | quoted | `viirs-like/boundary/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 0.0032 |
| 351 | CHANGELOG.md | quoted | `viirs-like/mask/median_abs` |  | `pipelines/originals/results/regression_vs_legacy.json` | 8.6e-11 |
| 352 | CHANGELOG.md | quoted | `viirs-like/units_with_masked_pixels_2013` |  | `pipelines/originals/results/regression_vs_legacy.json` | 128 |
| 353 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 354 | EXERCISES.md | computed | `rows` |  | dataset files | 11,319 |
| 355 | EXERCISES.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 356 | EXERCISES.md | computed | `always_lit` | `ntl_mean` | dataset files | 294 |
| 357 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.9 % |
| 358 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.0 % |
| 359 | EXERCISES.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 360 | EXERCISES.md | computed | `always_lit` | `ntl_pw` | dataset files | 274 |
| 361 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.6 % |
| 362 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.0 % |
| 363 | EXERCISES.md | computed | `max_unit:2024` | `ntl_mean` | dataset files | El Alto |
| 364 | EXERCISES.md | computed | `max:2024` | `ntl_mean` | dataset files | 32.18 |
| 365 | EXERCISES.md | computed | `median:2024` | `ntl_mean` | dataset files | 0.031 |
| 366 | EXERCISES.md | computed | `max_unit:2024` | `ntl_pw` | dataset files | Potosí |
| 367 | EXERCISES.md | computed | `max:2024` | `ntl_pw` | dataset files | 83.32 |
| 368 | EXERCISES.md | computed | `median:2024` | `ntl_pw` | dataset files | 1.374 |
| 369 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_mean` | dataset files | 329 |
| 370 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_mean` | dataset files | +1.122 |
| 371 | EXERCISES.md | computed | `dlog_n:2013:2024` | `ntl_pw` | dataset files | 328 |
| 372 | EXERCISES.md | computed | `dlog_median:2013:2024` | `ntl_pw` | dataset files | +0.640 |
| 373 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_mean` | dataset files | +1.36 |
| 374 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_mean` | dataset files | +0.44 |
| 375 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_mean` | dataset files | +0.03 |
| 376 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_mean` | dataset files | −0.12 |
| 377 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_mean` | dataset files | +0.09 |
| 378 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | `ntl_pw` | dataset files | +5.51 |
| 379 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | `ntl_pw` | dataset files | +1.78 |
| 380 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | `ntl_pw` | dataset files | +0.67 |
| 381 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | `ntl_pw` | dataset files | +0.43 |
| 382 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | `ntl_pw` | dataset files | +0.36 |
| 383 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_mean` | dataset files | +0.560 |
| 384 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_mean` | dataset files | +0.091 |
| 385 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_mean` | dataset files | −0.053 |
| 386 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_mean` | dataset files | +0.068 |
| 387 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | `ntl_pw` | dataset files | +0.226 |
| 388 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | `ntl_pw` | dataset files | +0.005 |
| 389 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | `ntl_pw` | dataset files | +0.063 |
| 390 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | `ntl_pw` | dataset files | +0.069 |
| 391 | EXERCISES.md | computed | `tv_mad:2020` |  | dataset files | 0.005 |
| 392 | EXERCISES.md | computed | `mask_flag_unit_years` |  | dataset files | 126 |
| 393 | EXERCISES.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 394 | EXERCISES.md | computed | `rho_head:2024` | `ntl_max` | dataset files | 0.584 |
| 395 | EXERCISES.md | computed | `rho_head:2024` | `ntl_p99` | dataset files | 0.980 |
| 396 | EXERCISES.md | computed | `rho_head:2024` | `ntl_pw_p90` | dataset files | 0.977 |
| 397 | EXERCISES.md | computed | `national:2013` | `pop_share_lit` | dataset files | 74.2 % |
| 398 | EXERCISES.md | computed | `national:2024` | `pop_share_lit` | dataset files | 81.3 % |
| 399 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_mean.json` | 0.638 |
| 400 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` |  | `evaluation/results/viirs-like-original/ntl_pw.json` | 0.650 |
| 401 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 402 | AUDIT.md | quoted | `identical` |  | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 403 | AUDIT.md | quoted | `viirs-like/n_failures` |  | `pipelines/originals/results/check_ee.json` | 0 |
| 404 | AUDIT.md | quoted | `viirs-like/engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee.json` | 9.4e-12 |
| 405 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal.json` | passes |
| 406 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity.json` | passes |
| 407 | AUDIT.md | quoted | `series_years_compared` |  | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 408 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` |  | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 409 | AUDIT.md | quoted | `results/viirs-like-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
| 410 | AUDIT.md | quoted | `same` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
| 411 | AUDIT.md | quoted | `claims` |  | `pipelines/docs/results/check_v1_claims.json` | 1,660 |
