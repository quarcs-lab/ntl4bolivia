"""Writes the markdown narrative of bolivia343_space_time_anomalies.ipynb as JSON (keys = the md() keys of
build_anomaly_notebook.py). Every number below was read from an executed run of the notebook on dataset
v3.0 (2026-12-02). Its headline counts are recomputed by verify_bolivia343_claims.py (claims ANOM-*); the
rest was checked against the printed outputs when it was written (QUALITY.md, L23). The v2.1 narrative is
in git history (commit 009576e).
Usage: python anomaly_notebook_narrative.py <out.json>
"""
import json
import sys

N = {}

N['title'] = """# Bolivia's 343 municipalities at night, 1992–2024: space-time dynamics and anomalies

**Data.** The panel (v3.0, 2026-12-02) built by
[`ntl-popweighted-bolivia-adm3-viirs-like.js`](ntl-popweighted-bolivia-adm3-viirs-like.js) is in
`viirs-like-via-bolivia343-boundaries/`:
- `ntl_popw_bolivia343_annual_panel.csv`: 343 municipalities / TIOCs × 33 years = 11,319 rows;
- the unit boundaries `ntl_popw_bolivia343_annual_boundaries.geojson`.

The light source is the annual VIIRS-like composite of Cheng et al. (2026), release v2
([`docs/cheng2026_mvnl_essd.md`](docs/cheng2026_mvnl_essd.md), §3.4). It has two eras:
- **1992–2011 are reconstructed.** Each year is the mean of the monthly images that a deep-learning
  super-resolution model (NightNet) produced from DMSP-OLS, calibrated to the 2013 VIIRS annual
  composite.
- **2012–2024 are VIIRS.** Each year is the mean of the Earth Observation Group's monthly VIIRS
  composites, gap-filled and outlier-capped. VIIRS monthly data begin in April 2012, so **2012 is an
  April–December mean**. So is **1992**, because the reconstruction's monthly DMSP inputs also begin in
  April (verified against the monthly asset: AUDIT.md, P2b). These are the two partial years.

**What changed in v3.0** (CHANGELOG 3.0), and matters here:
- a pixel counts as **lit only above 0.4 nW/cm²/sr**, the VIIRS detection floor. Total light and the
  population-weighted mean still keep all positive light.
- light is summed on WorldPop's 93 m grid, and the population weight stays where WorldPop puts it;
- light per person divides by **census** population, not by the fixed WorldPop weight;
- a new `system-step` tag marks flags within a year of the January 2017 step in the VIIRS inputs.

README §3–§6 has the full measurement story.

**What this notebook does.** It runs in four steps:
1. It checks the delivered files.
2. It tests the 2011→2012 seam.
3. It describes how light moved across space and time: maps, spatial autocorrelation and distribution
   dynamics.
4. It hunts for anomalies in every municipality's time series: one-year spikes and dips, level shifts
   and trend changes, and municipalities that behave unlike their neighbours.

Every flag is written to `viirs-like-via-bolivia343-boundaries/bolivia343_anomalies.csv`, together with
the context that might explain it away.

**Three windows, side by side.** Each dynamic is computed on:
- the full 1992–2024 span;
- the VIIRS era, 2012–2024, as the paper defines it;
- the full VIIRS years, 2013–2024, which also drop the partial year 2012.

A conclusion that holds only in the first is probably about the reconstruction, not about Bolivia.

**Re-running.** Run all cells with any Python that has pandas, geopandas (+ pyogrio), libpysal, esda,
giddy, mapclassify, seaborn and `ruptures`. It takes about two minutes. Every number quoted in the prose
below was read from these outputs on 2026-12-02. Permutation tests are seeded (`SEED`), so a re-run
reproduces them.

| § | content |
|---|---|
| 0 | load + delivered-file checks; the four measures |
| 1 | data-artifact checks: coverage, dark units, **the seam** |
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

Earth Engine exports fail silently more often than they fail loudly. This delivery is a live example:
its first GeoJSON came back with `"geometry": null` on every feature (README §7.5). So nothing below
runs until the files pass a set of hard checks:
- the exact column list;
- the 343 × 33 balance;
- unique keys;
- `ine_mun_id` surviving as text with its leading zero;
- a constant population per unit;
- blanks exactly where they are licensed;
- a geometry on every boundary feature.

The last lines confirm that the boundary file carries the same `Population` and areas as the panel.
They also confirm that its geometry reproduces the source's equal-area area."""

