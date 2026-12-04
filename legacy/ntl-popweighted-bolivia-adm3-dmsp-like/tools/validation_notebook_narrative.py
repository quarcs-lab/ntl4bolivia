"""Writes the markdown narrative of bolivia343_dmsplike_validation.ipynb as JSON (keys = build_validation_notebook.py's
md() keys). Every number below was read from an executed run of the notebook on dataset v1.0 (2026-12-03), after
the run, and is recomputed from the data files by verify_bolivia343_dmsplike_claims.py (claims VAL-*).
By the owner's decision there is no head-to-head comparison with the VIIRS-like panel: it appears only as the
pre-registered yardstick of the switch and 2009-2010 tests (§D).
Usage: python validation_notebook_narrative.py <out.json>
Author: Carlos Mendez (Nagoya University), 2026. A fork of the VIIRS-like panel's narrative (version 3.1).
"""
import json
import sys

N = {}

N['title'] = """# Bolivia's 343 municipalities at night, seen by a harmonized DMSP series: how credible are the levels and the growth rates?

**Dataset:** v1.0 of the Bolivia 343 DMSP-like panel (2026-12-03). It is built from Chiovelli, Michalopoulos,
Papaioannou and Regan's (2026) harmonized night lights (`dmsp_like_econ`, the `bloomtopcode_fix` file of their
Zenodo release). Its construction is in
[`METHODS.md`](dmsp-like-via-bolivia343-boundaries/METHODS.md), and its audit in [`AUDIT.md`](AUDIT.md).

**Every test below was pre-registered** in AUDIT §1, with its decision rule, before it ran. The rules were
amended once (amendment 1), before any test statistic existed, and frozen in `gee` commit `87a6573`. Every
number quoted in this narrative is recomputed from the data files by `verify_bolivia343_dmsplike_claims.py`
(claims `VAL-*` in `CLAIMS.md`).

**The series has two eras, and every test keeps them apart:**
- **1992–2013, DMSP.** These are Li et al.'s (2020) inter-calibrated DMSP-OLS composites, with two
  corrections: blooming is removed, and top-coded pixels (DN ≥ 55) are replaced by draws from a truncated
  Pareto distribution. Values above 63 are therefore part of the design.
- **2014–2024, VIIRS-derived.** EOG's annual VIIRS composites are turned into DMSP-like values by a model
  trained on 2013.

Values are digital numbers (DN), not radiance.

**What this notebook asks.** A paper can put the panel to five uses, and sections A–E test one each:
- **A. cross-section levels** (1992, 2001, 2012, 2024);
- **B. growth within each era, and across the 2013→2014 switch;**
- **C. the SDSN Atlas, indicator by indicator: 2012, 2024 and the change**, which crosses the switch for most
  indicators;
- **D. the long run, 1992–2024,** with the pre-registered tests of the switch and of 2009–2010;
- **E. light per person and poverty.**

Section F checks the measurement: the strict lit threshold, the light above DN 63, fires, non-residential
light and the January 2017 step. §G sums up what is credible, and for what.

**Benchmarks.** None of them uses night lights. The Atlas's composite IDS, which has satellite-based inputs,
is reported beside them in §C, never among them.
- **INE's censuses of 1992, 2001, 2012 and 2024:** population, household electricity access, and a household
  **asset index** (2001, 2012, 2024). The index is the first principal component of 13 dwelling and
  durable-goods items asked alike in all three censuses, with weights pooled over them. Electricity access is
  not among them (`bolivia343_census_assets.csv`).
- **SDSN Bolivia's *Atlas de los ODS en Bolivia 2026*:**
  - in §A, §B and §E: multidimensional poverty (MPI), unsatisfied basic needs (NBI), literacy, mobile base
    stations, and **residential electricity consumption** per person from the Ministry of Hydrocarbons and
    Energy's meter database (2016 and 2024);
  - in §C: all 67 indicators that measure the municipality.
- **INE's department GDP**, 1988–2024.

**Reading the tables.**
- Regressions are OLS. `se_prov` and `p_prov` cluster on INE's 113 provinces. `se_conley50/100/200` are
  Conley spatial-HAC standard errors (Bartlett kernel, 50, 100 and 200 km between unit centroids), shown as
  a check. `rho_spearman` is the rank correlation.
- `partial_r` is a Pearson correlation net of the listed controls. Its 95 % interval and `p` come from the
  regression of one standardised residual on the other, with standard errors clustered on the 113 provinces
  (normal approximation). `partial_rank_r` is its rank twin. `p_holm` adjusts within each pre-registered
  family and sample (Holm). Benchmarks that came with the VIIRS-like code but are not in this audit's frozen
  lists form families of their own (A2x, B1x), outside the pre-registered ones (AUDIT §1.8, item 10).
- Logs are pure logs, so a unit without light drops out, and `n` says how many units remain. This matters
  here: the series sees light in 96 units in 1992 and in 288 in 2024.
- The light measures are `lpc`, ln light per census person (`ntl_sum_area` / census population), and `lpw`,
  ln of the population-weighted mean DN (`ntl_pw_mean`).
- **Light years:** each census is matched with the light of its own year (1992 is a full DMSP year), and the
  next year's light is the robustness check (2023 for 2024, since the panel ends in 2024)."""

