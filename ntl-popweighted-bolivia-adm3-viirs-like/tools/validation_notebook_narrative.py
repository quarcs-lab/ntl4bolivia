"""Writes the markdown narrative of bolivia343_validation.ipynb as JSON (keys = build_validation_notebook.py's
md() keys). Every number below was read from an executed run of the notebook on dataset v3.0 (2026-12-02)
and is recomputed from the data files by verify_bolivia343_claims.py, section V (claims VAL-*, BRG-*).
The v2.1 narrative (sections A-H) is kept in git history (commit 009576e) and in the data package's
archive/v2.1/; v3.0 replaced its tests with the ones pre-registered in AUDIT.md section 6.2.
Usage: python validation_notebook_narrative.py <out.json>
"""
import json
import sys

N = {}

N['title'] = """# Bolivia's 343 municipalities at night: how credible are the levels and the growth rates?

**Dataset:** v3.0 of the Bolivia 343 population-weighted night-light panel (2026-12-02). Its construction
is in [`METHODS.md`](viirs-like-via-bolivia343-boundaries/METHODS.md), and its audit in
[`AUDIT.md`](AUDIT.md) §6. **Every test below was pre-registered** in AUDIT §6.2, with its decision rule,
before it ran; §G lists the two pre-registered checks that were not run. Section C was added at the
owner's request after the others had run, and pre-registered in the same way (amendment 5). Every number quoted in this
narrative is recomputed from the data files by `verify_bolivia343_claims.py` (claims `VAL-*` and `BRG-*`
in `CLAIMS.md`).

**What this notebook asks.** A paper can put the panel to four uses, and sections A, B, D and E test one
each:
- **A. cross-section levels;**
- **B. growth within the VIIRS era** (2013–2024);
- **C. the SDSN Atlas, indicator by indicator: 2012, 2024 and the change**, which tests levels and growth
  together against every Atlas indicator that measures the municipality;
- **D. the long run, 1992–2024,** which crosses the 2011→2012 seam;
- **E. light per person and poverty.**

Section F checks two measurement choices (the lit threshold, and fires), and §G sums up what is credible,
and for what.

**Benchmarks.** None of them uses night lights (the Atlas's composite IDS, which has satellite-based
inputs, is reported beside them in §C, never among them):
- INE's censuses of 1992, 2001, 2012 and 2024: population, household electricity access, and a household
  **asset index** (2001, 2012, 2024: the first principal component of 13 dwelling and durable-goods
  items asked alike in all three censuses, with weights pooled over them; electricity access is not among
  them; `bolivia343_census_assets.csv`);
- SDSN Bolivia's **Atlas de los ODS en Bolivia 2026**: in §A, §B and §E multidimensional poverty (MPI),
  unsatisfied basic needs (NBI), literacy, mobile base stations, and **residential electricity
  consumption** per person from the Ministry of Hydrocarbons and Energy's meter database (2016 and 2024);
  in §C, all 67 indicators that measure the municipality;
- INE's **department GDP**, 1988–2024.

**Reading the tables.**
- Regressions are OLS. `se_prov` and `p_prov` cluster on INE's 113 provinces. `se_conley50/100/200` are
  Conley spatial-HAC standard errors (Bartlett kernel, 50, 100 and 200 km between unit centroids), shown as
  a check. `rho_spearman` is the rank correlation.
- `partial_r` is a Pearson correlation net of the listed controls. Its 95 % interval and `p` come from the
  regression of one standardised residual on the other, with standard errors clustered on the 113
  provinces (normal approximation). `partial_rank_r` is its rank twin. `p_holm` adjusts for the tests in
  the same table (Holm).
- Logs are pure logs, so a unit without light drops out; `n` says how many units remain.
- Light years: **1993 stands in for the 1992 census** (1992 is an anomalously low April–December year;
  AUDIT §6.3, R3), and **2013 for the 2012 census** (2012 averages April–December only)."""

