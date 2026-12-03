2026-12-03 (v1.0)

# Population-weighted DMSP-like nighttime-light panel for Bolivia's 343 municipalities — annual
### Default configuration: SDSN 2025 municipal limits (343 municipalities / TIOCs), annual, 1992 – 2024, harmonized DMSP-like lights (Chiovelli et al. 2026)

**Repository:** `gee`
**Deliverable:**
- A long-format (panel) CSV: one row per municipality-year, in DMSP-like **digital numbers** (DN). It is
  delivered as a **single file** at the default `N_CHUNKS = 1` and exported to Google Drive.
- A documented **Stata long panel** (`.dta`) built from the CSV, with its codebook and an analyst's guide
  (§12).
- The boundary files and the yearly WorldPop series do not depend on the light source. They are the
  VIIRS-like panel's, **copied byte for byte** (`EXPORT_SHARED = false`).

**Backing data (all swappable from the CONFIG block):**
- **Lights:** `projects/ee-carlosmendez777/assets/dmsp_like_econ`. This is the `bloomtopcode_fix` series
  of Chiovelli, Michalopoulos, Papaioannou & Regan (2026), *The Economic Journal*, doi:10.1093/ej/ueaf134.
  It comes from the authors' Zenodo release *Harmonized Nighttime Lights, 1992–2025*
  (doi:10.5281/zenodo.20558766, CC BY 4.0), and the owner uploaded it unchanged.
- **Population:** **WorldPop R2025A**, year **2024**, Bolivia's raster only (`WorldPop/GP/100m/R2025A/v1/pop`,
  `country == 'BOL'`).
