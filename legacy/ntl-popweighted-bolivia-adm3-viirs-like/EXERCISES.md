2026-12-01

# Lab sheet — zonal statistics with nighttime lights (Bolivia's 343 municipalities)

**Repository:** `gee`
**Script:** `ntl-popweighted-bolivia-adm3-viirs-like.js` (paste into the
[Earth Engine Code Editor](https://code.earthengine.google.com))
**Prerequisites:** none beyond some scripting in *any* language (R, Python, Stata). First remote-sensing
course: read `PRIMER.md`, then do **E0** below, then README §2.0–§2.6 before E1. The **advanced**
exercises assume more: README §5 before E8, §6 before E10 — both marked `(advanced — econometrics)` and
skippable in a first course.
**Audience:** students meeting remote sensing for the first time (core track), through applied
researchers (advanced track).

**Core track for a first remote-sensing course:** E0 → E1 → E2 → E3 → E5 → E9 — about one three-hour
lab session including the reading. E4, E6 and E7 make a second session. E8, E10 and E11 are the
advanced layer.

---

> **Read this first.**
>
> **Set `CLASS_MODE = true` before you touch anything else, and leave it on for every exercise here**
> (E5 is the one scripted exception, and it swaps in a second safety switch as it turns this one off).
> It narrows the panel to the last twelve years and the eight most populous municipalities, prints the
> table and a chart, and makes the `Export` calls **unreachable**. Every output name also gains a
> `_classdemo` suffix. Nothing you do in this lab can queue a task, spend the project's compute quota,
> or overwrite a delivered file.
>
> **Access.** Three inputs must be readable from your account:
> - the **lights** asset `viirs_like_annual` — shared **"Anyone can read"** (verified 2026-08-08), so a
>   fresh account can read it;
> - the **population** raster — public Earth Engine catalog, always readable;
> - the **boundary** asset `projects/ee-carlosmendez777/assets/bolivia/bolivia343` — ⚠️ **its sharing
>   setting has not been checked.** Instructors: before the lab, either set it to "Anyone can read"
>   (Assets tab → the asset → Share), or hand students `bolivia343_clean_shp.zip` (it lives in the
>   author's `data-quarcs` repository, folder `bolivia343/`), have them upload it (Assets → NEW →
>   Shape files) and point `BOUNDARY_ASSET` at their own copy. Every number in this sheet assumes the
>   uploaded layer is that file: the schema prints in E1 tell you whether it is.
>
> If the lights asset ever fails to read, the only **public** lights preset in this script's menu is
> `LIGHTS_SOURCE = 'dmsp_ols_annual'` — DN units and duplicate satellite-years (E6 is the required
> reading, and its satellite filter is mandatory before trusting a panel). A public *radiance* source
> exists (`viirs_dnb_monthly` in `../ntl-popweighted-japan-adm1-monthly/`), but it is not in this
> script's annual menu: copying its preset in turns the panel **monthly**, from April 2012, and every
> grain-worded expectation below shifts. `Population` and the unit counts are unchanged under any
> lights preset.
>
> **Never start a task in the Tasks tab.** Export tasks write to the script owner's Google Drive and
> spend a shared quota that other work depends on. If the Tasks tab is empty, you have configured the
> script correctly.
>
> **Read the Console top to bottom before you read any number.** `print()` is asynchronous, so output
> arrives out of order; wait until it settles. The provenance line at the top tells you exactly which
> configuration produced everything below it — check it after every edit.
>
> Answers are inline, immediately under each exercise. Read the question, do the work, then read the
> answer. **This folder was Run live on 2026-12-01** — the defaults, a full-span no-queue verification
> Run, and every `TRY IT` in the script — and no Run queued a task. Expected outputs are therefore
> **measured** unless marked ⚠️, which flags a figure that is *derived* (arithmetic on measured values,
> or a deterministic consequence of the code) or *predicted*. If your Console disagrees with this
> sheet, the sheet is what is wrong; record what you saw.

| # | Title | Time | Type |
|---|---|---|---|
| E0 | Before the lab: an account, and a tour of the Code Editor | 20 min, once | setup |
| E1 | Run it, and read the Console like a table of results | 30 min incl. reading | orientation |
| E2 | Reproduce `Mean_NTL` by hand, then explain two area numbers | 25 min | verification |
| E3 | Move the pipeline to another department | 20 min | mechanical |
| E4 | Small units: what a 13 km² municipality can and cannot tell you | 30 min | mechanical + interpretive |
| E5 | Prove that `filterDate`'s end is exclusive | 10 min | mechanical |
| E6 | Swap VIIRS for DMSP, and lose three columns' meaning | 30 min | interpretive |
| E7 | Swap the population weight: constrained vs unconstrained | 25 min | mechanical + interpretive |
| E8 | *(advanced — econometrics)* Why is PW-mean so far above Mean-lit, and when would it fall below? | 30 min | interpretive |
| E9 | A blank `Mean_NTL` and a zero `Sum_NTL`: what did you just learn? | 25 min | interpretive |
| E10 | *(advanced — econometrics)* The fixed-weight index: what can `ΔPWMean` not tell you? | 30 min | interpretive |
| E11 | *(advanced)* Break the support gate on purpose | 40 min | code |

---

## E0 — Before the lab: an account, and a tour of the Code Editor

**Time** ~20 min, once · **Type** setup · **Costs** nothing

**Do this:**

1. **Register a free Earth Engine account.** Go to
   [code.earthengine.google.com/register](https://code.earthengine.google.com/register) with a Google
   account, choose **noncommercial** use, and create a Cloud project when the wizard asks (it proposes
   a name — accept it; the project is just Earth Engine's accounting unit, and the noncommercial tier
   is free).
2. **Open [code.earthengine.google.com](https://code.earthengine.google.com)** and find the four
   panes: the **script editor** (centre), the **map** (bottom), the left panel
   (**Scripts / Docs / Assets**), and the right panel — whose three tabs, **Console**, **Inspector**
   and **Tasks**, this lab uses constantly. The Console is where `print()` output lands; the Inspector
   turns a map click into pixel values; the Tasks tab is where export jobs would appear, and in this
   lab it **must stay empty**.
3. **Prove the pipe works.** Type `print('hello, Earth Engine');` in the editor and press **Run**.
   The string appears in the Console.
4. **Prove you can read the boundaries.** Replace the hello-world with
   `print(ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343').size());`
   and Run. You should see **343**. A red "not found or no access" error means the access note in
   **Read this first** applies to you: upload your own copy and use its path instead.
5. **Load the pipeline.** Paste the whole of `ntl-popweighted-bolivia-adm3-viirs-like.js` over that line, and
   apply the **Read this first** settings (`CLASS_MODE = true`, and your own `BOUNDARY_ASSET` if
   step 4 needed it). Do not Run yet — that is E1.

**Why it teaches:** nothing here is remote sensing, and that is the point — separating the one-time
plumbing from the first real Run means E1's half hour is spent reading results, not fighting
registration or permissions.

---

## E1 — Run it, and read the Console like a table of results

**Time** 30 min incl. reading README §2 · **Type** orientation · **Costs** one Run, no task ·
**Touches** `TRY IT #6`
**Prerequisite:** E0, and README §2 (start at §2.0 if JavaScript is new to you).
**What you change:** `CLASS_MODE = true`. Nothing else.

**Do this:**

1. Paste the script, set `CLASS_MODE = true`, press **Run**. Wait for the Console to settle.
2. Find the **RESOLVED CONFIG** line. Write down the lights asset, the band, the population raster and
   its year and country, what it says about the **grid**, and what it says about exports.
3. Find these six and write down what each one *asserts* rather than what it reports:
   `Field guard`, `Key uniqueness`, `Departments in DEPTS that matched NOTHING`,
   `Units with a NON-NULL Population`, `Period uniqueness`, `Chunk manifest`.
4. Look at the **map**. Notice the holes in the outline layer over the Salar de Uyuni and Lake Poopó.
   Turn on `Population weight` and notice how much slower it is to draw than the lights layer.
5. Add `print('LAST');` as the very last line of the file and Run again.

**Expected output:** RESOLVED CONFIG names `viirs_like_annual`, band `b1`, population
`WorldPop/GP/100m/R2025A/v1/pop`, year 2024, country `BOL`, grid
`crs = the lights' own projection, no scale (pinned)`, exports `SUPPRESSED`. Every field in the field
guard reads **343**; key uniqueness **343 = 343 = 343**; matched-nothing `[]`; **343** non-null
populations; total population **12,326,589**; **12** composites, `2013 → 2024`; period uniqueness
12 = 12; one chunk; **96** panel rows (8 units × 12 years). The chart draws eight series: Santa Cruz
de la Sierra, El Alto, Nuestra Señora de La Paz, Cochabamba, Potosí, Tarija, Sucre and Trinidad.
`LAST` appears somewhere in the middle of the Console, not at the bottom.

**Answer.** The distinction in step 3 is the point of the exercise. Some prints **assert an invariant**
— "units = distinct `geo_id`" *must* hold or the join in README §7.5 is unsafe; "non-null Population =
unit count" *must* hold or the naming trap of README §4.4 has struck; "every field non-null on every
unit" *must* hold because a wrong **property** name in Earth Engine returns null, not an error.
Others **report a fact** — the number of composites, the span. A hardcoded "expect 33" would go quietly
false the moment the asset gained a year, so the script refuses to assert it. Earth Engine has no test
framework; this Console is the entire verification apparatus, and it works only if a human reads it
once and records it.

The holes in step 4 are not a bug: the boundary layer gives water and salt to no unit (PRIMER §7), so
the Salar's pixels appear in no row. `LAST` lands in the middle because `print()` **schedules** a
request and returns immediately. Console order is the order the *server* answered in, not the order you
wrote. That single fact explains most of the confusion beginners have with this environment.

**Why it teaches:** it makes the client/server split a lived experience rather than a paragraph, and it
establishes the habit — read the provenance line, then the assertions, then the numbers — that every
later exercise depends on.

---

## E2 — Reproduce `Mean_NTL` by hand, then explain two area numbers

**Time** 25 min · **Type** verification · **Costs** one Run, no task
**Prerequisite:** E1.

**Do this:**

1. With `CLASS_MODE = true`, Run and expand the printed panel. Find **Santa Cruz de la Sierra, 2013**.
2. Compute `SumLit_NTL / N_LitW` by hand and compare it to `Mean_NTL`. Then compute
   `SumLit_NTL / N_Lit`: why is it smaller? And what is `Sum_NTL − SumLit_NTL`?
3. Compute `N_LitW / N_ValidW`. What does it describe?
4. Now estimate the unit's area from its pixel count: `N_Valid × 0.2151` km² (a 463.83 m × 463.83 m
   cell is 0.2151 km² — *at the equator*). Compare it with `Area_km2`. The gap is larger than you
   might expect; split it into two factors.
5. Compare `Area_km2` with `AreaEA_km2` for the same unit, then find the **Area check** print near the
   top of the Console. Why are two areas of the *same polygon* different, and why always in the same
   direction?

**Expected output** *(inputs measured on the v3.0 panel; the arithmetic is yours)*: `SumLit_NTL`
45,992.51, `N_LitW` 3,004.74, `N_Lit` 3,124, `Mean_NTL` 15.307, `Sum_NTL` 46,064.90. Step 2:
45,992.51 / 3,004.74 = 15.307 agrees to floating-point precision, and 45,992.51 / 3,124 = 14.722 (v1.0's
kind of denominator) is about 4 % smaller; the 72.38 between the two sums is the unit's light below
0.4 nW. Step 3: 3,004.74 / 6,380.14 ≈ 0.47. Step 4: 6,688 × 0.2151 ≈ 1,439 km² against `Area_km2` 1,303.98 — about **10 % too much**.
Step 5: `Area_km2` 1,303.98 vs `AreaEA_km2` 1,299.78 (+0.32 %); the Area check reads a minimum of
**+0.0025** and a maximum of **+0.0041** over all 343 units — every unit's geodesic area exceeds its
equal-area one.

**Answer.** Step 2 is exact **by construction**: `Mean_NTL` is not an independent measurement but
`lit_sum / litw_sum`, computed on the server, and `N_LitW` is exported so you can see the denominator
instead of trusting it. The sum weights each border pixel by the share of it inside the polygon, and so
does `N_LitW`; `N_Lit` counts every touching pixel as a whole one. Dividing the weighted sum by the
whole count (v1.0 did) lowers the mean, here by 4 %. Step 3 is the share of *observed* cells in the municipality that
are lit above 0.4 nW: just under half, because the municipality of Santa Cruz de la Sierra contains far
more than its built-up city.

Step 4's ~10 % splits cleanly into two factors of about 5 % each. **Latitude:** the grid is laid out in
degrees, and a degree of longitude shrinks with cos(latitude) — at Santa Cruz's ~17.8 °S a cell is
0.2151 × cos 17.8° ≈ 0.2048 km², a factor of 1/cos 17.8° ≈ 1.050. **The border:** `N_Valid` is a
`count`, and in this reducer a count is an **integer** — every pixel that touches the polygon counts
as 1, even if only a sliver of it is inside — while a `sum` weights each pixel by the share inside.
6,688 × 0.2048 ≈ 1,370 km², still ≈ 1.05 × `Area_km2`: that is the border pixels. (1.050 × 1.051 ≈
1.103, the whole gap.) The coverage-weighted count removes the second factor:
`N_ValidW` × 0.2048 = 6,380.67 × 0.2048 ≈ 1,307 km², within 0.2 % of `Area_km2`. The border effect
grows as units shrink — that is E4.

Step 5 is a different and subtler lesson. `Area_km2` is computed by Earth Engine from the geometry it
reduces over; `AreaEA_km2` was computed by the boundary's producers in an equal-area projection on the
WGS84 **ellipsoid**. The always-positive gap that is largest nearest the equator is the signature of
Earth Engine integrating area on a **sphere** of Earth's mean radius: at 10 °S the sphere predicts
+0.408 %, at 17.8 °S +0.32 %, at 22.9 °S +0.245 % (⚠️ derived) — the measured maximum, Santa Cruz's
value and the measured minimum, respectively. Neither number is wrong; they are two conventions.
For densities, prefer the ellipsoidal `AreaEA_km2` (README §6.7). A gap with a **negative** sign, or one
far outside that band, would mean the uploaded geometry is not the QA'd file — which is why the print
asserts a band rather than equality.

**Why it teaches:** it turns "a pixel has no size until you name one" into a number the student computed
themselves, separates the two reasons pixel counts are not areas, and shows that even "the area of a
polygon" depends on a convention someone chose.

---

## E3 — Move the pipeline to another department

**Time** 20 min · **Type** mechanical · **Costs** three Runs, no task · **Touches** `TRY IT #1`
**Prerequisite:** E1.

**Do this:**

1. Set `DEPTS = ['La Paz']`. Run. Record the unit count, the total population, and the `slug` in
   RESOLVED CONFIG.
2. Set `DEPTS = ['Potosi']` — no accent. Run. Read the unit count, the `Departments matched` print
   and the `matched NOTHING` print. Do **not** read anything else yet.
3. Fix it to `['Potosí']` and Run. Record the unit count and the population, and read the slug again.
4. Restore `DEPTS = []`.

**Expected output:** step 1 — **87** units, population **3,199,644.2** (v3.0), slug
`bolivia343_lapaz_annual`. Step 2 — **0** units and **no error**: the departments histogram is empty,
the schema print (which reads the first feature) turns red because there is no first feature, and
`Departments in DEPTS that matched NOTHING` prints **`["Potosi"]`**. Step 3 — **42** units (the
full-layer histogram in E1 already told you so); ⚠️ the slug becomes `bolivia343_potosi_annual`; the
population is unmeasured — record it.

**Answer.** `ee.Filter.inList` on a value nothing matches is not an error — it is an empty collection,
and an empty collection propagates quietly all the way to an empty CSV. In a language with exceptions
you would have got one; in a lazy, server-side query language you get silence. That is why the script
prints the departments it actually matched, and — since the silence is the danger — a second print
that *names* every requested department that matched nothing. A print that asserts beats a comment
that warns.

Notice the asymmetry in step 3: the **filter** needs the exact spelling, accent included, because it
compares strings; the **slug** transliterates the accent (`í → i`), because file names should not carry
one. And the file names changed by themselves: every output name, task description and asset id is
derived from one slug built from the boundary vintage, the department list and the light source, so a
subset Run can never overwrite the full panel's file.

**Why it teaches:** the first and most common failure of a re-pointed pipeline is not a crash, it is a
silent empty selection — and the defence is a print, not a try/catch.

---

## E4 — Small units: what a 13 km² municipality can and cannot tell you

**Time** 30 min · **Type** mechanical + interpretive · **Costs** three Runs, no task ·
**Touches** `TRY IT #8`, `TRY IT #9`
**Prerequisite:** E2.

**Do this:**

1. Run the defaults (with `CLASS_MODE = true`) and read the **Small-unit probe**: the three smallest
   units, with `AreaEA_km2`, `Population` and `PopPixels`.
2. Convert each area into "population cells' worth": divide by ≈ 0.0082 km² (the area of one 3″
   WorldPop cell near 16–17 °S). Compare with `PopPixels`, the coverage-weighted count of *populated*
   93 m cells (v3.0 sums population on WorldPop's own grid; README §4.2).
3. Apply `TRY IT #8`: in `regionTableOn`, replace `crs: proj || ntlProj,` with `scale: 500,`. Run. Read
   the probe and the national total again. Then **revert it**.
4. Set `DEPTS = ['La Paz']`, `CLASS_UNITS = 0`, `START = '2024-01-01'`, `END = '2025-01-01'` (87 rows
   — under the 500-row print cap). Find Tito Yupanqui and Nuestra Señora de La Paz, and for each
   compute `N_Valid × 0.206 / Area_km2` (use ≈ 0.207 for Tito Yupanqui, ≈ 0.205 for La Paz). Then
   restore all four settings.

**Expected output** *(v3.0, measured 2026-12-02)*: step 1 — Tito Yupanqui **12.897 km², 7,396.0
people, PopPixels 508.4**; Nazacara de Pacajes **18.433 km², 757.3, 219.0**; Huatajata **19.545 km²,
2,847.5, 417.8**. Step 2 (⚠️ derived) — about 1,570, 2,240 and 2,370 cells' worth of area, so populated
cells cover roughly a third, a tenth and a sixth of each unit. Step 3 — the population **collapses**:
**362.3 / 57.5 / 194.8** people, and the national total falls from 12,326,589 to **598,394 (−95 %)**.
*(On the v2.x light-grid weight the same edit gave 7,305.0 / 893.6 / 2,868.0 — +19 % on Nazacara de
Pacajes — and moved the national total by only +0.012 %.)* Step 4 — ⚠️ predicted, not
measured: Tito Yupanqui's ratio sits well above Santa Cruz's ~1.05 from E2, because a small polygon has
far more border per unit of area. Measured on the v3.0 panel (`N_Valid` and the areas are unchanged
since v2.0): Tito Yupanqui 89 × 0.207 / 12.94 ≈ **1.42**, Nuestra Señora de La Paz 10,327 × 0.205 /
2,049.3 ≈ **1.03**. The coverage-weighted `N_ValidW` brings both back to about 1.00 (1.004 and
0.994).

**Answer.** Three lessons, in increasing order of importance.

**Pixel counts are not areas, and the error grows as units shrink.** A `count` counts a border pixel as
a whole pixel; a `sum` counts its inside share. For a 1,300 km² municipality that is a 5 % effect; for a
13 km² one, where a large fraction of all pixels straddle the border, it is over 40 %. v1.0's
`Mean_NTL = Sum / N_Lit` inherited it and was biased low; since v2.0 the mean divides by the
coverage-weighted `N_LitW`, which weights border pixels the way the sum does (README §5.1, AUDIT A3).

**The grid you reduce on is part of the answer.** `scale: 500` is not "about the same" as a raster's
own grid: Earth Engine builds a *different* lattice for the request, and the raster is read through it.
In v3.0 the population is a 93 m **count** raster, and asked for 500 m cells Earth Engine *samples* it
— each 500 m cell takes one small cell's count instead of the sum of the ~29 it covers — so 95 % of the
people vanish, and `PWMean_NTL`, whose numerator stays pinned, jumps about 28-fold. On v2.x's
light-grid weight the same edit was subtle: Nazacara de Pacajes gained 19 % of its people while the
national total moved by a hundredth of a percent — **an aggregate cannot see a per-unit error that
averages out**, which is why the probe prints individual units. Either way, the fix is the same: every
reduction passes a raster's own projection (`crs: ntlProj`, `crs: popProj`) instead of a round number of
metres. In the world pipeline the lattice trap measured 9–22 % on a single region.

**And the most important point is the one the row count hides.** Going down to 343 municipalities does
not give you finer *measurement*; it gives you *the same 464 m measurement, cut into pieces*, some of
them only a few dozen pixels. A small lakeside municipality can take much of its light from a brighter
neighbour (blooming, README §6.4) and much of its population from a single village. If the answer you
need is genuinely sub-municipal, you need a finer sensor, not a finer polygon.

**Why it teaches:** it separates two things students routinely conflate — the resolution of the *units*
and the resolution of the *data* — and it attaches a measured, per-unit cost to an innocent-looking
parameter.

---

## E5 — Prove that `filterDate`'s end is exclusive

**Time** 10 min · **Type** mechanical · **Costs** two Runs, no task · **Touches** `TRY IT #5`, `TRY IT #7`

**Do this:**

1. Set `START = '2013-01-01'` and `END = '2015-01-01'`. Run (still `CLASS_MODE = true`) and read the
   span print.
2. Now set `START = '2013-01-01'`, `END = '2025-01-01'`, `N_CHUNKS = 7` (the delivery default is **1**
   — one task holds all 33 years — so give the manifest something to show) — and, **as a pair**,
   `CLASS_MODE = false` with `VERIFY_ASSETS = true`. The second switch suppresses all queuing while
   the first is off, so the Tasks tab stays empty and the manifest shows all seven delivery chunks
   (under `CLASS_MODE` it would collapse to one). Run, read the span print, the chunk manifest and the
   `EXPORTS SUPPRESSED` line, then restore all five settings.

**Expected output:** step 1 — **2** composites, span `2013 → 2014`. Step 2 — 12 composites, span
`2013 → 2024`; the manifest reads **2 + 2 + 2 + 2 + 2 + 1 + 1** (`2013→2014`, `2015→2016`,
`2017→2018`, `2019→2020`, `2021→2022`, `2023`, `2024`); the chunk-invariants print shows
**12 = 12 = 12**; the Console says `EXPORTS SUPPRESSED`; and the Tasks tab gains nothing.

**Answer.** The window is half-open: `END` is **exclusive**, so `'2015-01-01'` includes 2014 and
stops. An off-by-one period at the end of a window is the commonest silent error in this workflow,
because it never announces itself — you simply get one period fewer or more than you meant, and the
regression still runs.

The manifest is worth a second look. Twelve years in seven blocks gives 2,2,2,2,2,1,1, not 2,2,2,2,2,2,0:
the split spreads the remainder one period at a time instead of front-loading it. The obvious formula,
`ceil(12 / 7) = 2` years per block, would have left the last block **empty** — and an empty block does
not merely waste a task, it makes `first()` null and replaces the *entire* manifest with a red error,
while the export tasks have already been queued. You would have had seven files and no record of which
years were in which.

**Note that step 2 had `CLASS_MODE` off — and that it was still incapable of queuing a task,** because
`VERIFY_ASSETS = true` suppresses delivery by an independent switch (README §7.4). That belt-and-braces
pairing is the pattern to copy whenever you want to see the full delivery manifest without creating
anything. Restore `CLASS_MODE = true` and `VERIFY_ASSETS = false` before moving on.

**Why it teaches:** half-open intervals and off-by-one partitions are exactly the class of bug that
survives review, because both produce output that looks correct.

---

## E6 — Swap VIIRS for DMSP, and lose three columns' meaning

**Time** 30 min · **Type** interpretive · **Costs** two Runs, no task · **Touches** `TRY IT #2`
**Prerequisite:** E1. Read README §6.5 afterwards, not before.

**Do this:**

1. Set `LIGHTS_SOURCE = 'dmsp_ols_annual'` (a public-catalog asset — no project access needed) **and**
   `LIGHT_SUBGRID = false` (the 93 m sub-grid under 30″ DMSP pixels exceeds interactive memory). Run.
2. Read the RESOLVED CONFIG line. Several fields changed that you did not type. Name them.
3. Read the **Lights band names** print, then the **period uniqueness** print carefully. Does it pass?
4. Read the native-scale print. Then look for the *reduction* scale in RESOLVED CONFIG. Why is there
   none?
5. Read the total population. Compare it to E1's.
6. Compare a `Sum_NTL` value here to one from the default VIIRS run. What does the ratio mean?

**Expected output:** step 2 — the band becomes `stable_lights`, the units `DN 0-63`, and the slug
(⚠️ derived from the code) `bolivia343_dmspols`. Step 3 — the image carries four bands
(`avg_vis, stable_lights, cf_cvg, avg_lights_x_pct`), and the period-uniqueness print **fails**: under
`CLASS_MODE` the last 12 *images* span only the 9 years `2005 → 2013`, so it reads **12 vs 9** — and the
chunk-invariants print flags the same hazard independently (**12 = 12 ≠ 9**). Step 4 — native scale
**927.66 m** (claimed/native ratio 1.078, inside the assert bracket). Step 5 — **12,326,588.9**, exactly E1's
(v3.0): population no longer depends on the light grid. The print checking the time-varying weight in
2024 turns red, because DMSP-OLS has no 2024 image. Step 6 — record it; it is not a conversion factor.

**Answer.** Four things are on display at once, and only one of them is loud.

**The grid.** DMSP-OLS sits on a ~928 m grid, twice as coarse as VIIRS. Reducing it on a 500 m request
would resample each native pixel about (927.66/500)² ≈ 3.4 times, inflating `Sum_NTL`, `N_Lit` and
`N_Valid` by that factor while leaving the two means — ratios of quantities computed on the same pixels
— untouched: a wrong number that looks entirely reasonable. This script cannot make that mistake,
because it never names a reduction scale: every reduction is **pinned to the source's own projection**,
so swapping the source swaps the grid with it. The preset's `scale` only feeds the ratio print, which
checks that the preset describes the asset you think it does.

**The population did not move at all.** Since v3.0 the population is summed on WorldPop's own grid, and
each population cell reads the light of whichever light pixel holds it, so swapping a 464 m light grid
for a 928 m one changes the light each person sees but not the people. (Under v2.x, which first moved
the population to the light grid with the conserving "density round trip" of README §4.2, the same swap
changed Bolivia's total by 0.09 %: the recipe conserves a count on any target grid, up to the edges.)

**The duplicate periods.** DMSP-OLS carries two satellites across much of the series, so two images
share a year. Chunk membership is matched by timestamp **value**, so those images would both be reduced
— and if the duplicate straddles a chunk boundary, the same unit-year rows would appear in **two** output
files. Nothing about the manifest reveals this unless you add the numbers up. The uniqueness print
exists for exactly this, and this preset is the reason it exists. **Fix it by filtering to one satellite
before exporting anything.**

**The units.** DN is not radiance. It is a 6-bit sensor output, top-coded at 63, and it can saturate over
the brightest urban cores — the centre of Santa Cruz or La Paz–El Alto may be bounded by an instrument
limit rather than by the city (use the Inspector on the map to look). The series is also not
radiometrically intercalibrated across satellites. `Sum_NTL` from a DMSP run and `Sum_NTL` from a VIIRS
run are not the same variable in different units; they are different variables. Nothing in the CSV
says so.

**Why it teaches:** a source swap is a one-word edit that changes the meaning of three columns, the
validity of a fourth, and the correctness of the partition — and only one of those announces itself.
This is the exercise that earns the registry's `note` fields.

---

## E7 — Swap the population weight: constrained vs unconstrained

**Time** 25 min · **Type** mechanical + interpretive · **Costs** three Runs, no task ·
**Touches** `TRY IT #3`, `TRY IT #4`
**Prerequisite:** E1; PRIMER §7 (what "constrained" means).

**Do this:**

1. Restore the default lights preset. Set `POP_SOURCE = 'worldpop_gp'` (the older, *unconstrained*
   WorldPop, defaulting to 2020) **and** `POP_SERIES_YEARS = [2020]` (GP ends in 2020, and the series
   guard stops any year a preset lacks). Run.
2. Record the total population, and compare it to E1's.
3. Record `PWMean_NTL` for 2013 for the printed municipalities, and compare them to E1's. Which units
   are in the chart now?
4. Restore `POP_SOURCE = 'worldpop_r2025a'` and instead set `POP_EPOCH = 2015`. Run. Record the total,
   and read the slug in RESOLVED CONFIG.
5. In the registry, change `worldpop_gp`'s `band` to `'population_count'`, select that preset, and
   Run. What kind of failure is this? Undo it, and restore `POP_EPOCH = null`.

**Expected output** *(v3.0, measured 2026-12-02)*: step 2 — **11,851,436.7**, against 12,326,588.9:
**−3.9 %**. Step 3 — 2013 `PWMean_NTL`, default → unconstrained:

| municipality | R2025A 2024 (default) | WorldPop GP 2020 |
|---|---|---|
| Nuestra Señora de La Paz | 42.542 | **21.141** |
| Santa Cruz de la Sierra | 30.547 | 21.540 |
| El Alto | 44.882 | 34.624 |
| Cochabamba | 41.584 | 31.673 |
| Sucre | 25.999 | 9.424 |
| Tarija | 15.984 | 8.262 |

and the top eight changes: **Oruro** (20.501) and **Sacaba** (10.100) enter, Potosí and Trinidad drop
out. Step 4 — **10,929,902.1** (−11.3 %), and the slug is still `bolivia343_annual`. Step 5 — ⚠️ not
Run in this folder (the behaviour is measured elsewhere in this repo): a **red error**, not a null column.

**Answer.** Step 3 is the substantive result, and it is the opposite of what you might expect from a
"which population product" choice. The total barely moved; the **weighted mean halved in La Paz**.
`PWMean_NTL` is a ratio whose numerator and denominator use the same weights, so a change in the weights'
*level* cancels. A change in their *location* does not. The constrained raster puts people only on
cells with detected buildings — which are overwhelmingly the lit ones — so the average resident sits in
the light. The unconstrained raster spreads the same people over every cell of the municipality,
including dark hillside, puna and valley floor, so a large share of them now sits on zero radiance.
Municipalities with a compact city in a large territory (La Paz, Sucre, Tarija) move most. Note too that
the set of "most populous" units changed: the two rasters disagree about *where* people are at the
municipal scale, not only about how many. **If you use `PWMean_NTL` as a regressor, the choice of
population product is not innocuous here** — say which you used, and why (README §6.2, §6.9).

Two caveats keep this honest. The swap changed **year and method at once** (2024 → 2020, constrained →
unconstrained), so it is not a clean experiment; README §6.2 separates them. And `Population` totals are
modelled: R2025A is adjusted to international population totals, which is why its 12.33 million exceeds
the 2024 census count.

Step 4: the year changes Population by 11 % — and **nothing in the panel's file name says so**. Only the
two optional asset ids carry the weight's year; if you ever export under a non-default weight, set
`NAME_OVERRIDE` first, or two different datasets will share one file name.

Step 5: `.select()` on a name the image does not have is a **hard error**, not a silent null — a mercy,
but a treacherous one, because the error fires *before any print runs*. That is why both band-name
prints read the **unselected** image. This exact typo sat undetected in two of this repository's other
scripts until 2026-08-08, because those scripts had never been Run.

**Why it teaches:** it separates "which number moved" from "which number matters", it shows that a
weight's *geography* matters more than its total, and it demonstrates the difference between a failure
that shouts and one that whispers.

---

## E8 — *(advanced — econometrics)* Why is PW-mean so far above Mean-lit, and when would it fall below?

**Time** 30 min · **Type** interpretive · **Costs** one Run, no task
**Prerequisite:** E1, E7, README §5.2, and a course in regression (the answer leans on weighted means and
covariance).

**Do this:**

1. Restore the defaults. Set `CLASS_UNITS = 0`, `START = '2013-01-01'`, `END = '2014-01-01'` (343
   rows — one year fits under the 500-row print cap). Run.
2. Compute `PWMean_NTL / Mean_NTL` for every unit with a non-blank `Mean_NTL`. Sort it. Write down the
   three highest and three lowest, with each unit's `Population / AreaEA_km2`.
3. **Before reading the answer,** write one sentence predicting which kinds of municipality sit at each
   end of that ranking — and whether *any* sits below 1.
4. Check `PWObsShare` for the same rows.
5. Using E7's numbers, compute the same ratio for La Paz under the unconstrained weight.
6. **The seasonal half of this exercise cannot be run at annual grain** — its mechanism is month-by-month
   masking, which annual compositing averages away. Open
   `../ntl-popweighted-japan-adm1-monthly/EXERCISES.md`, E8 steps 3–5, and run the comparison there.

**Expected output:** three ratios are known (inputs measured on the v3.0 panel, ratios ⚠️ derived): La
Paz 42.542 / 15.699 ≈ **2.71**, Santa Cruz de la Sierra 30.547 / 15.307 ≈ **2.00**, El Alto 44.882 /
27.214 ≈ **1.65**. (v2.x's `Mean_NTL`, which counted any positive pixel as lit, gave 3.33, 2.16 and
1.66.) ⚠️ The rest is predicted, not measured: ratios above 1 almost everywhere under the default
weight, highest where a compact town sits in a large dark territory. `PWObsShare` at or near 1 in every
row (it was 1, to float precision, for all 343 units in 2024 — measured). Step 5: 21.141 / 15.699 ≈ **1.35** — half
the default ratio, from the weight alone.

**Answer.** The two means are not two estimates of one quantity. From README §5.2, with *s* = the share
of the unit's population living on a **lit** pixel and *M_pw* = the population-weighted mean radiance
**among lit pixels**:

$$\frac{\text{PWMean\_NTL}}{\text{Mean\_NTL}} = s \times \frac{M_{pw}}{\text{Mean\_NTL}}$$

Two forces pull against each other. The first factor, *s* ≤ 1, is **people in the dark**: every
populated pixel that is unlit adds population to the denominator and nothing to the numerator. The
second, *M_pw*/`Mean_NTL` ≥ 1, is **clustering**: within the lit pixels people concentrate on the
bright ones, and a population-weighted mean of a positively covarying variable exceeds its unweighted
mean.

Under a **constrained** weight, the first force is weak by design: people sit only on built-up cells,
and built-up cells are nearly always lit, so *s* is close to 1 and clustering wins — hence ratios of about
1.6 to 2.7 in the large cities. `Mean_NTL`, by contrast, averages *every lit pixel* in the municipality,
including dimly lit roads and outlying hamlets, which drags it down most where a bright core sits in a
big territory (La Paz). Step 5 isolates the first force: the unconstrained weight puts people on dark
cells, *s* falls, and the ratio halves. `Mean_NTL` barely moves (La Paz 15.70 → 15.62, because the 93 m
sub-grid is the population raster's grid): the fall comes from the weight. A ratio
**below 1** requires the dark-population term to win; under the default weight that is a prediction worth
testing, not an expectation.

**Why it teaches:** it shows that two averages of the same raster can differ for reasons living entirely
in their denominators — and that the *population product* is part of the estimator, not a neutral input.

---

## E9 — A blank `Mean_NTL` and a zero `Sum_NTL`: what did you just learn?

**Time** 25 min · **Type** interpretive · **Costs** two Runs, no task · **Touches** `TRY IT #10`,
`TRY IT #11`
**Prerequisite:** E1. Set `START = '2024-01-01'`, `END = '2025-01-01'`, `CLASS_MODE = true`,
`CLASS_UNITS = 0` (343 rows).

**Do this:**

1. Run. In the printed panel, hunt for rows where `Mean_NTL` is blank. For each, read `N_Lit`,
   `N_Valid`, `Sum_NTL`, `PWMean_NTL`, `PWObsShare`, `Population`, `AreaEA_km2` and `dept`.
2. Check every row you found — and a few ordinary ones — against the licensing table below: no row may
   violate it, blank or not.
3. Apply `TRY IT #10` (both edits: `raw.gt(LIT_THRESHOLD)` → `raw.gte(0)` and `rv.gt(LIT_THRESHOLD)` →
   `rv.gte(0)`) and Run with the default `CLASS_UNITS = 8` and
   `START = '2013-01-01'`, `END = '2015-01-01'`. What happened to `Mean_NTL`, `N_Lit` and `PWMean_NTL`?
   Revert it.
4. Write down, in one sentence each, **four** distinct real-world situations that could produce a row
   with `N_Lit = 0` — and say which of them can explain *these* rows.
5. **The "nothing was observed" row cannot be produced at annual grain over Bolivia** (every unit was
   fully observed in 2024). Open `../ntl-popweighted-japan-adm1-monthly/EXERCISES.md`, E9, to see blank
   `Sum_NTL` rows appear in monthly winter composites.

**Expected output:** step 1 — exactly **four** blanks, all observed and dark (`N_Lit = 0`, `N_Valid > 0`,
`Sum_NTL = 0`, `PWMean_NTL = 0`, `PWObsShare = 1`):

| unit | dept | `AreaEA_km2` | `Population` |
|---|---|---|---|
| Puerto Siles | Beni | 2,084.8 | 2,070 |
| Ingavi | Pando | 5,417.8 | 1,257 |
| Santos Mercado | Pando | 6,608.8 | 1,431 |
| TIOC-Territorio Indígena Multiétnico | Beni | 6,474.6 | 3,775 |

(Puerto Siles' `N_Valid` is 10,382.) Step 3 — `Mean_NTL` collapses (La Paz 2013: **15.70 → 1.97**; Santa
Cruz: **15.31 → 7.22**; measured live, and equal to `Sum_NTL / N_ValidW` on the v3.0 panel), `N_Lit`
becomes equal to `N_Valid` (and `N_LitW` to `N_ValidW`), and `PWMean_NTL` does not move.

**Answer.** No row can violate the table because these are not independent facts. `Mean_NTL` is written
as blank **exactly when** `N_Lit = 0`, that is, when no pixel exceeds 0.4 nW. `Sum_NTL` is then blank
(nothing observed), `0` (observed and dark), or positive but faint (light only below the threshold).
The three-way rule is README §5.5:

| `N_Valid` | `N_Lit` | `Sum_NTL` | means |
|---|---|---|---|
| 0 | 0 | *(blank)* | nothing was observed |
| > 0 | 0 | `0` | observed, and dark |
| > 0 | 0 | > 0 | observed, lit only below 0.4 nW (v3.0) |
| > 0 | > 0 | > 0 | observed, and lit |

These four rows are the **observed-and-dark** case, and every column says so: `Sum_NTL = 0`, not blank, because ten
thousand pixels were looked at; `PWObsShare = 1`, because all of the population was observed;
`PWMean_NTL = 0` is an **honest zero** — the average resident was observed, and saw no light the
instrument could register. `Mean_NTL` is blank because the mean of *lit* pixels over *no* lit pixels is
undefined, not zero. Before 2026-08-08 a fully masked region and a fully dark one produced **byte-identical**
rows in this pipeline family; the If()-licensing in the script is the only thing that tells them apart.

Step 3 is why `Mean_NTL`'s blank is right: without the lit mask, its denominator becomes every observed
pixel, so it measures the *land*, not the lit land, and it falls by a factor of eight in La Paz. The weighted
mean never used that mask, so it does not move.

The four situations behind `N_Lit = 0`:

1. **The unit really was dark** — a few thousand people spread over thousands of km² of Amazonian
   lowland, with lighting below what the composite registers. **This is the one that applies here.** Note
   what "dark" means in this asset: it has no negative pixel anywhere in Bolivia in any year (measured —
   `TRY IT #11` shows the clamp it would need is idle), which suggests its producers floored background
   noise at 0. A zero is "below the product's floor", not a count of zero photons.
2. **The unit was masked** — cloud or stray light removed every pixel from the composite. Then
   `N_Valid = 0` and `Sum_NTL` is blank. Not the case here (`N_Valid > 0`), and at annual grain over
   Bolivia not seen at all; step 5 is where you see it.
3. **The composite is a reconstruction** — the 1992–2011 images are predicted from DMSP by a
   super-resolution model (Cheng et al. 2026), so "radiance > 0" is a property of a model's output. A zero there is a much weaker statement than these
   2024 zeros.
4. **A geometry or grid pathology** — a unit so small that no pixel touches it. Not a risk here: even
   Tito Yupanqui is about sixty pixels (E4).

**The rule this exercise installs:** a blank in this panel means *"no pixel entered the sample"*, and
nothing more; a zero means *"observed, and below the floor"*. Filling a blank with a zero asserts
darkness, which is one of several possibilities. If you must impute, impute explicitly and report how
many rows you touched.

**Why it teaches:** it is the cheapest possible demonstration that missing data in remote sensing is a
*measurement* category, not a data-cleaning nuisance — and it forces the distinction between "dark" and
"unobserved" before it costs someone a coefficient.

---

## E10 — *(advanced — econometrics)* The fixed-weight index: what can `ΔPWMean` not tell you?

**Time** 30 min · **Type** interpretive · **Costs** two Runs, no task · **Touches** `TRY IT #4`
**Prerequisite:** E1, E8, README §6.2, and enough index-number theory to know the word *Laspeyres*.

**Do this:**

1. Set `CLASS_UNITS = 0`, `START = '2024-01-01'`, `END = '2025-01-01'` (one year, 343 rows). Run with the
   default weight and record each unit's `Population`.
2. Set `POP_EPOCH = 2015` and Run again. Record the total and each unit's `Population`. Which units gained
   between 2015 and 2024, and which lost?
3. Consider a municipality that lost 15 % of its population between 2015 and 2024, with no change in
   lighting anywhere. What happens to its `PWMean_NTL` under the 2024 weight? Under the 2015 weight?
4. Now consider **1992**. The default weight places people where they lived in **2024** — El Alto at its
   present size, the Santa Cruz plains settled. What does `PWMean_NTL` for 1992 describe?
5. Write down what a coefficient on `Δ log PWMean_NTL` in a two-way fixed-effects panel is actually
   identifying.

**Expected output:** the national totals are measured (v3.0) — **12,326,589** (2024) and **10,929,902**
(2015), −11.3 %. ⚠️ The per-unit pattern is unmeasured: expect the Santa Cruz metropolitan municipalities and El
Alto to gain fastest and many rural altiplano municipalities to lose share — record what you see.

**Answer.** Under a **fixed** weight, step 3's municipality shows **no change at all** in `PWMean_NTL` —
the weights describe one settlement pattern for all 33 years, so people cannot move. Under a weight that
tracked the population, it would change, because the average resident would now be somewhere else.

`PWMean_NTL` is therefore a **Laspeyres-type fixed-weight index**: it measures how bright the night is at
the locations where the base-year population lived. Its variation over time comes *entirely* from light
changing at fixed locations. That is a feature, not a bug — it is what makes the denominator exogenous to
the outcome, unlike `Mean_NTL`'s (README §5.4) — but it means the index is structurally blind to exactly
one thing: **residential relocation.** Step 4 makes this vivid: with a 2024 base, the 1992 value weights
neighbourhoods by people who would arrive there over the next three decades. In a country whose urban
geography moved as much as Bolivia's did — El Alto's growth, the shift toward Santa Cruz — that is a
substantive choice, not a technicality.

So the answer to step 5: a coefficient on `Δ log PWMean_NTL` identifies changes in illumination at the
base-year population's locations, holding those locations fixed. If your mechanism runs through people
moving toward light, this variable cannot see it, and a null result is uninformative rather than
evidence of absence. Since v3.0 the panel also carries `PWMeanTV_NTL`, the same mean with each year's
own weight for 2015–2024: the gap between the two is the part of the change that comes from people
moving rather than lights changing (AUDIT §6.5 measured it at −2.9 % to +0.25 %, 5th–95th percentile).

Two practical asides. The epoch is not innocent even for *levels*, because it changes which pixels carry
weight; choosing the epoch nearest your outcome variable is the usual defensible choice, and saying so in
a footnote (README §6.9) is the minimum. And R2025A only reaches back to **2015**: an earlier weight means
switching to `worldpop_gp` (2000–2020), which is a **different method** (E7) — two products for the
same year are not interchangeable, and must never be spliced into one series.

**Why it teaches:** index-number theory is familiar territory for this audience, and recognising
`PWMean_NTL` as a fixed-weight index immediately imports everything they already know about what such an
index can and cannot identify.

---

## E11 — *(advanced)* Break the support gate on purpose

**Time** 40 min · **Type** code · **Costs** three Runs with `RUN_PREVIEWS = true`, no task ·
**Touches** `TRY IT #8`
**Prerequisite:** E4, E8, README §5.6 and §7.3.

**Do this:**

1. Set `RUN_PREVIEWS = true` and `CLASS_MODE = true`. Run. Find the **Support gate** print and record
   its value.
2. Read the gate's definition in the script (section 8️⃣) and write down, in your own words, what it is
   asserting — and why the comment says the older, count-based version of this gate would be true "by
   construction" here.
3. Break it the subtle way: apply `TRY IT #8` (`scale: 500` in `regionTableOn` only). The per-year
   reductions stay pinned. Run. What does the gate read?
4. Break it the blunt way: revert step 3, and in `regionTableOn` change `popTableImage(popImg)` to
   `popTableImage(popImg.multiply(1.01))` — a weight raster that is 1 % off, as a badly built asset might
   be. Run.
5. Restore everything, and explain what `PWMean_NTL` would have been in each broken Run.

**Expected output:** step 1 — **2.6e-16** (measured on v3.0): float noise. Steps 3 and 4 are ⚠️
predicted, not measured. Step 3 — the gate should fire far above 1: Tito Yupanqui alone gives
|7,396.0 − 362.3| / 362.3 ≈ 19 from E4's measured numbers. Step 4 — about **0.0099** (= 0.01 / 1.01) on
every unit.

**Answer.** `PWMean_NTL` divides a per-year numerator built from the weight raster (each 93 m cell's
population × the radiance of the light pixel holding it) by a `Population` that was computed **once** and
carried through from the region table. The gate
re-reduces the weight raster over every unit and compares its total with that `Population`. It asserts
the one assumption the weighted mean rests on: **numerator and denominator come off the same raster, on
the same grid.** (The Japan pipeline's original gate compared *counts* of populated pixels instead; here
the population raster is zero-filled — no data means no people — so every cell has a value, both counts
equal the cell count, and that comparison could never fail.)

Step 3 breaks it with no error anywhere: the region table was reduced on a 500 m lattice, which samples
the 93 m count raster instead of summing it, while the per-year numerators stay on WorldPop's own grid —
so each unit's weighted mean is a full numerator over a denominator that lost most of its people, and
`PWMean_NTL` comes out twenty to thirty times too high (about 28-fold in the cities, measured in TRY IT #8). Only the population prints and this gate would
have said so. (On the v2.x light-grid weight the same edit was subtler: a sixth on Nazacara de Pacajes,
with a normal-looking national picture.) Step 4 is what adopting a mis-built optimisation asset looks like: every `PWMean_NTL` 1 % low,
uniformly — a level shift a regression with fixed effects would absorb, and a cross-sectional comparison
with another dataset would not.

Notice what the gate cannot see: a masking failure in the *numerator* (for instance, dropping the
`unmask(0, false)` on radiance) leaves the weight raster and `Population` untouched, so this gate stays
at zero. Over Bolivia at annual grain that failure would also be invisible for a second reason — nothing
is masked (E9). **A defence that only works because of a property of the current data is not a defence;
it is a coincidence.** That is why the script writes `unmask(0, false)` explicitly instead of relying on
today's data to make the default harmless.

**Why it teaches:** it distinguishes a bug that a test catches from a bug that a test *happens* not to
catch on today's data, which is the distinction between a pipeline that is correct and one that is
merely not yet wrong.

---

## Where to go next

- The upstream of this folder is the **Japan annual teaching pipeline**,
  `../ntl-popweighted-japan-adm1/`, itself a fork of the live-verified monthly pipeline
  `../ntl-popweighted-japan-adm1-monthly/` — the same machinery over GAUL boundaries, with the seasonal
  masking that E8 and E9 point at. README §0 lists every deliberate difference between them and this
  folder.
- The pinned reduction grid and the zero-filled population weight come from the **world** pipeline,
  `../ntl-popweighted-world-adm1/` (every first-level unit on Earth, GHS-POP, chunked by *region* rather
  than by time), whose README records the measurements that forced both changes.
- The boundary layer's own checks — the water bodies, the sliver fixes, the INE codes, and an area-weighted
  crosswalk to the older 339-unit layer — are in `data-quarcs/bolivia343/QA_REPORT.md` in the companion
  data repository.
- For a click-a-pixel view of the same two indicators (in Southeast Asia and Japan), see
  `../../apps/ntl_neighborhood_indicators_asean_japan_monthly/`.
