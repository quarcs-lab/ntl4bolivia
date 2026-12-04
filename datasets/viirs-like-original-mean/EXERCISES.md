# Exercises: VIIRS-like, original, plain mean (NTL4Bolivia 1.0)

`viirs-like-original-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · **EXERCISES** · [AUDIT](AUDIT.md)

Short exercises on this dataset, in Python (pandas); each gives the answer the shipped files produce, so you can check
your work. Start from the dataset's folder:

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
U = pd.read_csv('../_shared/units.csv', dtype={'geo_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_mean')
fifth = U.set_index('geo_id').fifth.reindex(W.index)
```

## E1. How much of the panel is dark?

Count the unit-years and the share whose `ntl_mean` is 0. Then count the units that are above 0 in every year.

*Answer:* 11,319 unit-years; 3.7 % are 0; 294 units are above 0 in every year.
Now compare the share of zeros in the two eras: 4.9 % in era 1, 2.0 % in era 2. What does the
difference tell you about growth rates computed in logs across the seam?

## E2. The brightest unit

Which unit has the largest `ntl_mean` in 2024, and what is the median over all units?

*Answer:* El Alto, 32.18 nW/cm²/sr; median 0.031.

## E3. Growth within an era

Compute ln `ntl_mean`(2024) − ln `ntl_mean`(2013) for the units above 0 in both years. How many units, and the
median?

```python
ok = (W[2013] > 0) & (W[2024] > 0)
g = np.log(W.loc[ok, 2024]) - np.log(W.loc[ok, 2013])
```

*Answer:* 329 units, median +1.122. Why 2013 and not 2012? (2012 is a nine-month year.)

## E4. The seam, by fifth

Compute the median change of ln `ntl_mean` from 2011 to 2013 within each fifth of brightness.

```python
d = np.log(W[2013].where(W[2013] > 0)) - np.log(W[2011].where(W[2011] > 0))
d.groupby(fifth).median()
```

*Answer:* fifths 1 to 5: +1.36, +0.44, +0.03, −0.12, +0.09.
A change of one year should be close to 0 in every fifth; is it? Repeat with the reharmonized [`viirs-like-reharmonized-mean`](../viirs-like-reharmonized-mean/EXERCISES.md#e4-the-seam-by-fifth).

## E5. The January 2017 step

Compare the median change from 2016 to 2017 with that from 2015 to 2016, in the darkest and the brightest fifth.

*Answer:* 2016→2017: +0.560 (fifth 1), +0.091 (fifth 5); 2015→2016: −0.053, +0.068.
What would a regression with year effects but no unit-specific 2017 term do with this?

## E6. The moving mask

How many unit-years have `flag_mask_change` = 1, in how many units?

*Answer:* 126 unit-years in 17 units. Look at one of them: does `ntl_mean` jump in the flagged years?

## E7. Light and electricity

Correlate ln `ntl_mean` in 2012 with the census share of households with electricity in 2012
(`../_shared/bolivia343_census_benchmarks.csv`), by ranks, within departments. The evaluation's value is
0.638 (C5). Why within departments?

## E8. A map

Merge 2024 with the boundaries (`../_shared/boundaries/bolivia343.geojson`, key `geo_id`) and map ln `ntl_mean`. Which
units are dark, and where are they?