N['s0b'] = """### The measures analysed, and one transform for all of them

| measure | what it describes |
|---|---|
| `PWMean_NTL` | how bright it is **where people live** (population-weighted mean radiance, all positive light) |
| `SumPC_NTL` | total light per person, `Sum_NTL` ÷ **census** population interpolated between the four censuses (v3.0). The interpolation is smooth, so its one-year anomalies are `Sum_NTL`'s |
| `Mean_NTL` | how bright the **lit land** is: the light above 0.4 nW ÷ the coverage-weighted count of pixels above 0.4 nW (v3.0) |
| `LitShare` | how much of the land is lit, `N_LitW / N_ValidW`, with lit = above 0.4 nW (v3.0) |

All four are analysed as `log(x + ε)`, with ε one tenth of the measure's median positive value. Well
above ε this is an ordinary log, so a change of 0.22 means +25 % whatever the measure. Near zero it
keeps a dark unit's 0 → 0.001 from becoming an infinite jump. The common transform is what makes one
threshold ("at least a 25 % move") mean the same thing in all four columns.

**A caveat the v2.0 audit added.** ε is pooled over both eras, so it is sized for the brighter VIIRS
years. In 1992–2011, 40 % of `PWMean_NTL` unit-years sit *below* ε, where the transform flattens
growth. That is harmless for the anomaly detectors, which want exactly that damping near zero, but it
biases growth rates and convergence slopes. §5 therefore repeats every growth and convergence statement
on **pure logs**."""

N['s1'] = """## 1. Data-artifact checks

**Coverage is complete.** `PWObsShare` is 1 in every unit-year, which is expected of annual composites.
Every unit has at least 89 observed light pixels. So no blank in this panel comes from missing
observations.

**Two kinds of darkness.** v3.0 counts a pixel as lit only above 0.4 nW, so these no longer coincide:
- **no pixel above the threshold** (`N_Lit = 0`): 173 municipalities in at least one year, 2,394
  unit-years, 2,275 of them before 2012. They are exactly the 2,394 blank `Mean_NTL` cells: no lit pixel
  means no lit-pixel mean.
- **no light at all** (`Sum_NTL = 0`): 48 municipalities, 388 unit-years, 306 of them before 2012. Two
  Pando municipalities, Ingavi and Santos Mercado, are dark in 32 and 28 of 33 years, and four units are
  still dark in 2024.

Near zero, log changes explode. So a flag within a year of a zero is tagged `dark/zero` below, and
"zero" means the measure's own zero: no light at all for `PWMean_NTL` and `SumPC_NTL`, and no pixel above
the threshold for `Mean_NTL` and `LitShare`."""