N['sA'] = """## A. Levels

**A1. Light ranks municipalities like census population does, and much better in the VIIRS era.** Log
total light (`ntl_sum_area`) on log census population, across municipalities:

| census / light year | elasticity (SE) | R² | Spearman | units |
|---|---|---|---|---|
| 1992 / 1993 (reconstructed) | 1.17 (0.10) | 0.36 | 0.56 | 328 |
| 1992 / 1992 (reconstructed, 9 months) | 1.10 (0.12) | 0.32 | 0.55 | 324 |
| 2001 / 2001 (reconstructed) | 1.39 (0.07) | 0.47 | 0.64 | 326 |
| 2012 / 2013 (VIIRS) | 1.38 (0.06) | 0.60 | 0.72 | 329 |
| 2012 / 2012 (VIIRS, 9 months) | 1.44 (0.08) | 0.58 | 0.71 | 328 |
| 2024 / 2024 (VIIRS) | 1.23 (0.04) | 0.73 | 0.79 | 339 |

- The fit doubles between the 1990s and 2024: population explains between a third and a half of the
  cross-municipal variance in light in the reconstructed years, and three quarters in 2024.
- The elasticity is above one. Light rises more than proportionally with population, as expected when
  bigger places are also richer and better electrified.
- The residuals are spatially clustered: their Moran's I is 0.26–0.45 (p = 0.001, the smallest attainable
  with 999 permutations; A4). The Conley standard errors are 0.89–1.25 times the province-clustered ones,
  so the conclusion does not depend on the error model.

**A2. Net of size, light still ranks development.** Partial correlations with each benchmark, controlling
for ln population and ln area, for light per census person (`lpc`) and the population-weighted mean
(`lpw`), in 2001, 2012 (light 2013) and 2024:

| benchmark | partial r, range over the years and both measures |
|---|---|
| household electricity access | 0.46 to 0.62 |
| asset index | 0.56 to 0.70 |
| asset index without TV, an electric appliance | 0.55 to 0.70 |
| Atlas: multidimensional poverty (2012, 2024) | −0.53 to −0.50 |
| Atlas: unsatisfied basic needs (2012, 2024) | −0.69 to −0.55 |
| Atlas: literacy (2012, 2024) | 0.31 to 0.41 |

Every one of these 30 tests has a Holm-adjusted p below 0.001; the largest is 0.0003 (literacy in 2024,
light per person). The exception is the Atlas density of mobile base stations: 0.27 and 0.31 in 2012, but
in 2024 only 0.15 for light per person (Holm p 0.018) and 0.03 for the weighted mean (p 0.63).

**A3. Light matches metered electricity use in levels.** Residential electricity consumption per person
comes from the meter database, independent of the census and of satellites. It is regressed in logs on
light per person and on the weighted mean, in the meters' own years:

| | light per person: elasticity (SE), R², Spearman | weighted mean: elasticity (SE), R², Spearman |
|---|---|---|
| 2016 | 0.51 (0.06), 0.26, 0.62 | 0.42 (0.04), 0.32, 0.67 |
| 2024 | 0.59 (0.10), 0.15, 0.42 | 0.41 (0.05), 0.21, 0.50 |
| change 2016→2024 | 0.15 (0.10), p 0.12, R² 0.01 | 0.20 (0.12), p 0.09, R² 0.02 |

**So levels are credible as a cross-sectional proxy:** of size, and net of size of development. They are
clearly better in the VIIRS era than in the reconstruction. But the **change** in metered consumption
over 2016→2024 is not predicted by the change in light, a first sign of what §B finds."""

