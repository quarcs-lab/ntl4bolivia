# Claims register: DMSP-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-reharmonized-mean`. The machine-readable list is
`validation/claims.json`. 291 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 44.0 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.664 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.579 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.729 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.149 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.051 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.236 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.198 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.111 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.278 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-mean.json` | passes |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.10 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 44.0 % |
| 17 | README.md | quoted | `C8/median_abs_error` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.071 |
| 18 | README.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.135 |
| 19 | README.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 93.6 % |
| 20 | README.md | computed | `prior_only` | dataset files | 155 |
| 21 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 22 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 44.0 % |
| 23 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 58 |
| 24 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 88 |
| 25 | DATA_GUIDE.md | computed | `interval_factor_median:1` | dataset files | 9.84 |
| 26 | DATA_GUIDE.md | computed | `interval_factor_median:5` | dataset files | 1.34 |
| 27 | DATA_GUIDE.md | computed | `identified:1` | dataset files | 0 |
| 28 | DATA_GUIDE.md | computed | `identified:2` | dataset files | 12 |
| 29 | DATA_GUIDE.md | computed | `identified:3` | dataset files | 45 |
| 30 | DATA_GUIDE.md | computed | `identified:4` | dataset files | 63 |
| 31 | DATA_GUIDE.md | computed | `identified:5` | dataset files | 68 |
| 32 | DATA_GUIDE.md | computed | `interval_factor_median:2` | dataset files | 9.82 |
| 33 | DATA_GUIDE.md | computed | `interval_factor_median:3` | dataset files | 2.23 |
| 34 | DATA_GUIDE.md | computed | `interval_factor_median:4` | dataset files | 1.65 |
| 35 | DATA_GUIDE.md | computed | `prior_only` | dataset files | 155 |
| 36 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-mean.json` | passes |
| 37 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.10 |
| 38 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 39 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 40 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | dataset files | 203 |
| 41 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | dataset files | 94 |
| 42 | DATA_GUIDE.md | computed | `dark_unit_years` | dataset files | 3,895 |
| 43 | DATA_GUIDE.md | computed | `dark_units` | dataset files | 254 |
| 44 | DATA_GUIDE.md | computed | `adj_median:2017` | dataset files | 0.948 |
| 45 | DATA_GUIDE.md | computed | `adj_median:2024` | dataset files | 0.919 |
| 46 | DATA_GUIDE.md | computed | `adj_one_unit_years` | dataset files | 728 |
| 47 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | dataset files | 108 |
| 48 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 49 | METHODS.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 50 | METHODS.md | quoted | `30s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 51 | METHODS.md | quoted | `30s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 52 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 53 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 54 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 55 | METHODS.md | quoted | `results/c0` | `pipelines/reharmonize/results/dmsp_like.json` | 0.085191 |
| 56 | METHODS.md | quoted | `results/mean/set_to_one_unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 728 |
| 57 | METHODS.md | quoted | `results/mean/floored_unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 108 |
| 58 | METHODS.md | quoted | `results/mean/unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 59 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 60 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.259 |
| 61 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.272 |
| 62 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 63 | METHODS.md | quoted | `results/dmsp-like/mean/sd_idiosyncratic/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.136 |
| 64 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 65 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.072 |
| 66 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 67 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.031 |
| 68 | METHODS.md | quoted | `results/dmsp-like/mean/common_sd/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.023 |
| 69 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/1/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 93.6 % |
| 70 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/2/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 71 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/3/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 72 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/4/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 73 | METHODS.md | quoted | `results/dmsp-like/mean/coverage_of_errors/5/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 74 | METHODS.md | computed | `identified` | dataset files | 188 |
| 75 | METHODS.md | computed | `identified:1` | dataset files | 0 |
| 76 | METHODS.md | computed | `identified:2` | dataset files | 12 |
| 77 | METHODS.md | computed | `identified:3` | dataset files | 45 |
| 78 | METHODS.md | computed | `identified:4` | dataset files | 63 |
| 79 | METHODS.md | computed | `identified:5` | dataset files | 68 |
| 80 | METHODS.md | quoted | `results/dmsp-like/mean/identified_legacy_rule` | `pipelines/reharmonize/results/r3_identification.json` | 197 |
| 81 | METHODS.md | quoted | `results/dmsp-like/mean/corr_one_vs_multi` | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 82 | METHODS.md | quoted | `results/dmsp-like/mean/df_correction` | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.068 |
| 83 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/2` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.6313 |
| 84 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/3` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3161 |
| 85 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/4` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.1209 |
| 86 | METHODS.md | quoted | `results/dmsp-like/mean/tau2_primary/5` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0336 |
| 87 | METHODS.md | computed | `link_sd_median:1` | dataset files | 1.167 |
| 88 | METHODS.md | computed | `link_sd_median:2` | dataset files | 1.166 |
| 89 | METHODS.md | computed | `link_sd_median:3` | dataset files | 0.410 |
| 90 | METHODS.md | computed | `link_sd_median:4` | dataset files | 0.254 |
| 91 | METHODS.md | computed | `link_sd_median:5` | dataset files | 0.148 |
| 92 | METHODS.md | computed | `link_ratio_median:1` | dataset files | 0.82 |
| 93 | METHODS.md | computed | `link_ratio_median:2` | dataset files | 0.82 |
| 94 | METHODS.md | computed | `link_ratio_median:3` | dataset files | 1.15 |
| 95 | METHODS.md | computed | `link_ratio_median:4` | dataset files | 0.88 |
| 96 | METHODS.md | computed | `link_ratio_median:5` | dataset files | 0.84 |
| 97 | METHODS.md | computed | `dark_unit_years` | dataset files | 3,895 |
| 98 | METHODS.md | quoted | `results/dmsp-like/mean/max_abs_diff_ln_L` | `pipelines/reharmonize/results/r6_blur.json` | 0.871 |
| 99 | METHODS.md | quoted | `results/dmsp-like/mean/median_abs_diff_raw` | `pipelines/reharmonize/results/r6_blur.json` | 0.0085 |
| 100 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/units_masked` | `pipelines/reharmonize/results/r3_identification.json` | 34 |
| 101 | METHODS.md | quoted | `results/dmsp-like/mean/fire_sensitivity/median_abs_change_ln_L_other_units` | `pipelines/reharmonize/results/r3_identification.json` | 0.041 |
| 102 | METHODS.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 103 | METHODS.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 104 | METHODS.md | quoted | `results/dmsp-like/passed` | `pipelines/reharmonize/results/gate.json` | yes |
| 105 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 106 | METHODS.md | quoted | `results/dmsp-like-reharmonized-mean/max_rel_diff_vs_panel` | `pipelines/reharmonize/results/rasters.json` | 1.5e-14 |
| 107 | METHODS.md | quoted | `results/dmsp-like-reharmonized-mean/megabytes` | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 108 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.664 |
| 109 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.149 |
| 110 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-mean.json` | passes |
| 111 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.10 |
| 112 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.198 |
| 113 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 114 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 44.0 % |
| 115 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 99 % |
| 116 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 86 % |
| 117 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 54 % |
| 118 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 17 % |
| 119 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 2 % |
| 120 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 87 % |
| 121 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 43 % |
| 122 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 11 % |
| 123 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 3 % |
| 124 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0 % |
| 125 | QUALITY.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 126 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 127 | QUALITY.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 128 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.654 |
| 129 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.531 |
| 130 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.750 |
| 131 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 159 |
| 132 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.663 |
| 133 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.529 |
| 134 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.762 |
| 135 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 212 |
| 136 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.640 |
| 137 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.529 |
| 138 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.732 |
| 139 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 285 |
| 140 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.682 |
| 141 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.540 |
| 142 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.782 |
| 143 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 159 |
| 144 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.659 |
| 145 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.530 |
| 146 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.747 |
| 147 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 212 |
| 148 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.567 |
| 149 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.451 |
| 150 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.662 |
| 151 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 285 |
| 152 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.532 |
| 153 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.398 |
| 154 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.651 |
| 155 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 212 |
| 156 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.567 |
| 157 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.445 |
| 158 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.673 |
| 159 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 285 |
| 160 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.755 |
| 161 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.632 |
| 162 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.839 |
| 163 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 159 |
| 164 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.796 |
| 165 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.704 |
| 166 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.854 |
| 167 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 212 |
| 168 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.785 |
| 169 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.709 |
| 170 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.837 |
| 171 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 285 |
| 172 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.211 |
| 173 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.044 |
| 174 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.357 |
| 175 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 157 |
| 176 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.284 |
| 177 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.056 |
| 178 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.464 |
| 179 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94 |
| 180 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.331 |
| 181 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.159 |
| 182 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.472 |
| 183 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 157 |
| 184 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.058 |
| 185 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | −0.184 |
| 186 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.297 |
| 187 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94 |
| 188 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | −0.138 |
| 189 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | −0.277 |
| 190 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.035 |
| 191 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 157 |
| 192 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.287 |
| 193 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.128 |
| 194 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.411 |
| 195 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 210 |
| 196 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.303 |
| 197 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.169 |
| 198 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.414 |
| 199 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 210 |
| 200 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.004 |
| 201 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | −0.124 |
| 202 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.153 |
| 203 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 210 |
| 204 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-mean.json` | n/a |
| 205 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-mean.json` | +0.73 |
| 206 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-mean.json` | +0.18 |
| 207 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-mean.json` | +0.12 |
| 208 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-mean.json` | +0.09 |
| 209 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | n/a |
| 210 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 2.6 |
| 211 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.3 |
| 212 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.2 |
| 213 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.7 |
| 214 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/dmsp-like-reharmonized-mean.json` | n/a |
| 215 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | n/a |
| 216 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.097 |
| 217 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.806 |
| 218 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.774 |
| 219 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.516 |
| 220 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/dmsp-like-reharmonized-mean.json` | n/a |
| 221 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.10 |
| 222 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.20 |
| 223 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 30 |
| 224 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.61 |
| 225 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.59 |
| 226 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.64 |
| 227 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.83 |
| 228 | QUALITY.md | quoted | `C8/median_abs_error` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.071 |
| 229 | QUALITY.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.135 |
| 230 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 93.6 % |
| 231 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94.6 % |
| 232 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94.9 % |
| 233 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94.2 % |
| 234 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 94.9 % |
| 235 | QUALITY.md | quoted | `C10/pooled_within_fifth` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.032 |
| 236 | QUALITY.md | computed | `prior_only` | dataset files | 155 |
| 237 | QUALITY.md | computed | `unidentified:1` | dataset files | 69 |
| 238 | QUALITY.md | computed | `fifth_size:1` | dataset files | 69 |
| 239 | QUALITY.md | computed | `zero_share` | dataset files | 44.0 % |
| 240 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 241 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 242 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 243 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_ln_L_new_legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.378 |
| 244 | CHANGELOG.md | quoted | `results/dmsp-like/mean/identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 188 |
| 245 | CHANGELOG.md | quoted | `results/dmsp-like/mean/corr_raw_ln_L_hat_identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 0.991 |
| 246 | CHANGELOG.md | quoted | `results/dmsp-like/mean/median_abs_diff_ln_L` | `pipelines/reharmonize/results/compare_legacy.json` | 0.244 |
| 247 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/new` | `pipelines/reharmonize/results/compare_legacy.json` | 1.167 |
| 248 | CHANGELOG.md | quoted | `results/dmsp-like/mean/by_fifth/1/median_sd/legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 1.092 |
| 249 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 250 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 251 | EXERCISES.md | computed | `zero_share` | dataset files | 44.0 % |
| 252 | EXERCISES.md | computed | `always_lit` | dataset files | 88 |
| 253 | EXERCISES.md | computed | `zero_share:1` | dataset files | 51.6 % |
| 254 | EXERCISES.md | computed | `zero_share:2` | dataset files | 28.9 % |
| 255 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 256 | EXERCISES.md | computed | `max:2024` | dataset files | 107.87 |
| 257 | EXERCISES.md | computed | `median:2024` | dataset files | 0.036 |
| 258 | EXERCISES.md | computed | `dlog_n:2014:2024` | dataset files | 203 |
| 259 | EXERCISES.md | computed | `dlog_median:2014:2024` | dataset files | +0.929 |
| 260 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 261 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.73 |
| 262 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.18 |
| 263 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | dataset files | +0.12 |
| 264 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | dataset files | +0.09 |
| 265 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.221 |
| 266 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.058 |
| 267 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | −0.001 |
| 268 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.091 |
| 269 | EXERCISES.md | computed | `identified:1` | dataset files | 0 |
| 270 | EXERCISES.md | computed | `identified:2` | dataset files | 12 |
| 271 | EXERCISES.md | computed | `identified:3` | dataset files | 45 |
| 272 | EXERCISES.md | computed | `identified:4` | dataset files | 63 |
| 273 | EXERCISES.md | computed | `identified:5` | dataset files | 68 |
| 274 | EXERCISES.md | computed | `interval_factor_median:1` | dataset files | 9.84 |
| 275 | EXERCISES.md | computed | `interval_factor_median:2` | dataset files | 9.82 |
| 276 | EXERCISES.md | computed | `interval_factor_median:3` | dataset files | 2.23 |
| 277 | EXERCISES.md | computed | `interval_factor_median:4` | dataset files | 1.65 |
| 278 | EXERCISES.md | computed | `interval_factor_median:5` | dataset files | 1.34 |
| 279 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-reharmonized-mean.json` | 0.659 |
| 280 | AUDIT.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 281 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 282 | AUDIT.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 283 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 284 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 285 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 286 | AUDIT.md | quoted | `results/dmsp-like/passed` | `pipelines/reharmonize/results/gate.json` | passes |
| 287 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 288 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 1.5e-14 |
| 289 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 290 | AUDIT.md | quoted | `results/dmsp-like-reharmonized-mean/equal` | `pipelines/reharmonize/results/rasters.json` | passes |
| 291 | AUDIT.md | quoted | `results/dmsp-like-reharmonized-mean/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