N['s1b'] = """### The 2011 → 2012 seam

Light above the threshold = (number of lit pixels) × (their mean radiance), and total light adds the faint
light below it. A real change in activity moves the **total**. A change in how the source separates lit
from unlit pixels moves the two factors in **opposite directions** and leaves the total almost
untouched. That opposite-sign signature is measurable:

| national, 2011 → 2012 | Δlog | relative |
|---|---|---|
| lit share | −0.140 | −13 % |
| mean lit radiance | +0.226 | ×1.25 |
| **total light** | **+0.052** | **+5 %** |
| population-weighted radiance | +0.237 | +27 % |

**Under the 0.4 nW threshold the national signature of 2012 is modest.** It was lit share −48 % and
mean lit radiance ×2.0 when any positive pixel counted as lit (v2.x). Most of that was the reconstruction's
faint light below 0.4 nW. The 2012 composition shift (0.140) is now the fifth largest. The largest is
**2017** (0.282: lit share +41 %, mean lit radiance −25 %, total +6 %), the January 2017 step in the
VIIRS inputs (§B4 of the validation notebook), followed by 2004, 2005 and 2020.

**Unit by unit, 2012 is still the break.** The 2012 transition is the **largest of all 32** for
`PWMean_NTL` and `Mean_NTL` (median-change robust z = 26.6 and 5.5). It ranks 9th for `SumPC_NTL`, and
13th for `LitShare`, whose robust z is undefined: the median unit's lit share does not move in most
years.

**Who the seam hits.** In the table after the bar charts, the dimmest fifth of municipalities (by 2011
`PWMean_NTL`) jumps into 2012 by a median Δlog(x + ε) of 0.94 in `PWMean_NTL`, a ×2.6 brightening
(all 69 units; in pure logs only the 36 with light in both years count).
The brightest fifth moves 0.23, and in a typical year every fifth moves between 0.00 and 0.05. Light per
person does the same on a smaller scale: +0.50 for the dimmest fifth and −0.26 for the fourth, against
0.005–0.06 in a typical year (pure logs: +1.15 and −0.28, `METHODS.md` §5.3). The reconstruction spreads
faint light over many dim pixels, where VIIRS records fewer, brighter ones. So the seam distorts precisely
the small, dim, rural units that an anomaly hunt is most interested in, and **no measure bridges it for a
cross-section** (AUDIT.md, finding A1; the bridge tests of AUDIT §6.5 confirm it).

**Smaller national signals worth knowing:**
- **1993:** total light jumps +48 % into 1993 (83,906 → 124,623). The first year of the series is
  anomalously low, nationally and in the median unit: the median unit's total light rises 0.21 log
  points into 1993, against 0.04 in a typical reconstructed year (QUALITY.md L03).
- **2017:** the composition shift above, and a system-wide step in `Mean_NTL` (median-change z = −4.4).
- **2021:** a smaller opposite-sign shift (lit share +11 %, mean lit radiance −12 %, total −2 %).

Each shows up again in the break histograms of §6.

**2012 is also unusual on its own.** As a nine-month VIIRS year, it is flagged in §6 as a one-year
reversal in 129 unit-measures, 17 of them `LitShare` dips. That is the reason for the third window,
2013–2024. (1992 is the other nine-month year, but it is the first year of the series, so no one-year
reversal can be measured there.)"""

N['s2'] = """## 2. Aggregate trends: the context every anomaly is judged against

Nationally, total light rose ×2.56 over the reconstructed years (1992→2011), ×1.98 over the VIIRS era
(2012→2024) and ×1.74 over the full VIIRS years (2013→2024: 256,920 → 447,908). The VIIRS era has one
visible interruption: total light was flat in 2020 and fell 2 % in 2021. The population-weighted
radiance shows the same pattern (26.97 in 2019 → 24.86 in 2021), then recovers to 28.16 by 2024.

The department table (Δlog `PWMean_NTL`) tells a **catch-up story in the VIIRS era**, in both VIIRS
windows:

| | departments | Δlog 2012→2024 | Δlog 2013→2024 |
|---|---|---|---|
| fastest | Beni, Potosí, Oruro | 0.91, 0.73, 0.64 | 0.70, 0.69, 0.54 |
| slowest | Tarija, Santa Cruz | 0.25, 0.28 | 0.21, 0.10 |
| falling | Pando | −0.18 (about −16 %) | −0.27 (about −23 %) |

Pando is the one department where people's light fell in the VIIRS era. That fall is its capital
Cobija's (−20 % from 2012, −26 % from 2013) and Porvenir's: 9 of Pando's 15 municipalities brightened.

Where people live, the brightest places in 2024 are the highland cities: Potosí 83, El Alto 72, Oruro
71 nW/cm²/sr. Santa Cruz de la Sierra is 10th at 33. The large cities brighten smoothly; the anomalies
below live mostly in small, rural municipalities."""

N['s3'] = """## 3. Maps over time

Every map shares one colour scale across years, so colour changes are real changes. Years up to 2011
are labelled *reconstructed*.

- **2013 vs 2008:** the dim rural units brighten abruptly between these panels. That is the seam of §1,
  not a rural boom.
- **Change maps:** these are drawn **within** each era (1992→2011, 2012→2024 and 2013→2024), never
  across the seam, for exactly that reason. The two VIIRS rows look almost the same.

In the VIIRS era the departments that brighten most are those of §2 (Beni, Potosí, Oruro). Two
municipalities turn clearly blue:
- **Nueva Esperanza**, at Pando's northern tip, falls by about 90 % (Δlog(x + ε) −2.23 from 2013, −2.47
  from 2012). That is the largest fall in the country in both windows.
- **San Pablo** (Potosí) is next, at about −1.0 in both windows."""

