# Primer: monthly night lights, for VIIRS-like monthly, reharmonized (NTL4Bolivia 2.2)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · **PRIMER** · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

For a reader who knows the annual datasets, or has read their primer
([`viirs-like-reharmonized`, PRIMER.md](../viirs-like-reharmonized/PRIMER.md)), and meets monthly data for the first time. It explains
what a month of night lights is and what it is not.

## 1. A month of light

A monthly composite averages the nights of one month on which the satellite saw the ground: nights without clouds,
without moonlight, with the sun well below the horizon. A year's composite averages many such nights; a month's
averages few, so it is noisier, and sometimes there is no clear night at all. Where VIIRS saw a pixel through no clear
night of the month, this source records 0: the month looks darker than it was. In Bolivia this happens in the rainy
season, December to March.

## 2. The seasons

Light changes over the year for reasons that have nothing to do with the economy: clouds, the moon and the length of
the night, snow, leaves, and fires in the dry season (July to October), which the source does not remove. Some of it is
real: harvests, festivities, the school year. So a change from one month to the next mixes all of these. The safe
comparison is a month with **the same month a year earlier**: the seasons cancel. In this dataset, Bolivia's plain
mean is lowest in January–March and highest in August in the VIIRS era ([DATA_GUIDE.md §8.1](DATA_GUIDE.md#81-the-seasons)).

## 3. Months that were not observed

Before April 2012 the months are reconstructions: a model turned the DMSP-OLS satellite's monthly composites into
images that look like VIIRS. They are estimates, not observations. Their seasonal cycle is the model's, flatter than
VIIRS's; and in some dim units a model's month repeats another month of the same year exactly
(`flag_repeat_months`).

## 4. The seam, month by month

The series changes from reconstructed to observed months between March and April 2012. A test frozen before it ran
compared the 12-month changes across that point with ordinary ones and found a break, unequal by brightness.
This dataset rescales the reconstructed months unit by unit to reduce it; the break is smaller, but not gone
([QUALITY.md §2.3](QUALITY.md#23-temporal-comparability-the-seam)). The first observed months, April–December 2012, are also low in the
source itself (`flag_viirs_2012`).

## 5. Months and years

The mean of a year's twelve months is close to the annual dataset's value, but not equal: the source made its annual
composites with their own calibration. Use the monthly datasets for what months can show (the seasons, a shock that
lasts weeks, the timing of a change) and the annual datasets, which were evaluated against census data, for levels
and long-run growth.

A month also has a few statistics of how unequal the light is inside each unit (the Gini and the Theil index of the
light over the land, over the people and per person): a core set of the annual datasets', in
[INEQUALITY.md](INEQUALITY.md). Like every month, they are noisier than a year.

## 6. The words, in one table

| word | meaning here |
|---|---|
| period | the month, written YYYY-MM; with `geo_id`, the key of the panel |
| 12-month change | ln x(month) − ln x(the same month a year earlier) |
| 12-month mean | the mean of twelve consecutive months, a yearly level |
| era | 1: reconstructed months, April 1992 – March 2012; 2: VIIRS months, from April 2012 |
| cloud-free observation | a night on which VIIRS saw the pixel; with none in a month, the pixel is 0 |
| fire share | the share of a unit's land pixels with an active fire that month (FIRMS) |
| repeated month | a reconstructed month whose image of the unit equals another month's |
| Gini, Theil | indices of inequality inside a unit: 0 when all its pixels (or people) have the same light |

## 7. Where to go next

[DATA_GUIDE.md](DATA_GUIDE.md) for the files and the caveats; [EXERCISES.md](EXERCISES.md) to try it;
[QUALITY.md](QUALITY.md) for what the data can and cannot do.
