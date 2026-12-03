"""Writes the markdown narrative of bolivia343_dmsplike_space_time_anomalies.ipynb as JSON (keys = the md()
keys of build_anomaly_notebook.py). A fork of the VIIRS-like panel's narrative (version 3.1).

Every number below was read from an executed run of the notebook on the DMSP-like panel, version 1.0
(2026-12-03); none comes from anywhere else (house rule: the narrative is written after the outputs). Each
number that matters becomes a claim of verify_bolivia343_dmsplike_claims.py.
Usage: python anomaly_notebook_narrative.py <out.json>
"""
import json
import sys

N = {}

N['title'] = """# Bolivia's 343 municipalities at night, DMSP-like, 1992–2024: space-time dynamics and anomalies

**Data.** The panel (version 1.0) built by
[`ntl-popweighted-bolivia-adm3-dmsp-like.js`](ntl-popweighted-bolivia-adm3-dmsp-like.js) is in
`dmsp-like-via-bolivia343-boundaries/`:
- `ntl_popw_bolivia343_dmsplike_annual_panel.csv`: 343 municipalities / TIOCs × 33 years = 11,319 rows;
- the unit boundaries `ntl_popw_bolivia343_annual_boundaries.geojson`, copied unchanged from the
  VIIRS-like panel.

The light source is the harmonized DMSP-like series of Chiovelli, Michalopoulos, Papaioannou and Regan
(2026), the `bloomtopcode_fix` file of their Zenodo release
([`docs/chiovelli2026.md`](docs/chiovelli2026.md), §1). Its values are **digital numbers (DN)**, not
radiance. Two instruments stand behind it:
- **1992–2013 are DMSP-OLS** annual composites (Li et al. 2020's inter-calibrated series), with blooming
  removed and top-coded pixels (DN ≥ 55) replaced by draws from a fitted distribution, assigned by rank.
- **2014–2024 are VIIRS** (EOG's annual VNL v2) turned into DMSP-like values by an extremely randomised
  trees model trained on 2013.

There is no partial year. A pixel is **lit when its DN is above 0**.

**What this notebook does.** It runs in four steps:
1. It checks the delivered files.
2. It examines the two irregularities that the audit tests under frozen rules (AUDIT.md PT1–PT3): the
   switch of instrument at 2013→2014, and the 2009–2010 pair.
3. It describes how light moved across space and time: maps, spatial autocorrelation and distribution
   dynamics.
4. It hunts for anomalies in every municipality's time series with the VIIRS-like notebook's detectors,
   unchanged: one-year spikes and dips, level shifts and trend changes, and municipalities that behave
   unlike their neighbours.

Every flag is written to `dmsp-like-via-bolivia343-boundaries/bolivia343_dmsplike_anomalies.csv`,
together with the context that might explain it away.

**Three windows, side by side.** Each dynamic is computed on:
- the full 1992–2024 span;
- the DMSP years, 1992–2013;
- the VIIRS-derived years, 2014–2024.

A conclusion that holds only in the full window, and in neither era alone, is probably about the switch
of instrument, not about Bolivia.

**Re-running.** Run all cells with any Python that has pandas, geopandas (+ pyogrio), libpysal, esda,
giddy, mapclassify, seaborn and `ruptures`. It takes about a minute. Every number quoted in the prose was
read from these outputs on 2026-12-03. Permutation tests are seeded (`SEED`), so a re-run reproduces them.

| § | content |
|---|---|
| 0 | load + delivered-file checks; the four measures |
| 1 | data-artifact checks: coverage, dark units, **the switch**, **the 2009–2010 pair** |
| 2 | aggregate trends: nation, departments, largest cities |
| 3 | maps over time and change maps |
| 4 | spatial autocorrelation: Moran's I, LISA |
| 5 | distribution dynamics: σ-convergence, densities, rank mobility, Markov chains |
| 6 | temporal anomalies: spikes/dips, level shifts and trend changes |
| 7 | spatial outliers |
| 8 | the three windows compared |
| 9 | the anomaly table and the most corroborated candidates |
| 10 | summary |"""