N['sA'] = """## A. Levels

**A1. Light ranks municipalities as census population does, but the DMSP years see few of them.** Log total
light (`ntl_sum_area`) on log census population, light of the census year:

| census / light year | elasticity (SE) | R² | Spearman | units with light |
|---|---|---|---|---|
| 1992 / 1992 (DMSP) | 1.37 (0.17) | 0.43 | 0.58 | 96 |
| 2001 / 2001 (DMSP) | 1.43 (0.13) | 0.42 | 0.58 | 162 |
| 2012 / 2012 (DMSP) | 1.59 (0.08) | 0.53 | 0.69 | 216 |
| 2024 / 2024 (VIIRS-derived) | 1.48 (0.07) | 0.50 | 0.68 | 288 |

- **Coverage is the first limit.** A log drops the units without light: 247 of the 343 in 1992, and 55 in 2024.
  On the 96 units lit in all four census years, the fit rises from R² 0.43 (1992) to 0.62, 0.67 and 0.77
  (2024), and the Spearman correlation from 0.58 to 0.83.
- **The elasticity is above one** (1.09–1.59 over both samples). Light rises more than proportionally with
  population, as expected when bigger places are also richer and better electrified.
- **The next year's light** (1993, 2002, 2013, 2023) gives R² 0.46–0.51.
- **The residuals are spatially clustered:** their Moran's I is 0.17–0.29 (p 0.027 in 1992, 0.001–0.002
  after; A4). The Conley standard errors are 0.9–1.2 times the province-clustered ones, so the conclusion does
  not depend on the error model.

**A2. Net of size, light still ranks development.** These are partial correlations with each benchmark,
controlling for ln population and ln area. They are reported for light per census person (`lpc`) and for the
weighted mean (`lpw`). The pre-registered family is electricity access and the asset index (2001, 2012, 2024),
and the Atlas's multidimensional poverty and unsatisfied basic needs (2012, 2024):

| benchmark | partial r, all lit units | partial r, the 160 units lit in 2001, 2012 and 2024 |
|---|---|---|
| household electricity access | 0.41 to 0.51 | 0.23 to 0.47 |
| asset index | 0.52 to 0.67 | 0.40 to 0.54 |
| Atlas: multidimensional poverty | −0.48 to −0.42 | −0.41 to −0.21 |
| Atlas: unsatisfied basic needs | −0.65 to −0.48 | −0.53 to −0.37 |

All 20 tests clear Holm in each sample. The largest Holm-adjusted p is 1.4e-5 on all lit units, and 0.031 on
the fixed sample (multidimensional poverty in 2024, light per person). The fixed sample's 2024 correlations are
its weakest.

**A2x, the benchmarks inherited from the VIIRS-like code** (their own family, not pre-registered here):
- the asset index without TV, an electric appliance: 0.52 to 0.67, every test significant;
- literacy: 0.28 to 0.40, every test significant (largest Holm p 0.019);
- mobile base stations: 0.23 and 0.18 in 2012 (Holm p 0.019 and 0.13), and 0.05 and 0.02 in 2024 (Holm p
  1.0).

**A2b. Being lit at all.** The lit indicator, tested on all 343 units, is whether the unit has any lit
pixel-equivalent. At DN > 0, in 2001 and 2012, it ranks electricity, assets, NBI and MPI (|partial r|
0.42–0.56, Holm p below 1e-10). By 2024, 84 % of the units are lit at DN > 0, and the indicator barely
separates them (|r| 0.11–0.15, Holm p 0.05–0.10). At DN > 9 it still does (|r| 0.31–0.45, Holm p at most
2.2e-6). At DN > 0 the lit units are 47 % (2001), 63 % (2012) and 84 % (2024); at DN > 9 they are 19 %, 27 %
and 33 %.

**A3. Light matches metered electricity use in levels, not in changes.** Residential electricity consumption
per person comes from the meter database, independent of the census and of satellites. It is regressed in
logs on light per person and on the weighted mean, in the meters' own years. Both years are VIIRS-derived.

| | light per person: elasticity (SE), R², Spearman | weighted mean: elasticity (SE), R², Spearman |
|---|---|---|
| 2016 | 0.27 (0.05), 0.17, 0.56 | 0.28 (0.03), 0.29, 0.71 |
| 2024 | 0.33 (0.06), 0.17, 0.45 | 0.27 (0.04), 0.21, 0.50 |
| change 2016→2024 | 0.07 (0.05), p 0.14, R² 0.01 | 0.04 (0.06), p 0.48, R² 0.00 |

On the fixed sample of units lit in both meter years, the 2016 estimates barely move. In 2024 the elasticity
on light per person is 0.40 (0.08), R² 0.14, and on the weighted mean 0.29 (0.05), R² 0.20.

**So levels are credible as a cross-sectional proxy wherever the series sees light.** That covers size, and,
net of size, development, in the DMSP years as in the VIIRS-derived ones. But the units it does not see are
many in the DMSP years. The **change** in metered consumption over 2016→2024 is not predicted by the change in
light, a first sign of what §B finds."""

