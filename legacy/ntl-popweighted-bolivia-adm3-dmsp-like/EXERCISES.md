2026-12-03

# Lab sheet — zonal statistics with DMSP-like nighttime lights (Bolivia's 343 municipalities)

**Repository:** `gee`
**Script:** `ntl-popweighted-bolivia-adm3-dmsp-like.js` (paste into the
[Earth Engine Code Editor](https://code.earthengine.google.com))
**Prerequisites:** none beyond some scripting in *any* language (R, Python, Stata). First remote-sensing
course: read `PRIMER.md`, then do **E0** below, then README §2.0–§2.6 before E1. The **advanced** exercises
assume more: README §5 before E8, §6 before E10. Both are marked `(advanced — econometrics)` and skippable
in a first course.
**Audience:** students meeting remote sensing for the first time (core track), through applied researchers
(advanced track).

**Core track for a first remote-sensing course:** E0 → E1 → E2 → E3 → E5 → E9 → E12, about one three-hour
lab session including the reading. E4, E6 and E7 make a second session. E8, E10 and E11 are the advanced
layer.

---

> **Read this first.**
>
> **Set `CLASS_MODE = true` before you touch anything else, and leave it on for every exercise here.** E5
> is the one scripted exception, and it swaps in a second safety switch as it turns this one off.
> `CLASS_MODE`:
> - narrows the panel to the last twelve years (2013–2024) and the eight most populous municipalities;
> - prints the table and a chart;
> - makes the `Export` calls **unreachable**;
> - adds a `_classdemo` suffix to every output name.
>
> Nothing you do in this lab can queue a task, spend the project's compute quota, or overwrite a delivered
> file.
>
> **Access.** Three inputs must be readable from your account:
> - the **lights** asset `projects/ee-carlosmendez777/assets/dmsp_like_econ`, shared **"Anyone can read"**
>   (verified 2026-08-08), so a fresh account can read it;
> - the **population** raster, from the public Earth Engine catalog, always readable;
> - the **boundary** asset `projects/ee-carlosmendez777/assets/bolivia/bolivia343`. ⚠️ **Its sharing
>   setting has not been checked.** Instructors: before the lab, either set it to "Anyone can read" (Assets
>   tab → the asset → Share), or hand students `bolivia343_clean_shp.zip` (in the author's `data-quarcs`
>   repository, folder `bolivia343/`), have them upload it (Assets → NEW → Shape files), and point
>   `BOUNDARY_ASSET` at their own copy. Every number in this sheet assumes the uploaded layer is that file;
>   the schema prints in E1 tell you whether it is.
>
> **If the lights asset ever fails to read,** the only **public** lights preset in this script's menu is
> `LIGHTS_SOURCE = 'dmsp_ols_annual'`: NOAA's raw DMSP, in the same DN units but without the source's
> corrections, and with duplicate satellite-years. E6 is the required reading, and a satellite filter is
> mandatory before trusting a panel built on it. `Population` and the unit counts are unchanged under any
> lights preset.
>
> **Never start a task in the Tasks tab.** Export tasks write to the script owner's Google Drive and spend a
> shared quota that other work depends on. If the Tasks tab is empty, you have configured the script
> correctly.
>
> **Read the Console top to bottom before you read any number.** `print()` is asynchronous, so output
> arrives out of order; wait until it settles. The RESOLVED CONFIG line at the top tells you exactly which
> configuration produced everything below it. Check it after every edit.
>
> Answers are inline, immediately under each exercise: read the question, do the work, then read the
> answer.
>
> **How the expected outputs were obtained.** This folder was Run live on 2026-12-03: the defaults, a
> full-span no-queue verification Run, and nine `TRY IT` variants. No Run queued a task. Expected outputs
> are therefore **measured** unless marked ⚠️. A ⚠️ flags a figure that is:
> - *derived* (arithmetic on measured values, or a deterministic consequence of the code);
> - *read from the delivered files* rather than from a Console;
> - *measured on the parent folder* (`../ntl-popweighted-bolivia-adm3-viirs-like/`), whose code path is
>   identical for that step;
> - or *unmeasured*: then the sheet says **record what you see**.
>
> If your Console disagrees with this sheet, the sheet is what is wrong; record what you saw.

| # | Title | Time | Type |
|---|---|---|---|
| E0 | Before the lab: an account, and a tour of the Code Editor | 20 min, once | setup |
| E1 | Run it, and read the Console like a table of results | 30 min incl. reading | orientation |
| E2 | Reproduce `Mean_NTL` by hand, then explain two area numbers | 25 min | verification |
| E3 | Move the pipeline to another department | 20 min | mechanical |
| E4 | Small units: what a 13 km² municipality can and cannot tell you | 30 min | mechanical + interpretive |
| E5 | Prove that `filterDate`'s end is exclusive | 10 min | mechanical |
| E6 | Swap the harmonized series for raw DMSP, and see what the corrections did | 30 min | interpretive |
| E7 | Swap the population weight: constrained vs unconstrained | 25 min | mechanical + interpretive |
| E8 | *(advanced — econometrics)* PW-mean vs Mean-lit: which force wins, and where? | 30 min | interpretive |
| E9 | A blank `Mean_NTL` and a zero `Sum_NTL`: what did you just learn? | 25 min | interpretive |
| E10 | *(advanced — econometrics)* The fixed-weight index: what can `ΔPWMean` not tell you? | 30 min | interpretive |
| E11 | *(advanced)* Break the support gate on purpose | 40 min | code |
| E12 | The switch: watch the lit area jump while the light above 63 doubles | 25 min | mechanical + interpretive |

---

## E0 — Before the lab: an account, and a tour of the Code Editor

**Time** ~20 min, once · **Type** setup · **Costs** nothing

**Do this:**

1. **Register a free Earth Engine account.** Go to
   [code.earthengine.google.com/register](https://code.earthengine.google.com/register) with a Google
   account, choose **noncommercial** use, and create a Cloud project when the wizard asks. Accept the name it
   proposes: the project is just Earth Engine's accounting unit, and the noncommercial tier is free.
2. **Open [code.earthengine.google.com](https://code.earthengine.google.com)** and find the four panes:
   - the **script editor** (centre);
   - the **map** (bottom);
   - the left panel (**Scripts / Docs / Assets**);
   - the right panel, whose three tabs this lab uses constantly. The **Console** is where `print()` output
     lands. The **Inspector** turns a map click into pixel values. The **Tasks** tab is where export jobs
     would appear, and in this lab it **must stay empty**.
3. **Prove the pipe works.** Type `print('hello, Earth Engine');` in the editor and press **Run**. The string
   appears in the Console.
4. **Prove you can read the boundaries.** Replace the hello-world with
   `print(ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343').size());` and Run.
   You should see **343**. A red "not found or no access" error means the access note in **Read this
   first** applies to you: upload your own copy and use its path instead.
5. **Load the pipeline.** Paste the whole of `ntl-popweighted-bolivia-adm3-dmsp-like.js` over that line,
   and apply the **Read this first** settings (`CLASS_MODE = true`, and your own `BOUNDARY_ASSET` if step 4
   needed it). Do not Run yet: that is E1.

**Why it teaches:** nothing here is remote sensing, and that is the point. Separating the one-time
plumbing from the first real Run means E1's half hour is spent reading results, not fighting registration
or permissions.

---

## E1 — Run it, and read the Console like a table of results

**Time** 30 min incl. reading README §2 · **Type** orientation · **Costs** one Run, no task ·
**Touches** `TRY IT #6`
**Prerequisite:** E0, and README §2 (start at §2.0 if JavaScript is new to you).
**What you change:** `CLASS_MODE = true`. Nothing else.

**Do this:**

1. Paste the script, set `CLASS_MODE = true`, press **Run**. Wait for the Console to settle.
2. Find the **RESOLVED CONFIG** line. Write down:
   - the lights asset, its band and its units;
   - the population raster, with its year and country;
   - both lit definitions;
   - what it says about the **grid**, and about exports.
3. Find these and write down what each one *asserts*, rather than what it reports:
   - `Field guard`, `Key uniqueness` and `Departments in DEPTS that matched NOTHING`;
   - `Units with a NON-NULL Population`, `Period uniqueness` and `Chunk manifest`;
   - the two `DN checks` prints.
4. Read the second `DN checks` print, the maximum of each year. Which years exceed 63, the sensor's
   ceiling? What does PRIMER §2.5 say about values above 63?
5. Look at the **map**. Notice the holes in the outline layer over the Salar de Uyuni and Lake Poopó.
6. Add `print('LAST');` as the very last line of the file and Run again.

**Expected output:**
- **RESOLVED CONFIG** ⚠️ (derived from the code): `dmsp_like_econ`, band `b1`, units DN; population
  `WorldPop/GP/100m/R2025A/v1/pop`, year 2024, country `BOL`; lit `DN > 0` and strictly lit `DN > 9`; the
  grid pinned to the lights' own projection; no export task.
- **The guards:**
  - every field in the field guard reads **343**, and key uniqueness **343 = 343 = 343**;
  - matched-nothing reads `[]`;
  - **343** non-null populations, and a total population of **12,326,589**.
- **The DN checks:** band precision `["int"]`, and a lowest minimum of **0**.
- **The panel:**
  - **12** composites, `2013 → 2024`, and period uniqueness 12 = 12;
  - one chunk;
  - **96** panel rows (8 units × 12 years).
- **The chart** draws eight series: Santa Cruz de la Sierra, El Alto, Nuestra Señora de La Paz,
  Cochabamba, Potosí, Tarija, Sucre and Trinidad.
- **Step 4:** under `CLASS_MODE` the maxima cover 2013–2024, and every one exceeds 63. ⚠️ Read from the
  full-span Run: 517 (2013), then 321, 313, 345, 344, 345, 341, 327, 282, 316, 347 and 363 (2024).
- **Step 6:** `LAST` appears somewhere in the middle of the Console, not at the bottom.

**Answer.** The distinction in step 3 is the point of the exercise. Some prints **assert an invariant**:
- "units = distinct `geo_id`" *must* hold, or the join in README §7.5 is unsafe;
- "non-null Population = unit count" *must* hold, or the naming trap of README §4.4 has struck;
- "every field non-null on every unit" *must* hold, because a wrong **property** name in Earth Engine
  returns null, not an error;
- "band precision is integer" *must* hold, because "lit = DN > 0" is an exact rule only on whole numbers.

Others **report a fact**: the number of composites, the span, the yearly maxima. A hardcoded "expect 33"
would go quietly false the moment the window changed, so the script refuses to assert it. Earth Engine has
no test framework; this Console is the entire verification apparatus, and it works only if a human reads it
once and records it.

Step 4: raw DMSP cannot exceed 63. Values above it are the source's **top-coding fix**: saturated pixels
replaced by draws from a fitted distribution (PRIMER §2.5). The VIIRS-derived years exceed 63 too, because
the model was trained on the corrected 2013. The holes in step 5 are not a bug: the boundary layer gives
water and salt to no unit (PRIMER §7). `LAST` lands in the middle because `print()` **schedules** a request
and returns immediately. Console order is the order the *server* answered in, not the order you wrote.

**Why it teaches:** it makes the client/server split a lived experience rather than a paragraph. It also
establishes the habit that every later exercise depends on: read the provenance line, then the
assertions, then the numbers.

---

## E2 — Reproduce `Mean_NTL` by hand, then explain two area numbers

**Time** 25 min · **Type** verification · **Costs** one Run, no task
**Prerequisite:** E1.

**Do this:**

1. With `CLASS_MODE = true`, Run and expand the printed panel. Find **Santa Cruz de la Sierra, 2013**.
2. Compute `SumLit_NTL / N_LitW` by hand and compare it to `Mean_NTL`. Then compute `SumLit_NTL / N_Lit`:
   why is it smaller? And what is `Sum_NTL − SumLit_NTL`? Why?
3. Compute `N_LitW / N_ValidW`. What does it describe?
4. Now estimate the unit's area from its pixel count: `N_Valid × 0.8606` km². (A 30″ cell is 927.66 m ×
   927.66 m = 0.8606 km², *at the equator*.) Compare it with `Area_km2`. The gap is larger than you might
   expect: split it into two factors.
5. Compare `Area_km2` with `AreaEA_km2` for the same unit, then find the **Area check** print near the top
   of the Console. Why are two areas of the *same polygon* different, and why always in the same direction?

**Expected output** ⚠️ (inputs read from the delivered panel, which the class panel reproduces; the
arithmetic is yours):
- **The inputs:** `SumLit_NTL` 37,824.74, `N_LitW` 881.147, `N_Lit` 966, `Mean_NTL` 42.927, and
  `Sum_NTL` 37,824.74.
- **Step 2:** 37,824.74 / 881.147 = 42.927 agrees to floating-point precision, and 37,824.74 / 966 = 39.156
  is 8.8 % smaller. `Sum_NTL − SumLit_NTL` is **0**.
- **Step 3:** 881.147 / 1,595.038 ≈ 0.552.
- **Step 4:** 1,765 × 0.8606 ≈ 1,519 km², against `Area_km2` 1,303.98: about **16.5 % too much**.
- **Step 5:** `Area_km2` 1,303.98 vs `AreaEA_km2` 1,299.78 (+0.32 %). The Area check reads a minimum of
  **+0.0025** and a maximum of **+0.0041** over all 343 units (measured): every unit's geodesic area exceeds
  its equal-area one.

**Answer.** Step 2 is exact **by construction**. `Mean_NTL` is not an independent measurement but
`SumLit_NTL / N_LitW`, computed on the server, and `N_LitW` is exported so you can see the denominator
instead of trusting it.
- The sum weights each border pixel by the share of it inside the polygon, and so does `N_LitW`. `N_Lit`
  counts every touching pixel as a whole one, so dividing by it lowers the mean, here by 8.8 %.
- `Sum_NTL` and `SumLit_NTL` are equal because lit means DN > 0. *All* positive light is lit light, so
  nothing lies "below the threshold". (In a radiance panel with a positive threshold, the two would differ.)
- Step 3 is the share of *observed* land that is lit: just over half, because the municipality of Santa
  Cruz de la Sierra contains far more than its built-up city.

Step 4's ~16.5 % splits into two factors:
- **Latitude:** the grid is laid out in degrees, and a degree of longitude shrinks with cos(latitude). At
  Santa Cruz's ~17.8 °S that is a factor of 1/cos 17.8° ≈ 1.050 (⚠️ derived).
- **The border:** `N_Valid` is a `count`, and in this reducer a count is an **integer**: every pixel that
  touches the polygon counts as 1, even if only a sliver of it is inside. 1,765 × 0.8606 × cos 17.8° ≈
  1,446 km², still ≈ 1.11 × `Area_km2`: that is the border pixels.

The coverage-weighted count removes the second factor: `N_ValidW` × 0.8606 × cos 17.8° = 1,595.04 × 0.8194 ≈
1,307 km², within 0.3 % of `Area_km2`. On this coarse 30″ grid the border factor is already 11 % for a
1,300 km² unit; it grows as units shrink, and E4 takes it further.

Step 5 is a different and subtler lesson. `Area_km2` is computed by Earth Engine from the geometry it
reduces over; `AreaEA_km2` was computed by the boundary's producers in an equal-area projection on the WGS84
**ellipsoid**. The gap is always positive and largest nearest the equator. That is the signature of Earth
Engine integrating area on a **sphere** of Earth's mean radius. Neither number is wrong; they are two
conventions. For densities, prefer the ellipsoidal `AreaEA_km2` (README §6.7). A **negative** gap, or one
far outside that band, would mean the uploaded geometry is not the QA'd file, which is why the print asserts
a band rather than equality.

**Why it teaches:** it turns "a pixel has no size until you name one" into a number you computed yourself.
It separates the two reasons pixel counts are not areas, and it shows that even "the area of a polygon"
depends on a convention someone chose.

---

## E3 — Move the pipeline to another department

**Time** 20 min · **Type** mechanical · **Costs** three Runs, no task · **Touches** `TRY IT #1`
**Prerequisite:** E1.

**Do this:**

1. Set `DEPTS = ['La Paz']`. Run. Record the unit count, the total population, and the `slug` in RESOLVED
   CONFIG.
2. Set `DEPTS = ['Potosi']` — no accent. Run. Read the unit count, the `Departments matched` print and the
   `matched NOTHING` print. Do **not** read anything else yet.
3. Fix it to `['Potosí']` and Run. Record the unit count and the population, and read the slug again.
4. Restore `DEPTS = []`.

**Expected output:**
- **Step 1:** **87** units, population **3,199,644** (⚠️ read from the delivered panel), slug
  `bolivia343_lapaz_dmsplike_annual` (⚠️ derived from the code).
- **Step 2** (⚠️ measured on the parent folder, whose filter code is identical): **0** units and **no
  error**.
  - The departments histogram is empty.
  - The schema print, which reads the first feature, turns red: there is no first feature.
  - `Departments in DEPTS that matched NOTHING` prints **`["Potosi"]`**.
- **Step 3:** **42** units (the full-layer histogram in E1 already told you so), and the slug becomes
  `bolivia343_potosi_dmsplike_annual` (⚠️ derived). The population is unmeasured: **record what you see**.

**Answer.** `ee.Filter.inList` on a value nothing matches is not an error. It is an empty collection, and an
empty collection propagates quietly all the way to an empty CSV. In a language with exceptions you would
have got one; in a lazy, server-side query language you get silence. That is why the script prints the
departments it actually matched, and, since the silence is the danger, a second print that *names* every
requested department that matched nothing. A print that asserts beats a comment that warns.

Notice the asymmetry in step 3:
- the **filter** needs the exact spelling, accent included, because it compares strings;
- the **slug** transliterates the accent (`í → i`), because file names should not carry one.

And the file names changed by themselves. Every output name, task description and asset id is derived from
one slug built from the boundary vintage, the department list and the light source, so a subset Run can
never overwrite the full panel's file.

**Why it teaches:** the first and most common failure of a re-pointed pipeline is not a crash, it is a
silent empty selection. The defence is a print, not a try/catch.

---

## E4 — Small units: what a 13 km² municipality can and cannot tell you

**Time** 30 min · **Type** mechanical + interpretive · **Costs** three Runs, no task ·
**Touches** `TRY IT #8`, `TRY IT #9`
**Prerequisite:** E2.

**Do this:**

1. Run the defaults (with `CLASS_MODE = true`) and read the **Small-unit probe**: the three smallest units,
   with `AreaEA_km2`, `Population` and `PopPixels`.
2. Convert each area into light pixels' worth: divide by ≈ 0.823 km² (a 30″ cell near 16 °S). Then
   compare with `PopPixels`, the coverage-weighted count of *populated* 93 m cells.
3. Apply `TRY IT #8`: in `regionTableOn`, replace `crs: proj || ntlProj,` with `scale: 500,`. Run. Read the
   probe and the national total again. Then **revert it**.
4. Set `DEPTS = ['La Paz']`, `CLASS_UNITS = 0`, `START = '2024-01-01'`, `END = '2025-01-01'` (87 rows,
   under the 500-row print cap). Find Tito Yupanqui and Nuestra Señora de La Paz, and for each compute
   `N_Valid × 0.823 / Area_km2`. Then repeat with `N_ValidW` instead of `N_Valid`. Restore all four settings.

**Expected output:**
- **Step 1** (⚠️ read from the delivered population series, built by the same chain as the probe):
  - Tito Yupanqui: **12.897 km², 7,396.0 people, `PopPixels` 508.4**;
  - Nazacara de Pacajes: **18.433 km², 757.3, 219.0**;
  - Huatajata: **19.545 km², 2,847.5, 417.8**.
- **Step 2** (⚠️ derived): about 16, 22 and 24 light pixels' worth. Tito Yupanqui's 7,396 people live on
  508 populated 93 m cells, inside a unit only ~16 light pixels wide.
- **Step 3:** the population **collapses**: the national total falls from 12,326,589 to **598,394**
  (−95 %, measured). The probe's per-unit values: **record what you see**. ⚠️ The parent folder, with the
  same chain, measured 362.3 / 57.5 / 194.8.
- **Step 4** (⚠️ derived from the delivered panel's `N_Valid`, `N_ValidW` and areas):
  - Tito Yupanqui: 29 × 0.823 / 12.94 ≈ **1.84**;
  - Nuestra Señora de La Paz: 2,678 × 0.823 / 2,049.3 ≈ **1.08**;
  - the coverage-weighted `N_ValidW` brings both back to about **1.00**.

**Answer.** Three lessons, in increasing order of importance.

**Pixel counts are not areas, and the error grows as units shrink.** A `count` counts a border pixel as a
whole pixel; a `sum` counts its inside share. On this coarse 30″ grid the effect is 8 % for La Paz's
2,049 km² and **85 %** for Tito Yupanqui's 13 km², where most pixels straddle the border. That is why
`Mean_NTL` divides by the coverage-weighted `N_LitW`, which weights border pixels the way the sum does
(README §5.1).

**The grid you reduce on is part of the answer.** `scale: 500` is not "about the same" as a raster's own
grid: Earth Engine builds a *different* lattice for the request, and the raster is read through it.
- The population is a 93 m **count** raster. Asked for 500 m cells, Earth Engine *samples* it: each 500 m
  cell takes one small cell's count instead of the sum of the ~29 it covers. So 95 % of the people vanish.
- `PWMean_NTL`, whose numerator stays pinned, jumps about 28-fold (La Paz 2013: 138.9 → 3,890, measured in
  `TRY IT #8`).

The fix is that every reduction passes a raster's own projection (`crs: ntlProj`, `crs: popProj`) instead
of a round number of metres.

**And the most important point is the one the row count hides.** Going down to 343 municipalities does not
give you finer *measurement*. It gives you *the same 928 m measurement, cut into pieces*, some of them only
a dozen pixels. A small lakeside municipality can take much of its light from a brighter neighbour and much
of its population from a single village. If the answer you need is genuinely sub-municipal, you need a finer
sensor, not a finer polygon.

**Why it teaches:** it separates two things students routinely conflate: the resolution of the *units* and
the resolution of the *data*. And it attaches a measured, per-unit cost to an innocent-looking parameter.

---

## E5 — Prove that `filterDate`'s end is exclusive

**Time** 10 min · **Type** mechanical · **Costs** two Runs, no task · **Touches** `TRY IT #5`, `TRY IT #7`

**Do this:**

1. Set `START = '2013-01-01'` and `END = '2015-01-01'`. Run (still `CLASS_MODE = true`) and read the span
   print.
2. Now set `START = '2013-01-01'`, keep `END = '2025-01-01'`, and set `N_CHUNKS = 7`. (The delivery default
   is **1**: one task holds all 33 years, so give the manifest something to show.) **As a pair**, set
   `CLASS_MODE = false` with `VERIFY_ASSETS = true`. The second switch suppresses all queuing while the first
   is off, so the Tasks tab stays empty and the manifest shows all seven delivery chunks (under
   `CLASS_MODE` it would collapse to one). Run, and read:
   - the span print;
   - the chunk manifest;
   - the `EXPORTS SUPPRESSED` line.

   Then restore all five settings.

**Expected output:**
- **Step 1:** **2** composites, span `2013 → 2014`.
- **Step 2:**
  - the manifest reads **2 + 2 + 2 + 2 + 2 + 1 + 1** (`2013→2014`, `2015→2016`, `2017→2018`, `2019→2020`,
    `2021→2022`, `2023`, `2024`);
  - the chunk-invariants print shows **12 = 12 = 12**;
  - the Console says `EXPORTS SUPPRESSED`;
  - the Tasks tab gains nothing.

**Answer.** The window is half-open: `END` is **exclusive**, so `'2015-01-01'` includes 2014 and stops. This
script's own default, `END = '2025-01-01'`, works the same way: it keeps 2024 and drops the asset's 2025. An
off-by-one period at the end of a window is the commonest silent error in this workflow, because it never
announces itself: you simply get one period fewer or more than you meant, and the regression still runs.

The manifest is worth a second look. Twelve years in seven blocks gives 2,2,2,2,2,1,1, not 2,2,2,2,2,2,0:
the split spreads the remainder one period at a time instead of front-loading it. The obvious formula,
`ceil(12 / 7) = 2` years per block, would have left the last block **empty**. An empty block does not merely
waste a task: it makes `first()` null and replaces the *entire* manifest with a red error, while the export
tasks have already been queued.

**Note that step 2 had `CLASS_MODE` off, and that it was still incapable of queuing a task,** because
`VERIFY_ASSETS = true` suppresses delivery by an independent switch (README §7.4). That pairing is the
pattern to copy whenever you want to see the full delivery manifest without creating anything. Restore
`CLASS_MODE = true` and `VERIFY_ASSETS = false` before moving on.

**Why it teaches:** half-open intervals and off-by-one partitions are exactly the class of bug that survives
review, because both produce output that looks correct.

---

## E6 — Swap the harmonized series for raw DMSP, and see what the corrections did

**Time** 30 min · **Type** interpretive · **Costs** one Run, no task · **Touches** `TRY IT #2`
**Prerequisite:** E1 and PRIMER §2. Read README §6.5 afterwards, not before.

**Do this:**

1. Set `LIGHTS_SOURCE = 'dmsp_ols_annual'`. This is NOAA's raw DMSP, a public-catalog asset that needs no
   project access. Run.
2. Read the RESOLVED CONFIG line. Several fields changed that you did not type. Name them.
3. Read the second **DN checks** print: the maximum of each image. Compare it with E1's.
4. Read the **period uniqueness** print carefully. Does it pass?
5. Read the native-scale print and compare it with E1's.
6. Compare La Paz's 2013 `PWMean_NTL` in the chart with E1's.

**Expected output:**
- **Step 2** ⚠️ (derived from the registry): the band becomes `stable_lights`, the units `DN 0-63`, and the
  slug token `dmspols`.
- **Step 3:** **every** maximum is **exactly 63** (measured), against E1's 282–517.
- **Step 4:** under `CLASS_MODE` the last 12 *images* span only the 9 years `2005 → 2013`: F15 2005–08, F16
  2006–09 and F18 2010–13. So the period-uniqueness print **fails**: **12 vs 9**.
- **Step 5:** the claimed/native ratio is 1.078, as in E1: the same 30″ grid.
- **Step 6:** La Paz 2013 `PWMean_NTL` is **60.1**, against **138.9** on the harmonized series.
- **Also:** the print checking the time-varying weight in 2024 turns red, because raw DMSP has no 2024
  image. `Population` is unchanged: the weight does not depend on the lights (⚠️ by the code path; record
  it).

**Answer.** Four things are on display at once, and only one of them is loud.

**The ceiling.** Raw DMSP stops at 63. La Paz's centre, Santa Cruz's and El Alto's all read the same
saturated 63, so the instrument cannot tell the biggest cities from a bright small town. The harmonized
series replaced every pixel at 55 and above with a draw from a fitted distribution, in the order of a
radiance-calibrated reference. That is why its maxima reach the hundreds, and why La Paz's weighted mean is
more than twice as high. That doubling is not an observation about La Paz. It is the correction, and it is a
model.

**The duplicate periods.** Raw DMSP carries two satellites in many years, so two images share a year.
Chunk membership is matched by timestamp **value**, so both images would be reduced, and the same unit-year
rows would appear twice. Nothing about the manifest reveals this unless you add the numbers up. The
uniqueness print exists for exactly this, and this preset is the reason it exists. **Fix it by filtering to
one satellite before exporting anything.** The harmonized series is one image per year (33 = 33 in E1's
full-span form), because its authors inter-calibrated the satellites into one record.

**The grid did not change**, and neither did the people. Both series sit on the same 30″ grid, and the
population is summed on WorldPop's own grid, so swapping the lights changes the light each person sees but
not the people.

**The units are "the same" and still not comparable.** Both are DN, but one is a raw instrument reading and
the other is de-bloomed, inter-calibrated and top-code-corrected. `Sum_NTL` from the two runs are different
variables. Nothing in the CSV says so. Never put the two in one regression, and never put either beside a
radiance series.

**Why it teaches:** a source swap is a one-word edit that changes the meaning of several columns and the
correctness of the partition, and only one of those announces itself. This is the exercise that earns the
registry's `note` fields.

---

## E7 — Swap the population weight: constrained vs unconstrained

**Time** 25 min · **Type** mechanical + interpretive · **Costs** three Runs, no task ·
**Touches** `TRY IT #3`, `TRY IT #4`
**Prerequisite:** E1; PRIMER §7 (what "constrained" means).

**Do this:**

1. Restore the default lights preset. Set `POP_SOURCE = 'worldpop_gp'` (the older, *unconstrained*
   WorldPop, defaulting to 2020) **and** `POP_SERIES_YEARS = [2020]`. GP ends in 2020, and the series guard
   stops any year a preset lacks. Run.
2. Record the total population, and compare it to E1's.
3. Record `PWMean_NTL` for 2013 for the printed municipalities, and compare them to E1's. Which units are in
   the chart now?
4. Restore `POP_SOURCE = 'worldpop_r2025a'` and `POP_SERIES_YEARS`, and instead set `POP_EPOCH = 2015`.
   Run. Record the total, and read the slug in RESOLVED CONFIG.
5. In the registry, change `worldpop_gp`'s `band` to `'population_count'`, select that preset, and Run.
   What kind of failure is this? Undo it, and restore `POP_EPOCH = null`.

**Expected output:**
- **Step 2:** **11,851,436.7**, against 12,326,588.9: **−3.9 %**.
- **Step 3** (measured 2026-12-03): 2013 `PWMean_NTL`, default → unconstrained:

| municipality | R2025A 2024 (default) | WorldPop GP 2020 |
|---|---|---|
| Nuestra Señora de La Paz | 138.936 | **74.658** |
| Santa Cruz de la Sierra | 89.609 | 67.392 |
| El Alto | 146.568 | 116.929 |
| Cochabamba | 145.573 | 115.450 |
| Sucre | 38.682 | 19.639 |
| Tarija | 33.749 | 21.997 |

  The eight most populous change: **Oruro** (52.592) and **Sacaba** (34.964) enter, and Potosí and Trinidad
  drop out.
- **Step 4:** **10,929,902.1** (−11.3 %; ⚠️ read from the delivered 2015 series, built by the same chain).
  The slug is still `bolivia343_dmsplike_annual` (⚠️ derived).
- **Step 5:** ⚠️ not Run in this folder (the behaviour is measured elsewhere in this repo): a **red error**,
  not a null column.

**Answer.** Step 3 is the substantive result, and it is the opposite of what you might expect from a "which
population product" choice: the total barely moved, but **the weighted mean nearly halved in La Paz**.
- `PWMean_NTL` is a ratio whose numerator and denominator use the same weights, so a change in the
  weights' *level* cancels. A change in their *location* does not.
- The constrained raster puts people only on cells with detected buildings, which are overwhelmingly the lit
  ones, so the average resident sits in the light.
- The unconstrained raster spreads the same people over every cell of the municipality, including dark
  hillside, puna and valley floor, so a large share of them now sits on zero.
- Municipalities with a compact city in a large territory (La Paz, Sucre, Tarija) move most.
- The set of "most populous" units changed too: the two rasters disagree about *where* people are at the
  municipal scale, not only about how many.

**If you use `PWMean_NTL` as a regressor, the choice of population product is not innocuous here.** Say
which you used, and why (README §6.2, §6.9).

Two caveats keep this honest:
- the swap changed **year and method at once** (2024 → 2020, constrained → unconstrained), so it is not a
  clean experiment (README §6.2 separates them);
- `Population` totals are modelled: R2025A is adjusted to international population totals, which is why
  its 12.33 million exceeds the 2024 census count.

**Step 4:** the year changes Population by 11 %, and **nothing in the panel's file name says so**. Only the
two optional asset ids carry the weight's year. If you ever export under a non-default weight, set
`NAME_OVERRIDE` first, or two different datasets will share one file name.

**Step 5:** `.select()` on a name the image does not have is a **hard error**, not a silent null. It is a
mercy, but a treacherous one, because the error fires *before any print runs*. That is why both band-name
prints read the **unselected** image.

**Why it teaches:** it separates "which number moved" from "which number matters", shows that a weight's
*geography* matters more than its total, and demonstrates the difference between a failure that shouts and
one that whispers.

---

## E8 — *(advanced — econometrics)* PW-mean vs Mean-lit: which force wins, and where?

**Time** 30 min · **Type** interpretive · **Costs** one Run, no task
**Prerequisite:** E1, E7, README §5.2, and a course in regression (the answer leans on weighted means and
covariance).

**Do this:**

1. Restore the defaults. Set `CLASS_UNITS = 0`, `START = '2013-01-01'`, `END = '2014-01-01'` (343 rows: one
   year fits under the 500-row print cap). Run.
2. Compute `PWMean_NTL / Mean_NTL` for every unit with a non-blank `Mean_NTL`. Sort it. Write down the three
   highest and three lowest, with each unit's `Population / AreaEA_km2`.
3. **Before reading the answer,** write one sentence predicting which kinds of municipality sit at each end
   of that ranking, and how many sit below 1.
4. Using E7's numbers, compute the same ratio for La Paz under the unconstrained weight.

**Expected output** ⚠️ (read from the delivered panel, which the class panel reproduces; ratios derived):
- **The large cities:** La Paz 138.936 / 53.227 ≈ **2.61**, Santa Cruz de la Sierra 89.609 / 42.927 ≈
  **2.09**, El Alto 146.568 / 82.506 ≈ **1.78**.
- **The count:** of the **205** units with a lit pixel in 2013, **145** have a ratio **below 1**.
- **The highest:** Bermejo 3.89, Potosí 3.09 and Warnes 3.00 (about 102, 323 and 95 people per km²).
- **The lowest:** Huacaya and Llica have a ratio of exactly **0** (about 1.6 and 1.4 people per km²), and El
  Choro 0.0001.
- **Step 4:** 74.658 / 53.227 ≈ **1.40**, if `Mean_NTL` does not move under the other weight. It barely
  should: only the 93 m sub-grid of the light sums is shared with the population raster. **Record what you
  see.**

**Answer.** The two means are not two estimates of one quantity. From README §5.2, with *s* = the share of
the unit's population living on a **lit** pixel and *M_pw* = the population-weighted mean DN **among lit
pixels**:

$$\frac{\text{PWMean\_NTL}}{\text{Mean\_NTL}} = s \times \frac{M_{pw}}{\text{Mean\_NTL}}$$

Two forces pull against each other:
- the first factor, *s* ≤ 1, is **people in the dark**: every populated pixel that is unlit adds population
  to the denominator and nothing to the numerator;
- the second, *M_pw*/`Mean_NTL` ≥ 1, is **clustering**: within the lit pixels, people concentrate on the
  bright ones.

**In the cities clustering wins**: people sit on the bright core, while `Mean_NTL` averages every lit pixel
in the territory, including dim roads and hamlets. That gives ratios of 1.8 to 2.6, and 3 to 4 in compact
towns such as Bermejo and Potosí.

**In this series, the dark-population term wins in most places.** DMSP sees only the brighter lights, so in
a rural municipality most residents live on pixels the instrument reads as 0, and *s* is small.
- 145 of 205 lit units sit below 1.
- At the extreme, Huacaya and Llica have lit pixels, but no resident on them under the weight: *s* = 0, and so is `PWMean_NTL`. Their `Mean_NTL` describes light nobody lives in.

Step 4 isolates the first force: the unconstrained weight puts people on dark cells, *s* falls, and the
ratio drops toward half. **The rule:** never read `Mean_NTL` as the brightness people experience. That is
what `PWMean_NTL` is for, and the gap between them is information about settlement, not noise.

**Why it teaches:** it shows that two averages of the same raster can differ for reasons living entirely in
their denominators, and that the instrument's sensitivity is part of the estimator, not a neutral input.

---

## E9 — A blank `Mean_NTL` and a zero `Sum_NTL`: what did you just learn?

**Time** 25 min · **Type** interpretive · **Costs** two Runs, no task · **Touches** `TRY IT #10`,
`TRY IT #11`
**Prerequisite:** E1. Set `START = '2024-01-01'`, `END = '2025-01-01'`, `CLASS_MODE = true`,
`CLASS_UNITS = 0` (343 rows).

**Do this:**

1. Run. In the printed panel, hunt for rows where `Mean_NTL` is blank. For a few of them, read `N_Lit`,
   `N_Valid`, `Sum_NTL`, `N_LitW`, `PWMean_NTL`, `PWObsShare`, `Population` and `dept`.
2. Check every row you found, and a few ordinary ones, against the licensing table below: no row may violate
   it, blank or not.
3. Apply `TRY IT #10`: both edits, `raw.gt(LIT_THRESHOLD)` → `raw.gte(0)` and `rv.gt(LIT_THRESHOLD)` →
   `rv.gte(0)`. Run with the default `CLASS_UNITS = 8`, `START = '2013-01-01'`, `END = '2015-01-01'`, and
   `CLASS_CHART_Y = 'Mean_NTL'`. What happened to `Mean_NTL`? Revert everything.
4. Write down, in one sentence each, **four** distinct real-world situations that could produce a row with
   `N_Lit = 0`, and say which of them can explain *these* rows.

**Expected output:**
- **Step 1** (⚠️ read from the delivered panel, which the class panel reproduces): **56** blanks.
  - **55** are observed and dark: `N_Lit = 0`, `N_Valid > 0`, `Sum_NTL = 0`, `PWMean_NTL = 0`,
    `PWObsShare = 1`. They spread over all nine departments (22 in La Paz) and together hold 349,285
    residents under the weight. For example:

| unit | dept | `N_Valid` | `Population` |
|---|---|---|---|
| Entre Ríos | Cochabamba | 2,912 | 36,095 |
| Puerto Siles | Beni | 2,706 | 2,070 |
| Ingavi | Pando | 6,705 | 1,257 |
| Santos Mercado | Pando | 8,065 | 1,431 |

  - **One**, Ichoca (La Paz), has `N_Lit = 0` but `Sum_NTL` = `N_LitW` = 0.0027: a lit sliver on the 93 m
    sub-grid that no whole lit pixel touches.
- **Step 3** (measured): `Mean_NTL` collapses. La Paz 2013 goes **53.2 → 7.8**, and Santa Cruz de la Sierra
  **42.9 → 23.7**.

**Answer.** No row can violate the table, because these are not independent facts. `Mean_NTL` is written as
blank **exactly when** `N_Lit = 0`, that is, when no whole pixel has DN > 0 (README §5.5):

| `N_Valid` | `N_Lit` | `Sum_NTL` | means | unit-years in the panel |
|---|---|---|---|---|
| 0 | 0 | *(blank)* | nothing was observed | 0 |
| > 0 | 0 | `0` | observed, and dark | 4,876 |
| > 0 | 0 | > 0 | observed; a sub-grid sliver of light, no whole lit pixel | 15 |
| > 0 | > 0 | > 0 | observed, and lit | 6,428 |

The 55 rows are the **observed-and-dark** case, and every column says so:
- `Sum_NTL = 0`, not blank, because thousands of pixels were looked at;
- `PWObsShare = 1`, because all of the population was observed;
- `PWMean_NTL = 0` is an **honest zero**: the average resident was observed, and saw no light the
  instrument could register;
- `Mean_NTL` is blank because the mean of *lit* pixels over *no* lit pixels is undefined, not zero.

Step 3 is why `Mean_NTL`'s blank is right. Without the lit mask, its denominator becomes every observed
pixel, so it measures the *land*, not the lit land, and in La Paz it falls by a factor of seven.

The four situations behind `N_Lit = 0`:
1. **The unit really was dark.** A few thousand people spread over thousands of km², with lighting below
   what the composite registers. This is the one that applies here.
2. **The instrument could not see it.** DMSP, and a model that imitates DMSP, miss lights that a more
   sensitive sensor would see. Entre Ríos, with 36,095 residents under the weight, is dark in all 33 years
   of this series. "Dark" here means "below this instrument's floor", not "no lights". **This also
   applies.**
3. **The unit was masked.** Cloud or stray light removed every pixel from the composite. Then
   `N_Valid = 0` and `Sum_NTL` is blank. Not the case here: no unit-year in the panel is unobserved.
4. **A geometry or grid pathology:** a unit so small that no pixel touches it. Not a risk here: even Tito
   Yupanqui touches 29 pixels (E4).

`TRY IT #11` (drop `.max(0)`) belongs here too: the DN checks measured no negative pixel in any year, so the
clamp is idle. A zero is "below the product's floor", not a negative reading clipped.

**The rule this exercise installs:** a blank in this panel means *"no lit pixel entered the sample"*, and
nothing more; a zero means *"observed, and below the floor"*. Filling a blank with a zero asserts darkness,
which is one of several possibilities. If you must impute, impute explicitly and report how many rows you
touched.

**Why it teaches:** it is the cheapest possible demonstration that missing data in remote sensing is a
*measurement* category, not a data-cleaning nuisance. And it forces the distinction between "dark",
"unseen" and "unobserved" before it costs someone a coefficient.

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
4. Now consider **1992**. The default weight places people where they lived in **2024**: El Alto at its
   present size, the Santa Cruz plains settled. What does `PWMean_NTL` for 1992 describe?
5. Write down what a coefficient on `Δ log PWMean_NTL` in a two-way fixed-effects panel is actually
   identifying.

**Expected output:**
- **The national totals** (⚠️ read from the delivered series): **12,326,589** (2024) and **10,929,902**
  (2015), −11.3 %.
- **The per-unit pattern** is unmeasured. Expect the Santa Cruz metropolitan municipalities and El Alto to
  gain fastest, and many rural Altiplano municipalities to lose share; **record what you see**.

**Answer.** Under a **fixed** weight, step 3's municipality shows **no change at all** in `PWMean_NTL`: the
weights describe one settlement pattern for all 33 years, so people cannot move. Under a weight that
tracked the population, it would change, because the average resident would now be somewhere else.

`PWMean_NTL` is therefore a **Laspeyres-type fixed-weight index**: it measures how bright the night is at the
locations where the base-year population lived. Its variation over time comes *entirely* from light changing
at fixed locations.
- That is a feature, not a bug: it is what makes the denominator exogenous to the outcome, unlike
  `Mean_NTL`'s (README §5.4).
- But it means the index is structurally blind to exactly one thing: **residential relocation.**

Step 4 makes this vivid: with a 2024 base, the 1992 value weights neighbourhoods by people who would arrive
there over the next three decades. In a country whose urban geography moved as much as Bolivia's did, that
is a substantive choice, not a technicality.

So the answer to step 5: a coefficient on `Δ log PWMean_NTL` identifies changes in illumination at the
base-year population's locations, holding those locations fixed. If your mechanism runs through people
moving toward light, this variable cannot see it, and a null result is uninformative rather than evidence of
absence.

The panel also carries `PWMeanTV_NTL`, the same mean with each year's own weight for 2015–2024. The gap
between the two is the part of the change that comes from people moving rather than lights changing. Over
2015–2023 its median is −0.23 %, and its 5th–95th percentiles are −1.7 % and +0.4 % (⚠️ read from the
delivered panel).

Two practical asides:
- **The epoch is not innocent even for *levels*,** because it changes which pixels carry weight. Choosing
  the epoch nearest your outcome variable is the usual defensible choice, and saying so in a footnote
  (README §6.9) is the minimum.
- **R2025A only reaches back to 2015.** An earlier weight means switching to `worldpop_gp` (2000–2020),
  which is a **different method** (E7). Two products for the same year are not interchangeable, and must
  never be spliced into one series.

**Why it teaches:** index-number theory is familiar territory for this audience. Recognising `PWMean_NTL` as
a fixed-weight index immediately imports everything they already know about what such an index can and
cannot identify.

---

## E11 — *(advanced)* Break the support gate on purpose

**Time** 40 min · **Type** code · **Costs** three Runs with `RUN_PREVIEWS = true`, no task ·
**Touches** `TRY IT #8`
**Prerequisite:** E4, E8, README §5.6 and §7.3.

**Do this:**

1. Set `RUN_PREVIEWS = true` and `CLASS_MODE = true`. Run. Find the **Support gate** print and record its
   value.
2. Read the gate's definition in the script (section 8️⃣) and write down, in your own words, what it is
   asserting. Why does the comment say the older, count-based version of this gate would be true "by
   construction" here?
3. Break it the subtle way: apply `TRY IT #8` (`scale: 500` in `regionTableOn` only). The per-year
   reductions stay pinned. Run. What does the gate read?
4. Break it the blunt way: revert step 3, and in `regionTableOn` change `popTableImage(popImg)` to
   `popTableImage(popImg.multiply(1.01))`, a weight raster that is 1 % off, as a badly built asset might be.
   Run.
5. Restore everything, and explain what `PWMean_NTL` would have been in each broken Run.

**Expected output:** `RUN_PREVIEWS` has not been Run on this fork, so every value here is ⚠️ predicted:
- **Step 1:** float noise (of the order of 1e-16). The population chain is the parent's, where it measured
  so. **Record what you see.**
- **Step 3:** the gate should fire far above 1, because the table's `Population` lost about 95 % of the
  people (E4).
- **Step 4:** about **0.0099** (= 0.01 / 1.01) on every unit.

**Answer.** `PWMean_NTL` divides a per-year numerator by a `Population` that was computed **once** and
carried through from the region table. The numerator is built from the weight raster: each 93 m cell's
population × the DN of the light pixel holding it.

The gate re-reduces the weight raster over every unit and compares its total with that `Population`. It
asserts the one assumption the weighted mean rests on: **numerator and denominator come off the same
raster, on the same grid.** (A gate that compared *counts* of populated cells could never fail here: the
population raster is zero-filled, so every cell has a value, and both counts equal the cell count.)

Step 3 breaks it with no error anywhere. The region table was reduced on a 500 m lattice, which samples the
93 m count raster instead of summing it, while the per-year numerators stay on WorldPop's own grid. So each
unit's weighted mean is a full numerator over a denominator that lost most of its people: `PWMean_NTL`
comes out twenty to thirty times too high (about 28-fold in the cities, measured in `TRY IT #8`). Only the
population prints and this gate would have said so.

Step 4 is what adopting a mis-built optimisation asset looks like: every `PWMean_NTL` 1 % low, uniformly. A
regression with fixed effects would absorb that level shift; a cross-sectional comparison with another
dataset would not.

Notice what the gate cannot see. Suppose the *numerator* failed to mask, for instance by dropping the
`unmask(0, false)` on the light. The weight raster and `Population` would be untouched, so this gate would
stay at zero. Over Bolivia at annual grain that failure would also be invisible for a second reason:
nothing is masked (E9). **A defence that only works because of a property of the current data is not a
defence; it is a coincidence.** That is why the script writes `unmask(0, false)` explicitly instead of
relying on today's data to make the default harmless.

**Why it teaches:** it distinguishes a bug that a test catches from a bug that a test *happens* not to catch
on today's data. That is the distinction between a pipeline that is correct and one that is merely not yet
wrong.

---

## E12 — The switch: watch the lit area jump while the light above 63 doubles

**Time** 25 min · **Type** mechanical + interpretive · **Costs** three Runs, no task ·
**Touches** `TRY IT #12`, `TRY IT #13`
**Prerequisite:** E1 and PRIMER §2.5–§2.6.

**Do this:**

1. With `CLASS_MODE = true`, set `CLASS_CHART_Y = 'N_LitW'` (`TRY IT #12`) and Run. Read the chart and the
   table for 2013 and 2014. Which units jump, and which barely move?
2. Set `CLASS_CHART_Y = 'Mean_NTL'` and Run. Read the same two years.
3. Set `CLASS_CHART_Y = 'N_Gt63'` (`TRY IT #13`) and Run. Read 2013, 2014 and 2024.
4. Restore `CLASS_CHART_Y = 'PWMean_NTL'`.
5. Write two sentences: what changed in 2014, and what did not?

**Expected output** (measured 2026-12-03):
- **Step 1, lit pixel-equivalents 2013 → 2014:**
  - Potosí 230 → **437** (+90 %), Sucre 211 → 326, Tarija 291 → 404, Trinidad 121 → 184;
  - El Alto 332 → 327 and Nuestra Señora de La Paz 363 → 367: almost no change.
- **Step 2, `Mean_NTL` 2013 → 2014:** Potosí **16.4 → 10.9**, Trinidad 15.5 → 9.1, La Paz 53.2 → 45.5, El
  Alto 82.5 → 79.3.
- **Step 3, whole pixels above DN 63 (2013 → 2014 → 2024):**
  - Santa Cruz de la Sierra **117 → 246 → 326**;
  - El Alto 134 → 169 → 235;
  - Nuestra Señora de La Paz 92 → 96 → 117;
  - Trinidad 0 in every year.

**Answer.** In 2014 the source stops reading DMSP and starts predicting DMSP-like values from VIIRS
(PRIMER §2.5).
- **What changed is where light is seen.** Units with a dim fringe around a town (Potosí, Sucre, Trinidad)
  gain lit area at a stroke. Units already lit wall to wall (El Alto, La Paz) cannot gain any. Why is open:
  one candidate is that VIIRS is far more sensitive, so the model lights up dim pixels that DMSP left at 0;
  another is a change in how the VIIRS input was processed between 2013 and 2014 (README §6.1).
- **What barely changed is the national total:** +0.2 % into 2014. Unit totals do move: dim units gain light
  and bright ones lose a little (README §6.1).

The same shift drags `Mean_NTL` down. The newly lit pixels are dim, and they enter both the numerator
and the denominator of a mean over lit land (README §5.4). Potosí's lit mean falls by a third with no change
on the ground.

Step 3 shows the other half: the light above 63 is the top-coding correction at work. In 2014 the model
predicts values above 63 for many more of Santa Cruz's pixels than DMSP's corrected 2013 had. So even the
brightest cores move at the switch, in their own way.

**The rule:** never compare a lit share, a lit mean, or a count of pixels above 63 across 2013 → 2014. A
stricter lit threshold does not rescue them: the pre-registered test tried every threshold from DN 1 to 10,
and none made the switch look like an ordinary year (README §6.1).

**Why it teaches:** it shows that a series can be continuous in its total and broken in its composition,
and that which columns you may difference depends on which kind of measure they are.

---

## Where to go next

- **The parent of this folder** is the VIIRS-like panel, `../ntl-popweighted-bolivia-adm3-viirs-like/`. It
  has the same machinery over the same units, on a radiance series. README §0 lists every deliberate
  difference between the two.
- **The pinned reduction grid and the zero-filled population weight** come from the world pipeline,
  `../ntl-popweighted-world-adm1/`, whose README records the measurements that forced both changes.
- **The source's own construction** is in `docs/chiovelli2026.md`; AUDIT.md §0 summarises it.
- **The boundary layer's own checks** are in `data-quarcs/bolivia343/QA_REPORT.md` in the companion data
  repository: the water bodies, the sliver fixes and the INE codes.
