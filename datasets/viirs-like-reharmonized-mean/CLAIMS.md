# Claims register: VIIRS-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized-mean`. The machine-readable list is
`validation/claims.json`. 278 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 3.7 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.654 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.580 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.716 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.019 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.062 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.102 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.025 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.044 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.088 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-mean.json` | passes |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.64 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/viirs-like-reharmonized-mean.json` | 3.7 % |
| 17 | README.md | quoted | `C8/median_abs_error` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.172 |
| 18 | README.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.231 |
| 19 | README.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 94.3 % |
| 20 | README.md | computed | `prior_only` | dataset files | 34 |
| 21 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 22 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 3.7 % |
| 23 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 4 |
| 24 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 293 |
| 25 | DATA_GUIDE.md | computed | `interval_factor_median:1` | dataset files | 3.36 |
| 26 | DATA_GUIDE.md | computed | `interval_factor_median:5` | dataset files | 1.29 |
| 27 | DATA_GUIDE.md | quoted | `results/c0` | `pipelines/reharmonize/results/viirs_like.json` | 0.0852 |
| 28 | DATA_GUIDE.md | quoted | `results/floor` | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 29 | DATA_GUIDE.md | computed | `identified:1` | dataset files | 35 |
| 30 | DATA_GUIDE.md | computed | `identified:2` | dataset files | 69 |
| 31 | DATA_GUIDE.md | computed | `identified:3` | dataset files | 68 |
| 32 | DATA_GUIDE.md | computed | `identified:4` | dataset files | 69 |
| 33 | DATA_GUIDE.md | computed | `identified:5` | dataset files | 68 |
| 34 | DATA_GUIDE.md | computed | `interval_factor_median:2` | dataset files | 2.39 |
| 35 | DATA_GUIDE.md | computed | `interval_factor_median:3` | dataset files | 2.12 |
| 36 | DATA_GUIDE.md | computed | `interval_factor_median:4` | dataset files | 1.40 |
| 37 | DATA_GUIDE.md | computed | `prior_only` | dataset files | 34 |
| 38 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-mean.json` | passes |
| 39 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.64 |
| 40 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 41 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 42 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | dataset files | 329 |
| 43 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | dataset files | 319 |
| 44 | DATA_GUIDE.md | computed | `dark_unit_years` | dataset files | 335 |
| 45 | DATA_GUIDE.md | computed | `dark_units` | dataset files | 36 |
| 46 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 47 | METHODS.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 48 | METHODS.md | quoted | `15s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 49 | METHODS.md | quoted | `15s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 50 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 51 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 52 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 53 | METHODS.md | quoted | `results/c0` | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 54 | METHODS.md | quoted | `results/c0_legacy` | `pipelines/reharmonize/results/viirs_like.json` | 0.085249 |
| 55 | METHODS.md | quoted | `results/floor` | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 56 | METHODS.md | quoted | `results/origins/0` | `pipelines/reharmonize/results/viirs_like.json` | 1996 |
| 57 | METHODS.md | quoted | `results/origins/12` | `pipelines/reharmonize/results/viirs_like.json` | 2008 |
| 58 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.552 |
| 59 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.583 |
| 60 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.490 |
| 61 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.400 |
| 62 | METHODS.md | quoted | `results/viirs-like/mean/sd_idiosyncratic/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.170 |
| 63 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.055 |
| 64 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.063 |
| 65 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.075 |
| 66 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.090 |
| 67 | METHODS.md | quoted | `results/viirs-like/mean/common_sd/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.077 |
| 68 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/1/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.1 % |
| 69 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/2/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.0 % |
| 70 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/3/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.1 % |
| 71 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/4/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.2 % |
| 72 | METHODS.md | quoted | `results/viirs-like/mean/coverage_of_errors/5/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 73 | METHODS.md | computed | `anchor_later` | dataset files | 10 |
| 74 | METHODS.md | computed | `identified` | dataset files | 309 |
| 75 | METHODS.md | computed | `identified:1` | dataset files | 35 |
| 76 | METHODS.md | computed | `identified:2` | dataset files | 69 |
| 77 | METHODS.md | computed | `identified:3` | dataset files | 68 |
| 78 | METHODS.md | computed | `identified:4` | dataset files | 69 |
| 79 | METHODS.md | computed | `identified:5` | dataset files | 68 |
| 80 | METHODS.md | quoted | `results/viirs-like/mean/identified_legacy_rule` | `pipelines/reharmonize/results/r3_identification.json` | 317 |
| 81 | METHODS.md | quoted | `results/viirs-like/mean/corr_one_vs_multi` | `pipelines/reharmonize/results/r4_anchor.json` | 0.968 |
| 82 | METHODS.md | quoted | `results/viirs-like/mean/df_correction` | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.044 |
| 83 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/1` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.9894 |
| 84 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/2` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.3688 |
| 85 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/3` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.2537 |
| 86 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/4` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0159 |
| 87 | METHODS.md | quoted | `results/viirs-like/mean/tau2_primary/5` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0102 |
| 88 | METHODS.md | computed | `link_sd_median:1` | dataset files | 0.618 |
| 89 | METHODS.md | computed | `link_sd_median:2` | dataset files | 0.444 |
| 90 | METHODS.md | computed | `link_sd_median:3` | dataset files | 0.383 |
| 91 | METHODS.md | computed | `link_sd_median:4` | dataset files | 0.171 |
| 92 | METHODS.md | computed | `link_sd_median:5` | dataset files | 0.131 |
| 93 | METHODS.md | computed | `link_ratio_median:1` | dataset files | 1.56 |
| 94 | METHODS.md | computed | `link_ratio_median:2` | dataset files | 1.13 |
| 95 | METHODS.md | computed | `link_ratio_median:3` | dataset files | 0.88 |
| 96 | METHODS.md | computed | `link_ratio_median:4` | dataset files | 0.78 |
| 97 | METHODS.md | computed | `link_ratio_median:5` | dataset files | 0.89 |
| 98 | METHODS.md | computed | `dark_unit_years` | dataset files | 335 |
| 99 | METHODS.md | quoted | `results/viirs-like/mean/max_abs_diff_ln_L` | `pipelines/reharmonize/results/r6_blur.json` | 0.079 |
| 100 | METHODS.md | quoted | `results/viirs-like/mean/median_abs_diff_raw` | `pipelines/reharmonize/results/r6_blur.json` | 0.0041 |
| 101 | METHODS.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 102 | METHODS.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 103 | METHODS.md | quoted | `results/viirs-like/passed` | `pipelines/reharmonize/results/gate.json` | yes |
| 104 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 105 | METHODS.md | quoted | `results/viirs-like-reharmonized-mean/max_rel_diff_vs_panel` | `pipelines/reharmonize/results/rasters.json` | 7.3e-15 |
| 106 | METHODS.md | quoted | `results/viirs-like-reharmonized-mean/megabytes` | `pipelines/reharmonize/results/rasters.json` | 44.5 |
| 107 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.654 |
| 108 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.019 |
| 109 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-mean.json` | passes |
| 110 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.64 |
| 111 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.025 |
| 112 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 113 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/viirs-like-reharmonized-mean.json` | 3.7 % |
| 114 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 19 % |
| 115 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/viirs-like-reharmonized-mean.json` | 4 % |
| 116 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/viirs-like-reharmonized-mean.json` | 2 % |
| 117 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0 % |
| 118 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0 % |
| 119 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 9 % |
| 120 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/viirs-like-reharmonized-mean.json` | 1 % |
| 121 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0 % |
| 122 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0 % |
| 123 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0 % |
| 124 | QUALITY.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 125 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 126 | QUALITY.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 127 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.670 |
| 128 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.587 |
| 129 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.735 |
| 130 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 324 |
| 131 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.663 |
| 132 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.559 |
| 133 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.743 |
| 134 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 325 |
| 135 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.594 |
| 136 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.490 |
| 137 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.686 |
| 138 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 339 |
| 139 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.703 |
| 140 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.615 |
| 141 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.771 |
| 142 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 324 |
| 143 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.653 |
| 144 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.557 |
| 145 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.725 |
| 146 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 325 |
| 147 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.563 |
| 148 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.466 |
| 149 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.652 |
| 150 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 339 |
| 151 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.533 |
| 152 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.413 |
| 153 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.633 |
| 154 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 325 |
| 155 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.496 |
| 156 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.367 |
| 157 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.609 |
| 158 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 339 |
| 159 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.696 |
| 160 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.604 |
| 161 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.768 |
| 162 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 324 |
| 163 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.775 |
| 164 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.692 |
| 165 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.835 |
| 166 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 325 |
| 167 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.854 |
| 168 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.805 |
| 169 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.891 |
| 170 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 339 |
| 171 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.129 |
| 172 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.008 |
| 173 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.248 |
| 174 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 319 |
| 175 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.090 |
| 176 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.188 |
| 177 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.014 |
| 178 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 319 |
| 179 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.089 |
| 180 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.028 |
| 181 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.191 |
| 182 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 309 |
| 183 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.063 |
| 184 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.064 |
| 185 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.186 |
| 186 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 309 |
| 187 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.076 |
| 188 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.194 |
| 189 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.042 |
| 190 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-mean.json` | 309 |
| 191 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-reharmonized-mean.json` | +0.20 |
| 192 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/viirs-like-reharmonized-mean.json` | +0.04 |
| 193 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/viirs-like-reharmonized-mean.json` | +0.06 |
| 194 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/viirs-like-reharmonized-mean.json` | +0.03 |
| 195 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/viirs-like-reharmonized-mean.json` | +0.17 |
| 196 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | 1.8 |
| 197 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.1 |
| 198 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | −0.7 |
| 199 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | −1.0 |
| 200 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.8 |
| 201 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/viirs-like-reharmonized-mean.json` | 1.2 |
| 202 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.192 |
| 203 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.808 |
| 204 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.462 |
| 205 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.346 |
| 206 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.462 |
| 207 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.269 |
| 208 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.20 |
| 209 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/viirs-like-reharmonized-mean.json` | 1.00 |
| 210 | QUALITY.md | quoted | `C1/ordinary_windows` | `evaluation/results/viirs-like-reharmonized-mean.json` | 25 |
| 211 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.61 |
| 212 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.59 |
| 213 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.64 |
| 214 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.83 |
| 215 | QUALITY.md | quoted | `C8/median_abs_error` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.172 |
| 216 | QUALITY.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.231 |
| 217 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/viirs-like-reharmonized-mean.json` | 94.3 % |
| 218 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` | `evaluation/results/viirs-like-reharmonized-mean.json` | 95.1 % |
| 219 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` | `evaluation/results/viirs-like-reharmonized-mean.json` | 95.0 % |
| 220 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/viirs-like-reharmonized-mean.json` | 95.0 % |
| 221 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` | `evaluation/results/viirs-like-reharmonized-mean.json` | 94.6 % |
| 222 | QUALITY.md | quoted | `C10/pooled_within_fifth` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.080 |
| 223 | QUALITY.md | computed | `prior_only` | dataset files | 34 |
| 224 | QUALITY.md | computed | `unidentified:1` | dataset files | 34 |
| 225 | QUALITY.md | computed | `fifth_size:1` | dataset files | 69 |
| 226 | QUALITY.md | computed | `zero_share` | dataset files | 3.7 % |
| 227 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 228 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 229 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 230 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_ln_L_new_legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.778 |
| 231 | CHANGELOG.md | quoted | `results/viirs-like/mean/identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 305 |
| 232 | CHANGELOG.md | quoted | `results/viirs-like/mean/corr_raw_ln_L_hat_identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 0.968 |
| 233 | CHANGELOG.md | quoted | `results/viirs-like/mean/median_abs_diff_ln_L` | `pipelines/reharmonize/results/compare_legacy.json` | 0.196 |
| 234 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/new` | `pipelines/reharmonize/results/compare_legacy.json` | 0.618 |
| 235 | CHANGELOG.md | quoted | `results/viirs-like/mean/by_fifth/1/median_sd/legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.443 |
| 236 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 237 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 238 | EXERCISES.md | computed | `zero_share` | dataset files | 3.7 % |
| 239 | EXERCISES.md | computed | `always_lit` | dataset files | 293 |
| 240 | EXERCISES.md | computed | `zero_share:1` | dataset files | 4.9 % |
| 241 | EXERCISES.md | computed | `zero_share:2` | dataset files | 2.0 % |
| 242 | EXERCISES.md | computed | `max_unit:2024` | dataset files | El Alto |
| 243 | EXERCISES.md | computed | `max:2024` | dataset files | 32.11 |
| 244 | EXERCISES.md | computed | `median:2024` | dataset files | 0.028 |
| 245 | EXERCISES.md | computed | `dlog_n:2013:2024` | dataset files | 329 |
| 246 | EXERCISES.md | computed | `dlog_median:2013:2024` | dataset files | +1.114 |
| 247 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | dataset files | +0.20 |
| 248 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | dataset files | +0.04 |
| 249 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.06 |
| 250 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | dataset files | +0.03 |
| 251 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.17 |
| 252 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.416 |
| 253 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | +0.064 |
| 254 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | +0.024 |
| 255 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.072 |
| 256 | EXERCISES.md | computed | `identified:1` | dataset files | 35 |
| 257 | EXERCISES.md | computed | `identified:2` | dataset files | 69 |
| 258 | EXERCISES.md | computed | `identified:3` | dataset files | 68 |
| 259 | EXERCISES.md | computed | `identified:4` | dataset files | 69 |
| 260 | EXERCISES.md | computed | `identified:5` | dataset files | 68 |
| 261 | EXERCISES.md | computed | `interval_factor_median:1` | dataset files | 3.36 |
| 262 | EXERCISES.md | computed | `interval_factor_median:2` | dataset files | 2.39 |
| 263 | EXERCISES.md | computed | `interval_factor_median:3` | dataset files | 2.12 |
| 264 | EXERCISES.md | computed | `interval_factor_median:4` | dataset files | 1.40 |
| 265 | EXERCISES.md | computed | `interval_factor_median:5` | dataset files | 1.29 |
| 266 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-reharmonized-mean.json` | 0.653 |
| 267 | AUDIT.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 268 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 269 | AUDIT.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 270 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 271 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 272 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 273 | AUDIT.md | quoted | `results/viirs-like/passed` | `pipelines/reharmonize/results/gate.json` | passes |
| 274 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 275 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-mean/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 6.3e-14 |
| 276 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 277 | AUDIT.md | quoted | `results/viirs-like-reharmonized-mean/equal` | `pipelines/reharmonize/results/rasters.json` | passes |
| 278 | AUDIT.md | quoted | `results/viirs-like-reharmonized-mean/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