N['sB'] = """## B. Growth, era by era and across the switch

**B1. Within each era, growth carries little validated signal; across the switch, none.** This is the
partial correlation of the change in light with the change in each benchmark. Its controls are the
benchmark's initial level, the light measure's initial level, ln population and ln area. Holm runs within
each pre-registered family (B1-DMSP, B1-VD, B1-X).

| window (units, per person / PW mean) | benchmark change | light per person: partial r [95 % CI], Holm p | weighted mean: partial r [95 % CI], Holm p |
|---|---|---|---|
| **DMSP** 1992→2001 (96 / 94) | electricity access | 0.04 [−0.25, 0.33], 1.0 | 0.29 [0.12, 0.46], 0.007 |
| | ln population | 0.06, 1.0 | 0.14, 0.47 |
| **DMSP** 2001→2012 (160 / 159) | electricity access | 0.15 [−0.01, 0.32], 0.45 | 0.14 [−0.01, 0.28], 0.45 |
| | asset index | 0.16 [0.02, 0.31], 0.21 | 0.16 [0.03, 0.29], 0.15 |
| **VIIRS-derived** 2014→2024 (207 / 205) | asset index | 0.23 [0.08, 0.38], 0.018 | 0.14 [−0.04, 0.32], 0.77 |
| | unsatisfied basic needs | −0.24 [−0.41, −0.07], 0.039 | −0.14 [−0.33, 0.06], 0.83 |
| | electricity access | 0.09 [−0.07, 0.26], 0.98 | 0.00 [−0.12, 0.13], 0.98 |
| **across the switch** 2012→2024 (215 / 211) | asset index | 0.12 [−0.08, 0.31], 0.83 | 0.17 [−0.01, 0.35], 0.40 |
| | unsatisfied basic needs | −0.18 [−0.35, −0.01], 0.33 | −0.18 [−0.36, 0.01], 0.40 |
| | electricity access | 0.05 [−0.19, 0.28], 0.83 | 0.10 [−0.05, 0.25], 0.83 |

- **Three tests clear Holm:**
  - the weighted mean with the change in electricity access over 1992→2001 (0.29);
  - light per person with the change in assets over 2014→2024 (0.23);
  - light per person with the change in unsatisfied basic needs over 2014→2024 (−0.24).
- **Across the switch nothing clears Holm.**
- **The family decides the third test.** With multidimensional poverty in the VIIRS-derived family, as the
  VIIRS-like code had it, its Holm p would be 0.050. MPI is not in this audit's frozen list, so it is
  reported apart (B1x, item 10). Its change never follows light: |r| ≤ 0.11, with the wrong sign in three of
  the four tests.

The signs are mostly right where the test has power, but the correlations are about 0.1–0.3.

**B1c. Becoming lit tracks electrification only in the 1990s.** The change in the lit indicator runs from −1
(went dark) to +1 (became lit), on all 343 units. It is tested against each benchmark change, in one Holm
family of 26 tests. Only 1992→2001 at DN > 0 clears Holm, with the change in electricity access: r 0.28
[0.17, 0.40], Holm p below 0.001, with 19 % of the units changing status. Nothing else does, in either era or
across the switch. These tests (amendment 1 item 4) were added after the first execution (AUDIT §1.8, item
11).

**B1b. On fitted trends the VIIRS-derived signal does not survive.** Here each unit's change is its 2014–2024
trend of ln light, fitted with a `vnl_phase` dummy for 2017–2024 (F3). This was pre-registered beside the
endpoints, over the 198 / 196 units lit in every year.
- Every benchmark correlates at |r| ≤ 0.12, and none clears Holm.
- The one significant association is mechanical: the light-per-person trend with the population change
  (−0.28, Holm p 0.008). Population is the denominator.

**B2. Department GDP cannot validate growth either way.** The regressions have department and year fixed
effects, with the nine departments as clusters. With nine clusters the usual standard errors over-reject, so
the p-values come from a wild-cluster restricted bootstrap (Webb weights, 9,999 draws). Non-residential
light is material (PT5, §F), so department light is also reported as residential light:

| | 1992–2013: elasticity (SE), bootstrap p | 2014–2024: elasticity (SE), bootstrap p |
|---|---|---|
| GDP | 0.33 (0.14), 0.032 | 0.25 (0.24), 0.58 |
| non-extractive GDP | 0.15 (0.08), 0.23 | 0.15 (0.17), 0.85 |
| GDP, residential light | 0.25 (0.10), 0.044 | 0.16 (0.27), 0.93 |
| non-extractive GDP, residential light | 0.15 (0.05), 0.33 | 0.13 (0.21), 0.91 |

- **In the DMSP era total GDP passes the bootstrap** (p 0.032, and 0.044 on residential light). Non-extractive
  GDP does not.
- **In the VIIRS-derived era nothing does.**
- **Without the four gas-field units** the 1992–2013 elasticity is unchanged (0.33): they hold under 1 % of
  national light (D3).

Nine departments are a small sample: the result is positive and of the usual size, not a validation of unit
growth.

**B3. Unit trends are precise, but nearly all positive.** Each unit's log series gets a Prais–Winsten trend
with a pooled AR(1) coefficient, judged against t critical values. The sample is the units lit in every year
of the window:

| | units | pooled AR(1) | significant | positive | median trend / residual SD |
|---|---|---|---|---|---|
| `ntl_sum_area`, 1992–2013 | 91 | 0.29 | 85 % | 95 % | 0.21 |
| `ntl_sum_area`, 2014–2024 | 198 | 0.17 | 86 % | 96 % | 0.59 |
| `ntl_pw_mean`, 1992–2013 | 89 | 0.12 | 85 % | 98 % | 0.17 |
| `ntl_pw_mean`, 2014–2024 | 196 | 0.26 | 81 % | 97 % | 0.48 |

A common upward drift makes trends significant without making them informative. A significant trend shows
precision, not validity; B1 is the validity test. In the VIIRS-derived era part of the drift is the January
2017 step (F3)."""

