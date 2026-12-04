2026-12-03 (v3.1.1)

# Population-weighted nighttime-light panel for Bolivia's 343 municipalities — annual
### Default configuration: SDSN 2025 municipal limits (343 municipalities / TIOCs), annual, 1992 – 2024

**Repository:** `gee`
**Deliverable:** a long-format (panel) CSV — one row per municipality-year, delivered as a **single
file** at the default `N_CHUNKS = 1` (raising it splits the panel into year-block chunks that
concatenate on a shared header) — plus a GeoJSON and a Shapefile of the 343 unit boundaries carrying
the panel's `Population` and both areas, all exported to Google Drive. From the CSV, a documented
**Stata long panel** (`.dta`) is built, with its codebook and a data guide for analysts (§12).
**Backing data (all swappable from the CONFIG block):** by default VIIRS-like **annual** nighttime
lights (`projects/ee-carlosmendez777/assets/viirs_like_annual`), **WorldPop R2025A** population for
**2024**, Bolivia's raster only (`WorldPop/GP/100m/R2025A/v1/pop`, `country == 'BOL'`), and the
user-uploaded municipal boundaries `projects/ee-carlosmendez777/assets/bolivia/bolivia343` (SDSN
Bolivia 2025, *Límites Municipales*, cleaned and QA'd in `data-quarcs/bolivia343/`). Two other
annual light sources (one **public-catalog**) and a second population raster are registered in
CONFIG §1.4.
**Status:** **v3.1.1 (2026-12-03): folder and script renamed (formerly `ntl-popweighted-bolivia-adm3/`); data values as in v3.0.** v3.1 (2026-12-03) was a documentation release. v3.1 cites the
DMSP-like reference series of the v3.0 audit, Chiovelli et al. (2026) (§15). v3.0 (2026-12-02) was a
pre-registered audit that changed values (§14). v2.1 (2026-12-02) added a claims register (every documented number recomputed from the files), a quality
and limitations register, a replication guide with a one-command rebuild, a decision log and an
orientation file for AI agents and reviewers ([`AGENTS.md`](AGENTS.md); §13.4). v2.0 (2026-12-02)
was audited, re-exported and validated; v1.0 was verified live and delivered on 2026-12-01. The v2.0
audit ([`AUDIT.md`](AUDIT.md)):
- fixed a border-pixel bias in `Mean_NTL` and the lit share;
- added an area-weighted total, coverage-weighted counts, a yearly WorldPop series and census
  population;
- corrected several documentation claims;
- benchmarked the measures against INE census and GDP data (§13).

The data-and-methods text for papers is
[`viirs-like-via-bolivia343-boundaries/METHODS.md`](viirs-like-via-bolivia343-boundaries/METHODS.md).

*Verification.* The script was Run in the Earth Engine Code Editor in **thirteen configurations**:
- the CLASS_MODE default;
- a full-span `VERIFY_ASSETS` + `RUN_PREVIEWS` no-queue Run;
- the variants that exercise every `TRY IT` marker (#5 and #9 shared a Run, #6 is the CLASS_MODE
  default, #11 needed a baseline and a variant);
- one stand-alone probe of the light asset's minimum over Bolivia.

Every `MUST` print passed, and every `TRY IT` observable was checked against a Run (§7.2).

*Delivery.* The panel CSV, the GeoJSON and the Shapefile were then exported, downloaded and checked
(§7.5). The first GeoJSON came back with **null geometry on every feature**. The fix (naming `.geo` in
its selectors) was applied and the GeoJSON re-exported. The files are versioned in
`viirs-like-via-bolivia343-boundaries/`, except the Shapefile parts, which are git-ignored.

*Notebook.* `bolivia343_space_time_anomalies.ipynb` explores the space-time dynamics of the delivered
panel and inventories its anomalies (§11). It was re-run on 2026-12-02 with three windows, after the
source paper settled how 2012 is built.

*Stata panel (v3.0).* `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel.dta`
(60 variables, with a CSV twin) is built by `build_bolivia343_panel_dta.do` and cross-checked by
`check_bolivia343_panel_dta.py` (78/78). `DATA_GUIDE.md` beside it is the documentation to hand to
colleagues (§12).

*Validation (v3.0).* `bolivia343_validation.ipynb` runs pre-registered tests of levels and growth
against census population, household electricity and assets, the SDSN *Atlas ODS 2026* (poverty,
metered electricity) and department GDP (§14).

*Not done.* The two optional optimisation assets have **not** been built, and the A1/A2 gates have
never run (§7.4). The script runs correctly without them.
**Companion documents (same folder):** `PRIMER.md` (remote sensing from zero — the beginner layer),
`EXERCISES.md` (a lab sheet), `bolivia343_space_time_anomalies.ipynb` (+ `.html`), the executed
exploration of the delivered panel (§11), `bolivia343_validation.ipynb` (+ `.html`, §13),
[`AUDIT.md`](AUDIT.md) (the v2.0 construction audit), and in `viirs-like-via-bolivia343-boundaries/`
`DATA_GUIDE.md` (the analyst's guide, §12), `METHODS.md` + `references.bib` (paper-ready data and
methods) and `CHANGELOG.md`. Also `docs/cheng2026_mvnl_essd.md` (the light source's paper).
**Companion pipeline:**
[`../ntl-popweighted-japan-adm1/`](../ntl-popweighted-japan-adm1/) — the annual teaching pipeline
over FAO GAUL, from which this folder was forked (§0). It is in turn a configuration fork of
[`../ntl-popweighted-japan-adm1-monthly/`](../ntl-popweighted-japan-adm1-monthly/), the canonical
copy of the shared machinery. Two fixes this fork carries — the pinned reduction grid and the
zero-filled population weight — come from the world pipelines
([`../ntl-popweighted-world-adm1/`](../ntl-popweighted-world-adm1/)), where they were measured.

> **This document is written to be reused as the methods section of a paper — and to teach.** It
> defines, formally, how each column is built from the satellite and census rasters, and states every
> modelling choice explicitly (§3, §4, §7). The teaching material is **layered**:
>
> - **Layer 0 — first remote-sensing course, no code, no econometrics:** start with
>   [`PRIMER.md`](PRIMER.md) (what a satellite image, a composite, radiance and a zonal statistic
>   *are*), then §2.0 here (the JavaScript, translated into R/Python/Stata terms), then
>   `EXERCISES.md` E0–E1.
> - **Layer 1 — new to Earth Engine:** §2 (the key concepts), then the script top to bottom.
> - **Layer 2 — optional econometrics:** §5.3–§5.4, §6.9, and the `[ADVANCED]` exercises assume panel
>   regression; they are marked **`[ADVANCED]`** and can be skipped on a first pass without losing
>   the thread.
>
> **If you only need to run it,** read §7 and §8. **If you are deciding whether these columns answer
> your question,** read the unnumbered section after §1, then §5 and §6.2. **If you are teaching from
> it,** read `PRIMER.md`, then §2, then `EXERCISES.md`.

---

## 0. Provenance: a fork of the Japan annual pipeline (created 2026-12-01)

This folder is a **fork** of [`../ntl-popweighted-japan-adm1/`](../ntl-popweighted-japan-adm1/)
(the annual teaching pipeline over GAUL), re-pointed at an **uploaded boundary layer**. The ten-section
skeleton, the three measures, the coverage columns, the honest-null licensing, the balanced chunking,
the slug, the `QUEUE_EXPORTS` fork, `CLASS_MODE` and the ⚙️ appendix are the Japan script's.
A comment-stripped `diff` against it shows only the departures below.

| # | delta | why |
|---|---|---|
| 1 | **Geography = the uploaded asset** `projects/ee-carlosmendez777/assets/bolivia/bolivia343`. The GAUL machinery (`COUNTRIES`, `ADM_LEVEL`, `EXCLUDE_ADM0`, `GROUPS`, the GAUL field map) is **removed**. The field names are CONFIG (`KEY_FIELD = 'geo_id'`, `NAME_FIELD`, `DEPT_FIELD`, `SRC_AREA_FIELD`, and a `FIELD_MAP` of `[output, source]` pairs), asserted on every Run by a `propertyNames()` print, three sample rows, a **non-null field guard** for every mapped field, and a **uniqueness print on both `geo_id` and `ine_mun_id`**. | The official 2025 municipal limits are not in any catalog. GAUL 2015 has neither the 343-unit list nor INE's codes. A wrong *property* name returns **null, not an error** (CLAUDE.md), so the field names deserve the same guards as band names. |
| 2 | **`DEPTS` filter** (`[]` = all nine departments), with a department-slugged file name and a **"departments in DEPTS that matched NOTHING (MUST be [])"** print. | It provides a cheap teaching subset and a per-department delivery. A misspelled department (`'Potosi'` for `'Potosí'`) selects 0 units *silently*, so a print must name it (TRY IT #1, measured). |
| 3 | **Every reduction is PINNED**: `crs: ntlProj` — the light raster's own `Projection` object — and **no metre `scale`**. The preset's `scale` field survives only as a *claimed* native size checked by a ratio print. | CLAUDE.md's measured trap: a rounded `scale: 500` on the 463.83 m grid moved one world region **9–22 %**. Small units feel it most. **Measured here (TRY IT #8):** Nazacara de Pacajes 751 → 894 people (**+19 %**), Tito Yupanqui 6,898 → 7,305 (+5.9 %), Huatajata 2,839 → 2,868 (+1.0 %), while the national total moved **+0.012 %**. |
| 4 | **Population ZERO-FILLED** (`updateMask(gte(0)).unmask(0, false)`) before the density round trip. A **two-band region table** (`pop`, `lit_pop = pop > 0`; keys `pop_sum` / `lit_pop_sum`), where `PopPixels` = the coverage-weighted populated-cell sum. The **support gate is restated** as weight total vs table `Population`. An always-on **ocean nodata guard** pair. | Ported from the world pair. A *masked* density gives border and lakeshore cells fractional masks that an asset export quantises (world: weighted sums 8–11.5 % apart). Under the zero-fill a plain `count` would count every cell, so the second band keeps `PopPixels` and the gate meaningful. |
| 5 | **Weight = WorldPop R2025A, year 2024, Bolivia's raster only** (`country: 'BOL'`). The preset keys are `worldpop_r2025a` (default) and `worldpop_gp`. The year is a separate knob, `POP_EPOCH` (`null` = the preset's default), checked against the preset's `epochs` list. | 2024 is the census year and the panel's last year. Restricting to `BOL` makes a sliver outside WorldPop's Bolivia mask read zero people rather than counting Peruvians or Brazilians. The year is a knob rather than part of the preset name so that a changed year cannot mislabel an asset id. |
| 6 | **Registries trimmed to annual**: `viirs_like_annual`, `dmsp_like_econ`, `dmsp_ols_annual`. GHS-POP is dropped. | Annual-only pipeline (user decision). |
| 7 | **Columns** `geo_id, ine_mun_id, name, name_ascii, dept, unit_type` carried into every row, plus **`AreaEA_km2`** = the source's equal-area `area_km2`, renamed. | A `.dbf` compares field names case-insensitively, so `Area_km2` and `area_km2` would collide in the Shapefile. Every output name is ≤ 10 characters. |
| 8 | **The boundary export is kept** (GeoJSON + SHP). | It carries the `Population` and geodesic area *this* panel used, attached to the geometry *this* panel reduced over (user decision). |
| 9 | **The ⚙️ appendix is kept**, with the zero-fill, so a frozen density asset carries no fractional masks. Asset ids live under `projects/ee-carlosmendez777/assets/bolivia/` (`popden_viirs500_bolivia343_wpr2025a2024`, `regions_bolivia343_wpr2025a2024_viirs500`). **Neither has been built.** | §4.5. |
| 10 | **Slug `bolivia343_annual`** → `ntl_popw_bolivia343_annual_panel.csv`, `ntl_popw_bolivia343_annual_boundaries.*`. The population year is **not** in the panel name (only in the asset ids). | The name records the boundary vintage. Set `NAME_OVERRIDE` before exporting under a non-default weight (TRY IT #4). |

The eleven `TRY IT` markers were **rewritten for this geography and numbered afresh** in file order.
They are not aligned with the Japan folders' numbering. From here on the numbering is stable: a
deleted marker leaves a gap.

**Measured during the Japan sibling's verification (live API probe, 2026-08-08)** — these are
properties of `reduceRegions` itself, so they hold here unchanged:
- In a weighted reduction, `sum` is **coverage-weighted** while `count` is an **integer** cardinality
  of weight > 0 pixels.
- A band with zero valid pixels returns **0, not null**, from both outputs.

At municipal scale the first property is no longer negligible everywhere (§6.3).

**A first, recorded here:** this fork's 2026-12-01 Runs are the **first live measurement of the
`viirs_like_annual` preset anywhere in this repository**. They found band `b1`, native 463.83 m,
33 composites 1992 → 2024, no duplicate year, and no negative pixel over Bolivia in any year. The
Japan annual fork's ⚠️ marks on that preset can now cite this measurement.

---

## 1. Objective

For each municipality and each year of a nighttime-light series, measure

- how much light the unit emits in total (`Sum_NTL`),
- how bright its **lit** area is on average (`Mean_NTL`), and
- how bright the night is **for the average resident** (`PWMean_NTL`),

together with the pixel counts behind them and two diagnostics saying how much was actually observed,
and deliver them as a tidy panel that joins to the boundary file — the exported one *or* your own copy
of `bolivia343_clean` — on **`geo_id`**, and to INE census tables on **`ine_mun_id`**.

The third measure is the point of the pipeline. **`Mean_NTL` describes *land*; `PWMean_NTL` describes
*people*.** Bolivia is unevenly settled: a high Altiplano corridor (La Paz–El Alto, Oruro, Potosí)
against the Santa Cruz plains and an almost empty Amazonian north (Pando, Beni). Its municipalities
range from 12.9 km² (Tito Yupanqui) to ~71,000 km². In such a country the two measures answer
different questions and move differently over time. In 2013 the city of La Paz had a `Mean_NTL` of
12.3 but a `PWMean_NTL` of 42.4 nW/cm²/sr (measured, §7.2). §5 is the full argument.

**A caveat that governs the whole default series:** the years **1992–2011 are a reconstruction**, not
observed VIIRS. The source paper (Cheng et al. 2026, §3.4) builds each of them from DMSP-OLS with a
super-resolution model. **2012–2024 are VIIRS**, and **2012 averages April–December only**, because
VIIRS monthly data begin in April 2012 (§6.1). Level comparisons across the 2011 → 2012 boundary are
not like-for-like. `START` / `END` narrow the window in one line if an analysis needs it.

---

## When these columns are the right variable, and when they are not

*The honest brochure. Read it before the methods, not after.*

**B.1 What the panel is good at.** It is balanced (all 343 units in all 33 years). It is annual. It
joins 1:1 to a boundary file on `geo_id` and to the 2024 census on `ine_mun_id`. It covers
thirty-three years, but from **two sources joined at 2011 → 2012** (a DMSP-based reconstruction, then
VIIRS: §6.1), and it is cheap: a classroom Run returns in about
20 seconds (§8.1). It gives you a *within*-municipality time series and a *between*-municipality
cross-section on the same units — the official ones, not a 2015 international compilation.

**B.2 What it cannot carry.**
- The population weight is fixed at one cross-section (2024), so it cannot track migration. That
  matters a great deal in a country where El Alto and the Santa Cruz plains grew by multiples over
  the span.
- The spatial floor is the light grid, ~463.83 m. The smallest municipality is only ~60 light pixels,
  and a fair share of them straddle its border (§6.3).
- The annual grain averages away every within-year signal.
- The pre-2012 composites are modelled, not observed.
- The light itself is an *emission*, not an activity: it responds to lighting technology,
  street-lighting policy, gas flaring and mining as well as to output.

**B.3 Use these columns when:**
- you need a sub-national proxy for economic activity at the municipal level, where official
  statistics are absent, late, or coarse;
- you want a *within-country* comparison over time;
- you can difference or absorb the level bias with fixed effects;
- you are teaching the difference between a measure of land and a measure of people.

**B.4 Do not use these columns when:**
- you need a level statement about one municipality-year (a single small unit's level is at the
  mercy of border pixels and blooming — §6.3, §6.4);
- your question is about the *distribution* within a municipality;
- you need to compare a DMSP-sourced run with a VIIRS one in levels (§6.5);
- the thing you care about is residential relocation, which the fixed weight cannot see by
  construction (§6.2);
- you are about to compare `PWMean_NTL` levels built on two different population rasters. In
  Bolivia that swap moves the measure by tens of percent (§6.2).

---

## 2. Key concepts: how to read this script  `[TEACHING]`

Nothing in this section is specific to nighttime lights. It is the minimum conceptual equipment for
reading *any* Earth Engine zonal-statistics pipeline. It assumes you have written analysis scripts in
*some* language (R, Python, Stata) — §2.0 translates the JavaScript — and that you know what a raster
is at the picture level. If you do not, read [`PRIMER.md`](PRIMER.md) first.

### 2.0 The JavaScript you need, in your language's terms

The Code Editor runs ES5 JavaScript, but this script leans on only six idioms, each of which you
already know under another name:

| in the script | JavaScript name | you know it as | live example |
|---|---|---|---|
| `var DEPTS = [];` | variable declaration | plain assignment (`<-` in R); declare each name once with `var`, reassign without it | CONFIG, everywhere |
| `{id: '…', band: 'b1', …}` | object literal | R named `list()` / Python `dict` — here used as a **registry** looked up by key | `LIGHTS_PRESETS`, §1.4 |
| `function toCount(den) {…}` | function stored in a name | an R function object / Python `def`; functions are **values** you can pass around | `toCount`, 4️⃣ |
| `col.map(function(img) {…})` | anonymous function passed to `.map()` | `lapply` / `purrr::map` / pandas `.apply` — the loop you never write | `lights.map(perPeriod)`, 7️⃣ |
| `a.filter(…).sort(…).first()` | method chaining | the `%>%` / `.` pipe: each call returns an object the next call acts on | 3️⃣ |
| `print()` returning instantly | asynchronous request | submitting a batch job, not interactive output — results arrive out of order (§2.3) | every print |

Two habits transfer badly and are worth naming:
- **Semicolons end statements.** Forgetting one usually still runs, confusingly.
- **`==` coerces types.** This script always uses `===`.

Everything else you will meet is one of the six rows above. One more thing, specific to this file:
`FIELD_MAP` is an **array of pairs**, not an object, because ES5 does not guarantee object key order
and that list *is* the CSV column order.

### 2.1 Zonal statistics, from first principles

A **raster** is a grid of numbers laid over the Earth: one number per cell, plus a rule saying where
on the planet each cell sits. A **vector** boundary file is a set of polygons — here, Bolivia's 343
municipalities. A **zonal statistic** is what you get when you put one on the other: for each
polygon, summarise the raster cells that fall inside it.

That is the entire pipeline. `reduceRegions({collection, reducer, crs})` takes the polygons, the
summary, and the grid, and returns a table: one row per polygon, one column per statistic. A picture
becomes a data frame. Everything above that call in the script prepares its inputs; everything below
it writes the answer down.

The mental model that matters for an economist: **the raster is your micro-data and the polygon is
your group-by.**
- `Sum_NTL` is a group sum.
- `Mean_NTL` is a group mean over a *filtered* sample.
- `PWMean_NTL` is a group mean with *analytic weights*.

You already know what those are. The only unfamiliar part is that the micro-data is about five
million light pixels you never see.

### 2.2 What a reducer is, and what combining does

`ee.Reducer.sum()` is `sum()`. `ee.Reducer.mean()` is `mean()`. You hand Earth Engine the aggregator
as a **value** instead of writing the loop, and Earth Engine decides where and how the loop runs —
across however many machines it likes, in whatever order.

Reducers **combine**:

```js
ee.Reducer.sum().combine(ee.Reducer.count(), '', true)
```

is "sum *and* count, in one pass". The third argument, `sharedInputs`, is the important one: it says
both reducers see the same inputs. With `sharedInputs: false` on a two-band image, the sum would
consume the first band and the count the second — a fatal, silent mismatch. This script always
passes `true`.

**The output naming rule is the single most dangerous piece of trivia in this pipeline.** It is
undocumented; §4.4 states what was measured.

### 2.3 The client/server split

Nothing here is computed on your machine. An `ee.` object is a **recipe** shipped to Google's servers,
not a value you hold. `ee.ImageCollection('…')` does not load 33 rasters; it *describes* them.

Three consequences you will meet immediately:

- **`print()` schedules a request and returns.** Console output arrives when each answer comes back,
  so the order on screen is not the order in the file.
- **`getInfo()` blocks** until the answer arrives, freezing the browser. It appears exactly once in
  this script, inside a flag that is off by default.
- **Errors surface late.** A typo in an asset id fails when something first asks for a number. A typo
  in a *property* name never fails at all: it returns null (hence the field guard, §7.2).

You can mix client-side JavaScript and server-side objects — the CONFIG block is ordinary JS driving
`if`s and `for` loops — but a server-side value can never be tested in a JavaScript `if`.

### 2.4 Scale and projection

**A pixel has no size until you name one — and naming a SIZE is not enough.** The same raster can be
read at 100 m or 5 km; Earth Engine resamples on demand. The Japan pipeline therefore passes an
explicit `scale: 500` to every reduction. This fork goes one step further, and the step is a
measurement, not a style choice.

A metre `scale` fixes the pixel **size** but not the grid's **origin**. On a grid whose native pixel
is 463.83 m, a request for 500 m builds a *different* lattice, and the answer starts to depend on
where the image came from (CLAUDE.md records the same population reduced **22 %** apart depending on
whether the image was computed or stored). Every reduction here passes instead a raster's own
Projection, and no metre `scale`:

```js
crs: ntlProj        // the light grid:     ee.Image(lightsKept.first()).projection()
crs: popProj        // the population grid (v3.0): WorldPop's own 3" projection
```

A `Projection` object carries the affine transform, so origin *and* pixel size are pinned. Each native
pixel is integrated exactly once. v3.0 pins the light reductions to `ntlProj` and the population and
sub-grid reductions to `popProj` (§4.2–§4.3). **TRY IT #8 makes the trap visible**, and in v3.0 it is
dramatic: swap the pin for `scale: 500` in the region table, and `Population` collapses from 12.33 to
0.60 million (Nazacara de Pacajes 757 → 57). Asked for 500 m, Earth Engine *samples* a 93 m count
raster instead of summing it, and `PWMean_NTL`, whose numerator stays pinned, jumps about 28-fold. On
the v2.x light-grid weight the same edit was subtle: up to +19 % on the smallest units, 0.01 %
nationally, visible **only in a per-unit print**.

Two numbers are printed side by side on every Run:

- the **native** scale — what the asset actually is (**463.83 m, measured**), and
- the preset's **claimed** scale (500), whose ratio to the native one (**1.078**) must sit in
  `[0.7, 1.45]`. Outside that bracket, the preset describes a different asset.

`tileScale` is unrelated to measurement: it splits the work into smaller pieces to fit in memory. On a
timeout or a memory error, raise `TILE_SCALE` (12–16; **16 is the maximum**), then `N_CHUNKS`.
**Never coarsen the grid.** Coarsening changes the answer.

### 2.5 Masks, and why a null is not a zero

A **masked** pixel is not missing data in the survey sense. It is a pixel the question does not apply
to. Two operations move pixels across that line, and choosing between them is choosing a denominator:

- `updateMask(condition)` takes pixels **out** of the sample.
- `unmask(0)` puts them **back in**, as zeros.

That single distinction is the difference between the two averages this panel reports.
- `Mean_NTL` is computed over pixels that survived `updateMask(b1 > 0)`.
- `PWMean_NTL` is computed over every populated pixel, with dark ones re-admitted as zeros.

Same raster, same year, different denominators.

The same choice appears a second time, for the **population** raster (4️⃣). There, "no data" over the
lakes, the salt flats and everything outside Bolivia means "no people", so the weight is stated as
**0** (`unmask(0, false)`) rather than left masked. A masked weight would carry *fractional* masks at
every border cell into any asset you froze from it (§4.5).

It also decides what reaches the CSV. Since the licensing rule (§5.5), this panel writes an empty cell
wherever "never observed" differs from "observed and dark", and it exports `N_Valid` so that you can
tell them apart.

### 2.6 How to use the `TRY IT` markers

The script carries eleven numbered `TRY IT #n:` comments. Each is **one reversible edit** (or a small
named set) with a stated observable: change it, press Run, watch what moves, change it back. None asks
you to start an export task. `grep -n 'TRY IT' ntl-popweighted-bolivia-adm3-viirs-like.js` prints the syllabus in
file order. **Every observable stated in them was checked on a live Run**: #1–#4 and #8–#10 on the v3.0
script (2026-12-02); #5–#7 and #11, whose code paths v3.0 did not touch, on 2026-12-01 (§7.2).

| # | edit | measured observable |
|---|---|---|
| 1 | `DEPTS = ['La Paz']` | 87 units, 3,199,644 people, slug `bolivia343_lapaz_annual`. With `'Potosi'` (no accent): 0 units, the schema print turns red, and the matched-nothing print reads `["Potosi"]` |
| 2 | `LIGHTS_SOURCE = 'dmsp_ols_annual'` **and** `LIGHT_SUBGRID = false` | native 927.66 m. Period uniqueness 12 images vs 9 years, and chunk invariants 12 \| 12 \| 9 — two alarms on one hazard. The 2024 weight check errs (no DMSP-OLS image in 2024). With the sub-grid on, the class panel exceeds interactive memory (100 cells per 30″ pixel) |
| 3 | `POP_SOURCE = 'worldpop_gp'` **and** `POP_SERIES_YEARS = [2020]` (GP ends in 2020; the series guard stops any year it lacks) | Population −3.9 % (11,851,437), but **PWMean_NTL falls hard**: La Paz 2013 42.5 → 21.1 (§6.2). `Mean_NTL` moves too (La Paz 15.70 → 15.62): the 93 m sub-grid is the population raster's own grid |
| 4 | `POP_EPOCH = 2015` | Population 12,326,589 → 10,929,902 (−11.3 %). The panel file name does **not** change |
| 5 | `START = '2013-01-01'`, `END = '2015-01-01'` | 2 composites, 2013 → 2014: END is exclusive |
| 6 | `CLASS_MODE = true` | a 96-row panel (8 × 12) with a chart; no task queued |
| 7 | `N_CHUNKS = 7`, a 2013–2024 window, `VERIFY_ASSETS = true` | manifest 2, 2, 2, 2, 2, 1, 1; no block empty; exports suppressed |
| 8 | `crs: proj \|\| ntlProj` → `scale: 500` in `regionTableOn` | Population **collapses**, 12.33 → 0.60 million (Nazacara de Pacajes 757 → 57): a 93 m count raster read at 500 m is sampled, not summed; `PWMean_NTL` jumps about 28-fold in the cities (§2.4). On the v2.x light-grid weight: +19 % on Nazacara de Pacajes, +0.012 % nationally |
| 9 | carry `PopPixels` in `perPeriod` | every row shows its unit's populated-cell measure, e.g. Santa Cruz de la Sierra 71,801.3 populated 93 m cells (v2.x, on the light grid: 4,712.5) |
| 10 | `raw.gt(LIT_THRESHOLD)` → `raw.gte(0)` **and** `rv.gt(LIT_THRESHOLD)` → `rv.gte(0)` (the sub-grid block) | `Mean_NTL` collapses (La Paz 2013 15.70 → 1.97, Santa Cruz 15.31 → 7.22): every observed pixel counts as lit. `N_Lit` = `N_Valid`, `N_LitW` = `N_ValidW`; `Sum_NTL` and `PWMean_NTL` unchanged. With only the first edit `Mean_NTL` does **not** collapse: `N_Lit` becomes `N_Valid` and a blank mean turns 0, because the lit sums come from the sub-grid block |
| 11 | drop `.max(0)` (1992–93 window) | **nothing moves, bit for bit**: the default asset has no negative pixel over Bolivia in any year |

**Set `CLASS_MODE = true` (CONFIG §1.5) before trying any of them.** Under the delivery defaults, every
Run also *queues* three inert export tasks in the Tasks tab. They run nothing until clicked, but they
are confusing and one click from spending real quota.

**`TRY IT #7` is the one exception.** Its manifest only has seven blocks when `CLASS_MODE = false`
(under `CLASS_MODE` the task count is forced to 1). It pairs that with `VERIFY_ASSETS = true`, which
suppresses all queuing by another route. That is the configuration in which it was measured.

---

## 3. Data

**Lights (default).** `projects/ee-carlosmendez777/assets/viirs_like_annual`, band `b1`, radiance
(nW/cm²/sr), native scale **463.83121534928955 m** (EPSG:4326), **33 composites, 1992 → 2024** — all
measured 2026-12-01. The asset is the **annual composites of Cheng et al. (2026), release v2**
(doi:10.25442/hku.31321315.v2), uploaded unchanged (the user's statement, 2026-12-02). How the
authors build its two eras is in §6.1. It is taken **whole**, with no date filter by default, so the panel extends
automatically as years are added to the asset. Also measured: **no pixel over Bolivia is negative in
any of the 33 years** (the minimum of the per-pixel minimum is exactly 0; the count of ever-negative
pixels inside the units is 0).

**Population (the fixed weight, default).** `WorldPop/GP/100m/R2025A/v1/pop`, **year 2024**, band
`population`, filtered to `country == 'BOL'`. Measured: exactly **one** raster matches, at a native
**92.77 m** (3 arc-seconds). Per the catalog description, R2025A is:
- **constrained** to detected building footprints — no people where no building was detected;
- **adjusted to national totals**;
- a **projection** for years after the release.

It is a *different method* from the older `WorldPop/GP/100m/pop` (unconstrained), so the two must
never be spliced into one series. This single raster weights **every** year of the series, by design:
the panel measures where people live in **2024**, exposed to the light of every year from 1992.

**Boundaries (default).** `projects/ee-carlosmendez777/assets/bolivia/bolivia343`, uploaded from
`data-quarcs/bolivia343/bolivia343_clean_shp.zip`. The source is SDSN Bolivia (2025), *Límites
Municipales Bolivia 2025*, cleaned by `clean_bolivia343.py` and documented in that folder's
`QA_REPORT.md`. Facts from the QA report:

- **343 units = the INE Censo de Población y Vivienda 2024 list of municipios/TIOCs:** 336
  municipalities, 4 indigenous autonomies, 3 TIOCs (the source's `unit_type` field, typed from name
  labels). The panel retypes Uru Chipaya from INE's own list, giving 335 / 5 / 3 (v3.0, D40).
- **Topologically clean:** every geometry valid, **945 touching pairs with 0 m² overlap**, no holes
  inside a unit. Three tiny digitising artifacts were repaired (two sliver gaps filled, one 6.7 m²
  fragment moved).
- **Lakes and salt flats are holes in the coverage, not features.**
  - Inside the country: Salar de Uyuni (9,382.4 km²), Lake Poopó (1,284.4 km²) and Lake Uru Uru
    (114.8 km²) belong to **no** unit.
  - On the border: Lake Titicaca and the Salar de Coipasa are notches in the outline.
  - Their pixels therefore enter **no row**, and every area is a *land* area.
- **Densified for Earth Engine:** a vertex at least every 0.01° (~1.1 km) along every edge. EE reads
  EPSG:4326 edges as geodesic and GIS draws them straight; on 1.1 km edges the two agree to
  millimetres. (Undensified, the longest 139 km edge would have shifted by up to ~100 m.)
- **Keys:**
  - `geo_id` (`BO-dd-pp-mm`, SDSN order) is the unique key.
  - `ine_mun_id` is the official **6-digit INE 2024 code stored as TEXT with its leading zero**
    (`'010201'`). Read it as a string. Excel, Stata's `import delimited`, and pandas without
    `dtype={'ine_mun_id': str}` will silently drop the zero and break the census join.
  - **Eight names are shared by 17 units in different departments** (San Pedro ×3, El Puente, Entre Ríos, San Javier, San
    Lorenzo, San Ramón, Santa Rosa, Totora), so `name` is a label, never a key.
- **Crosswalk to the older 339-unit layer:** `data-quarcs/bolivia343/bolivia343_to_bolivia339_crosswalk.csv`
  (area-weighted, both directions). The QA report also found 13 `bolivia339` polygons whose `mun_id`
  disagrees with INE 2024 (three swapped same-name pairs across departments, plus seven permuted
  codes). Join to 339-unit data **through the geometry crosswalk, never by code**.

Measured on Run (§7.2): the asset's properties are `area_km2, dept, geo_id, ine_mun_id, name,
name_ascii, unit_type` (plus `system:index`). All seven are non-null on all **343** units. `geo_id` and
`ine_mun_id` are each unique (343 = 343 = 343). Departments: La Paz 87, Santa Cruz 56, Cochabamba 48,
Potosí 42, Oruro 35, Chuquisaca 29, Beni 20, Pando 15, Tarija 11. Geometry: Polygon 331, MultiPolygon
12.

> ⚠️ **Sharing.** The three project light assets are shared "Anyone can read" (verified 2026-08-08,
> recorded in the Japan folders). Whether `bolivia/bolivia343` is shared has **not** been checked.
> Students running from their own accounts need it to be readable, or every boundary print fails
> with an access error. No fully public path exists here, because the boundaries are a project asset.

### 3.1 The five axes you can re-point, and what each one silently changes

| knob | what it changes | the hazard it carries |
|---|---|---|
| `DEPTS` | which departments' units are selected, and the file-name slug | Spellings are exact, **accents included** (`'Potosí'`). A department the layer does not know is **not an error — it selects zero units**. The matched-nothing print names it (measured, TRY IT #1). |
| `LIGHTS_SOURCE` | asset, band, **units**, grain, and — automatically — the reduction grid | DMSP digital numbers are not radiance and saturate at 63. `Sum_NTL` from a DMSP run is not comparable to a VIIRS run in any units. `NOAA/DMSP-OLS/NIGHTTIME_LIGHTS` also shares years across two satellites, which would duplicate unit-year rows; the period-uniqueness print fires on exactly that (measured: 12 images vs 9 years). |
| `POP_SOURCE` | the weight raster and its method (constrained R2025A vs unconstrained GP) | **In Bolivia this moves `PWMean_NTL` by tens of percent** (measured: La Paz 2013, 42.4 → 21.2). The weight is a *spatial distribution*, not a scale factor, and §5.6's invariance does not cover it (§6.2). |
| `POP_EPOCH` | the weight's year, within the preset's `epochs` list | It moves `Population` (2015: −11.3 %). It changes the two optional asset ids but **not** the panel file name. A year outside the list is a hard error, by design. |
| `START` / `END` | the window | `filterDate`'s end is **exclusive**. `'2025-01-01'` includes the 2024 composite and stops. |

One registered light source, `NOAA/DMSP-OLS/NIGHTTIME_LIGHTS`, is a **public catalog** asset. Both
population presets are public catalog assets.

> **Preset verification status.**
> - Measured live **in this fork, 2026-12-01:**
>   - `viirs_like_annual` (band `b1`, native 463.83 m, 33 composites 1992–2024);
>   - `dmsp_ols_annual` (`stable_lights` among `[avg_vis, stable_lights, cf_cvg, avg_lights_x_pct]`,
>     native 927.66 m, the duplicate-year hazard firing as documented);
>   - `worldpop_r2025a` (band `population`, one BOL raster per year, native 92.77 m; years 2024 and
>     2015 matched);
>   - `worldpop_gp` (2020 matched).
> - Measured by probe P11 of the v3.0 audit (2026-12-02), not by a Run of this script:
>   `dmsp_like_econ` (band `b1`, int32 digital numbers, native 927.66 m, 34 images 1992–2025), the
>   `bloomtopcode_fix` series of Chiovelli et al. (2026) (§15).
> - ⚠️ **Unchecked:** the R2025A `epochs` list beyond 2015 and 2024 (2016–2023 and 2025–2030), and the
>   GP list beyond 2020. They come from the catalog. A wrong one fails as an empty collection, and the
>   "rasters matched (MUST be > 0)" print catches it.

---

## 4. From rasters to the panel

### 4.1 Span and chunking

`START` and `END` default to `null`, and a client-side guard (`if (START || END)`) keeps a null from
ever reaching `filterDate`. The panel therefore covers the asset's full series and grows with it.

The export is split into `N_CHUNKS` tasks. A chunk is a **server-side block of the sorted year list**,
so nothing about the split is hardcoded, and it re-partitions automatically as the asset grows.
Chunking by *time* needs no mapper factory: the years **are** the collection being mapped, so
filtering them genuinely removes work.

**The split spreads the remainder rather than front-loading it.** The obvious `ceil(size / N)` leaves
the last block empty whenever the years do not divide evenly enough. An empty block makes `first()`
null, which replaces the whole manifest print with an error after the tasks are already queued.
Spreading the remainder keeps every block non-empty:

| years / chunks | `ceil` | this script |
|---|---|---|
| 33 / 4 | 9, 9, 9, **6** | 9, 8, 8, 8 |
| 12 / 7 | 2, 2, 2, 2, 2, 2, **0** | 2, 2, 2, 2, 2, 1, 1 *(measured, TRY IT #7)* |

The delivery default is `N_CHUNKS = 1`: 33 annual composites over 343 units fit one task.

### 4.2 The fixed population weight — v3.0: on WorldPop's own grid

**v3.0 sums population where WorldPop puts it**: on the raster's own 3″ grid (92.77 m), with every
population reduction pinned to `popProj`, WorldPop's own `Projection` (`PW_GRID = 'native'`). Nothing
is resampled, so there is nothing to conserve. The yearly series (`pop_bolivia343_wpr2025a_2015_2024.csv`)
uses the same grid, and a MUST print checks that its 2024 row equals `Population` exactly.

**Why the change.** Until v2.1 the weight was first moved to the 463.83 m light grid. That step moved
small units' population by −7.8 % to +14.4 % against a native sum (AUDIT A7) and `ntl_pw_mean` by
−62.7 % to +37.2 % (1st and 99th percentiles of unit-years; AUDIT §6.5, rule PR3). So v3.0 reads the
light the other way round: each 93 m population cell takes the radiance of the light pixel that holds
it (nearest neighbour), and the weighted mean is summed over population cells.

**The light-grid route stays in the script** (`PW_GRID = 'light'`), because it is the right way to move
a count to a coarser grid, and the course teaches it. A count is an *extensive* quantity, so moving it
from the 92.77 m grid to the 463.83 m light grid must **conserve the total**, and the obvious call is
wrong:
- `reduceResolution(ee.Reducer.sum())` returns a per-pixel *mean* and undercounts by ~96 %;
- an unweighted sum double-counts boundary cells by ~26 %.

Both are measured elsewhere in this repo; TRY IT #8 shows the first trap live. The correct recipe is
the **intensive round trip**:

```
counts → [≥ 0 mask, then unmask(0)] → ÷ pixelArea → reduceResolution(mean) → reproject(ntlProj) → × pixelArea
                                       └──────── people/m² (density) ───────┘                     └─ people/pixel ─┘
```

**The zero-fill applies on both routes** (a step taken from the world pair):
- `updateMask(pop.gte(0))` removes any nodata that would otherwise be read as negative people — the
  world pipeline found GHS-POP serving −200 over the ocean;
- `unmask(0, false)` then states the truth a population grid already means: no data outside Bolivia
  and over the lakes and salt flats is **no people**.

This is value-neutral for every total, because a mean over all cells × all area equals a mean over
land × land area when the rest is 0. And it leaves the mask at 1 everywhere, which is what makes a
frozen density asset faithful (§4.5). Two always-on prints guard it. A box of open Pacific must reduce
to **null/null** after the mask and **0/0** after the zero-fill (both measured).

`mosaic()` resets the projection to a default 1° WGS84, so `setDefaultProjection(popProj)` pins the
native grid back. A print asserts it: **92.766 m measured**, not ~111,000.

End-to-end checks:

| check | value |
|---|---|
| Bolivia total, R2025A 2024 on the 343 units, native grid (v3.0, 2026-12-02) | **12,326,588.92** |
| R2025A 2015, native grid (TRY IT #4) | 10,929,902 |
| WorldPop GP 2020, native grid (TRY IT #3) | 11,851,437 |
| *v2.x light-grid route:* R2025A 2024 | 12,318,542.30, 0.07 % below the native sum |
| *v2.x light-grid route:* the same weight reduced on the **DMSP** grid (927.66 m) | 12,307,167 — −0.09 %: the round trip conserves the total across two light grids that differ by 2× |

> ⚠️ The R2025A total sits above the 2024 census count (11,365,333). That is consistent with its
> adjustment to UN national totals *per the catalog description*. The exact control total R2025A uses
> for Bolivia 2024 was **not** checked here.

The two halves of the round trip are kept as separate expressions, and that separation matters (§4.5).

### 4.3 Zonal reduction, and how a statistic rides through it

v3.0 runs **two pinned reductions per year** (`reducePeriod`, section 7️⃣ of the script).

**1. On the light grid** (`crs: ntlProj`), a combined `sum().combine(count())` reducer over the light
bands. It supplies the two **whole-pixel counts**, which count light pixels, so they stay on the light
grid:

| band | what it is | what its outputs become |
|---|---|---|
| `lit` | the composite masked to radiance **> 0.4 nW/cm²/sr** (`LIT_THRESHOLD`) | `lit_count` → `N_Lit` |
| `raw` | the composite **as it arrives**, masked where there was no valid look | `raw_count` → `N_Valid` |
| `pos`, `posArea`, `litw`, `validw` | the light-grid versions of the sums below | used only when `LIGHT_SUBGRID = false` |

**2. On WorldPop's 3″ grid** (`crs: popProj`), a plain `sum()` over population cells, each reading the
radiance of the light pixel that holds it (nearest neighbour). It supplies the weighted means and,
with `LIGHT_SUBGRID = true` (the v3.0 default), every light sum. Each 93 m cell carries its light
pixel's value × (the cell's area / the light pixel's area), so the cells of one light pixel add back to
that pixel, and a unit takes exactly the cells it covers: a border pixel's light goes to the side where
its cells lie (AUDIT §6.5, rule PR5).

| band | what it is | output |
|---|---|---|
| `pwnum` | `pop × max(radiance, 0)` | the `PWMean_NTL` numerator |
| `pwobs` | the population whose light pixel **had** a valid observation | the `PWObsShare` numerator |
| `tvnum`, `tvden` | the same numerator and the weight, with **that year's** WorldPop raster (zero where none exists) | `PWMeanTV_NTL` = `tvnum / tvden`, 2015–2024 |
| `posS`, `posAreaS`, `litS` | radiance where > 0 (× the cell's km² for `posAreaS`; where > 0.4 nW for `litS`), × the cell's share of its light pixel | `Sum_NTL`, `SumArea_NTL`, `SumLit_NTL` |
| `litwS`, `validwS` | the cell's share of its light pixel, where lit / where observed | `N_LitW`, `N_ValidW` |

Clamping negatives to 0 and unmasking to 0 makes every **populated** cell contribute, bright or dark,
so the weighted mean's numerator shares its denominator's footprint exactly. (On the default asset the
clamp is idle: there are no negative pixels over Bolivia — TRY IT #11, measured.)

`unmask` is called with `sameFootprint = false` explicitly. The default fills only inside the image's
own footprint.

The weighted-mean **denominator** is not in either stack. `Population` is time-invariant, so it is
reduced **once** (§4.4) and carried through: **`reduceRegions` copies a feature's input properties
onto its output.** That is how `geo_id`, `ine_mun_id`, both areas and the names reach every row, and
why the second reduction takes the first one's output as its collection: one row carries both.

### 4.4 The `reduceRegions` output-naming trap

Measured on a live Run (2026-08-08), **not** assumed — and not documented by Earth Engine, which is
exactly why it survives review. `reduceRegions` prefixes its outputs with the band name **only when
the image has more than one band**:

| input | combined-reducer output keys |
|---|---|
| **single** band | `sum`, `count` |
| **multi** band | `<band>_sum`, `<band>_count` |

**This fork's region table image has TWO bands** (`pop` and `lit_pop`, §0 delta 4), so it reads
**`pop_sum`** and **`lit_pop_sum`** — the opposite of the Japan script, whose single-band table reads
`sum` / `count`. Both are right in their own place, and that is precisely why the mistake survives:
copy either constant into the other pipeline and the `Population` column goes **null, silently**. The
keys therefore *follow the band count*. Change `popTableImage()` and `POP_SUM_KEY` / `POP_COUNT_KEY`
must change with it. The per-year reduction is multi-band, so it reads `lit_sum` / `popXntl_sum` /
`raw_count` / `popObs_sum`.

> **Two related measured rules:**
> - The *singular* `reduceRegion` prefixes even a **single** band's outputs (2026-08-08).
> - A one-band image under a **plain** (non-combined) reducer is keyed by the **reducer**: `sum`, not
>   `pop` (2026-08-09, world pair). The support gate (§7.3) reads exactly that form, and says so in
>   place.

The §7.2 prints assert that `Population` is non-null for every unit and that the total is plausible,
so a regression cannot pass quietly (measured: **343 non-null**).

### 4.5 Optional: materialising the two time-invariant inputs

Both are **off** by default. The script is correct without them; they only remove repeated work, and
their code lives in the ⚙️ appendix at the bottom of the script.

| asset | id (default configuration) |
|---|---|
| density raster | `projects/ee-carlosmendez777/assets/bolivia/popden_viirs500_bolivia343_wpr2025a2024` |
| region table | `projects/ee-carlosmendez777/assets/bolivia/regions_bolivia343_wpr2025a2024_viirs500` |

The ids are built from the grid, the geography (`bolivia343`, plus any department suffix) and the
population source **and year**. They are **not** built from the grain, so a future monthly Bolivia
sibling on the same grid would share them. **Neither has been built.**

**(A) The population density raster.** The inline weight puts the population mosaic through
`reduceResolution` + `reproject`, and that graph is re-evaluated **per tile, per year**. Materialising
it once removes that.

⚠️ **Store the DENSITY (people/m²), never the COUNT (people/pixel) — and store it ZERO-FILLED.**
- *Density, not count.* `ee.Image.pixelArea()` resolves in the **request** projection, so the inline
  `density × pixelArea` product is self-correcting for any consumer that reads the weight on another
  grid. A frozen *count* would throw that correction away: read back at 500 m, every `Population`
  would fall by `(463.83/500)² = 0.8606`, or −13.9 %. Density is also the only form for which `mean`
  pyramiding is meaningful.
- *Zero-filled, not masked.* A **masked** density gives every border and lakeshore cell a
  *fractional* mask, `sum()` weights by it, and an asset export quantises it. The world pipeline
  measured weighted sums **8–11.5 %** apart from identical pixel values. 4️⃣ builds the zero-filled
  form, so this asset inherits it.

> **The −13.9 % figure is a PREDICTION, not a measurement.** The count asset was never built anywhere
> in this repo. The arithmetic is sound; the mechanism (when `pixelArea()` resolves) is an inference.
> Note that every reduction *in this script* is pinned to the light grid, so this pipeline itself
> never reads the weight at another scale. The rule protects other consumers of the asset.

The asset is written with the light grid's `crs` **and `crsTransform`** — never `scale`, which does not
pin the origin — with `mean` pyramiding, over Bolivia's bounding box. The printed bounds should span
roughly 69.6–57.5 °W, 22.9–9.7 °S.

**(B) The region table.** The region table is itself a `reduceRegions`, and the per-year reduction
hands it to `reduceRegions` as its `collection`, so Earth Engine re-evaluates the whole subgraph once
per year. The "compute `Population` once" hoist therefore saves *nothing* on its own. Freezing it as a
table asset is what makes the hoist real. At 343 units × 33 years the inline cost is modest (a full
no-queue verification Run settled in well under a minute), so this is an optimisation, not a necessity.

**Adopt them in this order** — A before B, so the weighted mean's numerator and denominator come from
the same raster — following the procedure in §7.4.

### 4.6 Output

**Panel CSV** (a single file at the default `N_CHUNKS = 1`; raising it produces `…_panel_c01.csv` …
chunks). The columns come in this fixed order, from an explicit `selectors` list, without which Earth
Engine infers columns from the *first* feature and silently drops any property that is null there:

```
geo_id, ine_mun_id, name, name_ascii, dept, unit_type, year, date,
Sum_NTL, Mean_NTL, PWMean_NTL, N_Lit, N_Valid, PWObsShare, Population, Area_km2, AreaEA_km2
```

- With the defaults, rows = 343 × 33 = **11,319** — confirmed on the delivered file (§7.5).
- `date` is a sortable `'YYYY'` string, redundant with `year` at this grain.
- Table features have **null geometry**, so the CSV stays a plain table.
- `Population`, `Area_km2` and `AreaEA_km2` repeat across a unit's rows. That repetition is a
  self-check: any variation within a `geo_id` means the fixed weight is not fixed.

**Boundaries**, as **GeoJSON** and **Shapefile**, carrying `geo_id, ine_mun_id, name, name_ascii, dept,
unit_type, Population, Area_km2, AreaEA_km2`, with an explicit `selectors` list here too. Every field
name is ≤ 10 characters, so none is truncated in the `.dbf`, and `AreaEA_km2` cannot collide with
`Area_km2`.
- The layer is Polygon 331 / MultiPolygon 12 (measured), so `polygonize()` is a guard rather than a
  repair here. The geometry gate measured **1.2e-11**.
- Earth Engine writes `.shp/.shx/.dbf/.prj` as **separate Drive files** under one basename. Keep them
  together.
- Both files join 1:1 to the panel on `geo_id` — as does your own `bolivia343_clean.geojson`.

> **A consumer note on the two areas.**
> - `Area_km2` is the geodesic area Earth Engine computes from the geometry it reduced over
>   (`maxError` 30 m).
> - `AreaEA_km2` is the QA'd equal-area (ESRI:102033) land area from the source.
>
> They differ by **+0.25 % to +0.41 %** per unit and +0.34 % in total (measured). That is consistent
> with Earth Engine integrating on a *sphere*, while ESRI:102033 uses the WGS84 *ellipsoid* (§6.7).
> **Use `AreaEA_km2` for densities.** Do not recompute either from the exported geometry, which is
> planar lon/lat.

---

## 5. The three measures, and which one is your regressor  `[TEACHING]`

> **`Sum_NTL` is a quantity. `Mean_NTL` and `PWMean_NTL` are both brightnesses — same units, different
> denominators, different supports. `Mean_NTL` describes the land that is lit. `PWMean_NTL` describes the
> people. And `Sum_NTL / Population` is none of the three: it is a brightness *per person*, which is not
> a brightness at all.**

### 5.1 Definitions

| column | definition | support |
|---|---|---|
| `Sum_NTL` | Σ radiance over pixels with radiance > 0, on the 93 m sub-grid (v3.0) | pixels with any light |
| `SumArea_NTL` | Σ radiance × area (km²) over the same pixels (v2.0; sub-grid in v3.0) | pixels with any light |
| `SumLit_NTL` | Σ radiance over **lit** pixels, radiance > 0.4 nW/cm²/sr (v3.0) | lit pixels |
| `Mean_NTL` | `SumLit_NTL` ÷ `N_LitW`: the mean radiance of lit land (v3.0; v2.x used lit = > 0; v1.0 divided by `N_Lit`) | lit pixels |
| `PWMean_NTL` | Σ (`pop` × radiance of the light pixel holding the cell) ÷ Σ `pop`, over WorldPop's 93 m cells (v3.0) | **all populated cells**, dark ones counted as 0 |
| `PWMeanTV_NTL` | the same with that year's own WorldPop weight, 2015–2024; blank before (v3.0) | all populated cells |
| `N_Lit` | number of lit pixels (radiance > 0.4 nW; integer, light grid) | — |
| `N_Valid` | number of pixels with a valid observation (integer, light grid) | — |
| `N_LitW`, `N_ValidW` | the same two counts, **coverage-weighted**, in light-pixel equivalents (v2.0; sub-grid in v3.0) | — |
| `PWObsShare` | Σ (`pop` where observed) ÷ Σ `pop` | share of the unit's population actually seen |
| `Population` | Σ population over the unit, native grid (v3.0) | fixed at the chosen year (2024) |
| `Area_km2` | geodesic polygon area, `maxError = 30` m | — |
| `AreaEA_km2` | the source's equal-area land area (ESRI:102033) | — |

A worked row (measured, Santa Cruz de la Sierra, 2013, v3.0):
- `SumLit_NTL` 45,992.51 over `N_LitW` 3,004.74 coverage-weighted lit pixels gives `Mean_NTL` **15.307**.
  That is checkable by hand: 45,992.51 ÷ 3,004.74. Dividing by the 3,124 whole lit pixels instead, as
  v1.0 did, gives 14.722.
- `Sum_NTL` is 46,064.90: the 72.38 it adds to `SumLit_NTL` is light below 0.4 nW.
- `N_Valid` is 6,688 and `PWObsShare` is 1.
- `PWMean_NTL` is **30.547** over a `Population` of 2,120,730.4.

> **A boundary-pixel subtlety, measured live (2026-08-08, API probe).** In a weighted reduction the
> `sum` outputs are **coverage-weighted** — a pixel 30 % inside the polygon contributes 0.3 of its
> value — while the `count` outputs are **integer** cardinalities of the weight > 0 pixels. v1.0's
> `Mean_NTL = Sum_NTL / N_Lit` therefore divided a coverage-weighted sum by a whole-pixel count.
> - At ADM1 this was negligible.
> - At municipal scale it was not: the mean was low by 4 % at the median and by more than 20 % in 6 %
>   of lit unit-years (AUDIT A3).
> - **v2.0 fixes it.** Two extra bands (a constant 1 under each mask) give the coverage-weighted
>   counts `N_LitW` / `N_ValidW`, and `Mean_NTL` divides by `N_LitW` (v3.0: `SumLit_NTL / N_LitW`).
> - `PWMean_NTL` is unaffected in structure: its numerator and denominator are both weighted sums over
>   the same pixels.
>
> **`PopPixels` (in the region table, not exported) is a coverage-weighted SUM**, not a count, so it
> is fractional: Tito Yupanqui 47.44, Nazacara de Pacajes 47.22 (measured). The measured values are
> all whole multiples of 1/255, which suggests Earth Engine stores coverage weights at 8-bit
> precision — an observation, not a documented fact.

### 5.2 The identity that makes the two means comparable

Everything below is derivable from the code. Let $L$ be the lit pixels of a unit-year, $b_p$ the
radiance of pixel $p$, $\mathrm{pop}_p$ the fixed weight, and $P=\sum_p \mathrm{pop}_p$ over **all**
pixels. Dark pixels contribute zero to the weighted numerator, so that sum also runs over $L$. Define

$$s=\frac{\sum_{p\in L}\mathrm{pop}_p}{P}, \qquad M_{pw}=\frac{\sum_{p\in L}\mathrm{pop}_p\,b_p}{\sum_{p\in L}\mathrm{pop}_p}$$

— the share of the unit's population living on a **lit** pixel, and the population-weighted mean
radiance **among lit pixels**. Then

$$\textbf{PWMean\_NTL}=s\cdot M_{pw} \qquad\Longrightarrow\qquad \frac{\textbf{PWMean\_NTL}}{\textbf{Mean\_NTL}}=s\cdot\frac{M_{pw}}{\textbf{Mean\_NTL}}$$

Two forces pull against each other.
- $s\le 1$ is **people in the dark**: every populated but unlit pixel adds to the denominator and
  nothing to the numerator, dragging the ratio down.
- $M_{pw}/\text{Mean\_NTL}\ge 1$ is **clustering**: within the lit pixels, people concentrate on the
  *bright* ones.

The measured 2013 rows show clustering winning outright in every large city:

| city | `PWMean_NTL` / `Mean_NTL` |
|---|---|
| La Paz | 42.4 / 12.3 = 3.5× |
| Santa Cruz de la Sierra | 30.5 / 13.6 = 2.2× |
| El Alto | 45.1 / 24.9 = 1.8× |

Large rural municipalities, where people are scattered over dark land, are where the dark-population
term wins.

### 5.3 Which is the right regressor  `[ADVANCED — econometrics]`

| Your question | Column | Why | What will bite you |
|---|---|---|---|
| Municipal aggregate activity / GDP proxy | `log Sum_NTL`, or `log SumArea_NTL` for levels across latitude | extensive; **the only one that aggregates**: summing over units gives the department or the country | blooming; mining and gas-flare light; extraction produces GDP without light (§13) |
| Growth of activity | a fitted trend of `log Sum_NTL` (pure log) within one era | differencing removes the fixed level bias | the 2011 → 2012 break is not a growth event, in any measure (§6.1); two-year differences are noisy in small units (§13) |
| Intensity of use of built-up land | `Mean_NTL` | intensive, land-weighted | **the denominator is endogenous** (§5.4); border pixels in small units (§6.3) |
| Living standards, exposure, access per resident | `PWMean_NTL` | intensive, people-weighted, **exogenous fixed denominator** | the fixed 2024 weight; **its method** (constrained vs not, §6.2) |
| Extensive margin of electrification | the lit share `N_LitW / N_ValidW` | coverage-weighted share of land lit | the `> 0` threshold is the source's; it shifts at 2012 and the VIIRS detection floor rises (AUDIT A14). Whole-pixel `N_Lit` overstates small units |
| Light per person | `Sum_NTL / pop_census` (Stata `ntl_pc_census`) | radiance **per person**, with a census population of the year | it is **not** `PWMean_NTL`. WorldPop-based per-person levels are unreliable unit by unit (§6.2) |

### 5.4 The endogenous denominator  `[ADVANCED — econometrics]`

**`Mean_NTL` has an endogenous denominator; `PWMean_NTL` does not.** When a dark pixel becomes lit —
in a country still electrifying its rural Altiplano and lowlands, the most economically meaningful
event in this dataset — it enters `Mean_NTL`'s numerator *and* its denominator. A pixel that lights up
dimly therefore **lowers** `Mean_NTL`. Electrification, the thing you are trying to measure, moves the
estimator the wrong way. `Sum_NTL`, `N_Lit` and `PWMean_NTL` all rise; `Mean_NTL` can fall.

That is not noise, and no fixed effect removes it: it is a *selected sample whose selection rule is a
function of the outcome*. The remedy costs nothing: **report `Sum_NTL` and `N_Lit` alongside any
`Mean_NTL`**, since `Mean_NTL = Sum_NTL / N_LitW` and the two components move independently.

### 5.5 Three things that look like the same number and are not

1. **`PWMean_NTL` vs `Mean_NTL`.** They have different supports, so they are not nested and their
   *difference* has no interpretation. Their *ratio* decomposes as §5.2.
2. **`PWMean_NTL` vs `Sum_NTL / Population`.** The first is a brightness; the second is a brightness
   per person. Different units.
3. **A `0` vs an empty cell.** These are different claims, and `N_Valid` is what separates them:

| `N_Valid` | `N_Lit` | `Sum_NTL` | `Mean_NTL` | `PWMean_NTL` | means |
|---|---|---|---|---|---|
| 0 | 0 | *(blank)* | *(blank)* | *(blank)* | **nothing was observed.** Not a fact about the ground. |
| > 0 | 0 | `0` | *(blank)* | `0` | observed, and dark |
| > 0 | 0 | > 0 | *(blank)* | ≥ 0 | observed, lit only below the 0.4 nW threshold (v3.0): 2,006 unit-years, 1,969 of them before 2012 |
| > 0 | > 0 | > 0 | > 0 | > 0 | observed, and lit |

Note the middle rows: `Mean_NTL` is **blank** for an observed-and-dark unit, and for one lit only below
the threshold, because a mean over zero lit pixels is undefined. A blank `Mean_NTL` therefore does **not** by itself mean "unobserved". Read
`N_Valid`.

**Measured (2024 preview, all 343 units):**
- Four units are observed and entirely dark (`N_Lit = 0`, `Sum_NTL = 0`, `PWMean_NTL = 0`, `Mean_NTL`
  blank): **Puerto Siles** (Beni), **Ingavi** (Pando), **Santos Mercado** (Pando) and
  **TIOC-Territorio Indígena Multiétnico** (Beni). Puerto Siles, for example, has `N_Valid` 10,382
  and 2,070 residents.
- **No** unit is unobserved: `PWObsShare` = 1 in all 343 rows.

Filling a blank with a zero re-asserts a claim nobody observed. If you must impute, impute explicitly
and report how many rows you touched.

> **Measured 2026-08-08 (Code Editor probe):** a band with zero valid pixels returns **0, not null**,
> from both `sum` and `count` in `reduceRegions`. The blanks in this table come *exclusively* from the
> licensing `If()`s in the script; the reducer itself never supplies them.

### 5.6 Why `PWMean_NTL` is invariant to the resample residual and `Population` is not

`PWMean_NTL` is a **ratio** whose numerator and denominator come from the *same* resampled population
raster, integrated over the *same* pixels. Any residual **scaling** in the resample — a constant
factor across a unit's pixels — cancels. Only `Population` carries it. The support gate (§7.3), which
asserts that the weights and `Population` come off the same raster, is the check that the invariance
actually holds (measured **2.0e-16**).

**What this invariance does not cover, and the Bolivian case makes vivid:** a change in the *spatial
distribution* of the weight inside a unit. That is not a scale factor; it moves the weight between
bright and dark pixels, and `PWMean_NTL` follows it. The constrained R2025A raster puts people only on
detected buildings; the unconstrained GP raster spreads them over land. Swapping one for the other
(TRY IT #3) moved `Population` only −3.9 %, but moved 2013 `PWMean_NTL` by tens of percent (v3.0,
measured 2026-12-02; EXERCISES E5):

| municipality | R2025A 2024 | WorldPop GP 2020 | change |
|---|---|---|---|
| La Paz | 42.54 | 21.14 | −50 % |
| Santa Cruz de la Sierra | 30.55 | 21.54 | −29 % |
| El Alto | 44.88 | 34.62 | −23 % |
| Cochabamba | 41.58 | 31.67 | −24 % |
| Sucre | 26.00 | 9.42 | −64 % |
| Tarija | 15.98 | 8.26 | −48 % |

(The top-8 set also changes: Oruro and Sacaba enter, Potosí and Trinidad drop out.) The Japan
pipeline's equivalent swap (WorldPop → GHS-POP) "barely" moved `PWMean_NTL`. **That reassurance does
not transfer here** — §6.2.

---

## 6. Measurement validity: caveats, and how to misuse this panel  `[TEACHING]`

### 6.1 The series break (default source)

**What the source paper settles** (Cheng et al. 2026, *ESSD* 18, 3449–3479, §3.4 and §7; a copy is in
[`docs/cheng2026_mvnl_essd.md`](docs/cheng2026_mvnl_essd.md)). The annual composites used here
(release v2) are built in two eras:

- **1992–2011: reconstructed.**
  - EOG's monthly DMSP-OLS composites are gap-filled and calibrated to the harmonised annual DMSP.
  - A super-resolution network (*NightNet*) maps each month to a VIIRS-like image. It was trained on
    2013, with Landsat reflectance and the GAIA impervious-surface fraction as extra inputs, so part of
    the reconstructed spatial detail comes from land cover.
  - Each year is the mean of its 12 monthly predictions, calibrated over time against EOG's 2013 VIIRS
    annual composite.
- **2012–2024: VIIRS.**
  - EOG's monthly VIIRS composites are averaged into years after two corrections:
    - values above a global ceiling are capped;
    - high latitudes are gap-filled, but only poleward of 33°, so never over Bolivia.
  - **VIIRS monthly data begin in April 2012, so the 2012 value is an April–December mean.** It is not
    a blend of modelled and observed months, as this README previously guessed from the monthly asset's
    id families.

The authors report city-scale R² of 0.96–0.98 against EOG VIIRS in 2012 and 0.94–0.96 against
radiance-calibrated DMSP (1996–2010), and "no evident abrupt shifts" in their *global* monthly totals.
The journal's public review (Referee #1) judged the 1992–2011 values speculative and not recommended
for quantitative use.

**What this panel measures at the seam** (the notebook, §11). In Bolivia the switch is a
*composition* shift:
- with lit = above 0.4 nW (v3.0), the national lit share falls 13 % and mean lit radiance rises ×1.25,
  while total light rises only 5 %. (With any positive pixel counted as lit, as in v2.x, the lit share
  fell 48 % and the lit mean doubled: most of that was faint reconstructed light below 0.4 nW.)
- it is the largest unit-level transition for `PWMean_NTL` and `Mean_NTL`;
- it hits the dimmest municipalities hardest.

So the paper's "no abrupt shift" holds for totals, but not for how light is spread over pixels.

**Unit by unit, the seam is brightness-dependent in every measure** (v2.0 audit, A1). Into 2012 the
dimmest fifth of municipalities (by 2011 `PWMean_NTL`) gains a median +1.16 log points of total
light, and +1.15 of light per person on the census population. The fourth fifth loses 0.27. A typical
year moves 0.05–0.08. v1.0 said light per person "crosses the seam without a level break", which is
true only of the national total. Growth or convergence regressions that span 2011 → 2012 manufacture
convergence. **No bridge survives its tests** (v3.0, AUDIT §6.5): none can reach the dimmest fifth,
where the DMSP reference is zero.

**Two nine-month years.** 2012 averages April–December. So does **1992**, because the reconstruction's
monthly inputs also begin in April 1992 (verified against the monthly asset, AUDIT P2b). An
April–December mean runs 1–6 % above the full-year mean over Bolivia, and 2012 is itself a one-year
reversal in 129 unit-measures of the anomaly notebook. **1992 is moreover anomalously low** (AUDIT
§6.3, R3): start reconstructed-era growth in 1993. **And a step inside the VIIRS era:** in January 2017
the dim units' total light steps up by a median 0.57 log points, upstream of this panel. Control for
`viirs_phase`.

**Rule:** never compare a level across the 2011 → 2012 boundary, and treat 2012 itself with care.
Either restrict the sample or carry a regime indicator, and refuse to interpret the break as an event.
(Measured 1992 `PWMean_NTL`: Santa Cruz 8.65, El Alto 7.09, La Paz 13.71 — against 30.5 / 44.9 / 42.5
in 2013. How much of that gap is the change of instrument rather than the economy cannot be told from
this panel alone.)

### 6.2 The fixed weight — its year, and its METHOD

**The year.** The weight is one cross-section for every year: WorldPop R2025A **2024**. `PWMean_NTL` is
therefore a **fixed-weight (Laspeyres-type) index**: it measures how bright the night is at the
locations where the **2024** population lived. Bolivia urbanised heavily over the span — El Alto and
the Santa Cruz metropolitan municipalities above all — so in 1992 the index weights by where people
will live thirty years later. Levels in recent years are safe. Long trends inherit that asymmetry.
**Never attribute a change in `PWMean_NTL` to people moving**; by construction it cannot see them.
For 2015–2024, v3.0 ships `PWMeanTV_NTL`, the same mean with each year's own weight: the gap between the
two is the reallocation (median −0.5 %; METHODS §5.5).

**The method.** This is the Bolivian caveat that the Japan panel never had to state.
- R2025A is **built-footprint-constrained**: a pixel with no detected building gets no people.
- The older GP series is **unconstrained**: people are spread across land by a model.

Measured (§5.6, TRY IT #3), switching from one to the other halves La Paz's 2013 `PWMean_NTL` and cuts
Sucre's by two thirds, while barely moving the totals.
- **`PWMean_NTL` levels from two weight methods are not comparable**, and neither is "the" truth. The
  constrained raster is sharper where footprints are mapped; it can also drop people living in
  structures the footprint layer missed.
- TRY IT #3 changes the **year and the method at once** (GP's newest year is 2020). ⚠️ To isolate the
  method, compare `POP_SOURCE = 'worldpop_gp'` with `POP_SOURCE = 'worldpop_r2025a'` +
  `POP_EPOCH = 2020`. That pairing has **not** been measured.

**The control total, now checked against the census (v2.0, §13).** R2025A is adjusted to a UN-based
national total.
- Its Bolivia 2024 total on these units is **12,326,589** (v3.0, on WorldPop's own grid). The 2024
  census counted **11,365,333** (INE), so WorldPop is **+8.5 %**.
- Unit by unit, WorldPop / census ranges from 0.52 to 1.89 across the central 90 % of units.
- By department, totals run from Pando −46 % and Oruro −31 % to Potosí +48 %.
- WorldPop's 2015 → 2024 change correlates only 0.18 with the census-based change.

`Population` is a modelled weight, not a census count. **For per-person measures use census
population**: v2.0 ships `pop_census` (interpolated, every year) and `ntl_pc_census`. `PWMean_NTL` is
much less exposed, because a ratio within a unit cancels an error in the unit's total.

### 6.3 Small units, border pixels — and what the annual grain buys you

**Border pixels.** The smallest municipalities are a few dozen light pixels:
- Tito Yupanqui: 12.9 km², about 60 light pixels (89 touch it), 508 populated 93 m cells;
- Nazacara de Pacajes: 18.4 km²;
- Huatajata: 19.5 km².

In units this small, a large share of pixels straddle the border. The integer `count` vs
coverage-weighted `sum` asymmetry (§5.1) biased v1.0's `Mean_NTL` down; v2.0 divides by the
coverage-weighted count, and v3.0 sums light on WorldPop's 93 m cells, so a border pixel's light goes
to the side where its cells lie. In 156 unit-years less than one pixel-equivalent of lit land lies
inside the unit (`N_LitW < 1`): there `Mean_NTL` is the radiance of a pixel mostly outside it. `Sum_NTL` and `PWMean_NTL` are
coverage-weighted and do not carry the asymmetry, but they still split border pixels between
neighbours. This is also where an unpinned grid hurts most (TRY IT #8).
**Rule:** for units below ~50 km², prefer `PWMean_NTL` and `Sum_NTL` over `Mean_NTL`, and check `N_Lit`
before reading a level.

**Masking.** Cloud, snow and short nights mask *monthly* composites heavily. A masked pixel enters
`PWMean_NTL` as **dark** while `updateMask(> 0)` removes it from `Mean_NTL`, so the same missing
observation moves one estimator and not the other. **Annual composites average that artifact away.**
Measured: `PWObsShare` = 1 for all 343 units in 2024. **Rule:** treat any `PWObsShare` < 1 or
`N_Valid` shortfall in this panel as a finding about the composite or the reconstruction era, not
weather.

### 6.4 Blooming and overglow

Light spreads beyond the surfaces that emit it, inflating lit-pixel counts and `Sum_NTL` near dense
settlement and across administrative boundaries. In Bolivia the exposed units are the small
municipalities ringing La Paz–El Alto, Cochabamba and Santa Cruz de la Sierra. Bright point sources —
mines, gas fields — light up thinly populated units.

**Rule:** treat `N_Lit` as an upper bound on lit area, and be sceptical of small units adjacent to large
bright ones. v3.0 measures the light that falls where nobody lives (`nonres_share` and `ntl_sum_res` in the
Stata panel): 7–38 % of national light, depending on the year (METHODS §5.7).

### 6.5 DMSP: saturation and no intercalibration

If you switch `LIGHTS_SOURCE` to a DMSP preset, values become digital numbers top-coded at 63,
saturating over dense urban cores, and the series is not radiometrically intercalibrated across
satellites. `dmsp_ols_annual` also carries duplicate years (measured: 12 images vs 9 years in its last
twelve), which the period-uniqueness print catches.

**Rule:** never compare a DMSP level to a VIIRS level, and never compare DMSP levels across
satellite-years without an explicit intercalibration. Add a satellite filter before exporting a DMSP run.

### 6.6 The latitude tilt

Reductions run on the native EPSG:4326 grid, so the true ground area of a pixel declines with the
cosine of latitude. Bolivia spans ~9.7 °S to ~22.9 °S, where cos(latitude) runs from 0.986 to 0.921. A
light pixel at the southern border therefore covers **~6.5 % less ground** than one at the northern tip
of Pando (measured on the lit pixels: 0.1975 to 0.2105 km², +6.6 %, correlation with latitude 0.99).
`Sum_NTL`, `N_Lit` and `N_Valid` carry that tilt; the two means, being ratios over the same pixels, do
not. `Population` does not either: the round trip multiplies by `pixelArea()`. **v2.0 adds
`SumArea_NTL`** (radiance × km²), the tilt-free total for level comparisons. Growth is unaffected.

**Rule:** do not convert `N_Lit` to an area by multiplying by a nominal cell size without saying so.

### 6.7 Boundary vintage, names, water — and the two areas

**Vintage.** The limits are SDSN Bolivia's 2025 compilation of the **official** municipal limits, and
the source's own fact sheet notes that boundary disputes persist in almost every municipality. They are
the latest official limits, not settled ones.

**Keys and names.**
- Join on **`geo_id`** (to boundaries) or **`ine_mun_id`** (to INE tables, read as **text**), never on
  `name`: nine names repeat across departments.
- To reach the older 339-unit data, use the geometry crosswalk in `data-quarcs/bolivia343/` (§3).

**Water.** Lakes and salt flats are excluded from every unit by design (§3), so a unit bordering the
Salar de Uyuni or Lake Poopó has a *land* area, and its light statistics never see the salt flat.

**The two areas.** Measured:

| | geodesic `Area_km2` | equal-area `AreaEA_km2` |
|---|---|---|
| total | 1,072,371.41 km² | 1,068,782.57 km² |
| difference | +0.34 % | |
| per-unit range of the difference | +0.25 % to +0.41 % | |

The difference is always positive and larger nearer the equator. That signature is consistent with
Earth Engine's `area()` integrating on a **sphere** of Earth's mean radius while ESRI:102033 integrates
on the WGS84 **ellipsoid**: at 10–23 °S the sphere is ~0.3–0.45 % larger. This is an inference from
the pattern; Earth Engine's documentation was not consulted on it. The script asserts the band
(`[+0.002, +0.006]`, MUST), so a geometry problem — a *negative* or much larger gap — announces itself.

**Rule:** use `AreaEA_km2` for densities, and note that the **same** spherical-area property applies to
`Area_km2` in every other panel in this repo.

### 6.8 Ways to misuse this panel, listed explicitly

- Quoting a single municipality-year level as a fact about the ground — especially for a unit below
  ~50 km².
- Reading `Mean_NTL` as "the brightness of the municipality" (it is the brightness of the *lit part*).
- Reading a blank `Mean_NTL` as "unobserved" (it can mean observed and dark — §5.5).
- Filling blank cells with zeros.
- Comparing `Mean_NTL` across units with very different lit shares without also reporting `N_Lit`.
- Comparing `PWMean_NTL` levels built on different population rasters or methods (§6.2).
- Attributing a `PWMean_NTL` trend to migration, or reading 1992 levels as 1992 exposure.
- Using `Sum_NTL` in levels across the 2011 → 2012 break, or across a source swap.
- Joining on `name`, or on an `ine_mun_id` that a spreadsheet has turned into a number.
- Summing `Population` from the panel and calling it the census.

### 6.9 Paste-ready footnotes  `[ADVANCED — econometrics]`

**F1 — construction.**
> Nighttime-light variables are constructed from a VIIRS-like annual composite series (band `b1`,
> radiance in nW cm⁻² sr⁻¹, native resolution ~463.83 m) aggregated to Bolivia's 343 municipalities
> and indigenous territorial units (SDSN Bolivia 2025 official municipal limits; INE 2024 codes). For
> unit *i* in year *t* we compute:
> - `Sum_NTL`, the sum of radiance over lit pixels (> 0);
> - `Mean_NTL`, `Sum_NTL` divided by the coverage-weighted number of lit pixels `N_LitW`;
> - `PWMean_NTL`, the population-weighted mean of max(radiance, 0) over **all** populated pixels, with
>   unlit pixels entering as zero.
>
> Population weights are WorldPop R2025A (100 m, building-footprint-constrained) for 2024, resampled
> to the light grid by an intensive round trip (counts → density → area-weighted mean → × pixel area)
> that conserves the total. Their sum over the 343 units is 12.32 million. All reductions are
> performed on the light raster's native projection in Google Earth Engine, with no resampling of the
> light data.

**F2 — the series break.**
> The light series (Cheng et al., 2026) is a reconstruction for 1992–2011, predicted from DMSP-OLS by
> a super-resolution model, and VIIRS Day/Night Band data for 2012–2024. The 1992 and 2012 values
> average April–December only. At the 2011–2012 switch the national lit-pixel share falls by half while
> total light changes by 5 %; across municipalities the change depends on initial brightness (about
> +1.2 log points in the dimmest fifth, −0.3 in the fourth). We therefore [restrict the sample to
> *t* ≥ 2013 / allow era-specific unit effects] and do not interpret level or growth differences across
> the break.

**F3 — coverage.**
> Annual composites aggregate a full year of overpasses; in our data every unit-year with a valid
> observation has its full population observed (`PWObsShare` = 1). Four sparsely populated lowland
> units (Puerto Siles, Ingavi, Santos Mercado, TIOC-TIM) are observed but entirely unlit in 2024; for
> them `Mean_NTL` is undefined and `Sum_NTL` and `PWMean_NTL` are zero.

**F4 — the fixed, constrained weight.**
> The population weight is fixed at its 2024 cross-section for every year, so `PWMean_NTL` is a
> **fixed-weight index**: it measures how bright the night is at the locations where the 2024
> population lived, and by construction does not track internal migration. The weight is
> building-footprint-constrained; replacing it with an unconstrained raster (WorldPop Global Project
> 2020) lowers `PWMean_NTL` by 23–64 % in the eight largest municipalities while changing the national
> population total by under 4 %, so our levels are specific to the constrained weight, and we [report
> results under both / use within-unit changes only].

**F5 — the two means are not nested.**
> `Mean_NTL` and `PWMean_NTL` share units but not supports: the former averages over lit pixels, the
> latter over all populated pixels. Their difference has no interpretation; their ratio decomposes as
> *s* · (*M_pw* / `Mean_NTL`), where *s* is the share of population on lit pixels. `Mean_NTL` also has
> an **endogenous denominator**: a newly-lit pixel enters both its numerator and the lit-pixel count,
> so electrification at the extensive margin can lower `Mean_NTL` while raising `Sum_NTL`. We therefore
> report `Sum_NTL` and `N_Lit` alongside any specification using `Mean_NTL`.

**F6 — spatial measurement error.**
> Blooming spreads apparent radiance beyond emitting surfaces, inflating lit-pixel counts and `Sum_NTL`
> near dense settlement and across municipal boundaries. Pixels straddling a boundary contribute their
> covered fraction to sums; the lit-pixel mean divides by the coverage-weighted lit count, so numerator
> and denominator weight border pixels alike. Ground pixel area declines with latitude, by 6.6 % across
> Bolivia; we use the area-weighted total (radiance × km²) for level comparisons. [If using DMSP: digital numbers are top-coded at 63 and saturate over dense urban cores, and the
> series is not intercalibrated across satellites.]

**F7 — boundaries.**
> Units follow the 2025 official municipal limits compiled by SDSN Bolivia, which exclude water bodies
> and salt flats (Salar de Uyuni, Lakes Poopó and Uru Uru); light and population over those surfaces
> are therefore not attributed to any unit. Official limits remain disputed in many municipalities.

---

## 7. Verification

### 7.1 Local

`node --check ntl-popweighted-bolivia-adm3-viirs-like.js`. This is the **only** local check that exists: the
script uses the Code Editor's `ee` / `ui` / `Map` runtime globals and cannot run under Node. A
comment-stripped `diff` against `../ntl-popweighted-japan-adm1/ntl-popweighted-japan-adm1.js` shows
only the §0 departures.

The boundary layer's schema, counts and key uniqueness can also be settled locally, at no Earth Engine
cost, by reading the source `.dbf` with the Python standard library (the CLAUDE.md practice). The
values below agree with that reading.

### 7.2 On Run (cheap prints — these always run)

Recorded on the **2026-12-02** live Runs of the v3.0 script (the delivery Run, a `CLASS_MODE` Run, and a
`CLASS_MODE` + `RUN_PREVIEWS` Run), all configurations default unless stated. Rows whose value v3.0 did
not change carry the 2026-12-01 record.

| print | recorded value |
|---|---|
| RESOLVED CONFIG | lights `viirs_like_annual` / `b1` / annual; population `WorldPop/GP/100m/R2025A/v1/pop` / `population` / 2024 / `BOL`; boundaries `…/bolivia/bolivia343`, key `geo_id`, depts ALL; grid pinned; slug `bolivia343_annual`; tasks 1 |
| Lights band names (from the **unselected** collection) | `["b1"]` |
| Population band names (from the **unselected** image) | `["population"]` |
| Population rasters matched for 2024, BOL | **1** |
| Lights NATIVE scale | **463.83121534928955** m |
| Claimed / native scale | **1.0780** — inside the MUST bracket `[0.7, 1.45]` |
| Population grid after the zero-fill | **92.766** m (MUST be ~100, not ~111,000 — the `setDefaultProjection` repair holds) |
| Nodata guard, ocean box, after the mask | `population_min` / `max` = **null / null** (MUST) |
| Nodata guard, the same box, after the zero-fill | **0 / 0** (MUST) |
| Boundary schema — properties | `area_km2, dept, geo_id, ine_mun_id, name, name_ascii, system:index, unit_type` |
| Field guard — non-null per field | **343** for each of the seven fields (MUST equal the unit count) |
| Units selected | **343** |
| Key uniqueness — units, distinct `geo_id`, distinct `ine_mun_id` | **343 / 343 / 343** (MUST be equal) |
| Departments matched | Beni 20, Chuquisaca 29, Cochabamba 48, La Paz 87, Oruro 35, Pando 15, Potosí 42, Santa Cruz 56, Tarija 11 |
| Departments in DEPTS that matched NOTHING | **`[]`** (MUST) — `["Potosi"]` under TRY IT #1's typo |
| Unit types (the source's labels) | municipality 336, indigenous_autonomy 4, tioc 3 |
| Unit types after the INE override (v3.0) | municipality **335**, indigenous_autonomy **5**, tioc **3**; units changed **1** (MUST equal the one listed: Uru Chipaya, `040903`) |
| Geometry types | Polygon 331, MultiPolygon 12 |
| Area check — min / max of (`Area_km2` / `AreaEA_km2` − 1) | **+0.00249 / +0.00408** — inside the MUST band `[+0.002, +0.006]` (§6.7) |
| Area totals — geodesic, equal-area | **1,072,371.41** / **1,068,782.57** km² |
| Units with non-null `Population` | **343** (MUST; guards the §4.4 naming trap) |
| Total population | **12,326,588.92** (v3.0, native grid; v2.x light grid: 12,318,542.30) |
| Population series — max \|rel diff\| of its 2024 row vs `Population` | **0** (MUST be ~0) |
| Small-unit probe | Tito Yupanqui 12.897 km² → 7,396.0 people on 508.4 populated 93 m cells; Nazacara de Pacajes 18.433 → 757.3 / 219.0; Huatajata 19.545 → 2,847.5 / 417.8 (MUST be > 0). v2.x, light grid: 6,897.7 / 47.44 light cells; 750.9 / 47.22; 2,838.6 / 65.60 |
| WorldPop grids — distinct (CRS, transform) over the series years (v3.0) | **1** (MUST) |
| Lit threshold, latest year (v3.0) — min lit radiance; min positive radiance | **0.4000000059604645** (MUST be > 0.4: float32 0.4 counts as lit); **0.13**, the detection floor (RECORDED) |
| Composites in panel | **33** (12 under `CLASS_MODE`) |
| Span | **1992 → 2024** (2013 → 2024 under `CLASS_MODE`) |
| Images excluded | **0** |
| Period uniqueness | **33 = 33** |
| Chunk manifest | `[[1, 33, "1992", "2024"]]` |
| Chunk invariants | **33 = 33 = 33** (MUST) |
| Time-varying vs fixed weight in 2024, three smallest units (v3.0) | **0** (MUST be ~0: the same raster) |
| Geometry gate | **9.7e-12** on the delivery Run, **1.2e-11** under `CLASS_MODE` (MUST be ~0; the print treats anything above ~1e-9 as a finding) |
| `CLASS_MODE` rows | **96** (8 units × 12 years) |
| Outputs | `CLASS_MODE`: "NO export task was queued". `VERIFY_ASSETS`: "EXPORTS SUPPRESSED" |

Three map layers draw on every Run, centred on Bolivia, with the lakes and salt flats visibly outside
every unit.

The span and the unit count are **recorded, not asserted** — a hardcoded "expect 33" would go quietly
false the moment the asset gained a year. The `MUST` rows are invariants.

**TRY IT observables, each on its own Run (v3.0, 2026-12-02, unless stated):** all eleven are tabulated
in §2.6. The headline numbers:

| TRY IT | measured |
|---|---|
| #1 | La Paz: 87 units, 3,199,644.2 people |
| #2 | DMSP native 927.66 m, uniqueness 12 vs 9, invariants 12 \| 12 \| 9 (with `LIGHT_SUBGRID = false`) |
| #3 | WorldPop GP 2020 total 11,851,436.7, with the `PWMean_NTL` table in §5.6 |
| #4 | 2015 total 10,929,902.1 |
| #8 | Tito Yupanqui 362.3 / Nazacara de Pacajes 57.5 / Huatajata 194.8 people at `scale: 500`, national 598,394.3: the count raster is sampled, not summed (v2.x light grid: 7,305.0 / 893.6 / 2,868.0, national 12,320,030.5) |
| #10 | La Paz 2013 `Mean_NTL` 15.699 → 1.974 with both edits (v3.0, measured); under v2.0 the single edit gave 12.728 → 1.966 |
| #11 | bit-identical `PWMean_NTL` for all 16 class rows of 1992–93 (2026-12-01; v3.0 did not touch the clamp) |

> **Also measured, by a one-off probe:** `viirs_like_annual` has **no negative pixel inside the 343
> units in any year** (min of the per-pixel min over the Bolivia box = 0; ever-negative pixel count = 0).
> If a future Run disagrees with any row above, correct **this document**, not the code — then find out
> what changed.

### 7.3 Previews (`RUN_PREVIEWS`, off by default)

The preview reductions are **full-scale** `reduceRegions` over every unit — `.limit()` runs *after*
the reduce, so it saves nothing. Measured on the full-span Run:

- **First year (1992), first 10 unit-years:** 10 rows, all with non-null means.
- **Latest year (2024), all 343 units:**
  - `Sum_NTL`, `PWMean_NTL`, `PWObsShare` and `Population` are non-null in all 343 rows;
  - `Mean_NTL` is non-null in 339 rows, the other 4 being observed units with no pixel above
    0.4 nW (§5.5);
  - `PWObsShare` = 1 everywhere;
  - Σ `Population` = 12,326,588.9 (v3.0).
- **The support gate:** `max |weight total / table Population − 1|` over all units **MUST be ~0**.
  It reduces the weight raster afresh and compares it with the region table's `Population`. Under the
  zero-fill, the Japan pipeline's count-equality form of this gate would be true by construction, so
  it was restated on totals (as in the world pair). **Measured 2.6e-16 on v3.0** (2.0e-16 on v2.x).

### 7.4 Adopting the optimisation assets (§4.5) — **blocking gates**

A grid mismatch does not raise an error. It shifts every `Population` and `PWMean_NTL` by a constant
factor. **Read the gate numbers before trusting any panel built on an asset.**

The word "blocking" is true in code. Whenever `VERIFY_ASSETS`, `EXPORT_POPDEN` or `EXPORT_REGIONS` is
on, the delivery exports are **not queued at all**, and a print says so. You cannot build an asset and
ship a panel in the same Run. The whole appendix is additionally **inert under `CLASS_MODE`**.

**Adoption is provisional.** The gates compare an asset against the inline chain, so the asset id has
to be *set* for the gate to have something to test. While `VERIFY_ASSETS` is on, no delivery can
queue, which is exactly what makes it safe to set the id before the gate has passed.

1. `EXPORT_POPDEN = true` → Run → check the printed export **bounds** (Bolivia-sized: ~69.6–57.5 °W,
   22.9–9.7 °S) → start the density-asset task (ask the project owner first).
2. When it finishes: `EXPORT_POPDEN = false`, then `POPDEN_ASSET = POPDEN_ASSET_ID` **together with**
   `VERIFY_ASSETS = true` → Run → read the **A1 gate**.
   - Max |relative difference| in `Population`, asset vs inline, **must be < 1e-6**, and both totals
     must be plausible (~12.32 million).
   - Both reductions are pinned to the light grid, which is the asset's base level, and the stored
     density is zero-filled. Only float noise is expected.
   - **If it fails, set `POPDEN_ASSET` back to `null`.**
3. With `POPDEN_ASSET` adopted and `VERIFY_ASSETS` still on: `EXPORT_REGIONS = true` → Run → start
   that task.
4. When it finishes: `EXPORT_REGIONS = false`, then `REGIONS_ASSET = REGIONS_ASSET_ID` (still under
   `VERIFY_ASSETS = true`) → Run → read the **A2 gate**:
   - row count (343);
   - non-null `Population` count;
   - max |relative difference| vs the live reduction, ~0;
   - `Area_km2` recomputed from the asset's geometry matching the stored value.

   The gate prints `LENGTH MISMATCH — GATE INVALID` rather than a misleading number if the two lists
   are not the same length. **If it fails, set `REGIONS_ASSET` back to `null`.**
5. Both gates passed → turn `VERIFY_ASSETS` **off**.

> **A frozen region table snapshots the department filter and the weight year.** The asset id carries
> both (via the slug and `POP_SLUG`), so a changed `DEPTS` or `POP_EPOCH` points at a *different* id
> rather than silently reusing a stale table.
>
> **Neither gate has ever been run**, because neither asset exists.

### 7.5 On the delivered files — MEASURED 2026-12-01

**Export record.** Each export was an Earth Engine task (Task Manager, first attempt each):

| task | runtime | EECU-seconds |
|---|---|---|
| `ntl_popw_bolivia343_annual_panel` (CSV) | 56 s | 10,039.5 |
| `ntl_popw_bolivia343_annual_boundaries` (GeoJSON, first) | 3 s | 0.76 — **delivered with null geometry, superseded** |
| `ntl_popw_bolivia343_annual_boundaries_shp` (SHP) | 47 s | 0.82 |
| `ntl_popw_bolivia343_annual_boundaries` (GeoJSON, re-export with `.geo`) | 5 s | 0.55 |

⚠️ The Drive `gee/` folder still holds the superseded 92 KB GeoJSON under the same name, beside the
good 8.0 MB one. Drive allows duplicate names, and the local sync shows the new file as
`… (1).geojson`. Delete the 92 KB copy in Drive.

**The panel CSV** (v3.0, 2.9 MB). Every check passed:

| check | result |
|---|---|
| rows | **11,319** = 343 × 33, columns exactly the script's `OUT_COLS` |
| `geo_id` | 343 distinct, each present in all years **1992 → 2024** |
| duplicate (`geo_id`, `year`) | **0** |
| `ine_mun_id` | six-digit text with its leading zero, in every row |
| `Population`, `Area_km2`, `AreaEA_km2` | constant within each unit; Σ `Population` = **12,326,588.92** |
| `Mean_NTL` | v3.0: equals `SumLit_NTL / N_LitW` to 1e-12, and exceeds 0.4 wherever it exists. (v1.0 divided `Sum_NTL` by `N_Lit`; v2.x divided `Sum_NTL` by `N_LitW` with lit = > 0; AUDIT §2, §6.6) |
| blanks | the only blanks are **2,394** `Mean_NTL` cells, exactly the unit-years with `N_Lit = 0`, and `PWMeanTV_NTL` before 2015 (7,889 cells) |
| dark rows | **388** rows carry `Sum_NTL = 0` and `PWMean_NTL = 0`; they fall on 48 units, 306 of them before 2012, four in 2024 |
| coverage | `PWObsShare` = 1 everywhere; the smallest `N_Valid` is 89 |

**The boundaries:**
- **GeoJSON** (re-export, 8.0 MB). 343 features with unique `geo_id` and geometry on every one
  (Polygon 331 / MultiPolygon 12, all valid). Their equal-area areas reproduce `AreaEA_km2` to 3.4e-5.
  Attributes match the CSV to 2.5e-16, and names are proper UTF-8. The **first** export had
  `"geometry": null` on all 343 features (92 KB): the GeoJSON writer drops the geometry unless `.geo`
  is in `selectors`. The script now names it.
- **Shapefile** (3.1 MB `.shp`, git-ignored). Geometry identical to the GeoJSON (symmetric difference
  0), attributes identical. ⚠️ Its **`.cpg` says UTF-8 but the `.dbf` is Latin-1**, so accented names
  break in readers that trust the `.cpg`. Read it with an explicit encoding (geopandas:
  `encoding='latin1'`), or use the GeoJSON.

---

## 8. How to run

> **Students and first-time users: use §8.1 (`CLASS_MODE`) instead, and stop after step 3 here.**
> Steps 4–6 write to the owner's Google Drive and spend the project's shared compute quota.

1. Open the [Earth Engine Code Editor](https://code.earthengine.google.com), project
   `ee-carlosmendez777` (or any project that can read the boundary asset — §3's sharing note).
2. Paste `ntl-popweighted-bolivia-adm3-viirs-like.js` into a new script. Set `CLASS_MODE = true` → **Run**. This
   is a ~20-second check that everything resolves, with a chart and no task.
3. Set `CLASS_MODE = false` and `VERIFY_ASSETS = true` → **Run**. This is the full-span, **no-queue**
   diagnostics Run. Read every §7.2 print against the recorded values.
4. *(Optional)* Build and verify the two optimisation assets following §7.4.
5. Restore `VERIFY_ASSETS = false` → **Run**. Three tasks queue (one panel CSV, the GeoJSON, the
   Shapefile). **Ask the project owner before starting them.** All land in the Drive `gee` folder.
   Measured cost of the first delivery: about **10,040 EECU-seconds and under a minute per task** (§7.5).
6. Download the files and run the §7.5 checks. Then run `bolivia343_space_time_anomalies.ipynb` (§11)
   on them.

### 8.1 Running this in a class

Set `CLASS_MODE = true`.
- The window collapses to the last `CLASS_PERIODS` years (12: 2013–2024).
- The panel covers the `CLASS_UNITS` most populous municipalities (8: Santa Cruz de la Sierra, El
  Alto, La Paz, Cochabamba, Potosí, Tarija, Sucre, Trinidad, under the default weight).
- A table and a line chart print in the Console.
- **No export task is queued at all**: the `Export` calls are structurally unreachable.
- Every derived output name also gains a `_classdemo` suffix.

Measured 2026-12-01: the whole Console settles in about **20 seconds**.

`DEPTS = ['La Paz']` (TRY IT #1) is a natural classroom subset: 87 municipalities, from El Alto to
Lake Titicaca's island units.

Students should never start an export task. `EXERCISES.md` is written so that no exercise can queue
one: every exercise runs under `CLASS_MODE`, or pairs `CLASS_MODE = false` with `VERIFY_ASSETS = true`
(as TRY IT #7 and the manifest exercise do).

> **Export tasks write to the requester's Drive and consume the project's Earth Engine compute quota.**
> Ask before starting them. In this repo, an *"Image.load: Asset … does not exist or doesn't allow this
> operation"* failure has twice been **quota exhaustion** putting the project in restricted mode, not a
> missing asset. **Check the quota first.** `EXCLUDE_IMAGES` stays **empty**.

---

## 9. References

- SDSN Bolivia (2025). *Límites Municipales Bolivia 2025* — fact sheet `Ficha-Limites-municipales.pdf`
  and the cleaning report `QA_REPORT.md`, both in `data-quarcs/bolivia343/`.
- INE Bolivia — Censo de Población y Vivienda 2024, municipio/TIOC codes (REDATAM,
  [CPV BOLIVIA 2024](https://redatam.ine.gob.bo/binbol/RpWebEngine.exe/Portal?BASE=PHCCEN24ESPV1)).
- Earth Engine Data Catalog — [WorldPop Global Project Population Data](https://developers.google.com/earth-engine/datasets/catalog/WorldPop_GP_100m_pop)
  and the R2025A release (`WorldPop/GP/100m/R2025A/v1/pop`).
- Earth Engine Data Catalog — [DMSP-OLS Nighttime Lights](https://developers.google.com/earth-engine/datasets/catalog/NOAA_DMSP-OLS_NIGHTTIME_LIGHTS).
- Cheng, H., Geng, M., Li, X., Li, S., Zhao, M., Lin, C., Wang, J., Gong, P., & Zhou, Y. (2026). *A
  temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset
  (1992–2024).* Earth System Science Data, 18(5), 3449–3479,
  [doi:10.5194/essd-18-3449-2026](https://doi.org/10.5194/essd-18-3449-2026). Data:
  [doi:10.25442/hku.31321315.v2](https://doi.org/10.25442/hku.31321315.v2) (HKU Data Hub; this
  panel uses its annual composites). A copy of the paper is in `docs/cheng2026_mvnl_essd.md`.
- Earth Engine guides — [Reducers](https://developers.google.com/earth-engine/guides/reducers_intro),
  [Reducing regions](https://developers.google.com/earth-engine/guides/reducers_reduce_region),
  [Resampling and reducing resolution](https://developers.google.com/earth-engine/guides/resample),
  [Table upload](https://developers.google.com/earth-engine/guides/table_upload),
  [Client vs server](https://developers.google.com/earth-engine/guides/client_server).
- Repo companions — `../ntl-popweighted-japan-adm1/README.md` (the parent fork), and
  `../ntl-popweighted-world-adm1/README.md` (where the pinned-grid and zero-fill fixes were measured).

---

## 10. File inventory

| file | what it is |
|---|---|
| `ntl-popweighted-bolivia-adm3-viirs-like.js` | the pipeline — CONFIG (boundary schema, departments, source registries), resolution, inputs and chunking, the zero-filled population weight, the two-band region table and verification prints, map, per-year reduction, previews, boundaries, outputs, and an advanced appendix. A fork of the Japan annual script (§0) |
| `PRIMER.md` | remote sensing from zero — the beginner layer read before anything else |
| `README.md` | this handoff document and methods appendix |
| `EXERCISES.md` | the lab sheet |
| `bolivia343_space_time_anomalies.ipynb` | the executed exploration notebook (§11): delivered-file checks, the seam test, maps, spatial autocorrelation, distribution dynamics, anomaly detection |
| `bolivia343_space_time_anomalies.html` | the same notebook as static HTML |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel.csv` | **the delivered panel**, 11,319 rows × 22 columns (v3.0 export, 2026-12-02) |
| `viirs-like-via-bolivia343-boundaries/pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year 2015–2024 on its native grid (`Population`, `PopPixels`), from the same script (v3.0) |
| `viirs-like-via-bolivia343-boundaries/bolivia343_census_benchmarks.csv`, `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv` | INE benchmarks on the 343 units (v2.0, §13) |
| `viirs-like-via-bolivia343-boundaries/bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv` | household assets and the asset index 2001/2012/2024; the SDSN *Atlas ODS 2026* indicators (v3.0, §13) |
| `viirs-like-via-bolivia343-boundaries/bolivia343_light_diagnostics.csv` | per unit-year: non-residential and night-fire shares, GAIA impervious surface, monthly precision (v3.0) |
| `viirs-like-via-bolivia343-boundaries/bolivia343_seam_bridge_tests.json` | the pre-registered seam-bridge tests and their outcome (v3.0) |
| `viirs-like-via-bolivia343-boundaries/METHODS.md`, `references.bib`, `CHANGELOG.md` | paper-ready data and methods, its bibliography, the version history |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv` | the CSV twin of the `.dta` (60 variables) |
| `AUDIT.md` | the v2.0 construction audit (findings A1–A14, checks, probe record), the v2.1 documentation audit (V1–V10), and the pre-registered v3.0 audit (§6) |
| `AGENTS.md`, `CLAUDE.md` | orientation for AI agents and reviewers: reading order, ground rules, build graph, revision protocol |
| `verify_bolivia343_claims.py` | the claims register: recomputes every documented number from the data files and writes `CLAIMS.md` (v2.1) |
| `tools/replicate_downstream.sh`, `tools/compare_outputs.py` | rebuild everything downstream of Earth Engine in a scratch directory and compare with the shipped files (v2.1) |
| `tools/requirements-bolivia343.txt` | pinned Python packages (v2.1) |
| `viirs-like-via-bolivia343-boundaries/QUALITY.md`, `REPLICATION.md`, `DECISIONS.md`, `CLAIMS.md`, `SHA256SUMS` | quality statement and limitations register; replication guide; decision log; claims register; checksums (v2.1) |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_variables.csv` | machine-readable variable dictionary, written by the do-file (v2.1) |
| `publish/` | the package's README, LICENSE, CITATION.cff, CLAUDE.md and `code/README.md`, copied by `publish_to_data2026d.sh` |
| `build_bolivia343_benchmarks.py` | builds the INE benchmark files from `inputs/ine/` |
| `bolivia343_validation.ipynb` / `.html` | credibility of levels and growth against the benchmarks (§13) |
| `tools/` | `redatam_counts.py` and `redatam_households.py` (INE REDATAM readers), `build_light_diagnostics.py`, `build_seam_bridge.py`, `ee_diagnostics_bolivia343.js` (the v3.0 diagnostic exports), the two notebook builders and their narrative writers, `audit_probes/` (the Earth Engine probe scripts) |
| `inputs/ine/` | INE census tables and GDP spreadsheets, with provenance and SHA-256 (`inputs/ine/README.md`); the 1.4 GB REDATAM archives in `inputs/ine/raw/` are git-ignored |
| `inputs/sdsn_atlas/`, `inputs/ee_diagnostics/` | the SDSN Atlas tables and the Earth Engine diagnostic tables D1–D8, each with provenance and SHA-256 (v3.0) |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_boundaries.geojson` | **the delivered boundaries**, 343 features with `Population`, `Area_km2`, `AreaEA_km2` (v3.0: native `Population`, one unit type corrected) |
| `viirs-like-via-bolivia343-boundaries/bolivia343_anomalies.csv` | the notebook's anomaly inventory: 4,075 tagged rows, one per flag and window (3,408 distinct flags; §11) |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel.dta` | **the Stata panel** (§12): 11,319 × 60, `.dta` format 118 (Stata 14+), `xtset`, labelled, with notes |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_codebook.{log,pdf}` | its codebook, as text and as PDF |
| `viirs-like-via-bolivia343-boundaries/DATA_GUIDE.md` | the analyst's guide to the panel: sources, construction, variable dictionary, caveats, citation |
| `build_bolivia343_panel_dta.do` | builds the `.dta`, its CSV twin and its codebook (§12) |
| `check_bolivia343_panel_dta.py` | the independent Python cross-check of the `.dta`, including the data signature Stata stored in it |
| `docs/cheng2026_mvnl_essd.md` | the light source's paper (Cheng et al. 2026, *ESSD*), as Markdown |
| `viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_boundaries.{shp,shx,dbf,prj,cpg,fix}` | the delivered Shapefile, **kept locally but git-ignored** (repo-wide rule). The `.dbf` is Latin-1 (§7.5) |

**Outputs as Earth Engine writes them (Google Drive `gee/`), with the default configuration:**
- `ntl_popw_bolivia343_annual_panel.csv` (a single file; the `_c01` suffix appears only when
  `N_CHUNKS > 1`);
- `ntl_popw_bolivia343_annual_boundaries.geojson`;
- `ntl_popw_bolivia343_annual_boundaries.{shp,shx,dbf,prj,cpg,fix}`;
- `pop_bolivia343_wpr2025a_2015_2024.csv` (v2.0, `EXPORT_POP_SERIES`).

With `DEPTS` set, the slug gains the department (e.g. `ntl_popw_bolivia343_lapaz_annual_panel.csv`).

**Optional Earth Engine assets (§4.5, not built), with the default configuration:**
- `projects/ee-carlosmendez777/assets/bolivia/popden_viirs500_bolivia343_wpr2025a2024` (people/m²,
  zero-filled);
- `projects/ee-carlosmendez777/assets/bolivia/regions_bolivia343_wpr2025a2024_viirs500` (the region
  table).

**Boundary inputs:** the SDSN source file, the uploaded Shapefile, the QA report, the cleaning script and
INE's 2024 code list are byte copies in `inputs/boundaries/` (from `data-quarcs/bolivia343/`, commit
`39a5a9c`), with their SHA-256 in that folder's README. Only the 339-unit crosswalk, which this panel
does not use, stays outside.

---

## 11. The exploration notebook — `bolivia343_space_time_anomalies.ipynb`

The notebook reads the delivered files from `viirs-like-via-bolivia343-boundaries/` and re-runs the
§7.5 checks as hard assertions. It then analyses four measures, all as `log(x + ε)`:
- `PWMean_NTL`;
- light per person, `Sum_NTL` ÷ census population (v3.0; v2.x divided by the fixed WorldPop weight);
- `Mean_NTL`;
- the lit share, `N_LitW / N_ValidW`, lit above 0.4 nW (v3.0).

Since v2.0 it is built by `tools/build_anomaly_notebook.py`, with the prose in
`tools/anomaly_notebook_narrative.py`, and its growth and convergence statements are repeated on pure
logs.

It runs every dynamic over **three windows**:
- the full span, 1992–2024;
- the VIIRS era, 2012–2024, as the source paper defines it;
- the full VIIRS years, 2013–2024, which also drop the nine-month 2012.

A conclusion that holds only in the first is about the reconstruction. The notebook runs in about two
minutes with pandas, geopandas (+ pyogrio), libpysal, esda, giddy, mapclassify, seaborn and `ruptures`.
Its `.html` twin needs nothing. It was first run on 2026-12-01 with two windows, then re-run on
2026-12-02 with three, after the paper settled how 2012 is built. The re-run changed:
- the era labels: `reconstructed` / `VIIRS partial year` / `VIIRS`, replacing `back-simulated` /
  `blend` / `observed`;
- 2012's spike noise scale, now the VIIRS-era scale;
- the windows, from two to three.

**Headline results** (v3.0; every number is printed by a notebook cell):

- **The 2011→2012 seam belongs to the source, and it hits dim units hardest.**
  - Nationally, with lit = above 0.4 nW, the lit share falls 13 % and mean lit radiance rises ×1.25,
    while total light rises 5 %. That opposite-sign "composition shift" is now only the fifth largest;
    the largest is the January 2017 step (lit share +41 %, mean lit radiance −25 %).
  - It is the largest unit-level transition for `PWMean_NTL` and `Mean_NTL`, and the year of lowest
    rank stability for all four measures.
  - It hits the **dimmest** municipalities hardest: a median ×2.6 in `PWMean_NTL` on log(x + ε),
    which keeps all 69 units of the dimmest fifth, against ×1.3 for the brightest. (In pure logs only
    36 of the 69 have light in both years.)
  - No measure crosses it cleanly: light per person on census population jumps +0.50 (on log(x + ε))
    in the dimmest fifth and falls 0.26 in the fourth.
  - 2012, a nine-month year (as is 1992), is itself a one-year reversal in 129 unit-measures.
  - Rule: never difference across 2011→2012.
- **VIIRS era.** The two VIIRS windows agree on every row of the comparison table.
  - Total light grew ×1.98 from 2012 and ×1.74 from 2013, with a 2020–2021 pause.
  - Lagging departments caught up: Beni, Potosí and Oruro fastest, Santa Cruz and Tarija slowest.
    Pando fell (−16 % from 2012, −23 % from 2013, in `PWMean_NTL`), driven by Cobija.
  - Light is spatially clustered every year (mean Moran's I 0.29–0.64, all p ≤ 0.001).
  - Dispersion falls: σ-convergence of −0.016 to −0.017/yr in `PWMean_NTL` and −0.026 to −0.028/yr in
    light per person on log(x + ε), faster on pure logs.
  - The 1990s "divergence" on log(x + ε) is the pooled ε compressing dim units' growth. On pure logs
    the 1992–2011 β-slope is −0.016 (convergence), against +0.007.
- **Window comparison.** Three results do **not** survive dropping the reconstruction:
  - rising clustering in the population measures;
  - neighbour-dependent Markov transitions in `PWMean_NTL` (LR p < 0.0001 → 0.28 → 0.21);
  - "a structural break in most units" (68–94 % over 1992–2024; 33–50 % from 2012, 27–43 % from
    2013).
- **Anomalies.**
  - The detectors: one-year spikes/dips (|z| > 5 against era-specific noise, at least 25 %),
    piecewise-linear PELT level shifts and trend changes, and spatial outliers (LISA HL/LH, and change
    out of line with neighbours).
  - Together they write **4,075 rows on 342 units** to `bolivia343_anomalies.csv` (3,408 distinct flags), one row per flag
    and window. Each is tagged `seam` / `system-step` / `dark/zero` / `low-signal` / `small-unit` /
    `window-edge` / `candidate`, with a cross-measure `corroboration` count.
  - The working shortlist: **35 municipalities** with a VIIRS-era candidate that at least three
    measures confirm (99 in v2.1: the `system-step` tag and the stricter `low-signal` tag explain most
    of the change; AUDIT §6.2, deviation log). It is led by Mapiri (La Paz), Reyes (Beni), Caracollo
    (Oruro), San Pedro de Quemes (Potosí), Bolpebra (Pando) and Sabaya (Oruro).
  - Nueva Esperanza (Pando, about −90 %) is the largest single fall.
  - These are candidates for ground-truthing, not explained events.

The thresholds are named constants in the notebook's first code cell. The narrative was written from
the executed outputs, after viewing the figures.

---

## 12. The Stata panel — `ntl_popw_bolivia343_annual_panel.dta` (v3.0, 2026-12-02)

**Purpose.** A self-documenting long panel to distribute to colleagues who analyse it in Stata. The
geometry is deliberately left out; it merges back on `geo_id`. Every file is in
`viirs-like-via-bolivia343-boundaries/`:
- the `.dta`, 11,319 × 60, and its CSV twin `…_full.csv`;
- its codebook (`…_codebook.log` and `.pdf`);
- `DATA_GUIDE.md`, the guide to hand over with it, plus `METHODS.md`, `references.bib` and
  `CHANGELOG.md`.

**User decisions (2026-12-02):**
- descriptive snake_case names, each keeping its CSV name in `char <var>[csv_name]`;
- English labels;
- `.dta` format 118, which opens in Stata 14+;
- panel id `mun_id` = the INE code as a number;
- blank `Mean_NTL` coded as plain `.`;
- derived variables: era indicator + 2012 dummy, lit share, light per person, labelled department and
  unit-type codes, `ln(x+ε)` of the notebook's four measures, and per-unit-year anomaly counts by
  family;
- credit line "Mendez, C. (2026) … Nagoya University", with no URL (the repository is private);
- CC BY 4.0.

**Layout.**

| group | variables |
|---|---|
| identifiers | `mun_id geo_id ine_mun_id mun_name mun_name_ascii dept dept_code unit_type unit_type_code` |
| time / era | `year era viirs_phase partial_year viirs_partial_yr` |
| light measures | `ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_res ntl_mean_lit` (CSV `PWMean_NTL PWMeanTV_NTL Sum_NTL SumArea_NTL SumLit_NTL` — `ntl_sum_res` is built in Stata — `Mean_NTL`) |
| coverage | `n_px_lit n_px_valid n_px_lit_w n_px_valid_w pw_obs_share` (CSV `N_Lit N_Valid N_LitW N_ValidW PWObsShare`) |
| population, areas | `pop_2024 pop_census pop_census_method pop_wp area_ea_km2 area_geod_km2` |
| derived | `lit_share ntl_pc ntl_pc_census ntl_pc_wp`; `ln_*` = ln(x + ε) of four measures; `lnp_*` = pure logs of seven |
| light diagnostics (v3.0) | `nonres_share fire_excess_share gaia_imperv_px month_n month_rse flag_light_pc10` |
| anomaly flags | `anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob anom_shortlist` |

The CSV's `date` column is dropped: the build asserts that it equals `year`.

**Documentation inside the file:**
- a label on every variable;
- `notes` on the variables (formula, units, source, the meaning of missing, v1→v2 changes);
- `char` entries for the CSV name, units, source, formula, each `ε` and its share of 1992–2011 values
  below it;
- nine `_dta` notes: content and version, citation and license, the sources, the eras and partial
  years, construction, merging the geometry, credibility, and the build.

**How it is built and checked.**
- `build_bolivia343_panel_dta.do` (Stata 16+; built with Stata 19 SE in batch) asserts every
  structural fact as it goes:
  - 343 × 33, strongly balanced;
  - unique `(mun_id, year)` and `(geo_id, year)`;
  - the INE department prefix matches `dept`;
  - constants are constant;
  - the population total is 12,326,588.92;
  - `Mean_NTL` is missing exactly when `N_Lit = 0` (2,394 cells), and above 0.4 nW wherever it exists;
  - the time-varying weighted mean is blank before 2015 and equals the fixed one in 2024;
  - the flag families sum to the total;
  - the shortlist size matches the notebook's.

  It then signs the data (`datasignature`), saves with `saveold, version(14)` (`dtaversion` 118), and
  writes the codebook.
- `check_bolivia343_panel_dta.py` re-derives every column independently from the CSVs, the light
  diagnostics and the anomaly table. All 78 checks pass, including the window-free anomaly counting
  (AUDIT A4), the data signature, and a CSV twin equal to the `.dta`.
  - It must read the CSV with `float_precision='round_trip'`. **MEASURED:** pandas' default fast
    parser differs from the exact value by up to 1e-13 (relative) on these 17-digit numbers, while
    Stata's `import delimited` is exact.
- The file also opens in **Stata 18.0**: `datasignature confirm` passes and the `xtset` survives. The
  Stata 17 install on this machine is broken, and StataNow's licence has expired.
- **Geometry merge, tested in Stata 19:**
  - `spshape2dta` on the Shapefile;
  - `merge m:1 geo_id … keepusing(_ID _CX _CY)` matches all 11,319 rows;
  - `spset`, then `coordsys(latlong, kilometers)`;
  - a contiguity matrix with 1 island (Coipasa) and 5.52 mean neighbours, which reproduces the
    notebook's queen weights.

  Names must not be taken from the Shapefile: its Latin-1 `.dbf` arrives garbled in Stata.

**To rebuild.** Follow the order in §13.3. The anomaly variables come from
`bolivia343_anomalies.csv`, so re-run the anomaly notebook before the Stata build whenever the panel
or the thresholds change.

---

## 13. v2.0: the audit, the benchmarks and the validation (2026-12-02)

> **This section is the v2.0/v2.1 record.** Its numbers describe the v2.1 files, now in the package's
> `archive/v2.1/`; v3.0 is §14.

### 13.1 What the audit changed

[`AUDIT.md`](AUDIT.md) lists fourteen findings, the checks that passed, and the full Earth Engine
probe record. In short:
- **Fixed in Earth Engine** (re-export, every unchanged column reproduced to 7e-16):
  - `Mean_NTL` and the lit share now divide by **coverage-weighted** pixel counts (A3);
  - added `SumArea_NTL` (A6);
  - added a yearly WorldPop export with a native-resolution headcount (A7).
- **Fixed in the builds:**
  - the anomaly double count (A4);
  - pure logs added beside the ε logs (A2);
  - census population (A8);
  - `partial_year`, since **1992 is an April–December mean too** (A5);
  - the notebook builders committed (A11).
- **Corrected in the docs:**
  - the seam is brightness-dependent in every measure (A1);
  - the instrument-family and pixel-lighting claims (A12).
- **Documented, not fixable here:**
  - Earth Engine's overlapping border weights (A9, +0.3 to +0.6 %; refuted by the v3.0 cold read,
    which found the units' weights match their areas and the union reduction short, AUDIT §6.7);
  - INE's renumbered codes (A10);
  - a rising VIIRS detection floor (A14).

### 13.2 Benchmarks and validation

`build_bolivia343_benchmarks.py` builds the benchmarks from INE's own tables (`inputs/ine/README.md`):
- **Census population and household electricity, 1992, 2001, 2012 and 2024, on the 343 units:**
  - 2001 and 2012 from INE's 343-unit REDATAM bases, read by `tools/redatam_counts.py`;
  - 1992 shared out from 339 units with 2001 shares;
  - 2024 native;
  - national totals equal INE's.
- **Department real GDP, 1988–2024**, total and non-extractive.
- **Census population interpolated to every year.**

`bolivia343_validation.ipynb` measures (METHODS §5 has the paper version):

| question | answer |
|---|---|
| do levels rank municipalities like census population? | R² 0.32 (1992) → 0.47 (2001) → 0.59 (2012) → 0.73 (2024) |
| … like household electricity access? | `PWMean_NTL` ρ 0.62–0.77 |
| does unit-level light growth track census population growth? | **no** (R² ≤ 0.04 in every window) |
| does it track electricity gains? | weakly, within VIIRS (ρ ≈ 0.3) |
| does department light track GDP? | levels r ≈ 0.97; within-era elasticities 0.26 / 0.33 (imprecise, 9 departments); long-difference r 0.26 (1992–2011), 0.41–0.48 (VIIRS) |
| how noisy is a unit's growth? | residual SD around a 2013–2024 trend 0.10 (large units) to 0.28 (small); twice that in 1992–2011. Trends are significant for 94 % of the 328 units lit every year (90 % of all 343), endpoint differences only above ~0.3–0.8 log points |
| is WorldPop a good denominator? | not unit by unit: +8.4 % nationally, ratios 0.52–1.89, departments −46 % to +48 % |

### 13.3 Rebuild order

From this folder:
1. Earth Engine: paste `ntl-popweighted-bolivia-adm3-viirs-like.js`, Run (defaults), start the panel task and
   the population-series task. Copy both CSVs from the synced Drive folder into
   `viirs-like-via-bolivia343-boundaries/`.
2. `~/miniforge3/bin/python build_bolivia343_benchmarks.py`
3. The anomaly notebook:
   - `tools/anomaly_notebook_narrative.py <json>`
   - `tools/build_anomaly_notebook.py bolivia343_space_time_anomalies.ipynb <json>`
   - `jupyter nbconvert --execute --inplace`, then `--to html`
4. `stata-se -b do build_bolivia343_panel_dta.do`
5. `~/miniforge3/bin/python check_bolivia343_panel_dta.py` (must print 63 of 63)
6. The validation notebook: the same three steps with `tools/validation_notebook_narrative.py` and
   `tools/build_validation_notebook.py`.
7. `~/miniforge3/bin/python verify_bolivia343_claims.py --markdown viirs-like-via-bolivia343-boundaries/CLAIMS.md`
   (must report 0 FAIL).
8. `./publish_to_data2026d.sh`, which checks the claims register, writes `SHA256SUMS`, and rebuilds
   the distribution package in the data repository (data, documentation, build code, v1.0 archive).

`tools/replicate_downstream.sh <scratch>` runs steps 2–7 in a scratch directory and compares the
results with the shipped files; `AGENTS.md` §4 is the full release protocol.

### 13.4 v2.1: documentation and reproducibility (2026-12-02)

The user asked that the data set be documented well enough for future audits by other AI agents and
for replication and validation by external reviewers. No data value changed. The release adds:
- **A claims register.**
  - `verify_bolivia343_claims.py` recomputes 110 claims (documented numbers and facts) from the data
    files alone, and records 17 more that come from Earth Engine probes or the source paper.
  - `CLAIMS.md` is its output: 0 FAIL.
  - Building it disproved eleven statements of v2.0, among them four values rounded twice, a department
    total computed on a different WorldPop variable, the pixel dimensions, a north/south swap, and v1.0
    numbers left in the courseware. All are corrected (`AUDIT.md` §5).
- **An independent review.** A second reviewer read the published package cold, ran R0 and R1, and
  recomputed numbers with its own code. It found twelve further problems (`AUDIT.md` §5.2), each
  re-measured before it was accepted and each fixed:
  - trend statistics computed on 328 of 343 units without saying so;
  - clustered SEs described as HC1;
  - Stata notes that contradicted the documents;
  - unit types presented as INE's;
  - a wrong cause for the population gap;
  - an ε-log comparison across different samples;
  - commands that fail on a clean machine;
  - links that did not resolve in the package.

  The package now also ships this folder's README, primer and exercises, the boundary source with its
  cleaning script, and the publish script.
- **A clean-room rebuild.**
  - `tools/replicate_downstream.sh` rebuilt the benchmarks, the anomaly table, the Stata panel and
    both notebooks in a scratch directory.
  - Every compared file was byte-identical, and the `.dta` identical value by value (same data
    signature).
  - INE's raw REDATAM archives reproduced the committed census tables exactly.
- **Documents.** In `viirs-like-via-bolivia343-boundaries/`:
  - `QUALITY.md`: fitness for use, quality dimensions, limitations L01–L24, open questions;
  - `REPLICATION.md`: six replication levels, software versions, the provenance of the Earth Engine
    files with a fingerprint, and known hazards;
  - `DECISIONS.md`: decisions D01–D28.

  Here: `AGENTS.md`, the orientation file for AI agents and reviewers.
- **The data package now ships:**
  - the build code and the INE input tables (`code/`);
  - the v1.0 files (`archive/v1.0/`);
  - `CITATION.cff`, `SHA256SUMS`, and a machine-readable variable dictionary.


---

## 14. v3.0: the pre-registered audit (2026-12-02)

The owner asked for a fresh-eyes audit of how the panel was constructed and validated, with values to be
replaced where the evidence warranted it. [`AUDIT.md`](AUDIT.md) §6 records it. Every test and its
**decision rule were written down before the test ran**, and the dated amendments say what changed in
the rules and why.

### 14.1 What changed, and why

- **Lit = radiance > 0.4 nW/cm²/sr** for the lit counts, the lit share and the lit mean (`LIT_THRESHOLD`,
  rule PR1): the VIIRS detection floor rises to the 0.4 nW bin by 2022. Totals and the weighted mean keep
  all positive light, because the light below 0.4 nW still predicts the benchmarks; the light above it
  is the new column `SumLit_NTL`.
- **Light sums on WorldPop's 93 m sub-grid** (`LIGHT_SUBGRID`, rule PR5), and **the weighted mean and
  `Population` on WorldPop's native grid** (`PW_GRID = 'native'`, rule PR3): §4.2–§4.3.
- **A time-varying weighted mean**, `PWMeanTV_NTL`, 2015–2024 (owner); the fixed weight stays 2024
  (rule PR4).
- **Uru Chipaya** (`040903`) is typed `indigenous_autonomy`, from INE's list (`UNIT_TYPE_OVERRIDE`).
- **Not changed, by test:** no fire mask (night-fire light is not material, rule PR2); the annual
  composites stay the VIIRS-era definition (B0); no seam bridge (no candidate passed the out-of-sample
  tests, rule PR6); the reconstruction is documented, not replaced (rule PR7).
- **Measured and shipped:** non-residential light is material (rule PR9), so the panel adds residential
  light, the non-residential share and an outlier flag; a January 2017 step in dim units, upstream of
  this panel, is documented and carried as `viirs_phase`.
- **Downstream:** new benchmarks (a census asset index 2001/2012/2024; the SDSN *Atlas ODS 2026*); a
  validation rebuilt on pre-registered tests with province-clustered and spatial SEs, a wild-cluster
  bootstrap for the nine departments, Prais–Winsten trends and Holm adjustments; per-person anomaly
  screening on census population.

### 14.2 Results

`bolivia343_validation.ipynb` runs the pre-registered tests (METHODS §5 has the paper version; every
number is a claim):

| use | verdict | evidence |
|---|---|---|
| cross-section levels, 2012–2024 | **credible** | R² 0.60 (2013) and 0.73 (2024) against census population; net of size, partial r 0.46–0.70 with electricity and assets, −0.69 to −0.50 with poverty; metered electricity, Spearman 0.42–0.67; the SDSN Atlas, 2012 and 2024: 34–37 of 38 signed indicators with the expected sign, 27–30 significant |
| cross-section levels, 1992–2011 | **loose** | R² 0.32–0.47; use 1993, not 1992 |
| unit growth, 2013–2024 | **precise, weakly validated** | partial r ≈ 0.2 with changes in assets and unmet needs, significant (province-clustered, Holm) for one or two pairs; the Atlas's changes 2012→2024: median r 0.10, 4–5 of 38 significant, no better on fitted trends; Prais–Winsten trends significant for 89 % of 328 units but 97 % positive; the January 2017 step, which also makes the lit share and lit mean step in every unit |
| unit growth, 1992–2011 | **unvalidated** | changes track neither census population nor electricity; gas flaring dominates 1992–1994 |
| across 2011→2012 | **not credible** | no seam bridge passes its tests |
| department growth | **not testable** | nine departments; wild-bootstrap p 0.12–0.51 |
| light per person and poverty | **credible in levels**, on census population | partial r −0.49 to −0.41 with poverty, 0.44–0.51 with assets |

The anomaly shortlist is now 35 units (99 in v2.1): the January 2017 step and the stricter low-signal
tag explain most of the change (AUDIT §6.2, deviation log; DECISIONS D44).

**The SDSN Atlas, 2012, 2024 and the change** (validation §C; METHODS §5.6). The owner's Geo Development
Observatory of Bolivia carries the *Atlas ODS 2026* for the same 343 units. Every indicator that
measures the municipality (38 from the censuses, 29 administrative) was tested the same way in 2012, in
2024 and for the change, with expected signs fixed beforehand:
- **levels validate in both years**: with the weighted mean, 37 (2012) and 35 (2024) of the 38 signed
  indicators have the expected sign, 27 and 29 significantly, median sign-aligned partial r 0.38 and
  0.39; no level association is significant with the wrong sign;
- **changes barely do**: 27 of 38 right-signed, 4 significant, median 0.10. Those that follow light are
  services and connectivity (internet, waste collection, own revenue);
- the Atlas's composite IDS: +0.53 (2012) and +0.49 (2024), change +0.08.

**The cold read** (AUDIT §6.7) changed no data value. It made every partial correlation's p-value
province-clustered, which weakens the VIIRS-era growth tests, added fitted-trend versions of them,
restricted `month_rse` to the VIIRS years, and corrected several statements, among them that the 2017
step spares the lit measures and that coverage weights overlap.

### 14.3 Rebuild order (v3.0)

From this folder:
1. **Earth Engine:** paste `ntl-popweighted-bolivia-adm3-viirs-like.js`, Run (defaults), start the panel task and
   the population-series task (and the boundary tasks if they changed). Copy the files from the synced
   Drive folder into `viirs-like-via-bolivia343-boundaries/`. The audit's diagnostic tables come from
   `tools/ee_diagnostics_bolivia343.js` the same way (`inputs/ee_diagnostics/README.md`).
2. `~/miniforge3/bin/python build_bolivia343_benchmarks.py`
3. `~/miniforge3/bin/python tools/build_light_diagnostics.py`
4. The anomaly notebook: `tools/anomaly_notebook_narrative.py <json>`, then
   `tools/build_anomaly_notebook.py bolivia343_space_time_anomalies.ipynb <json>`, then
   `jupyter nbconvert --execute --inplace`, then `--to html`.
5. `stata-se -b do build_bolivia343_panel_dta.do`
6. `~/miniforge3/bin/python check_bolivia343_panel_dta.py` (every check must pass)
7. `~/miniforge3/bin/python tools/build_seam_bridge.py`
8. The validation notebook: the same three steps with `tools/validation_notebook_narrative.py` and
   `tools/build_validation_notebook.py`.
9. `~/miniforge3/bin/python verify_bolivia343_claims.py --markdown viirs-like-via-bolivia343-boundaries/CLAIMS.md`
   (must report 0 FAIL).
10. `./publish_to_data2026d.sh`.

`tools/replicate_downstream.sh <scratch>` runs steps 2–9 in a scratch directory and compares the results
with the shipped files.

---

## 15. v3.1: the DMSP-like reference series is cited (2026-12-03)

A documentation release; no value changes (`CHANGELOG.md` 3.1). The v3.0 audit used the Earth Engine
asset `dmsp_like_econ` as its DMSP reference (diagnostic D6; tests PR6 and PR7) without a citation.
It is the `bloomtopcode_fix` file of Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic Journal*, doi:10.1093/ej/ueaf134, from the authors'
Zenodo release *Harmonized Nighttime Lights, 1992–2025* (doi:10.5281/zenodo.20558766, CC BY 4.0),
uploaded unchanged. The citation is now in `references.bib`, METHODS, DATA_GUIDE, QUALITY L17, the
package's LICENSE and CITATION.cff, and a comment above the script's preset. The exported note string
is unchanged, so the code fingerprint of REPLICATION §6.1 holds.
