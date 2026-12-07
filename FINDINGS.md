# NTL4Bolivia 2.2: main findings

What the project found, in 31 findings: which dataset to use for which purpose, what the light shows,
the problems found in the data, the monthly datasets of version 2.1, the inequality inside the units of version 2.2, and the methods in brief. Every number below is computed from the published files
and re-derived by independent code (`pipelines/docs/verify_claims.py`); the 152 numbers are listed at the
end, with where each comes from. The same findings, structured, are in
[`pipelines/docs/results/findings.json`](pipelines/docs/results/findings.json).

Version 2.2, 2026-12-07. Licence CC BY 4.0. Cite the dataset you use ([README](README.md#license-and-citation)).

**How to read change.** Both light series join two satellite eras. Change is reported within an era only: VIIRS-like
1992–2011 and 2012–2024 (1992 and 2012 cover nine months, so 1993 and 2013 are the endpoints), DMSP-like 1992–2013 and
2014–2024. Log points: a change of +0.69 is a doubling, +0.10 about +10 %.

- [Which series for which purpose](#1-which-series-for-which-purpose)
- [What the light shows](#2-what-the-light-shows)
- [Problems found in the data](#3-problems-found-in-the-data)
- [The monthly datasets](#4-the-monthly-datasets)
- [Inequality inside the units](#5-inequality-inside-the-units)
- [Methods in brief](#6-methods-in-brief)

## 1. Which series for which purpose

The two headline statistics of the four datasets, the plain mean and the population-weighted (PW) mean, are eight evaluated series. All eight were scored on ten criteria written and frozen before the evaluation was run; the recommendation follows from fixed decision rules, one purpose at a time. The other statistics were not evaluated.

### E1. For levels, all eight series track the census about equally; the default is the plain mean of viirs-like-original

In a cross-section, all eight evaluated series rank the municipalities of a department in broadly the same order as the census and the SDSN atlas. For `viirs-like-original/ntl_mean` the mean within-department rank correlation with the benchmarks (electrification, an asset index, population density and the SDSN index IDS, in 2001, 2012 and 2024) is 0.65 (95 % CI 0.57 to 0.71); for `dmsp-like-original/ntl_mean` it is 0.68. None of the eight is significantly better than the others on this criterion (Holm-adjusted bootstrap intervals), so the frozen tie-breaker decides: the share of unit-years at zero or missing, 3.7 % in `viirs-like-original/ntl_mean` against 44.0 % in `dmsp-like-original/ntl_mean`. `viirs-like-original/ntl_mean` is therefore the recommended series for levels among all eight, and the website's default.

- *Caveat.* The correlations are within departments and rank-based: they say that brighter units tend to be the more electrified and better-off ones, not that light measures income.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/scorecard.md`](evaluation/scorecard.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

### E2. For growth within an era, the original plain means; but light growth tracks the census only weakly

Within each light series the four evaluated series are tied on growth within an era, and the tie-breakers pick `viirs-like-original/ntl_mean` and `dmsp-like-original/ntl_mean`. The evidence behind growth is much weaker than behind levels: the within-department correlation of a unit's change in light with its census change (C4) is 0.02 for `viirs-like-original/ntl_mean` (95 % CI −0.06 to 0.10) and 0.15 for `dmsp-like-original/ntl_mean` (0.05 to 0.24).

- *Caveat.* The census windows inside an era are 1992–2001 (both series) and 2001–2012 (DMSP-like only); for VIIRS-like the test covers the reconstructed era only.
- *Caveat.* A weak correlation with census change does not make light growth wrong: the census measures other things (electrification, population, assets) over long intervals.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/scorecard.md`](evaluation/scorecard.md).

### E3. For growth across the seam, no series is recommended

A series qualifies for change across the seam only if it passes the continuity test in every fifth of brightness (C1) and that test has the power to detect a seam of 0.5 log points (C2 power at least 0.80). In VIIRS-like, `viirs-like-original/ntl_mean` and `viirs-like-original/ntl_pw` fail C1; `viirs-like-reharmonized/ntl_pw` fails C1 in the darkest fifth; `viirs-like-reharmonized/ntl_mean` passes C1, but the test's power is 0.64. In DMSP-like all four pass C1, but with 30 ordinary windows and few lit units in the dark fifths the power is 0.10: the test cannot tell a seam from noise, so a pass means little.

- *Caveat.* If a change across the seam is needed anyway, use a reharmonized dataset and report its 95 % interval, and say that the common evaluation does not validate that use. This is the verdict of version 1.0, unchanged in 2.0.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/results/recommendation.json`](evaluation/results/recommendation.json), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

### E4. The reharmonization link passes its own tests

The four reharmonized series were also tested on placebo seams: years inside one era where the truth is known, treated as if they were a seam. There the link's median absolute error is 0.17 log points in `viirs-like-reharmonized/ntl_mean`, against 0.23 for carrying the base year's level forward (C8). The emulation-error part of its 95 % intervals, re-estimated leaving each task out, covers 95 % of the placebo truths (95 % in `dmsp-like-reharmonized/ntl_mean`), and at least 90 % in every fifth (C9). All four reharmonized series beat persistence and meet the coverage threshold.

- *Caveat.* Placebo seams are inside one era, where nothing changes satellite; they show how well the method predicts across a gap, not that it removes the real seam (that is C1).

Sources: [`evaluation/scorecard.md`](evaluation/scorecard.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

## 2. What the light shows

Levels in 2024 and growth within each satellite era, from the recommended series. Change is reported within an era only; the last finding of this section says why there is no 1992–2024 figure.

### L1. Light is concentrated in a few cities

In 2024 the brightest unit by mean radiance over its land is El Alto (La Paz), 32.2 nW/cm²/sr, followed by Colcapirhua (Cochabamba), Cochabamba (Cochabamba), Oruro (Oruro) and Santa Cruz de la Sierra (Santa Cruz). The median unit's mean is 0.031. The ten units with the most light (mean times land area) hold 58 % of the country's light. DMSP-like puts the same unit first, El Alto (La Paz), and its ten brightest hold 59 %.

- *Caveat.* A plain mean over land favours small urban units; a large rural unit with a bright town has a low mean.

Sources: [`datasets/viirs-like-original/DATA_GUIDE.md`](datasets/viirs-like-original/DATA_GUIDE.md).

### L2. Departments differ widely in light per unit of land

Aggregated over land (each unit weighted by its land pixels), Cochabamba is the brightest department in 2024 (0.336 nW/cm²/sr), then La Paz and Tarija; Pando is the dimmest (0.007). Weighted by where people live instead (`viirs-like-original/ntl_pw`), Oruro comes first: the light around its residents is the brightest.

- *Caveat.* Light near residents also comes from mines, industry and roads close to where people live (QUALITY, "Light without residents").

Sources: [`datasets/viirs-like-original/DATA_GUIDE.md`](datasets/viirs-like-original/DATA_GUIDE.md), [`datasets/viirs-like-original/DATA_GUIDE.md`](datasets/viirs-like-original/DATA_GUIDE.md).

### L3. VIIRS-like, 2013–2024: light grew most in the dimmest units

Over the VIIRS era, from 2013 to 2024, the country's light (the land-weighted mean of `viirs-like-original/ntl_mean`) rose by +0.55 log points. The median unit rose by +1.12 (329 units lit in both years): +1.71 in the dimmest fifth and +0.68 in the brightest. By department, light grew most in Beni (+1.09) and least in Pando (+0.21).

- *Caveat.* Part of the growth of dim units is the January 2017 step of the source (finding P3); a window that ends before 2017 or a dummy for 2017–2024 separates it.
- *Caveat.* 2012 covers April–December only, so 2013 is the first full year of the era.

Sources: [`datasets/viirs-like-original/DATA_GUIDE.md`](datasets/viirs-like-original/DATA_GUIDE.md), [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md).

### L4. DMSP-like, 2014–2024: national growth of a similar size

In the DMSP-like VIIRS-derived era, from 2014 to 2024, the country's light rose by +0.52 log points and the median lit unit by +1.07 (203 units lit in both years). Light grew most in Beni and least in Cochabamba.

- *Caveat.* DMSP-like leaves dim places at zero; growth rates use only units lit at both ends, so they describe the lit part of the country.

Sources: [`datasets/dmsp-like-original/DATA_GUIDE.md`](datasets/dmsp-like-original/DATA_GUIDE.md).

### L5. In the first era the two series disagree on how fast light grew

Over the same years, 1993 to 2011, the country's light rose by +0.54 log points in `viirs-like-original/ntl_mean` and by +1.16 in `dmsp-like-original/ntl_mean`. Over its whole first era, 1992–2013, DMSP-like rises by +1.69, and the median of its 94 units lit at both ends by +2.21.

- *Caveat.* VIIRS-like 1992–2011 is reconstructed by a model from DMSP and land cover (QUALITY, "The reconstructed era is partly a model"); DMSP-OLS itself drifts between satellites. Neither is a direct measurement on the VIIRS scale, and the evaluation cannot say which growth rate is closer to the truth.

Sources: [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md), [`datasets/dmsp-like-original/QUALITY.md`](datasets/dmsp-like-original/QUALITY.md).

### L6. There is no 1992–2024 growth figure, on purpose

Both series join two satellite eras: VIIRS-like at 2011/2013 and DMSP-like at 2013/2014. A change that spans the seam mixes growth with the change of satellite, and the seam is not the same at all brightness levels (findings P1 and P2). The project therefore reports growth within an era only. The reharmonized datasets estimate such a change with a 95 % interval, but no evaluated series passes the evaluation for that use (finding E3).

- *Caveat.* A unit fixed effect does not remove a seam that depends on brightness.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md).

### L7. Brighter units are the more electrified ones

Within departments, the rank correlation of `viirs-like-original/ntl_mean` with the census electrification rate is 0.64 in 2012 (327 units), with the census asset index 0.64, and with the SDSN index of sustainable development (IDS) 0.51. In 2024 the correlation with electrification is 0.56.

- *Caveat.* These are rank correlations within departments, computed on the units with census data; they do not say how much light one more electrified household adds.

Sources: [`evaluation/results/viirs-like-original/ntl_mean.json`](evaluation/results/viirs-like-original/ntl_mean.json), [`datasets/_shared/README.md`](datasets/_shared/README.md).

### L8. Four in five people in Bolivia live under light, and the share keeps rising

Weighting each pixel by the people living in it (WorldPop 2024), 81.3 % of Bolivia's people lived in 2024 in a pixel that VIIRS-like records above 0.4 nW/cm²/sr (`pop_share_lit` of `viirs-like-original`), against 74.2 % in 2013. The median municipality's share is lower, 52.6 % in 2024: the national share counts each municipality by its people. By department the share is highest in Santa Cruz (88.9 %) and lowest in Pando (60.3 %). DMSP-like, which counts any pixel above 0 DN as lit, gives 71.5 % in 2014 and 77.6 % in 2024.

- *Caveat.* The people are WorldPop's 2024 population in every year, so the share rises only where the pixels people live in became lit, never with migration. The threshold is fixed, and the January 2017 step lifts dim pixels over it: the national share moves from 76.0 % in 2016 to 78.2 % in 2017 (finding P3).
- *Caveat.* Not evaluated: only the plain mean and the PW mean were judged against the census. A lit pixel is not a connected household.

Sources: [`datasets/viirs-like-original/DATA_GUIDE.md`](datasets/viirs-like-original/DATA_GUIDE.md), [`datasets/viirs-like-original/data/aggregates.csv`](datasets/viirs-like-original/data/aggregates.csv).

## 3. Problems found in the data

What the checks and the evaluation found in the source series and in the datasets, and what to do about it.

### P1. The VIIRS-like seam lifts the darkest units

From 2011 to 2013, where VIIRS-like switches from reconstructed to observed light, the median log light of the darkest fifth changes by +1.36 log points in `viirs-like-original/ntl_mean`. Set against the ordinary two-year changes of that fifth inside one era, the seam is 12.8 times their median absolute deviation away from their median. The brightest fifth changes by +0.09. The country's light changes by an ordinary +0.18: the seam is invisible in national totals and large in dark municipalities.

- *Caveat.* The source series was validated globally and in ten countries, not in Bolivia; the break is specific to dim places, which are a large share of Bolivia's municipalities.

Sources: [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md), [`evaluation/results/viirs-like-original/ntl_mean.json`](evaluation/results/viirs-like-original/ntl_mean.json).

### P2. The DMSP-like seam is uneven too, but the test has little power

From 2013 to 2014, where DMSP-like switches from DMSP to values derived from VIIRS, the median log light of the second-dimmest fifth changes by +0.83 log points in `dmsp-like-original/ntl_mean` and that of the brightest fifth by −0.10, while the country's light changes by +0.002. The continuity test passes, but its power to detect a seam of 0.5 log points is 0.10.

- *Caveat.* Many dim units are zero in DMSP years (finding P4), so the fifths have few lit units and the test is weak.

Sources: [`datasets/dmsp-like-original/QUALITY.md`](datasets/dmsp-like-original/QUALITY.md), [`evaluation/results/dmsp-like-original/ntl_mean.json`](evaluation/results/dmsp-like-original/ntl_mean.json).

### P3. A step in January 2017

The VIIRS input of both series changed in January 2017. In `viirs-like-original/ntl_mean` the median unit of the darkest fifth rises by +0.56 log points from 2016 to 2017, against −0.05 the year before and 0.00 the year after; the brightest fifth rises by +0.09.

- *Caveat.* The original datasets do not correct it: use a dummy for 2017–2024 or windows that do not cross 2017. The reharmonized datasets correct it (a per-pixel offset in VIIRS-like, a unit factor of each link family, `adj_2017_mean` and `adj_2017_pw`, in DMSP-like).

Sources: [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md).

### P4. DMSP-like leaves many units dark

44 % of the unit-years of `dmsp-like-original/ntl_mean` are zero or missing, against 3.7 % in `viirs-like-original/ntl_mean`. In 1992, 249 of the 343 units are dark in DMSP-like; in 2013, 140; in 2024, 58. In VIIRS-like 4 units are dark in 2024.

- *Caveat.* A log drops the zeros, so a log growth rate uses a selected sample; adding a constant before the log makes the result depend on the constant.

Sources: [`datasets/dmsp-like-original/QUALITY.md`](datasets/dmsp-like-original/QUALITY.md), [`evaluation/scorecard.md`](evaluation/scorecard.md).

### P5. Two VIIRS-like years cover nine months

1992 and 2012 average April–December only, because the monthly series starts in April 1992 and the VIIRS months in April 2012. The country's light in `viirs-like-original/ntl_mean` rises by +0.40 log points from 1992 to 1993.

- *Caveat.* Use 1993 and 2013 as endpoints, or the `partial_year` flag.

Sources: [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md).

### P6. Water and salt flats are masked

The plain means average over land: permanent water of each year (JRC) and the salt flats are left out, so a salar does not dilute a unit's light. Where lakes and reservoirs change, the averaged area changes: 17 units of `viirs-like-original/ntl_mean` carry `flag_mask_change` in at least one year.

- *Caveat.* The JRC water series ends in 2021; the 2021 mask is carried to 2022–2024.

Sources: [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md), [`datasets/viirs-like-original/METHODS.md`](datasets/viirs-like-original/METHODS.md).

### P7. A residual seam in the PW mean of viirs-like-reharmonized

After reharmonization, the darkest fifth of `viirs-like-reharmonized/ntl_pw` still steps by +0.54 log points across the seam, and the series fails C1. In `viirs-like-reharmonized/ntl_mean` the same fifth changes by +0.20.

- *Caveat.* A known limitation of version 1.0, kept in 2.0 with the 1.0 links (QUALITY L01 of viirs-like-reharmonized). The people statistics of that dataset share the PW link, and with it this seam.

Sources: [`datasets/viirs-like-reharmonized/QUALITY.md`](datasets/viirs-like-reharmonized/QUALITY.md), [`evaluation/results/viirs-like-reharmonized/ntl_pw.json`](evaluation/results/viirs-like-reharmonized/ntl_pw.json).

### P8. At the VIIRS-like seam the brightest pixel jumps, even after reharmonization

A descriptive check, outside the frozen evaluation, sets each menu statistic's median change across the seam against the 25 ordinary two-year windows inside the eras. From 2011 to 2013 the median unit's brightest pixel (`ntl_max`) rises by +0.66 log points in `viirs-like-original` and by +0.79 in `viirs-like-reharmonized`, more than in any ordinary window (z = 12.8 after reharmonization); so does the SD of the land pixels. The plain mean of the same units changes by an ordinary +0.10. The PW link does bring the people statistics within the ordinary range: the median change of the PW mean falls from +0.69 to +0.07.

- *Caveat.* Each link was fitted on its family's headline, so it makes that headline continuous, not every statistic it multiplies. The reconstructed era of VIIRS-like is a model's output, which need not reproduce the extremes of a unit's pixels as VIIRS records them. Do not read a change of `ntl_max` or `ntl_sd` across the seam as growth.

Sources: [`datasets/viirs-like-reharmonized/DATA_GUIDE.md`](datasets/viirs-like-reharmonized/DATA_GUIDE.md), [`pipelines/reharmonize/results/seam_stats.json`](pipelines/reharmonize/results/seam_stats.json).

## 4. The monthly datasets

Two datasets added in version 2.1 give the same statistics of the VIIRS-like series month by month, April 1992 – December 2024. Their seam was judged by a check frozen before it ran; their census and atlas fit was not judged, because those criteria are annual.

### N1. The monthly series breaks at its seam, so a reharmonized monthly dataset was built

Amendment 2 of the frozen criteria tests the monthly seam, March to April 2012, with 12-month changes between the same calendar months, by fifth of brightness. In the darkest fifth the block of changes that straddle the seam lies at z = 13.5 from the ordinary blocks for `viirs-like-monthly-original/ntl_mean` and z = 66.0 for `viirs-like-monthly-original/ntl_pw`; in log points the seam adds +0.93 and +5.03 to that fifth's 12-month change. The test could see a seam of 0.5 log points (power 1.00 and 1.00). Both statistics fail, so the owner's rule required `viirs-like-monthly-reharmonized`.

- *Caveat.* Each fifth and the gradient are tested at 5 %, as criterion C1 does; a seamless series would fail somewhere about 20 % of the time. The darkest fifth's z is far beyond that.

Sources: [`evaluation/MONTHLY.md`](evaluation/MONTHLY.md), [`evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json`](evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json), [`pipelines/reharmonize/results/seam_stats_monthly.json`](pipelines/reharmonize/results/seam_stats_monthly.json).

### N2. The reharmonized monthly dataset removes most of the darkest units' seam, but not all of the seam

Linked unit by unit on the yearly means of the months, `viirs-like-monthly-reharmonized` brings the darkest fifth's seam to −0.13 log points for the plain mean and +0.33 for the PW mean. In the second to fourth fifths a seam of the other sign remains: −0.44, −0.26 and −0.29 for the PW mean, where the original had +1.00, +0.31 and +0.11. Part of it is in the source: its first VIIRS months, April to December 2012, sit low in every fifth (the 12-month changes from them exceed the ordinary ones by +0.18 log points in the plain mean's darkest fifth and +0.12 in its brightest).

- *Caveat.* The owner published the dataset with this residual documented and a flag for the first VIIRS months (`flag_viirs_2012`), rather than tune the links to the test. For growth over years, the annual reharmonized dataset was evaluated and is the better choice.

Sources: [`datasets/viirs-like-monthly-reharmonized/QUALITY.md`](datasets/viirs-like-monthly-reharmonized/QUALITY.md), [`pipelines/reharmonize/results/seam_stats_monthly.json`](pipelines/reharmonize/results/seam_stats_monthly.json).

### N3. Light has a seasonal cycle, and part of it is clouds and fires

In the VIIRS era (2013–2024) Bolivia's plain mean is lowest in January–March and highest in August: 0.88 times the average month in January and 1.10 in August. The wet months are also when VIIRS often saw no clear night, and the source then records 0: of the 1,353 unit-months with more than 10 % of their usual light unobserved, 332 are in January and 1 in July. Fires, which the source does not screen, are a dry-season matter: of 3,968 unit-months with more than 10 % of their light in fire pixels, 985 are in September.

- *Caveat.* The reconstructed era has a different cycle, lowest in March (0.93) and highest in October (1.08): its seasons come from DMSP-OLS months through a model. Compare a month with the same month of another year.

Sources: [`datasets/viirs-like-monthly-original/DATA_GUIDE.md`](datasets/viirs-like-monthly-original/DATA_GUIDE.md), [`datasets/viirs-like-monthly-original/QUALITY.md`](datasets/viirs-like-monthly-original/QUALITY.md).

### N4. The April 2020 lockdown is hard to see in Bolivia's national night lights

Bolivia's national quarantine began in March 2020. From April 2019 to April 2020 the country's plain mean changes by +0.039 log points and its PW mean by 0.000: no fall in the first, a flat year in the second. From February to April 2020 the plain mean rises by +0.13, about its usual seasonal rise (in the VIIRS era April averages 0.99 and February 0.89 times the average month), and the PW mean by +0.19.

- *Caveat.* A national mean is dominated by street and building lights that a lockdown need not switch off; the series of single municipalities, and of other shocks, are in the monthly datasets and the website's Monthly view.

Sources: [`datasets/viirs-like-monthly-original/EXERCISES.md`](datasets/viirs-like-monthly-original/EXERCISES.md).

## 5. Inequality inside the units

Version 2.2 adds statistics of how unequal the light is inside each unit, in three views: the land, the people, and the light per person (INEQUALITY.md). They describe light, not income, and were not evaluated.

### I1. Bolivia's light among people is unequal mostly between municipalities; its light per person mostly within them

The Theil T index splits a country's inequality exactly into a part within its units and a part between them. In 2024, of Bolivia's Theil T of the light people live under (0.61 in `viirs-like-original`), 0.45 is between municipalities and 0.17 within them: where people live, it is mostly which municipality they live in. Of the light per person (0.67), 0.48 is within municipalities: inside each one, a few bright, sparsely populated pixels hold much of the light.

- *Caveat.* Inequality inside a pixel is invisible (15″, about 460 m), so the part within units is a lower bound; the people are WorldPop's 2024 estimate in every year.

Sources: [`datasets/viirs-like-original/INEQUALITY.md`](datasets/viirs-like-original/INEQUALITY.md), [`datasets/viirs-like-original/data/aggregates.csv`](datasets/viirs-like-original/data/aggregates.csv).

### I2. Where many people live in the dark, inequality of light among people mostly measures who has light

Across the 343 units in 2024, the Gini of the light people live under (`ntl_pw_gini`) has a rank correlation of −0.92 with the share of people in lit pixels (`pop_share_lit`, `viirs-like-original`): a unit is unequal mainly because part of its people live in dark pixels. Among the people in lit pixels only (`ntl_pw_gini_lit`) the correlation is +0.20. Read the full indices with `pop_share_lit`, or use the `_lit` ones for inequality where there is light.

- *Caveat.* A pixel is lit when its light exceeds the series' threshold; a dimly lit home can fall below it.

Sources: [`datasets/viirs-like-original/INEQUALITY.md`](datasets/viirs-like-original/INEQUALITY.md), [`datasets/viirs-like-original/QUALITY.md`](datasets/viirs-like-original/QUALITY.md).

### I3. Within each era, light among people became more equal inside the median municipality

The median unit's `ntl_pw_gini` in `viirs-like-original` fell from 0.83 in 1993 to 0.79 in 2011, and from 0.76 in 2013 to 0.69 in 2024, as light reached more of each unit's people. The two eras are not compared: a change of sensor changes how light is spread among pixels, which no link undoes.

- *Caveat.* Mostly the electrification margin of I2: among the lit only (`ntl_pw_gini_lit`) the median went the other way in era 2, from 0.32 to 0.36.

Sources: [`datasets/viirs-like-original/INEQUALITY.md`](datasets/viirs-like-original/INEQUALITY.md), [`datasets/viirs-like-original/notebooks/inequality.ipynb`](datasets/viirs-like-original/notebooks/inequality.ipynb).

## 6. Methods in brief

How the four datasets and their statistics differ, and how they were built and evaluated.

### M1. Four datasets: two series, original or reharmonized, each with many zonal statistics

Each dataset gives many zonal statistics per unit and year for Bolivia's 343 municipalities and indigenous territories, 1992–2024 (11,319 unit-years), and the same statistics for the 9 departments and the country. The series is VIIRS-like (Cheng et al. 2026, 15″ pixels, nW/cm²/sr) or DMSP-like (Chiovelli et al. 2026, 30″ pixels, digital numbers 0–63 and above). A pixel belongs to the unit that contains its centre. Two statistics of each dataset, the plain mean and the PW mean, are the eight datasets of version 1.0 and the eight series of the evaluation.

Sources: [`datasets/viirs-like-original/METHODS.md`](datasets/viirs-like-original/METHODS.md), [`datasets/_shared/README.md`](datasets/_shared/README.md).

### M2. Two families of statistics: of the land, and of the people

The area statistics describe the unit's land pixels, a dark pixel counting as zero: the plain mean measures how lit the territory is; the total, the percentiles, the brightest pixel and the spread describe the same pixels in other ways. The people statistics weight each pixel by the WorldPop 2024 population inside it, the same weight in every year: the population-weighted mean measures the light around where people live. In 2024 the country's plain mean is 0.086 nW/cm²/sr and its population-weighted mean 28.2: most land is dark, most people live under light.

- *Caveat.* Because the weight is fixed at 2024, the population-weighted mean moves only with light, never with migration.

Sources: [`datasets/viirs-like-original/METHODS.md`](datasets/viirs-like-original/METHODS.md), [`datasets/viirs-like-original/METHODS.md`](datasets/viirs-like-original/METHODS.md).

### M3. Original or reharmonized

An original dataset aggregates the source as it is, with its two eras. A reharmonized dataset rescales era 1, unit by unit, by a link estimated where the eras meet, and gives the era-1 values of its two headlines a 95 % interval. Each unit has two links, one fitted on the plain mean (for every area statistic) and one on the PW mean (for every people statistic); counts and shares, which a factor cannot rescale, stay in the original datasets. The link is measured from the unit's own data for 309 of the 343 units in `viirs-like-reharmonized/ntl_mean` and 188 in `dmsp-like-reharmonized/ntl_mean`; the others get a prior predicted from similar units. The median 95 % interval spans a factor of 3.4 either way in the darkest fifth of `viirs-like-reharmonized/ntl_mean` and 1.29 in the brightest.

- *Caveat.* For an aggregate across units, add `link_common_sd_<family>` in full: the shared part of the link error does not average out.

Sources: [`datasets/viirs-like-reharmonized/METHODS.md`](datasets/viirs-like-reharmonized/METHODS.md), [`datasets/dmsp-like-reharmonized/METHODS.md`](datasets/dmsp-like-reharmonized/METHODS.md).

### M4. Common fifths of brightness and a frozen evaluation

All four datasets share one grouping of units into fifths of brightness (quintiles of `viirs-like-original/ntl_pw`, 2009–2011), used for the seam tests, the link's error scales and the evaluation. The evaluation's ten criteria, decision rules and random seed were written and frozen before it ran; `evaluation/run.py` refuses to run if they differ from their checksums in `evaluation/criteria.lock`.

Sources: [`datasets/_shared/README.md`](datasets/_shared/README.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

## The numbers

Each number printed above, the finding that states it, and where it comes from: **computed** from a dataset's files
by the key shown (grammar in `pipelines/docs/facts.py`), or **quoted** from a results file at the path shown. Run
`cd pipelines && uv run python docs/verify_claims.py findings` to re-derive them all.

| # | finding | kind | dataset | key or path | as printed |
|---|---|---|---|---|---|
| 1 | E1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/mean_rho` | 0.65 |
| 2 | E1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/mean_ci/0` | 0.57 |
| 3 | E1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/mean_ci/1` | 0.71 |
| 4 | E1 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C5/mean_rho` | 0.68 |
| 5 | E1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C7/overall` | 3.7 % |
| 6 | E1 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C7/overall` | 44.0 % |
| 7 | E2 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C4/mean_rho` | 0.02 |
| 8 | E2 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C4/mean_ci/0` | −0.06 |
| 9 | E2 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C4/mean_ci/1` | 0.10 |
| 10 | E2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C4/mean_rho` | 0.15 |
| 11 | E2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C4/mean_ci/0` | 0.05 |
| 12 | E2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C4/mean_ci/1` | 0.24 |
| 13 | E3 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | `C2/power/0.5` | 0.64 |
| 14 | E3 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C1/ordinary_windows` | 30 |
| 15 | E3 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C2/power/0.5` | 0.10 |
| 16 | E4 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | `C8/median_abs_error` | 0.17 |
| 17 | E4 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | `C8/median_abs_error_persistence` | 0.23 |
| 18 | E4 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | `C9/overall` | 95 % |
| 19 | E4 | quoted | `evaluation/results/dmsp-like-reharmonized/ntl_mean.json` | `C9/overall` | 95 % |
| 20 | L1 | computed | `viirs-like-original` | `rank_unit:2024:1` | El Alto (La Paz) |
| 21 | L1 | computed | `viirs-like-original` | `rank_value:2024:1` | 32.2 |
| 22 | L1 | computed | `viirs-like-original` | `rank_unit:2024:2` | Colcapirhua (Cochabamba) |
| 23 | L1 | computed | `viirs-like-original` | `rank_unit:2024:3` | Cochabamba (Cochabamba) |
| 24 | L1 | computed | `viirs-like-original` | `rank_unit:2024:4` | Oruro (Oruro) |
| 25 | L1 | computed | `viirs-like-original` | `rank_unit:2024:5` | Santa Cruz de la Sierra (Santa Cruz) |
| 26 | L1 | computed | `viirs-like-original` | `median:2024` | 0.031 |
| 27 | L1 | computed | `viirs-like-original` | `top_share:2024:10` | 58 % |
| 28 | L1 | computed | `dmsp-like-original` | `rank_unit:2024:1` | El Alto (La Paz) |
| 29 | L1 | computed | `dmsp-like-original` | `top_share:2024:10` | 59 % |
| 30 | L2 | computed | `viirs-like-original` | `dept_rank:2024:1` | Cochabamba |
| 31 | L2 | computed | `viirs-like-original` | `dept_value:2024:1` | 0.336 |
| 32 | L2 | computed | `viirs-like-original` | `dept_rank:2024:2` | La Paz |
| 33 | L2 | computed | `viirs-like-original` | `dept_rank:2024:3` | Tarija |
| 34 | L2 | computed | `viirs-like-original` | `dept_rank:2024:-1` | Pando |
| 35 | L2 | computed | `viirs-like-original` | `dept_value:2024:-1` | 0.007 |
| 36 | L2 | computed | `viirs-like-original` | `dept_rank:2024:1` | Oruro |
| 37 | L3 | computed | `viirs-like-original` | `national_dlog:2013:2024` | +0.55 |
| 38 | L3 | computed | `viirs-like-original` | `dlog_median:2013:2024` | +1.12 |
| 39 | L3 | computed | `viirs-like-original` | `dlog_n:2013:2024` | 329 |
| 40 | L3 | computed | `viirs-like-original` | `dlog_median:2013:2024:1` | +1.71 |
| 41 | L3 | computed | `viirs-like-original` | `dlog_median:2013:2024:5` | +0.68 |
| 42 | L3 | computed | `viirs-like-original` | `dept_dlog_rank:2013:2024:1` | Beni |
| 43 | L3 | computed | `viirs-like-original` | `dept_dlog_value:2013:2024:1` | +1.09 |
| 44 | L3 | computed | `viirs-like-original` | `dept_dlog_rank:2013:2024:-1` | Pando |
| 45 | L3 | computed | `viirs-like-original` | `dept_dlog_value:2013:2024:-1` | +0.21 |
| 46 | L4 | computed | `dmsp-like-original` | `national_dlog:2014:2024` | +0.52 |
| 47 | L4 | computed | `dmsp-like-original` | `dlog_median:2014:2024` | +1.07 |
| 48 | L4 | computed | `dmsp-like-original` | `dlog_n:2014:2024` | 203 |
| 49 | L4 | computed | `dmsp-like-original` | `dept_dlog_rank:2014:2024:1` | Beni |
| 50 | L4 | computed | `dmsp-like-original` | `dept_dlog_rank:2014:2024:-1` | Cochabamba |
| 51 | L5 | computed | `viirs-like-original` | `national_dlog:1993:2011` | +0.54 |
| 52 | L5 | computed | `dmsp-like-original` | `national_dlog:1993:2011` | +1.16 |
| 53 | L5 | computed | `dmsp-like-original` | `national_dlog:1992:2013` | +1.69 |
| 54 | L5 | computed | `dmsp-like-original` | `dlog_n:1992:2013` | 94 |
| 55 | L5 | computed | `dmsp-like-original` | `dlog_median:1992:2013` | +2.21 |
| 56 | L7 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/rho/elec_rate 2012/rho` | 0.64 |
| 57 | L7 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/rho/elec_rate 2012/n` | 327 |
| 58 | L7 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/rho/asset_index 2012/rho` | 0.64 |
| 59 | L7 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/rho/ids 2012/rho` | 0.51 |
| 60 | L7 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C5/rho/elec_rate 2024/rho` | 0.56 |
| 61 | L8 | computed | `viirs-like-original` | `national:2024` | 81.3 % |
| 62 | L8 | computed | `viirs-like-original` | `national:2013` | 74.2 % |
| 63 | L8 | computed | `viirs-like-original` | `median:2024` | 52.6 % |
| 64 | L8 | computed | `viirs-like-original` | `dept_rank:2024:1` | Santa Cruz |
| 65 | L8 | computed | `viirs-like-original` | `dept_value:2024:1` | 88.9 % |
| 66 | L8 | computed | `viirs-like-original` | `dept_rank:2024:-1` | Pando |
| 67 | L8 | computed | `viirs-like-original` | `dept_value:2024:-1` | 60.3 % |
| 68 | L8 | computed | `dmsp-like-original` | `national:2014` | 71.5 % |
| 69 | L8 | computed | `dmsp-like-original` | `national:2024` | 77.6 % |
| 70 | L8 | computed | `viirs-like-original` | `national:2016` | 76.0 % |
| 71 | L8 | computed | `viirs-like-original` | `national:2017` | 78.2 % |
| 72 | P1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C1/by_fifth/1/seam_median_change` | +1.36 |
| 73 | P1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C1/by_fifth/1/z` | 12.8 |
| 74 | P1 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C1/by_fifth/5/seam_median_change` | +0.09 |
| 75 | P1 | computed | `viirs-like-original` | `national_dlog:2011:2013` | +0.18 |
| 76 | P2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C1/by_fifth/2/seam_median_change` | +0.83 |
| 77 | P2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C1/by_fifth/5/seam_median_change` | −0.10 |
| 78 | P2 | computed | `dmsp-like-original` | `national_dlog:2013:2014` | +0.002 |
| 79 | P2 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C2/power/0.5` | 0.10 |
| 80 | P3 | computed | `viirs-like-original` | `dlog_median:2016:2017:1` | +0.56 |
| 81 | P3 | computed | `viirs-like-original` | `dlog_median:2015:2016:1` | −0.05 |
| 82 | P3 | computed | `viirs-like-original` | `dlog_median:2017:2018:1` | 0.00 |
| 83 | P3 | computed | `viirs-like-original` | `dlog_median:2016:2017:5` | +0.09 |
| 84 | P4 | quoted | `evaluation/results/dmsp-like-original/ntl_mean.json` | `C7/overall` | 44 % |
| 85 | P4 | quoted | `evaluation/results/viirs-like-original/ntl_mean.json` | `C7/overall` | 3.7 % |
| 86 | P4 | computed | `dmsp-like-original` | `zero_units:1992` | 249 |
| 87 | P4 | computed | `dmsp-like-original` | `zero_units:2013` | 140 |
| 88 | P4 | computed | `dmsp-like-original` | `zero_units:2024` | 58 |
| 89 | P4 | computed | `viirs-like-original` | `zero_units:2024` | 4 |
| 90 | P5 | computed | `viirs-like-original` | `national_dlog:1992:1993` | +0.40 |
| 91 | P6 | computed | `viirs-like-original` | `mask_flag_units` | 17 |
| 92 | P7 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_pw.json` | `C1/by_fifth/1/seam_median_change` | +0.54 |
| 93 | P7 | quoted | `evaluation/results/viirs-like-reharmonized/ntl_mean.json` | `C1/by_fifth/1/seam_median_change` | +0.20 |
| 94 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/ordinary_windows` | 25 |
| 95 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_max/original/seam_median_change` | +0.66 |
| 96 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_max/reharmonized/seam_median_change` | +0.79 |
| 97 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_max/reharmonized/z` | 12.8 |
| 98 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_mean/reharmonized/seam_median_change` | +0.10 |
| 99 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_pw/original/seam_median_change` | +0.69 |
| 100 | P8 | quoted | `pipelines/reharmonize/results/seam_stats.json` | `results/viirs-like/by_statistic/ntl_pw/reharmonized/seam_median_change` | +0.07 |
| 101 | N1 | quoted | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | `M1/by_fifth/1/z` | 13.5 |
| 102 | N1 | quoted | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | `M1/by_fifth/1/z` | 66.0 |
| 103 | N1 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/excess/seam/1` | +0.93 |
| 104 | N1 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/1` | +5.03 |
| 105 | N1 | quoted | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | `M2/power/0.5` | 1.00 |
| 106 | N1 | quoted | `evaluation/results/monthly/viirs-like-monthly-original/ntl_pw.json` | `M2/power/0.5` | 1.00 |
| 107 | N1 | quoted | `evaluation/results/monthly/viirs-like-monthly-original/ntl_mean.json` | `M2/false_alarm` | 20 % |
| 108 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-reharmonized:ntl_mean_rh/sizes/excess/seam/1` | −0.13 |
| 109 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/1` | +0.33 |
| 110 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/2` | −0.44 |
| 111 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/3` | −0.26 |
| 112 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-reharmonized:ntl_pw_rh/sizes/excess/seam/4` | −0.29 |
| 113 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/2` | +1.00 |
| 114 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/3` | +0.31 |
| 115 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_pw/sizes/excess/seam/4` | +0.11 |
| 116 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/viirs_2012/1` | +0.18 |
| 117 | N2 | quoted | `pipelines/reharmonize/results/seam_stats_monthly.json` | `results/runs/viirs-like-monthly-original:ntl_mean/sizes/viirs_2012/5` | +0.12 |
| 118 | N3 | computed | `viirs-like-monthly-original` | `season:2:1` | 0.88 |
| 119 | N3 | computed | `viirs-like-monthly-original` | `season:2:8` | 1.10 |
| 120 | N3 | computed | `viirs-like-monthly-original` | `flag_count:flag_obs_gap` | 1,353 |
| 121 | N3 | computed | `viirs-like-monthly-original` | `flag_count:flag_obs_gap:1` | 332 |
| 122 | N3 | computed | `viirs-like-monthly-original` | `flag_count:flag_obs_gap:7` | 1 |
| 123 | N3 | computed | `viirs-like-monthly-original` | `flag_count:flag_fire` | 3,968 |
| 124 | N3 | computed | `viirs-like-monthly-original` | `flag_count:flag_fire:9` | 985 |
| 125 | N3 | computed | `viirs-like-monthly-original` | `season:1:3` | 0.93 |
| 126 | N3 | computed | `viirs-like-monthly-original` | `season:1:10` | 1.08 |
| 127 | N4 | computed | `viirs-like-monthly-original` | `national_dlog:2019-04:2020-04` | +0.039 |
| 128 | N4 | computed | `viirs-like-monthly-original` | `national_dlog:2019-04:2020-04` | 0.000 |
| 129 | N4 | computed | `viirs-like-monthly-original` | `national_dlog:2020-02:2020-04` | +0.13 |
| 130 | N4 | computed | `viirs-like-monthly-original` | `season:2:4` | 0.99 |
| 131 | N4 | computed | `viirs-like-monthly-original` | `season:2:2` | 0.89 |
| 132 | N4 | computed | `viirs-like-monthly-original` | `national_dlog:2020-02:2020-04` | +0.19 |
| 133 | I1 | computed | `viirs-like-original` | `agg:BO:2024` | 0.61 |
| 134 | I1 | computed | `viirs-like-original` | `agg:BO:2024` | 0.45 |
| 135 | I1 | computed | `viirs-like-original` | `agg:BO:2024` | 0.17 |
| 136 | I1 | computed | `viirs-like-original` | `agg:BO:2024` | 0.67 |
| 137 | I1 | computed | `viirs-like-original` | `agg:BO:2024` | 0.48 |
| 138 | I2 | computed | `viirs-like-original` | `rho:2024:pop_share_lit` | −0.92 |
| 139 | I2 | computed | `viirs-like-original` | `rho:2024:pop_share_lit` | +0.20 |
| 140 | I3 | computed | `viirs-like-original` | `median:1993` | 0.83 |
| 141 | I3 | computed | `viirs-like-original` | `median:2011` | 0.79 |
| 142 | I3 | computed | `viirs-like-original` | `median:2013` | 0.76 |
| 143 | I3 | computed | `viirs-like-original` | `median:2024` | 0.69 |
| 144 | I3 | computed | `viirs-like-original` | `median:2013` | 0.32 |
| 145 | I3 | computed | `viirs-like-original` | `median:2024` | 0.36 |
| 146 | M1 | computed | `viirs-like-original` | `rows` | 11,319 |
| 147 | M2 | computed | `viirs-like-original` | `national:2024` | 0.086 |
| 148 | M2 | computed | `viirs-like-original` | `national:2024` | 28.2 |
| 149 | M3 | computed | `viirs-like-reharmonized` | `identified` | 309 |
| 150 | M3 | computed | `dmsp-like-reharmonized` | `identified` | 188 |
| 151 | M3 | computed | `viirs-like-reharmonized` | `interval_factor_median:1` | 3.4 |
| 152 | M3 | computed | `viirs-like-reharmonized` | `interval_factor_median:5` | 1.29 |
