# Claims register: DMSP-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py dmsp-like-reharmonized-pw`. The machine-readable list is
`validation/claims.json`. 291 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 44.5 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.623 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.523 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.697 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.131 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.037 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.222 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.192 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.102 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.275 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-pw.json` | passes |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.10 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 44.5 % |
| 17 | README.md | quoted | `C8/median_abs_error` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.059 |
| 18 | README.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.098 |
| 19 | README.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 94.2 % |
| 20 | README.md | computed | `prior_only` | dataset files | 152 |
| 21 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 22 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 44.5 % |
| 23 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 60 |
| 24 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 86 |
| 25 | DATA_GUIDE.md | computed | `interval_factor_median:1` | dataset files | 25.59 |
| 26 | DATA_GUIDE.md | computed | `interval_factor_median:5` | dataset files | 1.26 |
| 27 | DATA_GUIDE.md | computed | `identified:1` | dataset files | 0 |
| 28 | DATA_GUIDE.md | computed | `identified:2` | dataset files | 13 |
| 29 | DATA_GUIDE.md | computed | `identified:3` | dataset files | 46 |
| 30 | DATA_GUIDE.md | computed | `identified:4` | dataset files | 64 |
| 31 | DATA_GUIDE.md | computed | `identified:5` | dataset files | 68 |
| 32 | DATA_GUIDE.md | computed | `interval_factor_median:2` | dataset files | 25.59 |
| 33 | DATA_GUIDE.md | computed | `interval_factor_median:3` | dataset files | 2.29 |
| 34 | DATA_GUIDE.md | computed | `interval_factor_median:4` | dataset files | 1.56 |
| 35 | DATA_GUIDE.md | computed | `prior_only` | dataset files | 152 |
| 36 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-pw.json` | passes |
| 37 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.10 |
| 38 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 39 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 40 | DATA_GUIDE.md | computed | `dlog_n:2014:2024` | dataset files | 200 |
| 41 | DATA_GUIDE.md | computed | `dlog_n:1992:2013` | dataset files | 92 |
| 42 | DATA_GUIDE.md | computed | `dark_unit_years` | dataset files | 3,921 |
| 43 | DATA_GUIDE.md | computed | `dark_units` | dataset files | 256 |
| 44 | DATA_GUIDE.md | computed | `adj_median:2017` | dataset files | 0.957 |
| 45 | DATA_GUIDE.md | computed | `adj_median:2024` | dataset files | 0.939 |
| 46 | DATA_GUIDE.md | computed | `adj_one_unit_years` | dataset files | 594 |
| 47 | DATA_GUIDE.md | computed | `adj_floor_unit_years` | dataset files | 205 |
| 48 | DATA_GUIDE.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 49 | METHODS.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 50 | METHODS.md | quoted | `30s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 1,305,436 |
| 51 | METHODS.md | quoted | `30s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 1,305,440 |
| 52 | METHODS.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 53 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 54 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 55 | METHODS.md | quoted | `results/c0` | `pipelines/reharmonize/results/dmsp_like.json` | 0.085191 |
| 56 | METHODS.md | quoted | `results/pw/set_to_one_unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 594 |
| 57 | METHODS.md | quoted | `results/pw/floored_unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 205 |
| 58 | METHODS.md | quoted | `results/pw/unit_years` | `pipelines/reharmonize/results/r7_offset_transfer.json` | 2,744 |
| 59 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 60 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.366 |
| 61 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.230 |
| 62 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.118 |
| 63 | METHODS.md | quoted | `results/dmsp-like/pw/sd_idiosyncratic/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.088 |
| 64 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 65 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 66 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.035 |
| 67 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.030 |
| 68 | METHODS.md | quoted | `results/dmsp-like/pw/common_sd/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.020 |
| 69 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/1/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 70 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/2/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.6 % |
| 71 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/3/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 72 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/4/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 73 | METHODS.md | quoted | `results/dmsp-like/pw/coverage_of_errors/5/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 74 | METHODS.md | computed | `identified` | dataset files | 191 |
| 75 | METHODS.md | computed | `identified:1` | dataset files | 0 |
| 76 | METHODS.md | computed | `identified:2` | dataset files | 13 |
| 77 | METHODS.md | computed | `identified:3` | dataset files | 46 |
| 78 | METHODS.md | computed | `identified:4` | dataset files | 64 |
| 79 | METHODS.md | computed | `identified:5` | dataset files | 68 |
| 80 | METHODS.md | quoted | `results/dmsp-like/pw/identified_legacy_rule` | `pipelines/reharmonize/results/r3_identification.json` | 194 |
| 81 | METHODS.md | quoted | `results/dmsp-like/pw/corr_one_vs_multi` | `pipelines/reharmonize/results/r4_anchor.json` | 0.931 |
| 82 | METHODS.md | quoted | `results/dmsp-like/pw/df_correction` | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.067 |
| 83 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/2` | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.2969 |
| 84 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/3` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.4637 |
| 85 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/4` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0979 |
| 86 | METHODS.md | quoted | `results/dmsp-like/pw/tau2_primary/5` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0190 |
| 87 | METHODS.md | computed | `link_sd_median:1` | dataset files | 1.654 |
| 88 | METHODS.md | computed | `link_sd_median:2` | dataset files | 1.654 |
| 89 | METHODS.md | computed | `link_sd_median:3` | dataset files | 0.423 |
| 90 | METHODS.md | computed | `link_sd_median:4` | dataset files | 0.228 |
| 91 | METHODS.md | computed | `link_sd_median:5` | dataset files | 0.118 |
| 92 | METHODS.md | computed | `link_ratio_median:1` | dataset files | 1.01 |
| 93 | METHODS.md | computed | `link_ratio_median:2` | dataset files | 1.01 |
| 94 | METHODS.md | computed | `link_ratio_median:3` | dataset files | 1.02 |
| 95 | METHODS.md | computed | `link_ratio_median:4` | dataset files | 0.72 |
| 96 | METHODS.md | computed | `link_ratio_median:5` | dataset files | 0.76 |
| 97 | METHODS.md | computed | `dark_unit_years` | dataset files | 3,921 |
| 98 | METHODS.md | quoted | `results/dmsp-like/pw/max_abs_diff_ln_L` | `pipelines/reharmonize/results/r6_blur.json` | 0.461 |
| 99 | METHODS.md | quoted | `results/dmsp-like/pw/median_abs_diff_raw` | `pipelines/reharmonize/results/r6_blur.json` | 0.0128 |
| 100 | METHODS.md | quoted | `results/dmsp-like/pw/fire_sensitivity/units_masked` | `pipelines/reharmonize/results/r3_identification.json` | 34 |
| 101 | METHODS.md | quoted | `results/dmsp-like/pw/fire_sensitivity/median_abs_change_ln_L_other_units` | `pipelines/reharmonize/results/r3_identification.json` | 0.008 |
| 102 | METHODS.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 103 | METHODS.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 104 | METHODS.md | quoted | `results/dmsp-like/passed` | `pipelines/reharmonize/results/gate.json` | yes |
| 105 | METHODS.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 106 | METHODS.md | quoted | `results/dmsp-like-reharmonized-pw/max_rel_diff_vs_panel` | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 107 | METHODS.md | quoted | `results/dmsp-like-reharmonized-pw/megabytes` | `pipelines/reharmonize/results/rasters.json` | 6.0 |
| 108 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.623 |
| 109 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.131 |
| 110 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/dmsp-like-reharmonized-pw.json` | passes |
| 111 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.10 |
| 112 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.192 |
| 113 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 114 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 44.5 % |
| 115 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 99 % |
| 116 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 86 % |
| 117 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 55 % |
| 118 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 17 % |
| 119 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 2 % |
| 120 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 88 % |
| 121 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 43 % |
| 122 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 12 % |
| 123 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 3 % |
| 124 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0 % |
| 125 | QUALITY.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 126 | QUALITY.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 127 | QUALITY.md | quoted | `30s/units_differing` | `datasets/_shared/membership/summary.json` | 49 |
| 128 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.736 |
| 129 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.612 |
| 130 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.820 |
| 131 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 160 |
| 132 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.700 |
| 133 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.565 |
| 134 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.797 |
| 135 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 208 |
| 136 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.751 |
| 137 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.659 |
| 138 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.820 |
| 139 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 283 |
| 140 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.661 |
| 141 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.517 |
| 142 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.761 |
| 143 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 160 |
| 144 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.632 |
| 145 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.483 |
| 146 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.728 |
| 147 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 208 |
| 148 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.572 |
| 149 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.446 |
| 150 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.670 |
| 151 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 283 |
| 152 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.554 |
| 153 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.412 |
| 154 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.672 |
| 155 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 208 |
| 156 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.619 |
| 157 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.511 |
| 158 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.713 |
| 159 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 283 |
| 160 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.548 |
| 161 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.375 |
| 162 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.674 |
| 163 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 160 |
| 164 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.551 |
| 165 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.419 |
| 166 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.658 |
| 167 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 208 |
| 168 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.526 |
| 169 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.402 |
| 170 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.620 |
| 171 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 283 |
| 172 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.186 |
| 173 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.024 |
| 174 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.334 |
| 175 | QUALITY.md | quoted | `C4/rho/asset_index 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 158 |
| 176 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.317 |
| 177 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.088 |
| 178 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.514 |
| 179 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 92 |
| 180 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.321 |
| 181 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.148 |
| 182 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.471 |
| 183 | QUALITY.md | quoted | `C4/rho/elec_rate 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 158 |
| 184 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.029 |
| 185 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.197 |
| 186 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.254 |
| 187 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 92 |
| 188 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.200 |
| 189 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.351 |
| 190 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.018 |
| 191 | QUALITY.md | quoted | `C4/rho/ln_pop_census 2001-2012/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 158 |
| 192 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.277 |
| 193 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.110 |
| 194 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.416 |
| 195 | QUALITY.md | quoted | `C3/rho/asset_index 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 206 |
| 196 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.382 |
| 197 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.237 |
| 198 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.497 |
| 199 | QUALITY.md | quoted | `C3/rho/elec_rate 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 206 |
| 200 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.083 |
| 201 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.219 |
| 202 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/ci/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.069 |
| 203 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2012-2024/n` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 206 |
| 204 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-pw.json` | n/a |
| 205 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-pw.json` | +0.30 |
| 206 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-pw.json` | +0.28 |
| 207 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-pw.json` | +0.08 |
| 208 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/dmsp-like-reharmonized-pw.json` | +0.09 |
| 209 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | n/a |
| 210 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 1.0 |
| 211 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 1.0 |
| 212 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.1 |
| 213 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.6 |
| 214 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/dmsp-like-reharmonized-pw.json` | n/a |
| 215 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | n/a |
| 216 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.419 |
| 217 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.355 |
| 218 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.903 |
| 219 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.548 |
| 220 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/dmsp-like-reharmonized-pw.json` | n/a |
| 221 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.10 |
| 222 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.27 |
| 223 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 30 |
| 224 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.46 |
| 225 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.51 |
| 226 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.44 |
| 227 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.72 |
| 228 | QUALITY.md | quoted | `C8/median_abs_error` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.059 |
| 229 | QUALITY.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.098 |
| 230 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 95.1 % |
| 231 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 94.9 % |
| 232 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 94.5 % |
| 233 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 94.2 % |
| 234 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 95.1 % |
| 235 | QUALITY.md | quoted | `C10/pooled_within_fifth` | `evaluation/results/dmsp-like-reharmonized-pw.json` | −0.014 |
| 236 | QUALITY.md | computed | `prior_only` | dataset files | 152 |
| 237 | QUALITY.md | computed | `unidentified:1` | dataset files | 69 |
| 238 | QUALITY.md | computed | `fifth_size:1` | dataset files | 69 |
| 239 | QUALITY.md | computed | `zero_share` | dataset files | 44.5 % |
| 240 | QUALITY.md | quoted | `dmsp-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 14 |
| 241 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 242 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 243 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_ln_L_new_legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.668 |
| 244 | CHANGELOG.md | quoted | `results/dmsp-like/pw/identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 191 |
| 245 | CHANGELOG.md | quoted | `results/dmsp-like/pw/corr_raw_ln_L_hat_identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 0.987 |
| 246 | CHANGELOG.md | quoted | `results/dmsp-like/pw/median_abs_diff_ln_L` | `pipelines/reharmonize/results/compare_legacy.json` | 0.172 |
| 247 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/new` | `pipelines/reharmonize/results/compare_legacy.json` | 1.654 |
| 248 | CHANGELOG.md | quoted | `results/dmsp-like/pw/by_fifth/1/median_sd/legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.997 |
| 249 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 250 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 251 | EXERCISES.md | computed | `zero_share` | dataset files | 44.5 % |
| 252 | EXERCISES.md | computed | `always_lit` | dataset files | 86 |
| 253 | EXERCISES.md | computed | `zero_share:1` | dataset files | 52.0 % |
| 254 | EXERCISES.md | computed | `zero_share:2` | dataset files | 29.5 % |
| 255 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 256 | EXERCISES.md | computed | `max:2024` | dataset files | 226.92 |
| 257 | EXERCISES.md | computed | `median:2024` | dataset files | 0.745 |
| 258 | EXERCISES.md | computed | `dlog_n:2014:2024` | dataset files | 200 |
| 259 | EXERCISES.md | computed | `dlog_median:2014:2024` | dataset files | +0.674 |
| 260 | EXERCISES.md | computed | `dlog_median:2013:2014:1` | dataset files | – |
| 261 | EXERCISES.md | computed | `dlog_median:2013:2014:2` | dataset files | +0.30 |
| 262 | EXERCISES.md | computed | `dlog_median:2013:2014:3` | dataset files | +0.28 |
| 263 | EXERCISES.md | computed | `dlog_median:2013:2014:4` | dataset files | +0.08 |
| 264 | EXERCISES.md | computed | `dlog_median:2013:2014:5` | dataset files | +0.09 |
| 265 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | −0.087 |
| 266 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.025 |
| 267 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | 0.000 |
| 268 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.079 |
| 269 | EXERCISES.md | computed | `identified:1` | dataset files | 0 |
| 270 | EXERCISES.md | computed | `identified:2` | dataset files | 13 |
| 271 | EXERCISES.md | computed | `identified:3` | dataset files | 46 |
| 272 | EXERCISES.md | computed | `identified:4` | dataset files | 64 |
| 273 | EXERCISES.md | computed | `identified:5` | dataset files | 68 |
| 274 | EXERCISES.md | computed | `interval_factor_median:1` | dataset files | 25.59 |
| 275 | EXERCISES.md | computed | `interval_factor_median:2` | dataset files | 25.59 |
| 276 | EXERCISES.md | computed | `interval_factor_median:3` | dataset files | 2.29 |
| 277 | EXERCISES.md | computed | `interval_factor_median:4` | dataset files | 1.56 |
| 278 | EXERCISES.md | computed | `interval_factor_median:5` | dataset files | 1.26 |
| 279 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/dmsp-like-reharmonized-pw.json` | 0.632 |
| 280 | AUDIT.md | quoted | `30s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 281 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 282 | AUDIT.md | quoted | `dmsp-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 283 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 284 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 285 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 286 | AUDIT.md | quoted | `results/dmsp-like/passed` | `pipelines/reharmonize/results/gate.json` | passes |
| 287 | AUDIT.md | quoted | `max of images/dmsp-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 288 | AUDIT.md | quoted | `max of assets/dmsp-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 8.2e-15 |
| 289 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 290 | AUDIT.md | quoted | `results/dmsp-like-reharmonized-pw/equal` | `pipelines/reharmonize/results/rasters.json` | passes |
| 291 | AUDIT.md | quoted | `results/dmsp-like-reharmonized-pw/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
