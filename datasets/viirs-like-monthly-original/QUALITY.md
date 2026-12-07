# Quality statement and limitations: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the frozen seam check of the monthly data (amendment 2 of the evaluation criteria,
[`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)), the checks of the build ([AUDIT.md](AUDIT.md)), the flags
from outside sources, and a comparison with the annual datasets.

## 1. Fitness for use

| purpose | fitness |
|---|---|
| the seasonal cycle of a unit, a department or Bolivia | good in the VIIRS era (2013–2024), with the cloud and fire flags in view; the reconstructed era's cycle is the model's (§2.4) |
| short changes (same calendar month, 12 months apart) within an era | good; mind the flags of either month |
| growth over years within an era | possible with 12-month means; the annual datasets were evaluated for it and are the better choice |
| growth across the seam (2012-03 to 2012-04) | not with this dataset: the seam check fails (§2.3, L01) |
| levels across units in a month | as for the annual series, with the month's clouds and fires in view |

The monthly datasets were not judged against census and atlas benchmarks: those criteria of the common evaluation
are annual. For levels and long-run growth, its recommendation for the annual datasets
([`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md)) is the guide.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value of every statistic in every month (134,799 unit-months), except the ratios whose
denominator is 0 (the inequality statistics of a view with no light, the means of lit pixels where none is
lit) and `ntl_pw_tv` before 2015; the log columns are missing where their statistic is 0. The cloud
shares start in April 2012 and the fire shares in November 2000; before, they are missing. Zeros are more frequent
than in the annual data: `ntl_mean` is 0 in 4.6 % of era-1 and 2.2 % of era-2 unit-months; `ntl_pw` is 0 in 8.5 % of era-1 and 2.2 % of era-2 unit-months.
### 2.2 Construction accuracy

