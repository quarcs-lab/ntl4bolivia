# Claims register: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`; in a monthly dataset a time in a key is a month, YYYY-MM) and, for a fact about a
  statistic, the column it is computed on; `verify_claims.py` re-derives each one with separate code (the csv module,
  no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-monthly-reharmonized`. The machine-readable list is
`validation/claims.json`. 569 claims.

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `months` |  | dataset files | 393 |
| 2 | README.md | computed | `rows` |  | dataset files | 134,799 |
| 3 | README.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.8 % |
| 4 | README.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.6 % |
| 5 | README.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.4 % |
| 6 | README.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.1 % |
| 7 | README.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.5 % |
| 8 | README.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.4 % |
| 9 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 10 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 11 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 12 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 13 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 14 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 15 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 16 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 17 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 18 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 19 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 20 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 21 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 22 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 23 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 24 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 25 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 26 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 27 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 28 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 29 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 30 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 31 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 32 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 33 | README.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 34 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 35 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 36 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 37 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 38 | README.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 39 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 40 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 41 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 42 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 43 | README.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 44 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 45 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 46 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 47 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 48 | README.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 49 | README.md | computed | `season:2:1` | `ntl_mean_rh` | dataset files | 0.88 |
| 50 | README.md | computed | `season:2:2` | `ntl_mean_rh` | dataset files | 0.89 |
| 51 | README.md | computed | `season:2:3` | `ntl_mean_rh` | dataset files | 0.89 |
| 52 | README.md | computed | `season:2:8` | `ntl_mean_rh` | dataset files | 1.10 |
| 53 | README.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 54 | README.md | computed | `flag_units:flag_obs_gap` |  | dataset files | 270 |
| 55 | README.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 56 | README.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 57 | README.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 58 | README.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 59 | README.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 36 |
| 60 | README.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 47 |
| 61 | README.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 62 | DATA_GUIDE.md | computed | `months` |  | dataset files | 393 |
| 63 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 134,799 |
| 64 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.8 % |
| 65 | DATA_GUIDE.md | computed | `zero_units:2024-01` | `ntl_mean_rh` | dataset files | 4 |
| 66 | DATA_GUIDE.md | computed | `zero_units:2024-08` | `ntl_mean_rh` | dataset files | 4 |
| 67 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 244 |
| 68 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.1 % |
| 69 | DATA_GUIDE.md | computed | `zero_units:2024-01` | `ntl_pw_rh` | dataset files | 4 |
| 70 | DATA_GUIDE.md | computed | `zero_units:2024-08` | `ntl_pw_rh` | dataset files | 4 |
| 71 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 231 |
| 72 | DATA_GUIDE.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 73 | DATA_GUIDE.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.1060 |
| 74 | DATA_GUIDE.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.17 |
| 75 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value` |  | `pipelines/originals/results/stats_menu_monthly.json` | 49 % |
| 76 | DATA_GUIDE.md | computed | `season:1:1` | `ntl_mean_rh` | dataset files | 0.94 |
| 77 | DATA_GUIDE.md | computed | `season:1:2` | `ntl_mean_rh` | dataset files | 0.96 |
| 78 | DATA_GUIDE.md | computed | `season:1:3` | `ntl_mean_rh` | dataset files | 0.93 |
| 79 | DATA_GUIDE.md | computed | `season:1:4` | `ntl_mean_rh` | dataset files | 0.98 |
| 80 | DATA_GUIDE.md | computed | `season:1:5` | `ntl_mean_rh` | dataset files | 0.94 |
| 81 | DATA_GUIDE.md | computed | `season:1:6` | `ntl_mean_rh` | dataset files | 0.97 |
| 82 | DATA_GUIDE.md | computed | `season:1:7` | `ntl_mean_rh` | dataset files | 0.99 |
| 83 | DATA_GUIDE.md | computed | `season:1:8` | `ntl_mean_rh` | dataset files | 1.06 |
| 84 | DATA_GUIDE.md | computed | `season:1:9` | `ntl_mean_rh` | dataset files | 1.07 |
| 85 | DATA_GUIDE.md | computed | `season:1:10` | `ntl_mean_rh` | dataset files | 1.08 |
| 86 | DATA_GUIDE.md | computed | `season:1:11` | `ntl_mean_rh` | dataset files | 1.04 |
| 87 | DATA_GUIDE.md | computed | `season:1:12` | `ntl_mean_rh` | dataset files | 1.03 |
| 88 | DATA_GUIDE.md | computed | `season:1:1` | `ntl_pw_rh` | dataset files | 0.96 |
| 89 | DATA_GUIDE.md | computed | `season:1:2` | `ntl_pw_rh` | dataset files | 0.98 |
| 90 | DATA_GUIDE.md | computed | `season:1:3` | `ntl_pw_rh` | dataset files | 0.93 |
| 91 | DATA_GUIDE.md | computed | `season:1:4` | `ntl_pw_rh` | dataset files | 0.97 |
| 92 | DATA_GUIDE.md | computed | `season:1:5` | `ntl_pw_rh` | dataset files | 0.95 |
| 93 | DATA_GUIDE.md | computed | `season:1:6` | `ntl_pw_rh` | dataset files | 0.96 |
| 94 | DATA_GUIDE.md | computed | `season:1:7` | `ntl_pw_rh` | dataset files | 0.98 |
| 95 | DATA_GUIDE.md | computed | `season:1:8` | `ntl_pw_rh` | dataset files | 1.05 |
| 96 | DATA_GUIDE.md | computed | `season:1:9` | `ntl_pw_rh` | dataset files | 1.06 |
| 97 | DATA_GUIDE.md | computed | `season:1:10` | `ntl_pw_rh` | dataset files | 1.06 |
| 98 | DATA_GUIDE.md | computed | `season:1:11` | `ntl_pw_rh` | dataset files | 1.06 |
| 99 | DATA_GUIDE.md | computed | `season:1:12` | `ntl_pw_rh` | dataset files | 1.05 |
| 100 | DATA_GUIDE.md | computed | `season:2:1` | `ntl_mean_rh` | dataset files | 0.88 |
| 101 | DATA_GUIDE.md | computed | `season:2:2` | `ntl_mean_rh` | dataset files | 0.89 |
| 102 | DATA_GUIDE.md | computed | `season:2:3` | `ntl_mean_rh` | dataset files | 0.89 |
| 103 | DATA_GUIDE.md | computed | `season:2:4` | `ntl_mean_rh` | dataset files | 0.99 |
| 104 | DATA_GUIDE.md | computed | `season:2:5` | `ntl_mean_rh` | dataset files | 1.02 |
| 105 | DATA_GUIDE.md | computed | `season:2:6` | `ntl_mean_rh` | dataset files | 1.04 |
| 106 | DATA_GUIDE.md | computed | `season:2:7` | `ntl_mean_rh` | dataset files | 1.07 |
| 107 | DATA_GUIDE.md | computed | `season:2:8` | `ntl_mean_rh` | dataset files | 1.10 |
| 108 | DATA_GUIDE.md | computed | `season:2:9` | `ntl_mean_rh` | dataset files | 1.06 |
| 109 | DATA_GUIDE.md | computed | `season:2:10` | `ntl_mean_rh` | dataset files | 1.05 |
| 110 | DATA_GUIDE.md | computed | `season:2:11` | `ntl_mean_rh` | dataset files | 1.04 |
| 111 | DATA_GUIDE.md | computed | `season:2:12` | `ntl_mean_rh` | dataset files | 0.97 |
| 112 | DATA_GUIDE.md | computed | `season:2:1` | `ntl_pw_rh` | dataset files | 0.86 |
| 113 | DATA_GUIDE.md | computed | `season:2:2` | `ntl_pw_rh` | dataset files | 0.87 |
| 114 | DATA_GUIDE.md | computed | `season:2:3` | `ntl_pw_rh` | dataset files | 0.88 |
| 115 | DATA_GUIDE.md | computed | `season:2:4` | `ntl_pw_rh` | dataset files | 0.98 |
| 116 | DATA_GUIDE.md | computed | `season:2:5` | `ntl_pw_rh` | dataset files | 1.05 |
| 117 | DATA_GUIDE.md | computed | `season:2:6` | `ntl_pw_rh` | dataset files | 1.07 |
| 118 | DATA_GUIDE.md | computed | `season:2:7` | `ntl_pw_rh` | dataset files | 1.11 |
| 119 | DATA_GUIDE.md | computed | `season:2:8` | `ntl_pw_rh` | dataset files | 1.11 |
| 120 | DATA_GUIDE.md | computed | `season:2:9` | `ntl_pw_rh` | dataset files | 1.05 |
| 121 | DATA_GUIDE.md | computed | `season:2:10` | `ntl_pw_rh` | dataset files | 1.03 |
| 122 | DATA_GUIDE.md | computed | `season:2:11` | `ntl_pw_rh` | dataset files | 1.02 |
| 123 | DATA_GUIDE.md | computed | `season:2:12` | `ntl_pw_rh` | dataset files | 0.96 |
| 124 | DATA_GUIDE.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 33 |
| 125 | DATA_GUIDE.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 126 | DATA_GUIDE.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 127 | DATA_GUIDE.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 128 | DATA_GUIDE.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 129 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_mean_rh` | dataset files | 16.48 |
| 130 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_mean_rh` | dataset files | 2.41 |
| 131 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_mean_rh` | dataset files | 2.11 |
| 132 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_mean_rh` | dataset files | 1.39 |
| 133 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_mean_rh` | dataset files | 1.29 |
| 134 | DATA_GUIDE.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 22 |
| 135 | DATA_GUIDE.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 136 | DATA_GUIDE.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 137 | DATA_GUIDE.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 138 | DATA_GUIDE.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 139 | DATA_GUIDE.md | computed | `interval_factor_median:1` | `ntl_pw_rh` | dataset files | 116.31 |
| 140 | DATA_GUIDE.md | computed | `interval_factor_median:2` | `ntl_pw_rh` | dataset files | 4.31 |
| 141 | DATA_GUIDE.md | computed | `interval_factor_median:3` | `ntl_pw_rh` | dataset files | 1.72 |
| 142 | DATA_GUIDE.md | computed | `interval_factor_median:4` | `ntl_pw_rh` | dataset files | 1.47 |
| 143 | DATA_GUIDE.md | computed | `interval_factor_median:5` | `ntl_pw_rh` | dataset files | 1.37 |
| 144 | DATA_GUIDE.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 36 |
| 145 | DATA_GUIDE.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 47 |
| 146 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 147 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 148 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 149 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 150 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 151 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 152 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 153 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 154 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 155 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 156 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 157 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 158 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 159 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 160 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 161 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 162 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 163 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 164 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 165 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 166 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 167 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 168 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 169 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 170 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 171 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 172 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 173 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 174 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 175 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 176 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 177 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 178 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 179 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 180 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 181 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 182 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 183 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 184 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 185 | DATA_GUIDE.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 186 | DATA_GUIDE.md | computed | `flag_count:flag_viirs_2012` |  | dataset files | 3,087 |
| 187 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/viirs_2012/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.18 |
| 188 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/viirs_2012/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.13 |
| 189 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/viirs_2012/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.12 |
| 190 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/viirs_2012/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.19 |
| 191 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/viirs_2012/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.09 |
| 192 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/viirs_2012/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.13 |
| 193 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.36 |
| 194 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/step/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.26 |
| 195 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.66 |
| 196 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/step/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 197 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.12 |
| 198 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/step/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.07 |
| 199 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.26 |
| 200 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/step/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.17 |
| 201 | DATA_GUIDE.md | quoted | `results/monthly/c0_left_in_yearly_means` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.0023 |
| 202 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 203 | DATA_GUIDE.md | computed | `flag_units:flag_repeat_months` |  | dataset files | 164 |
| 204 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.6 % |
| 205 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.4 % |
| 206 | DATA_GUIDE.md | computed | `dlog_n:2013-08:2024-08` | `ntl_mean_rh` | dataset files | 329 |
| 207 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.5 % |
| 208 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.4 % |
| 209 | DATA_GUIDE.md | computed | `dlog_n:2013-08:2024-08` | `ntl_pw_rh` | dataset files | 328 |
| 210 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 211 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 212 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:3` |  | dataset files | 297 |
| 213 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:4` |  | dataset files | 29 |
| 214 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:5` |  | dataset files | 10 |
| 215 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:6` |  | dataset files | 2 |
| 216 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 217 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:8` |  | dataset files | 1 |
| 218 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:9` |  | dataset files | 8 |
| 219 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:10` |  | dataset files | 15 |
| 220 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:11` |  | dataset files | 72 |
| 221 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 222 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 223 | DATA_GUIDE.md | computed | `flag_count:flag_fire:1` |  | dataset files | 98 |
| 224 | DATA_GUIDE.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 225 | DATA_GUIDE.md | computed | `flag_count:flag_fire:3` |  | dataset files | 116 |
| 226 | DATA_GUIDE.md | computed | `flag_count:flag_fire:4` |  | dataset files | 98 |
| 227 | DATA_GUIDE.md | computed | `flag_count:flag_fire:5` |  | dataset files | 86 |
| 228 | DATA_GUIDE.md | computed | `flag_count:flag_fire:6` |  | dataset files | 164 |
| 229 | DATA_GUIDE.md | computed | `flag_count:flag_fire:7` |  | dataset files | 411 |
| 230 | DATA_GUIDE.md | computed | `flag_count:flag_fire:8` |  | dataset files | 783 |
| 231 | DATA_GUIDE.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 232 | DATA_GUIDE.md | computed | `flag_count:flag_fire:10` |  | dataset files | 722 |
| 233 | DATA_GUIDE.md | computed | `flag_count:flag_fire:11` |  | dataset files | 284 |
| 234 | DATA_GUIDE.md | computed | `flag_count:flag_fire:12` |  | dataset files | 115 |
| 235 | DATA_GUIDE.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 236 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:1` |  | dataset files | 539 |
| 237 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:2` |  | dataset files | 564 |
| 238 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:3` |  | dataset files | 382 |
| 239 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:4` |  | dataset files | 408 |
| 240 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:5` |  | dataset files | 411 |
| 241 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:6` |  | dataset files | 420 |
| 242 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:7` |  | dataset files | 407 |
| 243 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:8` |  | dataset files | 443 |
| 244 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:9` |  | dataset files | 439 |
| 245 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:10` |  | dataset files | 480 |
| 246 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:11` |  | dataset files | 501 |
| 247 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:12` |  | dataset files | 736 |
| 248 | DATA_GUIDE.md | quoted | `results/months_vs_annual_rh/1993-2011/ntl_mean_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.029 |
| 249 | DATA_GUIDE.md | quoted | `results/months_vs_annual_rh/2013-2024/ntl_mean_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.979 |
| 250 | DATA_GUIDE.md | quoted | `results/months_vs_annual_rh/1993-2011/ntl_pw_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.936 |
| 251 | DATA_GUIDE.md | quoted | `results/months_vs_annual_rh/2013-2024/ntl_pw_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.991 |
| 252 | METHODS.md | computed | `months` |  | dataset files | 393 |
| 253 | METHODS.md | quoted | `source` |  | `pipelines/originals/results/provenance_monthly.json` | 10.25442/hku.31321315.v2 |
| 254 | METHODS.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 255 | METHODS.md | quoted | `all_identical` |  | `pipelines/originals/results/provenance_monthly.json` | yes |
| 256 | METHODS.md | quoted | `blocks_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 324 |
| 257 | METHODS.md | quoted | `M2/false_alarm` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 20 % |
| 258 | METHODS.md | quoted | `M3/changes_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 390 |
| 259 | METHODS.md | quoted | `M3/false_alarm` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 13 % |
| 260 | METHODS.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 1.00 |
| 261 | METHODS.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | 1.00 |
| 262 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 263 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 264 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 265 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 266 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 267 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 268 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 269 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 270 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 271 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 272 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 273 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 274 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 275 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 276 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 277 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 278 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 279 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 280 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 281 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 282 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 283 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 284 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 285 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 286 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 287 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 288 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 289 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 290 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 291 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 292 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 293 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 294 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 295 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 296 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 297 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 298 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 299 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 300 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 301 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 302 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.105985 |
| 303 | METHODS.md | quoted | `results/c0` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.085191 |
| 304 | METHODS.md | quoted | `results/offset/cross_fitted/half0_to_half1/c0` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.1102 |
| 305 | METHODS.md | quoted | `results/offset/cross_fitted/half1_to_half0/c0` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.1008 |
| 306 | METHODS.md | quoted | `results/monthly/c0_left_in_yearly_means` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.0023 |
| 307 | METHODS.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 0.17 |
| 308 | METHODS.md | quoted | `results/floor` |  | `pipelines/reharmonize/results/viirs_like.json` | 0.18 |
| 309 | METHODS.md | quoted | `results/floors/binding_month` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 2023-11 |
| 310 | METHODS.md | quoted | `results/origins/0` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 1996 |
| 311 | METHODS.md | quoted | `results/origins/12` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | 2008 |
| 312 | METHODS.md | computed | `identified:1` | `ntl_mean_rh` | dataset files | 33 |
| 313 | METHODS.md | computed | `identified:2` | `ntl_mean_rh` | dataset files | 69 |
| 314 | METHODS.md | computed | `identified:3` | `ntl_mean_rh` | dataset files | 68 |
| 315 | METHODS.md | computed | `identified:4` | `ntl_mean_rh` | dataset files | 69 |
| 316 | METHODS.md | computed | `identified:5` | `ntl_mean_rh` | dataset files | 68 |
| 317 | METHODS.md | quoted | `results/measures/mean/median_ln_L_by_fifth/1` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +0.59 |
| 318 | METHODS.md | quoted | `results/measures/mean/median_ln_L_by_fifth/2` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +0.14 |
| 319 | METHODS.md | quoted | `results/measures/mean/median_ln_L_by_fifth/3` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | −0.12 |
| 320 | METHODS.md | quoted | `results/measures/mean/median_ln_L_by_fifth/4` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | −0.23 |
| 321 | METHODS.md | quoted | `results/measures/mean/median_ln_L_by_fifth/5` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | −0.11 |
| 322 | METHODS.md | computed | `identified:1` | `ntl_pw_rh` | dataset files | 22 |
| 323 | METHODS.md | computed | `identified:2` | `ntl_pw_rh` | dataset files | 69 |
| 324 | METHODS.md | computed | `identified:3` | `ntl_pw_rh` | dataset files | 68 |
| 325 | METHODS.md | computed | `identified:4` | `ntl_pw_rh` | dataset files | 69 |
| 326 | METHODS.md | computed | `identified:5` | `ntl_pw_rh` | dataset files | 68 |
| 327 | METHODS.md | quoted | `results/measures/pw/median_ln_L_by_fifth/1` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +4.06 |
| 328 | METHODS.md | quoted | `results/measures/pw/median_ln_L_by_fifth/2` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +1.45 |
| 329 | METHODS.md | quoted | `results/measures/pw/median_ln_L_by_fifth/3` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +0.54 |
| 330 | METHODS.md | quoted | `results/measures/pw/median_ln_L_by_fifth/4` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +0.37 |
| 331 | METHODS.md | quoted | `results/measures/pw/median_ln_L_by_fifth/5` |  | `pipelines/reharmonize/results/viirs_like_monthly.json` | +0.21 |
| 332 | METHODS.md | computed | `identified` | `ntl_mean_rh` | dataset files | 307 |
| 333 | METHODS.md | computed | `identified` | `ntl_pw_rh` | dataset files | 296 |
| 334 | METHODS.md | quoted | `results/links_vs_annual/mean/corr_both_identified` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.986 |
| 335 | METHODS.md | quoted | `results/links_vs_annual/pw/corr_both_identified` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.980 |
| 336 | METHODS.md | quoted | `results/links_vs_annual/mean/median_difference` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | +0.02 |
| 337 | METHODS.md | quoted | `results/links_vs_annual/pw/median_difference` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | −0.10 |
| 338 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/M1/passes` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | fails |
| 339 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/M1/passes` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | fails |
| 340 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess_12m/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 341 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess_12m/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.30 |
| 342 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess_12m/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.27 |
| 343 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess_12m/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.28 |
| 344 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess_12m/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.08 |
| 345 | METHODS.md | quoted | `results/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 7.2e-14 |
| 346 | METHODS.md | quoted | `results/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.0e-14 |
| 347 | METHODS.md | quoted | `results/identity/ntl_sd` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.1e-11 |
| 348 | METHODS.md | quoted | `max of results/identity/*` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.1e-11 |
| 349 | METHODS.md | quoted | `results/aggregates_vs_weighted_units/nation:ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 3.2e-12 |
| 350 | METHODS.md | quoted | `monthly_images_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | yes |
| 351 | METHODS.md | quoted | `results/viirs-like-monthly-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | yes |
| 352 | INEQUALITY.md | computed | `median:2024-12` | `ntl_gini_rh` | dataset files | 0.984 |
| 353 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_within_rh` | dataset files | 0.187 |
| 354 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_between_rh` | dataset files | 0.439 |
| 355 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_rh` | dataset files | 0.625 |
| 356 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil_within_rh` | dataset files | 0.469 |
| 357 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil_between_rh` | dataset files | 0.211 |
| 358 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil_rh` | dataset files | 0.680 |
| 359 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 360 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_lpp_gini_rh` | dataset files | −0.95 |
| 361 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_nldi_rh` | dataset files | −0.95 |
| 362 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini_lit_rh` | dataset files | +0.24 |
| 363 | INEQUALITY.md | computed | `median:1992-12` | `ntl_pw_gini_rh` | dataset files | 0.841 |
| 364 | INEQUALITY.md | computed | `median:2011-12` | `ntl_pw_gini_rh` | dataset files | 0.793 |
| 365 | INEQUALITY.md | computed | `median:2013-12` | `ntl_pw_gini_rh` | dataset files | 0.776 |
| 366 | INEQUALITY.md | computed | `median:2024-12` | `ntl_pw_gini_rh` | dataset files | 0.724 |
| 367 | INEQUALITY.md | computed | `median:1992-12` | `ntl_pw_gini_lit_rh` | dataset files | 0.216 |
| 368 | INEQUALITY.md | computed | `median:2011-12` | `ntl_pw_gini_lit_rh` | dataset files | 0.306 |
| 369 | INEQUALITY.md | computed | `median:2013-12` | `ntl_pw_gini_lit_rh` | dataset files | 0.337 |
| 370 | INEQUALITY.md | computed | `median:2024-12` | `ntl_pw_gini_lit_rh` | dataset files | 0.393 |
| 371 | INEQUALITY.md | computed | `median:1992-12` | `ntl_lpp_gini_rh` | dataset files | 0.932 |
| 372 | INEQUALITY.md | computed | `median:2011-12` | `ntl_lpp_gini_rh` | dataset files | 0.871 |
| 373 | INEQUALITY.md | computed | `median:2013-12` | `ntl_lpp_gini_rh` | dataset files | 0.812 |
| 374 | INEQUALITY.md | computed | `median:2024-12` | `ntl_lpp_gini_rh` | dataset files | 0.761 |
| 375 | INEQUALITY.md | computed | `median:1992-12` | `ntl_nldi_rh` | dataset files | 0.770 |
| 376 | INEQUALITY.md | computed | `median:2011-12` | `ntl_nldi_rh` | dataset files | 0.630 |
| 377 | INEQUALITY.md | computed | `median:2013-12` | `ntl_nldi_rh` | dataset files | 0.663 |
| 378 | INEQUALITY.md | computed | `median:2024-12` | `ntl_nldi_rh` | dataset files | 0.453 |
| 379 | QUALITY.md | computed | `rows` |  | dataset files | 134,799 |
| 380 | QUALITY.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.6 % |
| 381 | QUALITY.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.4 % |
| 382 | QUALITY.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.5 % |
| 383 | QUALITY.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.4 % |
| 384 | QUALITY.md | quoted | `results/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 7.2e-14 |
| 385 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/M1/passes` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | fails |
| 386 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/M1/passes` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | fails |
| 387 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 388 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 389 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 390 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 391 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 392 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 393 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 394 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 395 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 396 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 397 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 398 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 399 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 400 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 401 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 402 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 403 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 404 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 405 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 406 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 407 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 408 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 409 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 410 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 411 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 412 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 413 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 414 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 415 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 416 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 417 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 418 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 419 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 420 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 421 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 422 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 423 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 424 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 425 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 426 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 427 | QUALITY.md | computed | `season:2:1` | `ntl_mean_rh` | dataset files | 0.88 |
| 428 | QUALITY.md | computed | `season:2:8` | `ntl_mean_rh` | dataset files | 1.10 |
| 429 | QUALITY.md | computed | `season:1:3` | `ntl_mean_rh` | dataset files | 0.93 |
| 430 | QUALITY.md | computed | `season:1:10` | `ntl_mean_rh` | dataset files | 1.08 |
| 431 | QUALITY.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 432 | QUALITY.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 433 | QUALITY.md | computed | `flag_count:flag_obs_gap:3` |  | dataset files | 297 |
| 434 | QUALITY.md | computed | `flag_count:flag_obs_gap:4` |  | dataset files | 29 |
| 435 | QUALITY.md | computed | `flag_count:flag_obs_gap:5` |  | dataset files | 10 |
| 436 | QUALITY.md | computed | `flag_count:flag_obs_gap:6` |  | dataset files | 2 |
| 437 | QUALITY.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 438 | QUALITY.md | computed | `flag_count:flag_obs_gap:8` |  | dataset files | 1 |
| 439 | QUALITY.md | computed | `flag_count:flag_obs_gap:9` |  | dataset files | 8 |
| 440 | QUALITY.md | computed | `flag_count:flag_obs_gap:10` |  | dataset files | 15 |
| 441 | QUALITY.md | computed | `flag_count:flag_obs_gap:11` |  | dataset files | 72 |
| 442 | QUALITY.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 443 | QUALITY.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 444 | QUALITY.md | computed | `flag_count:flag_fire:1` |  | dataset files | 98 |
| 445 | QUALITY.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 446 | QUALITY.md | computed | `flag_count:flag_fire:3` |  | dataset files | 116 |
| 447 | QUALITY.md | computed | `flag_count:flag_fire:4` |  | dataset files | 98 |
| 448 | QUALITY.md | computed | `flag_count:flag_fire:5` |  | dataset files | 86 |
| 449 | QUALITY.md | computed | `flag_count:flag_fire:6` |  | dataset files | 164 |
| 450 | QUALITY.md | computed | `flag_count:flag_fire:7` |  | dataset files | 411 |
| 451 | QUALITY.md | computed | `flag_count:flag_fire:8` |  | dataset files | 783 |
| 452 | QUALITY.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 453 | QUALITY.md | computed | `flag_count:flag_fire:10` |  | dataset files | 722 |
| 454 | QUALITY.md | computed | `flag_count:flag_fire:11` |  | dataset files | 284 |
| 455 | QUALITY.md | computed | `flag_count:flag_fire:12` |  | dataset files | 115 |
| 456 | QUALITY.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 457 | QUALITY.md | computed | `flag_count:flag_repeat_months:1` |  | dataset files | 539 |
| 458 | QUALITY.md | computed | `flag_count:flag_repeat_months:2` |  | dataset files | 564 |
| 459 | QUALITY.md | computed | `flag_count:flag_repeat_months:3` |  | dataset files | 382 |
| 460 | QUALITY.md | computed | `flag_count:flag_repeat_months:4` |  | dataset files | 408 |
| 461 | QUALITY.md | computed | `flag_count:flag_repeat_months:5` |  | dataset files | 411 |
| 462 | QUALITY.md | computed | `flag_count:flag_repeat_months:6` |  | dataset files | 420 |
| 463 | QUALITY.md | computed | `flag_count:flag_repeat_months:7` |  | dataset files | 407 |
| 464 | QUALITY.md | computed | `flag_count:flag_repeat_months:8` |  | dataset files | 443 |
| 465 | QUALITY.md | computed | `flag_count:flag_repeat_months:9` |  | dataset files | 439 |
| 466 | QUALITY.md | computed | `flag_count:flag_repeat_months:10` |  | dataset files | 480 |
| 467 | QUALITY.md | computed | `flag_count:flag_repeat_months:11` |  | dataset files | 501 |
| 468 | QUALITY.md | computed | `flag_count:flag_repeat_months:12` |  | dataset files | 736 |
| 469 | QUALITY.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 470 | QUALITY.md | quoted | `results/months_vs_annual_rh/1993-2011/ntl_mean_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.029 |
| 471 | QUALITY.md | quoted | `results/months_vs_annual_rh/2013-2024/ntl_mean_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.979 |
| 472 | QUALITY.md | quoted | `results/months_vs_annual_rh/1993-2011/ntl_pw_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.936 |
| 473 | QUALITY.md | quoted | `results/months_vs_annual_rh/2013-2024/ntl_pw_rh/median_ratio` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.991 |
| 474 | QUALITY.md | quoted | `results/links_vs_annual/mean/corr_both_identified` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.986 |
| 475 | QUALITY.md | quoted | `results/links_vs_annual/pw/corr_both_identified` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 0.980 |
| 476 | QUALITY.md | quoted | `results/links_vs_annual/pw/median_difference` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | −0.10 |
| 477 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.36 |
| 478 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.66 |
| 479 | QUALITY.md | computed | `prior_only` | `ntl_mean_rh` | dataset files | 36 |
| 480 | QUALITY.md | computed | `prior_only` | `ntl_pw_rh` | dataset files | 47 |
| 481 | QUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini_rh` | dataset files | −0.92 |
| 482 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 483 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 484 | DECISIONS.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 485 | DECISIONS.md | quoted | `restates/ntl_p99/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 486 | DECISIONS.md | quoted | `restates/ntl_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.93 |
| 487 | DECISIONS.md | quoted | `restates/share_lit/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 488 | DECISIONS.md | quoted | `restates/ntl_pw_p90/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 489 | DECISIONS.md | quoted | `restates/ntl_pw_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.95 |
| 490 | DECISIONS.md | quoted | `land_gini/viirs-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 491 | DECISIONS.md | quoted | `correlations/ntl_gini~ntl_mean/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.89 |
| 492 | DECISIONS.md | quoted | `correlations/ntl_cv~ntl_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.96 |
| 493 | DECISIONS.md | quoted | `restates/ntl_pw_top10/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 494 | DECISIONS.md | quoted | `restates/ntl_pw_theil/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 1.00 |
| 495 | DECISIONS.md | quoted | `correlations/ntl_pw_gini_lit~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | +0.20 |
| 496 | DECISIONS.md | quoted | `correlations/ntl_pw_gini~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.92 |
| 497 | DECISIONS.md | quoted | `correlations/ntl_lpp_gini~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.87 |
| 498 | DECISIONS.md | quoted | `correlations/primacy_light~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.45 |
| 499 | CHANGELOG.md | computed | `months` |  | dataset files | 393 |
| 500 | CHANGELOG.md | computed | `rows` |  | dataset files | 134,799 |
| 501 | EXERCISES.md | computed | `rows` |  | dataset files | 134,799 |
| 502 | EXERCISES.md | computed | `zero_share` | `ntl_mean_rh` | dataset files | 3.8 % |
| 503 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean_rh` | dataset files | 4.6 % |
| 504 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean_rh` | dataset files | 2.4 % |
| 505 | EXERCISES.md | computed | `always_lit` | `ntl_mean_rh` | dataset files | 244 |
| 506 | EXERCISES.md | computed | `zero_share` | `ntl_pw_rh` | dataset files | 6.1 % |
| 507 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw_rh` | dataset files | 8.5 % |
| 508 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw_rh` | dataset files | 2.4 % |
| 509 | EXERCISES.md | computed | `always_lit` | `ntl_pw_rh` | dataset files | 231 |
| 510 | EXERCISES.md | computed | `season:2:1` | `ntl_mean_rh` | dataset files | 0.88 |
| 511 | EXERCISES.md | computed | `season:2:8` | `ntl_mean_rh` | dataset files | 1.10 |
| 512 | EXERCISES.md | computed | `season:1:3` | `ntl_mean_rh` | dataset files | 0.93 |
| 513 | EXERCISES.md | computed | `season:1:10` | `ntl_mean_rh` | dataset files | 1.08 |
| 514 | EXERCISES.md | computed | `dlog_n:2023-08:2024-08` | `ntl_mean_rh` | dataset files | 339 |
| 515 | EXERCISES.md | computed | `dlog_median:2023-08:2024-08` | `ntl_mean_rh` | dataset files | +0.090 |
| 516 | EXERCISES.md | computed | `dlog_n:2023-08:2024-08` | `ntl_pw_rh` | dataset files | 339 |
| 517 | EXERCISES.md | computed | `dlog_median:2023-08:2024-08` | `ntl_pw_rh` | dataset files | −0.035 |
| 518 | EXERCISES.md | computed | `national_dlog:2019-04:2020-04` | `ntl_mean_rh` | dataset files | +0.048 |
| 519 | EXERCISES.md | computed | `national_dlog:2020-02:2020-04` | `ntl_mean_rh` | dataset files | +0.135 |
| 520 | EXERCISES.md | computed | `national_dlog:2019-04:2020-04` | `ntl_pw_rh` | dataset files | 0.000 |
| 521 | EXERCISES.md | computed | `national_dlog:2020-02:2020-04` | `ntl_pw_rh` | dataset files | +0.195 |
| 522 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:1` | `ntl_mean_rh` | dataset files | −0.01 |
| 523 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:2` | `ntl_mean_rh` | dataset files | −0.27 |
| 524 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:3` | `ntl_mean_rh` | dataset files | −0.07 |
| 525 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:4` | `ntl_mean_rh` | dataset files | −0.14 |
| 526 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:5` | `ntl_mean_rh` | dataset files | +0.11 |
| 527 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:1` | `ntl_mean_rh` | dataset files | −0.11 |
| 528 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:2` | `ntl_mean_rh` | dataset files | −0.08 |
| 529 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:3` | `ntl_mean_rh` | dataset files | −0.06 |
| 530 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:4` | `ntl_mean_rh` | dataset files | −0.05 |
| 531 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:5` | `ntl_mean_rh` | dataset files | +0.07 |
| 532 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:1` | `ntl_pw_rh` | dataset files | +0.61 |
| 533 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:2` | `ntl_pw_rh` | dataset files | −0.62 |
| 534 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:3` | `ntl_pw_rh` | dataset files | −0.37 |
| 535 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:4` | `ntl_pw_rh` | dataset files | −0.30 |
| 536 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:5` | `ntl_pw_rh` | dataset files | −0.05 |
| 537 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:1` | `ntl_pw_rh` | dataset files | +0.03 |
| 538 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:2` | `ntl_pw_rh` | dataset files | −0.09 |
| 539 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:3` | `ntl_pw_rh` | dataset files | −0.01 |
| 540 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:4` | `ntl_pw_rh` | dataset files | −0.04 |
| 541 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:5` | `ntl_pw_rh` | dataset files | +0.05 |
| 542 | EXERCISES.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 543 | EXERCISES.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 544 | EXERCISES.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 545 | EXERCISES.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 546 | EXERCISES.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 547 | EXERCISES.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 548 | EXERCISES.md | computed | `max_unit:2024-08` | `ntl_mean_rh` | dataset files | El Alto |
| 549 | EXERCISES.md | computed | `max:2024-08` | `ntl_mean_rh` | dataset files | 34.68 |
| 550 | EXERCISES.md | computed | `median:2024-08` | `ntl_mean_rh` | dataset files | 0.031 |
| 551 | EXERCISES.md | computed | `max_unit:2024-08` | `ntl_pw_rh` | dataset files | Potosí |
| 552 | EXERCISES.md | computed | `max:2024-08` | `ntl_pw_rh` | dataset files | 87.39 |
| 553 | EXERCISES.md | computed | `median:2024-08` | `ntl_pw_rh` | dataset files | 1.486 |
| 554 | EXERCISES.md | computed | `median:2024-12` | `ntl_pw_gini_rh` | dataset files | 0.724 |
| 555 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_rh` | dataset files | 0.625 |
| 556 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_within_rh` | dataset files | 0.187 |
| 557 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_between_rh` | dataset files | 0.439 |
| 558 | AUDIT.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 559 | AUDIT.md | quoted | `all_identical` |  | `pipelines/originals/results/provenance_monthly.json` | passes |
| 560 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 561 | AUDIT.md | quoted | `results/run_vs_engine/ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 7.2e-14 |
| 562 | AUDIT.md | quoted | `results/run_vs_engine/ntl_pw` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.0e-14 |
| 563 | AUDIT.md | quoted | `results/identity/ntl_sd` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.1e-11 |
| 564 | AUDIT.md | quoted | `max of results/identity/*` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 1.1e-11 |
| 565 | AUDIT.md | quoted | `results/aggregates_vs_weighted_units/nation:ntl_mean` |  | `pipelines/reharmonize/results/assemble_rh_monthly.json` | 3.2e-12 |
| 566 | AUDIT.md | quoted | `monthly_images_all_equal` |  | `pipelines/ee/probes/results/ee_rh_check.json` | passes |
| 567 | AUDIT.md | quoted | `max of monthly_images/viirs-like-monthly-reharmonized-mean/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 5.4e-14 |
| 568 | AUDIT.md | quoted | `max of monthly_images/viirs-like-monthly-reharmonized-pw/*/max_rel` |  | `pipelines/ee/probes/results/ee_rh_check.json` | 1.0e-14 |
| 569 | AUDIT.md | quoted | `results/viirs-like-monthly-reharmonized/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