N['sAtlas'] = """## C. The SDSN Atlas: 2012, 2024 and the change

The owner's Geo Development Observatory of Bolivia (`geo4bolivia`) carries the *Atlas de los ODS en Bolivia
2026* (SDSN Bolivia) for the same 343 units, at two points stored as 2012 and 2024. This section tests the light
measures against every Atlas indicator that measures the municipality itself, the same way in 2012, in 2024
and for the change between them. There are 38 such indicators from the 2012 and 2024 censuses and 29 from
administrative records. The Atlas's composite Sustainable Development Index (IDS) is reported beside them. The
design was written down before it ran (AUDIT §1.5 C, with amendment 1 item 6):
- **Excluded:** the 7 satellite-based indicators; one built on an undocumented municipal GDP model; and 6
  modelled ones, whose municipal values vary only through urbanization or spread a department survey rate
  (`inputs/sdsn_atlas/README.md`).
- **Light** is averaged over each indicator's own reference years within 2012–2024, **on one side of the
  switch:** its DMSP years (2012–2013) if it has any, otherwise its VIIRS-derived years. So for 34 of the 38
  signed indicators the change **crosses the switch**, from DMSP light in 2012 to VIIRS-derived light in 2024.
  The other 4 (the electricity meters, energy poverty, meters without consumption, transport emissions) lie
  within the VIIRS-derived era.
- **Levels:** the partial correlation net of ln census population and ln area, and the raw Spearman ρ.
- **Change:** the partial correlation of the indicator's change with the change in ln light, net of both
  starting levels, ln population and ln area.
- **Inference:** p-values from province-clustered regressions, with Holm within each comparison and light
  measure over the 67 indicators. Expected signs were fixed beforehand for 38 of them (+ better conditions,
  − deprivation), and none for the other 29.

**C1. Levels validate in both years; changes do not.** For the 38 signed indicators (PW mean / light per
census person):

| | 2012 | 2024 | change 2012→2024 |
|---|---|---|---|
| expected sign | 35 / 33 | 37 / 37 | 25 / 29 |
| expected sign and Holm p < 0.05 | 19 / 22 | 25 / 24 | 1 / 1 |
| median sign-aligned partial r | 0.27 / 0.27 | 0.34 / 0.29 | 0.02 / 0.06 |

- **The changes that cross the switch:** 22 / 26 of the 34 have the expected sign, and 1 / 1 is significant.
- **The changes within the VIIRS-derived era:** 3 / 3 of the 4 have the expected sign, and none is
  significant.
- **No association is significant with the wrong sign,** in levels or in changes.
- **The census indicators carry most of the signal.** With the PW mean, 16 of 24 (2012) and 18 of 24 (2024)
  have the expected sign and a significant association. Of the 14 administrative ones, 3 and 7 do.

**C2. The headline indicators** (PW mean; partial r, * Holm p < 0.05):

| indicator | 2012 | 2024 | change |
|---|---|---|---|
| IDS, the Atlas's composite | +0.36* | +0.51* | +0.07 |
| multidimensional poverty | −0.43* | −0.48* | +0.03 |
| unsatisfied basic needs | −0.48* | −0.65* | −0.18 |
| all three basic services | +0.22* | +0.34* | +0.14 |
| electricity coverage | +0.42* | +0.47* | +0.18 |
| metered kWh per person (2016, 2024) | +0.46* | +0.27* | −0.03 |
| energy poverty (2016, 2024) | −0.52* | −0.47* | −0.05 |
| literacy | +0.33* | +0.40* | +0.06 |
| years of education, women 25–35 | +0.38* | +0.49* | −0.08 |
| higher education, women | +0.37* | +0.55* | +0.03 |
| internet access | +0.37* | +0.52* | +0.18 |
| adequate housing | +0.41* | +0.56* | +0.14 |
| financial access points | +0.30* | +0.37* | +0.10 |

- **The IDS** correlates +0.36 (2012) and +0.51 (2024) with the PW mean net of size (Spearman 0.59 and 0.62).
  Its change correlates +0.07, not significant.
- **Poverty, education and services all rank with light in both years,** but their changes do not follow it.
  The change in multidimensional poverty even has the wrong sign (+0.03), though it is not significant.
- **The one change that follows light** is solid-waste collection: +0.38 with the PW mean and +0.20 with light
  per person, both significant.
- **Among the 29 indicators without an expected sign,** light marks urban labour markets in 2024 (PW mean):
  lower labour-force participation (−0.46 for men, −0.42 for women), more tourism employment (+0.58), and more
  young men outside work and school (+0.26), all significant (C3).
- **Robustness (C5):** with 2013 light for the slots that use 2012 alone, the partial correlations move by a
  median 0.009 (2012) and 0.014 (change). The counts move a little:
  - with light per person, 18 rather than 22 levels are significant in 2012, and 28 rather than 29 changes
    have the expected sign;
  - with the PW mean, 23 rather than 25 changes have the expected sign.

**So the Atlas confirms, on independent data, what §A and §B found.** Levels are credible in 2012 (DMSP) and
in 2024 (VIIRS-derived) alike. Changes over 2012→2024, which here cross the switch, carry no usable signal:
only one indicator out of 38 follows them."""