N['s4'] = """## 4. Spatial autocorrelation

The neighbours are units that share a border (queen contiguity). Coipasa, which sits in its salt flat,
shares a border with no other unit, so it is attached to its nearest neighbour.

**Light is spatially clustered in every year, for every measure.** Every one of the 132 Moran's I
values has a permutation p ≤ 0.001.

| | 1992 | 2013 | 2024 |
|---|---|---|---|
| `PWMean_NTL` | 0.260 | 0.340 | 0.297 |
| `SumPC_NTL` | 0.355 | 0.466 | 0.438 |
| `LitShare` | 0.39 | 0.61 | 0.67 |

Clustering rose through the reconstruction. In the VIIRS era it **eased for the two population
measures**, which is consistent with the catch-up of §2, and kept rising for `LitShare`: lit land comes
in contiguous blocks.

The LISA maps locate the clusters. For `PWMean_NTL`, bright-near-bright (HH) units numbered 28 in 1992,
45 in 2013 and 32 in 2024, while dark-near-dark (LL) units went from 27 to 35 to 36.

Units that differ from their own neighbourhood feed the spatial-outlier list in §7. In 2024, for
`PWMean_NTL`:
- **bright among dim (HL):** the northern Beni towns Riberalta and Guayaramerín; Sena, Vallegrande,
  Mizque, Quime, Nazacara de Pacajes and Curahuara de Carangas;
- **dim among bright (LH):** Charagua, the vast Chaco municipality beside Santa Cruz; Villa Tunari,
  Yunchará, San Javier, Pazña, Chaquí and El Choro."""

N['s5'] = """## 5. Distribution dynamics

**σ-convergence has a hump.**

| | 1992 | 2011 | 2013 | 2024 |
|---|---|---|---|---|
| SD of `log(PWMean_NTL + ε)` | 1.41 | 1.79 | 1.63 | 1.44 |
| SD of `log(SumPC_NTL + ε)` | 1.30 | 1.33 | 1.20 | 0.90 |

On this scale, divergence through the reconstructed years is followed by convergence in the VIIRS
years, and a single linear trend over 1992–2024 (§8) reports "mild convergence" and hides both.

**But the hump is partly the transform (robustness table below).** On pure logs (units with positive
light at both ends of a window):

| `PWMean_NTL` | log(x + ε) | pure log |
|---|---|---|
| β-convergence slope, 1992→2011 (per year) | **+0.007** (divergence) | **−0.016** (convergence) |
| β-convergence slope, 2013→2024 | −0.017 | −0.030 |
| median growth per year, 1992→2011 | 0.044 | 0.076 |
| σ, 1992 → 2011 → 2013 → 2024 | 1.41 → 1.79 → 1.63 → 1.44 | 3.54 → 3.26 → 1.87 → 1.49 |

So the 1990s "divergence" is the pooled ε compressing the growth of dim units, 40 % of whose values sit
below it. In pure logs dispersion falls in **both** eras, and VIIRS-era convergence is nearly twice as
fast as the ε scale says. The sign of the reconstructed-era slope therefore depends on the transform,
which is one more reason to treat 1992–2011 dynamics with caution. The pure-log sample drops
unit-years with zero light, which are concentrated in the 1990s, so neither scale is free of choices.
The Stata panel ships both (`ln_*` and `lnp_*`). (`METHODS.md` §5.4 restates the comparison on
1993→2011, the same units on both scales.)

**Ranks are sticky, and least sticky at the seam.** Kendall's τ between consecutive years is lowest
**in 2012 (2011 vs 2012) for all four measures**. The seam reshuffles ranks more than any real year
does. Within the VIIRS era, τ for `PWMean_NTL` is 0.75 (2012 vs 2024) and 0.76 (2013 vs 2024); for
`LitShare` it is 0.73 and 0.76.

**Markov chains** (quintiles of each year's light relative to the cross-unit mean):
- Persistence is high and rises when the reconstruction is dropped. For `PWMean_NTL` the mean diagonal
  goes 0.854 (1992–2024) → 0.886 (2012–2024) → 0.887 (2013–2024), and the chance of staying in the
  top quintile 0.928 → 0.955 → 0.955.
- Whether a unit's **neighbours** shape its transitions (spatial Markov LR test) depends on the measure.
  For `SumPC_NTL` they do in all three windows (p < 0.0001). For `PWMean_NTL` they do over 1992–2024
  (p < 0.0001) but **not within the VIIRS era (p = 0.28 over 2012–2024, 0.21 over 2013–2024)**.

So "neighbourhood shapes where you go next" is robust for light per person. For people's brightness, it
rests on the reconstruction."""