N['sB'] = """## B. Growth within the VIIRS era

**B1. Unit growth carries real but weak signal.** Here the change in light from 2013 to 2024 meets the
change in each benchmark from 2012 to 2024. Controls are the benchmark's initial level, initial light per
person, ln population and ln area; 329 units:

| benchmark change | light per person: partial r [95 % CI], Holm p | weighted mean: partial r [95 % CI], Holm p |
|---|---|---|
| asset index | 0.21 [0.11, 0.31], 0.0006 | 0.22 [0.01, 0.43], 0.22 |
| unsatisfied basic needs | −0.19 [−0.31, −0.08], 0.009 | −0.18 [−0.38, 0.01], 0.32 |
| electricity access | 0.10 [−0.04, 0.23], 0.46 | 0.14 [−0.01, 0.30], 0.32 |
| multidimensional poverty | −0.05, 0.86 | −0.04, 0.86 |
| ln population | −0.18, 0.11 (mechanical: population is the denominator) | 0.21 [0.07, 0.35], 0.03 |

The signs are right wherever the test has power, but the correlations are about 0.2. With province-
clustered errors only light per person clears Holm, against assets and unsatisfied basic needs; the
weighted mean's intervals are wide.

**B1b. On fitted trends the signal is no stronger** (not pre-registered; v3.0 cold read). An endpoint
difference spans the January 2017 step (B4). Here each unit's change is instead its 2013–2024 trend of
ln light, fitted with a dummy for 2017–2024, over the 328 units lit in every year. The correlations are of
the same size (|r| at most 0.21), and one test clears Holm: the weighted mean with the change in assets,
0.21 [0.08, 0.34], Holm p 0.016. Light per person with assets falls to 0.13 (Holm p 0.36), and the weighted
mean with unsatisfied basic needs is −0.17 (Holm p 0.07). **Which pairs reach significance depends on how
the change is measured; that growth carries a weak, right-signed signal does not.**

**B2. Department GDP cannot validate growth either way.** Department and year fixed effects, with the
nine departments as clusters. With nine clusters the usual standard errors over-reject, so the p-values
come from a wild-cluster restricted bootstrap (Webb weights, 9,999 draws):

| | 1993–2011: elasticity (SE), bootstrap p | 2013–2024: elasticity (SE), bootstrap p |
|---|---|---|
| GDP | 0.28 (0.15), 0.12 | 0.33 (0.26), 0.49 |
| non-extractive GDP | 0.10 (0.08), 0.51 | 0.16 (0.11), 0.44 |

Without the four gas-field units the 1993–2011 elasticity is 0.36 (0.16): significant at 5 % against
t(8) (p 0.048), not by the bootstrap (p 0.074). Positive and of the usual size, but nine departments
cannot separate it from zero.

**B3. Unit trends are precise, but nearly all positive.** Each unit's 2013–2024 log series gets a
Prais–Winsten trend with a pooled AR(1) coefficient, judged against t(10) critical values. The sample is
the 328 units lit in every year (the 15 dropped are dark in at least one year):

| | pooled AR(1) | significant | positive | median trend / residual SD |
|---|---|---|---|---|
| `ntl_sum_area` | 0.38 | 89 % | 97 % | 0.65 |
| `ntl_pw_mean` | 0.36 | 70 % | 91 % | 0.33 |

A common upward drift (B4, and LED retrofits, QUALITY L26) makes trends significant without making them
informative. So a significant trend shows precision, not validity; B1 is the validity test.

**B4. The January 2017 step.** Take the dimmest fifth of units by 2013–2016 mean lit radiance. Their
median Δln total light is **0.57 into 2017**, against −0.11 to 0.25 in every other year from 2014 to
2024. EOG's own fire-masked annual product, which does not pass through this panel's chain, steps by
0.70 in the same year. The step is upstream processing, not activity: control for `viirs_phase`, or start
dim units' VIIRS-era windows in 2017 (QUALITY L25).

The step also lifts dim pixels across the 0.4 nW lit threshold (§F), so **the lit measures step in every
unit**. Into 2017 the national lit share rises 41 % and the national lit mean falls 25 %, as newly lit dim
pixels enter it. The median unit's lit share rises 0.47 log points, against 0.07 in a typical year, and its
lit mean falls 0.18, against +0.01. The fall in the lit mean is smallest in the dimmest fifth (−0.01) and
largest in the two brightest (−0.25)."""