N['sC'] = """## D. The long run, the switch, and 2009–2010

**D1. Changes over 1992→2024 track neither population nor electricity.** These are the 96 / 94 units lit in
both years:
- the change in ln census population: partial r 0.00 (light per person) and 0.20 [−0.11, 0.51] (PW mean);
- the change in electricity access: 0.14 [−0.16, 0.45] and 0.05 [−0.23, 0.33].

The smallest Holm p is 0.82.

**D2. The switch: nothing to bridge in total light.** These are the pre-registered tests PT2 and PT3
(`bolivia343_dmsplike_seam_tests.json`).
- **The detection gate did not fire.** Among the 185 units lit in all four anchor years 2012–2015, the
  median Δln total light into 2014 is 0.017, inside its prediction interval [−0.161, 0.296] from the placebo
  years. The gap between the dimmest and the brightest tercile is 0.518, inside [−0.883, 1.176].
- **So no bridge was tested, and none ships** (AUDIT §1.7 item 10).
- **The precondition T1 would have passed.** The mapping from the yardstick to DN, fitted in 2013 (slope
  1.29), predicts 2012 on held-out units with R² 0.79, against 0.82 in 2013, and a slope of 0.93.

**What the gate's verdict does not say.**
- **The sample:** the 185 units are those lit in all four anchor years in both this series and the yardstick,
  which the bridge factor needs (clarification c4). On the 186 units lit in this series alone the gate gives
  the same verdict (median 0.014; gap 0.471, inside [−0.890, 1.191]).
- **The national total is continuous:** +0.002 log points into 2014 (D3).
- **Unit totals are not:** the median change is +0.418 in the dimmest tercile, +0.012 in the middle and
  −0.100 in the brightest.
- **One placebo pair carries the verdict.** The gap passes because one pair, 2005→2006, widens its interval.
  Without that pair the interval is [−0.384, 0.413], and the gap would lie outside it. This is a sensitivity,
  not pre-registered.
- **The lit area at DN > 0 grows 0.236** (F1).

So neither the lit measures nor unit totals are comparable across 2013→2014.

**2009 and 2010: no artifact by the pre-registered rules.** On the 91 units lit in every year 1992–2013:

| statistic | median over units [PI] | national [PI] |
|---|---|---|
| dip09 = ln D2009 − ½ (ln D2007 + ln D2008) | −0.041 [−0.237, 0.490] | −0.106 [−0.192, 0.370] |
| step10 = ½ (ln D2011 + ln D2012) − ½ (ln D2007 + ln D2008) | 0.369 [−0.252, 0.865] | 0.466 [−0.325, 0.772] |
| spike10 = ln D2010 − ½ (ln D2011 + ln D2012) | −0.074 [−0.631, 0.344] | −0.233 [−0.412, 0.202] |

- **Nothing qualifies, so no fix was tested and none ships.** National light does fall into 2009 and rise
  into 2010. But DMSP years are noisy, and both moves lie inside the range of an ordinary DMSP year.
- **The 17 units with a pixel in the top-coding range** (≥ 55 DN in some year 2007–2012) behave like the rest.
  Every statistic lies inside its own interval, and the 2010 step has the same size in both groups (median
  +0.369 and +0.367).
- **2009 is the one DMSP year with no light above DN 63** (F2). The Earth Engine check found no pixel above 54
  in Bolivia that year (AUDIT §2), so the top-coding correction changes nothing in 2009.

**D3. Gas flaring does not dominate this series; non-residential light grows.**
- **The four gas-field units** hold 0.3–0.7 % of national light in every year shown.
- **The national non-residential share** (light on pixels without residents) rises within each era: from
  6.9 % (1992) to 7.5 % (2013) in the DMSP era, and from 9.1 % (2014) to 12.8 % (2024) in the VIIRS-derived
  era. It also jumps at the switch (+1.5 points) and into 2017 (+0.8, the VNL step), so never compare it
  across either.
- **Because PT5 found it material, national and department statistics are reported on both totals.**
  - National light grows 1.689 log points over 1992→2013 (residential light: 1.683), and 0.516 over
    2014→2024 (0.474).
  - The department most affected is Potosí: 5.9 % of national light in 2024, 4.4 % of residential light.

**So the long run is two series, not one.** Use within-era windows, or era × unit effects. Never compare the
lit share or the lit mean across 2013→2014, and do not treat unit totals as continuous there. The national
total is continuous, but changes that cross the switch are not validated (B1, C1, D1)."""