N['s6'] = """## 6. Temporal anomalies, unit by unit

There are two detectors, and both report effects in Δlog.

**One-year spikes and dips.** A year qualifies only if:
- it lies on the far side of **both** neighbours (up-then-down, or down-then-up);
- its distance from their midpoint is at least a 25 % move;
- that distance is more than 5 robust standard deviations of the **panel-wide** one-year wobble.

The wobble is measured separately per era, because the reconstructed years are much noisier: their
noise scale is 0.147–0.212 against 0.083–0.098 for VIIRS. The VIIRS scale is estimated on the full
years 2013–2024 and applied to 2012 too, because 2012 is VIIRS. The threshold is 5, not the usual 3.5,
because the tails are heavy: at 3.5 about 5 % of all unit-years qualify, which is not "anomalous". At 5
the detector flags 674 spikes/dips, **1.6 %** of interior unit-year-measures. 129 of them fall in 2012
(§1), and all carry the `seam` tag.

**Level shifts and trend changes.** `ruptures` PELT fits each unit's series as piecewise-linear
segments of at least 3 years. The penalty is 6·σ²·log T, where σ is the larger of the unit's own noise
and the panel's (a smooth unit cannot over-segment). A break is reported only if the level jumps by at
least 25 %, or the trend changes by at least 0.08 per year.

**What the break histograms say:**
- **Full window:** 2012 towers over every other year. It holds 179 of 634 `PWMean_NTL` breaks and 133
  of 570 `LitShare` breaks. That is the seam again, now unit by unit, and it is why 68–94 % of units
  "have a break" over 1992–2024 but only 33–50 % do over 2012–2024 and 27–43 % over 2013–2024.
- **VIIRS windows, the first bar:** the `PWMean_NTL` pile-ups at 2015 (2012–2024: 45 breaks) and 2016
  (2013–2024: 54) are **edge effects**. With 3-year minimum segments these are the earliest break years
  each window allows, so earlier changes land there. Such breaks are tagged `window-edge`.
- **VIIRS windows, elsewhere:** 2017 is the tallest bar for `SumPC_NTL`, `Mean_NTL` and `LitShare` in
  both windows. That is the January 2017 step of §1, and those breaks are tagged `system-step`. Treat
  them as source suspects before reading them as local events.

**Context tags.** Every flag is tagged by what could explain it away. A flag with none of these is a
`candidate`.

| tag | meaning |
|---|---|
| `seam` | 2011–2013 |
| `system-step` | 2016–2018, within a year of the January 2017 step in the VIIRS inputs (v3.0; AUDIT §6.3, R2) |
| `dark/zero` | the measure is zero within ±1 year: no light at all (`PWMean_NTL`, `SumPC_NTL`), or no pixel above the threshold (`Mean_NTL`, `LitShare`) |
| `low-signal` | median `N_Lit` < 25 in the window. In v3.0 `N_Lit` counts pixels above 0.4 nW, so this tag is stricter than in v2.x: 171 units over 1992–2024, 86 over 2012–2024 and 81 over 2013–2024 (v2.1: 36, 16 and 16) |
| `small-unit` | smallest 10 % by area |
| `window-edge` | a break at the first or last admissible year |"""