N['sAtlas'] = """## C. The SDSN Atlas: 2012, 2024 and the change

The owner's Geo Development Observatory of Bolivia (`geo4bolivia`) carries the *Atlas de los ODS en
Bolivia 2026* (SDSN Bolivia) for the same 343 units, at two points stored as 2012 and 2024. This section
tests the light measures against every Atlas indicator that measures the municipality itself, the same
way in 2012, in 2024 and for the change between them. There are 38 such indicators from the 2012 and
2024 censuses and 29 from administrative records. The Atlas's composite Sustainable Development Index
(IDS) is reported beside them. The design was written down before it ran (AUDIT §6.2, amendment 5):
- **Excluded:** the 7 satellite-based indicators; one built on an undocumented municipal GDP model; and
  6 modelled ones, whose municipal values vary only through urbanization or spread a department survey
  rate (`inputs/sdsn_atlas/README.md`).
- **Light** is averaged over each indicator's own reference years, within 2012–2024. For example, the
  electricity meters describe 2016 and 2024, and a three-year average uses its three years.
- **Levels:** the partial correlation net of ln census population and ln area, and the raw Spearman ρ.
- **Change:** the partial correlation of the indicator's change with the change in ln light, net of both
  starting levels, ln population and ln area.
- **Inference:** p-values from province-clustered regressions, with Holm within each comparison and light
  measure over the 67 indicators. Expected signs were fixed beforehand for 38 of them (+ better
  conditions, − deprivation), and none for the other 29.

**C1. Levels validate in both years; changes barely do.** For the 38 signed indicators (PW mean / light per
census person):

| | 2012 | 2024 | change 2012→2024 |
|---|---|---|---|
| expected sign | 37 / 37 | 35 / 34 | 27 / 34 |
| expected sign and Holm p < 0.05 | 27 / 30 | 29 / 30 | 4 / 5 |
| median sign-aligned partial r | 0.38 / 0.34 | 0.39 / 0.33 | 0.10 / 0.11 |

- No level association is significant with the wrong sign. One change is: children in the civil
  registry, −0.25 with the PW mean.
- **The census indicators carry most of the signal.** With the PW mean, 20 of 24 (2012) and 21 of 24
  (2024) have the expected sign and a significant association, median sign-aligned r 0.43 and 0.48. For
  the 14 administrative ones the counts are 7 and 8 (0.21 and 0.25).

**C2. The headline indicators** (PW mean; partial r, * Holm p < 0.05):

| indicator | 2012 | 2024 | change |
|---|---|---|---|
| IDS, the Atlas's composite | +0.53* | +0.49* | +0.08 |
| multidimensional poverty | −0.54* | −0.50* | +0.01 |
| unsatisfied basic needs | −0.61* | −0.69* | −0.25 |
| all three basic services | +0.32* | +0.38* | +0.19 |
| electricity coverage | +0.52* | +0.50* | +0.17 |
| metered kWh per person (2016, 2024) | +0.48* | +0.27* | +0.07 |
| energy poverty (2016, 2024) | −0.54* | −0.47* | −0.16 |
| literacy | +0.37* | +0.41* | −0.09 |
| years of education, women 25–35 | +0.53* | +0.56* | −0.10 |
| higher education, women | +0.55* | +0.64* | +0.18 |
| internet access | +0.44* | +0.62* | +0.32* |
| adequate housing | +0.53* | +0.57* | +0.20 |
| financial access points | +0.37* | +0.39* | +0.06 |

- **The IDS** correlates +0.53 (2012) and +0.49 (2024) with the PW mean net of size (Spearman 0.65 and
  0.56). Its change correlates only +0.08 (p 0.12), or +0.16 with light per person (p 0.0003).
- **Poverty, education and services** all rank with light in both years, but their changes rarely
  follow it.
  - The change in multidimensional poverty does not (+0.01).
  - That in unsatisfied basic needs does weakly: −0.25, significant only with light per person.
  - Changes in literacy, years of education and higher education do not (−0.10 to +0.18, none
    significant).
- **The changes that do follow light** are services and connectivity: internet (+0.32), solid-waste
  collection (+0.31), and municipal own revenue and spending on waste (+0.20 each). With light per
  person: adequate housing (+0.29), unsatisfied basic needs (−0.26) and basic services (+0.16).
- **Among the 29 indicators without an expected sign**, light marks urban labour markets: lower
  labour-force participation (−0.37 to −0.61), more young men outside work and school, and more tourism
  employment (C3).
- **Robustness (C5):** with 2013 light instead of 2012, the partial correlations move by a median 0.008
  (2012) and 0.009 (change). Every count in C1 is unchanged except one: with light per person, 33
  changes rather than 34 have the expected sign, and 4 rather than 5 are significant.
- **On fitted trends (C6; not pre-registered)**, the change in light is each unit's 2012–2024 trend with
  a dummy for 2017–2024. It does no better than the endpoints: 30 and 34 of the 38 signed indicators have
  the expected sign (PW mean, light per person), 4 and 1 are significant, and the median sign-aligned r is
  0.09 and 0.07.

**So the Atlas confirms, on independent data, what §A and §B found.** Levels are credible in 2012 and in
2024 alike. Changes over 2012→2024 carry a weak signal: right-signed for most indicators, but
distinguishable from zero only for a handful, mostly urban services and connectivity."""

