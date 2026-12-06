# The monthly dataset's seam check (amendment 2)

Frozen parameters: `evaluation/amendments/2026-12-06-monthly.yaml`. Rule (owner, 2026-12-06): `viirs-like-monthly-reharmonized` is built unless, for both statistics, M1 passes, M2's power at δ = 0.5 is at least 0.8, and M3 passes.

**Verdict: reharmonize.** Missed: viirs-like-monthly-original/ntl_mean: M1, M3; viirs-like-monthly-original/ntl_pw: M1, M3.

## `viirs-like-monthly-original/ntl_mean`

Seam 2012-03 → 2012-04; 324 ordinary blocks; M3 against 390 seasonally adjusted one-month changes.

| | Q1 | Q2 | Q3 | Q4 | Q5 | Q1 − Q5 | passes |
|---|---|---|---|---|---|---|---|
| M1 seam block, z (rank p) | 13.45 (0.003) | -1.23 (0.342) | -2.81 (0.012) | -4.59 (0.003) | -2.37 (0.052) | 10.71 (0.003) | no |
| M3 March → April 2012, adjusted, z (rank p) | 34.97 (0.003) | 1.60 (0.327) | -2.47 (0.100) | -3.81 (0.020) | -2.62 (0.064) | 10.95 (0.003) | no |
| M4 step block (descriptive) | 9.65 (0.003) | 11.73 (0.003) | 3.06 (0.009) | 1.67 (0.092) | 0.99 (0.332) | 6.04 (0.003) | no |
| M4 Dec 2016 → Jan 2017, adjusted (descriptive) | 20.80 (0.003) | 14.99 (0.003) | 5.00 (0.013) | 3.06 (0.031) | 3.33 (0.038) | 3.74 (0.028) | no |

M2 power (δ = 0.25 / 0.5 / 1.0): 0.91 / 1.00 / 1.00 (enough); false alarms at δ = 0: 0.20. M3 power (reported): 0.32 / 0.96 / 1.00; false alarms: 0.13.

## `viirs-like-monthly-original/ntl_pw`

Seam 2012-03 → 2012-04; 324 ordinary blocks; M3 against 390 seasonally adjusted one-month changes.

| | Q1 | Q2 | Q3 | Q4 | Q5 | Q1 − Q5 | passes |
|---|---|---|---|---|---|---|---|
| M1 seam block, z (rank p) | 66.02 (0.003) | 17.90 (0.003) | 3.02 (0.003) | 1.26 (0.194) | 1.52 (0.154) | 45.25 (0.003) | no |
| M3 March → April 2012, adjusted, z (rank p) | 108.95 (0.003) | 31.86 (0.003) | 0.65 (0.519) | -1.37 (0.197) | -0.93 (0.343) | 50.91 (0.003) | no |
| M4 step block (descriptive) | 3.38 (0.009) | 3.08 (0.034) | 0.22 (0.852) | -0.32 (0.778) | -0.28 (0.782) | 2.48 (0.003) | no |
| M4 Dec 2016 → Jan 2017, adjusted (descriptive) | 6.83 (0.023) | 12.71 (0.013) | 3.06 (0.049) | 2.17 (0.074) | 2.62 (0.056) | 0.92 (0.350) | no |

M2 power (δ = 0.25 / 0.5 / 1.0): 0.95 / 1.00 / 1.00 (enough); false alarms at δ = 0: 0.20. M3 power (reported): 0.60 / 0.99 / 1.00; false alarms: 0.14.

The monthly datasets are not evaluated by C3–C10 (their benchmarks are annual) and receive no recommendation for levels, growth within an era or growth across the seam.