Every count equals Earth Engine's, and every value agrees with it within 1e-12 (means and sums) or 1e-9 (the
minimum, the maximum, the SDs); an independent implementation agrees with the engine in every month, order statistics
exactly, and the inequality statistics agree with their own independent implementation within
1.8e-13 ([METHODS.md §5](METHODS.md#5-checks-of-the-computation)); the inequality columns are written to 6 significant
digits. The source images are the HKU files: a sample of
17 months is identical pixel for pixel (yes).

### 2.3 Temporal comparability: the seam

The frozen check fails for both headline statistics (M1 and M3: the z-scores by fifth are in DATA_GUIDE §8.2),
with power to spare (M2 at δ = 0.5: 1.00 and 1.00). The seam is large in the darkest fifth, above all for the PW mean;
for the plain mean the brighter fifths go the other way:

| statistic | series | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|---|
| the plain mean | monthly original (this dataset) | +0.93 | −0.05 | −0.23 | −0.41 | −0.15 |
| the plain mean | monthly reharmonized | −0.13 | −0.32 | −0.20 | −0.21 | −0.03 |
| the plain mean | annual original | +1.38 | +0.40 | −0.12 | −0.24 | −0.02 |
| the plain mean | annual reharmonized | +0.24 | −0.01 | −0.09 | −0.11 | +0.06 |
| the PW mean | monthly original (this dataset) | +5.03 | +1.00 | +0.31 | +0.11 | +0.11 |
| the PW mean | monthly reharmonized | +0.33 | −0.44 | −0.26 | −0.29 | −0.15 |
| the PW mean | annual original | +5.48 | +1.74 | +0.55 | +0.35 | +0.27 |
| the PW mean | annual reharmonized | +0.50 | −0.03 | −0.05 | −0.02 | −0.02 |


In log points: the seam block's 12-month change less the median of the ordinary blocks, by fifth
(`pipelines/reharmonize/results/seam_stats_monthly.json`). The annual rows set 2011 → 2013 against the ordinary
two-year changes.

### 2.4 Seasonality

The two eras do not share a seasonal cycle. Bolivia's value of each calendar month over the mean of the twelve, for
the plain mean (`ntl_mean`): in era 2 (2013–2024) from 0.88 in January to 1.10 in August; in era 1 (1993–2011)
from 0.93 in March to 1.08 in October (DATA_GUIDE §8.1). The VIIRS cycle mixes light on the ground with clouds
(the wet months, §2.5) and fires (the dry months); the reconstructed cycle comes from DMSP-OLS months through a model
corrected toward VIIRS months of 2012–2013. A seasonal adjustment should be fitted on each era separately, as the
frozen check's M3 does.

### 2.5 Clouds and fires

| flag | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `flag_obs_gap` | 332 | 360 | 297 | 29 | 10 | 2 | 1 | 1 | 8 | 15 | 72 | 226 | 1,353 |
| `flag_fire` | 98 | 106 | 116 | 98 | 86 | 164 | 411 | 783 | 985 | 722 | 284 | 115 | 3,968 |
| `flag_repeat_months` | 539 | 564 | 382 | 408 | 411 | 420 | 407 | 443 | 439 | 480 | 501 | 736 | 5,730 |


Unit-months flagged, by calendar month. Observation gaps are a matter of the wet season (December–March), fires of
the dry season (July–October). Where a pixel had no cloud-free observation the source is 0, so a flagged month
understates the unit's light; where fires burn, the source counts their light.

### 2.6 Consistency with the annual dataset

The mean of a unit's months is close to, but not the same as, the annual composite of
[`viirs-like-original`](../viirs-like-original/README.md): for the plain mean the median ratio is 1.010 in era 1 and
0.993 in era 2, and 80 % and 76 % of unit-years are within 5 %
(`pipelines/originals/results/monthly_vs_annual.json`). The source recalibrated its annual composites; the months
are the source's own monthly product.

### 2.7 Provenance and reproducibility

The source images are the HKU Data Hub files; every statistic is rebuilt from them by `pipelines/run_all.sh`
([REPLICATION.md](REPLICATION.md)), and every number of these documents is re-derived by
`pipelines/docs/verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. The seam.** Between March and April 2012 the series changes from reconstructed to observed months, unevenly by brightness. The frozen check fails for both headline statistics (§2.3); use the reharmonized dataset or stay within an era.

**L02. The first VIIRS months sit low.** April–December 2012 are low against the VIIRS era in every fifth, in the source itself (DATA_GUIDE §8.3); `flag_viirs_2012` marks them. Do not use them as base months.

**L03. The January 2017 step.** The source changed its VIIRS input in January 2017; dim units step up (DATA_GUIDE §8.4). Use a dummy, or stay on one side.

**L04. Clouds read as darkness.** From April 2012 a pixel with no cloud-free observation in the month is 0 in the source. `obs_none_share`, `obs_none_light_share` and `flag_obs_gap` measure it; nothing corrects it. Before April 2012 there is no such information.

**L05. Fires are not screened.** Fire light is counted as light. `fire_share`, `fire_light_share` and `flag_fire` measure it from November 2000; before, there is no such information.

**L06. Reconstructed months.** Era-1 months are model outputs of DMSP-OLS months, and their seasonal cycle differs from VIIRS's (§2.4). In 5,730 unit-months the unit's image repeats another month of the same year exactly (`flag_repeat_months`).

**L07. The months do not average to the annual dataset.** The source's annual composites were recalibrated; the mean of the months differs from them (§2.6). Do not mix the monthly and annual datasets in one series.

**L08. Not evaluated against benchmarks.** The census and atlas criteria of the common evaluation are annual; the monthly datasets were judged at the seam only.

**L09. The people weight is fixed at 2024.** A people statistic moves only with light, never with where people live.

**L10. Small units and single pixels.** A month's maximum and upper percentiles of a small unit move with one pixel; months are noisier than years.

**L11. Inequality of light is not inequality of income.** The inequality statistics ([INEQUALITY.md](INEQUALITY.md)) describe how light is spread over a unit's land and people. Where many people live in dark pixels, the people and light-per-person indices mostly measure who has light: in 2024-12 the rank correlation of `ntl_pw_gini` with the share of people in lit pixels (`pop_share_lit`) across units is −0.91; `ntl_pw_gini_lit` measures inequality among the lit. Inequality inside a pixel is invisible, so every index is a lower bound that depends on the pixel size.

**L12. A change of satellite changes the spread of light.** Between March and April 2012 the sensor changes how light is spread among pixels, not only its level; no link can undo it, since a factor per unit leaves every inequality index unchanged. Compare months within one era; a month is noisier than a year.

## 4. Open questions for a later version

- A seasonal adjustment that accounts for clouds (from `cf_cvg`) rather than reading their zeros as darkness.
- A link fitted on months that respects the low first VIIRS months, judged by a criterion frozen before it is fitted.
- Benchmarks at a monthly frequency (electricity sales, the national activity index) to judge the months' signal.