N['s7'] = """## 7. Spatial outliers

These are units that do not behave like their neighbourhood in the VIIRS era. There are two kinds:
- **LISA HL / LH**, on the 2024 level and on the change over each VIIRS window (2012→2024 and
  2013→2024): significant local Moran with the opposite sign to the neighbours. For example, a dim unit
  ringed by bright ones.
- **Change out of line with neighbours:** a unit's own change over the window minus its neighbours'
  average. It is flagged when the gap is at least 25 % and beyond 3.5 robust standard deviations.

Together they produce 227 flags on 97 units. `Mean_NTL` has the most (65, including 30 "out of line"
changes), as you would expect from the measure most sensitive to which pixels count as lit."""

N['s8'] = """## 8. Does it survive dropping the reconstruction? The three windows compared

| conclusion | 1992–2024 | 2012–2024 | 2013–2024 | verdict |
|---|---|---|---|---|
| light is spatially clustered | yes (I ≈ 0.29–0.53) | yes (I ≈ 0.29–0.64) | yes (I ≈ 0.30–0.64) | **survives** |
| clustering is rising | yes (`SumPC` +0.005/yr, `LitShare` +0.009/yr) | only in the lit-pixel measures (`Mean_NTL` +0.007/yr, `LitShare` +0.006/yr) | the same | **reconstruction**, for the population measures |
| σ-convergence, log(x + ε) | weak (−0.004/yr `PWMean`, hides a hump) | clear (−0.016/yr `PWMean`, −0.026/yr `SumPC`) | clear (−0.017/yr, −0.028/yr) | **stronger once the seam is removed** |
| σ-convergence, pure log | strong (−0.081/yr `PWMean`, −0.030/yr `SumPC`) | clear (−0.039/yr, −0.039/yr) | clear (−0.041/yr, −0.037/yr) | **survives** |
| neighbours shape transitions | yes, both measures | `SumPC` yes, `PWMean` **no** (p = 0.28) | `SumPC` yes, `PWMean` **no** (p = 0.21) | **partly** |
| most units have a structural break | 68–94 % | 33–50 % | 27–43 % | **mostly the seam** |

The two VIIRS windows agree on every row; adding the partial year 2012 moves no conclusion.

The rule that comes out of this notebook: **use 2012–2024 or 2013–2024 for dynamics (2013–2024 if
2012's nine-month average matters for the question); use 1992–2011 only within itself, and never
difference across 2011→2012.** No measure bridges the seam for a cross-section, because its unit-level
break depends on how dim the unit was (§1). For dim units, also mind the January 2017 step. And report
growth and convergence on pure logs as well as on log(x + ε) (§5)."""

N['s9'] = """## 9. The anomaly table, and the most corroborated candidates

`bolivia343_anomalies.csv` holds **4,075 rows on 342 of the 343 units**: one row per flag and window,
so a break found in more than one window appears once per window. Counted once, as the panel's `anom_n`
counts them, they are **3,408 distinct flags**. Its columns are:
- identification: `geo_id`, `ine_mun_id`, `name`, `dept`;
- the flag itself: `measure`, `year`, `era`, `window`, `anomaly_type`, `score`, `effect`;
- its assessment: `context_tag`, `corroboration`, `detail`.

`effect` is a Δlog, so `exp(effect) − 1` is the relative move. `corroboration` counts how many of the
four measures flag the same unit within a year. One measure moving alone is weak evidence; all four
moving together is not.

**How to read it.** Start from the VIIRS era (`era` ≠ `reconstructed`: 2,823 rows, 638 of them in
2012 and all tagged `seam`). Of these, 430 are untagged `candidate` flags, all from 2014 on, and
they split by corroboration as:

| measures agreeing | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| candidate flags | 126 | 160 | 130 | 14 |

139 municipalities carry at least one candidate. **35 carry a candidate that at least three measures
confirm.** Treat that as the shortlist, and the rest of the file as the audit trail. La Paz has the most
(8), then Beni and Oruro (6 each).

**Why the shortlist is shorter than in v2.x.** The two-window run of 2026-12-01 found 78; v1.0 found
101; v2.0 and v2.1 found 99. Of v2.1's 99, 75 leave and 11 join:
- for 40 of those leaving, every corroborated VIIRS-era flag now falls in 2016–2018 and carries the
  `system-step` tag;
- 21 are now `low-signal`, with a median of fewer than 25 pixels above 0.4 nW;
- 14 no longer have a flag that three measures corroborate, because the measures themselves changed:
  the lit threshold, census population per person, and the 93 m sub-grid.

**The top of the shortlist** (table and panels below):
- **Mapiri (La Paz):** a VIIRS-era rise that outpaced its neighbours' by 2.4–3.2 log points in three
  measures, and a 2024 level that stands out from them.
- **Reyes (Beni):** a 2015 jump in all four measures (`PWMean_NTL` +2.1 log points).
- **Caracollo (Oruro):** a 2014–2015 step up in people's light (+0.71), with lit share falling.
- **San Pedro de Quemes (Potosí):** a 2019 fall in light per person that all four measures echo.
- **Bolpebra (Pando)** and **Sabaya (Oruro):** VIIRS-era changes unlike their neighbours', with breaks
  in 2021 and 2019.
- 2020–2021 falls in **Chayanta**, **Luribay** and **Huacaya**. Huacaya's light was mostly gas flaring
  (89 % night-fire excess in 2019, validation notebook §F2). Also a 2021 jump in **La Asunta** and a
  2020–2021 trend change in **Bermejo**.

These are statistical candidates, not explanations. Mining, gas, roads, electrification or
gas-flaring could each produce such a series, and so could a residual artifact. Each needs
ground-truthing before it is used as an "event"."""

