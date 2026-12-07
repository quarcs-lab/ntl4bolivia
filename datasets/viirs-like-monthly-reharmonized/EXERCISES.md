# Exercises: VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

Short exercises on this dataset, in Python (pandas); each gives the answer the shipped files produce, so you can check
your work. Set `STAT` to `ntl_mean_rh` (the plain mean) or `ntl_pw_rh` (the PW mean), the two the answers give, then try
others. Start from the dataset's folder:

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
A = pd.read_csv('data/aggregates.csv', dtype={'zone': str})
U = pd.read_csv('../_shared/units.csv', dtype={'geo_id': str})
STAT = 'ntl_mean_rh'
W = P.pivot(index='geo_id', columns='period', values=STAT)
fifth = U.set_index('geo_id').fifth.reindex(W.index)
nat = A[A.level == 'nation'].set_index('period')[STAT]   # Bolivia, month by month
```

## E1. How much of the panel is dark?

Count the unit-months and the share whose `STAT` is 0, by era.

*Answer:* 134,799 unit-months.
- `ntl_mean_rh`: 3.8 % are 0; 4.6 % of era 1 and 2.4 % of era 2; 244 units are above 0 in every month.
- `ntl_pw_rh`: 6.1 % are 0; 8.5 % of era 1 and 2.4 % of era 2; 231 units are above 0 in every month.

## E2. The seasons

For each era's full years (1993–2011 and 2013–2024), average Bolivia's value of each calendar month, and divide by
the mean of the twelve averages. Which month is lowest, which highest?

```python
s = nat.to_frame('v').assign(y=lambda x: x.index.str[:4].astype(int), c=lambda x: x.index.str[5:].astype(int))
for lo, hi in ((1993, 2011), (2013, 2024)):
    a = s[s.y.between(lo, hi)].groupby('c').v.mean()
    print(lo, hi, (a / a.mean()).round(2).tolist())
```

*Answer* (`ntl_mean_rh`): era 2, January 0.88, August 1.10; era 1, March 0.93, October 1.08. Why might
the eras differ? (DATA_GUIDE §8.1.)

## E3. A 12-month change

Compute ln `STAT`(2024-08) − ln `STAT`(2023-08) for the units above 0 in both months. How many units, and the median?

*Answer:*
- `ntl_mean_rh`: 339 units, median +0.090.
- `ntl_pw_rh`: 339 units, median −0.035.

Now do it from 2024-02 to 2024-08, the same year. Why is the answer not growth?

## E4. The April 2020 lockdown

Bolivia's national quarantine began in March 2020. Compare Bolivia's value in April 2020 with April 2019, and with
February 2020.

*Answer:*
- `ntl_mean_rh`: April 2019 to April 2020, +0.048; February to April 2020, +0.135.
- `ntl_pw_rh`: April 2019 to April 2020, 0.000; February to April 2020, +0.195.

The February-to-April change is about the seasonal rise (E2). At the national level, the lockdown leaves no visible
dip in night lights. Try the departments' capitals, the brightest units.

## E5. The seam, by fifth

For each fifth, the median 12-month change from April 2011 to April 2012 (across the seam), against April 2013 to April
2014 (inside era 2).

*Answer* (median Δ ln, by fifth 1 … 5):
- `ntl_mean_rh`, across the seam: −0.01 −0.27 −0.07 −0.14 +0.11; inside era 2: −0.11 −0.08 −0.06 −0.05 +0.07.
- `ntl_pw_rh`, across the seam: +0.61 −0.62 −0.37 −0.30 −0.05; inside era 2: +0.03 −0.09 −0.01 −0.04 +0.05.

What do the second to fourth fifths tell you about the links (QUALITY.md §2.3)?

## E6. Clouds and fires, by month

Count the unit-months with `flag_obs_gap` = 1 and with `flag_fire` = 1 in each calendar month.

*Answer:* `flag_obs_gap`: 1,353 in all, 360 in February and 1 in July; `flag_fire`:
3,968, 985 in September and 106 in February.

## E7. The brightest unit in a month

Which unit has the largest `STAT` in August 2024, and what is the median over all units?

*Answer:*
- `ntl_mean_rh`: El Alto, 34.68 nW/cm²/sr; median 0.031.
- `ntl_pw_rh`: Potosí, 87.39 nW/cm²/sr; median 1.486.

## E8. The months and the year

Average each unit's twelve months of 2024 and compare with the annual dataset's 2024 value
(`../viirs-like-reharmonized/data/panel.csv`). Are they equal? (DATA_GUIDE §8.10.)

## E9. Inequality in a month

In December 2024, what is the median of `ntl_pw_gini_rh` across units, and what is Bolivia's Theil T among people, inside the
units and between them (`A`, `level == 'nation'`)?

*Answer:* median 0.724; Theil T among people 0.625, of which 0.187 within and
0.439 between. Compare December with August of the same year: do the months agree?