N['s0'] = """## 0. Load the delivered files, and check them before trusting them

Earth Engine exports fail silently more often than they fail loudly (the VIIRS-like delivery once came
back with `"geometry": null` on every boundary feature). So nothing below runs until the files pass a set
of hard checks:
- the exact column list (the script's 28 output columns);
- the 343 × 33 balance;
- unique keys;
- `ine_mun_id` surviving as text with its leading zero;
- a constant population per unit;
- blanks exactly where they are licensed;
- a geometry on every boundary feature.

All pass. The boundary file, copied from the VIIRS-like panel, carries this panel's `Population` and areas
to within 2.5 × 10⁻¹⁶ (the same weight, on the same grid), and its geometry reproduces the source's
equal-area area to 3.4 × 10⁻⁵. The fixed 2024 weight totals 12,326,589 people."""

N['s0b'] = """### The measures analysed, and one transform for all of them

| measure | what it describes |
|---|---|
| `PWMean_NTL` | how bright it is **where people live** (population-weighted mean DN, all positive light) |
| `SumPC_NTL` | total light per person, `Sum_NTL` ÷ **census** population interpolated between the four censuses. The interpolation is smooth, so its one-year anomalies are `Sum_NTL`'s |
| `Mean_NTL` | how bright the **lit land** is: the light of pixels with DN > 0 ÷ their coverage-weighted count |
| `LitShare` | how much of the land is lit, `N_LitW / N_ValidW`, with lit = DN > 0 |

All four are analysed as `log(x + ε)`, with ε one tenth of the measure's median positive value (0.133 DN
for `PWMean_NTL`). Well above ε this is an ordinary log, so a change of 0.22 means +25 % whatever the
measure. Near zero it keeps a dark unit's first lit pixel from becoming an infinite jump. The common
transform is what makes one threshold ("at least a 25 % move") mean the same thing in all four columns.

**This series is mostly dark at the median.** The median unit-year has a population-weighted mean of
0.083 DN and a lit share of 0.0017; `Mean_NTL` exists in only 6,428 of the 11,319 unit-years. ε is pooled
over both eras, and in 1992–2013 60 % of `PWMean_NTL` unit-years sit *below* it (37 % in 2014–2024),
where the transform flattens growth. That is harmless for the anomaly detectors, which want exactly that
damping near zero, but it biases growth rates and convergence slopes. §5 therefore repeats every growth
and convergence statement on **pure logs**."""

N['s1'] = """## 1. Data-artifact checks

**Coverage is complete.** `PWObsShare` is 1 in every unit-year, and every unit has at least 29 observed
30″ light pixels. So no blank in this panel comes from missing observations.

**Darkness is common, and it is DMSP's.** With lit = DN > 0, "no lit pixel" and "no light at all" are
almost the same set:
- **no light at all** (`Sum_NTL = 0`): 253 municipalities in at least one year, 4,876 unit-years, 3,828 of
  them in the DMSP years. The count of dark units falls from 247 in 1992 to 55 in 2024.
- **no lit pixel** (`N_Lit = 0`, `Mean_NTL` blank): 253 municipalities, 4,891 unit-years (3,832 in the
  DMSP years); the few extra unit-years are slivers of lit pixels that the 93 m sub-grid assigns to a unit.

The units dark longest are dark in all 33 years (the table lists twelve), among them Entre Ríos
(Cochabamba), with 36,095 people under the 2024 weight. The blooming correction removes light that spilled from bright pixels
onto dim ones, so dispersed rural populations read zero here.

Near zero, log changes explode. So a flag within a year of a zero is tagged `dark/zero` below."""

