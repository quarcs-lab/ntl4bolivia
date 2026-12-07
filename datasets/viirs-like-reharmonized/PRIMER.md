# Primer: night lights from zero, for VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · **PRIMER** · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

For a reader who has not worked with satellite data. It explains what the numbers of this dataset are, from the
sensor to the municipality. The specifics of this dataset are in [DATA_GUIDE.md](DATA_GUIDE.md).

## 1. What the satellites see

At night, satellites in polar orbit pass over Bolivia around the same local time and record the light coming up
from the ground: street lights, houses, industry, flares and fires, and some moonlight and airglow. Two instruments
matter here.

- **DMSP-OLS** (1992–2013 in this project) was built to see clouds at night. It records a digital number (DN) from 0
  to 63, saturates in bright city centres, blurs light into neighbouring dark areas ("blooming"), and differs from
  satellite to satellite, so its series must be inter-calibrated.
- **VIIRS** (from 2012) measures radiance (nW cm⁻² sr⁻¹) with a finer footprint, no saturation over cities and far less
  blooming; it sees dim light that DMSP-OLS missed.

The two do not measure the same thing in the same units. A series that runs from 1992 to 2024 must turn one into the
other somewhere: that is the **seam**.

## 2. The two series

- **VIIRS-like** (Cheng et al., 2026) keeps VIIRS from 2012 and turns DMSP-OLS into VIIRS-like radiance for 1992–2011
  with a neural network trained where both exist.
- **DMSP-like** (Chiovelli et al., 2026) keeps DMSP-OLS until 2013 and turns VIIRS into DMSP-like DN from 2014 with a
  tree model trained on 2013.

This dataset uses **VIIRS-like**: era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS).

## 3. Annual composites

A satellite pass sees clouds, moonlight and fires. Producers combine many nights, keep the cloud-free, moon-free ones,
remove what they judge to be ephemeral, and average: an **annual composite**, one value per pixel and year. A pixel is
a square on a fixed grid, here 15″ (about 464 m).

## 4. From pixels to municipalities: zonal statistics

A municipality's value is a statistic of the pixels inside it, and different statistics answer different questions.
This dataset has 83 of them: two families of the light's level and extent, and the inequality statistics.
- **Area statistics** describe the unit's land pixels, dark ones included as 0. The **plain mean** is light per unit
  of land; the total, the brightest pixel, the percentiles and the spread describe the same pixels in other ways.
  Pixels that are lakes (in that year) or salt flats are left out, because they are not land on which people could
  live or work.
- **People statistics** weight each pixel by the people living in it (WorldPop 2024). The **population-weighted (PW)
  mean** is the light where people live; the light of the 90th percentile resident or the share of people in lit
  pixels describe how that light is shared. Pixels with nobody living in them get no weight.
- **Inequality statistics** describe how unevenly the light is spread inside the unit: over its land, over its people
  (each with the light of the pixel they live in), as light per person, and between its separate lit places. A Gini
  of 0 means every pixel (or person) has the same light, near 1 that one has almost all of it. Where many people live
  in the dark, the inequality among people mostly measures who has light at all; light is not income
  ([INEQUALITY.md](INEQUALITY.md)).

Which pixels are "inside"? Here, those whose **centre** lies within the boundary. A border pixel belongs entirely to
one unit. In most municipalities most pixels are dark, so many statistics (the minimum, the median pixel) are 0
almost everywhere and say little; [DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics) shows which ones vary.

## 5. Why the seam matters for growth

Growth is a change between two years. If the two years come from different instruments, the change mixes growth with
the change of instrument, and the mix depends on how bright the place is: dim places, which DMSP-OLS often recorded as
0, look different under VIIRS. This dataset **reharmonizes** the series: it estimates, for each unit, the ratio
between the two eras where they meet (the **link**) and rescales the older era by it, with an interval for the
uncertainty of the link. There are two links per unit, one for the area statistics and one for the people statistics;
counts and shares, which a ratio cannot fix, are left to the original dataset.

## 6. The words, in one table

| word | meaning |
|---|---|
| pixel | a square of the source's grid (15″ (about 464 m)) |
| composite | the annual image: many nights combined into one value per pixel |
| DN | digital number, the DMSP-OLS scale (0–63 for the raw sensor) |
| radiance | the VIIRS scale, nW cm⁻² sr⁻¹ |
| blooming | light spilling into neighbouring dark pixels (DMSP-OLS) |
| top coding | saturation at the sensor's maximum (DMSP-OLS, 63) |
| era | the years covered by one instrument within a series |
| seam | where two eras meet |
| zonal statistic | a statistic of the pixels in a zone (here, a municipality, a department or Bolivia) |
| percentile | the value below which a given share of the pixels (or of the people) lies |
| Gini, Theil | indices of inequality: 0 when all have the same light; the Gini at most 1 |
| within, between | the parts of a department's or Bolivia's inequality inside its units and between them |
| evaluated | judged by the project's common evaluation: only the plain mean and the PW mean |
| link | the ratio that puts one era on the other's scale, unit by unit |
| fifth | one of five groups of 68–69 units ranked by brightness in 2009–2011 |
| Earth Engine | Google's platform where the statistics are computed |

## 7. Where to go next

[EXERCISES.md](EXERCISES.md) works through the data; [METHODS.md](METHODS.md) gives every step of the construction.
Henderson, Storeygard and Weil (2012) is the classic economic use of night lights.
