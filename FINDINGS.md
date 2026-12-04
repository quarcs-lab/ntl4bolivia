# NTL4Bolivia 1.0: main findings

What the project found, in 22 findings: which dataset to use for which purpose, what the light shows,
the problems found in the data, and the methods in brief. Every number below is computed from the published files
and re-derived by independent code (`pipelines/docs/verify_claims.py`); the 89 numbers are listed at the
end, with where each comes from. The same findings, structured, are in
[`pipelines/docs/results/findings.json`](pipelines/docs/results/findings.json).

Version 1.0, 2026-12-04. Licence CC BY 4.0. Cite the dataset you use ([README](README.md#license-and-citation)).

**How to read change.** Both light series join two satellite eras. Change is reported within an era only: VIIRS-like
1992–2011 and 2012–2024 (1992 and 2012 cover nine months, so 1993 and 2013 are the endpoints), DMSP-like 1992–2013 and
2014–2024. Log points: a change of +0.69 is a doubling, +0.10 about +10 %.

- [Which dataset for which purpose](#1-which-dataset-for-which-purpose)
- [What the light shows](#2-what-the-light-shows)
- [Problems found in the data](#3-problems-found-in-the-data)
- [Methods in brief](#4-methods-in-brief)

## 1. Which dataset for which purpose

All eight datasets were scored on ten criteria written and frozen before the evaluation was run. The recommendation follows from fixed decision rules, one purpose at a time.

### E1. For levels, all eight track the census about equally; the default is viirs-like-original-mean

In a cross-section, all eight datasets rank the municipalities of a department in broadly the same order as the census and the SDSN atlas. For `viirs-like-original-mean` the mean within-department rank correlation with the benchmarks (electrification, an asset index, population density and the SDSN index IDS, in 2001, 2012 and 2024) is 0.65 (95 % CI 0.57 to 0.71); for `dmsp-like-original-mean` it is 0.68. None of the eight is significantly better than the others on this criterion (Holm-adjusted bootstrap intervals), so the frozen tie-breaker decides: the share of unit-years at zero or missing, 3.7 % in `viirs-like-original-mean` against 44.0 % in `dmsp-like-original-mean`. `viirs-like-original-mean` is therefore the recommended dataset for levels among all eight, and the website's default.

- *Caveat.* The correlations are within departments and rank-based: they say that brighter units tend to be the more electrified and better-off ones, not that light measures income.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/scorecard.md`](evaluation/scorecard.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

### E2. For growth within an era, the original plain means; but light growth tracks the census only weakly

Within each series the four datasets are tied on growth within an era, and the tie-breakers pick `viirs-like-original-mean` and `dmsp-like-original-mean`. The evidence behind growth is much weaker than behind levels: the within-department correlation of a unit's change in light with its census change (C4) is 0.02 for `viirs-like-original-mean` (95 % CI −0.06 to 0.10) and 0.15 for `dmsp-like-original-mean` (0.05 to 0.24).

- *Caveat.* The census windows inside an era are 1992–2001 (both series) and 2001–2012 (DMSP-like only); for VIIRS-like the test covers the reconstructed era only.
- *Caveat.* A weak correlation with census change does not make light growth wrong: the census measures other things (electrification, population, assets) over long intervals.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/scorecard.md`](evaluation/scorecard.md).

### E3. For growth across the seam, no dataset is recommended in version 1.0

A dataset qualifies for change across the seam only if it passes the continuity test in every fifth of brightness (C1) and that test has the power to detect a seam of 0.5 log points (C2 power at least 0.80). In VIIRS-like, `viirs-like-original-mean` and `viirs-like-original-pw` fail C1; `viirs-like-reharmonized-pw` fails C1 in the darkest fifth; `viirs-like-reharmonized-mean` passes C1, but the test's power is 0.64. In DMSP-like all four pass C1, but with 30 ordinary windows and few lit units in the dark fifths the power is 0.10: the test cannot tell a seam from noise, so a pass means little.

- *Caveat.* If a change across the seam is needed anyway, use a reharmonized dataset and report its 95 % interval, and say that the common evaluation does not validate that use.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`evaluation/results/recommendation.json`](evaluation/results/recommendation.json), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

### E4. The reharmonization link passes its own tests

The four reharmonized datasets were also tested on placebo seams: years inside one era where the truth is known, treated as if they were a seam. There the link's median absolute error is 0.17 log points in `viirs-like-reharmonized-mean`, against 0.23 for carrying the base year's level forward (C8). The emulation-error part of its 95 % intervals, re-estimated leaving each task out, covers 95 % of the placebo truths (95 % in `dmsp-like-reharmonized-mean`), and at least 90 % in every fifth (C9). All four reharmonized datasets beat persistence and meet the coverage threshold.

- *Caveat.* Placebo seams are inside one era, where nothing changes satellite; they show how well the method predicts across a gap, not that it removes the real seam (that is C1).

Sources: [`evaluation/scorecard.md`](evaluation/scorecard.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

## 2. What the light shows

Levels in 2024 and growth within each satellite era, from the recommended datasets. Change is reported within an era only; the last finding of this section says why there is no 1992–2024 figure.

### L1. Light is concentrated in a few cities

In 2024 the brightest unit by mean radiance over its land is El Alto (La Paz), 32.2 nW/cm²/sr, followed by Colcapirhua (Cochabamba), Cochabamba (Cochabamba), Oruro (Oruro) and Santa Cruz de la Sierra (Santa Cruz). The median unit's mean is 0.031. The ten units with the most light (mean times land area) hold 58 % of the country's light. DMSP-like puts the same unit first, El Alto (La Paz), and its ten brightest hold 59 %.

- *Caveat.* A plain mean over land favours small urban units; a large rural unit with a bright town has a low mean.

Sources: [`datasets/viirs-like-original-mean/DATA_GUIDE.md`](datasets/viirs-like-original-mean/DATA_GUIDE.md).

### L2. Departments differ widely in light per unit of land

Aggregated over land (each unit weighted by its land pixels), Cochabamba is the brightest department in 2024 (0.336 nW/cm²/sr), then La Paz and Tarija; Pando is the dimmest (0.007). Weighted by where people live instead (`viirs-like-original-pw`), Oruro comes first: the light around its residents is the brightest.

- *Caveat.* Light near residents also comes from mines, industry and roads close to where people live (QUALITY, "Light without residents").

Sources: [`datasets/viirs-like-original-mean/DATA_GUIDE.md`](datasets/viirs-like-original-mean/DATA_GUIDE.md), [`datasets/viirs-like-original-pw/DATA_GUIDE.md`](datasets/viirs-like-original-pw/DATA_GUIDE.md).

### L3. VIIRS-like, 2013–2024: light grew most in the dimmest units

Over the VIIRS era, from 2013 to 2024, the country's light (the land-weighted mean of `viirs-like-original-mean`) rose by +0.55 log points. The median unit rose by +1.12 (329 units lit in both years): +1.71 in the dimmest fifth and +0.68 in the brightest. By department, light grew most in Beni (+1.09) and least in Pando (+0.21).

- *Caveat.* Part of the growth of dim units is the January 2017 step of the source (finding P3); a window that ends before 2017 or a dummy for 2017–2024 separates it.
- *Caveat.* 2012 covers April–December only, so 2013 is the first full year of the era.

Sources: [`datasets/viirs-like-original-mean/DATA_GUIDE.md`](datasets/viirs-like-original-mean/DATA_GUIDE.md), [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md).

### L4. DMSP-like, 2014–2024: national growth of a similar size

In the DMSP-like VIIRS-derived era, from 2014 to 2024, the country's light rose by +0.52 log points and the median lit unit by +1.07 (203 units lit in both years). Light grew most in Beni and least in Cochabamba.

- *Caveat.* DMSP-like leaves dim places at zero; growth rates use only units lit at both ends, so they describe the lit part of the country.

Sources: [`datasets/dmsp-like-original-mean/DATA_GUIDE.md`](datasets/dmsp-like-original-mean/DATA_GUIDE.md).

### L5. In the first era the two series disagree on how fast light grew

Over the same years, 1993 to 2011, the country's light rose by +0.54 log points in `viirs-like-original-mean` and by +1.16 in `dmsp-like-original-mean`. Over its whole first era, 1992–2013, DMSP-like rises by +1.69, and the median of its 94 units lit at both ends by +2.21.

- *Caveat.* VIIRS-like 1992–2011 is reconstructed by a model from DMSP and land cover (QUALITY L05); DMSP-OLS itself drifts between satellites. Neither is a direct measurement on the VIIRS scale, and the evaluation cannot say which growth rate is closer to the truth.

Sources: [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md), [`datasets/dmsp-like-original-mean/QUALITY.md`](datasets/dmsp-like-original-mean/QUALITY.md).

### L6. There is no 1992–2024 growth figure, on purpose

Both series join two satellite eras: VIIRS-like at 2011/2013 and DMSP-like at 2013/2014. A change that spans the seam mixes growth with the change of satellite, and the seam is not the same at all brightness levels (findings P1 and P2). The project therefore reports growth within an era only. The reharmonized datasets estimate such a change with a 95 % interval, but no dataset passes the evaluation for that use (finding E3).

- *Caveat.* A unit fixed effect does not remove a seam that depends on brightness.

Sources: [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md), [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md).

### L7. Brighter units are the more electrified ones

Within departments, the rank correlation of `viirs-like-original-mean` with the census electrification rate is 0.64 in 2012 (327 units), with the census asset index 0.64, and with the SDSN index of sustainable development (IDS) 0.51. In 2024 the correlation with electrification is 0.56.

- *Caveat.* These are rank correlations within departments, computed on the units with census data; they do not say how much light one more electrified household adds.

Sources: [`evaluation/results/viirs-like-original-mean.json`](evaluation/results/viirs-like-original-mean.json), [`datasets/_shared/README.md`](datasets/_shared/README.md).

## 3. Problems found in the data

What the checks and the evaluation found in the source series and in the datasets, and what to do about it.

### P1. The VIIRS-like seam lifts the darkest units

From 2011 to 2013, where VIIRS-like switches from reconstructed to observed light, the median log light of the darkest fifth changes by +1.36 log points in `viirs-like-original-mean`. Set against the ordinary two-year changes of that fifth inside one era, the seam is 12.8 times their median absolute deviation away from their median. The brightest fifth changes by +0.09. The country's light changes by an ordinary +0.18: the seam is invisible in national totals and large in dark municipalities.

- *Caveat.* The source series was validated globally and in ten countries, not in Bolivia; the break is specific to dim places, which are a large share of Bolivia's municipalities.

Sources: [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md), [`evaluation/results/viirs-like-original-mean.json`](evaluation/results/viirs-like-original-mean.json).

### P2. The DMSP-like seam is uneven too, but the test has little power

From 2013 to 2014, where DMSP-like switches from DMSP to values derived from VIIRS, the median log light of the second-dimmest fifth changes by +0.83 log points in `dmsp-like-original-mean` and that of the brightest fifth by −0.10, while the country's light changes by +0.002. The continuity test passes, but its power to detect a seam of 0.5 log points is 0.10.

- *Caveat.* Many dim units are zero in DMSP years (finding P4), so the fifths have few lit units and the test is weak.

Sources: [`datasets/dmsp-like-original-mean/QUALITY.md`](datasets/dmsp-like-original-mean/QUALITY.md), [`evaluation/results/dmsp-like-original-mean.json`](evaluation/results/dmsp-like-original-mean.json).

### P3. A step in January 2017

The VIIRS input of both series changed in January 2017. In `viirs-like-original-mean` the median unit of the darkest fifth rises by +0.56 log points from 2016 to 2017, against −0.05 the year before and 0.00 the year after; the brightest fifth rises by +0.09.

- *Caveat.* The original datasets do not correct it: use a dummy for 2017–2024 or windows that do not cross 2017. The reharmonized datasets correct it (a per-pixel offset in VIIRS-like, a unit factor `adj_2017` in DMSP-like).

Sources: [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md).

### P4. DMSP-like leaves many units dark

44 % of the unit-years of `dmsp-like-original-mean` are zero or missing, against 3.7 % in `viirs-like-original-mean`. In 1992, 249 of the 343 units are dark in DMSP-like; in 2013, 140; in 2024, 58. In VIIRS-like 4 units are dark in 2024.

- *Caveat.* A log drops the zeros, so a log growth rate uses a selected sample; adding a constant before the log makes the result depend on the constant.

Sources: [`datasets/dmsp-like-original-mean/QUALITY.md`](datasets/dmsp-like-original-mean/QUALITY.md), [`evaluation/scorecard.md`](evaluation/scorecard.md).

### P5. Two VIIRS-like years cover nine months

1992 and 2012 average April–December only, because the monthly series starts in April 1992 and the VIIRS months in April 2012. The country's light in `viirs-like-original-mean` rises by +0.40 log points from 1992 to 1993.

- *Caveat.* Use 1993 and 2013 as endpoints, or the `partial_year` flag.

Sources: [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md).

### P6. Water and salt flats are masked

The plain means average over land: permanent water of each year (JRC) and the salt flats are left out, so a salar does not dilute a unit's light. Where lakes and reservoirs change, the averaged area changes: 17 units of `viirs-like-original-mean` carry `flag_mask_change` in at least one year.

- *Caveat.* The JRC water series ends in 2021; the 2021 mask is carried to 2022–2024.

Sources: [`datasets/viirs-like-original-mean/QUALITY.md`](datasets/viirs-like-original-mean/QUALITY.md), [`datasets/viirs-like-original-mean/METHODS.md`](datasets/viirs-like-original-mean/METHODS.md).

### P7. A residual seam in viirs-like-reharmonized-pw

After reharmonization, the darkest fifth of `viirs-like-reharmonized-pw` still steps by +0.54 log points across the seam, and the dataset fails C1. In `viirs-like-reharmonized-mean` the same fifth changes by +0.20.

- *Caveat.* A known limitation of version 1.0 (QUALITY L01 of that dataset).

Sources: [`datasets/viirs-like-reharmonized-pw/QUALITY.md`](datasets/viirs-like-reharmonized-pw/QUALITY.md), [`evaluation/results/viirs-like-reharmonized-pw.json`](evaluation/results/viirs-like-reharmonized-pw.json).

## 4. Methods in brief

How the eight datasets differ, and how they were built and evaluated.

### M1. Eight datasets: two series, original or reharmonized, plain or population-weighted mean

Each dataset gives one value per unit and year for Bolivia's 343 municipalities and indigenous territories, 1992–2024 (11,319 unit-years). The series is VIIRS-like (Cheng et al. 2026, 15″ pixels, nW/cm²/sr) or DMSP-like (Chiovelli et al. 2026, 30″ pixels, digital numbers 0–63 and above). A pixel belongs to the unit that contains its centre.

Sources: [`datasets/viirs-like-original-mean/METHODS.md`](datasets/viirs-like-original-mean/METHODS.md), [`datasets/_shared/README.md`](datasets/_shared/README.md).

### M2. Plain mean or population-weighted mean

The plain mean averages light over the unit's land, a dark pixel counting as zero: it measures how lit the territory is. The population-weighted mean weights each pixel by the WorldPop 2024 population inside it, the same weight in every year: it measures the light around where people live. In 2024 the country's plain mean is 0.086 nW/cm²/sr and its population-weighted mean 28.2: most land is dark, most people live under light.

- *Caveat.* Because the weight is fixed at 2024, the population-weighted mean moves only with light, never with migration.

Sources: [`datasets/viirs-like-original-mean/METHODS.md`](datasets/viirs-like-original-mean/METHODS.md), [`datasets/viirs-like-original-pw/METHODS.md`](datasets/viirs-like-original-pw/METHODS.md).

### M3. Original or reharmonized

An original dataset aggregates the source as it is, with its two eras. A reharmonized dataset rescales era 1, unit by unit, by a link estimated where the eras meet, and gives each era-1 value a 95 % interval. The link is measured from the unit's own data for 309 of the 343 units in `viirs-like-reharmonized-mean` and 188 in `dmsp-like-reharmonized-mean`; the others get a prior predicted from similar units. The median 95 % interval spans a factor of 3.4 either way in the darkest fifth of `viirs-like-reharmonized-mean` and 1.29 in the brightest.

- *Caveat.* For an aggregate across units, add `link_common_sd` in full: the shared part of the link error does not average out.

Sources: [`datasets/viirs-like-reharmonized-mean/METHODS.md`](datasets/viirs-like-reharmonized-mean/METHODS.md), [`datasets/dmsp-like-reharmonized-mean/METHODS.md`](datasets/dmsp-like-reharmonized-mean/METHODS.md).

### M4. Common fifths of brightness and a frozen evaluation

All eight datasets share one grouping of units into fifths of brightness (quintiles of `viirs-like-original-pw`, 2009–2011), used for the seam tests, the link's error scales and the evaluation. The evaluation's ten criteria, decision rules and random seed were written and frozen before it ran; `evaluation/run.py` refuses to run if they differ from their checksums in `evaluation/criteria.lock`.

Sources: [`datasets/_shared/README.md`](datasets/_shared/README.md), [`evaluation/CRITERIA.md`](evaluation/CRITERIA.md).

## The numbers

Each number printed above, the finding that states it, and where it comes from: **computed** from a dataset's files
by the key shown (grammar in `pipelines/docs/facts.py`), or **quoted** from a results file at the path shown. Run
`cd pipelines && uv run python docs/verify_claims.py findings` to re-derive them all.

| # | finding | kind | dataset | key or path | as printed |
|---|---|---|---|---|---|
| 1 | E1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/mean_rho` | 0.65 |
| 2 | E1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/mean_ci/0` | 0.57 |
| 3 | E1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/mean_ci/1` | 0.71 |
| 4 | E1 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C5/mean_rho` | 0.68 |
| 5 | E1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C7/overall` | 3.7 % |
| 6 | E1 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C7/overall` | 44.0 % |
| 7 | E2 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C4/mean_rho` | 0.02 |
| 8 | E2 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C4/mean_ci/0` | −0.06 |
| 9 | E2 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C4/mean_ci/1` | 0.10 |
| 10 | E2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C4/mean_rho` | 0.15 |
| 11 | E2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C4/mean_ci/0` | 0.05 |
| 12 | E2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C4/mean_ci/1` | 0.24 |
| 13 | E3 | quoted | `evaluation/results/viirs-like-reharmonized-mean.json` | `C2/power/0.5` | 0.64 |
| 14 | E3 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C1/ordinary_windows` | 30 |
| 15 | E3 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C2/power/0.5` | 0.10 |
| 16 | E4 | quoted | `evaluation/results/viirs-like-reharmonized-mean.json` | `C8/median_abs_error` | 0.17 |
| 17 | E4 | quoted | `evaluation/results/viirs-like-reharmonized-mean.json` | `C8/median_abs_error_persistence` | 0.23 |
| 18 | E4 | quoted | `evaluation/results/viirs-like-reharmonized-mean.json` | `C9/overall` | 95 % |
| 19 | E4 | quoted | `evaluation/results/dmsp-like-reharmonized-mean.json` | `C9/overall` | 95 % |
| 20 | L1 | computed | `viirs-like-original-mean` | `rank_unit:2024:1` | El Alto (La Paz) |
| 21 | L1 | computed | `viirs-like-original-mean` | `rank_value:2024:1` | 32.2 |
| 22 | L1 | computed | `viirs-like-original-mean` | `rank_unit:2024:2` | Colcapirhua (Cochabamba) |
| 23 | L1 | computed | `viirs-like-original-mean` | `rank_unit:2024:3` | Cochabamba (Cochabamba) |
| 24 | L1 | computed | `viirs-like-original-mean` | `rank_unit:2024:4` | Oruro (Oruro) |
| 25 | L1 | computed | `viirs-like-original-mean` | `rank_unit:2024:5` | Santa Cruz de la Sierra (Santa Cruz) |
| 26 | L1 | computed | `viirs-like-original-mean` | `median:2024` | 0.031 |
| 27 | L1 | computed | `viirs-like-original-mean` | `top_share:2024:10` | 58 % |
| 28 | L1 | computed | `dmsp-like-original-mean` | `rank_unit:2024:1` | El Alto (La Paz) |
| 29 | L1 | computed | `dmsp-like-original-mean` | `top_share:2024:10` | 59 % |
| 30 | L2 | computed | `viirs-like-original-mean` | `dept_rank:2024:1` | Cochabamba |
| 31 | L2 | computed | `viirs-like-original-mean` | `dept_value:2024:1` | 0.336 |
| 32 | L2 | computed | `viirs-like-original-mean` | `dept_rank:2024:2` | La Paz |
| 33 | L2 | computed | `viirs-like-original-mean` | `dept_rank:2024:3` | Tarija |
| 34 | L2 | computed | `viirs-like-original-mean` | `dept_rank:2024:-1` | Pando |
| 35 | L2 | computed | `viirs-like-original-mean` | `dept_value:2024:-1` | 0.007 |
| 36 | L2 | computed | `viirs-like-original-pw` | `dept_rank:2024:1` | Oruro |
| 37 | L3 | computed | `viirs-like-original-mean` | `national_dlog:2013:2024` | +0.55 |
| 38 | L3 | computed | `viirs-like-original-mean` | `dlog_median:2013:2024` | +1.12 |
| 39 | L3 | computed | `viirs-like-original-mean` | `dlog_n:2013:2024` | 329 |
| 40 | L3 | computed | `viirs-like-original-mean` | `dlog_median:2013:2024:1` | +1.71 |
| 41 | L3 | computed | `viirs-like-original-mean` | `dlog_median:2013:2024:5` | +0.68 |
| 42 | L3 | computed | `viirs-like-original-mean` | `dept_dlog_rank:2013:2024:1` | Beni |
| 43 | L3 | computed | `viirs-like-original-mean` | `dept_dlog_value:2013:2024:1` | +1.09 |
| 44 | L3 | computed | `viirs-like-original-mean` | `dept_dlog_rank:2013:2024:-1` | Pando |
| 45 | L3 | computed | `viirs-like-original-mean` | `dept_dlog_value:2013:2024:-1` | +0.21 |
| 46 | L4 | computed | `dmsp-like-original-mean` | `national_dlog:2014:2024` | +0.52 |
| 47 | L4 | computed | `dmsp-like-original-mean` | `dlog_median:2014:2024` | +1.07 |
| 48 | L4 | computed | `dmsp-like-original-mean` | `dlog_n:2014:2024` | 203 |
| 49 | L4 | computed | `dmsp-like-original-mean` | `dept_dlog_rank:2014:2024:1` | Beni |
| 50 | L4 | computed | `dmsp-like-original-mean` | `dept_dlog_rank:2014:2024:-1` | Cochabamba |
| 51 | L5 | computed | `viirs-like-original-mean` | `national_dlog:1993:2011` | +0.54 |
| 52 | L5 | computed | `dmsp-like-original-mean` | `national_dlog:1993:2011` | +1.16 |
| 53 | L5 | computed | `dmsp-like-original-mean` | `national_dlog:1992:2013` | +1.69 |
| 54 | L5 | computed | `dmsp-like-original-mean` | `dlog_n:1992:2013` | 94 |
| 55 | L5 | computed | `dmsp-like-original-mean` | `dlog_median:1992:2013` | +2.21 |
| 56 | L7 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/rho/elec_rate 2012/rho` | 0.64 |
| 57 | L7 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/rho/elec_rate 2012/n` | 327 |
| 58 | L7 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/rho/asset_index 2012/rho` | 0.64 |
| 59 | L7 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/rho/ids 2012/rho` | 0.51 |
| 60 | L7 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C5/rho/elec_rate 2024/rho` | 0.56 |
| 61 | P1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C1/by_fifth/1/seam_median_change` | +1.36 |
| 62 | P1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C1/by_fifth/1/z` | 12.8 |
| 63 | P1 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C1/by_fifth/5/seam_median_change` | +0.09 |
| 64 | P1 | computed | `viirs-like-original-mean` | `national_dlog:2011:2013` | +0.18 |
| 65 | P2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C1/by_fifth/2/seam_median_change` | +0.83 |
| 66 | P2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C1/by_fifth/5/seam_median_change` | −0.10 |
| 67 | P2 | computed | `dmsp-like-original-mean` | `national_dlog:2013:2014` | +0.002 |
| 68 | P2 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C2/power/0.5` | 0.10 |
| 69 | P3 | computed | `viirs-like-original-mean` | `dlog_median:2016:2017:1` | +0.56 |
| 70 | P3 | computed | `viirs-like-original-mean` | `dlog_median:2015:2016:1` | −0.05 |
| 71 | P3 | computed | `viirs-like-original-mean` | `dlog_median:2017:2018:1` | 0.00 |
| 72 | P3 | computed | `viirs-like-original-mean` | `dlog_median:2016:2017:5` | +0.09 |
| 73 | P4 | quoted | `evaluation/results/dmsp-like-original-mean.json` | `C7/overall` | 44 % |
| 74 | P4 | quoted | `evaluation/results/viirs-like-original-mean.json` | `C7/overall` | 3.7 % |
| 75 | P4 | computed | `dmsp-like-original-mean` | `zero_units:1992` | 249 |
| 76 | P4 | computed | `dmsp-like-original-mean` | `zero_units:2013` | 140 |
| 77 | P4 | computed | `dmsp-like-original-mean` | `zero_units:2024` | 58 |
| 78 | P4 | computed | `viirs-like-original-mean` | `zero_units:2024` | 4 |
| 79 | P5 | computed | `viirs-like-original-mean` | `national_dlog:1992:1993` | +0.40 |
| 80 | P6 | computed | `viirs-like-original-mean` | `mask_flag_units` | 17 |
| 81 | P7 | quoted | `evaluation/results/viirs-like-reharmonized-pw.json` | `C1/by_fifth/1/seam_median_change` | +0.54 |
| 82 | P7 | quoted | `evaluation/results/viirs-like-reharmonized-mean.json` | `C1/by_fifth/1/seam_median_change` | +0.20 |
| 83 | M1 | computed | `viirs-like-original-mean` | `rows` | 11,319 |
| 84 | M2 | computed | `viirs-like-original-mean` | `national:2024` | 0.086 |
| 85 | M2 | computed | `viirs-like-original-pw` | `national:2024` | 28.2 |
| 86 | M3 | computed | `viirs-like-reharmonized-mean` | `identified` | 309 |
| 87 | M3 | computed | `dmsp-like-reharmonized-mean` | `identified` | 188 |
| 88 | M3 | computed | `viirs-like-reharmonized-mean` | `interval_factor_median:1` | 3.4 |
| 89 | M3 | computed | `viirs-like-reharmonized-mean` | `interval_factor_median:5` | 1.29 |