N['sD'] = """## E. Light per person and poverty

**E1. Light per census person ranks poverty and assets, net of urbanization.** These are partial correlations
of ln(light / census population) with each benchmark, controlling for the urban share and ln area. The light
is that of the Atlas slots: 2012, a DMSP year, and 2024.

| | multidimensional poverty | unsatisfied basic needs | asset index |
|---|---|---|---|
| 2012 (light 2012; 216 units) | −0.32 | −0.35 | 0.40 |
| 2024 (288 units) | −0.36 | −0.43 | 0.46 |

All six have a Holm-adjusted p below 0.001 (province-clustered). On the fixed sample, the 215 units lit in
both years, all six keep their signs and clear Holm (largest Holm p 0.020). They are weaker in 2024:
−0.22 with multidimensional poverty, −0.33 with unsatisfied basic needs, and 0.36 with assets.

**E1b. Being lit at all.** The lit indicator is tested on all 343 units, as its own Holm family.
- **At DN > 0** it ranks poverty and assets in 2012 (|r| 0.31–0.36). It does not in 2024 (|r| 0.05–0.08),
  when 84 % of the units are lit.
- **At DN > 9** it ranks them in both years (|r| 0.17–0.31, Holm p at most 0.002).

The fixed sample and E1b (amendment 1 item 4) were added after the first execution (AUDIT §1.8, item 11).

**E2, the weight's circularity check, is not repeated** (AUDIT §1.5 E). It concerns the WorldPop R2025A
weight, which is identical in this panel. For light per person, use census population (`ntl_pc_census`)."""