N['s1b'] = """### The 2013 → 2014 switch of instrument

Total light = (lit area) × (mean lit DN), exactly, because lit means DN > 0. A real change in activity
moves the **total**. A change in how an instrument separates lit from unlit pixels moves the two factors
in **opposite directions** and leaves the total almost untouched. That opposite-sign signature is
measurable:

| national, 2013 → 2014 | Δlog |
|---|---|
| lit share | +0.236 |
| mean lit DN | −0.233 |
| **total light** | **+0.002** |
| population-weighted DN | −0.074 |

The switch is a pure composition shift: the VIIRS-derived values light up dim pixels that DMSP left dark,
and the mean of the lit land falls by as much. It is the **third** largest composition shift of the 32
transitions. The two larger ones are inside the DMSP era: **2004** (lit share +0.378, mean lit DN −0.361,
total +0.017) and **1993** (lit share +0.643, mean lit DN −0.305, total +0.337), followed by 2005, 2007,
2002 and 2017.

**Unit by unit.** The median unit is dark in most years, so its year-on-year change is 0 for
`PWMean_NTL`, `SumPC_NTL` and `LitShare` in most transitions: their ranks tie and their robust z is
undefined (blank). `Mean_NTL`, which exists only where there is light, shows the switch plainly: the change
into 2014 is the **largest of all 32** (robust z −10.8), and the change into 2010 the third (z 5.4).

**Who the switch hits.** By 2013 brightness, the fourth fifth's median `Mean_NTL` falls 0.305 into 2014
and its lit share rises 0.287; the brightest fifth falls 0.326 and rises 0.203, and its population-weighted
mean falls 0.195. In a typical year those fifths move between +0.022 and +0.057. The dimmest two fifths
are dark at the median in both years. The middle fifth moves little in light (+0.026 in the weighted mean,
+0.001 per person), while its lit share rises 0.135. AUDIT.md PT1 tests whether a lit threshold removes the switch, and
PT2 whether a bridge can; this section only describes the pattern."""

N['s1c'] = """### The 2009–2010 pair

Nationally, around 2009:

| national | into 2008 | into 2009 | into 2010 | into 2011 | into 2012 |
|---|---|---|---|---|---|
| Δlog total light | −0.069 | −0.072 | **+0.339** | +0.159 | +0.149 |
| Δlog population-weighted DN | −0.058 | −0.159 | **+0.341** | +0.269 | +0.217 |

The 2009 dip is small; the rise into 2010 is the event. By 2008 brightness, the two brightest fifths barely
move into 2009 (`PWMean_NTL` −0.007 and +0.021), then rise **0.249 and 0.243** into 2010, against 0.058 and
0.074 in a typical DMSP year, and do not fall back into 2011 (+0.070 and +0.053). Light per person does the
same on a larger scale (+0.317 and +0.330 into 2010). So the pattern looks like a **step up in 2010**
rather than a one-year dip in 2009; whether it is an artifact, and whether it can be fixed, is AUDIT.md
PT3's question, under frozen rules."""

N['s2'] = """## 2. Aggregate trends: the context every anomaly is judged against

**National.** Total light grows ninefold over the panel: 39,699 DN·pixels in 1992, 120,244 in 2000,
215,040 in 2013, 215,558 in 2014 (the switch), 301,453 in 2019 and 361,091 in 2024. It falls in 2008 and
2009 (116,367 and 108,270) and jumps in 2010 (152,028). The population-weighted DN rises from 13.1 (1992)
to 56.9 (2013), dips to 52.9 at the switch, and reaches 72.7 in 2024. The national lit share stays small
(0.002 in 1992, 0.027 in 2024): most of Bolivia's land is dark.

**Departments.** Department growth of the population-weighted DN (Δlog):
- within the DMSP years, 1992 → 2013: from 0.948 (Chuquisaca) to 3.530 (Pando);
- within the VIIRS-derived years, 2014 → 2024: from 0.083 (Santa Cruz) to 0.797 (Potosí);
- across the switch, 2013 → 2014: from −0.287 (Beni) to +0.137 (Chuquisaca), four departments within
  ±0.006 (Potosí, Oruro, Tarija, Santa Cruz).

The switch therefore also moves department levels, unevenly: Beni, Pando, Cochabamba and La Paz drop at
it. The ten most populous municipalities are plotted unit by unit."""

N['s3'] = """## 3. Maps over time

Small multiples of each measure in six years (1992, 2000, 2008, 2013, 2018, 2024), and change maps within
each era (1992 → 2013, 2014 → 2024) and across the switch itself (2013 → 2014), the composition shift of
§1 mapped unit by unit. The maps are for looking; the numbers are in the other sections."""

N['s4'] = """## 4. Spatial autocorrelation

Global Moran's I per year on queen contiguity (Coipasa, the one island, attached to its nearest
neighbour; 5.52 neighbours on average), row-standardised, 999 permutations. Every measure is positively
autocorrelated in every year (largest permutation p 0.001).
- `PWMean_NTL`: 0.268 in 1992, 0.379 in 2013, 0.380 in 2014, 0.355 in 2024. It rises within the DMSP years
  (+0.0051 per year) and falls slightly within the VIIRS-derived years (−0.0018 per year, §8).
- `LitShare` is the most clustered (0.403 in 1992, 0.511 in 2024).
- The switch does not move it: 0.379 → 0.380 for `PWMean_NTL`.

LISA (population-weighted DN): the high-high clusters grow from 20 units in 1992 to 44 in 2013 and 37 in
2024, and the low-low clusters from 2 to 35 and 37."""