N['sC'] = """## D. The long run, 1992–2024

**D1. In levels, the reconstruction against Chiovelli et al.'s (2026) harmonized DMSP series (`dmsp_like_econ`, D).**
Spearman correlations with the census benchmarks, using light in 1993 (for the 1992 census) and in 2001:

| | reconstruction | D |
|---|---|---|
| population, 1993 / 2001 | 0.60 / 0.68 | 0.51 / 0.63 |
| electricity access, 1993 / 2001 | 0.60 / 0.65 | 0.68 / 0.69 |
| asset index, 2001 | 0.74 | 0.75 |

D sees nothing in 213 units in 1993 and in 181 in 2001. There the reconstruction still ranks population
(0.43, 0.38), but barely ranks electricity (0.17, 0.12) or assets (0.24): in DMSP's dark units its light
follows where people live more than whether they have electricity.

**D2. Changes in the 1990s track nothing.** The change in light from 1993 to 2001 is set against the
census change from 1992 to 2001:

| census change | reconstruction: partial r [CI] | D: partial r [CI] |
|---|---|---|
| Δ ln population | −0.04 [−0.13, 0.06] (322 units) | 0.06 [−0.11, 0.22] (123) |
| Δ electricity access | 0.11 [−0.05, 0.26], p 0.18 | −0.13 [−0.39, 0.13], p 0.33 |

**D3. No bridge across the seam survives its tests** (`bolivia343_seam_bridge_tests.json`). The mapping
from D to VIIRS fitted in 2013 predicts 2012 on held-out units (R² 0.79, slope 0.94: T1 passes). But no
candidate bridge improves the cross-seam correlation with census changes (T2 fails for all three), and
none can reach the dimmest fifth of units, where the seam is largest: D is zero there in 2013. **The
panel ships no bridge** (DECISIONS D37).

**D4. The gas-field units dominate the early 1990s.** The four gas-field units (AUDIT §6.3, R1) hold 26 %
of national light in 1992, 41 % in 1993 and 44 % in 1994, and less than 9 % from 2003 on. National light
grows 0.40 log points into 1993, but 0.17 without them. Nationally, the light on pixels without
residents is 32–38 % of all light in 1992–1994, 7 % in 2012 and 14 % in 2024 (`nonres_share`).

**So the long run is two series, not one.** Use within-era windows, or era × unit effects, and never
difference a level across 2011→2012. Reconstructed-era levels rank population better than DMSP
does, and electricity a little worse. Its changes in the 1990s are unvalidated, and in 1992–1994 they are
dominated by gas flaring."""

N['sD'] = """## E. Light per person and poverty

**E1. Light per census person ranks poverty and assets, net of urbanization.** Partial correlations of
ln(light / census population) with each benchmark, controlling for the urban share and ln area:

| | multidimensional poverty | unsatisfied basic needs | asset index |
|---|---|---|---|
| 2012 (light 2013) | −0.41 | −0.41 | 0.44 |
| 2024 | −0.41 | −0.49 | 0.51 |

All six have a Holm-adjusted p below 1e-6 (province-clustered).

**E2. The weight's night-light covariate leaves ranks intact.** WorldPop R2025A uses night lights among
its covariates; GHS-POP does not. Both weights are applied on their native grids (diagnostic D4):

| | 2001 | 2013 | 2024 |
|---|---|---|---|
| Spearman of the two weighted means | 0.99 | 0.99 | 0.98 |
| median ratio, GHS-POP / WorldPop | 1.28 | 1.40 | 1.40 |

The two weights rank units almost identically. But GHS-POP puts people in brighter places, so its
weighted mean is about 40 % higher in the VIIRS years. **Compare `ntl_pw_mean` across units and over
time, not as an absolute level** (QUALITY L06). For light per person use census population
(`ntl_pc_census`): WorldPop's unit totals are off by −46 % to +48 % at the department level (METHODS
§5.5)."""

