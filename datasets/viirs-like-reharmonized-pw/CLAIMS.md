# Claims register: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`); `verify_claims.py` re-derives each one with separate code (the csv module, no pandas)
  and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized-pw`. The machine-readable list is
`validation/claims.json`. 280 claims.

| # | document | kind | key or path | source | as printed |
|---|---|---|---|---|---|
| 1 | README.md | computed | `rows` | dataset files | 11,319 |
| 2 | README.md | computed | `zero_share` | dataset files | 6.0 % |
| 3 | README.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 4 | README.md | computed | `zero_share:2` | dataset files | 2.1 % |
| 5 | README.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.613 |
| 6 | README.md | quoted | `C5/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.535 |
| 7 | README.md | quoted | `C5/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.678 |
| 8 | README.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.021 |
| 9 | README.md | quoted | `C4/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.063 |
| 10 | README.md | quoted | `C4/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.096 |
| 11 | README.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.050 |
| 12 | README.md | quoted | `C3/mean_ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.021 |
| 13 | README.md | quoted | `C3/mean_ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.112 |
| 14 | README.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-pw.json` | fails |
| 15 | README.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1.00 |
| 16 | README.md | quoted | `C7/overall` | `evaluation/results/viirs-like-reharmonized-pw.json` | 6.0 % |
| 17 | README.md | quoted | `C8/median_abs_error` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.200 |
| 18 | README.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.235 |
| 19 | README.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/viirs-like-reharmonized-pw.json` | 94.4 % |
| 20 | README.md | computed | `prior_only` | dataset files | 46 |
| 21 | README.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.54 |
| 22 | DATA_GUIDE.md | computed | `rows` | dataset files | 11,319 |
| 23 | DATA_GUIDE.md | computed | `zero_share` | dataset files | 6.0 % |
| 24 | DATA_GUIDE.md | computed | `zero_units:2024` | dataset files | 4 |
| 25 | DATA_GUIDE.md | computed | `always_lit` | dataset files | 273 |
| 26 | DATA_GUIDE.md | computed | `interval_factor_median:1` | dataset files | 72.77 |
| 27 | DATA_GUIDE.md | computed | `interval_factor_median:5` | dataset files | 1.39 |
| 28 | DATA_GUIDE.md | quoted | `results/c0` | `pipelines/reharmonize/results/viirs_like.json` | 0.0852 |
| 29 | DATA_GUIDE.md | quoted | `results/floor` | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 30 | DATA_GUIDE.md | computed | `identified:1` | dataset files | 23 |
| 31 | DATA_GUIDE.md | computed | `identified:2` | dataset files | 69 |
| 32 | DATA_GUIDE.md | computed | `identified:3` | dataset files | 68 |
| 33 | DATA_GUIDE.md | computed | `identified:4` | dataset files | 69 |
| 34 | DATA_GUIDE.md | computed | `identified:5` | dataset files | 68 |
| 35 | DATA_GUIDE.md | computed | `interval_factor_median:2` | dataset files | 3.75 |
| 36 | DATA_GUIDE.md | computed | `interval_factor_median:3` | dataset files | 1.77 |
| 37 | DATA_GUIDE.md | computed | `interval_factor_median:4` | dataset files | 1.50 |
| 38 | DATA_GUIDE.md | computed | `prior_only` | dataset files | 46 |
| 39 | DATA_GUIDE.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-pw.json` | fails |
| 40 | DATA_GUIDE.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.54 |
| 41 | DATA_GUIDE.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1.00 |
| 42 | DATA_GUIDE.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 43 | DATA_GUIDE.md | computed | `zero_share:2` | dataset files | 2.1 % |
| 44 | DATA_GUIDE.md | computed | `dlog_n:2013:2024` | dataset files | 328 |
| 45 | DATA_GUIDE.md | computed | `dlog_n:1993:2011` | dataset files | 301 |
| 46 | DATA_GUIDE.md | computed | `dark_unit_years` | dataset files | 592 |
| 47 | DATA_GUIDE.md | computed | `dark_units` | dataset files | 61 |
| 48 | DATA_GUIDE.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 49 | METHODS.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 50 | METHODS.md | quoted | `15s/pixels_total_ee` | `datasets/_shared/membership/summary.json` | 5,222,026 |
| 51 | METHODS.md | quoted | `15s/pixels_total_exact` | `datasets/_shared/membership/summary.json` | 5,222,030 |
| 52 | METHODS.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 53 | METHODS.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 54 | METHODS.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 55 | METHODS.md | quoted | `results/c0` | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 56 | METHODS.md | quoted | `results/c0_legacy` | `pipelines/reharmonize/results/viirs_like.json` | 0.085249 |
| 57 | METHODS.md | quoted | `results/floor` | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 58 | METHODS.md | quoted | `results/origins/0` | `pipelines/reharmonize/results/viirs_like.json` | 1996 |
| 59 | METHODS.md | quoted | `results/origins/12` | `pipelines/reharmonize/results/viirs_like.json` | 2008 |
| 60 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.875 |
| 61 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 1.418 |
| 62 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.855 |
| 63 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.458 |
| 64 | METHODS.md | quoted | `results/viirs-like/pw/sd_idiosyncratic/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.198 |
| 65 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/1` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.092 |
| 66 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/2` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.050 |
| 67 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/3` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.107 |
| 68 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/4` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.140 |
| 69 | METHODS.md | quoted | `results/viirs-like/pw/common_sd/5` | `pipelines/reharmonize/results/r1_error_scales.json` | 0.108 |
| 70 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/1/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.5 % |
| 71 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/2/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.9 % |
| 72 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/3/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 95.3 % |
| 73 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/4/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.8 % |
| 74 | METHODS.md | quoted | `results/viirs-like/pw/coverage_of_errors/5/inside` | `pipelines/reharmonize/results/r1_error_scales.json` | 94.3 % |
| 75 | METHODS.md | computed | `anchor_later` | dataset files | 9 |
| 76 | METHODS.md | computed | `identified` | dataset files | 297 |
| 77 | METHODS.md | computed | `identified:1` | dataset files | 23 |
| 78 | METHODS.md | computed | `identified:2` | dataset files | 69 |
| 79 | METHODS.md | computed | `identified:3` | dataset files | 68 |
| 80 | METHODS.md | computed | `identified:4` | dataset files | 69 |
| 81 | METHODS.md | computed | `identified:5` | dataset files | 68 |
| 82 | METHODS.md | quoted | `results/viirs-like/pw/identified_legacy_rule` | `pipelines/reharmonize/results/r3_identification.json` | 308 |
| 83 | METHODS.md | quoted | `results/viirs-like/pw/corr_one_vs_multi` | `pipelines/reharmonize/results/r4_anchor.json` | 0.975 |
| 84 | METHODS.md | quoted | `results/viirs-like/pw/df_correction` | `pipelines/reharmonize/results/r2_shrinkage.json` | 1.046 |
| 85 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/1` | `pipelines/reharmonize/results/r2_shrinkage.json` | 2.3170 |
| 86 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/2` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.5534 |
| 87 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/3` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0635 |
| 88 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/4` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0148 |
| 89 | METHODS.md | quoted | `results/viirs-like/pw/tau2_primary/5` | `pipelines/reharmonize/results/r2_shrinkage.json` | 0.0168 |
| 90 | METHODS.md | computed | `link_sd_median:1` | dataset files | 2.187 |
| 91 | METHODS.md | computed | `link_sd_median:2` | dataset files | 0.675 |
| 92 | METHODS.md | computed | `link_sd_median:3` | dataset files | 0.292 |
| 93 | METHODS.md | computed | `link_sd_median:4` | dataset files | 0.206 |
| 94 | METHODS.md | computed | `link_sd_median:5` | dataset files | 0.169 |
| 95 | METHODS.md | computed | `link_ratio_median:1` | dataset files | 70.82 |
| 96 | METHODS.md | computed | `link_ratio_median:2` | dataset files | 5.73 |
| 97 | METHODS.md | computed | `link_ratio_median:3` | dataset files | 1.94 |
| 98 | METHODS.md | computed | `link_ratio_median:4` | dataset files | 1.40 |
| 99 | METHODS.md | computed | `link_ratio_median:5` | dataset files | 1.21 |
| 100 | METHODS.md | computed | `dark_unit_years` | dataset files | 592 |
| 101 | METHODS.md | quoted | `results/viirs-like/pw/max_abs_diff_ln_L` | `pipelines/reharmonize/results/r6_blur.json` | 0.114 |
| 102 | METHODS.md | quoted | `results/viirs-like/pw/median_abs_diff_raw` | `pipelines/reharmonize/results/r6_blur.json` | 0.0008 |
| 103 | METHODS.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 104 | METHODS.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 105 | METHODS.md | quoted | `results/viirs-like/passed` | `pipelines/reharmonize/results/gate.json` | yes |
| 106 | METHODS.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 107 | METHODS.md | quoted | `results/viirs-like-reharmonized-pw/max_rel_diff_vs_panel` | `pipelines/reharmonize/results/rasters.json` | 9.1e-15 |
| 108 | METHODS.md | quoted | `results/viirs-like-reharmonized-pw/megabytes` | `pipelines/reharmonize/results/rasters.json` | 44.6 |
| 109 | QUALITY.md | quoted | `C5/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.613 |
| 110 | QUALITY.md | quoted | `C4/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.021 |
| 111 | QUALITY.md | quoted | `C1/passes` | `evaluation/results/viirs-like-reharmonized-pw.json` | fails |
| 112 | QUALITY.md | quoted | `C2/power/0.5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1.00 |
| 113 | QUALITY.md | quoted | `C3/mean_rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.050 |
| 114 | QUALITY.md | computed | `rows` | dataset files | 11,319 |
| 115 | QUALITY.md | quoted | `C7/overall` | `evaluation/results/viirs-like-reharmonized-pw.json` | 6.0 % |
| 116 | QUALITY.md | quoted | `C7/by_era_fifth/era1/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 35 % |
| 117 | QUALITY.md | quoted | `C7/by_era_fifth/era1/2` | `evaluation/results/viirs-like-reharmonized-pw.json` | 6 % |
| 118 | QUALITY.md | quoted | `C7/by_era_fifth/era1/3` | `evaluation/results/viirs-like-reharmonized-pw.json` | 2 % |
| 119 | QUALITY.md | quoted | `C7/by_era_fifth/era1/4` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0 % |
| 120 | QUALITY.md | quoted | `C7/by_era_fifth/era1/5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0 % |
| 121 | QUALITY.md | quoted | `C7/by_era_fifth/era2/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 9 % |
| 122 | QUALITY.md | quoted | `C7/by_era_fifth/era2/2` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1 % |
| 123 | QUALITY.md | quoted | `C7/by_era_fifth/era2/3` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1 % |
| 124 | QUALITY.md | quoted | `C7/by_era_fifth/era2/4` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0 % |
| 125 | QUALITY.md | quoted | `C7/by_era_fifth/era2/5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0 % |
| 126 | QUALITY.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 127 | QUALITY.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 128 | QUALITY.md | quoted | `15s/units_differing` | `datasets/_shared/membership/summary.json` | 91 |
| 129 | QUALITY.md | quoted | `C5/rho/asset_index 2001/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.755 |
| 130 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.684 |
| 131 | QUALITY.md | quoted | `C5/rho/asset_index 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.807 |
| 132 | QUALITY.md | quoted | `C5/rho/asset_index 2001/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 314 |
| 133 | QUALITY.md | quoted | `C5/rho/asset_index 2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.743 |
| 134 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.655 |
| 135 | QUALITY.md | quoted | `C5/rho/asset_index 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.810 |
| 136 | QUALITY.md | quoted | `C5/rho/asset_index 2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 325 |
| 137 | QUALITY.md | quoted | `C5/rho/asset_index 2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.741 |
| 138 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.657 |
| 139 | QUALITY.md | quoted | `C5/rho/asset_index 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.812 |
| 140 | QUALITY.md | quoted | `C5/rho/asset_index 2024/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 339 |
| 141 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.710 |
| 142 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.640 |
| 143 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.765 |
| 144 | QUALITY.md | quoted | `C5/rho/elec_rate 2001/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 314 |
| 145 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.658 |
| 146 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.565 |
| 147 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.731 |
| 148 | QUALITY.md | quoted | `C5/rho/elec_rate 2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 325 |
| 149 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.573 |
| 150 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.457 |
| 151 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.673 |
| 152 | QUALITY.md | quoted | `C5/rho/elec_rate 2024/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 339 |
| 153 | QUALITY.md | quoted | `C5/rho/ids 2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.624 |
| 154 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.514 |
| 155 | QUALITY.md | quoted | `C5/rho/ids 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.719 |
| 156 | QUALITY.md | quoted | `C5/rho/ids 2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 325 |
| 157 | QUALITY.md | quoted | `C5/rho/ids 2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.576 |
| 158 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.465 |
| 159 | QUALITY.md | quoted | `C5/rho/ids 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.680 |
| 160 | QUALITY.md | quoted | `C5/rho/ids 2024/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 339 |
| 161 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.430 |
| 162 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.321 |
| 163 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.531 |
| 164 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2001/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 314 |
| 165 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.459 |
| 166 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.327 |
| 167 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.563 |
| 168 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 325 |
| 169 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.472 |
| 170 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.349 |
| 171 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.572 |
| 172 | QUALITY.md | quoted | `C5/rho/ln_pop_density 2024/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 339 |
| 173 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.120 |
| 174 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.007 |
| 175 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.241 |
| 176 | QUALITY.md | quoted | `C4/rho/elec_rate 1992-2001/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 304 |
| 177 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.079 |
| 178 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.185 |
| 179 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.019 |
| 180 | QUALITY.md | quoted | `C4/rho/ln_pop_census 1992-2001/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 304 |
| 181 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.048 |
| 182 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.077 |
| 183 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.165 |
| 184 | QUALITY.md | quoted | `C3/rho/asset_index 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 302 |
| 185 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.154 |
| 186 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.022 |
| 187 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.271 |
| 188 | QUALITY.md | quoted | `C3/rho/elec_rate 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 302 |
| 189 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.053 |
| 190 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/0` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.185 |
| 191 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/ci/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.081 |
| 192 | QUALITY.md | quoted | `C3/rho/ln_pop_census 2001-2012/n` | `evaluation/results/viirs-like-reharmonized-pw.json` | 302 |
| 193 | QUALITY.md | quoted | `C1/by_fifth/1/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.54 |
| 194 | QUALITY.md | quoted | `C1/by_fifth/2/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.00 |
| 195 | QUALITY.md | quoted | `C1/by_fifth/3/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.07 |
| 196 | QUALITY.md | quoted | `C1/by_fifth/4/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.06 |
| 197 | QUALITY.md | quoted | `C1/by_fifth/5/seam_median_change` | `evaluation/results/viirs-like-reharmonized-pw.json` | +0.07 |
| 198 | QUALITY.md | quoted | `C1/by_fifth/1/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | 3.5 |
| 199 | QUALITY.md | quoted | `C1/by_fifth/2/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.3 |
| 200 | QUALITY.md | quoted | `C1/by_fifth/3/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.4 |
| 201 | QUALITY.md | quoted | `C1/by_fifth/4/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.1 |
| 202 | QUALITY.md | quoted | `C1/by_fifth/5/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | −0.2 |
| 203 | QUALITY.md | quoted | `C1/gradient/z` | `evaluation/results/viirs-like-reharmonized-pw.json` | 3.3 |
| 204 | QUALITY.md | quoted | `C1/by_fifth/1/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.038 |
| 205 | QUALITY.md | quoted | `C1/by_fifth/2/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.577 |
| 206 | QUALITY.md | quoted | `C1/by_fifth/3/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.654 |
| 207 | QUALITY.md | quoted | `C1/by_fifth/4/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.808 |
| 208 | QUALITY.md | quoted | `C1/by_fifth/5/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.923 |
| 209 | QUALITY.md | quoted | `C1/gradient/rank_p` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.038 |
| 210 | QUALITY.md | quoted | `C2/power/0.25` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.52 |
| 211 | QUALITY.md | quoted | `C2/power/1.0` | `evaluation/results/viirs-like-reharmonized-pw.json` | 1.00 |
| 212 | QUALITY.md | quoted | `C6/by_window/1992-2011/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.46 |
| 213 | QUALITY.md | quoted | `C6/by_window/1992-2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.51 |
| 214 | QUALITY.md | quoted | `C6/by_window/2001-2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.44 |
| 215 | QUALITY.md | quoted | `C6/by_window/2014-2024/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.72 |
| 216 | QUALITY.md | quoted | `C8/median_abs_error` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.200 |
| 217 | QUALITY.md | quoted | `C8/median_abs_error_persistence` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.235 |
| 218 | QUALITY.md | quoted | `C9/coverage_by_fifth/1` | `evaluation/results/viirs-like-reharmonized-pw.json` | 94.5 % |
| 219 | QUALITY.md | quoted | `C9/coverage_by_fifth/2` | `evaluation/results/viirs-like-reharmonized-pw.json` | 94.8 % |
| 220 | QUALITY.md | quoted | `C9/coverage_by_fifth/3` | `evaluation/results/viirs-like-reharmonized-pw.json` | 95.2 % |
| 221 | QUALITY.md | quoted | `C9/coverage_by_fifth/4` | `evaluation/results/viirs-like-reharmonized-pw.json` | 94.4 % |
| 222 | QUALITY.md | quoted | `C9/coverage_by_fifth/5` | `evaluation/results/viirs-like-reharmonized-pw.json` | 94.5 % |
| 223 | QUALITY.md | quoted | `C10/pooled_within_fifth` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.041 |
| 224 | QUALITY.md | computed | `identified:1` | dataset files | 23 |
| 225 | QUALITY.md | computed | `fifth_size:1` | dataset files | 69 |
| 226 | QUALITY.md | computed | `prior_only` | dataset files | 46 |
| 227 | QUALITY.md | computed | `unidentified:1` | dataset files | 46 |
| 228 | QUALITY.md | computed | `zero_share` | dataset files | 6.0 % |
| 229 | QUALITY.md | quoted | `viirs-like/min_pixels_unit_ee` | `pipelines/ee/probes/results/p1_membership.json` | 59 |
| 230 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 231 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 232 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_ln_L_new_legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.934 |
| 233 | CHANGELOG.md | quoted | `results/viirs-like/pw/identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 294 |
| 234 | CHANGELOG.md | quoted | `results/viirs-like/pw/corr_raw_ln_L_hat_identified_in_both` | `pipelines/reharmonize/results/compare_legacy.json` | 0.941 |
| 235 | CHANGELOG.md | quoted | `results/viirs-like/pw/median_abs_diff_ln_L` | `pipelines/reharmonize/results/compare_legacy.json` | 0.286 |
| 236 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/new` | `pipelines/reharmonize/results/compare_legacy.json` | 2.187 |
| 237 | CHANGELOG.md | quoted | `results/viirs-like/pw/by_fifth/1/median_sd/legacy` | `pipelines/reharmonize/results/compare_legacy.json` | 0.460 |
| 238 | REPLICATION.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 239 | EXERCISES.md | computed | `rows` | dataset files | 11,319 |
| 240 | EXERCISES.md | computed | `zero_share` | dataset files | 6.0 % |
| 241 | EXERCISES.md | computed | `always_lit` | dataset files | 273 |
| 242 | EXERCISES.md | computed | `zero_share:1` | dataset files | 8.6 % |
| 243 | EXERCISES.md | computed | `zero_share:2` | dataset files | 2.1 % |
| 244 | EXERCISES.md | computed | `max_unit:2024` | dataset files | Potosí |
| 245 | EXERCISES.md | computed | `max:2024` | dataset files | 83.24 |
| 246 | EXERCISES.md | computed | `median:2024` | dataset files | 1.337 |
| 247 | EXERCISES.md | computed | `dlog_n:2013:2024` | dataset files | 328 |
| 248 | EXERCISES.md | computed | `dlog_median:2013:2024` | dataset files | +0.607 |
| 249 | EXERCISES.md | computed | `dlog_median:2011:2013:1` | dataset files | +0.54 |
| 250 | EXERCISES.md | computed | `dlog_median:2011:2013:2` | dataset files | 0.00 |
| 251 | EXERCISES.md | computed | `dlog_median:2011:2013:3` | dataset files | +0.07 |
| 252 | EXERCISES.md | computed | `dlog_median:2011:2013:4` | dataset files | +0.06 |
| 253 | EXERCISES.md | computed | `dlog_median:2011:2013:5` | dataset files | +0.07 |
| 254 | EXERCISES.md | computed | `dlog_median:2016:2017:1` | dataset files | +0.108 |
| 255 | EXERCISES.md | computed | `dlog_median:2016:2017:5` | dataset files | 0.000 |
| 256 | EXERCISES.md | computed | `dlog_median:2015:2016:1` | dataset files | +0.124 |
| 257 | EXERCISES.md | computed | `dlog_median:2015:2016:5` | dataset files | +0.069 |
| 258 | EXERCISES.md | computed | `identified:1` | dataset files | 23 |
| 259 | EXERCISES.md | computed | `identified:2` | dataset files | 69 |
| 260 | EXERCISES.md | computed | `identified:3` | dataset files | 68 |
| 261 | EXERCISES.md | computed | `identified:4` | dataset files | 69 |
| 262 | EXERCISES.md | computed | `identified:5` | dataset files | 68 |
| 263 | EXERCISES.md | computed | `interval_factor_median:1` | dataset files | 72.77 |
| 264 | EXERCISES.md | computed | `interval_factor_median:2` | dataset files | 3.75 |
| 265 | EXERCISES.md | computed | `interval_factor_median:3` | dataset files | 1.77 |
| 266 | EXERCISES.md | computed | `interval_factor_median:4` | dataset files | 1.50 |
| 267 | EXERCISES.md | computed | `interval_factor_median:5` | dataset files | 1.39 |
| 268 | EXERCISES.md | quoted | `C5/rho/elec_rate 2012/rho` | `evaluation/results/viirs-like-reharmonized-pw.json` | 0.658 |
| 269 | AUDIT.md | quoted | `15s/fingerprints_reproduced` | `datasets/_shared/membership/summary.json` | yes |
| 270 | AUDIT.md | quoted | `identical` | `pipelines/ee/probes/results/p3_worldpop.json` | passes |
| 271 | AUDIT.md | quoted | `viirs-like/n_failures` | `pipelines/originals/results/check_local.json` | 0 |
| 272 | AUDIT.md | quoted | `all_equal` | `pipelines/ee/probes/results/js_parity.json` | passes |
| 273 | AUDIT.md | quoted | `series_years_compared` | `pipelines/ee/probes/results/js_parity.json` | 66 |
| 274 | AUDIT.md | quoted | `max of by_series_year/*/max_rel_diff` | `pipelines/ee/probes/results/js_parity.json` | 4.6e-16 |
| 275 | AUDIT.md | quoted | `results/viirs-like/passed` | `pipelines/reharmonize/results/gate.json` | passes |
| 276 | AUDIT.md | quoted | `max of images/viirs-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 277 | AUDIT.md | quoted | `max of assets/viirs-like-reharmonized-pw/*/max_rel` | `pipelines/ee/probes/results/ee_rh_check.json` | 9.1e-15 |
| 278 | AUDIT.md | quoted | `assets_vs_cogs_all_equal` | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 279 | AUDIT.md | quoted | `results/viirs-like-reharmonized-pw/equal` | `pipelines/reharmonize/results/rasters.json` | passes |
| 280 | AUDIT.md | quoted | `results/viirs-like-reharmonized-pw/ok` | `pipelines/stata/results/check_panel_dta.json` | passes |