- **Boundaries:** the uploaded municipal limits `projects/ee-carlosmendez777/assets/bolivia/bolivia343`
  (SDSN Bolivia 2025, *Límites Municipales*, cleaned and QA'd in `data-quarcs/bolivia343/`).

Two other annual light sources (one **public-catalog**) and a second population raster are registered in
CONFIG §1.4.

**Status:** **v1.0 (2026-12-03): built, exported, audited under pre-registered rules, and validated.**
- *Verification.* The delivery code (comment-stripped SHA-256 `106de98c…`) was Run in the Earth Engine
  Code Editor in **eleven configurations**:
  - a full-span `VERIFY_ASSETS` no-queue Run, on which every `MUST` print passed;
  - the `CLASS_MODE` default;
  - nine variants: TRY IT #2, #3, #5, #7, #8, #10 (with a `Mean_NTL` baseline), #12 and #13.

  A separate print-only probe read each unit's maximum DN over 2007–2012 (AUDIT §1.8). TRY ITs #1, #4, #9
  and #11 were not re-Run: their observables are read from the delivered files or follow from a measured
  print (§2.6).
- *Delivery.* The panel CSV was exported on 2026-12-03 (16 min, 59,853.88 EECU-seconds) and checked
  (§7.5). Four diagnostic tables were exported before it (AUDIT §2).
- *Audit.* [`AUDIT.md`](AUDIT.md) holds the tests and their decision rules. They were written down and
  frozen (`gee` commit `87a6573`) before any diagnostic table was opened. The results (§13):
  - no stricter lit threshold makes the 2013 → 2014 switch look like an ordinary year (the fallback chose
    DN > 9);
  - total light has no break at the switch to bridge;
  - 2009–2010 has no artifact to fix;
  - the January 2017 step ships as `vnl_phase`;
  - non-residential light is material;
  - fires are not excluded.
- *Notebooks.* `bolivia343_dmsplike_space_time_anomalies.ipynb` explores the panel and inventories its
  anomalies (§11). `bolivia343_dmsplike_validation.ipynb` runs the pre-registered validation (§13).
- *Stata panel.* `ntl_popw_bolivia343_dmsplike_annual_panel.dta` has 65 variables and passes 86 of 86
  independent cross-checks (§12).
- *Not done.* The two optional optimisation assets have **not** been built (§4.5, §7.4), and the
  `RUN_PREVIEWS` reductions have not been Run on this fork (§7.3). The script is correct without them.

The data-and-methods text for papers is
[`dmsp-like-via-bolivia343-boundaries/METHODS.md`](dmsp-like-via-bolivia343-boundaries/METHODS.md).

**Companion documents (same folder):**
- `PRIMER.md`: remote sensing from zero, the beginner layer;
- `EXERCISES.md`: the lab sheet;
- the two executed notebooks (each with an `.html` twin), and [`AUDIT.md`](AUDIT.md);
- `AGENTS.md`: orientation for reviewers and AI agents;
- in `dmsp-like-via-bolivia343-boundaries/`: `DATA_GUIDE.md` (the analyst's guide, §12), `METHODS.md` +
  `references.bib`, `QUALITY.md`, `DECISIONS.md`, `REPLICATION.md`, `CLAIMS.md` and `CHANGELOG.md`;
- `docs/chiovelli2026.md`: the light source's paper, as Markdown.

**Companion pipeline:**
[`../ntl-popweighted-bolivia-adm3-viirs-like/`](../ntl-popweighted-bolivia-adm3-viirs-like/), the VIIRS-like
panel (version 3.1.1). This folder is a configuration fork of it (§0), and it is the canonical copy of the
shared Bolivia machinery: fixes land there first and are ported here by `diff`.

> **This document is written to be reused as the methods section of a paper, and to teach.** It defines
> how each column is built from the satellite and census rasters, and states every modelling choice
> explicitly (§3, §4, §6). The teaching material is **layered**:
>
> - **Layer 0 — first remote-sensing course, no code, no econometrics:** start with
>   [`PRIMER.md`](PRIMER.md) (what a satellite image, a composite, a digital number and a zonal statistic
>   *are*), then §2.0 here (the JavaScript, translated into R/Python/Stata terms), then `EXERCISES.md`
>   E0–E1.
> - **Layer 1 — new to Earth Engine:** §2 (the key concepts), then the script top to bottom.
> - **Layer 2 — optional econometrics:** §5.3–§5.4, §6.9 and the `[ADVANCED]` exercises assume panel
>   regression. They are marked **`[ADVANCED]`** and can be skipped on a first pass.
>
> **If you only need to run it,** read §7 and §8. **If you are deciding whether these columns answer your
> question,** read the unnumbered section after §1, then §5 and §6.1. **If you are teaching from it,** read
> `PRIMER.md`, then §2, then `EXERCISES.md`.

---

## 0. Provenance: a fork of the VIIRS-like pipeline (created 2026-12-03)

This folder is a **configuration fork** of
[`../ntl-popweighted-bolivia-adm3-viirs-like/`](../ntl-popweighted-bolivia-adm3-viirs-like/) (version 3.1),
re-pointed at a different light source. Unchanged from the parent:
- the ten-section skeleton, the three measures and the coverage columns;
- the honest-null licensing, the balanced chunking, the slug, the `QUEUE_EXPORTS` fork and `CLASS_MODE`;
- the pinned reduction grids, and the zero-filled population weight summed on WorldPop's own grid;
- the light sums on WorldPop's 93 m sub-grid, and the time-varying weighted mean for 2015–2024;
- the Uru Chipaya override, the boundary guards and the ⚙️ appendix.

The owner decided on 2026-12-03 that the measurement rules stay the parent's. A comment-stripped `diff`
against the parent script shows 79 added and 25 removed code lines, all among the departures below.

| # | delta | why |
|---|---|---|
| 1 | **Light source `dmsp_like_econ`**, in DN, with `END = '2025-01-01'`. The asset holds 1992–2025, and the panel keeps 1992–2024. The slug is `bolivia343_dmsplike_annual`, giving `ntl_popw_bolivia343_dmsplike_annual_panel.csv`. | The span matches the VIIRS-like panel and every benchmark (owner decision). The `dmsplike` token keeps this panel's files apart from the parent's. |
| 2 | **Lit = DN > 0** (`LIT_THRESHOLD = 0`). Values are whole numbers, so this means DN ≥ 1. | It is the convention of the paper behind the source. The parent's 0.4 nW rule answers a problem of VIIRS radiance (a rising detection floor) that this scale does not have in the same form. |
| 3 | **A strict threshold as extra columns:** `LIT_THRESHOLD_STRICT = 9` gives `N_LitT`, `N_LitTW`, `Mean_NTL_T` and `SumLit_NTL_T`. No delivery task can queue until it is set. | The owner asked for both definitions. T was chosen by the pre-registered test PT1, whose fallback picked 9 because no candidate passed (§6.1). |
| 4 | **`N_Gt63`, `SumGt63_NTL`:** the whole pixels, and the light, above DN 63. | Raw DMSP stops at 63, so this is where the top-coding correction acts (§6.5). It was proposed during planning and not vetoed. |
| 5 | **DN checks on every Run:** the band precision MUST be integer, the lowest minimum MUST be ≥ 0, and the maximum of every year is printed. A strict-threshold print says the dimmest strictly lit pixel MUST exceed T. | DN > 0 is an exact integer rule only if the values are integers. The per-year maxima show the top-coding correction, and its absence in 2009 (§6.5). |
| 6 | **`EXPORT_SHARED = false`.** The boundary GeoJSON and the yearly WorldPop series are not exported again; the VIIRS-like folder's files are copied unchanged. | They depend on the boundaries and the weight only, which are identical (§4.6). |
| 7 | **TRY ITs:** #2, #3, #8 and #10 were re-measured on this source, and #12 and #13 are new. | Their observables are light values, so they change with the source (§2.6). |

**Measured during the parent pipelines' verification** (live API probes, 2026-08-08). These are
properties of `reduceRegions` itself, so they hold here unchanged:
- In a weighted reduction, `sum` is **coverage-weighted** while `count` is an **integer** cardinality of
  weight > 0 pixels.
- A band with zero valid pixels returns **0, not null**, from both outputs.

---

## 1. Objective

For each municipality and each year of a nighttime-light series, measure
- how much light the unit emits in total (`Sum_NTL`),
- how bright its **lit** area is on average (`Mean_NTL`), and
- how bright the night is **for the average resident** (`PWMean_NTL`),

together with the pixel counts behind them and two diagnostics saying how much was actually observed.
Deliver them as a tidy panel that joins to the boundary file on **`geo_id`** and to INE census tables on
**`ine_mun_id`**.

The third measure is the point of the pipeline. **`Mean_NTL` describes *land*; `PWMean_NTL` describes
*people*.** Bolivia is unevenly settled:
- a high Altiplano corridor (La Paz–El Alto, Oruro, Potosí);
- the Santa Cruz plains;
- an almost empty Amazonian north (Pando, Beni).

Its municipalities range from 12.9 km² (Tito Yupanqui) to ~71,000 km². In such a country the two
measures answer different questions and move differently over time. In 2013 the city of La Paz had a
`Mean_NTL` of 53.2 but a `PWMean_NTL` of 138.9 DN (measured, §5.1). §5 is the full argument.

**A caveat that governs the whole series:** two instruments stand behind it.
- **1992–2013 are DMSP-OLS**, corrected for blooming and for top-coding.
- **2014–2024 are VIIRS turned into DMSP-like values** by a model trained on 2013.

At the join, total light barely moves, but the lit area jumps (§6.1). The lit measures are therefore not
comparable across 2013 → 2014. `START` / `END` narrow the window in one line if an analysis needs it.

---

## When these columns are the right variable, and when they are not

*The honest brochure. Read it before the methods, not after.*

**B.1 What the panel is good at.**
- It is balanced (all 343 units in all 33 years) and annual.
- It joins 1:1 to a boundary file on `geo_id` and to the 2024 census on `ine_mun_id`.
- Its first 22 years (1992–2013) come from one sensor family, the DMSP-OLS record, inter-calibrated across
  its satellites by Li et al. (2020) and corrected by the source's authors.
- It is cheap: a classroom Run returns in under a minute (§8.1).
- It gives a *within*-municipality time series and a *between*-municipality cross-section on the same
  units: the official ones, not a 2015 international compilation.

**B.2 What it cannot carry.**
- The population weight is fixed at one cross-section (2024), so it cannot track migration. That matters
  a great deal in a country where El Alto and the Santa Cruz plains grew by multiples over the span.
- The spatial floor is the 30″ light grid (927.66 m). The smallest municipality is only 15.7
  pixel-equivalents, touching 29 whole pixels (§6.3).
- In the DMSP years the series sees light in few units: 96 of 343 in 1992, 216 in 2012 (§5.5).
- Where a pixel was top-coded (DN ≥ 55), its value is a draw from a fitted distribution, not an
  observation (§6.5).
- The light itself is an *emission*, not an activity. It responds to lighting technology,
  street-lighting policy, gas flaring and mining as well as to output.

**B.3 Use these columns when:**
- you need a sub-national proxy for economic activity at the municipal level, where official statistics
  are absent, late, or coarse;
- you want a *within-country* comparison over time, **within one era**;
- you can difference or absorb the level bias with fixed effects;
- you are teaching the difference between a measure of land and a measure of people.

**B.4 Do not use these columns when:**
- you need a level statement about one municipality-year (a single small unit's level is at the mercy of
  border pixels and of the corrections — §6.3, §6.5);
- you want to compare a lit share or a lit mean across 2013 → 2014 (§6.1);
- you want to compare a value with a radiance panel such as the VIIRS-like one: DN and radiance are
  different variables (§6.5);
- the thing you care about is residential relocation, which the fixed weight cannot see (§6.2);
- you are about to compare `PWMean_NTL` levels built on two different population rasters. In Bolivia that
  swap moves the measure by tens of percent (§5.6).

---

## 2. Key concepts: how to read this script  `[TEACHING]`

Nothing in this section is specific to nighttime lights. It is the minimum conceptual equipment for
reading *any* Earth Engine zonal-statistics pipeline. It assumes you have written analysis scripts in
*some* language (R, Python, Stata); §2.0 translates the JavaScript. It also assumes you know what a
raster is at the picture level. If you do not, read [`PRIMER.md`](PRIMER.md) first.

### 2.0 The JavaScript you need, in your language's terms

The Code Editor runs ES5 JavaScript, but this script leans on only six idioms, each of which you already
know under another name:

| in the script | JavaScript name | you know it as | live example |
|---|---|---|---|
| `var DEPTS = [];` | variable declaration | plain assignment (`<-` in R); declare each name once with `var`, reassign without it | CONFIG, everywhere |
| `{id: '…', band: 'b1', …}` | object literal | R named `list()` / Python `dict`, here used as a **registry** looked up by key | `LIGHTS_PRESETS`, §1.4 |
| `function toCount(den) {…}` | function stored in a name | an R function object / Python `def`; functions are **values** you can pass around | `toCount`, 4️⃣ |
| `col.map(function(img) {…})` | anonymous function passed to `.map()` | `lapply` / `purrr::map` / pandas `.apply`: the loop you never write | `lights.map(perPeriod)`, 7️⃣ |
| `a.filter(…).sort(…).first()` | method chaining | the `%>%` / `.` pipe: each call returns an object the next call acts on | 3️⃣ |
| `print()` returning instantly | asynchronous request | submitting a batch job, not interactive output: results arrive out of order (§2.3) | every print |

Two habits transfer badly and are worth naming:
- **Semicolons end statements.** Forgetting one usually still runs, confusingly.
- **`==` coerces types.** This script always uses `===`.

Everything else you will meet is one of the six rows above. One more thing, specific to this file:
`FIELD_MAP` is an **array of pairs**, not an object, because ES5 does not guarantee object key order and
that list *is* the CSV column order.

### 2.1 Zonal statistics, from first principles

A **raster** is a grid of numbers laid over the Earth: one number per cell, plus a rule saying where on
the planet each cell sits. A **vector** boundary file is a set of polygons — here, Bolivia's 343
municipalities. A **zonal statistic** is what you get when you put one on the other: for each polygon,
summarise the raster cells that fall inside it.

That is the entire pipeline. `reduceRegions({collection, reducer, crs})` takes the polygons, the summary
and the grid, and returns a table: one row per polygon, one column per statistic. A picture becomes a
data frame.

The mental model that matters for an economist: **the raster is your micro-data and the polygon is your
group-by.**
- `Sum_NTL` is a group sum.
- `Mean_NTL` is a group mean over a *filtered* sample.
- `PWMean_NTL` is a group mean with *analytic weights*.

You already know what those are. The only unfamiliar part is that the micro-data is about 1.3 million
light pixels over Bolivia that you never see.

### 2.2 What a reducer is, and what combining does

`ee.Reducer.sum()` is `sum()`. `ee.Reducer.mean()` is `mean()`. You hand Earth Engine the aggregator as a
**value** instead of writing the loop, and Earth Engine decides where and how the loop runs.

Reducers **combine**:

```js
ee.Reducer.sum().combine(ee.Reducer.count(), '', true)
```

is "sum *and* count, in one pass". The third argument, `sharedInputs`, says both reducers see the same
inputs. With `sharedInputs: false` on a two-band image, the sum would consume the first band and the count
the second: a fatal, silent mismatch. This script always passes `true`.

**The output naming rule is the single most dangerous piece of trivia in this pipeline.** It is
undocumented; §4.4 states what was measured.

### 2.3 The client/server split

Nothing here is computed on your machine. An `ee.` object is a **recipe** shipped to Google's servers, not
a value you hold. `ee.ImageCollection('…')` does not load 33 rasters; it *describes* them.

Three consequences you will meet immediately:
- **`print()` schedules a request and returns.** Console output arrives when each answer comes back, so
  the order on screen is not the order in the file.
- **`getInfo()` blocks** until the answer arrives, freezing the browser. It appears exactly once in this
  script, inside a flag that is off by default.
- **Errors surface late.** A typo in an asset id fails when something first asks for a number. A typo in a
  *property* name never fails at all: it returns null (hence the field guard, §7.2).

You can mix client-side JavaScript and server-side objects (the CONFIG block is ordinary JS driving `if`s
and `for` loops), but a server-side value can never be tested in a JavaScript `if`.

### 2.4 Scale and projection

**A pixel has no size until you name one — and naming a SIZE is not enough.** The same raster can be read
at 100 m or 5 km; Earth Engine resamples on demand.

A metre `scale` fixes the pixel **size** but not the grid's **origin**. A request for "1,000 m" on a grid
whose native pixel is 927.66 m builds a *different* lattice, and the answer starts to depend on where the
image came from. Every reduction here therefore passes a raster's own Projection, and no metre `scale`:

```js
crs: ntlProj        // the light grid:      ee.Image(lightsKept.first()).projection()
crs: popProj        // the population grid: WorldPop's own 3" projection
```

A `Projection` object carries the affine transform, so origin *and* pixel size are pinned, and each native
pixel is integrated exactly once.

**TRY IT #8 makes the trap visible.** Swap the pin for `scale: 500` in the region table:
- `Population` collapses from 12.33 to **0.60** million. Asked for 500 m, Earth Engine *samples* a 93 m
  count raster instead of summing it.
- `PWMean_NTL`, whose numerator stays pinned, jumps about **28-fold**: La Paz 2013 goes from 138.9 to
  3,890 DN (measured).

Two numbers are printed side by side on every Run:
- the **native** scale, what the asset actually is (**927.66 m, measured**);
- the preset's **claimed** scale (1,000 m), whose ratio to the native one (**1.078**) must sit in
  `[0.7, 1.45]`. Outside that bracket, the preset describes a different asset.

`tileScale` is unrelated to measurement: it splits the work into smaller pieces to fit in memory. On a
timeout or a memory error, raise `TILE_SCALE` (12–16; **16 is the maximum**), then `N_CHUNKS`. **Never
coarsen the grid.** Coarsening changes the answer.

### 2.5 Masks, and why a null is not a zero

A **masked** pixel is not missing data in the survey sense. It is a pixel the question does not apply to.
Two operations move pixels across that line, and choosing between them is choosing a denominator:
- `updateMask(condition)` takes pixels **out** of the sample.
- `unmask(0)` puts them **back in**, as zeros.

That single distinction is the difference between the two averages this panel reports:
- `Mean_NTL` is computed over the pixels that survive `updateMask(b1 > 0)`, the lit ones (DN ≥ 1).
- `PWMean_NTL` is computed over every populated pixel, with the dark ones re-admitted as zeros.

Same raster, same year, different denominators.

The same choice appears a second time, for the **population** raster (4️⃣). There, "no data" over the
lakes, the salt flats and everything outside Bolivia means "no people", so the weight is stated as **0**
(`unmask(0, false)`) rather than left masked. A masked weight would carry *fractional* masks at every
border cell into any asset you froze from it (§4.5).

It also decides what reaches the CSV. This panel writes an empty cell wherever "never observed" differs
from "observed and dark", and it exports `N_Valid` so that you can tell them apart (§5.5).

### 2.6 How to use the `TRY IT` markers

The script carries thirteen numbered `TRY IT #n:` comments. Each is **one reversible edit** (or a small
named set) with a stated observable: change it, press Run, watch what moves, change it back. None asks you
to start an export task. `grep -n 'TRY IT' ntl-popweighted-bolivia-adm3-dmsp-like.js` prints the syllabus
in file order.

**How each observable was obtained (2026-12-03):**
- **Measured on a live Run of this script:** #2, #3, #5, #6, #7, #8, #10, #12, #13.
- **Not re-Run here:**
  - #1 and #4 change only the population chain, which is the parent's. Their values are read from the
    delivered files.
  - #9 is a carry-through of a column the region table already holds. Its value is read from the
    delivered population series.
  - #11 follows from the measured DN check (the lowest minimum over all years is 0).

| # | edit | observable |
|---|---|---|
| 1 | `DEPTS = ['La Paz']` | 87 units, 3,199,644 people (read from the delivered panel); the slug becomes `bolivia343_lapaz_dmsplike_annual` (derived from the code). The accent-free typo `'Potosi'` selects 0 units without an error, and the "matched NOTHING" print names it (measured on the parent, whose filter code is identical) |
| 2 | `LIGHTS_SOURCE = 'dmsp_ols_annual'` (NOAA's raw DMSP) | **every image's maximum is exactly 63**, the sensor's ceiling. Under `CLASS_MODE` the last 12 images span only 9 years, 2005 → 2013 (F15 2005–08, F16 2006–09, F18 2010–13), so period uniqueness **fires: 12 vs 9**. The 2024 weight check errs (no image after 2013). Native-scale ratio 1.078. La Paz 2013 `PWMean_NTL` is 60.1, against 138.9 on the default asset. The class panel ran with the sub-grid on |
| 3 | `POP_SOURCE = 'worldpop_gp'` **and** `POP_SERIES_YEARS = [2020]` | Population 11,851,437 (−3.9 %), but **`PWMean_NTL` falls hard**: La Paz 2013 138.9 → 74.7 (−46 %; §5.6). The eight most populous units change: Oruro and Sacaba enter, Potosí and Trinidad leave |
| 4 | `POP_EPOCH = 2015` | Population 12,326,589 → 10,929,902 (−11.3 %; read from the delivered 2015 series). The panel file name does **not** change |
| 5 | `START = '2013-01-01'`, `END = '2015-01-01'` | 2 composites, 2013 → 2014: `END` is exclusive |
| 6 | `CLASS_MODE = true` | a 96-row panel (the 8 most populous units × 2013–2024) with a chart; no task queued |
| 7 | `N_CHUNKS = 7`, `START = '2013-01-01'`, `CLASS_MODE = false`, `VERIFY_ASSETS = true` | manifest 2, 2, 2, 2, 2, 1, 1; no block empty; invariants 12 = 12 = 12; `EXPORTS SUPPRESSED` |
| 8 | `crs: proj \|\| ntlProj` → `scale: 500` in `regionTableOn` | Population **collapses**, 12.33 → 0.60 million (598,394): a 93 m count raster read at 500 m is sampled, not summed. `PWMean_NTL` jumps about 28-fold: La Paz 2013 138.9 → 3,890, El Alto 146.6 → 4,214, Santa Cruz de la Sierra 89.6 → 2,544 |
| 9 | carry `PopPixels` in `perPeriod` | every row shows its unit's populated-cell measure, e.g. Santa Cruz de la Sierra 71,801.3 populated 93 m cells (the 2024 row of the delivered series) |
| 10 | `raw.gt(LIT_THRESHOLD)` → `raw.gte(0)` **and** `rv.gt(LIT_THRESHOLD)` → `rv.gte(0)` | `Mean_NTL` collapses (La Paz 2013 **53.2 → 7.8**, Santa Cruz de la Sierra 42.9 → 23.7): every observed pixel counts as lit. `Sum_NTL` and `PWMean_NTL` do not use the lit mask (by the code path; not charted on that Run) |
| 11 | drop `.max(0)` | nothing moves: the DN check's lowest minimum over all 33 years is 0, so the clamp is idle on this asset |
| 12 | `CLASS_CHART_Y = 'N_LitW'` | the lit area **jumps into 2014**: Potosí 230 → 437 pixel-equivalents (+90 %), Sucre 211 → 326, Trinidad 121 → 184. El Alto, lit wall to wall, moves 332 → 327 (§6.1) |
| 13 | `CLASS_CHART_Y = 'N_Gt63'` | whole pixels above DN 63, which raw DMSP cannot record (#2). Santa Cruz de la Sierra 117 (2013) → 246 (2014) → 326 (2024); El Alto 134 → 169 → 235; Trinidad has none in any year (§6.5) |

**Set `CLASS_MODE = true` (CONFIG §1.5) before trying any of them.** Under the delivery defaults, every
Run also *queues* an inert export task in the Tasks tab. It runs nothing until clicked, but it is confusing
and one click from spending real quota.

**`TRY IT #7` is the one exception.** Its manifest has seven blocks only when `CLASS_MODE = false` (under
`CLASS_MODE` the task count is forced to 1). It pairs that with `VERIFY_ASSETS = true`, which suppresses
all queuing by another route. That is the configuration in which it was measured.

---

## 3. Data

**Lights (default).** `projects/ee-carlosmendez777/assets/dmsp_like_econ`, band `b1`, **whole digital
numbers** (int32) on a 30″ grid (EPSG:4326), native scale **927.6624195666301 m**. The asset holds 34 images,
1992–2025, one per year; `END = '2025-01-01'` keeps **33 composites, 1992 → 2024**. It is the
`bloomtopcode_fix` file of Chiovelli et al.'s (2026) Zenodo release, uploaded unchanged (the owner's
statement); §6.1 and §6.5 say how the authors build it.

Measured on this fork's Runs (2026-12-03):
- the band's precision is **integer in all 33 years**;
- the lowest minimum over the units' bounding box is **0**, so no pixel is negative;
- the maximum of each year exceeds 63 in every year **except 2009** (maximum 54). The full table is in
  §6.5.

**Population (the fixed weight, default).** `WorldPop/GP/100m/R2025A/v1/pop`, **year 2024**, band
`population`, filtered to `country == 'BOL'`. Exactly **one** raster matches, at a native **92.77 m**
(3 arc-seconds). Per the catalog description, R2025A is:
- **constrained** to detected building footprints: no people where no building was detected;
- **adjusted to national totals**;
- a **projection** for years after the release.

It is a *different method* from the older `WorldPop/GP/100m/pop` (unconstrained), so the two must never be
spliced into one series. This single raster weights **every** year, by design: the panel measures where
people live in **2024**, exposed to the light of every year from 1992.

**Boundaries (default).** `projects/ee-carlosmendez777/assets/bolivia/bolivia343`, uploaded from
`data-quarcs/bolivia343/bolivia343_clean_shp.zip`. The source is SDSN Bolivia (2025), *Límites Municipales
Bolivia 2025*, cleaned by `clean_bolivia343.py` and documented in that folder's `QA_REPORT.md`. The layer
is the parent's, unchanged; its byte copies and their SHA-256 are in `inputs/boundaries/`. Facts from the
QA report:
- **343 units = the INE Censo de Población y Vivienda 2024 list of municipios/TIOCs.** The source's
  name-derived `unit_type` gives 336 municipalities, 4 indigenous autonomies and 3 TIOCs. The panel retypes
  Uru Chipaya from INE's own list, giving 335 / 5 / 3.
- **Topologically clean:** every geometry is valid, and no two units overlap.
- **Lakes and salt flats are holes in the coverage, not features.** The Salar de Uyuni, Lake Poopó and
  Lake Uru Uru belong to **no** unit, and Lake Titicaca and the Salar de Coipasa are notches in the
  outline. Their pixels enter **no row**, and every area is a *land* area.
- **Keys:**
  - `geo_id` (`BO-dd-pp-mm`, SDSN order) is the unique key.
  - `ine_mun_id` is the official **6-digit INE 2024 code, stored as TEXT with its leading zero**. Read it
    as a string: Excel, Stata's `import delimited`, and pandas without `dtype={'ine_mun_id': str}` silently
    drop the zero and break the census join.
  - Several names repeat across departments (San Pedro three times, among others), so `name` is a label,
    never a key.

Measured on this fork's print-only Run (§7.2):
- 343 units, with `geo_id` and `ine_mun_id` each unique (343 = 343 = 343);
- departments La Paz 87, Santa Cruz 56, Cochabamba 48, Potosí 42, Oruro 35, Chuquisaca 29, Beni 20,
  Pando 15, Tarija 11;
- geometry: Polygon 331, MultiPolygon 12.

> ⚠️ **Sharing.** The project light assets `viirs_like_annual`, `viirs_like_monthly` and `dmsp_like_econ`
> are shared "Anyone can read" (verified 2026-08-08 in the sharing dialog, recorded in the repository's
> `CLAUDE.md`). Whether `bolivia/bolivia343` is shared has **not** been checked. Students running from
> their own accounts need it to be readable, or every boundary print fails with an access error.

### 3.1 The five axes you can re-point, and what each one silently changes

| knob | what it changes | the hazard it carries |
|---|---|---|
| `DEPTS` | which departments' units are selected, and the file-name slug | Spellings are exact, **accents included** (`'Potosí'`). A department the layer does not know is **not an error: it selects zero units**. The matched-nothing print names it (TRY IT #1). |
| `LIGHTS_SOURCE` | asset, band, **units**, grain, and, automatically, the reduction grid | `viirs_like_annual` is **radiance**, not DN: a run on it is a different variable. `dmsp_ols_annual` is NOAA's raw DMSP: it stops at 63 and shares years across satellites, which would duplicate unit-year rows (TRY IT #2: 12 images, 9 years). |
| `POP_SOURCE` | the weight raster and its method (constrained R2025A vs unconstrained GP) | **In Bolivia this moves `PWMean_NTL` by tens of percent** (La Paz 2013: 138.9 → 74.7, TRY IT #3). The weight is a *spatial distribution*, not a scale factor (§5.6). |
| `POP_EPOCH` | the weight's year, within the preset's `epochs` list | It moves `Population` (2015: −11.3 %). It changes the two optional asset ids but **not** the panel file name. A year outside the list is a hard error, by design. |
| `START` / `END` | the window | `filterDate`'s end is **exclusive**: `'2025-01-01'` includes the 2024 composite and stops. Removing `END` adds 2025, which the owner left out. |

One registered light source, `NOAA/DMSP-OLS/NIGHTTIME_LIGHTS`, is a **public catalog** asset. Both
population presets are public catalog assets.

> **Preset verification status.**
> - Measured live **in this fork, 2026-12-03:**
>   - `dmsp_like_econ`: band `b1`, integer precision, native 927.66 m, 33 composites 1992–2024 with one
>     image per year (33 = 33);
>   - `dmsp_ols_annual`: every image's maximum 63, the duplicate-year hazard firing as documented (TRY IT
>     #2);
>   - `worldpop_r2025a`: one BOL raster for 2024;
>   - `worldpop_gp`: 2020 matched (TRY IT #3).
> - `viirs_like_annual` was not Run in this fork; it is measured in the parent folder.
> - ⚠️ **Unchecked here:** the R2025A `epochs` beyond 2015–2024, and the GP list beyond 2020. They come
>   from the catalog. A wrong one fails as an empty collection, and the "rasters matched (MUST be > 0)"
>   print catches it.

---

## 4. From rasters to the panel

### 4.1 Span and chunking

`START` defaults to `null` and `END` to `'2025-01-01'`. A client-side guard (`if (START || END)`) keeps a
null from ever reaching `filterDate`.

The export is split into `N_CHUNKS` tasks. A chunk is a **server-side block of the sorted year list**, so
nothing about the split is hardcoded. Chunking by *time* needs no mapper factory: the years **are** the
collection being mapped, so filtering them genuinely removes work.

**The split spreads the remainder rather than front-loading it.** The obvious `ceil(size / N)` leaves the
last block empty whenever the years do not divide evenly enough. An empty block makes `first()` null,
which replaces the whole manifest print with an error after the tasks are already queued:

| years / chunks | `ceil` | this script |
|---|---|---|
| 33 / 4 | 9, 9, 9, **6** | 9, 8, 8, 8 |
| 12 / 7 | 2, 2, 2, 2, 2, 2, **0** | 2, 2, 2, 2, 2, 1, 1 *(measured, TRY IT #7)* |

The delivery default is `N_CHUNKS = 1`: 33 annual composites over 343 units fit one task (measured: 16 min,
§7.5).

### 4.2 The fixed population weight, on WorldPop's own grid

The population is summed **where WorldPop puts it**: on the raster's own 3″ grid (92.77 m), with every
population reduction pinned to `popProj`, WorldPop's own `Projection` (`PW_GRID = 'native'`). Nothing is
resampled, so there is nothing to conserve. The yearly series (`pop_bolivia343_wpr2025a_2015_2024.csv`)
uses the same grid, and a MUST print checks that its 2024 row equals `Population` exactly (measured: 0).

**The light-grid route stays in the script** (`PW_GRID = 'light'`), because it is the right way to move a
count to a coarser grid, and the course teaches it. A count is an *extensive* quantity, so moving it from
the 92.77 m grid to a light grid must **conserve the total**, and the obvious call is wrong:
- `reduceResolution(ee.Reducer.sum())` returns a per-pixel *mean* and undercounts by ~96 %;
- an unweighted sum double-counts boundary cells by ~26 %.

Both are measured elsewhere in this repo; TRY IT #8 shows the sampling trap live. The correct recipe is
the **intensive round trip**:

```
counts → [≥ 0 mask, then unmask(0)] → ÷ pixelArea → reduceResolution(mean) → reproject(ntlProj) → × pixelArea
                                       └──────── people/m² (density) ───────┘                     └─ people/pixel ─┘
```

**The zero-fill applies on both routes:**
- `updateMask(pop.gte(0))` removes any nodata that would otherwise be read as negative people (the world
  pipeline found GHS-POP serving −200 over the ocean);
- `unmask(0, false)` then states what a population grid already means: no data outside Bolivia and over
  the lakes and salt flats is **no people**.

This is value-neutral for every total, and it leaves the mask at 1 everywhere, which is what makes a frozen
density asset faithful (§4.5). Two always-on prints guard it: a box of open Pacific must reduce to
**null/null** after the mask and **0/0** after the zero-fill. Both passed on this fork's print-only Run.

| check | value |
|---|---|
| Bolivia total, R2025A 2024 on the 343 units, native grid | **12,326,588.92** (measured; identical to the VIIRS-like panel's, same weight, same grid) |
| R2025A 2015, native grid | 10,929,902 (the delivered series) |
| WorldPop GP 2020, native grid | 11,851,437 (TRY IT #3) |

> ⚠️ The R2025A total sits **8.5 %** above the 2024 census count (11,365,333). That is consistent with its
> adjustment to UN national totals *per the catalog description* (§6.2).

### 4.3 Zonal reduction, and how a statistic rides through it

The script runs **two pinned reductions per year** (`reducePeriod`, section 7️⃣ of the script).

**1. On the light grid** (`crs: ntlProj`, the 30″ grid), a combined `sum().combine(count())` reducer over
the light bands. It supplies the **whole-pixel counts**, which count light pixels, so they stay on the
light grid:

| band | what it is | what its count becomes |
|---|---|---|
| `lit` | the composite masked to **DN > 0** (`LIT_THRESHOLD`) | `N_Lit` |
| `litT` | the composite masked to **DN > 9** (`LIT_THRESHOLD_STRICT`) | `N_LitT` |
| `gt63` | the composite masked to **DN > 63** | `N_Gt63` |
| `raw` | the composite **as it arrives**, masked where there was no valid look | `N_Valid` |
| `pos`, `posArea`, `litw`, `validw`, `litTw` | the light-grid versions of the sums below | used only when `LIGHT_SUBGRID = false` |

**2. On WorldPop's 3″ grid** (`crs: popProj`), a plain `sum()` over population cells. Each 93 m cell reads
the DN of the light pixel that holds it (nearest neighbour). This reduction supplies the weighted means and,
with `LIGHT_SUBGRID = true` (the default), every light sum. Each cell carries its light pixel's value × (the
cell's area / the light pixel's area), so the cells of one light pixel add back to that pixel. A unit takes
exactly the cells it covers: a border pixel's light goes to the side where its cells lie.

| band | what it is | output |
|---|---|---|
| `pwnum` | `pop × max(DN, 0)` | the `PWMean_NTL` numerator |
| `pwobs` | the population whose light pixel **had** a valid observation | the `PWObsShare` numerator |
| `tvnum`, `tvden` | the same numerator and the weight, with **that year's** WorldPop raster (zero where none exists) | `PWMeanTV_NTL` = `tvnum / tvden`, 2015–2024 |
| `posS`, `posAreaS`, `litS`, `litTS`, `gt63S` | DN where > 0 (× the cell's km² for `posAreaS`; where > 0, > 9 or > 63 for the last three), × the cell's share of its light pixel | `Sum_NTL`, `SumArea_NTL`, `SumLit_NTL`, `SumLit_NTL_T`, `SumGt63_NTL` |
| `litwS`, `litTwS`, `validwS` | the cell's share of its light pixel, where lit / strictly lit / observed | `N_LitW`, `N_LitTW`, `N_ValidW` |

Clamping negatives to 0 and unmasking to 0 makes every **populated** cell contribute, bright or dark, so
the weighted mean's numerator shares its denominator's footprint exactly. On this asset the clamp is idle:
no pixel is negative (TRY IT #11).

The weighted-mean **denominator** is not in either stack. `Population` is time-invariant, so it is reduced
**once** (§4.4) and carried through: **`reduceRegions` copies a feature's input properties onto its
output.** That is how `geo_id`, `ine_mun_id`, both areas and the names reach every row, and why the second
reduction takes the first one's output as its collection: one row carries both.

### 4.4 The `reduceRegions` output-naming trap

Measured on a live Run (2026-08-08), **not** assumed, and not documented by Earth Engine.
`reduceRegions` prefixes its outputs with the band name **only when the image has more than one band**:

| input | combined-reducer output keys |
|---|---|
| **single** band | `sum`, `count` |
| **multi** band | `<band>_sum`, `<band>_count` |

The region table image has **two bands** (`pop` and `lit_pop`), so it reads **`pop_sum`** and
**`lit_pop_sum`**. Copy a single-band constant into it, and the `Population` column goes **null,
silently**. The keys therefore *follow the band count*: change `popTableImage()`, and `POP_SUM_KEY` /
`POP_COUNT_KEY` must change with it.

> **Two related measured rules:**
> - The *singular* `reduceRegion` prefixes even a **single** band's outputs (2026-08-08).
> - A one-band image under a **plain** (non-combined) reducer is keyed by the **reducer**: `sum`, not `pop`
>   (2026-08-09, world pair).

The §7.2 prints assert that `Population` is non-null for every unit and that the total is plausible, so a
regression cannot pass quietly (measured: **343 non-null**).

### 4.5 Optional: materialising the two time-invariant inputs

Both are **off** by default. The script is correct without them; they only remove repeated work, and their
code lives in the ⚙️ appendix at the bottom of the script.

| asset | id (default configuration) |
|---|---|
| density raster | `projects/ee-carlosmendez777/assets/bolivia/popden_dmsp30s_bolivia343_wpr2025a2024` |
| region table | `projects/ee-carlosmendez777/assets/bolivia/regions_bolivia343_wpr2025a2024_dmsp30s` |

The ids are built from the grid key (`dmsp30s`), the geography and the population source **and year**.
**Neither has been built.**

**(A) The population density raster.** ⚠️ **Store the DENSITY (people/m²), never the COUNT, and store it
ZERO-FILLED.**
- *Density, not count.* `ee.Image.pixelArea()` resolves in the **request** projection, so the inline
  `density × pixelArea` product corrects itself for any consumer that reads the weight on another grid. A
  frozen *count* would throw that correction away. (The often-quoted −13.9 % loss for a count read at
  another scale is a **prediction** made in the VIIRS-like folder, not a measurement.)
- *Zero-filled, not masked.* A **masked** density gives every border and lakeshore cell a *fractional* mask,
  `sum()` weights by it, and an asset export quantises it. The world pipeline measured weighted sums
  **8–11.5 %** apart from identical pixel values.

**(B) The region table.** The region table is itself a `reduceRegions`, and the per-year reduction hands it
to `reduceRegions` as its `collection`. Earth Engine therefore re-evaluates the whole subgraph once per
year, and the "compute `Population` once" hoist saves *nothing* on its own. Freezing it as a table asset is
what makes the hoist real.

**Adopt them in this order** — A before B, so the weighted mean's numerator and denominator come from the
same raster — following §7.4.

### 4.6 Output

**Panel CSV**, a single file at the default `N_CHUNKS = 1` (raising it produces `…_panel_c01.csv` …
chunks). The **28** columns come in this fixed order, from an explicit `selectors` list (without it, Earth
Engine infers columns from the *first* feature and silently drops any property that is null there):

```
geo_id, ine_mun_id, name, name_ascii, dept, unit_type, year, date,
Sum_NTL, Mean_NTL, PWMean_NTL, N_Lit, N_Valid, PWObsShare, Population, Area_km2, AreaEA_km2,
SumArea_NTL, N_LitW, N_ValidW, SumLit_NTL, PWMeanTV_NTL,
N_LitT, N_LitTW, Mean_NTL_T, SumLit_NTL_T, N_Gt63, SumGt63_NTL
```

- With the defaults, rows = 343 × 33 = **11,319**, confirmed on the delivered file (§7.5).
- `date` is a sortable `'YYYY'` string, redundant with `year` at this grain.
- Table features have **null geometry**, so the CSV stays a plain table.
- `Population`, `Area_km2` and `AreaEA_km2` repeat across a unit's rows. That repetition is a self-check:
  any variation within a `geo_id` means the fixed weight is not fixed.

**Boundaries.** `EXPORT_SHARED = false`, so no boundary file is exported. The VIIRS-like folder's
`ntl_popw_bolivia343_annual_boundaries.geojson` is copied into `dmsp-like-via-bolivia343-boundaries/` byte
for byte. It carries `geo_id, ine_mun_id, name, name_ascii, dept, unit_type, Population, Area_km2,
AreaEA_km2`, and it matches this panel: the anomaly notebook asserts `Population` equal to 2.2e-16 and
`Area_km2` to 2.5e-16. The parent folder's Shapefile parts are git-ignored there; take them from it if you
need a Shapefile, and read its `.dbf` as Latin-1.

> **A consumer note on the two areas.**
> - `Area_km2` is the geodesic area Earth Engine computes from the geometry it reduced over (`maxError`
>   30 m).
> - `AreaEA_km2` is the QA'd equal-area (ESRI:102033) land area from the source.
>
> They differ by **+0.25 % to +0.41 %** per unit (measured; §6.7). **Use `AreaEA_km2` for densities.**

---

## 5. The measures, and which one is your regressor  `[TEACHING]`

> **`Sum_NTL` is a quantity. `Mean_NTL` and `PWMean_NTL` are both brightnesses: same units (DN), different
> denominators, different supports. `Mean_NTL` describes the land that is lit. `PWMean_NTL` describes the
> people. And `Sum_NTL / Population` is none of the three: it is a brightness *per person*.**

### 5.1 Definitions

| column | definition | support |
|---|---|---|
| `Sum_NTL` | Σ DN over pixels with DN > 0, on the 93 m sub-grid | pixels with any light |
| `SumArea_NTL` | Σ DN × area (km²) over the same pixels | pixels with any light |
| `SumLit_NTL` | Σ DN over **lit** pixels (DN > 0). With lit = DN > 0 it equals `Sum_NTL` in every row | lit pixels |
| `Mean_NTL` | `SumLit_NTL` ÷ `N_LitW`: the mean DN of lit land | lit pixels |
| `PWMean_NTL` | Σ (`pop` × DN of the light pixel holding the cell) ÷ Σ `pop`, over WorldPop's 93 m cells | **all populated cells**, dark ones counted as 0 |
| `PWMeanTV_NTL` | the same with that year's own WorldPop weight, 2015–2024; blank before | all populated cells |
| `N_Lit`, `N_Valid` | numbers of lit (DN > 0) and of validly observed pixels (integers, light grid) | — |
| `N_LitW`, `N_ValidW` | the same two counts, **coverage-weighted**, in light-pixel equivalents | — |
| `N_LitT`, `N_LitTW`, `SumLit_NTL_T`, `Mean_NTL_T` | the strict set: the same at **DN > 9** | strictly lit pixels |
| `N_Gt63`, `SumGt63_NTL` | whole pixels, and coverage-weighted light, at **DN > 63** | pixels the top-coding correction raised above 63 |
| `PWObsShare` | Σ (`pop` where observed) ÷ Σ `pop` | share of the unit's population actually seen |
| `Population` | Σ population over the unit, native grid | fixed at the chosen year (2024) |
| `Area_km2` | geodesic polygon area, `maxError = 30` m | — |
| `AreaEA_km2` | the source's equal-area land area (ESRI:102033) | — |

**A worked row** (measured on the delivered panel: Nuestra Señora de La Paz, 2013):
- `SumLit_NTL` 19,302.35 over `N_LitW` 362.642 coverage-weighted lit pixels gives `Mean_NTL` **53.227**.
  That is checkable by hand. Dividing by the 393 whole lit pixels instead gives 49.115.
- `Sum_NTL` equals `SumLit_NTL`: with lit = DN > 0, all positive light is lit light.
- `N_Valid` is 2,678 and `PWObsShare` is 1.
- `PWMean_NTL` is **138.936** over a `Population` of 697,994.2.
- The strict set: `N_LitT` 270, `Mean_NTL_T` 74.313. Its `SumLit_NTL_T` (18,936.74) is 98.1 % of the
  unit's light.
- 92 pixels above DN 63 carry `SumGt63_NTL` 13,121.93: **68.0 %** of the unit's light comes from values
  the top-coding correction assigned (§6.5).

> **A boundary-pixel subtlety, measured live (2026-08-08, API probe).** In a weighted reduction the `sum`
> outputs are **coverage-weighted**: a pixel 30 % inside the polygon contributes 0.3 of its value. The
> `count` outputs are **integer** cardinalities. So `Mean_NTL` divides by the coverage-weighted `N_LitW`,
> never by `N_Lit`; the two differ by the unit's border share. `PWMean_NTL` is unaffected in structure: its
> numerator and denominator are both weighted sums over the same cells.

### 5.2 The identity that makes the two means comparable

Let $L$ be the lit pixels of a unit-year, $b_p$ the DN of pixel $p$, $\mathrm{pop}_p$ the fixed weight, and
$P=\sum_p \mathrm{pop}_p$ over **all** pixels. Dark pixels contribute zero to the weighted numerator, so
that sum also runs over $L$. Define

$$s=\frac{\sum_{p\in L}\mathrm{pop}_p}{P}, \qquad M_{pw}=\frac{\sum_{p\in L}\mathrm{pop}_p\,b_p}{\sum_{p\in L}\mathrm{pop}_p}$$

— the share of the unit's population living on a **lit** pixel, and the population-weighted mean DN
**among lit pixels**. Then

$$\textbf{PWMean\_NTL}=s\cdot M_{pw} \qquad\Longrightarrow\qquad \frac{\textbf{PWMean\_NTL}}{\textbf{Mean\_NTL}}=s\cdot\frac{M_{pw}}{\textbf{Mean\_NTL}}$$

Two forces pull against each other:
- $s\le 1$ is **people in the dark**: every populated but unlit pixel adds to the denominator and nothing
  to the numerator, dragging the ratio down;
- $M_{pw}/\text{Mean\_NTL}\ge 1$ is **clustering**: within the lit pixels, people concentrate on the
  *bright* ones.

In the large cities clustering wins (measured, 2013):

| city | `PWMean_NTL` / `Mean_NTL` |
|---|---|
| Nuestra Señora de La Paz | 138.9 / 53.2 = 2.6× |
| Santa Cruz de la Sierra | 89.6 / 42.9 = 2.1× |
| El Alto | 146.6 / 82.5 = 1.8× |

**In this series the dark-population term often wins.** In 2013, **145 of the 205 units** with a lit pixel
have a `PWMean_NTL` below their `Mean_NTL` (measured on the delivered panel). At the extreme, Huacaya and
Llica have a positive `Mean_NTL` and a `PWMean_NTL` of exactly 0: their lit pixels hold no residents under
the weight.

### 5.3 Which is the right regressor  `[ADVANCED — econometrics]`

| Your question | Column | Why | What will bite you |
|---|---|---|---|
| Municipal aggregate activity / GDP proxy | `log Sum_NTL`, or `log SumArea_NTL` for levels across latitude | extensive; **the only one that aggregates**: summing over units gives the department or the country | the corrections' modelled values in city cores (§6.5); mining and gas-flare light; extraction produces GDP without light |
| Growth of activity | a fitted trend of `log Sum_NTL` (pure log) **within one era** | differencing removes the fixed level bias | the 2013 → 2014 switch, and the January 2017 step (`vnl_phase`) in the VIIRS-derived era (§6.1) |
| Intensity of use of built-up land | `Mean_NTL` | intensive, land-weighted | **the denominator is endogenous** (§5.4); it falls at the switch by construction; border pixels in small units (§6.3) |
| Living standards, exposure, access per resident | `PWMean_NTL` | intensive, people-weighted, **exogenous fixed denominator** | the fixed 2024 weight; **its method** (constrained vs not, §5.6) |
| Extensive margin of electrification | the lit share `N_LitW / N_ValidW` | coverage-weighted share of land lit | it jumps at the switch (§6.1); in 2024, 84 % of units are lit at DN > 0, so the strict share (DN > 9) separates them better |
| Light per person | `Sum_NTL / pop_census` (Stata `ntl_pc_census`) | DN **per person**, with a census population of the year | it is **not** `PWMean_NTL`. WorldPop-based per-person levels are unreliable unit by unit (§6.2) |

### 5.4 The endogenous denominator  `[ADVANCED — econometrics]`

**`Mean_NTL` has an endogenous denominator; `PWMean_NTL` does not.** When a dark pixel becomes lit, it enters
`Mean_NTL`'s numerator *and* its denominator. A pixel that lights up dimly therefore **lowers** `Mean_NTL`.
Electrification, the thing you are trying to measure, moves the estimator the wrong way.

This series shows it on a national scale at the 2013 → 2014 switch, where dim pixels that were dark in 2013
(DMSP) are lit in 2014 (VIIRS-derived); why is open (§6.1):
- the lit share rises **+0.236** log points;
- the mean lit DN falls **−0.233**;
- total light moves only **+0.002** (the anomaly notebook, §1b).

TRY IT #12 shows the same unit by unit: Potosí's lit area rises from 230 to 437 pixel-equivalents, and its
`Mean_NTL` falls from 16.4 to 10.9.

That is not noise, and no fixed effect removes it: it is a *selected sample whose selection rule is a
function of the outcome*. The remedy costs nothing: **report `Sum_NTL` and `N_LitW` alongside any
`Mean_NTL`**, since `Mean_NTL = SumLit_NTL / N_LitW` and the two components move independently.

### 5.5 Three things that look like the same number and are not

1. **`PWMean_NTL` vs `Mean_NTL`.** They have different supports, so they are not nested and their
   *difference* has no interpretation. Their *ratio* decomposes as §5.2.
2. **`PWMean_NTL` vs `Sum_NTL / Population`.** The first is a brightness; the second is a brightness per
   person. Different units.
3. **A `0` vs an empty cell.** These are different claims, and `N_Valid` is what separates them:

| `N_Valid` | `N_Lit` | `Sum_NTL` | `Mean_NTL` | `PWMean_NTL` | means | unit-years |
|---|---|---|---|---|---|---|
| 0 | 0 | *(blank)* | *(blank)* | *(blank)* | **nothing was observed** — not a fact about the ground | 0 |
| > 0 | 0 | `0` | *(blank)* | `0` | observed, and dark | 4,876 |
| > 0 | 0 | > 0 | *(blank)* | ≥ 0 | observed; a lit sliver on the 93 m sub-grid that no whole lit pixel touches (at most 0.038 pixel-equivalents) | 15 |
| > 0 | > 0 | > 0 | > 0 | ≥ 0 | observed, and lit | 6,428 |

All counts are measured on the delivered panel. A blank `Mean_NTL` therefore does **not** by itself mean
"unobserved". Read `N_Valid`.

**Measured on the delivered panel:**
- **No** unit-year is unobserved: `PWObsShare` = 1 in every row, and the smallest `N_Valid` is 29.
- **The dark rows** fall on 253 units, 3,828 of them in the DMSP years.
  - **48 units are dark in all 33 years.** The most populous is Entre Ríos (Cochabamba, 36,095 residents
    under the weight).
  - In 2024, 55 units are observed and dark, and one more (Ichoca, La Paz) holds only a sliver.

Filling a blank with a zero re-asserts a claim nobody observed. If you must impute, impute explicitly and
report how many rows you touched.

> **Measured 2026-08-08 (Code Editor probe):** a band with zero valid pixels returns **0, not null**, from
> both `sum` and `count` in `reduceRegions`. The blanks in this table come *exclusively* from the licensing
> `If()`s in the script; the reducer itself never supplies them.

### 5.6 Why `PWMean_NTL` is invariant to a rescaled weight, and not to a relocated one

`PWMean_NTL` is a **ratio** whose numerator and denominator come from the *same* population raster,
integrated over the *same* cells. Any residual **scaling** of the weight within a unit cancels. Only
`Population` carries it.

**What this invariance does not cover:** a change in the *spatial distribution* of the weight inside a
unit. That is not a scale factor. It moves the weight between bright and dark pixels, and `PWMean_NTL`
follows it.
- The constrained R2025A raster puts people only on detected buildings.
- The unconstrained GP raster spreads them over land.

Swapping one for the other (TRY IT #3) moved `Population` only −3.9 %, but it moved 2013 `PWMean_NTL` by
tens of percent (measured 2026-12-03; EXERCISES E7):

| municipality | R2025A 2024 | WorldPop GP 2020 | change |
|---|---|---|---|
| Nuestra Señora de La Paz | 138.94 | 74.66 | −46 % |
| Santa Cruz de la Sierra | 89.61 | 67.39 | −25 % |
| El Alto | 146.57 | 116.93 | −20 % |
| Cochabamba | 145.57 | 115.45 | −21 % |
| Sucre | 38.68 | 19.64 | −49 % |
| Tarija | 33.75 | 22.00 | −35 % |

The eight most populous set also changes: Oruro and Sacaba enter, Potosí and Trinidad leave.

---

## 6. Measurement validity: caveats, and how to misuse this panel  `[TEACHING]`

### 6.1 The series break: the 2013 → 2014 switch, 2009–2010, and the January 2017 step

**How the source is built** (Chiovelli et al. 2026, §1; a copy is in
[`docs/chiovelli2026.md`](docs/chiovelli2026.md); AUDIT §0 summarises it with the authors' code):
- **1992–2013: DMSP-OLS.** The authors start from Li et al.'s (2020) series, which inter-calibrates the six
  DMSP satellites. They then apply two corrections:
  - **de-blooming:** light that spilled onto neighbouring pixels is removed (Cao et al. 2019, a 7 × 7
    window);
  - **top-coding:** pixels at DN ≥ 55 are replaced by draws from a truncated Pareto distribution, assigned
    by rank against the nearest year of radiance-calibrated DMSP (§6.5).
- **2014 onward: VIIRS turned into DMSP-like values.** EOG's annual VNL v2 composites (`average_masked`:
  fires and background removed) are aggregated to 30″. An extremely randomised trees model then predicts
  DMSP-like DN from them. It was trained on **2013**, the only full year of overlap, and judged by
  retraining on 2012 and predicting 2013.

**What this panel measures at the switch.** In Bolivia it is above all a **change of composition**:
- **The national total barely moves.** National total light moves **+0.002** log points into 2014.
- **Unit totals do move, by brightness.** Among the 185 units lit in all four anchor years 2012–2015, in both
  this series and the yardstick, the median change in ln total light into 2014 is **+0.418** in the dimmest
  tercile, +0.012 in the middle one and **−0.100** in the brightest. The pre-registered test PT2 compared the
  overall median (0.017) and this dim-to-bright gap (0.518) with placebo year pairs, and its gate did not
  fire. But the gap's interval is wide because of one placebo pair, 2005→2006: without it, the interval is
  [−0.384, 0.413] and the gap would lie outside it (a sensitivity, not pre-registered; AUDIT §3).
- **Why, is open.** Two mechanisms are candidates: the model lighting dim pixels that DMSP left dark, and the
  VIIRS input's change of configuration from `vcmcfg` (2013) to `vcmslcfg` (2014 on). The shipped files do
  not separate them (QUALITY §4, question 1).
- **Where the light is changes.** The lit share rises **+0.236** log points, and the mean lit DN falls
  **−0.233**. `Mean_NTL`'s change into 2014 is the largest of all 32 transitions (robust z −10.8; the
  anomaly notebook, §11).
- **It depends on how bright the unit was.** By 2013 brightness fifth:
  - the lit share rises most in the fourth fifth (+0.287);
  - `Mean_NTL` falls in the two brightest (−0.305 and −0.326);
  - `PWMean_NTL` falls in the brightest (−0.195).
- **No threshold resolves it.** The pre-registered test PT1 tried every threshold from DN 1 to 10, and none
  made the switch look like an ordinary year everywhere. The fallback chose DN > 9 for the strict columns,
  which therefore do **not** remove the switch (AUDIT §3).
- **Departments move too.** The population-weighted mean of Beni falls −0.287 log points into 2014, and
  Pando's −0.174 (the anomaly notebook).

**2009 and 2010.** National total light falls **−0.072** log points into 2009 and rises **+0.339** into
2010. The pre-registered test PT3 found every statistic inside the range of an ordinary DMSP year, so
nothing is changed (AUDIT §3). DMSP years are noisy. But 2009 is special in one way:
- **No pixel in Bolivia reaches DN 55 in 2009** (maximum 54, §6.5), so the top-coding correction changes
  nothing that year.
- The light above DN 63 is therefore **0 in 2009**, against 14.0 % of national light in 2008 and 17.9 % in
  2010.
- The 17 units that have a pixel ≥ 55 DN in some year 2007–2012 show the same 2010 step as the rest (AUDIT
  §1.8, c3).

**The January 2017 step, inside the VIIRS-derived era** (the pre-registered check VT-F). Take the dimmest
fifth of the units lit in every year 2014–2019, 40 units:
- their median Δln `PWMean_NTL` into 2017 is **0.242**, against the interval [−0.093, 0.136] of the other
  VIIRS-derived years;
- their median Δln lit share is **0.387**, against [−0.145, 0.236].

The step comes from the series' VIIRS input. **`vnl_phase` ships** in the Stata panel (0 = 1992–2013,
1 = 2014–2016, 2 = 2017–2024): control for it.

**Rules:**
- never compare a lit share or a lit mean across 2013 → 2014, with or without the strict columns;
- do not difference levels across the switch either, even of totals: the national total is continuous, but
  unit totals shift by brightness, and cross-switch changes do not validate (§13);
- use within-era windows, or era × unit effects;
- in the VIIRS-derived era, control for `vnl_phase`;
- do not read the light above DN 63 in 2009.

### 6.2 The fixed weight — its year, and its METHOD

**The year.** The weight is one cross-section for every year: WorldPop R2025A **2024**. `PWMean_NTL` is
therefore a **fixed-weight (Laspeyres-type) index**: it measures how bright the night is at the locations
where the **2024** population lived. Bolivia urbanised heavily over the span, so in 1992 the index weights
by where people will live thirty years later.
- **Never attribute a change in `PWMean_NTL` to people moving**: by construction it cannot see them.
- For 2015–2024, `PWMeanTV_NTL` uses each year's own weight. Over 2015–2023, its gap to `PWMean_NTL` has a
  median of −0.23 %, and runs from −1.7 % to +0.4 % (5th–95th percentile, units with light; measured on the
  delivered panel).

**The method.**
- R2025A is **built-footprint-constrained**: a pixel with no detected building gets no people.
- The older GP series is **unconstrained**: people are spread across land by a model.

Switching from one to the other nearly halves La Paz's 2013 `PWMean_NTL` and halves Sucre's (§5.6), while
barely moving the totals.
- **`PWMean_NTL` levels from two weight methods are not comparable**, and neither is "the" truth.
- TRY IT #3 changes the **year and the method at once** (GP's newest year is 2020). ⚠️ To isolate the
  method, compare `POP_SOURCE = 'worldpop_gp'` with `POP_SOURCE = 'worldpop_r2025a'` + `POP_EPOCH = 2020`.
  That pairing has **not** been measured.

**The control total.** R2025A is adjusted to a UN-based national total.
- Its Bolivia 2024 total on these units is **12,326,589**. The 2024 census counted **11,365,333** (INE), so
  WorldPop is **+8.5 %**.
- By department, WorldPop's totals run from **−46 %** (Pando) and −31 % (Oruro) to **+48 %** (Potosí)
  against the census.

`Population` is a modelled weight, not a census count. **For per-person measures use census population**:
the Stata panel ships `pop_census` (interpolated, every year) and `ntl_pc_census`. `PWMean_NTL` is much less
exposed, because a ratio within a unit cancels an error in the unit's total.

### 6.3 Small units, border pixels — and what the annual grain buys you

**Border pixels.** The light grid is coarse, and the smallest municipalities are a handful of pixels:
- **Tito Yupanqui:** 12.9 km², **15.7 pixel-equivalents**, touching 29 whole pixels, with 508.4 populated
  93 m cells;
- Nazacara de Pacajes: 18.4 km²;
- Huatajata: 19.5 km².

In units this small, most pixels straddle the border.
- `Mean_NTL` divides by the coverage-weighted count, and the light is summed on WorldPop's 93 m cells, so a
  border pixel's light goes to the side where its cells lie.
- **In 162 lit unit-years less than one pixel-equivalent of lit land lies inside the unit** (`N_LitW < 1`).
  There `Mean_NTL` is the DN of a pixel mostly outside the unit.

**Rule:** for units below ~50 km², prefer `PWMean_NTL` and `Sum_NTL` over `Mean_NTL`, and check `N_LitW`
before reading a level.

**Masking.** Annual composites average away the cloud and moonlight that mask single nights. Measured:
`PWObsShare` = 1 in every row. **Rule:** treat any `PWObsShare` < 1 or `N_Valid` shortfall in a future run as
a finding about the composite, not weather.

### 6.4 Blooming, and light where nobody lives

Light spreads beyond the surfaces that emit it, inflating lit-pixel counts and `Sum_NTL` near dense
settlement and across administrative boundaries. **This source removes most of it** (de-blooming, §6.1).
The authors note that the correction raises the share of unlit pixels: worldwide from 92 % to 95 % in 1992.

What remains is light that falls where nobody lives. The pre-registered check PT5 measured it: the
**non-residential share** is **6.9 %** of national light in 1992, 7.5 % in 2013 and **12.8 %** in 2024. Under
PT5's rule that is **material** (AUDIT §3), so the Stata panel ships `nonres_share` and `ntl_sum_res`, and
national and department statistics are reported on both totals. Potosí is the most affected department: 5.9 % of national light in 2024, 4.4 % of residential light.

**Rule:** treat `N_Lit` as an upper bound on lit area, and be sceptical of small units adjacent to large
bright ones.

### 6.5 DMSP: saturation, and the top-coding correction

**Raw DMSP stops at 63.** The sensor stores small integers from 0 to 63 (a 6-bit range), and a city core is
recorded at 63 whatever its true brightness. TRY IT #2 shows it: on NOAA's raw series, **every image's
maximum is exactly 63**.

**This source replaces the top-coded pixels.** Pixels at DN ≥ 55 (55 rather than 63, because mid-50s values
are already averages of saturated readings) are replaced by draws from a truncated Pareto distribution
(α 1.5, between 55 and 2,000). The draws are assigned by each pixel's rank in the nearest year of
radiance-calibrated DMSP. So **values above 63 are part of the design**. The maximum DN of each year over
the units' bounding box (measured):

| years | maximum DN |
|---|---|
| 1992–1999 | 243, 103, 69, 191, 163, 322, 268, 425 |
| 2000–2008 | 466, 535, 420, 310, 157, 191, 115, 201, 146 |
| **2009** | **54**: no pixel reaches the top-coding range |
| 2010–2013 | 264, 438, 640, 517 |
| 2014–2024 (VIIRS-derived) | 321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363 |

**How much of the light the correction carries** (the validation notebook, F2):
- **Light in pixels above DN 63:** between 1.2 % (1994) and 37.9 % (2013) of national light in the DMSP years
  other than 2009, and 40.1–46.4 % in the VIIRS-derived years.
- **The units with such a pixel** number 0–15 in the DMSP years and 14–20 after.
- **In a city it can be most of the light:** 68.0 % of La Paz's light in 2013 (§5.1).

**Rules:**
- read `SumGt63_NTL / Sum_NTL` to see how much of a unit's light is modelled;
- never compare this asset's DN with raw DMSP DN: they are different variables;
- never compare either with radiance.

### 6.6 The latitude tilt

Reductions run on the native EPSG:4326 grid, so the true ground area of a pixel declines with the cosine of
latitude. Bolivia spans ~9.7 °S to ~22.9 °S.
- Measured on the delivered panel, the mean area of a unit's lit pixels (`SumArea_NTL / Sum_NTL`) runs from
  **0.790 to 0.843 km²** across unit-years (+6.7 %).
- `Sum_NTL`, `N_Lit` and `N_Valid` carry that tilt. The two means, being ratios over the same pixels, do
  not.
- **`SumArea_NTL`** (DN × km²) is the tilt-free total for level comparisons. Growth is unaffected: a unit's
  pixels never change size.

**Rule:** do not convert `N_Lit` to an area by multiplying by a nominal cell size without saying so.

### 6.7 Boundary vintage, names, water — and the two areas

**Vintage.** The limits are SDSN Bolivia's 2025 compilation of the **official** municipal limits. The
source's own fact sheet notes that boundary disputes persist in almost every municipality: they are the
latest official limits, not settled ones.

**Keys and names.** Join on **`geo_id`** (to boundaries) or **`ine_mun_id`** (to INE tables, read as
**text**), never on `name`.

**Water.** Lakes and salt flats are excluded from every unit by design (§3). A unit bordering the Salar de
Uyuni or Lake Poopó has a *land* area, and its light statistics never see the salt flat.

**The two areas.** Measured on this fork's print-only Run:

| | geodesic `Area_km2` | equal-area `AreaEA_km2` |
|---|---|---|
| total | 1,072,371.41 km² | 1,068,782.57 km² |
| per-unit range of the difference | +0.25 % to +0.41 % | |

The difference is always positive and larger nearer the equator. That signature is consistent with Earth
Engine's `area()` integrating on a **sphere** of Earth's mean radius, while ESRI:102033 integrates on the
WGS84 **ellipsoid**. This is an inference from the pattern. The script asserts the band (`[+0.002,
+0.006]`, MUST), so a geometry problem announces itself.

**Rule:** use `AreaEA_km2` for densities.

### 6.8 Ways to misuse this panel, listed explicitly

- Quoting a single municipality-year level as a fact about the ground, especially for a unit below ~50 km².
- Reading `Mean_NTL` as "the brightness of the municipality" (it is the brightness of the *lit part*).
- Reading a blank `Mean_NTL` as "unobserved" (it means no lit pixel — §5.5).
- Filling blank cells with zeros.
- Comparing a lit share, a lit mean or a strict-threshold column across 2013 → 2014.
- Differencing across the switch, or over 1992 → 2024, and calling it growth.
- Ignoring `vnl_phase` in VIIRS-derived-era trends.
- Comparing these DN with radiance, or with raw DMSP DN.
- Comparing `PWMean_NTL` levels built on different population rasters or methods (§5.6).
- Attributing a `PWMean_NTL` trend to migration, or reading 1992 levels as 1992 exposure.
- Joining on `name`, or on an `ine_mun_id` that a spreadsheet has turned into a number.
- Summing `Population` from the panel and calling it the census.

### 6.9 Paste-ready footnotes  `[ADVANCED — econometrics]`

**F1 — construction.**
> Nighttime-light variables are built from the harmonized DMSP-like series of Chiovelli et al. (2026)
> (digital numbers on a 30-arc-second grid), aggregated to Bolivia's 343 municipalities and indigenous
> territorial units (SDSN Bolivia 2025 official municipal limits; INE 2024 codes). For unit *i* in year *t*
> we compute:
> - `Sum_NTL`, the sum of DN over lit pixels (DN > 0);
> - `Mean_NTL`, `Sum_NTL` divided by the coverage-weighted number of lit pixels;
> - `PWMean_NTL`, the population-weighted mean of DN over **all** populated cells, with unlit cells
>   entering as zero.
>
> Population weights are WorldPop R2025A (100 m, building-footprint-constrained) for 2024, summed on their
> native grid; their total over the 343 units is 12.33 million. Light sums are taken on the same 3-arc-second
> grid, each cell carrying its share of the light pixel that holds it. All reductions are pinned to each
> raster's native projection in Google Earth Engine.

**F2 — the series break.**
> The light series (Chiovelli et al., 2026) is DMSP-OLS for 1992–2013, corrected for blooming and for
> top-coding, and VIIRS converted to DMSP-like values by a model trained on 2013 for 2014 onward. At the
> 2013–2014 switch, national total light changes by 0.2 % while the lit share rises by 0.24 log points and
> the mean lit value falls by 0.23. We therefore [restrict the sample to one era / allow era-specific unit
> effects], do not compare lit-area measures across the switch, and control for a January 2017 step in
> the VIIRS input.

**F3 — coverage.**
> Every unit-year is fully observed (`PWObsShare` = 1). The DMSP years see light in few units: 96 of 343 in
> 1992 and 216 in 2012; 48 units are dark in every year. For dark unit-years `Mean_NTL` is undefined and
> `Sum_NTL` and `PWMean_NTL` are zero; log specifications drop them unless a lit indicator or log(x + ε) is
> used.

**F4 — the fixed, constrained weight.**
> The population weight is fixed at its 2024 cross-section for every year, so `PWMean_NTL` is a
> **fixed-weight index**: it measures how bright the night is at the locations where the 2024 population
> lived, and by construction does not track internal migration. The weight is
> building-footprint-constrained. Replacing it with an unconstrained raster (WorldPop Global Project 2020)
> lowers `PWMean_NTL` by 20–49 % in six of the largest municipalities, while changing the national population
> total by under 4 %. Our levels are therefore specific to the constrained weight, and we [report results
> under both / use within-unit changes only].

**F5 — the two means are not nested.**
> `Mean_NTL` and `PWMean_NTL` share units but not supports: the former averages over lit pixels, the latter
> over all populated cells. Their ratio decomposes as *s* · (*M_pw* / `Mean_NTL`), where *s* is the share of
> population on lit pixels. `Mean_NTL` also has an **endogenous denominator**: a newly lit pixel enters both
> its numerator and the lit-pixel count, so electrification at the extensive margin can lower `Mean_NTL`
> while raising `Sum_NTL`. We therefore report `Sum_NTL` and the lit area alongside any specification using
> `Mean_NTL`.

**F6 — spatial measurement error.**
> The light source removes most blooming, but light still falls on uninhabited pixels (6.0–12.8 % of
> national light; it rises within each era, 6.9 → 7.5 % over 1992–2013 and 9.1 → 12.8 % over 2014–2024, and
> steps up at the 2013→2014 switch and into 2017). In city cores, values above the sensor's ceiling of 63 are draws from a fitted
> distribution, assigned by rank. Pixels straddling a boundary contribute their covered fraction to sums.
> Ground pixel area declines with latitude, by 6.7 % across Bolivia; we use the area-weighted total
> (DN × km²) for level comparisons.

**F7 — boundaries.**
> Units follow the 2025 official municipal limits compiled by SDSN Bolivia, which exclude water bodies and
> salt flats (Salar de Uyuni, Lakes Poopó and Uru Uru); light and population over those surfaces are
> therefore not attributed to any unit. Official limits remain disputed in many municipalities.

---

## 7. Verification

### 7.1 Local

`node --check ntl-popweighted-bolivia-adm3-dmsp-like.js`. This is the **only** local check of the script
that exists: it uses the Code Editor's `ee` / `ui` / `Map` runtime globals and cannot run under Node.

Two further checks, both measured 2026-12-03:
- **A comment-stripped `diff`** against the parent script shows only the §0 departures (79 code lines
  added, 25 removed).
- **The code fingerprint.** The SHA-256 of the script with comments stripped is
  `106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229`. It equals that of the copy that
  exported the panel, so every later edit is a comment (AUDIT §2).

### 7.2 On Run (cheap prints — these always run)

Recorded on the **2026-12-03** print-only Run of the delivery code (`VERIFY_ASSETS = true`, full span),
unless stated:

| print | recorded value |
|---|---|
| RESOLVED CONFIG *(derived from the code)* | lights `dmsp_like_econ` / `b1` / annual; population `WorldPop/GP/100m/R2025A/v1/pop` / `population` / 2024 / `BOL`; boundaries `…/bolivia/bolivia343`, key `geo_id`, depts ALL; slug `bolivia343_dmsplike_annual` |
| DN checks — band precision over the composites | **`["int"]`** (MUST) |
| DN checks — lowest minimum over all years | **0** (MUST be ≥ 0) |
| DN checks — maximum of each year | the table in §6.5 (RECORDED) |
| Strict threshold — min DN among strictly lit pixels, latest year | **10** (MUST be > 9) |
| Lights NATIVE scale | **927.6624195666301** m |
| Claimed / native scale | **1.0780** — inside the MUST bracket `[0.7, 1.45]` |
| Grid uniformity — distinct (CRS, transform) | **one** (EPSG:4326, 0.0083333333°, origin −180, 75) |
| Key uniqueness — units, distinct `geo_id`, distinct `ine_mun_id` | **343 / 343 / 343** (MUST be equal) |
| Departments matched | La Paz 87, Santa Cruz 56, Cochabamba 48, Potosí 42, Oruro 35, Chuquisaca 29, Beni 20, Pando 15, Tarija 11 |
| Geometry types | Polygon 331, MultiPolygon 12 |
| Unit types after the INE override | municipality **335**, indigenous_autonomy **5**, tioc **3**; units changed **1** (MUST equal the one listed: Uru Chipaya) |
| Area check — min / max of (`Area_km2` / `AreaEA_km2` − 1) | **+0.00249 / +0.00408** — inside the MUST band `[+0.002, +0.006]` |
| Area totals — geodesic, equal-area | **1,072,371.41** / **1,068,782.57** km² |
| Total population | **12,326,588.92** |
| Population series — max \|rel diff\| of its 2024 row vs `Population` | **0** (MUST be ~0) |
| Time-varying vs fixed weight in 2024, three smallest units | **0** (MUST be ~0: the same raster) |
| Composites in panel; span | **33**; **1992 → 2024** (12 and 2013 → 2024 under `CLASS_MODE`) |
| Period uniqueness | **33 = 33** |
| Chunk manifest; invariants | `[[1, 33, "1992", "2024"]]`; **33 = 33 = 33** (MUST) |
| Geometry gate | **9.7e-12** (1.2e-11 on an earlier Run; MUST be ~0) |
| `CLASS_MODE` rows | **96** (8 units × 12 years) |
| Outputs | `CLASS_MODE`: "NO export task was queued". `VERIFY_ASSETS`: "EXPORTS SUPPRESSED" |

Every `MUST` print passed on that Run, including the boundary schema and field guards and the two ocean
nodata guards. Those prints are the parent's, unchanged, and their values here were read as passing
rather than transcribed.

The span and the unit count are **recorded, not asserted**: a hardcoded "expect 33" would go quietly false
the moment the window changed. The `MUST` rows are invariants.

> If a future Run disagrees with any row above, correct **this document**, not the code — then find out
> what changed.

### 7.3 Previews (`RUN_PREVIEWS`, off by default)

The preview reductions are **full-scale** `reduceRegions` over every unit: `.limit()` runs *after* the
reduce, so it saves nothing. They include the **support gate** (max |weight total / table `Population` − 1|
over all units, which **MUST be ~0**). **`RUN_PREVIEWS` has not been Run on this fork.** The population
chain is the parent's, so the gate should read float noise. Record it if you run it.

### 7.4 Adopting the optimisation assets (§4.5) — **blocking gates**

A grid mismatch does not raise an error. It shifts every `Population` and `PWMean_NTL` by a constant factor.
**Read the gate numbers before trusting any panel built on an asset.**

The word "blocking" is true in code. Whenever `VERIFY_ASSETS`, `EXPORT_POPDEN` or `EXPORT_REGIONS` is on, the
delivery exports are **not queued at all**, and a print says so. You cannot build an asset and ship a panel
in the same Run. The whole appendix is additionally **inert under `CLASS_MODE`**.

**Adoption is provisional.** The gates compare an asset against the inline chain, so the asset id has to be
*set* for the gate to have something to test. While `VERIFY_ASSETS` is on, no delivery can queue, which is
what makes it safe to set the id before the gate has passed.

1. `EXPORT_POPDEN = true` → Run → check the printed export **bounds** (Bolivia-sized) → start the
   density-asset task (ask the project owner first).
2. When it finishes: `EXPORT_POPDEN = false`, then `POPDEN_ASSET = POPDEN_ASSET_ID` **together with**
   `VERIFY_ASSETS = true` → Run → read the **A1 gate**. The max |relative difference| in `Population`,
   asset vs inline, **must be < 1e-6**. **If it fails, set `POPDEN_ASSET` back to `null`.**
3. With `POPDEN_ASSET` adopted and `VERIFY_ASSETS` still on: `EXPORT_REGIONS = true` → Run → start that task.
4. When it finishes: `EXPORT_REGIONS = false`, then `REGIONS_ASSET = REGIONS_ASSET_ID` (still under
   `VERIFY_ASSETS = true`) → Run → read the **A2 gate**:
   - row count (343);
   - non-null `Population` count;
   - max |relative difference| vs the live reduction, ~0;
   - `Area_km2` recomputed from the asset's geometry matching the stored value.

   **If it fails, set `REGIONS_ASSET` back to `null`.**
5. Both gates passed → turn `VERIFY_ASSETS` **off**.

> **Neither gate has ever been run**, because neither asset exists.

### 7.5 On the delivered files — MEASURED 2026-12-03

**Export record** (Task Manager; owner-approved):

| task | runtime | EECU-seconds |
|---|---|---|
| `ntl_popw_bolivia343_dmsplike_annual_panel` (CSV), task `QEVQMUCEVCIDQOZXGM4FV7MC`, attempt 1 | 16 min | 59,853.88 |

The four diagnostic tables (H, N, F, V) were exported earlier the same day; AUDIT §2 records them.

**The panel CSV** (2,856,158 bytes, SHA-256 `c0a6664d…`). Every check passed:

| check | result |
|---|---|
| rows | **11,319** = 343 × 33, columns exactly the script's 28 `OUT_COLS` |
| `geo_id` | 343 distinct, each present in all years **1992 → 2024** |
| duplicate (`geo_id`, `year`) | **0** |
| `ine_mun_id` | six-digit text with its leading zero, in every row |
| `Population`, `Area_km2`, `AreaEA_km2` | constant within each unit, and identical to the VIIRS-like panel's (same weight, same grid); Σ `Population` = **12,326,588.92** |
| `Mean_NTL` | equals `SumLit_NTL / N_LitW` to 1e-12, and is ≥ 1 wherever it exists |
| `Mean_NTL_T` | equals `SumLit_NTL_T / N_LitTW`, and is ≥ 10 (to float precision) wherever it exists |
| blanks | `Mean_NTL` **4,891** cells, exactly the unit-years with `N_Lit = 0`; `Mean_NTL_T` **8,794**, exactly those with `N_LitT = 0`; `PWMeanTV_NTL` before 2015 (**7,889** = 343 × 23) |
| dark rows | **4,876** rows carry `Sum_NTL = 0`, on 253 units: 3,828 in the DMSP years, 55 in 2024 |
| coverage | `PWObsShare` = 1 everywhere; the smallest `N_Valid` is 29 |
| national totals | the sub-grid `Sum_NTL` exceeds the light-grid diagnostic H by 0.020–0.026 % in every year (AUDIT §2) |

**The boundary file** is the parent's GeoJSON, copied unchanged. The anomaly notebook re-checks it against
the panel on every run (§11).

**The Stata build** passes every assertion, and the independent cross-check passes 86 of 86 (§12).

---

## 8. How to run

> **Students and first-time users: use §8.1 (`CLASS_MODE`) instead, and stop after step 3 here.** Step 5
> writes to the owner's Google Drive and spends the project's shared compute quota.

1. Open the [Earth Engine Code Editor](https://code.earthengine.google.com), project `ee-carlosmendez777`
   (or any project that can read the boundary asset — §3's sharing note).
2. Paste `ntl-popweighted-bolivia-adm3-dmsp-like.js` into a new script. Set `CLASS_MODE = true` → **Run**.
   This is a check, under a minute, that everything resolves, with a chart and no task.
3. Set `CLASS_MODE = false` and `VERIFY_ASSETS = true` → **Run**. This is the full-span, **no-queue**
   diagnostics Run. Read every §7.2 print against the recorded values.
4. *(Optional)* Build and verify the two optimisation assets following §7.4.
5. Restore `VERIFY_ASSETS = false` → **Run**. One task queues: the panel CSV (with `EXPORT_SHARED = false`,
   the boundaries and the WorldPop series are not queued again). **Ask the project owner before starting
   it.** It lands in the Drive `gee` folder. Measured cost of the delivery: **16 minutes, 59,853.88
   EECU-seconds** (§7.5).
6. Download the file and run the §7.5 checks. Then follow `REPLICATION.md` (in the data folder) to rebuild
   everything downstream: the benchmarks, the measurement and switch tests, the notebooks, the Stata panel
   and the claims register.

### 8.1 Running this in a class

Set `CLASS_MODE = true`:
- the window collapses to the last `CLASS_PERIODS` years (12: 2013–2024);
- the panel covers the `CLASS_UNITS` most populous municipalities (8 under the default weight: Santa Cruz
  de la Sierra, El Alto, Nuestra Señora de La Paz, Cochabamba, Potosí, Tarija, Sucre, Trinidad);
- a table and a line chart print in the Console;
- **no export task is queued at all**: the `Export` calls are structurally unreachable;
- every derived output name gains a `_classdemo` suffix.

Measured 2026-12-03: the classroom panel works on this 30″ source with the 93 m sub-grid, and the table and
chart arrive in under a minute.

`DEPTS = ['La Paz']` (TRY IT #1) is a natural classroom subset: 87 municipalities, from El Alto to Lake
Titicaca's island units.

Students should never start an export task. `EXERCISES.md` is written so that no exercise can queue one:
every exercise runs under `CLASS_MODE`, or pairs `CLASS_MODE = false` with `VERIFY_ASSETS = true` (as TRY IT
#7 and the manifest exercise do).

> **Export tasks write to the requester's Drive and consume the project's Earth Engine compute quota.** Ask
> before starting them. In this repo, an *"Image.load: Asset … does not exist or doesn't allow this
> operation"* failure has twice been **quota exhaustion** putting the project in restricted mode, not a
> missing asset. **Check the quota first.** `EXCLUDE_IMAGES` stays **empty**.

---

## 9. References

- Chiovelli, G., Michalopoulos, S., Papaioannou, E., & Regan, T. (2026). *Illuminating the Global South.*
  The Economic Journal, [doi:10.1093/ej/ueaf134](https://doi.org/10.1093/ej/ueaf134). Data: *Harmonized
  Nighttime Lights, 1992–2025*, Zenodo, [doi:10.5281/zenodo.20558766](https://doi.org/10.5281/zenodo.20558766)
  (CC BY 4.0); this panel uses the `bloomtopcode_fix` file. A copy of the paper is in `docs/chiovelli2026.md`.
- Li, X., Zhou, Y., Zhao, M., & Zhao, X. (2020). *A harmonized global nighttime light dataset 1992–2018.*
  Scientific Data, 7, 168.
- Cao, X., Hu, Y., Zhu, X., Shi, F., Zhuo, L., & Chen, J. (2019). *A simple self-adjusting model for
  correcting the blooming effects in DMSP-OLS nighttime light images.* Remote Sensing of Environment, 224.
- Elvidge, C. D., Zhizhin, M., Ghosh, T., Hsu, F.-C., & Taneja, J. (2021). *Annual time series of global
  VIIRS nighttime lights derived from monthly averages: 2012 to 2019.* Remote Sensing, 13(5), 922 — the VNL v2
  series behind the 2014+ values.
- SDSN Bolivia (2025). *Límites Municipales Bolivia 2025* — fact sheet and `QA_REPORT.md` in
  `data-quarcs/bolivia343/`.
- INE Bolivia — Censo de Población y Vivienda 2024, municipio/TIOC codes (REDATAM).
- Earth Engine Data Catalog — [WorldPop Global Project Population Data](https://developers.google.com/earth-engine/datasets/catalog/WorldPop_GP_100m_pop)
  and the R2025A release (`WorldPop/GP/100m/R2025A/v1/pop`); [DMSP-OLS Nighttime Lights](https://developers.google.com/earth-engine/datasets/catalog/NOAA_DMSP-OLS_NIGHTTIME_LIGHTS).
- Earth Engine guides — [Reducers](https://developers.google.com/earth-engine/guides/reducers_intro),
  [Reducing regions](https://developers.google.com/earth-engine/guides/reducers_reduce_region),
  [Resampling and reducing resolution](https://developers.google.com/earth-engine/guides/resample),
  [Client vs server](https://developers.google.com/earth-engine/guides/client_server).
- Repo companions — `../ntl-popweighted-bolivia-adm3-viirs-like/README.md` (the parent), and
  `../ntl-popweighted-world-adm1/README.md` (where the pinned-grid and zero-fill fixes were measured).

---

## 10. File inventory

| file | what it is |
|---|---|
| `ntl-popweighted-bolivia-adm3-dmsp-like.js` | the pipeline: CONFIG, resolution, inputs and chunking, the zero-filled population weight, the region table and verification prints, map, per-year reduction, previews, boundaries, outputs, and an advanced appendix. A configuration fork of the VIIRS-like script (§0) |
| `PRIMER.md` | remote sensing from zero, the beginner layer read before anything else |
| `README.md` | this handoff document and methods appendix |
| `EXERCISES.md` | the lab sheet |
| `AUDIT.md` | the pre-registered tests and decision rules, the amendment, the freeze record and deviation log, the construction checks, the results and findings, and the cold read |
| `AGENTS.md`, `CLAUDE.md` | orientation for reviewers and AI agents |
| `bolivia343_dmsplike_space_time_anomalies.ipynb` / `.html` | the exploration notebook (§11) |
| `bolivia343_dmsplike_validation.ipynb` / `.html` | the pre-registered validation of levels and growth (§13) |
| `build_bolivia343_dmsplike_panel_dta.do`, `build_bolivia343_dmsplike_panel_dta_notes.do` | build the `.dta`, its CSV twin, its codebook and its notes (§12) |
| `check_bolivia343_dmsplike_panel_dta.py` | the independent Python cross-check of the `.dta` (86 checks) |
| `build_bolivia343_benchmarks.py` | builds the INE and Atlas benchmark files from `inputs/` (byte-identical outputs to the parent's) |
| `verify_bolivia343_dmsplike_claims.py` | the claims register: recomputes every documented number from the files and writes `CLAIMS.md` |
| `tools/` | the diagnostics exporter (`ee_diagnostics_bolivia343_dmsplike.js`), the print-only probe (`ee_probe_dmsplike_max55.js`) and its table builder, the test builders (`build_threshold_test_dmsplike.py`, `build_seam_tests_dmsplike.py`, `build_measurement_tests_dmsplike.py`), `build_light_diagnostics.py`, the two notebook builders and their narrative writers, the INE REDATAM readers, `compare_outputs.py`, and the rebuild script |
| `inputs/` | byte copies of every input with provenance and SHA-256: boundaries, INE census and GDP tables, the SDSN Atlas, the Earth Engine diagnostic tables and probe, and the yardstick copied from the VIIRS-like panel |
| `docs/chiovelli2026.md` | the light source's paper, as Markdown |
| `publish/`, `publish_to_data2026e.sh` | the data package's README, licence and citation files, and the script that assembles the package for `quarcs-lab/data2026e-bolivia343-nlt-chiovelli2026` |
| `dmsp-like-via-bolivia343-boundaries/ntl_popw_bolivia343_dmsplike_annual_panel.csv` | **the delivered panel**, 11,319 rows × 28 columns |
| `…/ntl_popw_bolivia343_dmsplike_annual_panel.dta`, `…_full.csv`, `…_codebook.{log,pdf}`, `…_variables.csv` | **the Stata panel** (§12), its CSV twin, its codebook and its machine-readable variable dictionary |
| `…/ntl_popw_bolivia343_annual_boundaries.geojson`, `…/pop_bolivia343_wpr2025a_2015_2024.csv` | the boundaries and the yearly WorldPop series, copied unchanged from the VIIRS-like folder |
| `…/bolivia343_census_benchmarks.csv`, `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv` | the benchmarks |
| `…/bolivia343_dmsplike_light_diagnostics.csv` | per unit-year: the non-residential and fire shares, and GAIA impervious surface |
| `…/bolivia343_dmsplike_threshold_test.json`, `…_seam_tests.json`, `…_measurement_tests.json` | the pre-registered tests' outputs: PT1; PT2 and PT3; PT4, PT5 and VT-F |
| `…/bolivia343_dmsplike_anomalies.csv` | the anomaly inventory (§11) |
| `…/METHODS.md`, `references.bib`, `DATA_GUIDE.md`, `QUALITY.md`, `DECISIONS.md`, `REPLICATION.md`, `CLAIMS.md`, `CHANGELOG.md` | the package documentation |

**Outputs as Earth Engine writes them (Google Drive `gee/`), with the default configuration:**
`ntl_popw_bolivia343_dmsplike_annual_panel.csv` (a single file; the `_c01` suffix appears only when
`N_CHUNKS > 1`). With `EXPORT_SHARED = true`, the boundary GeoJSON and Shapefile and the WorldPop series
would also be written, under this fork's slug. With `DEPTS` set, the slug gains the department (e.g.
`ntl_popw_bolivia343_lapaz_dmsplike_annual_panel.csv`).

---

## 11. The anomaly notebook — `bolivia343_dmsplike_space_time_anomalies.ipynb`

The notebook reads the delivered files from `dmsp-like-via-bolivia343-boundaries/` and re-runs the §7.5
checks as hard assertions. It then analyses four measures, all as `log(x + ε)`:
- `PWMean_NTL`;
- light per person, `Sum_NTL` ÷ census population;
- `Mean_NTL`;
- the lit share, `N_LitW / N_ValidW`, lit at DN > 0.

It is built by `tools/build_anomaly_notebook.py`, with the prose in `tools/anomaly_notebook_narrative.py`,
and its growth and convergence statements are repeated on pure logs. It runs every dynamic over **three
windows**: 1992–2024, the DMSP era 1992–2013, and the VIIRS-derived era 2014–2024. Its detectors are the
VIIRS-like notebook's, unchanged (AUDIT §1.5); what is adapted is the eras, the windows and three context
tags: `switch` (2013–2015), `sensor-2009` (2008–2011) and `system-step` (2016–2018, on because VT-F shipped
`vnl_phase`).

**Headline results** (every number is printed by a notebook cell):
- **The switch is a composition shift**, as §6.1 describes. Measured by the opposite-sign move of the lit
  share and the lit mean, it is only the third largest of the series, after 2004 and 1993.
- **Spatial clustering** is positive in every year and measure (p ≤ 0.001). Moran's I of `PWMean_NTL` is
  0.268 in 1992, 0.379 in 2013, 0.380 in 2014 and 0.355 in 2024, so the switch does not move it. The lit
  share is the most clustered (0.403 in 1992, 0.511 in 2024).
- **σ-convergence depends on the transform.**
  - On `log(x + ε)`, the dispersion of `PWMean_NTL` rises from 1.194 (1992) to 1.912 (2013), then stays
    flat (1.851 in 2014, 1.861 in 2024).
  - On pure logs over lit units, it falls within each era: from 2.818 (1992) to 2.556 (2013), and from
    2.350 (2014) to 2.221 (2024).
- **Rank stability** is lowest into 1993 for all four measures. Across the switch, Kendall's τ of
  `PWMean_NTL` is 0.866.
- **Anomalies.**
  - The detectors flag one-year spikes and dips (|z| > 5 against era-specific noise), piecewise-linear
    level shifts and trend changes, and spatial outliers. The DMSP years are 2.3–3 times noisier than the
    VIIRS-derived ones (for `PWMean_NTL`, a noise scale of 0.205 against 0.079).
  - Together they write **4,622 rows on 299 units** to `bolivia343_dmsplike_anomalies.csv`, 3,770 distinct
    flags. Each row carries its context tags and a cross-measure `corroboration` count.
  - 723 rows are **candidates** (564 in the DMSP years, 159 in the VIIRS-derived ones). The working
    shortlist is **56 municipalities** with a candidate that at least three measures corroborate.
  - The most corroborated: Laja, Vallegrande, Nuestra Señora de La Paz, San Miguel de Velasco, Cuatro
    Cañadas, San Borja and Uyuni.
  - These are candidates for ground-truthing, not explained events.

The thresholds are named constants in the notebook's first code cell. The narrative was written from the
executed outputs.

---

## 12. The Stata panel — `ntl_popw_bolivia343_dmsplike_annual_panel.dta` (v1.0, 2026-12-03)

**Purpose.** A self-documenting long panel to distribute to colleagues who analyse it in Stata. The geometry
is deliberately left out; it merges back on `geo_id`. Every file is in `dmsp-like-via-bolivia343-boundaries/`:
- the `.dta`, 11,319 × 65, and its CSV twin `…_full.csv`;
- its codebook (`…_codebook.log` and `.pdf`) and machine-readable dictionary (`…_variables.csv`);
- `DATA_GUIDE.md`, the guide to hand over with it.

**Owner decisions (2026-12-03):** Stata variable names identical to the VIIRS-like panel's wherever the
concept is the same, with DN in the labels; `.dta` format 118 (Stata 14+); version 1.0; CC BY 4.0, credit
"Mendez, C. (2026) … Nagoya University".

**Layout.**

| group | variables |
|---|---|
| identifiers | `mun_id geo_id ine_mun_id mun_name mun_name_ascii dept dept_code unit_type unit_type_code` |
| time / era | `year era vnl_phase` (`era`: 1 = DMSP 1992–2013, 2 = VIIRS-derived 2014–2024) |
| light measures | `ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_res ntl_sum_lit_t ntl_sum_gt63 ntl_mean_lit ntl_mean_lit_t` |
| coverage | `n_px_lit n_px_lit_t n_px_gt63 n_px_valid n_px_lit_w n_px_lit_t_w n_px_valid_w pw_obs_share` |
| population, areas | `pop_2024 pop_census pop_census_method pop_wp area_ea_km2 area_geod_km2` |
| derived | `lit_share lit_share_t ntl_pc ntl_pc_census ntl_pc_wp`; `ln_*` = ln(x + ε) of four measures; `lnp_*` = pure logs of nine |
| light diagnostics | `nonres_share fire_share gaia_imperv_px flag_light_pc10` |
| anomaly flags | `anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob anom_shortlist` |

Compared with the VIIRS-like panel, the VIIRS-only variables are dropped (`viirs_phase`, `partial_year`,
`viirs_partial_yr`, `month_n`, `month_rse`, `fire_excess_share`). The strict set, the above-63 pair,
`vnl_phase` and `fire_share` are added. The CSV's `date` column is dropped: the build asserts that it equals
`year`.

**Documentation inside the file:** a label on every variable; `notes` on the variables (formula, units,
source, the meaning of missing, measured counts); `char` entries for the CSV name, units, source, formula and
each `ε`; and eleven `_dta` notes (content, citation and licence, sources, eras, construction, geometry,
credibility, build, quality and replication, versions).

**How it is built and checked.**
- `build_bolivia343_dmsplike_panel_dta.do` (built with Stata 19 SE in batch) asserts every structural fact as
  it goes: 343 × 33, strongly balanced; unique keys; constants constant; the population total; each blank
  exactly where its licence says; the nesting of the strict and above-63 sums. One bound needs a tolerance
  of 1e-8: two Earth Engine reductions of the same pixels differ by up to 4.2e-9 in Colcapirhua. It then
  signs the data (`datasignature`), saves with `saveold, version(14)`, and writes the codebook.
- `check_bolivia343_dmsplike_panel_dta.py` re-derives every column independently from the CSVs, the light
  diagnostics and the anomaly table: **86 of 86 checks pass**, including the data signature and a CSV twin
  equal to the `.dta`. It reads the CSVs with `float_precision='round_trip'`, because pandas' default parser
  is inexact on 17-digit numbers.
- **Never commit the Stata batch log** (`build_*.log`): it prints the licence serial number.

**To rebuild,** follow `REPLICATION.md`. The anomaly variables come from `bolivia343_dmsplike_anomalies.csv`,
so re-run the anomaly notebook before the Stata build whenever the panel or the thresholds change.

---

## 13. The audit and the validation (v1.0, 2026-12-03)

**The audit** ([`AUDIT.md`](AUDIT.md)). Every test and its decision rule were written down **before** the
test ran (§1), amended once by an independent design review (§1.7), and frozen by SHA-256 in `gee` commit
`87a6573` before the diagnostic tables were opened (§1.8). Every departure since is in the deviation log.
The results (§3):

| test | result | consequence |
|---|---|---|
| PT1, a stricter lit threshold | no threshold from DN 1 to 10 makes the switch look like an ordinary year | the fallback chose **DN > 9**; the strict columns ship but do not resolve the switch |
| PT2, the 2013 → 2014 switch | the detection gate did not fire; the national total is continuous, but unit totals shift by brightness (dimmest tercile +0.418, brightest −0.100), and the gate held only because one placebo pair widens its interval | **no bridge** |
| PT3, 2009 and 2010 | every statistic inside the range of an ordinary DMSP year | **no fix** |
| PT4, fires | an upper bound of 9.3–17.2 % of national light is "not excluded" | `fire_share` ships; no value changes |
| PT5, non-residential light | up to 12.8 % of national light: material | both totals reported; `ntl_sum_res` and `nonres_share` ship |
| VT-F, the January 2017 step | the dimmest fifth steps up far outside an ordinary year | **`vnl_phase` ships** |

**The validation** (`bolivia343_dmsplike_validation.ipynb`; its §G is the summary). The benchmarks are INE
census population, household electricity and assets, the SDSN *Atlas de los ODS en Bolivia 2026*, and INE
department GDP. P-values are province-clustered, with Holm within each pre-registered family. The verdicts:
- **Levels are credible wherever the series sees light.**
  - Against census population, R² is 0.42–0.53 on all lit units, and 0.62–0.77 after 1992 on the 96 units
    lit in every census year.
  - Net of size, the partial correlations are 0.41–0.67 with electricity and assets, and −0.65 to −0.42
    with poverty.
  - In the Atlas, 35 (2012) and 37 (2024) of 38 signed indicators have the expected sign with the
    population-weighted mean, and 19 and 25 are significant.
- **Unit growth is weakly validated within each era.**
  - Three pre-registered tests clear Holm: the weighted mean with the change in electricity access over
    1992→2001 (0.29), and light per person with the changes in assets (0.23) and in unmet basic needs
    (−0.24) over 2014→2024. The last one clears only with the frozen benchmark list; with multidimensional
    poverty in the family, as the VIIRS-like implementation had it, it misses (Holm p 0.050).
  - On fitted VIIRS-derived trends, nothing clears Holm.
  - Becoming lit at DN > 0 tracks the change in electricity access over 1992→2001 (0.28), and nothing else.
- **Growth across the switch, and over 1992–2024, is not validated.** Nothing clears Holm, and only one
  Atlas change in 38 follows light.
- **Department GDP cannot validate growth** with nine departments. The DMSP-era elasticity is 0.33
  (bootstrap p 0.032).

Two kinds of pre-registered test ran only after the cold read found them missing (AUDIT §1.8): the fixed
samples of units lit in every compared year, and the lit-indicator families for growth and for light per
person. They change no verdict above.

`METHODS.md` §5 reports these results in paper form, and `QUALITY.md` lists the limitations.