N['s10'] = """## 10. Summary

1. **The delivery is sound.** The panel is balanced (11,319 rows), keys are unique, `ine_mun_id` stays
   text, coverage is complete, and blanks appear only where licensed: `Mean_NTL` is blank where no
   pixel exceeds the 0.4 nW threshold. The boundaries carry geometry and reproduce the source's
   equal-area areas to 3e-5.
2. **The 2012 seam is the source's, not Bolivia's, and it hits dim units hardest.**
   - It is the switch from the NightNet reconstruction to VIIRS (Cheng et al. 2026). 2012 itself is an
     April–December VIIRS mean, as 1992 is an April–December reconstruction.
   - Nationally, under the 0.4 nW threshold, its signature is modest: lit share −13 %, mean lit radiance
     ×1.25, total light +5 %. 2017's step is the larger composition shift.
   - Unit by unit it is the largest transition for `PWMean_NTL` and `Mean_NTL`, the year of lowest rank
     stability, and the tallest bar in every break histogram.
   - The dimmest fifth brightens ×2.6 in `PWMean_NTL` (on log(x + ε)), the brightest ×1.3: **no measure bridges it**
     for a cross-section of municipalities.
3. **VIIRS-era dynamics** (the same in 2012–2024 and 2013–2024).
   - Light grew ×1.98 from 2012 and ×1.74 from 2013 to 2024, with a 2020–2021 pause.
   - Lagging departments caught up: Beni, Potosí and Oruro fastest, Santa Cruz and Tarija slowest, and
     **Pando fell (−16 % from 2012, −23 % from 2013)**, a fall driven by Cobija.
   - Spatial clustering is strong, and eased for the population measures. Dispersion is falling
     (σ-convergence, faster on pure logs than on log(x + ε)), and ranks are sticky.
4. **Several "facts" from the full window do not survive dropping the reconstruction, or changing the
   log transform:**
   - 1990s divergence (it is convergence on pure logs);
   - rising clustering in the population measures;
   - neighbourhood-dependent transitions in people's brightness;
   - the near-universal structural breaks.
5. **Anomalies.** The inventory has 4,075 tagged rows (3,408 distinct flags). The shortlist is the **35 municipalities**
   whose VIIRS-era candidates three or more measures confirm, led by Mapiri, Reyes and Caracollo.
   Nueva Esperanza's −90 % is the largest single fall. These are the places to ground-truth first.

*Caveats.*
- The weight is WorldPop 2024 applied to every year, so `PWMean_NTL` cannot see migration
  (`PWMeanTV_NTL`, 2015–2024, can).
- Thresholds (25 %, |z| > 5, the 6·σ²·log T penalty, the tags) are choices. They are stated in the first
  code cell, so loosening or tightening them is a one-line edit and a re-run.
- README §6 lists the measurement caveats of the panel itself."""

json.dump(N, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(N))