N['s5'] = """## 5. Distribution dynamics

**σ-convergence depends on the transform, because darkness does.** On `log(x + ε)`, the cross-unit SD of
`PWMean_NTL` rises from 1.194 (1992) to 1.912 (2013), then stays flat (1.851 in 2014, 1.861 in 2024): dark
units stay at ε while lit ones grow. On **pure logs** (lit units only) it falls, from 2.818 to 2.556 and
then from 2.350 to 2.221. The window trends (§8) say the same: +0.0221 per year on log(x + ε) but −0.0016 on
pure logs in the DMSP years; −0.0001 and −0.0062 in the VIIRS-derived years.

**β-convergence among lit units.** On pure logs, the convergence slope of `PWMean_NTL` is −0.0236 within
the DMSP years (94 units lit at both ends) and −0.0259 within the VIIRS-derived years (205 units), and the
median unit grows 0.1165 and 0.0757 log points per year. On log(x + ε) the DMSP-era slope turns positive
(+0.0120): the flattening of §0b.

**Ranks are stable, and the switch is not the least stable year.** Kendall's τ of `PWMean_NTL` is 0.866
across the switch (2013 vs 2014) and 0.896 across 2009 (2008 vs 2010). The least stable consecutive pair, in
every measure, is 1992 → 1993 (0.796 for `PWMean_NTL`). Over a whole era τ is 0.652 (1992 vs 2013) and
0.787 (2014 vs 2024).

**Markov chains** (quintiles relative to each year's mean): persistence of `PWMean_NTL` is 0.694 in the
DMSP years and 0.899 in the VIIRS-derived years. In the DMSP years the top quintile keeps its place only
47 % of the time (0.471), dropping to the fourth half of the time; in the VIIRS-derived years 97 % (0.974).
The spatial Markov tests reject spatial independence of transitions in both eras (LR p 0.0000 and
0.0165)."""

N['s6'] = """## 6. Temporal anomalies, unit by unit

The detectors are the VIIRS-like notebook's, unchanged (AUDIT.md §1.5):
- **Spikes and dips:** a one-year reversal of at least 25 % whose distance from its neighbours' midpoint
  exceeds 5 robust standard deviations of the **era's** one-year wobble.
- **Level shifts and trend changes:** PELT on a piecewise-linear model with a penalty of 6 σ² log T, a
  jump of at least 25 % or a slope change of at least 0.08 per year, segments of at least three years.

**Context tags** explain a flag away before it is called a candidate:
- `switch`: the flag falls in 2013–2015, around the change of instrument;
- `sensor-2009`: it falls in 2008–2011, around the 2009 dip and the 2010 rise;
- `system-step`: it falls in 2016–2018. The pre-registered VT-F test found the January 2017 step of EOG's
  VIIRS inputs in this series too, so `vnl_phase` ships and the tag applies;
- `dark/zero`, `low-signal` (median `N_Lit` below 25: 229 units over 1992–2024, 249 over 1992–2013 and 160
  over 2014–2024), `small-unit` (the smallest 10 % by area, at most 208 km²: 35 units) and `window-edge`.

**The DMSP years are two to three times noisier.** The noise scale of a one-year wobble is 0.205 in the
DMSP years and 0.079 in the VIIRS-derived years for `PWMean_NTL` (light per person 0.214 and 0.086;
`Mean_NTL` 0.144 and 0.062; `LitShare` 0.176 and 0.059). Each era is judged against its own scale. 808
spikes and dips are flagged, 1.90 % of the interior unit-year-measures.

**Breaks.** In the full window, 265 units carry 634 breaks in `PWMean_NTL`; 48 of them fall in 2014 and 52
in 2009 or 2010. Within the eras the counts are 298 breaks on 170 units (1992–2013, 38 of them in 2009 or
2010) and 168 on 149 units (2014–2024)."""