N['sE'] = """## F. Measurement: the lit threshold, and fires

**F1. The VIIRS detection floor rises in steps.** The table gives the share of lit pixel-equivalents at
or below each candidate threshold T, by year (diagnostic D1); it is the pre-registered sensitivity table
for T:

| years | at or below 0.1 nW | at or below 0.4 nW |
|---|---|---|
| 1992–2011 (reconstructed) | 36–47 % | 69–78 % |
| 2012–2016 (VIIRS) | 1.6–12 % | 51–54 % |
| 2017–2024 (VIIRS) | at most 0.02 % | 18–40 % (18 % in 2024) |

At or below 0.1 nW there is essentially no VIIRS light from 2017 on, the year of the step in B4. Counting a
pixel as lit only above **T = 0.4 nW** (DECISIONS D29) gives "lit" one meaning in every year: no pixel
counts as lit at a radiance that another year could not detect. It does not remove the January 2017 step,
which lifts dim pixels across T: the lit share and the lit mean step in every unit (B4), where under
v2.1's "any positive radiance" the median unit's lit share did not (+0.04, against +0.05 in a typical
year). Totals and the weighted mean keep all positive light, because the light below T still predicts
the benchmarks (D30).

**F2. Fires are not material.** VIIRS night-time fire detections, dilated by one light pixel, carry a
night-fire excess of 0.15–0.67 % of national light per year (2012–2024). Where it is large it marks gas
fields: Huacaya (Chuquisaca, the Chaco) 92 % of its light in 2019, Lagunillas 51 % (2016), Entre Ríos
(Tarija) 46 % (2019). Both the excess and the light are measured on the light grid, as `fire_excess_share`
is. No mask is applied (D31); `fire_excess_share` ships for unit-level screening."""

N['sF'] = """## G. Summary: what is credible, and for what

| use | recommended variables | verdict | evidence | how to use it |
|---|---|---|---|---|
| **cross-section levels, VIIRS era** | `ntl_sum_area`; `ntl_pw_mean`; light per census person | **credible** | R² 0.60 (2013) and 0.73 (2024) against population; net of size, partial r 0.46–0.70 with electricity and assets, and −0.69 to −0.50 with poverty; metered kWh per person, Spearman 0.42–0.67; the Atlas: 35 of 38 signed indicators with the expected sign in 2024, 29 significant (C1) | cluster by province or use Conley SEs: residuals are spatially clustered |
| cross-section levels, 1992–2011 | the same | **loose** | R² 0.32–0.47; where DMSP sees no light, electricity barely ranked (D1) | prefer 1993 to 1992 |
| **unit growth, VIIRS era** | trends of `ntl_sum_area`, `ntl_pw_mean` | **precise, weakly validated** | partial r ≈ 0.2 with Δ assets and Δ unmet needs, significant (clustered, Holm) for only one or two pairs, which differ between endpoints and fitted trends (B1, B1b); 89 % of trends significant but 97 % positive; metered-consumption change not predicted; the Atlas's changes: 27 of 38 with the expected sign, 4 significant (C1), no better on trends (C6) | fitted trends with a `viirs_phase` step, never endpoints; or use 2017–2024 for dim units; never the lit share or lit mean across 2016→2017 |
| unit growth, 1992–2011 | the same | **unvalidated** | changes track neither census population nor electricity (D2); gas flaring dominates 1992–1994 | start in 1993; drop or flag the gas-field units (`flag_light_pc10`) |
| growth across 2011→2012 | none | **not credible** | no bridge passes (D3); brightness-dependent jumps | within-era windows, or era × unit effects |
| department growth | Σ `ntl_sum_area` | **not testable** with nine departments | bootstrap p 0.12–0.51 | report, do not rely on it |
| light per person, poverty | `ntl_pc_census`; `ntl_pw_mean` | **credible in levels** | partial r −0.49 to −0.41 with poverty, 0.44–0.51 with assets, net of urbanization | census population, never WorldPop, as the denominator |

**Pre-registered checks that were not run** (AUDIT §6.2 PR8, deviation log):
- the fixed-b HAC check of the unit trends;
- the drift check on bright pixels that are stable in time. It needs pixel-level data that no diagnostic
  exported, and no lit site in Bolivia is known to be stable (city centres changed lamps, QUALITY L26;
  flares vary). B4's comparison with EOG's independent product is the external check that stands in for
  it.

`METHODS.md` §5 reports these results in paper form."""

json.dump(N, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(N))
