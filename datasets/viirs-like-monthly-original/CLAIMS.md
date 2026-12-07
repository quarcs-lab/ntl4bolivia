# Claims register: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · **CLAIMS** · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

Every number printed in this dataset's documents, where it comes from, and how it is checked. Two kinds:
- **computed**: from this dataset's files and `datasets/_shared/`, by the key shown (grammar in
  `pipelines/docs/facts.py`; in a monthly dataset a time in a key is a month, YYYY-MM) and, for a fact about a
  statistic, the column it is computed on; `verify_claims.py` re-derives each one with separate code (the csv module,
  no pandas) and compares the printed text.
- **quoted**: a value in a results file of the pipeline or the evaluation (file and path shown); `verify_claims.py`
  reads the file and compares the printed text.

Run: `cd pipelines && uv run python docs/verify_claims.py viirs-like-monthly-original`. The machine-readable list is
`validation/claims.json`. 523 claims.

| # | document | kind | key or path | column | source | as printed |
|---|---|---|---|---|---|---|
| 1 | README.md | computed | `months` |  | dataset files | 393 |
| 2 | README.md | computed | `rows` |  | dataset files | 134,799 |
| 3 | README.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 4 | README.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.6 % |
| 5 | README.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.2 % |
| 6 | README.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 7 | README.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.5 % |
| 8 | README.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.2 % |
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
| 49 | README.md | computed | `season:2:1` | `ntl_mean` | dataset files | 0.88 |
| 50 | README.md | computed | `season:2:2` | `ntl_mean` | dataset files | 0.89 |
| 51 | README.md | computed | `season:2:3` | `ntl_mean` | dataset files | 0.89 |
| 52 | README.md | computed | `season:2:8` | `ntl_mean` | dataset files | 1.10 |
| 53 | README.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 54 | README.md | computed | `flag_units:flag_obs_gap` |  | dataset files | 270 |
| 55 | README.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 56 | README.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 57 | README.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 58 | README.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 59 | README.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 60 | DATA_GUIDE.md | computed | `months` |  | dataset files | 393 |
| 61 | DATA_GUIDE.md | computed | `rows` |  | dataset files | 134,799 |
| 62 | DATA_GUIDE.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 63 | DATA_GUIDE.md | computed | `zero_units:2024-01` | `ntl_mean` | dataset files | 4 |
| 64 | DATA_GUIDE.md | computed | `zero_units:2024-08` | `ntl_mean` | dataset files | 4 |
| 65 | DATA_GUIDE.md | computed | `always_lit` | `ntl_mean` | dataset files | 249 |
| 66 | DATA_GUIDE.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 67 | DATA_GUIDE.md | computed | `zero_units:2024-01` | `ntl_pw` | dataset files | 4 |
| 68 | DATA_GUIDE.md | computed | `zero_units:2024-08` | `ntl_pw` | dataset files | 4 |
| 69 | DATA_GUIDE.md | computed | `always_lit` | `ntl_pw` | dataset files | 234 |
| 70 | DATA_GUIDE.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 71 | DATA_GUIDE.md | quoted | `by_statistic/ntl_pw_p50/max_share_one_value` |  | `pipelines/originals/results/stats_menu_monthly.json` | 49 % |
| 72 | DATA_GUIDE.md | computed | `season:1:1` | `ntl_mean` | dataset files | 0.94 |
| 73 | DATA_GUIDE.md | computed | `season:1:2` | `ntl_mean` | dataset files | 0.96 |
| 74 | DATA_GUIDE.md | computed | `season:1:3` | `ntl_mean` | dataset files | 0.93 |
| 75 | DATA_GUIDE.md | computed | `season:1:4` | `ntl_mean` | dataset files | 0.98 |
| 76 | DATA_GUIDE.md | computed | `season:1:5` | `ntl_mean` | dataset files | 0.94 |
| 77 | DATA_GUIDE.md | computed | `season:1:6` | `ntl_mean` | dataset files | 0.97 |
| 78 | DATA_GUIDE.md | computed | `season:1:7` | `ntl_mean` | dataset files | 0.99 |
| 79 | DATA_GUIDE.md | computed | `season:1:8` | `ntl_mean` | dataset files | 1.07 |
| 80 | DATA_GUIDE.md | computed | `season:1:9` | `ntl_mean` | dataset files | 1.08 |
| 81 | DATA_GUIDE.md | computed | `season:1:10` | `ntl_mean` | dataset files | 1.08 |
| 82 | DATA_GUIDE.md | computed | `season:1:11` | `ntl_mean` | dataset files | 1.04 |
| 83 | DATA_GUIDE.md | computed | `season:1:12` | `ntl_mean` | dataset files | 1.03 |
| 84 | DATA_GUIDE.md | computed | `season:1:1` | `ntl_pw` | dataset files | 0.97 |
| 85 | DATA_GUIDE.md | computed | `season:1:2` | `ntl_pw` | dataset files | 0.98 |
| 86 | DATA_GUIDE.md | computed | `season:1:3` | `ntl_pw` | dataset files | 0.93 |
| 87 | DATA_GUIDE.md | computed | `season:1:4` | `ntl_pw` | dataset files | 0.97 |
| 88 | DATA_GUIDE.md | computed | `season:1:5` | `ntl_pw` | dataset files | 0.95 |
| 89 | DATA_GUIDE.md | computed | `season:1:6` | `ntl_pw` | dataset files | 0.96 |
| 90 | DATA_GUIDE.md | computed | `season:1:7` | `ntl_pw` | dataset files | 0.98 |
| 91 | DATA_GUIDE.md | computed | `season:1:8` | `ntl_pw` | dataset files | 1.05 |
| 92 | DATA_GUIDE.md | computed | `season:1:9` | `ntl_pw` | dataset files | 1.06 |
| 93 | DATA_GUIDE.md | computed | `season:1:10` | `ntl_pw` | dataset files | 1.06 |
| 94 | DATA_GUIDE.md | computed | `season:1:11` | `ntl_pw` | dataset files | 1.06 |
| 95 | DATA_GUIDE.md | computed | `season:1:12` | `ntl_pw` | dataset files | 1.05 |
| 96 | DATA_GUIDE.md | computed | `season:2:1` | `ntl_mean` | dataset files | 0.88 |
| 97 | DATA_GUIDE.md | computed | `season:2:2` | `ntl_mean` | dataset files | 0.89 |
| 98 | DATA_GUIDE.md | computed | `season:2:3` | `ntl_mean` | dataset files | 0.89 |
| 99 | DATA_GUIDE.md | computed | `season:2:4` | `ntl_mean` | dataset files | 0.99 |
| 100 | DATA_GUIDE.md | computed | `season:2:5` | `ntl_mean` | dataset files | 1.02 |
| 101 | DATA_GUIDE.md | computed | `season:2:6` | `ntl_mean` | dataset files | 1.04 |
| 102 | DATA_GUIDE.md | computed | `season:2:7` | `ntl_mean` | dataset files | 1.07 |
| 103 | DATA_GUIDE.md | computed | `season:2:8` | `ntl_mean` | dataset files | 1.10 |
| 104 | DATA_GUIDE.md | computed | `season:2:9` | `ntl_mean` | dataset files | 1.06 |
| 105 | DATA_GUIDE.md | computed | `season:2:10` | `ntl_mean` | dataset files | 1.05 |
| 106 | DATA_GUIDE.md | computed | `season:2:11` | `ntl_mean` | dataset files | 1.04 |
| 107 | DATA_GUIDE.md | computed | `season:2:12` | `ntl_mean` | dataset files | 0.97 |
| 108 | DATA_GUIDE.md | computed | `season:2:1` | `ntl_pw` | dataset files | 0.86 |
| 109 | DATA_GUIDE.md | computed | `season:2:2` | `ntl_pw` | dataset files | 0.87 |
| 110 | DATA_GUIDE.md | computed | `season:2:3` | `ntl_pw` | dataset files | 0.88 |
| 111 | DATA_GUIDE.md | computed | `season:2:4` | `ntl_pw` | dataset files | 0.99 |
| 112 | DATA_GUIDE.md | computed | `season:2:5` | `ntl_pw` | dataset files | 1.05 |
| 113 | DATA_GUIDE.md | computed | `season:2:6` | `ntl_pw` | dataset files | 1.07 |
| 114 | DATA_GUIDE.md | computed | `season:2:7` | `ntl_pw` | dataset files | 1.11 |
| 115 | DATA_GUIDE.md | computed | `season:2:8` | `ntl_pw` | dataset files | 1.11 |
| 116 | DATA_GUIDE.md | computed | `season:2:9` | `ntl_pw` | dataset files | 1.05 |
| 117 | DATA_GUIDE.md | computed | `season:2:10` | `ntl_pw` | dataset files | 1.03 |
| 118 | DATA_GUIDE.md | computed | `season:2:11` | `ntl_pw` | dataset files | 1.02 |
| 119 | DATA_GUIDE.md | computed | `season:2:12` | `ntl_pw` | dataset files | 0.96 |
| 120 | DATA_GUIDE.md | quoted | `M1/by_fifth/1/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | +13.5 |
| 121 | DATA_GUIDE.md | quoted | `M1/by_fifth/2/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −1.2 |
| 122 | DATA_GUIDE.md | quoted | `M1/by_fifth/3/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −2.8 |
| 123 | DATA_GUIDE.md | quoted | `M1/by_fifth/4/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −4.6 |
| 124 | DATA_GUIDE.md | quoted | `M1/by_fifth/5/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −2.4 |
| 125 | DATA_GUIDE.md | quoted | `M1/gradient/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | +10.7 |
| 126 | DATA_GUIDE.md | quoted | `M3/by_fifth/1/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | +35.0 |
| 127 | DATA_GUIDE.md | quoted | `M3/by_fifth/2/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | +1.6 |
| 128 | DATA_GUIDE.md | quoted | `M3/by_fifth/3/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −2.5 |
| 129 | DATA_GUIDE.md | quoted | `M3/by_fifth/4/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −3.8 |
| 130 | DATA_GUIDE.md | quoted | `M3/by_fifth/5/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | −2.6 |
| 131 | DATA_GUIDE.md | quoted | `M3/gradient/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | +11.0 |
| 132 | DATA_GUIDE.md | quoted | `M1/by_fifth/1/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +66.0 |
| 133 | DATA_GUIDE.md | quoted | `M1/by_fifth/2/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +17.9 |
| 134 | DATA_GUIDE.md | quoted | `M1/by_fifth/3/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +3.0 |
| 135 | DATA_GUIDE.md | quoted | `M1/by_fifth/4/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +1.3 |
| 136 | DATA_GUIDE.md | quoted | `M1/by_fifth/5/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +1.5 |
| 137 | DATA_GUIDE.md | quoted | `M1/gradient/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +45.3 |
| 138 | DATA_GUIDE.md | quoted | `M3/by_fifth/1/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +108.9 |
| 139 | DATA_GUIDE.md | quoted | `M3/by_fifth/2/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +31.9 |
| 140 | DATA_GUIDE.md | quoted | `M3/by_fifth/3/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +0.6 |
| 141 | DATA_GUIDE.md | quoted | `M3/by_fifth/4/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | −1.4 |
| 142 | DATA_GUIDE.md | quoted | `M3/by_fifth/5/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | −0.9 |
| 143 | DATA_GUIDE.md | quoted | `M3/gradient/z` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | +50.9 |
| 144 | DATA_GUIDE.md | quoted | `blocks_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 324 |
| 145 | DATA_GUIDE.md | quoted | `M3/changes_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 390 |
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
| 193 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.66 |
| 194 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/step/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 195 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/step/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.26 |
| 196 | DATA_GUIDE.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/step/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 197 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 198 | DATA_GUIDE.md | computed | `flag_units:flag_repeat_months` |  | dataset files | 164 |
| 199 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.6 % |
| 200 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.2 % |
| 201 | DATA_GUIDE.md | computed | `dlog_n:2013-08:2024-08` | `ntl_mean` | dataset files | 329 |
| 202 | DATA_GUIDE.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.5 % |
| 203 | DATA_GUIDE.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.2 % |
| 204 | DATA_GUIDE.md | computed | `dlog_n:2013-08:2024-08` | `ntl_pw` | dataset files | 328 |
| 205 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 206 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 207 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:3` |  | dataset files | 297 |
| 208 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:4` |  | dataset files | 29 |
| 209 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:5` |  | dataset files | 10 |
| 210 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:6` |  | dataset files | 2 |
| 211 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 212 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:8` |  | dataset files | 1 |
| 213 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:9` |  | dataset files | 8 |
| 214 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:10` |  | dataset files | 15 |
| 215 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:11` |  | dataset files | 72 |
| 216 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 217 | DATA_GUIDE.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 218 | DATA_GUIDE.md | computed | `flag_count:flag_fire:1` |  | dataset files | 98 |
| 219 | DATA_GUIDE.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 220 | DATA_GUIDE.md | computed | `flag_count:flag_fire:3` |  | dataset files | 116 |
| 221 | DATA_GUIDE.md | computed | `flag_count:flag_fire:4` |  | dataset files | 98 |
| 222 | DATA_GUIDE.md | computed | `flag_count:flag_fire:5` |  | dataset files | 86 |
| 223 | DATA_GUIDE.md | computed | `flag_count:flag_fire:6` |  | dataset files | 164 |
| 224 | DATA_GUIDE.md | computed | `flag_count:flag_fire:7` |  | dataset files | 411 |
| 225 | DATA_GUIDE.md | computed | `flag_count:flag_fire:8` |  | dataset files | 783 |
| 226 | DATA_GUIDE.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 227 | DATA_GUIDE.md | computed | `flag_count:flag_fire:10` |  | dataset files | 722 |
| 228 | DATA_GUIDE.md | computed | `flag_count:flag_fire:11` |  | dataset files | 284 |
| 229 | DATA_GUIDE.md | computed | `flag_count:flag_fire:12` |  | dataset files | 115 |
| 230 | DATA_GUIDE.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 231 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:1` |  | dataset files | 539 |
| 232 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:2` |  | dataset files | 564 |
| 233 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:3` |  | dataset files | 382 |
| 234 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:4` |  | dataset files | 408 |
| 235 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:5` |  | dataset files | 411 |
| 236 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:6` |  | dataset files | 420 |
| 237 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:7` |  | dataset files | 407 |
| 238 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:8` |  | dataset files | 443 |
| 239 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:9` |  | dataset files | 439 |
| 240 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:10` |  | dataset files | 480 |
| 241 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:11` |  | dataset files | 501 |
| 242 | DATA_GUIDE.md | computed | `flag_count:flag_repeat_months:12` |  | dataset files | 736 |
| 243 | DATA_GUIDE.md | quoted | `units/era 1 (1992-2011)/ntl_mean/median_ratio` |  | `pipelines/originals/results/monthly_vs_annual.json` | 1.010 |
| 244 | DATA_GUIDE.md | quoted | `units/era 2 (2013-2024)/ntl_mean/median_ratio` |  | `pipelines/originals/results/monthly_vs_annual.json` | 0.993 |
| 245 | DATA_GUIDE.md | quoted | `units/2012/ntl_mean/median_ratio` |  | `pipelines/originals/results/monthly_vs_annual.json` | 0.958 |
| 246 | DATA_GUIDE.md | computed | `mask_flag_unit_years` |  | dataset files | 126 |
| 247 | DATA_GUIDE.md | computed | `mask_flag_units` |  | dataset files | 17 |
| 248 | METHODS.md | computed | `months` |  | dataset files | 393 |
| 249 | METHODS.md | quoted | `source` |  | `pipelines/originals/results/provenance_monthly.json` | 10.25442/hku.31321315.v2 |
| 250 | METHODS.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 251 | METHODS.md | quoted | `all_identical` |  | `pipelines/originals/results/provenance_monthly.json` | yes |
| 252 | METHODS.md | quoted | `months` |  | `pipelines/originals/results/check_ee_monthly.json` | 393 |
| 253 | METHODS.md | quoted | `blocks_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 324 |
| 254 | METHODS.md | quoted | `M2/false_alarm` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 20 % |
| 255 | METHODS.md | quoted | `M3/changes_ordinary` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 390 |
| 256 | METHODS.md | quoted | `M3/false_alarm` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 13 % |
| 257 | METHODS.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 1.00 |
| 258 | METHODS.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | 1.00 |
| 259 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 260 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 261 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 262 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 263 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 264 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 265 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 266 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 267 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 268 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 269 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 270 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 271 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 272 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 273 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 274 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 275 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 276 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 277 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 278 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 279 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 280 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 281 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 282 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 283 | METHODS.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 284 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 285 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 286 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 287 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 288 | METHODS.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 289 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 290 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 291 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 292 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 293 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 294 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 295 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 296 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 297 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 298 | METHODS.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 299 | METHODS.md | quoted | `engine_vs_ee/ntl_mean/max_rel` |  | `pipelines/originals/results/check_ee_monthly.json` | 0.0e+00 |
| 300 | METHODS.md | quoted | `engine_vs_ee/ntl_pw/max_rel` |  | `pipelines/originals/results/check_ee_monthly.json` | 7.2e-15 |
| 301 | METHODS.md | quoted | `engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee_monthly.json` | 1.2e-11 |
| 302 | METHODS.md | quoted | `n_failures` |  | `pipelines/originals/results/check_ee_monthly.json` | 0 |
| 303 | METHODS.md | quoted | `vs_ref/unit:ntl_sd` |  | `pipelines/originals/results/check_zonal_monthly.json` | 1.2e-11 |
| 304 | METHODS.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal_monthly.json` | yes |
| 305 | METHODS.md | quoted | `max of inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal_monthly.json` | 1.8e-13 |
| 306 | METHODS.md | quoted | `files_vs_engine/panel_inequality_6_digits` |  | `pipelines/originals/results/check_zonal_monthly.json` | 5e-06 |
| 307 | METHODS.md | quoted | `months_compared` |  | `pipelines/ee/probes/results/js_parity_monthly.json` | 10 |
| 308 | METHODS.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity_monthly.json` | yes |
| 309 | METHODS.md | quoted | `flags_pixels_vs_engine/differ` |  | `pipelines/originals/results/check_ee_monthly.json` | 0 |
| 310 | METHODS.md | quoted | `results/viirs-like-monthly-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | yes |
| 311 | INEQUALITY.md | computed | `median:2024-12` | `ntl_gini` | dataset files | 0.977 |
| 312 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_within` | dataset files | 0.186 |
| 313 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_between` | dataset files | 0.436 |
| 314 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_pw_theil` | dataset files | 0.622 |
| 315 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil_within` | dataset files | 0.494 |
| 316 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil_between` | dataset files | 0.195 |
| 317 | INEQUALITY.md | computed | `agg:BO:2024-12` | `ntl_lpp_theil` | dataset files | 0.690 |
| 318 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.91 |
| 319 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_lpp_gini` | dataset files | −0.95 |
| 320 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_nldi` | dataset files | −0.94 |
| 321 | INEQUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini_lit` | dataset files | +0.29 |
| 322 | INEQUALITY.md | computed | `median:1992-12` | `ntl_pw_gini` | dataset files | 0.841 |
| 323 | INEQUALITY.md | computed | `median:2011-12` | `ntl_pw_gini` | dataset files | 0.793 |
| 324 | INEQUALITY.md | computed | `median:2013-12` | `ntl_pw_gini` | dataset files | 0.771 |
| 325 | INEQUALITY.md | computed | `median:2024-12` | `ntl_pw_gini` | dataset files | 0.711 |
| 326 | INEQUALITY.md | computed | `median:1992-12` | `ntl_pw_gini_lit` | dataset files | 0.216 |
| 327 | INEQUALITY.md | computed | `median:2011-12` | `ntl_pw_gini_lit` | dataset files | 0.306 |
| 328 | INEQUALITY.md | computed | `median:2013-12` | `ntl_pw_gini_lit` | dataset files | 0.337 |
| 329 | INEQUALITY.md | computed | `median:2024-12` | `ntl_pw_gini_lit` | dataset files | 0.379 |
| 330 | INEQUALITY.md | computed | `median:1992-12` | `ntl_lpp_gini` | dataset files | 0.932 |
| 331 | INEQUALITY.md | computed | `median:2011-12` | `ntl_lpp_gini` | dataset files | 0.871 |
| 332 | INEQUALITY.md | computed | `median:2013-12` | `ntl_lpp_gini` | dataset files | 0.802 |
| 333 | INEQUALITY.md | computed | `median:2024-12` | `ntl_lpp_gini` | dataset files | 0.760 |
| 334 | INEQUALITY.md | computed | `median:1992-12` | `ntl_nldi` | dataset files | 0.770 |
| 335 | INEQUALITY.md | computed | `median:2011-12` | `ntl_nldi` | dataset files | 0.630 |
| 336 | INEQUALITY.md | computed | `median:2013-12` | `ntl_nldi` | dataset files | 0.627 |
| 337 | INEQUALITY.md | computed | `median:2024-12` | `ntl_nldi` | dataset files | 0.397 |
| 338 | QUALITY.md | computed | `rows` |  | dataset files | 134,799 |
| 339 | QUALITY.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.6 % |
| 340 | QUALITY.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.2 % |
| 341 | QUALITY.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.5 % |
| 342 | QUALITY.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.2 % |
| 343 | QUALITY.md | quoted | `max of inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal_monthly.json` | 1.8e-13 |
| 344 | QUALITY.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 345 | QUALITY.md | quoted | `all_identical` |  | `pipelines/originals/results/provenance_monthly.json` | yes |
| 346 | QUALITY.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | 1.00 |
| 347 | QUALITY.md | quoted | `M2/power/0.5` |  | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | 1.00 |
| 348 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.93 |
| 349 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 350 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.23 |
| 351 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.41 |
| 352 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 353 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.13 |
| 354 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.32 |
| 355 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.20 |
| 356 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.21 |
| 357 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 358 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.38 |
| 359 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.40 |
| 360 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.12 |
| 361 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.24 |
| 362 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_mean/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 363 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.24 |
| 364 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.01 |
| 365 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.09 |
| 366 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.11 |
| 367 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_mean_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.06 |
| 368 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.03 |
| 369 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.00 |
| 370 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.31 |
| 371 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 372 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.11 |
| 373 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.33 |
| 374 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.44 |
| 375 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.26 |
| 376 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.29 |
| 377 | QUALITY.md | quoted | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.15 |
| 378 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +5.48 |
| 379 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +1.74 |
| 380 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.55 |
| 381 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.35 |
| 382 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-original:ntl_pw/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.27 |
| 383 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/1` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | +0.50 |
| 384 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/2` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.03 |
| 385 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/3` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.05 |
| 386 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/4` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 387 | QUALITY.md | quoted | `results/annual_2011_2013/viirs-like-reharmonized:ntl_pw_rh/5` |  | `pipelines/reharmonize/results/seam_stats_monthly.json` | −0.02 |
| 388 | QUALITY.md | computed | `season:2:1` | `ntl_mean` | dataset files | 0.88 |
| 389 | QUALITY.md | computed | `season:2:8` | `ntl_mean` | dataset files | 1.10 |
| 390 | QUALITY.md | computed | `season:1:3` | `ntl_mean` | dataset files | 0.93 |
| 391 | QUALITY.md | computed | `season:1:10` | `ntl_mean` | dataset files | 1.08 |
| 392 | QUALITY.md | computed | `flag_count:flag_obs_gap:1` |  | dataset files | 332 |
| 393 | QUALITY.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 394 | QUALITY.md | computed | `flag_count:flag_obs_gap:3` |  | dataset files | 297 |
| 395 | QUALITY.md | computed | `flag_count:flag_obs_gap:4` |  | dataset files | 29 |
| 396 | QUALITY.md | computed | `flag_count:flag_obs_gap:5` |  | dataset files | 10 |
| 397 | QUALITY.md | computed | `flag_count:flag_obs_gap:6` |  | dataset files | 2 |
| 398 | QUALITY.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 399 | QUALITY.md | computed | `flag_count:flag_obs_gap:8` |  | dataset files | 1 |
| 400 | QUALITY.md | computed | `flag_count:flag_obs_gap:9` |  | dataset files | 8 |
| 401 | QUALITY.md | computed | `flag_count:flag_obs_gap:10` |  | dataset files | 15 |
| 402 | QUALITY.md | computed | `flag_count:flag_obs_gap:11` |  | dataset files | 72 |
| 403 | QUALITY.md | computed | `flag_count:flag_obs_gap:12` |  | dataset files | 226 |
| 404 | QUALITY.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 405 | QUALITY.md | computed | `flag_count:flag_fire:1` |  | dataset files | 98 |
| 406 | QUALITY.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 407 | QUALITY.md | computed | `flag_count:flag_fire:3` |  | dataset files | 116 |
| 408 | QUALITY.md | computed | `flag_count:flag_fire:4` |  | dataset files | 98 |
| 409 | QUALITY.md | computed | `flag_count:flag_fire:5` |  | dataset files | 86 |
| 410 | QUALITY.md | computed | `flag_count:flag_fire:6` |  | dataset files | 164 |
| 411 | QUALITY.md | computed | `flag_count:flag_fire:7` |  | dataset files | 411 |
| 412 | QUALITY.md | computed | `flag_count:flag_fire:8` |  | dataset files | 783 |
| 413 | QUALITY.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 414 | QUALITY.md | computed | `flag_count:flag_fire:10` |  | dataset files | 722 |
| 415 | QUALITY.md | computed | `flag_count:flag_fire:11` |  | dataset files | 284 |
| 416 | QUALITY.md | computed | `flag_count:flag_fire:12` |  | dataset files | 115 |
| 417 | QUALITY.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 418 | QUALITY.md | computed | `flag_count:flag_repeat_months:1` |  | dataset files | 539 |
| 419 | QUALITY.md | computed | `flag_count:flag_repeat_months:2` |  | dataset files | 564 |
| 420 | QUALITY.md | computed | `flag_count:flag_repeat_months:3` |  | dataset files | 382 |
| 421 | QUALITY.md | computed | `flag_count:flag_repeat_months:4` |  | dataset files | 408 |
| 422 | QUALITY.md | computed | `flag_count:flag_repeat_months:5` |  | dataset files | 411 |
| 423 | QUALITY.md | computed | `flag_count:flag_repeat_months:6` |  | dataset files | 420 |
| 424 | QUALITY.md | computed | `flag_count:flag_repeat_months:7` |  | dataset files | 407 |
| 425 | QUALITY.md | computed | `flag_count:flag_repeat_months:8` |  | dataset files | 443 |
| 426 | QUALITY.md | computed | `flag_count:flag_repeat_months:9` |  | dataset files | 439 |
| 427 | QUALITY.md | computed | `flag_count:flag_repeat_months:10` |  | dataset files | 480 |
| 428 | QUALITY.md | computed | `flag_count:flag_repeat_months:11` |  | dataset files | 501 |
| 429 | QUALITY.md | computed | `flag_count:flag_repeat_months:12` |  | dataset files | 736 |
| 430 | QUALITY.md | computed | `flag_count:flag_repeat_months` |  | dataset files | 5,730 |
| 431 | QUALITY.md | quoted | `units/era 1 (1992-2011)/ntl_mean/median_ratio` |  | `pipelines/originals/results/monthly_vs_annual.json` | 1.010 |
| 432 | QUALITY.md | quoted | `units/era 2 (2013-2024)/ntl_mean/median_ratio` |  | `pipelines/originals/results/monthly_vs_annual.json` | 0.993 |
| 433 | QUALITY.md | quoted | `units/era 1 (1992-2011)/ntl_mean/within_5pc` |  | `pipelines/originals/results/monthly_vs_annual.json` | 80 % |
| 434 | QUALITY.md | quoted | `units/era 2 (2013-2024)/ntl_mean/within_5pc` |  | `pipelines/originals/results/monthly_vs_annual.json` | 76 % |
| 435 | QUALITY.md | computed | `rho:2024-12:pop_share_lit` | `ntl_pw_gini` | dataset files | −0.91 |
| 436 | DECISIONS.md | quoted | `viirs-like/all_units/A_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 155 |
| 437 | DECISIONS.md | quoted | `viirs-like/all_units/B_lit_px_2013` |  | `pipelines/ee/probes/results/p4_salt.json` | 4 |
| 438 | DECISIONS.md | quoted | `restates_min` |  | `pipelines/originals/results/stats_menu.json` | 0.9 |
| 439 | DECISIONS.md | quoted | `restates/ntl_p99/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 440 | DECISIONS.md | quoted | `restates/ntl_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.93 |
| 441 | DECISIONS.md | quoted | `restates/share_lit/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 442 | DECISIONS.md | quoted | `restates/ntl_pw_p90/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.98 |
| 443 | DECISIONS.md | quoted | `restates/ntl_pw_sd/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.95 |
| 444 | DECISIONS.md | quoted | `land_gini/viirs-like/ntl_gini_median` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 445 | DECISIONS.md | quoted | `correlations/ntl_gini~ntl_mean/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.89 |
| 446 | DECISIONS.md | quoted | `correlations/ntl_cv~ntl_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.96 |
| 447 | DECISIONS.md | quoted | `restates/ntl_pw_top10/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.97 |
| 448 | DECISIONS.md | quoted | `restates/ntl_pw_theil/rank_correlation/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 1.00 |
| 449 | DECISIONS.md | quoted | `correlations/ntl_pw_gini_lit~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | +0.20 |
| 450 | DECISIONS.md | quoted | `correlations/ntl_pw_gini~pop_share_lit/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.92 |
| 451 | DECISIONS.md | quoted | `correlations/ntl_lpp_gini~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | 0.87 |
| 452 | DECISIONS.md | quoted | `correlations/primacy_light~ntl_pw_gini/viirs-like` |  | `pipelines/originals/results/stats_menu.json` | −0.45 |
| 453 | CHANGELOG.md | computed | `months` |  | dataset files | 393 |
| 454 | CHANGELOG.md | computed | `rows` |  | dataset files | 134,799 |
| 455 | EXERCISES.md | computed | `rows` |  | dataset files | 134,799 |
| 456 | EXERCISES.md | computed | `zero_share` | `ntl_mean` | dataset files | 3.7 % |
| 457 | EXERCISES.md | computed | `zero_share:1` | `ntl_mean` | dataset files | 4.6 % |
| 458 | EXERCISES.md | computed | `zero_share:2` | `ntl_mean` | dataset files | 2.2 % |
| 459 | EXERCISES.md | computed | `always_lit` | `ntl_mean` | dataset files | 249 |
| 460 | EXERCISES.md | computed | `zero_share` | `ntl_pw` | dataset files | 6.0 % |
| 461 | EXERCISES.md | computed | `zero_share:1` | `ntl_pw` | dataset files | 8.5 % |
| 462 | EXERCISES.md | computed | `zero_share:2` | `ntl_pw` | dataset files | 2.2 % |
| 463 | EXERCISES.md | computed | `always_lit` | `ntl_pw` | dataset files | 234 |
| 464 | EXERCISES.md | computed | `season:2:1` | `ntl_mean` | dataset files | 0.88 |
| 465 | EXERCISES.md | computed | `season:2:8` | `ntl_mean` | dataset files | 1.10 |
| 466 | EXERCISES.md | computed | `season:1:3` | `ntl_mean` | dataset files | 0.93 |
| 467 | EXERCISES.md | computed | `season:1:10` | `ntl_mean` | dataset files | 1.08 |
| 468 | EXERCISES.md | computed | `dlog_n:2023-08:2024-08` | `ntl_mean` | dataset files | 339 |
| 469 | EXERCISES.md | computed | `dlog_median:2023-08:2024-08` | `ntl_mean` | dataset files | +0.049 |
| 470 | EXERCISES.md | computed | `dlog_n:2023-08:2024-08` | `ntl_pw` | dataset files | 339 |
| 471 | EXERCISES.md | computed | `dlog_median:2023-08:2024-08` | `ntl_pw` | dataset files | −0.038 |
| 472 | EXERCISES.md | computed | `national_dlog:2019-04:2020-04` | `ntl_mean` | dataset files | +0.039 |
| 473 | EXERCISES.md | computed | `national_dlog:2020-02:2020-04` | `ntl_mean` | dataset files | +0.130 |
| 474 | EXERCISES.md | computed | `national_dlog:2019-04:2020-04` | `ntl_pw` | dataset files | 0.000 |
| 475 | EXERCISES.md | computed | `national_dlog:2020-02:2020-04` | `ntl_pw` | dataset files | +0.194 |
| 476 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:1` | `ntl_mean` | dataset files | +1.19 |
| 477 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:2` | `ntl_mean` | dataset files | +0.06 |
| 478 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:3` | `ntl_mean` | dataset files | −0.12 |
| 479 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:4` | `ntl_mean` | dataset files | −0.30 |
| 480 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:5` | `ntl_mean` | dataset files | 0.00 |
| 481 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:1` | `ntl_mean` | dataset files | −0.10 |
| 482 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:2` | `ntl_mean` | dataset files | −0.06 |
| 483 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:3` | `ntl_mean` | dataset files | −0.05 |
| 484 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:4` | `ntl_mean` | dataset files | −0.05 |
| 485 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:5` | `ntl_mean` | dataset files | +0.07 |
| 486 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:1` | `ntl_pw` | dataset files | +5.14 |
| 487 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:2` | `ntl_pw` | dataset files | +0.74 |
| 488 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:3` | `ntl_pw` | dataset files | +0.21 |
| 489 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:4` | `ntl_pw` | dataset files | +0.07 |
| 490 | EXERCISES.md | computed | `dlog_median:2011-04:2012-04:5` | `ntl_pw` | dataset files | +0.22 |
| 491 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:1` | `ntl_pw` | dataset files | +0.04 |
| 492 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:2` | `ntl_pw` | dataset files | −0.09 |
| 493 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:3` | `ntl_pw` | dataset files | −0.01 |
| 494 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:4` | `ntl_pw` | dataset files | −0.03 |
| 495 | EXERCISES.md | computed | `dlog_median:2013-04:2014-04:5` | `ntl_pw` | dataset files | +0.05 |
| 496 | EXERCISES.md | computed | `flag_count:flag_obs_gap` |  | dataset files | 1,353 |
| 497 | EXERCISES.md | computed | `flag_count:flag_obs_gap:2` |  | dataset files | 360 |
| 498 | EXERCISES.md | computed | `flag_count:flag_obs_gap:7` |  | dataset files | 1 |
| 499 | EXERCISES.md | computed | `flag_count:flag_fire` |  | dataset files | 3,968 |
| 500 | EXERCISES.md | computed | `flag_count:flag_fire:9` |  | dataset files | 985 |
| 501 | EXERCISES.md | computed | `flag_count:flag_fire:2` |  | dataset files | 106 |
| 502 | EXERCISES.md | computed | `max_unit:2024-08` | `ntl_mean` | dataset files | El Alto |
| 503 | EXERCISES.md | computed | `max:2024-08` | `ntl_mean` | dataset files | 34.76 |
| 504 | EXERCISES.md | computed | `median:2024-08` | `ntl_mean` | dataset files | 0.035 |
| 505 | EXERCISES.md | computed | `max_unit:2024-08` | `ntl_pw` | dataset files | Potosí |
| 506 | EXERCISES.md | computed | `max:2024-08` | `ntl_pw` | dataset files | 87.49 |
| 507 | EXERCISES.md | computed | `median:2024-08` | `ntl_pw` | dataset files | 1.557 |
| 508 | EXERCISES.md | computed | `median:2024-12` | `ntl_pw_gini` | dataset files | 0.711 |
| 509 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil` | dataset files | 0.622 |
| 510 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_within` | dataset files | 0.186 |
| 511 | EXERCISES.md | computed | `agg:BO:2024-12` | `ntl_pw_theil_between` | dataset files | 0.436 |
| 512 | AUDIT.md | quoted | `n_months` |  | `pipelines/originals/results/provenance_monthly.json` | 17 |
| 513 | AUDIT.md | quoted | `all_identical` |  | `pipelines/originals/results/provenance_monthly.json` | passes |
| 514 | AUDIT.md | quoted | `15s/fingerprints_reproduced` |  | `datasets/_shared/membership/summary.json` | yes |
| 515 | AUDIT.md | quoted | `n_failures` |  | `pipelines/originals/results/check_ee_monthly.json` | 0 |
| 516 | AUDIT.md | quoted | `engine_vs_ee_stats/ntl_sd/max_rel` |  | `pipelines/originals/results/check_ee_monthly.json` | 1.2e-11 |
| 517 | AUDIT.md | quoted | `all_pass` |  | `pipelines/originals/results/check_zonal_monthly.json` | passes |
| 518 | AUDIT.md | quoted | `max of inequality_vs_ref/*` |  | `pipelines/originals/results/check_zonal_monthly.json` | 1.8e-13 |
| 519 | AUDIT.md | quoted | `files_vs_engine/panel_inequality_6_digits` |  | `pipelines/originals/results/check_zonal_monthly.json` | 5e-06 |
| 520 | AUDIT.md | quoted | `all_equal` |  | `pipelines/ee/probes/results/js_parity_monthly.json` | passes |
| 521 | AUDIT.md | quoted | `months_compared` |  | `pipelines/ee/probes/results/js_parity_monthly.json` | 10 |
| 522 | AUDIT.md | quoted | `flags_pixels_vs_engine/differ` |  | `pipelines/originals/results/check_ee_monthly.json` | 0 |
| 523 | AUDIT.md | quoted | `results/viirs-like-monthly-original/ok` |  | `pipelines/stata/results/check_panel_dta.json` | passes |