N['sE'] = """## F. Measurement: the strict threshold, the light above 63, fires, non-residential light and the 2017 step

**F1. No strict threshold resolves the switch (PT1).** At DN > 0 the national lit area grows 0.236 log points
into 2014, outside its prediction interval [−0.189, 0.224] from the placebo year pairs. A threshold T had to
pass three conditions:
- the switch change inside its interval nationally;
- the same in all but two of the evaluated departments;
- the change in the number of lit units inside its interval.

**No T from 1 to 10 passed all three.**
- **T = 1–4** keep the national change and the number of lit units inside, but three or four departments
  fail.
- **T = 9 and 10** pass nationally and in all but two departments. But the number of strictly lit units falls
  by 14 and 7 at the switch, outside its intervals.

The fallback rule chose **T = 9**, the smallest standardised change nationally (z = 0.04). It is documented as
not resolving the switch. The strict columns (DN > 9) ship as extra columns, and DN > 0 stays the main
definition.

**F2. The light above DN 63, the top-coding correction at work.**
- **The lit share of the land** at DN > 0 rises from 0.2 % (1992) to 2.7 % (2024); at DN > 9, from 0.08 % to
  0.51 %.
- **Light in pixels above DN 63** is between 1.2 % (1994) and 37.9 % (2013) of national light in the DMSP years
  other than 2009, and 40.1–46.4 % in the VIIRS-derived years.
- **2009 is the exception:** no unit has a pixel above 63 that year.
- **The units with such a pixel** number 0–15 in the DMSP years and 14–20 after.

**F3. Fires, non-residential light, and the January 2017 step.**
- **Fires (PT4): not excluded.** The light in pixels touched by a night fire detection is an upper bound:
  9.3 % (2017) to 17.2 % (2022) of national light, 2014–2024. Removing it moves:
  - one year's cross-sectional rank correlation by up to 0.025;
  - 31.4 % of the unit trends by more than one SE;
  - a department's share by up to 4.64 points.

  The series' VIIRS input already removes fires, so this bound overstates. No value changes; `fire_share`
  ships for unit-level screening.
- **Non-residential light (PT5): material.** It reaches 12.8 % of national light in 2024, and moves Potosí's
  share by 1.53 points. `ntl_sum_res` and `nonres_share` ship, and §B2 and §D3 report both totals.
- **The January 2017 step (VT-F): `vnl_phase` ships.** Take the dimmest fifth of the units lit in every year
  2014–2019, 40 units.
  - Into 2017, their median Δln PW mean is **0.242**, outside the interval of the other VIIRS-derived years,
    [−0.093, 0.136].
  - Their median Δln lit share is **0.387**, outside [−0.145, 0.236].

  This is the upstream input step that the VIIRS-like panel also shows. Control for `vnl_phase` in
  VIIRS-derived-era work."""

