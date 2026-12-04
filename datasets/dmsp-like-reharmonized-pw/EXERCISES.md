# Exercises: DMSP-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

Short exercises on this dataset, in Python (pandas); each gives the answer the shipped files produce, so you can check
your work. Start from the dataset's folder:

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
U = pd.read_csv('../_shared/units.csv', dtype={'geo_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_pw_rh')
fifth = U.set_index('geo_id').fifth.reindex(W.index)
```

## E1. How much of the panel is dark?

Count the unit-years and the share whose `ntl_pw_rh` is 0. Then count the units that are above 0 in every year.

*Answer:* 11,319 unit-years; 44.5 % are 0; 86 units are above 0 in every year.
Now compare the share of zeros in the two eras: 52.0 % in era 1, 29.5 % in era 2. What does the
difference tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `ntl_pw_rh` in 2024, and what is the median over all units?

*Answer:* El Alto, 226.92 DN; median 0.745.

## E3. Growth within an era

Compute ln `ntl_pw_rh`(2024) − ln `ntl_pw_rh`(2014) for the units above 0 in both years. How many units, and the
median?

```python
ok = (W[2014] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2014])
```

*Answer:* 200 units, median +0.674.

## E4. The seam, by fifth

Compute the median change of ln `ntl_pw_rh` from 2013 to 2014 within each fifth of brightness.

```python
d = np.log(W[2014].where(W[2014] > 0)) - np.log(W[2013].where(W[2013] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5: –, +0.30, +0.28, +0.08, +0.09 (– : no unit of fifth 1 is above 0 in both years).
Do the same with the original dataset [`dmsp-like-original-pw`](../dmsp-like-original-pw/EXERCISES.md#e4-the-seam-by-fifth) and compare: the link should remove the pattern by fifth.

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:* 2016→2017: −0.087 (fifth 1), +0.025 (fifth 5); 2015→2016: 0.000, +0.079.
This dataset corrects the step; is anything left?

## E6. The link and its interval

How many units are identified (`link_identified` = 1) in each fifth, and what is the median factor exp(1.96 ×
`link_sd`) that the era-1 interval spans on each side?

*Answer:* identified 0, 13, 46, 64, 68; median factor 25.59, 25.59, 2.29, 1.56, 1.26.
For a unit in the darkest fifth, what does the interval of its 2005 value say about its growth 2005–2020?

## E7. Light and electricity

Correlate ln `ntl_pw_rh` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's value is
0.632 (C5). Why within departments?

## E8. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `ntl_pw_rh`. Which
units are dark, and where are they?
