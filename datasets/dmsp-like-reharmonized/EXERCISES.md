# Exercises: DMSP-like, reharmonized (NTL4Bolivia 2.2)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

Short exercises on this dataset, in Python (pandas); each gives the answer the shipped files produce, so you can check
your work. Most work with any statistic of the panel: set `STAT` to `ntl_mean_rh` (the plain mean) or `ntl_pw_rh` (the PW
mean), the two the answers give, then try others. Start from the dataset's folder:

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
U = pd.read_csv('../_shared/units.csv', dtype={'geo_id': str})
STAT = 'ntl_mean_rh'
W = P.pivot(index='geo_id', columns='year', values=STAT)
fifth = U.set_index('geo_id').fifth.reindex(W.index)
```

## E1. How much of the panel is dark?

Count the unit-years and the share whose `STAT` is 0. Then count the units that are above 0 in every year.

*Answer:* 11,319 unit-years.
- `ntl_mean_rh`: 44.0 % are 0; 88 units are above 0 in every year; 51.6 % of era 1 and
  28.9 % of era 2 are 0.
- `ntl_pw_rh`: 44.5 % are 0; 86 units are above 0 in every year; 52.0 % of era 1 and
  29.5 % of era 2 are 0.

What does the difference between the eras tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `STAT` in 2024, and what is the median over all units?

*Answer:*
- `ntl_mean_rh`: El Alto, 107.87 DN; median 0.036.
- `ntl_pw_rh`: El Alto, 226.92 DN; median 0.745.

## E3. Growth within an era

Compute ln `STAT`(2024) − ln `STAT`(2014) for the units above 0 in both years. How many units, and the median?

```python
ok = (W[2014] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2014])
```

*Answer:*
- `ntl_mean_rh`: 203 units, median +0.929.
- `ntl_pw_rh`: 200 units, median +0.674.

## E4. The seam, by fifth

Compute the median change of ln `STAT` from 2013 to 2014 within each fifth of brightness.

```python
d = np.log(W[2014].where(W[2014] > 0)) - np.log(W[2013].where(W[2013] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5:
- `ntl_mean_rh`: –, +0.73, +0.18, +0.12, +0.09 (– : no unit of fifth 1 is above 0 in both years).
- `ntl_pw_rh`: –, +0.30, +0.28, +0.08, +0.09 (– : no unit of fifth 1 is above 0 in both years).

Do the same with the original dataset [`dmsp-like-original`](../dmsp-like-original/EXERCISES.md#e4-the-seam-by-fifth) and compare: each link should remove the pattern by fifth of its own headline.

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:*
- `ntl_mean_rh`: 2016→2017: +0.221 (fifth 1), +0.058 (fifth 5); 2015→2016: −0.001, +0.091.
- `ntl_pw_rh`: 2016→2017: −0.087 (fifth 1), +0.025 (fifth 5); 2015→2016: 0.000, +0.079.

This dataset corrects the step; is anything left?

## E6. The links and their intervals

How many units are identified (`link_identified_mean`, `link_identified_pw` = 1) in each fifth, and what is the median
factor exp(1.96 × `link_sd_<family>`) that the era-1 interval spans on each side?

*Answer:*
- the mean link: identified 0, 12, 45, 63, 68; median factor 9.84, 9.82, 2.23, 1.65, 1.34.
- the PW link: identified 0, 13, 46, 64, 68; median factor 25.59, 25.59, 2.29, 1.56, 1.26.

For a unit in the darkest fifth, what does the interval of its 2005 value say about its growth 2005–2020? Which
link would you use for `ntl_p90_rh`, and which for `ntl_pw_p90_rh`?

## E7. The other statistics at the seam

Repeat E4 for all units at once with `ntl_max_rh`, then with `ntl_mean_rh`. Each link was fitted on its family's headline;
does it make the brightest pixel continuous too?

*Answer:* median change 2013→2014: `ntl_max_rh` −0.21, `ntl_mean_rh` +0.11.
Compare with an ordinary pair of years inside an era ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)).

## E8. Choosing a statistic

In 2024, how alike do the plain mean and the brightest pixel rank the units? Compute Spearman's correlation of
`ntl_mean_rh` with `ntl_max_rh` and with `ntl_p99_rh`, and of `ntl_pw_rh` with `ntl_pw_p90_rh`.

```python
x = P[P.year == 2024]
x['ntl_mean_rh'].rank().corr(x['ntl_max_rh'].rank())
```

*Answer:* 0.864, 0.948 and 0.978. Which statistic would you use for "how
lit is this municipality", and which for "how bright is its brightest place"?

## E9. Light and electricity

Correlate ln `STAT` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's values are
0.659 for `ntl_mean_rh` and 0.632 for `ntl_pw_rh` (C5). Why within departments?

## E10. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `STAT`. Which
units are dark, and where are they? Map `ntl_max_rh` next to it: what changes?

## E11. Inequality inside the units

In 2024, what is the median of `ntl_pw_gini_rh` (the Gini of the light the unit's people live under) across units, and what is its
rank correlation with the share of people in lit pixels (`pop_share_lit`, in the original dataset)? Do the same with `ntl_pw_gini_lit_rh`, the Gini
among the people in lit pixels only.

```python
x = P[P.year == 2024].set_index('geo_id')
o = pd.read_csv('../dmsp-like-original/data/panel.csv', dtype={'geo_id': str}).query('year == 2024').set_index('geo_id')
for c in ['ntl_pw_gini_rh', 'ntl_pw_gini_lit_rh']:
    print(c, x[c].median(), x[c].corr(o['pop_share_lit'], method='spearman'))
```

*Answer:* `ntl_pw_gini_rh`: median 0.622, rank correlation −0.96; `ntl_pw_gini_lit_rh`: median 0.168,
rank correlation +0.41. The first mostly measures who has light at all; the second, how unequal the light is among
those who have it ([INEQUALITY.md](INEQUALITY.md)).

Then read Bolivia's row of `data/aggregates.csv` in 2024: how much of the Theil T among people is inequality inside
the units, and how much between them? And of the Theil T of light per person?

*Answer:* among people, 0.121 within and 0.546 between (of 0.667); light per
person, 0.819 within and 0.301 between (of 1.121). Why does the split turn
around when the light is shared among a pixel's residents?