N['sF'] = """## G. Summary: what is credible, and for what

| use | recommended variables | verdict | evidence | how to use it |
|---|---|---|---|---|
| **cross-section levels, both eras** | `ntl_sum_area`; `ntl_pw_mean`; light per census person | **credible where the series sees light** | R² 0.42–0.53 against population on all lit units, and 0.62–0.77 after 1992 on the 96 units lit in every census year; net of size, partial r 0.41–0.67 with electricity and assets, and −0.65 to −0.42 with poverty; the Atlas: 35 (2012) and 37 (2024) of 38 signed indicators with the expected sign, 19 and 25 significant | cluster by province or use Conley SEs; the dark units (247 in 1992, 55 in 2024) drop out of logs: use the lit indicator or the ε-logs for them |
| unit growth within the DMSP era | changes of `ntl_pw_mean`, `ntl_sum_area` | **weakly validated** | 1992→2001: the PW mean with Δ electricity, 0.29 (Holm p 0.007), and becoming lit with Δ electricity, 0.28 (B1c); 2001→2012: nothing clears Holm (\\|r\\| ≤ 0.16); 85 % of trends significant; 95–98 % of all units have a positive slope | within-era windows only |
| unit growth within the VIIRS-derived era | trends of `ntl_sum_area`, `ntl_pw_mean` with a `vnl_phase` step | **precise, weakly validated** | endpoints: light per person with Δ assets 0.23 (Holm p 0.018) and Δ NBI −0.24 (0.039); fitted trends: nothing clears Holm; becoming lit tracks nothing (B1c); metered-consumption change not predicted (A3); 81–86 % of trends significant; 96–97 % of all units have a positive slope | fitted trends with a `vnl_phase` step; never the lit share or lit mean across 2016→2017 |
| growth across the 2013→2014 switch | none | **not validated** | the national total is continuous, but unit totals shift by brightness (+0.418 dimmest tercile, −0.100 brightest) and the lit area jumps 0.236; the gate held only because of one placebo pair (D2); nothing clears Holm across the switch (B1); Atlas changes: 1 of 38 significant (C1) | within-era windows, or era × unit effects; never the lit measures across the switch |
| the long run, 1992→2024 | none | **not validated** | partial r ≤ 0.20, none significant (D1) | never difference levels across the switch |
| 2009 and 2010 | the raw values | **no artifact by the tests** | PT3 inside every interval (D2); but 2009 carries no top-coding correction in Bolivia (F2) | do not read the light above DN 63 in 2009 |
| department growth | Σ `ntl_sum_area`, and residential light | **not testable** with nine departments | DMSP era GDP 0.33 (bootstrap p 0.032; residential light 0.25, p 0.044); VIIRS-derived era p ≥ 0.58 | report on both totals (PT5) |
| light per person, poverty | `ntl_pc_census`; `ntl_pw_mean` | **credible in levels** | partial r −0.43 to −0.32 with poverty, 0.40–0.46 with assets, net of urbanization; the same on the 215 units lit in both years, weaker in 2024 (E1) | census population, never WorldPop, as the denominator |

**Every pre-registered test has now run, or was skipped by its own rule:**
- PT2's bridge candidates were not tested, because the detection gate did not fire;
- PT3's fixes were not tested, because no statistic qualified;
- E2 was not repeated, because the weight is identical.

Two gaps were closed after the independent cold read (AUDIT §1.8):
- **The fixed-sample and lit-indicator tests of amendment 1 item 4** (A2, A3, B1c, E1, E1b) were missing from
  the first execution (item 11).
- **The Holm families now follow the frozen benchmark lists** (item 10). Benchmarks that came with the
  VIIRS-like code form their own families (A2x, B1x).

`METHODS.md` §5 reports these results in paper form."""

json.dump(N, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(N))
