# Exercises: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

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
- `ntl_mean_rh`: 3.7 % are 0; 293 units are above 0 in every year; 4.9 % of era 1 and
  2.0 % of era 2 are 0.
- `ntl_pw_rh`: 6.0 % are 0; 273 units are above 0 in every year; 8.6 % of era 1 and
  2.1 % of era 2 are 0.

What does the difference between the eras tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `STAT` in 2024, and what is the median over all units?

*Answer:*
- `ntl_mean_rh`: El Alto, 32.11 nW/cm²/sr; median 0.028.
- `ntl_pw_rh`: Potosí, 83.24 nW/cm²/sr; median 1.337.

## E3. Growth within an era

Compute ln `STAT`(2024) − ln `STAT`(2013) for the units above 0 in both years. How many units, and the median?

```python
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
```

*Answer:*
- `ntl_mean_rh`: 329 units, median +1.114.
- `ntl_pw_rh`: 328 units, median +0.607.

Why 2013 and not 2012? (2012 is a nine-month year.)

## E4. The seam, by fifth

Compute the median change of ln `STAT` from 2011 to 2013 within each fifth of brightness.

```python
d = np.log(W[2013].where(W[2013] > 0)) - np.log(W[2011].where(W[2011] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5:
- `ntl_mean_rh`: +0.20, +0.04, +0.06, +0.03, +0.17.
- `ntl_pw_rh`: +0.54, 0.00, +0.07, +0.06, +0.07.

Do the same with the original dataset [`viirs-like-original`](../viirs-like-original/EXERCISES.md#e4-the-seam-by-fifth) and compare: each link should remove the pattern by fifth of its own headline.

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:*
- `ntl_mean_rh`: 2016→2017: +0.416 (fifth 1), +0.064 (fifth 5); 2015→2016: +0.024, +0.072.
- `ntl_pw_rh`: 2016→2017: +0.108 (fifth 1), 0.000 (fifth 5); 2015→2016: +0.124, +0.069.

This dataset corrects the step; is anything left?

## E6. The links and their intervals

How many units are identified (`link_identified_mean`, `link_identified_pw` = 1) in each fifth, and what is the median
factor exp(1.96 × `link_sd_<family>`) that the era-1 interval spans on each side?

*Answer:*
- the mean link: identified 35, 69, 68, 69, 68; median factor 3.36, 2.39, 2.12, 1.40, 1.29.
- the PW link: identified 23, 69, 68, 69, 68; median factor 72.77, 3.75, 1.77, 1.50, 1.39.

For a unit in the darkest fifth, what does the interval of its 2005 value say about its growth 2005–2020? Which
link would you use for `ntl_p90_rh`, and which for `ntl_pw_p90_rh`?

## E7. The other statistics at the seam

Repeat E4 for all units at once with `ntl_max_rh`, then with `ntl_mean_rh`. Each link was fitted on its family's headline;
does it make the brightest pixel continuous too?

*Answer:* median change 2011→2013: `ntl_max_rh` +0.79, `ntl_mean_rh` +0.10.
Compare with an ordinary pair of years inside an era ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)).

## E8. Choosing a statistic

In 2024, how alike do the plain mean and the brightest pixel rank the units? Compute Spearman's correlation of
`ntl_mean_rh` with `ntl_max_rh` and with `ntl_p99_rh`, and of `ntl_pw_rh` with `ntl_pw_p90_rh`.

```python
x = P[P.year == 2024]
x['ntl_mean_rh'].rank().corr(x['ntl_max_rh'].rank())
```

*Answer:* 0.600, 0.979 and 0.978. Which statistic would you use for "how
lit is this municipality", and which for "how bright is its brightest place"?

## E9. Light and electricity

Correlate ln `STAT` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's values are
0.653 for `ntl_mean_rh` and 0.658 for `ntl_pw_rh` (C5). Why within departments?

## E10. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `STAT`. Which
units are dark, and where are they? Map `ntl_max_rh` next to it: what changes?

## E11. Inequality inside the units

In 2024, what is the median of `ntl_pw_gini_rh` (the Gini of the light the unit's people live under) across units, and what is its
rank correlation with the share of people in lit pixels (`pop_share_lit`, in the original dataset)? Do the same with `ntl_pw_gini_lit_rh`, the Gini
among the people in lit pixels only.

```python
x = P[P.year == 2024].set_index('geo_id')
o = pd.read_csv('../viirs-like-original/data/panel.csv', dtype={'geo_id': str}).query('year == 2024').set_index('geo_id')
for c in ['ntl_pw_gini_rh', 'ntl_pw_gini_lit_rh']:
    print(c, x[c].median(), x[c].corr(o['pop_share_lit'], method='spearman'))
```

*Answer:* `ntl_pw_gini_rh`: median 0.691, rank correlation −0.92; `ntl_pw_gini_lit_rh`: median 0.381,
rank correlation +0.16. The first mostly measures who has light at all; the second, how unequal the light is among
those who have it ([INEQUALITY.md](INEQUALITY.md)).

Then read Bolivia's row of `data/aggregates.csv` in 2024: how much of the Theil T among people is inequality inside
the units, and how much between them? And of the Theil T of light per person?

*Answer:* among people, 0.167 within and 0.449 between (of 0.616); light per
person, 0.455 within and 0.206 between (of 0.661). Why does the split turn
around when the light is shared among a pixel's residents?
