# Exercises: DMSP-like, original (NTL4Bolivia 2.2)

`dmsp-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

Short exercises on this dataset, in Python (pandas); each gives the answer the shipped files produce, so you can check
your work. Most work with any statistic of the panel: set `STAT` to `ntl_mean` (the plain mean) or `ntl_pw` (the PW
mean), the two the answers give, then try others. Start from the dataset's folder:

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
U = pd.read_csv('../_shared/units.csv', dtype={'geo_id': str})
STAT = 'ntl_mean'
W = P.pivot(index='geo_id', columns='year', values=STAT)
fifth = U.set_index('geo_id').fifth.reindex(W.index)
```

## E1. How much of the panel is dark?

Count the unit-years and the share whose `STAT` is 0. Then count the units that are above 0 in every year.

*Answer:* 11,319 unit-years.
- `ntl_mean`: 44.0 % are 0; 88 units are above 0 in every year; 51.6 % of era 1 and
  28.9 % of era 2 are 0.
- `ntl_pw`: 44.5 % are 0; 86 units are above 0 in every year; 52.0 % of era 1 and
  29.5 % of era 2 are 0.

What does the difference between the eras tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `STAT` in 2024, and what is the median over all units?

*Answer:*
- `ntl_mean`: El Alto, 108.16 DN; median 0.040.
- `ntl_pw`: El Alto, 227.27 DN; median 0.864.

## E3. Growth within an era

Compute ln `STAT`(2024) − ln `STAT`(2014) for the units above 0 in both years. How many units, and the median?

```python
ok = (W[2014] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2014])
```

*Answer:*
- `ntl_mean`: 203 units, median +1.072.
- `ntl_pw`: 200 units, median +0.744.

## E4. The seam, by fifth

Compute the median change of ln `STAT` from 2013 to 2014 within each fifth of brightness.

```python
d = np.log(W[2014].where(W[2014] > 0)) - np.log(W[2013].where(W[2013] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5:
- `ntl_mean`: –, +0.83, +0.41, +0.06, −0.10 (– : no unit of fifth 1 is above 0 in both years).
- `ntl_pw`: –, +0.45, +0.32, −0.16, −0.19 (– : no unit of fifth 1 is above 0 in both years).

A change of one year should be close to 0 in every fifth; is it? Repeat with the reharmonized [`dmsp-like-reharmonized`](../dmsp-like-reharmonized/EXERCISES.md#e4-the-seam-by-fifth).

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:*
- `ntl_mean`: 2016→2017: +0.280 (fifth 1), +0.086 (fifth 5); 2015→2016: −0.001, +0.091.
- `ntl_pw`: 2016→2017: +0.205 (fifth 1), +0.043 (fifth 5); 2015→2016: 0.000, +0.079.

What would a regression with year effects but no unit-specific 2017 term do with this?

## E6. The fixed weight

Compare `ntl_pw` with `ntl_pw_tv` (the same year's WorldPop) in 2020: the median absolute difference of their logs.

*Answer:* 0.003. Where would you expect the two to differ most?

## E7. The moving mask

How many unit-years have `flag_mask_change` = 1, in how many units?

*Answer:* 134 unit-years in 17 units. Look at one of them: does `ntl_mean` jump in the flagged years?

## E8. Choosing a statistic

In 2024, how alike do the plain mean and the brightest pixel rank the units? Compute Spearman's correlation of
`ntl_mean` with `ntl_max` and with `ntl_p99`, and of `ntl_pw` with `ntl_pw_p90`.

```python
x = P[P.year == 2024]
x['ntl_mean'].rank().corr(x['ntl_max'].rank())
```

*Answer:* 0.855, 0.951 and 0.977. Which statistic would you use for "how
lit is this municipality", and which for "how bright is its brightest place"?

## E9. People in lit pixels

What share of Bolivia's people (WorldPop 2024) lives in a lit pixel (above 0 DN), in 2014 and in 2024? Use
`data/aggregates.csv`, or weight `pop_share_lit` by `pop_wp_2024`.

*Answer:* 71.5 % in 2014, 77.6 % in 2024. Why compare two years of the same era?

## E10. Light and electricity

Correlate ln `STAT` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's values are
0.674 for `ntl_mean` and 0.627 for `ntl_pw` (C5). Why within departments?

## E11. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `STAT`. Which
units are dark, and where are they? Map `ntl_max` next to it: what changes?

## E12. Inequality inside the units

In 2024, what is the median of `ntl_pw_gini` (the Gini of the light the unit's people live under) across units, and what is its
rank correlation with the share of people in lit pixels (`pop_share_lit`)? Do the same with `ntl_pw_gini_lit`, the Gini
among the people in lit pixels only.

```python
x = P[P.year == 2024].set_index('geo_id')
o = x
for c in ['ntl_pw_gini', 'ntl_pw_gini_lit']:
    print(c, x[c].median(), x[c].corr(o['pop_share_lit'], method='spearman'))
```

*Answer:* `ntl_pw_gini`: median 0.622, rank correlation −0.96; `ntl_pw_gini_lit`: median 0.168,
rank correlation +0.41. The first mostly measures who has light at all; the second, how unequal the light is among
those who have it ([INEQUALITY.md](INEQUALITY.md)).

Then read Bolivia's row of `data/aggregates.csv` in 2024: how much of the Theil T among people is inequality inside
the units, and how much between them? And of the Theil T of light per person?

*Answer:* among people, 0.121 within and 0.543 between (of 0.664); light per
person, 0.831 within and 0.294 between (of 1.125). Why does the split turn
around when the light is shared among a pixel's residents?
