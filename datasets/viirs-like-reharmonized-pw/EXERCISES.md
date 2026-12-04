# Exercises: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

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

*Answer:* 11,319 unit-years; 6.0 % are 0; 273 units are above 0 in every year.
Now compare the share of zeros in the two eras: 8.6 % in era 1, 2.1 % in era 2. What does the
difference tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `ntl_pw_rh` in 2024, and what is the median over all units?

*Answer:* Potosí, 83.24 nW/cm²/sr; median 1.337.

## E3. Growth within an era

Compute ln `ntl_pw_rh`(2024) − ln `ntl_pw_rh`(2013) for the units above 0 in both years. How many units, and the
median?

```python
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
```

*Answer:* 328 units, median +0.607. Why 2013 and not 2012? (2012 is a nine-month year.)

## E4. The seam, by fifth

Compute the median change of ln `ntl_pw_rh` from 2011 to 2013 within each fifth of brightness.

```python
d = np.log(W[2013].where(W[2013] > 0)) - np.log(W[2011].where(W[2011] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5: +0.54, 0.00, +0.07, +0.06, +0.07.
Do the same with the original dataset [`viirs-like-original-pw`](../viirs-like-original-pw/EXERCISES.md#e4-the-seam-by-fifth) and compare: the link should remove the pattern by fifth.

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:* 2016→2017: +0.108 (fifth 1), 0.000 (fifth 5); 2015→2016: +0.124, +0.069.
This dataset corrects the step; is anything left?

## E6. The link and its interval

How many units are identified (`link_identified` = 1) in each fifth, and what is the median factor exp(1.96 ×
`link_sd`) that the era-1 interval spans on each side?

*Answer:* identified 23, 69, 68, 69, 68; median factor 72.77, 3.75, 1.77, 1.50, 1.39.
For a unit in the darkest fifth, what does the interval of its 2005 value say about its growth 2005–2020?

## E7. Light and electricity

Correlate ln `ntl_pw_rh` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's value is
0.658 (C5). Why within departments?

## E8. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `ntl_pw_rh`. Which
units are dark, and where are they?