N['s7'] = """## 7. Spatial outliers

LISA high-low and low-high outliers in the 2024 level and in the change within each era (1992 → 2013,
2014 → 2024), and changes out of line with the neighbours' average change (|robust z| > 3.5 and at least
25 %), never across the switch: 160 flags on 97 units. Low-high outliers in the changes are the most
common type (36 in 1992 → 2013 and 41 in 2014 → 2024, over the four measures)."""

N['s8'] = """## 8. The three windows compared

| `PWMean_NTL` | 1992–2024 | 1992–2013 | 2014–2024 |
|---|---|---|---|
| mean Moran's I | 0.359 | 0.347 | 0.381 |
| Moran's I trend /yr | +0.0028 | +0.0051 | −0.0018 |
| σ trend /yr, log(x + ε) | +0.0154 | +0.0221 | −0.0001 |
| σ trend /yr, pure log | −0.0085 | −0.0016 | −0.0062 |
| share of units with a break | 0.773 | 0.496 | 0.434 |
| Markov persistence | 0.796 | 0.694 | 0.899 |
| spatial Markov LR p | 0.0000 | 0.0000 | 0.0165 |

What holds in both eras is about Bolivia: positive and fairly stable spatial clustering, convergence among
lit units on pure logs, and spatially dependent transitions.

**The break share is not a sign of the switch.** 77 % of the units carry a `PWMean_NTL` break over 1992–2024,
against 50 % and 43 % within the two eras, but the full window spans 33 years against 22 and 11. Compared
with the union of the era windows (235 units), only 30 units break in the full window alone. Their 65 breaks
spread over 1995–2022, and only 5 of those units break in 2013–2015 (the print below the table)."""

N['s9'] = """## 9. The anomaly table, and the most corroborated candidates

`bolivia343_dmsplike_anomalies.csv` holds **4,622 rows on 299 units**: 3,770 distinct flags (one per
unit, year, measure and kind of anomaly, whatever the window). Most are explained by context: rows carrying
`low-signal` 2,927, `dark/zero` 1,552, `window-edge` 899, `sensor-2009` 643, `small-unit` 570,
`system-step` 538 and `switch` 515 (a row can carry several tags). **723 rows remain candidates.**

**Corroboration** counts how many of the four measures flag the same unit within one year. Of the
candidate flags, 212 stand alone, 237 have a second measure, 193 a third and 81 all four; 564 fall in the
DMSP years and 159 in the VIIRS-derived years.

**The shortlist.** 132 units carry at least one candidate flag, and **56** carry one that three or more
measures corroborate, in either era (both are observations). The most corroborated, all at four measures,
are Laja (La Paz, 16 flags in the DMSP years), Vallegrande and San Miguel de Velasco (Santa Cruz), Nuestra
Señora de La Paz, Cuatro Cañadas, San Borja and Uyuni. These are the places to ground-truth first."""

N['s10'] = """## 10. Summary

1. **This series is dark at the median.** 247 units have no light at all in 1992 and 55 in 2024; the
   blooming correction leaves dispersed rural populations at zero. Pure logs and log(x + ε) therefore tell
   different growth stories, and §5 reports both.
2. **The 2013 → 2014 switch is a composition shift**: lit share +0.236, mean lit DN −0.233, total +0.002.
   It is the largest unit-level change in `Mean_NTL` of the 32, and it lowers bright units' lit mean and
   weighted mean while raising their lit share. Two DMSP-era shifts (2004, 1993) are larger nationally.
3. **2009–2010 looks like a step up in 2010** (+0.339 national total light), not a dip that reverses.
4. **What survives both eras:** positive spatial clustering (Moran's I 0.35–0.38 on average), convergence
   among lit units on pure logs, and spatially dependent transitions. The DMSP years are two to three times
   noisier than the VIIRS-derived years, and their top quintile is far less persistent.
5. **Anomalies:** 4,622 flag rows, 723 candidates, a shortlist of 56 units led by Laja, Vallegrande, Nuestra
   Señora de La Paz and San Miguel de Velasco.

*Caveats.*
- The weight is WorldPop 2024 applied to every year, so `PWMean_NTL` cannot see migration
  (`PWMeanTV_NTL`, 2015–2024, can).
- Thresholds (25 %, |z| > 5, the 6·σ²·log T penalty, the tags) are choices. They are stated in the first
  code cell, so loosening or tightening them is a one-line edit and a re-run.
- README §6 lists the measurement caveats of the panel itself."""

json.dump(N, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(N))
