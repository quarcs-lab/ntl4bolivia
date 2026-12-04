/**
 * Population-weighted DMSP-like nighttime-light panel for Bolivia's 343 municipalities — a teaching pipeline
 * ==========================================================================================
 * Default configuration: BOLIVIA's 343 municipalities / TIOCs (SDSN 2025 limits), ANNUAL, 1992 - 2024,
 * from the harmonized DMSP-like series of Chiovelli, Michalopoulos, Papaioannou & Regan (2026).
 *
 * VERSION 1.0 — see CHANGELOG.md in dmsp-like-via-bolivia343-boundaries/ and AUDIT.md.
 *   This file is a CONFIGURATION FORK of ../ntl-popweighted-bolivia-adm3-viirs-like/ntl-popweighted-bolivia-adm3-viirs-like.js
 *   (version 3.1, the VIIRS-like panel). The machinery is that script's, unchanged: the light sums on
 *   WorldPop's 93 m sub-grid, the population-weighted mean on WorldPop's native grid, a fixed 2024
 *   weight plus a time-varying one for 2015-2024, the Uru Chipaya type from INE's list. What differs is
 *   only what the light source requires (owner decisions of 2026-12-03, DECISIONS.md):
 *     - the source is dmsp_like_econ, in DIGITAL NUMBERS (DN), not radiance, and the span stops at
 *       2024 (END below): the asset also holds 2025;
 *     - "lit" means DN > 0 (LIT_THRESHOLD = 0), the paper's convention; a STRICTER threshold chosen
 *       by a pre-registered test (LIT_THRESHOLD_STRICT, AUDIT.md PT1) adds N_LitT, N_LitTW,
 *       Mean_NTL_T and SumLit_NTL_T;
 *     - N_Gt63 and SumGt63_NTL count the pixels, and the light, above DN 63: where the authors'
 *       top-coding correction replaced saturated pixels;
 *     - the boundary files and the WorldPop series do not depend on the light source, so they are
 *       copied from the VIIRS-like folder rather than exported again (EXPORT_SHARED).
 *
 * WHAT THIS SCRIPT PRODUCES
 *   One row per municipality per year. With the defaults that is 343 units x 33 annual composites
 *   = 11,319 rows, exported as a single CSV. Each row carries three measures of night light, the
 *   pixel counts behind them, two coverage diagnostics, the strict-threshold and above-63 columns, and
 *   the time-invariant constants (population, two areas) you need to normalise anything. It is a
 *   panel dataset in the econometric sense — a balanced unit x time table keyed on geo_id — and every
 *   other line in this file exists to make those rows correct.
 *
 * WHO IT IS WRITTEN FOR — IN LAYERS
 *   Layer 0  A first remote-sensing course: no Earth Engine, no JavaScript, and no econometrics
 *            assumed. Start with PRIMER.md (what a satellite image, a composite, a digital number and
 *            a zonal statistic ARE), then EXERCISES.md E0-E1. Some scripting in R/Python/Stata is
 *            assumed; README §2.0 translates the JavaScript idioms into those languages' terms.
 *   Layer 1  Anyone new to Earth Engine: read this file top to bottom like a lesson — every numbered
 *            section says WHAT it does and WHY, and the WHY is almost always a measurement decision
 *            wearing the clothes of a programming one. Lines marked `TRY IT #n:` are small,
 *            reversible edits — change one, press Run, watch what moves.
 *   Layer 2  Applied economists: README §5 and §6 (which mean is your regressor, and the
 *            paste-ready footnotes) are an OPTIONAL econometrics layer — marked as such there.
 *   README.md is the methods appendix and carries every derivation too long for a comment;
 *   EXERCISES.md is the lab sheet.
 *   FIRST RUN, AND FOR EVERY TRY IT: set CLASS_MODE = true (1.5) first. Under the delivery defaults
 *   every Run also QUEUES an inert export task in the Tasks tab — it runs nothing until clicked, but
 *   it is confusing and one click from spending real quota.
 *
 * WHAT YOU WILL LEARN
 *   1  ZONAL STATISTICS, FROM FIRST PRINCIPLES. A raster is a grid of numbers laid over the Earth;
 *      a boundary file is a set of polygons. Put one on the other, summarise the pixels that fall
 *      inside each polygon, and a picture becomes a table. That single operation — reduceRegions —
 *      IS this pipeline. Everything above it prepares its inputs; everything below writes the answer.
 *   2  WHAT A REDUCER IS. ee.Reducer.sum() is sum(). You hand Earth Engine the aggregator as a VALUE
 *      instead of writing the loop, and Earth Engine decides where and how the loop runs. Reducers
 *      COMBINE, so one pass returns several statistics at once (7️⃣).
 *   3  THE CLIENT / SERVER SPLIT. Nothing here is computed on your machine. An `ee.` object is a
 *      recipe shipped to Google's servers, not a value you hold. print() SCHEDULES a request and
 *      returns immediately, so Console output arrives out of order. getInfo() blocks until the answer
 *      comes back, and is used exactly ONCE in this file — in the appendix, where one blocking round
 *      trip is acceptable because this is an export script and not an app. Apps use .evaluate().
 *   4  SCALE AND PROJECTION. A pixel has no size until you name one — and naming a SIZE is not
 *      enough. Every reduction below passes a raster's own Projection object as `crs` and NO metre
 *      `scale`: the projection carries the grid's origin as well as its pixel size, so each native
 *      pixel is integrated exactly once. A rounded metre scale was MEASURED elsewhere in this repo to
 *      move a single region's population by 9-22 %; on a 93 m COUNT raster it is worse: Earth Engine
 *      samples the counts instead of summing them (5️⃣, TRY IT #8). Small units feel it most, and this
 *      source's pixel is coarse: Bolivia's smallest municipality holds only ~16 of its 30" pixels.
 *   5  MASKS, AND WHY A NULL IS NOT A ZERO. A masked pixel is not missing data — it is a pixel the
 *      question does not apply to. updateMask() takes pixels OUT of the sample; unmask(0) puts them
 *      back IN, as zeros. Choosing between them is choosing a denominator (7️⃣), and this panel
 *      writes an empty cell rather than a 0 wherever that distinction survives to the CSV.
 *   6  EXTENSIVE VERSUS INTENSIVE QUANTITIES. Population is a COUNT: move it to a coarser grid and
 *      the TOTAL must be conserved. A digital number, like radiance, is a per-pixel brightness: the
 *      same kind of number at any pixel size. You know this already under other names — you may add
 *      GDP across regions, but you may only average GDP per capita with weights. Getting it backwards
 *      loses 96 % of the population, silently, with no error (4️⃣).
 *   7  THREE MEASURES WITH THREE DENOMINATORS. Sum_NTL is a QUANTITY of light. Mean_NTL is the
 *      brightness of the LAND that is lit. PWMean_NTL is the brightness where the PEOPLE are. They
 *      are not three versions of one variable, they do not share a support, and which one is the
 *      right regressor is a modelling decision you have to make out loud (README §5).
 *   8  WHY A PANEL IS BUILT BY MAPPING. ImageCollection.map(f) applies f to every image: the loop you
 *      never write. It is also why chunking by TIME is free here — the periods ARE the collection
 *      being mapped, so filtering them genuinely removes work (3️⃣, 🔟).
 *   9  HOW PROPERTIES RIDE THROUGH A REDUCTION. reduceRegions copies each input feature's properties
 *      onto its output. That is what lets a time-invariant statistic be computed ONCE and appear on
 *      every one of a unit's rows (5️⃣) — and it is also how one wrong key can null out a whole
 *      column in silence (5️⃣, NAMING TRAP).
 *   10 AN EXPORT IS A JOB, NOT A FUNCTION CALL. Export.table.toDrive() queues a task. Nothing runs
 *      until you press it in the Tasks tab; it then spends the project's shared compute quota for
 *      minutes or hours, and it can fail after all of that. Hence independent chunks (🔟).
 *
 * THE DATA (all of it swappable from 1️⃣ — these are the defaults)
 *   Lights      projects/ee-carlosmendez777/assets/dmsp_like_econ — Chiovelli, Michalopoulos,
 *               Papaioannou & Regan (2026), "Illuminating the Global South", The Economic Journal,
 *               doi:10.1093/ej/ueaf134: the 'bloomtopcode_fix' file of the authors' Zenodo release
 *               "Harmonized Nighttime Lights, 1992-2025" (doi:10.5281/zenodo.20558766, CC BY 4.0),
 *               uploaded unchanged. Band 'b1', whole DIGITAL NUMBERS (int32), 30" grid (native
 *               927.66 m, EPSG:4326). 1992-2013 are DMSP-OLS (Li et al. 2020), de-bloomed and with
 *               top-coded pixels replaced; from 2014 they are VIIRS turned into DMSP-like values by a
 *               model trained on 2013. The asset holds 1992-2025; END keeps 1992-2024.
 *   Population  WorldPop/GP/100m/R2025A/v1/pop, Bolivia's raster only (country 'BOL'), YEAR 2024 —
 *               the census year — band 'population', ~100 m. Built-settlement-constrained and adjusted
 *               to national totals. Used on its OWN grid: a SINGLE FIXED weight for every year, plus,
 *               for 2015-2024, each year's own raster for the time-varying mean.
 *   Boundaries  projects/ee-carlosmendez777/assets/bolivia/bolivia343 — SDSN Bolivia (2025), Límites
 *               Municipales, cleaned and QA'd in data-quarcs/bolivia343 (QA_REPORT.md): 343 units
 *               (335 municipalities, 5 indigenous autonomies, 3 TIOCs, after the INE override of
 *               Uru Chipaya — the file's names alone give 336 / 4 / 3), key geo_id, official INE 2024
 *               code ine_mun_id. Lakes and salt flats (Salar de Uyuni, Poopó, Uru Uru) belong to NO
 *               unit, so their pixels are in no row.
 *
 * 🔹 Key functionalities:
 * 🔹 Read the 343 units from the uploaded boundary asset, optionally keep only some departments,
 *      and attach each unit's geodesic area beside the source's equal-area one.
 * 🔹 Assert the boundary schema on every Run: field names, non-null fields, unique keys, the
 *      department and unit-type tallies — a wrong PROPERTY name returns null, not an error.
 * 🔹 Take the population raster on its own 3" grid (zero-filled) as the fixed weight; the
 *      population-conserving resampling to the light grid remains as the PW_GRID = 'light' route.
 * 🔹 Compute each unit's Population ONCE and carry it through, instead of re-reducing a
 *      time-invariant band once per year (5️⃣).
 * 🔹 For each year, TWO reductions, each pinned to its raster's own grid. On the light grid: the
 *      whole-pixel counts (lit, strictly lit, above 63, observed). On WorldPop's 93 m grid: every light
 *      sum and coverage-weighted count, the population-weighted mean over ALL populated cells (dark
 *      ones counted as zero), its time-varying twin, and the observed share.
 * 🔹 Assert on every Run that the source holds whole, non-negative digital numbers in every year.
 * 🔹 Draw the study area, the latest composite and the population weight on the map, every Run.
 * 🔹 Export the panel as CSV in N_CHUNKS year-blocks (one task each, so one failure is cheap).
 * 🔹 CLASS_MODE: a classroom run — the last few years, a few municipalities, a printed panel and a
 *      chart, and NO export task at all.
 * 🔹 Optionally materialise the two TIME-INVARIANT inputs as assets (⚙️ appendix), behind equivalence
 *      gates that must pass before either is trusted.
 *
 * ONE CAVEAT BEFORE YOU USE THESE COLUMNS AS VARIABLES
 *   The light is in DIGITAL NUMBERS, the DMSP sensor's 0-63 brightness scale, not in radiance: never
 *   compare a value here with the VIIRS-like panel's. Two different instruments stand behind the
 *   series: DMSP-OLS through 2013, VIIRS from 2014, joined by a model at 2013. AUDIT.md PT2 tested the
 *   join: total light has no detectable break, but the lit AREA jumps, so the lit measures (N_Lit,
 *   Mean_NTL and their kin) are not comparable across 2013 -> 2014. From DN 55 up the DMSP values are
 *   not observations but draws from a fitted distribution, assigned by rank (the top-coding
 *   correction), so a city core's value is a model of its brightness. The blooming correction removes
 *   light that spilled from bright pixels onto their neighbours, so small units beside a city lose
 *   light that the raw DMSP gave them. 2009 sits low and 2010 high in the national total, inside the
 *   range of an ordinary DMSP year (AUDIT.md PT3), and in 2009 no pixel in Bolivia reaches DN 55, so the
 *   top-coding correction changes nothing that year. The population weight is fixed at 2024 and comes from a model
 *   that places people only where it detects buildings, so PWMean_NTL is a FIXED-WEIGHT index that
 *   cannot track migration. The 2025 municipal limits are official but contested almost everywhere,
 *   and ine_mun_id carries a leading zero: read it as TEXT. None of these is a bug. All of them change
 *   what a coefficient means. README §6 is the full list.
 *
 * HOW TO READ THIS FILE
 *   1️⃣ CONFIG — the only block you edit.      6️⃣ Map — see the data before you trust a number.
 *   2️⃣ Resolve — CONFIG becomes concrete.     7️⃣ The reduction — where the measures are DEFINED.
 *   3️⃣ Inputs — collections, span, chunking.  8️⃣ Previews — off by default; they cost real quota.
 *   4️⃣ Population weight — the hard part.     9️⃣ Boundaries — geometry for the map join.
 *   5️⃣ Region table + verify on Run.          🔟 Outputs — export tasks, or the classroom panel.
 *                                              ⚙️ Advanced appendix — optional asset builders.
 *   Cross-references below use section NAMES, not numbers, so renumbering cannot rot them.
 *
 * Author: Carlos Mendez (Nagoya University), 2026
 * This file is a FORK of ../ntl-popweighted-bolivia-adm3-viirs-like/ (the VIIRS-like panel, version 3.1), itself
 * a fork of ../ntl-popweighted-japan-adm1/. Fixes to the shared machinery land in the VIIRS-like folder
 * first and are ported here by diff. Companion documents, same folder: PRIMER.md (remote sensing from
 * zero), README.md (methods appendix), EXERCISES.md (lab sheet), AUDIT.md (the pre-registered tests).
 */

// ================================
// 1️⃣ CONFIG — edit only this block
// ================================
// Everything below this block is machinery. Everything IN it is a research decision wearing the
// clothes of a variable name. Which boundaries, which departments, which light source, which
// population weight, which window: turn any one of them and the panel becomes a different dataset
// measuring a different thing, and Earth Engine will not warn you. The prints in "Verify on Run"
// exist so that a changed decision announces itself on the next Run.
//
// This is ordinary client-side JavaScript — no ee.* values — because it drives `if` statements,
// `for` loops, Export names and column arrays. The Code Editor runs ES5: `var` and `function` only.

// ---- 1.1 WHERE — the geography ------------------------------------------------------------------
// The uploaded boundary layer, and the NAMES of its fields. Field names live here, not as string
// literals further down, because a wrong PROPERTY name is SILENT: feature.get('typo') returns null,
// and every column built from it ships blank with no error anywhere. "Verify on Run" prints the
// layer's actual property names and asserts that every mapped field is non-null on every unit.
var BOUNDARY_ASSET = 'projects/ee-carlosmendez777/assets/bolivia/bolivia343';
var BOUNDARY_SLUG  = 'bolivia343';  // the boundary vintage, written into every output name
var KEY_FIELD      = 'geo_id';      // the UNIQUE key ('BO-dd-pp-mm'): join the panel on THIS
var NAME_FIELD     = 'name';        // official name — a LABEL (San Pedro occurs x3), never a key
var DEPT_FIELD     = 'dept';        // department, used by DEPTS below
var SRC_AREA_FIELD = 'area_km2';    // the source's equal-area (ESRI:102033) land area, km^2

// The columns carried into every panel row and the boundary files, as [output name, source field]
// PAIRS — an array, not an object, because ES5 does not guarantee object key order and this list IS
// the CSV column order. All output names are <= 10 characters, so none is truncated in the .dbf.
var FIELD_MAP = [
  ['geo_id',     'geo_id'],       // SDSN key — unique
  ['ine_mun_id', 'ine_mun_id'],   // official INE 2024 code, 6 digits, a STRING with its leading zero
  ['name',       'name'],         // official name, UTF-8
  ['name_ascii', 'name_ascii'],   // the same without accents or quotes
  ['dept',       'dept'],         // one of the nine departments
  ['unit_type',  'unit_type']     // municipality | indigenous_autonomy | tioc
];

// Departments to keep, spelled EXACTLY as the layer spells them, accents included: 'Beni',
// 'Chuquisaca', 'Cochabamba', 'La Paz', 'Oruro', 'Pando', 'Potosí', 'Santa Cruz', 'Tarija'.
// [] = all nine, i.e. all 343 units.
var DEPTS = [];
// TRY IT #1: set DEPTS = ['La Paz'] and Run (CLASS_MODE = true): 87 units, 3.20 M people, slug
// 'bolivia343_lapaz_dmsplike_annual' — a subset can never overwrite the full file. Then try 'Potosi' WITHOUT the
// accent: no error, 0 units, the schema print turns red, and the "matched NOTHING" print names the typo.

// ---- 1.2 WHAT — the data sources (keys into the registries in 1.4) -------------------------------
var LIGHTS_SOURCE = 'dmsp_like_econ';
// TRY IT #2: set LIGHTS_SOURCE = 'dmsp_ols_annual' (NOAA's raw DMSP) and Run (CLASS_MODE = true): every
// image's DN maximum is exactly 63, the sensor's ceiling (this asset: 517 in 2013), and period uniqueness
// FIRES (12 images, 9 years: two satellites at once); the 2024 weight check errs (no image after 2013).

var POP_SOURCE = 'worldpop_r2025a';
// TRY IT #3: set POP_SOURCE = 'worldpop_gp' AND POP_SERIES_YEARS = [2020] (1.7b; GP ends in 2020) and Run
// (CLASS_MODE = true). Population falls only ~4 %, but PWMean_NTL FALLS HARD (La Paz, 2013: 138.9 -> 74.7):
// the unconstrained raster puts people on unlit land. Year AND method both change; README §6.2 separates them.

// ---- 1.2b HOW — the measurement rules: the VIIRS-like panel's, kept, plus this source's lit thresholds
// LIT_THRESHOLD: a pixel is "lit" when its digital number EXCEEDS this value. 0 means DN > 0, i.e.
// DN >= 1, because the values are whole numbers: the lit/unlit convention of the paper behind this
// source and of most DMSP work. It defines N_Lit, N_LitW, Mean_NTL and SumLit_NTL — the lit-land
// measures — in EVERY year. (The VIIRS-like panel needs 0.4 nW because its VIIRS detection floor rises
// year by year; DMSP's own stable-light processing already thresholds its values.) The TOTALS and the
// weighted mean keep ALL positive light.
var LIT_THRESHOLD = 0;
// LIT_THRESHOLD_STRICT: a SECOND, stricter definition, chosen by the pre-registered test PT1
// (AUDIT.md §1). At the 2013 -> 2014 switch from DMSP to model-converted VIIRS, lit AREA jumps ~27 %
// nationally while total light barely moves: the VIIRS-derived years light up dim pixels that DMSP left
// dark. The strict columns (N_LitT, N_LitTW, Mean_NTL_T, SumLit_NTL_T) count only DN above this value.
// DECIDED 2026-12-03 by PT1 (bolivia343_dmsplike_threshold_test.json): NO candidate made the switch look
// like an ordinary year everywhere. Above DN 0 the national lit area jumps +0.236 log points (prediction
// interval of the placebo years -0.19 to +0.22); from T = 1 the national change is inside its interval,
// but up to T = 8 three or more departments (Chuquisaca, Oruro, Potosi among them) stay outside theirs,
// and at T = 9 and 10 the number of units with any pixel above T falls at the switch instead. The frozen
// fallback picks the T whose national change is closest to an ordinary year: 9 (z = 0.04). So "strictly
// lit" means DN >= 10, and it does NOT remove the switch from the lit measures (README §6). null = the
// strict columns blank and no delivery task can queue.
var LIT_THRESHOLD_STRICT = 9;
// PW_GRID: where the population-weighted mean is computed. 'native' = on WorldPop's own 3" (~93 m)
// grid, each population cell taking the value of the light pixel that contains it — exact by
// construction, no resampling of people. 'light' = the old route (people moved onto the light grid by
// the density round trip in 4️⃣), kept for teaching: on the VIIRS-like panel's 464 m grid it moved small
// units by up to -63/+37 %, and this source's grid is twice as coarse.
var PW_GRID = 'native';
// LIGHT_SUBGRID: integrate every coverage-weighted LIGHT sum (Sum_NTL, SumArea_NTL, SumLit_NTL, the
// strict and above-63 sums, N_LitW, N_LitTW, N_ValidW) on the same 3" sub-grid as the weighted mean,
// each 93 m cell carrying its light pixel's value x (cell area / pixel area): a border pixel's light
// goes to the side where its cells lie, not in proportion to a whole-pixel coverage weight. Kept from
// the VIIRS-like panel, where the rule PR5 adopted it: on its 15" pixels the sub-grid moved Sum_NTL by
// more than 1 % in at least 47 units (MEASURED 2026-12-02). This source's 30" pixels cover four times
// the area, so border pixels weigh more still. The whole-pixel counts (N_Lit, N_LitT, N_Gt63, N_Valid)
// stay on the light grid either way: they count light pixels.
var LIGHT_SUBGRID = true;
// PW_TIMEVARYING: also compute PWMeanTV_NTL, the same mean weighted by EACH year's own WorldPop raster
// (2015-2024 for R2025A; blank in years without one). PWMean_NTL stays the fixed-weight index.
var PW_TIMEVARYING = true;
// Unit types from INE's official 2024 list where the boundary file's name-derived type is wrong
// (the VIIRS-like QUALITY.md, limitation L24): Uru Chipaya is an indigenous autonomy whose name carries no label.
var UNIT_TYPE_OVERRIDE = {'040903': 'indigenous_autonomy'};

var POP_EPOCH = null;   // null -> the preset's default year (worldpop_r2025a: 2024, the census year)
// TRY IT #4: set POP_EPOCH = 2015 and Run (cheap — prints only): Population 12.33 M -> 10.93 M (-11 %).
// Only the two optional ASSET ids carry the year — the PANEL file name does not, so set NAME_OVERRIDE
// before exporting under a non-default weight. A year outside the preset's list is a hard error.

// ---- 1.3 WHEN — the span -------------------------------------------------------------------------
// START/END = null -> no date filter. filterDate's END is EXCLUSIVE: '2025-01-01' includes 2024 and
// stops. This fork sets it: the asset also holds 2025, but the panel covers 1992-2024 so that its span
// matches the VIIRS-like panel and every benchmark (owner decision, DECISIONS.md).
var START = null;
var END   = '2025-01-01';
// TRY IT #5: set START = '2013-01-01' and END = '2015-01-01' and Run. Two years — and the span print
// proves END is EXCLUSIVE: you get 2013 -> 2014, not 2015. An off-by-one period at the end of a
// window is the commonest silent error in this whole workflow. Then restore END = '2025-01-01'.

// Images to drop by system:index. KEEP THIS EMPTY unless an image is genuinely unreadable. In this
// repo, two exports once died with "Image.load: Asset ... does not exist or doesn't allow this
// operation" and the images were PERFECTLY FINE — the project had exhausted its compute quota and was
// in restricted mode, which surfaces denied operations through that same message (README §8).
// Excluding an image permanently removes a year from the panel, so this is a last resort and a print
// says what it did.
var EXCLUDE_IMAGES = [];

// ---- 1.4 THE SOURCE MENU -------------------------------------------------------------------------
// Add a source by adding an entry HERE — never by editing a string further down the file. Fields:
//   id / band  the asset and the band to reduce. A WRONG BAND NAME IS A HARD ERROR, NOT A NULL,
//              which is why "Verify on Run" prints bandNames() from the UNSELECTED collection.
//   grain      'monthly' | 'annual' -> the period columns, the date format, and the printed wording
//   scale      the source's CLAIMED native pixel size (m). It is NOT the reduction scale — every
//              reduction is pinned to the source's own projection — but it is checked on Run against
//              nominalScale(), so a preset describing the wrong asset announces itself.
//   gridKey    identity of the pixel grid; two sources sharing a grid share a density asset
//   slug       the token that goes into every output name
// This menu is deliberately the ANNUAL subset of the Japan pipeline's. Status of each entry is in
// its note and in README §3.
var LIGHTS_PRESETS = {
  viirs_like_annual: {
    id: 'projects/ee-carlosmendez777/assets/viirs_like_annual',
    band: 'b1', units: 'nW/cm2/sr', grain: 'annual',
    scale: 500, gridKey: 'viirs500', visMax: 60, slug: 'annual', access: 'project',
    note: 'Cheng et al. (2026) annual composites v2: 1992-2011 reconstructed from DMSP, 2012-2024 ' +
          'VIIRS (2012 = Apr-Dec mean). MEASURED 2026-12-01 (the ' +
          'first live Run of this preset anywhere in the repo): band b1, 33 composites 1992-2024, ' +
          'native 463.83 m, and no negative pixel over Bolivia in any year.'
  },
  dmsp_like_econ: {
    id: 'projects/ee-carlosmendez777/assets/dmsp_like_econ',
    band: 'b1', units: 'DN (digital number)', grain: 'annual',
    scale: 1000, gridKey: 'dmsp30s', visMax: 63, slug: 'dmsplike_annual', access: 'project',
    note: 'Chiovelli, Michalopoulos, Papaioannou & Regan (2026), The Economic Journal, ' +
          'doi:10.1093/ej/ueaf134: the bloomtopcode_fix file of their Zenodo release (doi:10.5281/' +
          'zenodo.20558766, CC BY 4.0), uploaded unchanged. 1992-2013 DMSP-OLS (Li et al. 2020), ' +
          'de-bloomed, top-coded pixels replaced (values above 63 by design); from 2014 VIIRS turned ' +
          'into DMSP-like values by a model trained on 2013. MEASURED 2026-12-02 (probe P11 of the ' +
          'VIIRS-like audit): 34 images 1992-2025, band b1 int32, EPSG:4326 at 30" (native 927.66 m). ' +
          'DIGITAL NUMBERS, not radiance: never compare a run on it with a VIIRS-like run.'
  },
  dmsp_ols_annual: {
    id: 'NOAA/DMSP-OLS/NIGHTTIME_LIGHTS',
    band: 'stable_lights', units: 'DN 0-63', grain: 'annual',
    scale: 1000, gridKey: 'dmsp1km', visMax: 63, slug: 'dmspols', access: 'public',
    note: 'PUBLIC catalog, 1992-2013, native MEASURED 927.66 m. SATELLITE PAIRS SHARE YEARS ACROSS THE ' +
          'SERIES (F10/F12, F12/F14, F14/F15, F15/F16, F16/F18 …), so the image count far EXCEEDS the ' +
          'distinct-year count and the panel would carry DUPLICATE unit-year rows. The ' +
          'period-uniqueness print in "Verify on Run" fires on exactly this: add a satellite filter ' +
          'before exporting anything.'
  }
};

// Population weight. Both entries are WorldPop ImageCollections holding ONE raster per country per
// year, so an epoch is chosen with filter(eq('year', …)) and, when `country` is set, filter(eq(
// 'country', …)); the survivors are mosaicked, and mosaic() RESETS the projection to 1-degree WGS84,
// which is why 4️⃣ re-attaches the native grid with setDefaultProjection().
//   country  'BOL' -> Bolivia's raster ONLY. A sliver of a municipality outside WorldPop's own
//            Bolivia mask then reads as zero people, instead of counting Peruvians or Brazilians.
//   epochs   the years the collection actually holds; POP_EPOCH is checked against it.
var POP_PRESETS = {
  worldpop_r2025a: {
    id: 'WorldPop/GP/100m/R2025A/v1/pop', band: 'population', country: 'BOL',
    epoch: 2024,
    epochs: [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024,
             2025, 2026, 2027, 2028, 2029, 2030],
    units: 'people per 100 m pixel', slug: 'wpr2025a',
    // The note's totals are the VIIRS-like v2.x's light-grid sums. On WorldPop's own grid (its v3.0, and
    // this fork) the 343 units hold 12,326,589 (2024) and 10,929,902 (2015). The string is left as it was
    // exported (the VIIRS-like REPLICATION §6.1).
    note: 'WorldPop release 2025A: building-footprint-CONSTRAINED (no people where no building was ' +
          'detected) and adjusted to national totals; later years are PROJECTIONS. Never splice with ' +
          'worldpop_gp. MEASURED 2026-12-01: band population, ONE BOL raster per year, native ' +
          '92.77 m; Bolivia totals 12,318,542 (2024) and 10,922,766 (2015) on the 343 units.'
  },
  worldpop_gp: {
    id: 'WorldPop/GP/100m/pop', band: 'population', country: 'BOL',
    epoch: 2020,
    epochs: [2000, 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010,
             2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020],
    units: 'people per 100 m pixel', slug: 'wpgp',
    note: 'The older WorldPop Global Project series (UNCONSTRAINED: people spread over all land). ' +
          'Deprecated in the catalog, superseded by R2025A, still served; the Japan / ASEAN panels ' +
          'use its 2020 epoch. MEASURED 2026-12-01: Bolivia 2020 total 11,848,080 on the 343 units.'
  }
};

// ---- 1.5 TEACHING --------------------------------------------------------------------------------
// CLASS_MODE narrows the panel to the most recent CLASS_PERIODS years and the CLASS_UNITS most
// populous units, prints it with a chart, and QUEUES NO EXPORT TASK AT ALL. Every derived output
// name also gains a '_classdemo' suffix, so a classroom run is structurally incapable of overwriting
// a production file. Use it in front of students; turn it off to produce data.
var CLASS_MODE    = false;
var CLASS_PERIODS = 12;            // most recent years kept (12 of ~33, i.e. 2013-2024)
var CLASS_UNITS   = 8;             // chart/print the N most populous units; 0 = all of them
var CLASS_CHART_Y = 'PWMean_NTL';  // see the null-column caveat in "Outputs" before changing this
// TRY IT #6: set CLASS_MODE = true and Run. A whole panel returns while you watch (96 rows: the 8 most
// populous units x 2013-2024), with a chart, and the Tasks tab stays empty. This is the only setting under which it is safe to explore freely.

// ---- 1.6 COMPUTE ---------------------------------------------------------------------------------
var N_CHUNKS     = 1;    // export tasks; 33 annual composites fit ONE. >1 -> balanced blocks ("Inputs")
var TILE_SCALE   = 8;    // raise (12-16; 16 is the maximum) on "computation timed out" / memory.
                         // Escalate it BEFORE N_CHUNKS — and never coarsen the grid instead.
var AREA_MAXERR  = 30;   // max error (m) of the geodesic area.
var RUN_PREVIEWS = false;
// The preview reductions in "Previews" are FULL-SCALE reduceRegions over every unit — the .limit()
// is applied AFTER the reduce, so it saves nothing. They cost real quota on every Run. The cheap
// prints (unit count, schema guards, span, chunk manifest, coverage) always run.

// ---- 1.7 OUTPUT NAMES ----------------------------------------------------------------------------
var DRIVE_FOLDER  = 'gee';
var ASSET_ROOT    = 'projects/ee-carlosmendez777/assets/bolivia/';  // beside the boundary asset
var NAME_OVERRIDE = null;   // null -> every file, asset id and task description derives from the slug
                            // built in "Resolve". Set a string only to pin a legacy name.

// ---- 1.7b THE YEARLY POPULATION SERIES (VIIRS-like v2.0) ------------------------------------------
// A SECOND, separate table: each unit's Population under the same weight preset, once per year in
// POP_SERIES_YEARS, built by the SAME chain as the fixed weight (popWeightFor in 4️⃣) — so its POP_YEAR
// row must reproduce the panel's Population exactly, and a MUST-print in "Verify on Run" checks that.
// It does NOT change the weight: PWMean_NTL stays a FIXED-weight index. It exists for per-person
// measures whose denominator tracks population (DATA_GUIDE: ntl_pc_wp). Never splice it with a census
// series or with another WorldPop release — they are different methods (README §6.2).
var EXPORT_POP_SERIES = true;
var POP_SERIES_YEARS  = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024];
// Every year MUST be an epoch of the preset (R2025A starts in 2015); "Resolve" throws otherwise.

// ---- 1.7c SHARED FILES (this fork) ----------------------------------------------------------------
// The boundary files (GeoJSON, Shapefile) and the yearly WorldPop series do not depend on the light
// source: this fork's would equal the VIIRS-like folder's, which are copied into
// dmsp-like-via-bolivia343-boundaries/ byte for byte (inputs/README.md). false = do not queue them
// again (the series still feeds its MUST-print); true = queue them too, under this fork's slug.
var EXPORT_SHARED = false;

// ---- 1.8 MAP -------------------------------------------------------------------------------------
var MAP_POP_MAX   = 400;    // people per display cell at the top of the population ramp
var MAP_POP_SHOWN = false;  // the population layer is the expensive one — see "Map"
var MAP_CENTER    = null;   // null -> Map.centerObject(units). [lon, lat, zoom] to pin it.

// ---- 1.9 ADVANCED — the two optional optimisation assets (code lives in the ⚙️ APPENDIX) ---------
// Both are OFF by default and the script is correct without them; they only remove repeated work.
// The flags live here; the export and gate code sits at the bottom so the main pipeline reads
// top-to-bottom without it. The two READ switches stay inline, where the values are used.
//
// (A) POPULATION DENSITY RASTER — store the DENSITY (people/m^2), NEVER the COUNT, and store it
//     ZERO-FILLED, never masked. A count frozen on one grid loses ~13.9 % of every Population when
//     read at another (a prediction — README §4.5); a MASKED density carries fractional edge masks
//     that an export quantises, which moved coastal sums by 8-11.5 % in the world pipeline
//     (measured). 4️⃣ builds the zero-filled form, so this asset inherits it.
// (B) REGION TABLE — the region table is itself a reduceRegions, and the per-year reduction passes
//     it as its `collection`, so Earth Engine re-evaluates it once per year and the "compute
//     Population once" hoist saves nothing until the table is frozen. See README §4.5.
// Adopt A before B, following README §7.4, so the weighted mean's numerator and denominator share
// one raster.
var EXPORT_POPDEN  = false;
var POPDEN_ASSET   = null;   // null -> derive inline. When the built asset is ready, set this to
                             // POPDEN_ASSET_ID TOGETHER WITH VERIFY_ASSETS = true: adoption stays
                             // PROVISIONAL (no delivery can queue while VERIFY_ASSETS is on) until
                             // the A1 gate passes — revert to null if it fails. (README §7.4.)
var EXPORT_REGIONS = false;
var REGIONS_ASSET  = null;   // null -> compute inline; adopt exactly as above, reading the A2 gate.
var VERIFY_ASSETS  = false;  // the gates recompute the inline chain, which is the very cost the
                             // assets exist to avoid. Turn on ONLY when adopting an asset. It also
                             // suppresses delivery exports, which is what makes provisional
                             // adoption safe — and makes a no-task manifest Run possible (E5).

// ================================
// 2️⃣ Resolve the CONFIG — presets, field map, grain, slug
// ================================
// Nothing below is editable in normal use. This is where a CONFIG key becomes the concrete asset id,
// band name, column list and file name that the rest of the script uses. Still plain client-side JS.

function pick(registry, key, what) {
  var p = registry[key];
  if (!p) {
    throw new Error(what + ' preset "' + key + '" is not in the registry. Choose one of: ' +
                    Object.keys(registry).join(', '));
  }
  return p;
}
var LIGHTS = pick(LIGHTS_PRESETS, LIGHTS_SOURCE, 'Lights');
var POP    = pick(POP_PRESETS,    POP_SOURCE,    'Population');

var POP_YEAR = (POP_EPOCH === null) ? POP.epoch : POP_EPOCH;
if (POP.epochs.indexOf(POP_YEAR) < 0) {
  throw new Error('Population year ' + POP_YEAR + ' is not one of ' + POP.epochs.join(', ') +
                  '. A wrong year yields an EMPTY collection and a cryptic null-image error later.');
}
var POP_SLUG = POP.slug + POP_YEAR;   // goes into the two ASSET ids only (not the panel name)

for (var _y = 0; _y < POP_SERIES_YEARS.length; _y++) {
  if (POP.epochs.indexOf(POP_SERIES_YEARS[_y]) < 0) {
    throw new Error('POP_SERIES_YEARS contains ' + POP_SERIES_YEARS[_y] + ', which is not an epoch of ' +
                    POP_SOURCE + ' (' + POP.epochs.join(', ') + ').');
  }
}

if (PW_GRID !== 'native' && PW_GRID !== 'light') {
  throw new Error('PW_GRID must be \'native\' or \'light\', not "' + PW_GRID + '".');
}
if (!(LIT_THRESHOLD >= 0)) { throw new Error('LIT_THRESHOLD must be a number >= 0.'); }
var STRICT_SET = (LIT_THRESHOLD_STRICT !== null);
if (STRICT_SET && !(LIT_THRESHOLD_STRICT > LIT_THRESHOLD)) {
  throw new Error('LIT_THRESHOLD_STRICT must be null or a number above LIT_THRESHOLD.');
}
if (LIGHT_SUBGRID && PW_GRID !== 'native') {
  throw new Error('LIGHT_SUBGRID needs PW_GRID = \'native\': the sub-grid IS the native population grid.');
}

// The preset's CLAIMED native pixel size. Reported and checked against the asset in "Verify on Run";
// it does NOT set the reduction grid — the reductions pass the projection itself (see 5️⃣).
var CLAIMED_SCALE = LIGHTS.scale;

// ---- Temporal granularity ------------------------------------------------------------------------
// One object decides the period columns, the sortable date key, and every "month"/"year" word this
// script prints. Adding a monthly source later means adding a preset with grain 'monthly' — nothing
// else in the file changes.
var GRAINS = {
  monthly: {unit: 'month', units: 'months', dateFormat: 'YYYY-MM', hasMonth: true},
  annual:  {unit: 'year',  units: 'years',  dateFormat: 'YYYY',    hasMonth: false}
};
var GRAIN = pick(GRAINS, LIGHTS.grain, 'Grain');
var PERIOD_COLS = GRAIN.hasMonth ? ['year', 'month', 'date'] : ['year', 'date'];
var UNIT_LABEL  = 'municipality';

// ---- The field map -> the column lists -----------------------------------------------------------
var ID_COLS  = [];   // the SOURCE field names the region table must carry into every row
var NAME_OUT = [];   // the OUTPUT names of the same columns, in CSV order
var _i;
for (_i = 0; _i < FIELD_MAP.length; _i++) {
  NAME_OUT.push(FIELD_MAP[_i][0]);
  ID_COLS.push(FIELD_MAP[_i][1]);
}

// Two areas, deliberately. Area_km2 is computed HERE, geodesically, from the geometry Earth Engine
// actually reduces over. AreaEA_km2 is the source's own equal-area figure, renamed: a Shapefile's
// .dbf compares field names case-insensitively, so 'Area_km2' and 'area_km2' would collide. A print
// in "Verify on Run" asserts the two agree — a large gap means the uploaded geometry is not the QA'd one.
//
// 'PopPixels' is the populated-cell measure from the same reduction that produces Population. It is
// not exported, but TRY IT #9 shows it riding through to every row.
var REGION_COLS = ID_COLS.concat(['Area_km2', 'AreaEA_km2', 'Population', 'PopPixels']);

// ---- The output column order ---------------------------------------------------------------------
var OUT_COLS = NAME_OUT
  .concat(PERIOD_COLS)
  .concat(['Sum_NTL', 'Mean_NTL', 'PWMean_NTL', 'N_Lit', 'N_Valid', 'PWObsShare',
           'Population', 'Area_km2', 'AreaEA_km2',
           // VIIRS-like v2.0 columns, APPENDED so every v1 column keeps its position (its CHANGELOG.md):
           'SumArea_NTL', 'N_LitW', 'N_ValidW',
           // VIIRS-like v3.0 columns, appended likewise: the light ABOVE the lit threshold (Mean_NTL's numerator)
           // and the time-varying population-weighted mean (CONFIG 1.2b):
           'SumLit_NTL', 'PWMeanTV_NTL',
           // this fork's columns: the strict-threshold set (CONFIG 1.2b) and the pixels, and the light,
           // above DN 63, where the top-coding correction replaced saturated values:
           'N_LitT', 'N_LitTW', 'Mean_NTL_T', 'SumLit_NTL_T', 'N_Gt63', 'SumGt63_NTL']);

// The boundary layer is the time-invariant half of the same table. An explicit selectors list here
// too: without it Earth Engine infers the columns from the FIRST feature and silently drops any
// property that is null there — which is precisely how a Population column goes missing.
var GEO_COLS = NAME_OUT.concat(['Population', 'Area_km2', 'AreaEA_km2']);

// ---- The slug: ONE source for every file, asset id and task description ---------------------------
// Accents are transliterated rather than dropped, so 'Potosí' becomes 'potosi', not 'potos'.
function slugify(s) {
  return String(s).toLowerCase()
    .replace(/[áàâä]/g, 'a').replace(/[éèêë]/g, 'e').replace(/[íìîï]/g, 'i')
    .replace(/[óòôö]/g, 'o').replace(/[úùûü]/g, 'u').replace(/ñ/g, 'n')
    .replace(/[^a-z0-9]+/g, '');
}

var GEO_SLUG = BOUNDARY_SLUG;
if (DEPTS.length > 0 && DEPTS.length <= 3) {
  var _parts = [];
  for (_i = 0; _i < DEPTS.length; _i++) { _parts.push(slugify(DEPTS[_i])); }
  GEO_SLUG = GEO_SLUG + '_' + _parts.join('_');
} else if (DEPTS.length > 3) {
  GEO_SLUG = GEO_SLUG + '_' + DEPTS.length + 'depts';
}
// CAVEAT: past three departments the slug keeps only a count, so two DIFFERENT four-department sets
// collide on every file and asset name ('bolivia343_4depts'). Set NAME_OVERRIDE for such runs.
var SLUG     = NAME_OVERRIDE || (GEO_SLUG + '_' + LIGHTS.slug);
var DEMO_TAG = CLASS_MODE ? '_classdemo' : '';

var CSV_PREFIX = 'ntl_popw_' + SLUG + '_panel' + DEMO_TAG;
var GEO_PREFIX = 'ntl_popw_' + SLUG + '_boundaries' + DEMO_TAG;
// The yearly population table names its weight and its years: it is a different product from the panel.
var POPSERIES_PREFIX = 'pop_' + GEO_SLUG + '_' + POP.slug + '_' + POP_SERIES_YEARS[0] + '_' +
                       POP_SERIES_YEARS[POP_SERIES_YEARS.length - 1] + DEMO_TAG;

// The optimisation assets are keyed on what they ACTUALLY depend on. The density raster depends on
// (geography, target GRID, population source and year) but NOT on monthly-vs-annual; the region
// table adds nothing else here, because the boundary layer IS the geography.
var POPDEN_NAME      = 'popden_' + LIGHTS.gridKey + '_' + GEO_SLUG + '_' + POP_SLUG;
var REGIONS_NAME     = 'regions_' + GEO_SLUG + '_' + POP_SLUG + '_' + LIGHTS.gridKey;
var POPDEN_ASSET_ID  = ASSET_ROOT + POPDEN_NAME;
var REGIONS_ASSET_ID = ASSET_ROOT + REGIONS_NAME;

// Export task descriptions accept only letters, digits, '-' and '_'. Every description in this script
// is built from the SAME string as the file or asset it produces, so the two cannot drift apart.
function taskName(s) { return String(s).replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 100); }

// Exports are queued ONLY on a plain delivery Run. A verification Run or an asset-build Run must not
// also queue delivery tasks: the gates below are prints, and in an interface where the gate is text
// and the export is a button, "read the number first" is not a control. This makes it one.
var QUEUE_EXPORTS = !CLASS_MODE && !VERIFY_ASSETS && !EXPORT_POPDEN && !EXPORT_REGIONS && STRICT_SET;
var N_TASKS       = CLASS_MODE ? 1 : N_CHUNKS;

// ================================
// 3️⃣ Inputs — the collections, the span, and how the export is cut into tasks
// ================================
// Three ideas here are worth more than the code expressing them.
//
// AN ImageCollection IS A QUERY, NOT A BOX OF IMAGES. `lightsAll` does not load 33 rasters; it
// DESCRIBES them. Nothing is read until something asks for a number. That is why filtering is free,
// and why a typo in an asset id fails late, somewhere else, rather than on the line that made it.
//
// FILTER ORDER IS DELIBERATE. The date filter runs first and the exclusion list second, so the
// coverage print can report BOTH counts and say out loud how many years an exclusion removed.
//
// THE CHUNK SPLIT IS COMPUTED SERVER-SIDE from the sorted period list, so nothing about the partition
// is hardcoded and it re-cuts itself when the asset gains a year.

// The collection is kept UNSELECTED as well, so the band-name print can reach it: .select() on a name
// the image does not have is a HARD ERROR that fires before any print runs, so the diagnostic has to
// be built from the unselected object.
var lightsUnsel = ee.ImageCollection(LIGHTS.id);
var lightsAll   = lightsUnsel.select(LIGHTS.band);
if (START || END) {                       // plain client-side guard: a null never reaches filterDate
  lightsAll = lightsAll.filterDate(START || '1900-01-01', END || '2100-01-01');
}
var lightsKept = (EXCLUDE_IMAGES.length === 0)
  ? lightsAll
  : lightsAll.filter(ee.Filter.inList('system:index', EXCLUDE_IMAGES).not());
lightsKept = lightsKept.sort('system:time_start');
// That sort is load-bearing for more than tidiness: `first()` below reads BOTH the reduction grid and
// the reported start of the span from it, and the flattened panel comes out year-major because of it.

// THE REDUCTION GRID. ntlProj is a Projection OBJECT — a CRS plus the affine transform that fixes the
// grid's ORIGIN and pixel size — and every reduction in this file passes it as `crs`, with no `scale`.
// It comes from the FULL span, never from a CLASS_MODE subset: a teaching run and an export run must
// define the same grid, or a density asset written by one is wrong for the other.
var ntlProj = ee.Image(lightsKept.first()).projection();

var lights = lightsKept;
if (CLASS_MODE) {
  // Narrow TIME here, before the chunk machinery reads the period list, so the manifest, the chunk
  // slices and the panel all agree without a second code path.
  lights = ee.ImageCollection(lightsKept.sort('system:time_start', false).limit(CLASS_PERIODS))
             .sort('system:time_start');
}

// ---- Chunk membership: server-side BALANCED blocks of the sorted period list ---------------------
// The obvious split, ceil(size / N), front-loads the whole remainder and leaves the LAST block EMPTY
// whenever the periods do not divide evenly enough: 9 periods / 4 chunks gives 3, 3, 3, 0. An empty
// block makes first() null, which replaces the WHOLE manifest print with a red error while the export
// tasks — queued client-side — have already been created. Spreading the remainder one period at a
// time instead keeps every block non-empty for any N_CHUNKS <= number of periods: 33 / 4 -> 9, 8, 8, 8.
var PERIOD_MS = lights.aggregate_array('system:time_start').sort();
var N_PERIODS = PERIOD_MS.size();
var CH_BASE   = N_PERIODS.divide(N_TASKS).floor();
var CH_REM    = N_PERIODS.mod(N_TASKS);

function chunkSlice(i) {                 // accepts a client number OR a server-side ee.Number
  var ii    = ee.Number(i);
  var start = CH_BASE.multiply(ii).add(CH_REM.min(ii));
  var extra = ee.Number(ee.Algorithms.If(ii.lt(CH_REM), 1, 0));
  return PERIOD_MS.slice(start, start.add(CH_BASE).add(extra));
}
function chunkLights(i) {
  return lights.filter(ee.Filter.inList('system:time_start', chunkSlice(i)));
}
// TRY IT #7: N_CHUNKS = 7, START = '2013-01-01', END = '2025-01-01', CLASS_MODE = false (it forces ONE
// task) with VERIFY_ASSETS = true (so nothing queues); Run and read the manifest: 2,2,2,2,2,1,1 — no
// block empty, none differing by more than one year. Then restore all five.

// ---- Units ---------------------------------------------------------------------------------------
// The boundary layer, optionally narrowed to some departments. `unitsSel` is the plain uploaded
// geometry — the map and the outlines draw from it, so drawing never triggers an area computation.
var unitsAll = ee.FeatureCollection(BOUNDARY_ASSET);
var unitsSel = (DEPTS.length > 0)
  ? unitsAll.filter(ee.Filter.inList(DEPT_FIELD, DEPTS))
  : unitsAll;

// Geodesic area is time-invariant, so it is attached once here. reduceRegions carries a feature's
// input properties through to its output, so it reaches every row of the panel for free. The
// source's equal-area figure is copied under its collision-free name in the same pass.
// Since the VIIRS-like v3.0: the unit type comes from INE's official list where the name-derived type is
// wrong (CONFIG 1.2b).
var TYPE_FIX = ee.Dictionary(UNIT_TYPE_OVERRIDE);
var regionsRaw = unitsSel.map(function(f) {
  return ee.Feature(f)
    .set('Area_km2',   f.geometry().area(AREA_MAXERR).divide(1e6))
    .set('AreaEA_km2', f.get(SRC_AREA_FIELD))
    .set('unit_type',  TYPE_FIX.get(f.get('ine_mun_id'), f.get('unit_type')));
});

// ================================
// 4️⃣ The fixed population weight — moved onto the light grid without losing people
// ================================
// This is the only genuinely hard block in the file, and the difficulty is conceptual, not technical.
//
// The weights must live on the SAME grid as the lights, or "the population of this pixel" is not a
// well-posed statement. Moving population from a 100 m grid to a ~500 m one is NOT resizing a
// picture. Population is EXTENSIVE — a count — so the operation must CONSERVE THE TOTAL. Light (radiance,
// or this source's digital number) is INTENSIVE — it means the same thing at any pixel size. Earth Engine will happily do the
// wrong one: reduceResolution's weighted `sum` returns a per-pixel MEAN and loses ~96 % of the
// people; an unweighted sum double-counts boundary cells by ~26 %. The correct recipe is an
// intensive ROUND TRIP — divide the area out to get density, aggregate the density, multiply the
// area back in — written below as two SEPARATE expressions on purpose. README §4.2 has the arithmetic.
var popIC = ee.ImageCollection(POP.id).filter(ee.Filter.eq('year', POP_YEAR));
if (POP.country) { popIC = popIC.filter(ee.Filter.eq('country', POP.country)); }
var popCount = popIC.size();                 // asserted > 0 below: a bad year gives an EMPTY collection
var popUnsel = ee.Image(popIC.first());      // UNSELECTED, for the band-name print
var popProj  = popUnsel.projection();        // the native grid, read BEFORE any select() or mosaic()
var popMosaic = popIC.select(POP.band).mosaic();

// NODATA MUST NOT BE PEOPLE. A population raster is a count, so a negative pixel is nodata leaking
// through, not data. That is not hypothetical: the world pipeline in this repo found GHS-POP serving
// its -200 nodata UNMASKED over the ocean, and every coastal region summed to NEGATIVE millions of
// people with no error anywhere. WorldPop masks its nodata, but on any weight raster the mask below
// costs nothing, and the guard print in "Verify on Run" is what would catch a catalog re-issue.
var pop100Masked = popMosaic.updateMask(popMosaic.gte(0)).setDefaultProjection(popProj);

// ZERO, NOT NODATA. Outside Bolivia's raster (country = 'BOL' keeps only that one) and over the lakes
// and salt flats, "no data" means "no people" — so state it as 0. This is value-neutral for every total
// (a mean over all cells x all area = a mean over land x land area, when the rest is 0) but it leaves
// the mask at 1 everywhere. That matters the moment the density is frozen into an asset: a MASKED
// density gives every border and lakeshore cell a FRACTIONAL mask, sum() weights by it, and an export
// quantises it — the world pipeline MEASURED weighted sums 8-11.5 % apart on coast-dominated regions
// while the pixel values were identical. The setDefaultProjection() after unmask() is deliberate:
// mosaic() resets the projection to 1-degree WGS84, and the resample below must start from 100 m.
var pop100 = pop100Masked.unmask(0, false).setDefaultProjection(popProj);

// Step 1 — the DENSITY (people / m^2) on the light grid. This half is INTENSIVE: the same number
// whatever grid you read it on, which is why it is the half that can be frozen into an asset (1.9 A).
var popDenInline = pop100.divide(ee.Image.pixelArea())              // people / m^2 on the native grid
  .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})  // mean density in each target cell
  .reproject(ntlProj);

// Step 2 — back to a COUNT, at the POINT OF USE. ee.Image.pixelArea() resolves in the projection of
// the request that consumes this image, so the product is people per REQUESTED pixel and the total is
// conserved across any grid/request mismatch. Keep the two steps apart: collapsing them into a stored
// count raster throws that correction away (README §4.5).
function toCount(den) {
  return den.multiply(ee.Image.pixelArea()).rename('pop');
}
var popInline = toCount(popDenInline);

// Read the precomputed density raster if one has been built AND verified (1.9); else derive inline.
var pop500 = POPDEN_ASSET ? toCount(ee.Image(POPDEN_ASSET)) : popInline;

// v2.0 — the SAME chain as a function of the YEAR, for the yearly population series (CONFIG 1.7b).
// It repeats the steps above one for one: filter to the year (and country), mosaic, mask nodata,
// zero-fill, re-attach the native grid, then the density round trip onto the light grid. The
// module-level objects above stay as they are, because the guards and the map read their intermediate
// steps. A MUST-print in "Verify on Run" proves the two agree at POP_YEAR, unit by unit.
function popNativeFor(year) {          // the zero-filled 100 m raster, on its OWN grid
  var ic = ee.ImageCollection(POP.id).filter(ee.Filter.eq('year', year));
  if (POP.country) { ic = ic.filter(ee.Filter.eq('country', POP.country)); }
  var proj = ee.Image(ic.first()).projection();
  var m = ic.select(POP.band).mosaic();
  return m.updateMask(m.gte(0)).setDefaultProjection(proj).unmask(0, false).setDefaultProjection(proj);
}
function popWeightFor(year) {          // the same raster moved onto the light grid (the weight)
  return toCount(popNativeFor(year).divide(ee.Image.pixelArea())
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})
    .reproject(ntlProj));
}
// WHY THE WEIGHTED MEAN IS COMPUTED ON THE NATIVE GRID (since the VIIRS-like v3.0: its AUDIT.md §6, PR3).
// The round trip onto a light grid conserves the NATIONAL total, but it spreads each ~100 m cell's
// people over a light cell (464 m there, where this was measured; 927.66 m here) before the polygon is laid on it — so a unit's Population moves by whatever its border
// cells hold (MEASURED 2026-12-02: -7.8 % to +14.4 % on the smallest units), and in a border pixel the
// light is split between neighbours in proportion to AREA, not to where the people are. MEASURED on all
// 11,319 unit-years of the VIIRS-like panel (its diagnostic D4): the light-grid PWMean_NTL differs from the native one by -0.05 % at
// the median but by -63 % / +37 % at the 1st / 99th percentile, and 183 units move by more than 5 % in
// some year. On the native grid each 3" population cell takes the value of the light pixel that
// contains it, the polygon is laid on the people, and nothing is resampled: exact by construction.
// The fixed weight, its grid, and the time-varying weight follow. PW_GRID = 'light' restores the VIIRS-like v2 route.
var popW   = (PW_GRID === 'native') ? pop100 : pop500;     // the fixed weight, on the grid PW uses
var pwProj = (PW_GRID === 'native') ? popProj : ntlProj;   // ...and that grid

// The weight of ANY year, server-side, on the native grid — zero where the preset has no raster for
// that year (R2025A starts in 2015), so PWMeanTV_NTL is licensed blank there instead of erroring.
// Every R2025A raster sits on one 3" grid (asserted below), so the fixed weight's grid is attached.
function popAt(year) {
  var ic = ee.ImageCollection(POP.id).filter(ee.Filter.eq('year', year));
  if (POP.country) { ic = ic.filter(ee.Filter.eq('country', POP.country)); }
  var m = ic.select(POP.band).mosaic();
  var real = m.updateMask(m.gte(0)).setDefaultProjection(popProj).unmask(0, false).setDefaultProjection(popProj);
  return ee.Image(ee.Algorithms.If(ic.size().gt(0), real,
                                   ee.Image.constant(0).rename(POP.band).setDefaultProjection(popProj)));
}

// ================================
// 5️⃣ Region table — the time-invariant statistics, computed once
// ================================
// Population is the same number for every year of a unit. Compute it ONCE here and attach it;
// reduceRegions carries a feature's input properties through to its output, so it reaches every row
// without being re-reduced. That is what lets the per-year stack in "The reduction" omit it.
//
// THE TABLE IMAGE HAS TWO BANDS: 'pop', and 'lit_pop' = pop > 0. The second band exists because of
// the zero-fill in 4️⃣: with zeros everywhere, a plain `count` of 'pop' would count every cell in the
// unit — salt flat and empty puna included — so PopPixels is instead the coverage-weighted SUM of the
// populated-cell indicator (fractional at unit borders, where a cell contributes its inside share).
//
// NAMING TRAP (measured on live Runs in this repo, 2026-08-08, not assumed). reduceRegions names its
// outputs by band ONLY when the image has MORE THAN ONE band:
//   single band + combined reducer -> 'sum', 'count'
//   multi  band + combined reducer -> '<band>_sum', '<band>_count'   <- TWO bands here, so THIS applies
// Asking a single-band reduction for 'pop_sum' silently returns NULL, and the opposite mistake does the
// same. The keys therefore FOLLOW the band count: change popTableImage() and these two constants must
// change with it. The Population guard below asserts non-null so a mismatch cannot regress quietly.
var POP_SUM_KEY   = 'pop_sum';
var POP_COUNT_KEY = 'lit_pop_sum';

function popTableImage(popImg) {
  return popImg.rename('pop').addBands(popImg.gt(0).rename('lit_pop'));
}

// Built as a function of the unit set, the weight raster AND its grid, so the small-unit probe can run
// it on three units and the equivalence gate in the appendix can run it down both paths. The grid
// defaults to the light grid (the v2 route and the appendix); the panel passes pwProj (CONFIG 1.2b).
function regionTableOn(fc, popImg, proj) {
  return popTableImage(popImg).reduceRegions({
    collection: fc,
    reducer: ee.Reducer.sum().combine(ee.Reducer.count(), '', true),
    crs: proj || ntlProj,        // PINNED: a raster's own Projection, and NO metre scale
    tileScale: TILE_SCALE
  }).map(function(f) {
    return f.set('Population', f.get(POP_SUM_KEY)).set('PopPixels', f.get(POP_COUNT_KEY));
  }).select(REGION_COLS);
}
// TRY IT #8: in regionTableOn above, swap `crs: proj || ntlProj,` for `scale: 500,` and Run (CLASS_MODE = true).
// Population COLLAPSES, 12.33 M -> 0.60 M (Nazacara de Pacajes 757 -> 57 on the parent's identical chain): a 93 m
// COUNT raster read at 500 m is sampled, not summed; PWMean_NTL jumps ~28-fold (La Paz 2013: 138.9 -> 3,890). Revert.

// TRY IT #9: in perPeriod (7️⃣), add `props.PopPixels = f.get('PopPixels');`, set CLASS_MODE = true
// and Run: every printed row now carries its unit's populated-cell measure — computed ONCE here,
// never re-reduced. That carry-through is why Population is reduced once instead of once per year.

// Named `regionsLive` and not `regionsInline`: once POPDEN_ASSET is set this IS built from the asset.
var regionsLive = regionTableOn(regionsRaw, popW, pwProj);

// Reading a materialised table costs nothing; recomputing this one costs a reduceRegions per year,
// because the per-year reduction passes it as its `collection` (1.9 B). Until the asset exists the
// script still runs, just at the unoptimised cost.
var regionsAll = REGIONS_ASSET ? ee.FeatureCollection(REGIONS_ASSET) : regionsLive;

// CLASS_MODE narrows the UNITS for the panel only. regionsAll keeps every unit, so the guards below
// and the map still describe the whole study area.
var regions = (CLASS_MODE && CLASS_UNITS > 0)
  ? regionsAll.limit(CLASS_UNITS, 'Population', false)
  : regionsAll;

// The yearly population series (CONFIG 1.7b): one region table per year, stacked long. Each table is a
// full reduceRegions, so nothing here runs unless an export or a print asks for it. v3.0: it is built
// by the SAME function, weight and grid as the panel's Population (PW_GRID), so its POP_YEAR row must
// reproduce Population exactly (a MUST-print below) and each year's row is exactly the denominator of
// that year's PWMeanTV_NTL. (v2 also carried a light-grid column; with the native grid the two coincide,
// so the series has one Population, and PopPixels counts populated NATIVE cells.)
var popSeries = ee.FeatureCollection(POP_SERIES_YEARS.map(function(y) {
  var w = (PW_GRID === 'native') ? popNativeFor(y) : popWeightFor(y);
  return regionTableOn(regionsRaw, w, pwProj).map(function(f) { return f.set('year', y); });
})).flatten();
var POPSERIES_COLS = ID_COLS.slice(0, 2).concat(['year', 'Population', 'PopPixels']);  // SOURCE field names: geo_id, ine_mun_id

// ---- Verify on Run (cheap prints — these always run) ---------------------------------------------
// Earth Engine has no test framework. Verification is a set of prints you read with your own eyes,
// once, and record. Some carry a MUST — they assert an invariant. Others are RECORDED, not asserted:
// a hardcoded "expect 33" would go quietly false the moment the asset gained a year. These prints
// are the only place in this pipeline where a number is checked before thousands of rows rest on it.
print('RESOLVED CONFIG — provenance for whatever this Run produced:', ee.Dictionary({
  lights: LIGHTS.id, band: LIGHTS.band, units: LIGHTS.units, grain: LIGHTS.grain,
  population: POP.id, pop_band: POP.band, pop_year: POP_YEAR,
  pop_country: POP.country || 'ALL (mosaic)',
  boundaries: BOUNDARY_ASSET, key: KEY_FIELD,
  depts: (DEPTS.length === 0) ? 'ALL' : DEPTS.join(', '),
  grid: 'crs = the lights\' own projection, no scale (pinned)',
  slug: SLUG, tasks: N_TASKS,
  lit: 'DN > ' + LIT_THRESHOLD,
  lit_strict: STRICT_SET ? ('DN > ' + LIT_THRESHOLD_STRICT) : 'NOT SET: strict columns blank, delivery suppressed',
  class_mode: CLASS_MODE ? 'ON — no export will be queued' : 'off',
  exports: QUEUE_EXPORTS ? 'WILL BE QUEUED' : 'SUPPRESSED (verification / asset-build / class Run)',
  weight_source: POPDEN_ASSET ? ('DENSITY ASSET ' + POPDEN_ASSET) : 'derived inline',
  region_source: REGIONS_ASSET ? ('TABLE ASSET ' + REGIONS_ASSET) : 'computed inline (unoptimised)'
}));

// Both band prints read the UNSELECTED image, so a catalog rename shows up HERE instead of aborting
// the script before any print runs. (It reads the collection's FIRST image pre-exclusion; if that very
// image is the unreadable one EXCLUDE_IMAGES names, this one diagnostic errors while the exclusion
// itself still works.)
print('Lights band names (MUST contain "' + LIGHTS.band + '"):',
  ee.Image(lightsUnsel.first()).bandNames());
print('Population band names (MUST contain "' + POP.band + '"):', popUnsel.bandNames());
print('Population rasters matched for ' + POP_YEAR + (POP.country ? (', ' + POP.country) : '')
    + ' (MUST be > 0; with a country set, 1):', popCount);

// The preset CLAIMS a native scale; this is where the claim is checked. The bracket admits a rounded
// claim (500 vs 463.83, 1000 vs 927.67) and catches a preset describing a different asset.
print('Lights NATIVE scale (m), from the asset:', ntlProj.nominalScale());
print('Claimed / native scale (MUST be within ~[0.7, 1.45] — outside means the preset describes a '
    + 'different asset; fix the registry):', ee.Number(CLAIMED_SCALE).divide(ntlProj.nominalScale()));
// ONE GRID FOR EVERY YEAR (since the VIIRS-like v2.0 audit). ntlProj is read from the FIRST image only, and every
// reduction is pinned to it. If a later image sat on a shifted or differently sized grid, Earth Engine
// would resample it to ntlProj without a word. Reading each image's CRS + affine transform costs no
// pixel reads, so this runs on every Run.
print('Grid uniformity — distinct (CRS, transform) over the composites (MUST be exactly ONE):',
  lightsKept.map(function(img) {
    var p = img.projection();
    return img.set('grid', ee.String(p.crs()).cat(' ').cat(ee.String(p.transform())));
  }).aggregate_array('grid').distinct());
// mosaic() resets the projection to 1-degree WGS84 (~111 km). If the setDefaultProjection repair in
// 4️⃣ were lost, the resample would aggregate on that grid and every Population would be nonsense.
print('Population grid after the zero-fill (m) (MUST be the native ~100 m, NOT ~111,000):',
  pop100.projection().nominalScale());

// The nodata guard (see 4️⃣). A box of open Pacific, off the coast of Peru and Chile: no country's
// raster covers it, so after the >= 0 mask it MUST reduce to nothing (null), and after the zero-fill
// it MUST read exactly 0. A negative minimum here would mean nodata is being counted as people.
var OCEAN_BOX = ee.Geometry.Rectangle([-80, -20, -79.9, -19.9], null, false);
print('Population nodata guard — ocean box min/max after the >= 0 mask (MUST be null / empty):',
  pop100Masked.reduceRegion({
    reducer: ee.Reducer.minMax(), geometry: OCEAN_BOX, crs: popProj,
    maxPixels: 1e9, bestEffort: true
  }));
print('Population nodata guard — the same box after the zero-fill (MUST be 0 / 0):',
  pop100.reduceRegion({
    reducer: ee.Reducer.minMax(), geometry: OCEAN_BOX, crs: popProj,
    maxPixels: 1e9, bestEffort: true
  }));

// THE BOUNDARY SCHEMA. Field names are an assumption about the uploaded layer until this prints, and
// a wrong one does not fail — it returns null. Read the property names, three sample rows, and then
// the guard: every mapped field MUST be non-null on every unit.
print('Boundary schema — properties on one feature (MUST include ' +
      ID_COLS.concat([SRC_AREA_FIELD]).join(', ') + '):',
  ee.Feature(unitsSel.first()).propertyNames().sort());
print('Boundary schema — three sample units:',
  unitsSel.limit(3).map(function(f) { return ee.Feature(null, f.toDictionary()); }));
var _guard = {};
var _guardFields = ID_COLS.concat([SRC_AREA_FIELD]);
for (_i = 0; _i < _guardFields.length; _i++) {
  _guard[_guardFields[_i]] = unitsSel.filter(ee.Filter.notNull([_guardFields[_i]])).size();
}
print('Field guard — units with a NON-NULL value, per field (EVERY one MUST equal the unit count):',
  ee.Dictionary(_guard));

print('Number of units selected (RECORDED 343 for the full layer):', unitsSel.size());
print('Key uniqueness — units, distinct ' + KEY_FIELD + ', distinct ine_mun_id (all three MUST be '
    + 'equal; the panel and the boundary files join on ' + KEY_FIELD + '):',
  unitsSel.size(), unitsSel.aggregate_array(KEY_FIELD).distinct().size(),
  unitsSel.aggregate_array('ine_mun_id').distinct().size());
print('Departments matched, with unit counts (MUST be the departments in DEPTS — a misspelled one '
    + 'matches NOTHING; RECORDED for the full layer: La Paz 87, Santa Cruz 56, Cochabamba 48, '
    + 'Potosí 42, Oruro 35, Chuquisaca 29, Beni 20, Pando 15, Tarija 11):',
  unitsSel.aggregate_histogram(DEPT_FIELD));
print('Departments in DEPTS that matched NOTHING (MUST be [] — anything listed is a misspelling):',
  ee.List(DEPTS).removeAll(unitsAll.aggregate_array(DEPT_FIELD).distinct()));
print('Unit types (RECORDED for the full layer: municipality 336, indigenous_autonomy 4, tioc 3):',
  unitsSel.aggregate_histogram('unit_type'));
print('Geometry types (Polygon / MultiPolygon only — any other type contributes to no sum and ships '
    + 'an honest-looking blank):',
  unitsSel.map(function(f) { return f.set('gt', f.geometry().type()); }).aggregate_histogram('gt'));

// Two independent areas of the same polygons: the geodesic area Earth Engine computes from the
// geometry it will reduce over, and the QA'd equal-area figure the source shipped. They do NOT agree
// exactly, and the gap is itself a lesson. MEASURED 2026-12-01: Area_km2 runs +0.25 % to +0.41 %
// ABOVE AreaEA_km2 on every unit (+0.34 % in total), largest in the north, nearest the equator. That
// signature — always positive, smooth in latitude — matches Earth Engine integrating area on a SPHERE
// of Earth's mean radius while ESRI:102033 integrates on the WGS84 ELLIPSOID: at 10-23 S the sphere is
// 0.3-0.45 % larger. So prefer AreaEA_km2 for densities (README §6.7). A NEGATIVE value, or anything
// outside ~[+0.2 %, +0.6 %], is not this effect: it means the uploaded geometry is not the QA'd one.
var AREA_RATIO = regionsRaw.map(function(f) {
  var ea = ee.Number(f.get('AreaEA_km2'));
  return f.set('ar', ee.Number(f.get('Area_km2')).divide(ea.max(1e-9)).subtract(1));
});
print('Area check — min and max of (Area_km2 / AreaEA_km2 - 1) over all units (BOTH MUST lie in '
    + '~[+0.002, +0.006]; RECORDED +0.0025 / +0.0041 — the sphere-vs-ellipsoid gap, see the comment):',
  AREA_RATIO.aggregate_min('ar'), AREA_RATIO.aggregate_max('ar'));
print('Area totals, km^2 — geodesic, source equal-area (RECORDED 1,072,371.41 and 1,068,782.57):',
  regionsRaw.aggregate_sum('Area_km2'), regionsRaw.aggregate_sum('AreaEA_km2'));

// Population guard. Population is attached once and carried into every row, so a wrong output key
// would silently null out Population AND PWMean_NTL across the whole panel. Both numbers must be
// non-zero, and the total must be plausible for the geography. RECORDED for all 343 units under the
// default weight, and re-measured on this fork's print-only Run (2026-12-03): 343 non-null, total
// 12,326,588.92 on the native grid (12,318,542.30 on the VIIRS-like v2.x light grid) — 8.5 % above the
// 11,365,333 the 2024 census counted, because R2025A adjusts to a national total from another source
// (README §6.2).
print('Units with a NON-NULL Population (MUST equal the unit count above):',
  regionsAll.filter(ee.Filter.notNull(['Population'])).size());
print('Total population over all units (MUST be plausible for the selection, and not 0):',
  regionsAll.aggregate_sum('Population'));

// THE YEARLY POPULATION SERIES (VIIRS-like v2.0, CONFIG 1.7b). Its POP_YEAR table runs through popWeightFor(),
// a second copy of the weight chain; it MUST reproduce the panel's Population unit by unit, or the
// series and the fixed weight are not the same product. Only checked when the series is on (it costs
// one extra reduceRegions). The per-year totals are RECORDED behind RUN_PREVIEWS (ten reductions).
if (EXPORT_POP_SERIES && POP_SERIES_YEARS.indexOf(POP_YEAR) >= 0 && !REGIONS_ASSET && !POPDEN_ASSET) {
  print('Population series — max |rel diff| of its ' + POP_YEAR + ' row vs the panel Population, over '
      + 'all units (MUST be 0, or ~1e-15):',
    maxRelDiff(regionsLive.sort(KEY_FIELD).aggregate_array('Population'),
               popSeries.filter(ee.Filter.eq('year', POP_YEAR)).sort(KEY_FIELD)
                 .aggregate_array('Population')));
}
if (EXPORT_POP_SERIES && RUN_PREVIEWS) {
  print('Population series — total per year (RECORDED; R2025A is adjusted to national totals, so it '
      + 'moves smoothly):',
    ee.List(POP_SERIES_YEARS).map(function(y) {
      return ee.List([y, popSeries.filter(ee.Filter.eq('year', y)).aggregate_sum('Population')]);
    }));
}

// The small-unit probe. The smallest municipalities are the ones a grid or boundary-weighting mistake
// moves most (Tito Yupanqui is 12.9 km^2: 15.7 pixel-equivalents of this source's 30" grid, touching
// 29 whole pixels), and an average over 343 units hides them.
// Reduced on THREE units only, so it is cheap; through the frozen table once one is adopted.
var smallest = regionsRaw.sort('AreaEA_km2').limit(3);
var smallProbe = REGIONS_ASSET
  ? regionsAll.filter(ee.Filter.inList(KEY_FIELD, smallest.aggregate_array(KEY_FIELD)))
  : regionTableOn(smallest, popW, pwProj);
// RECORDED 2026-12-01 (the VIIRS-like v2, on its 15" light grid): Tito Yupanqui 12.9 km^2 -> 6,897.7
// people on 47.4 populated light cells; Nazacara de Pacajes 18.4 km^2 -> 750.9 on 47.2; Huatajata
// 19.5 km^2 -> 2,838.6 on 65.6. MEASURED 2026-12-02 (the VIIRS-like v3.0, native grid, its diagnostic
// D4): 7,396.0, 757.3 and 2,847.5 people — the native sums, which this fork's panel reproduces (same
// weight, same grid). Tito Yupanqui moves +7.2 %, consistent with the light grid averaging its lakeshore
// cells' density with the empty lake before the polygon was laid on them.
print('Small-unit probe — the three smallest units (Population and PopPixels MUST be > 0):',
  smallProbe.sort('AreaEA_km2').map(function(f) {
    return ee.Feature(null, {
      geo_id: f.get(KEY_FIELD), name: f.get(NAME_FIELD), AreaEA_km2: f.get('AreaEA_km2'),
      Population: f.get('Population'), PopPixels: f.get('PopPixels')
    });
  }));

// ---- v3.0 checks (the VIIRS-like v3.0's, plus this fork's; CONFIG 1.2b). Each turns a measurement
// rule into a MUST on every Run. ------------------------------------------------------------------
// (1) Every WorldPop year the time-varying weight reads sits on ONE grid — popAt() attaches the fixed
// weight's grid to all of them, which is exact only if this holds. Metadata only: no pixel is read.
print('WorldPop grids — distinct (CRS, transform) over the series years (MUST be exactly ONE):',
  ee.List(POP_SERIES_YEARS).map(function(y) {
    var ic = ee.ImageCollection(POP.id).filter(ee.Filter.eq('year', y));
    if (POP.country) { ic = ic.filter(ee.Filter.eq('country', POP.country)); }
    var p = ee.Image(ic.first()).projection();
    return ee.String(p.crs()).cat(' ').cat(ee.String(p.transform()));
  }).distinct());
// (2) This fork: the source holds whole, non-negative DIGITAL NUMBERS in every year of the span.
// Whole numbers by TYPE: every composite's band MUST have integer precision (metadata; no pixel read),
// so an integer threshold such as DN > 0 is exact. The RANGE in ONE reduction of all composites stacked
// as bands (toBands), over the study area's bounding box (which takes in slivers of the neighbouring
// countries): the lowest minimum MUST be >= 0; a maximum above 63 is the top-coding correction at work.
// MEASURED 2026-12-03 (all 343 units): precision int in all 33 years; lowest minimum 0; maxima 243 (1992),
// 640 (2012), 363 (2024) — and only 54 in 2009, the one year with no pixel in the top-coding range
// (DN >= 55). A per-year version of this print (66 separate reductions) ran for more than five minutes
// without finishing: stacking the years into one image is what makes it affordable on every Run.
var _units = regionsRaw.geometry(1000).bounds(1000);
print('DN checks — distinct band precision over the composites (MUST be ["int"]):',
  lights.map(function(img) {
    return img.set('t', ee.PixelType(ee.Dictionary(img.bandTypes()).get(LIGHTS.band)).precision());
  }).aggregate_array('t').distinct());
var _range = ee.Dictionary(lights.toBands().reduceRegion({reducer: ee.Reducer.minMax(), geometry: _units,
  crs: ntlProj, maxPixels: 1e10}));
var _rkeys = _range.keys();
print('DN checks — the lowest minimum over all ' + GRAIN.units + ' (MUST be >= 0), and the maximum of each '
    + GRAIN.unit + ' (RECORDED: above 63 is the top-coding correction):',
  _range.select(_rkeys.filter(ee.Filter.stringEndsWith('item', '_min'))).values().reduce(ee.Reducer.min()),
  _range.select(_rkeys.filter(ee.Filter.stringEndsWith('item', '_max'))));
// (2b) The strict threshold is applied: the dimmest strictly lit pixel of the latest year MUST exceed it.
if (STRICT_SET) {
  var _latest = ee.Image(lights.sort('system:time_start', false).first()).rename('r');
  print('Strict threshold — latest ' + GRAIN.unit + ': min DN among strictly lit pixels (MUST be > ' +
        LIT_THRESHOLD_STRICT + '):',
    _latest.updateMask(_latest.gt(LIT_THRESHOLD_STRICT)).reduceRegion({reducer: ee.Reducer.min(),
      geometry: _units, crs: ntlProj, maxPixels: 1e10}).get('r'));
}
// (4) The unit-type override touches exactly the units it lists (INE's official list; the VIIRS-like L24).
print('Unit types after the INE override (RECORDED v3.0: municipality 335, indigenous_autonomy 5, tioc 3) — '
    + 'units changed (MUST equal the ' + Object.keys(UNIT_TYPE_OVERRIDE).length + ' listed):',
  regionsRaw.aggregate_histogram('unit_type'),
  regionsRaw.filter(ee.Filter.inList('ine_mun_id', Object.keys(UNIT_TYPE_OVERRIDE))).size());

// Coverage: the span is REPORTED, not asserted, and any exclusion is stated out loud.
var firstDate = ee.Date(ee.Image(lights.first()).get('system:time_start'));
var lastDate  = ee.Date(ee.Image(lights.sort('system:time_start', false).first())
                          .get('system:time_start'));
print('Composites in panel (' + GRAIN.units + ') — MUST be > 0; a window that matches nothing '
    + 'turns every later print red with null-first() errors:', lights.size());
print('Span covered (first -> last ' + GRAIN.unit + '):',
  firstDate.format(GRAIN.dateFormat), lastDate.format(GRAIN.dateFormat));
print('Images EXCLUDED by EXCLUDE_IMAGES (expect 0 — see CONFIG 1.3):',
  lightsAll.size().subtract(lightsKept.size()), EXCLUDE_IMAGES);

// PERIOD UNIQUENESS. Chunk membership is matched by system:time_start VALUE, so two images sharing a
// timestamp would be reduced twice and, if they straddle a chunk boundary, land in TWO output files.
// NOAA's raw DMSP-OLS shares years across satellites and trips this (TRY IT #2: 12 images, 9 years);
// this asset holds one image per year (33 = 33).
var PERIOD_KEYS = lights.map(function(img) {
  return img.set('period_key', ee.Date(img.get('system:time_start')).format(GRAIN.dateFormat));
}).aggregate_array('period_key');
print('Period uniqueness — images vs distinct ' + GRAIN.units + ' (MUST be equal, or rows duplicate):',
  lights.size(), PERIOD_KEYS.distinct().size());

// Which years land in which export file — RECORD THIS: the file names carry only a chunk number.
// The per-chunk counts MUST sum to the total above, and the ranges must be contiguous.
print('Chunk manifest (chunk -> #' + GRAIN.units + ', first, last):',
  ee.List.sequence(0, N_TASKS - 1).map(function(i) {
    var c = chunkLights(i);
    var n = c.size();
    var span = ee.List(ee.Algorithms.If(n.gt(0),
      ee.List([ee.Date(ee.Image(c.first()).get('system:time_start')).format(GRAIN.dateFormat),
               ee.Date(ee.Image(c.sort('system:time_start', false).first())
                 .get('system:time_start')).format(GRAIN.dateFormat)]),
      ee.List(['EMPTY — lower N_CHUNKS', 'EMPTY'])));
    return ee.List([ee.Number(i).add(1), n]).cat(span);
  }));

// The manifest DISPLAYS the split; this asserts it. The two chunk invariants — sizes sum to the total,
// and the distinct periods across all chunks equal the total — catch both a gap and an overlap,
// either of which would silently duplicate or drop unit-year rows across files.
var CHUNK_UNION = ee.List.sequence(0, N_TASKS - 1)
  .map(function(i) { return chunkSlice(i); })
  .flatten();
print('Chunk invariants — total years, chunk sizes summed, distinct years across chunks '
    + '(all three MUST be equal):',
  N_PERIODS, CHUNK_UNION.size(), CHUNK_UNION.distinct().size());

// ================================
// 6️⃣ Map — see the data before you trust a number
// ================================
// Drawn on every Run. Map layers are cheap in a way reductions are not: tiles render lazily, only for
// what you look at, and nothing here is a zonal statistic. The population layer is the exception —
// it re-runs the resample for every tile it draws — so it is off in the layer list by default.
var visNTL = {min: 0, max: LIGHTS.visMax,
  palette: ['#000004', '#3b0f70', '#8c2981', '#de4968', '#fe9f6d', '#fcfdbf']};
var visPop = {min: 0, max: MAP_POP_MAX,
  palette: ['#0d1117', '#0b3d91', '#1f6feb', '#58c4ff', '#d7f2ff']};

var latestImg = ee.Image(lights.sort('system:time_start', false).first());
// ee.Image() with no argument is fully MASKED, so paint() writes only the boundary pixels and the
// rest stays transparent — the standard Earth Engine outline recipe.
var outline = ee.Image().byte().paint({featureCollection: unitsSel, color: 1, width: 1});

// Every layer clips to the uploaded units, NOT to the region table: the table is a reduceRegions, and
// using it here would drag a full zonal reduction into the rendering of every map tile. Clipping to
// the units also shows the lakes and salt flats as holes — no unit owns them, so no row counts them.
Map.setOptions('HYBRID');
Map.addLayer(latestImg.clipToCollection(unitsSel), visNTL,
  'Lights — latest ' + GRAIN.unit + ' (' + LIGHTS.units + ')');
// pixelArea() resolves in the projection of the request that CONSUMES it — for the reductions that is
// the light grid, but for a map tile it is the DISPLAY projection, so the rendered / Inspector values
// here are people per display pixel and match the label only near native zoom. The reductions are
// unaffected; only this layer's numbers are zoom-dependent.
Map.addLayer(pop500.clipToCollection(unitsSel), visPop,
  'Population weight (people per display pixel; per light cell only at native zoom)',
  MAP_POP_SHOWN);
Map.addLayer(outline, {palette: ['#22d3ee']}, 'Municipal outlines (' + BOUNDARY_SLUG + ')');
if (MAP_CENTER) { Map.setCenter(MAP_CENTER[0], MAP_CENTER[1], MAP_CENTER[2]); }
else            { Map.centerObject(unitsSel); }

// ================================
// 7️⃣ The per-period zonal reduction — where the three measures are DEFINED
// ================================
// One function, applied to every year. perPeriod(img) takes one composite and returns one row per
// unit; lightsSubset.map(perPeriod) applies it across a chunk; .flatten() stacks the results into
// the long panel. That is the whole panel construction, and it is worth pausing on: you never write a
// loop over years, and you never write a loop over municipalities.
//
// TWO REDUCTIONS PER YEAR (since the VIIRS-like v3.0), on two grids (CONFIG 1.2b). The LIGHT grid carries the light
// measures; the NATIVE population grid carries the population-weighted means. The second reduction
// takes the first one's output as its `collection`, and reduceRegions carries input properties
// through, so one row holds both without a join.
//   pos      = the composite masked to > 0: ALL positive light. Its sum is Sum_NTL (and, times pixel
//              area, SumArea_NTL). Below-threshold light measurably predicts electricity, assets and
//              population (measured in the VIIRS-like AUDIT §6.5, PR1), so the totals keep it.
//   lit      = the composite masked to > LIT_THRESHOLD. The mask is not quality control, it is the
//              DEFINITION of "lit land": N_Lit, N_LitW, SumLit_NTL and Mean_NTL describe lit pixels and
//              nothing else, with ONE definition in every year (here DN > 0; the VIIRS-like panel's
//              0.4 nW rule is its AUDIT P7).
//   raw      = the composite AS IT ARRIVES, masked wherever there was no valid observation. Its
//              count is N_Valid, and N_Valid is what licenses an honest zero (below).
//   pwnum    = weight x max(DN, 0), unmasked to 0, so every POPULATED cell contributes — bright
//              or dark — and the weighted mean's numerator has exactly its denominator's footprint. On
//              the native grid each 3" population cell takes the DN of the light pixel holding it.
//   pwobs    = the population that HAD a valid observation, so PWObsShare can say how much of the
//              unit's population the year actually saw.
//   tvnum/tvden = the same with THAT YEAR's WorldPop raster (zero where none exists) -> PWMeanTV_NTL.
//   omitted  = the fixed weighted mean's DENOMINATOR. Population is time-invariant and was computed once.
//
// The consequence is the most important sentence in this file. Mean_NTL and PWMean_NTL are both
// averages of the light value (DN), in the same units, over DIFFERENT SUPPORTS with DIFFERENT DENOMINATORS.
// Mean_NTL describes the LAND that is lit. PWMean_NTL describes the PEOPLE. A municipality can rise on
// one and fall on the other in the same year and neither number is wrong. README §5 is when to use
// which; N_Lit is exported so the denominator behind Mean_NTL is always visible.

// Coerce a possibly-null reducer output to 0 — for ARITHMETIC only. Reported values keep their nulls.
function num(x) {
  return ee.Number(ee.Algorithms.If(ee.Algorithms.IsEqual(x, null), 0, x));
}

// One combined reducer => one reduceRegions per year on the light grid. With sharedInputs the sum AND
// the count are computed for every band in the stack, in one pass.
// MEASURED (2026-08-08, live API probe in this repo): in a weighted reduction `sum` is
// COVERAGE-WEIGHTED — a pixel 30 % inside the polygon contributes 0.3 of its value — while `count` is
// an INTEGER cardinality of the weight > 0 pixels. So N_Lit / N_Valid are whole numbers, and the
// VIIRS-like v1.0's Mean_NTL = lit_sum / lit_count divided a weighted sum by a whole count — low by 4 %
// at the median and by > 20 % in 6 % of lit unit-years (its AUDIT.md A3). Since its v2.0 it divides by litw_sum, the
// coverage-weighted count from the litw band in reducePeriod (README §5.1; EXERCISES E2 and E4).
// ALSO MEASURED (same date): a band with ZERO valid pixels returns 0 — not null — for both outputs,
// in single- and multi-band reduceRegions alike; the honest blanks in this panel come from the
// If()-licensing in perPeriod, never from the reducer.
// NAMING (measured 2026-12-02, the VIIRS-like AUDIT §6 probe P9a): the native-grid reduction uses ONE plain reducer on
// a multi-band image, and such a reduction names its outputs by BAND ('pwnum'), not '<band>_sum'.
var REDUCER = ee.Reducer.sum().combine(ee.Reducer.count(), '', true);

// The identifier columns of one output row. This client-side loop runs ONCE, when the graph is built.
function idProps(f) {
  var p = {};
  for (var k = 0; k < FIELD_MAP.length; k++) { p[FIELD_MAP[k][0]] = f.get(FIELD_MAP[k][1]); }
  return p;
}

// Stage 1 — the reductions themselves, returned UNINTERPRETED. Kept separate so the previews can read
// the raw reducer keys, which stage 2 does not carry into the panel.
function reducePeriod(img, coll) {
  var raw = img.rename('raw');
  var year = ee.Date(img.get('system:time_start')).get('year');

  var pos = raw.updateMask(raw.gt(0)).rename('pos');
  var lit = raw.updateMask(raw.gt(LIT_THRESHOLD)).rename('lit');
  // TRY IT #10: replace `raw.gt(LIT_THRESHOLD)` with `raw.gte(0)` above AND `rv.gt(LIT_THRESHOLD)` with
  // `rv.gte(0)` in the sub-grid block below; Run (CLASS_MODE = true, CLASS_CHART_Y = 'Mean_NTL'). Mean_NTL
  // collapses (La Paz 2013: 53.2 -> 7.8): every observed pixel counts as lit. Sum_NTL and PWMean_NTL do not move.

  // unmask(0, false) — the SECOND argument matters. The default (true) fills only inside the image's
  // own footprint, so a composite that did not cover the whole study area would leave the numerator
  // masked where the denominator still counts people, biasing PWMean_NTL down with no error at all.
  var ntlPos = raw.max(0).unmask(0, false);
  // TRY IT #11: drop `.max(0)`; Run with CLASS_MODE = true, START = '1992-01-01', END = '1994-01-01'.
  // NOTHING moves, bit for bit: this asset has no negative pixel in Bolivia in ANY year (measured min 0).
  // The clamp guards sources whose background goes negative; idle on your data, it still earns its line.

  // THREE COVERAGE-CONSISTENT BANDS (the VIIRS-like v2.0, its AUDIT.md finding A3). The reducer's `sum`
  // weights a border pixel by the share of it inside the unit, but its `count` counts that pixel WHOLE.
  // Its v1 divided the one by the other, so every unit's mean was biased LOW by its border share: MEASURED
  // on that delivered v1 panel (15" pixels), N_Valid exceeds the unit's coverage-equivalent pixel number by 4.6 % at the
  // median and by up to 44 % (Puerto Pérez; Tito Yupanqui 42 %). Summing a constant 1 under the same
  // mask gives the COVERAGE-WEIGHTED pixel count, so the mean and the lit share are ratios of like with like.
  //   litw     1 on every lit pixel        -> litw_sum   = N_LitW, the coverage-weighted lit count
  //   validw   1 on every observed pixel   -> validw_sum = N_ValidW, the coverage-weighted valid count
  //   posArea  DN x pixel area (km^2) on every positive pixel -> SumArea_NTL. Pixels on this
  //            30-arc-second grid shrink with latitude (~6 % from Pando to Tarija), so Sum_NTL — a sum
  //            of PIXEL VALUES — slightly overstates southern units in a LEVEL comparison; SumArea_NTL is
  //            the area-scaled total (DN x km^2). Growth rates are unaffected: a
  //            unit's pixels never change size. pixelArea() resolves in the request projection, which
  //            is the pinned light grid, so this is the native pixel's true area.
  var litw    = lit.multiply(0).add(1).rename('litw');        // keeps lit's mask
  var validw  = raw.multiply(0).add(1).rename('validw');      // keeps raw's mask
  var posArea = pos.multiply(ee.Image.pixelArea().divide(1e6)).rename('posArea');
  // TRY IT #12: set CLASS_CHART_Y = 'N_LitW' (1.5) and Run (CLASS_MODE = true): the lit area JUMPS into 2014,
  // the first VIIRS-derived year (Potosí 230 -> 437 pixel-equivalents, +90 %; El Alto, lit wall to wall, 332 ->
  // 327). Nationally total light moves +0.2 % at the switch: what changes is WHERE it is (README §6.1).

  var stack = pos.addBands(posArea).addBands(lit).addBands(raw).addBands(litw).addBands(validw);
  // This fork: the pixels above DN 63 (the top-coding correction) and, once PT1 has chosen it, the
  // strictly lit pixels. The light grid gives their WHOLE-pixel counts (N_Gt63, N_LitT).
  var gt63 = raw.updateMask(raw.gt(63)).rename('gt63');
  stack = stack.addBands(gt63);
  // TRY IT #13: set CLASS_CHART_Y = 'N_Gt63' (1.5) and Run (CLASS_MODE = true): whole pixels ABOVE 63, which raw
  // DMSP cannot record (TRY IT #2). Santa Cruz: 117 in 2013, 246 in 2014, 326 in 2024; Trinidad: none in any
  // year. Only the brightest cores carry the top-coding fix, and the switch doubles them in Santa Cruz.
  if (STRICT_SET) {
    var litT = raw.updateMask(raw.gt(LIT_THRESHOLD_STRICT)).rename('litT');
    stack = stack.addBands(litT).addBands(litT.multiply(0).add(1).rename('litTw'));
  }
  var popT  = popAt(year);                                     // that year's weight, 0 if none
  if (PW_GRID === 'light') {
    // The v2 route: everything on the light grid, the weights moved there by the round trip in 4️⃣.
    var popTL = toCount(popT.divide(ee.Image.pixelArea())
      .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096}).reproject(ntlProj));
    stack = stack.addBands(popW.multiply(ntlPos).rename('pwnum'))
                 .addBands(popW.multiply(raw.mask()).rename('pwobs'))
                 .addBands(popTL.multiply(ntlPos).rename('tvnum'))
                 .addBands(popTL.rename('tvden'));
  }
  var lightOut = stack.reduceRegions({
    collection: coll || regions,   // the panel's units, or a small probe set (Verify on Run)
    reducer: REDUCER,
    crs: ntlProj,                // PINNED: the light grid's own Projection, and NO metre scale
    tileScale: TILE_SCALE
  });
  if (PW_GRID === 'light') { return lightOut; }

  // The native grid. ntlPos and the observation mask are read by NEAREST NEIGHBOUR onto WorldPop's 3"
  // grid — each population cell gets the DN of the light pixel holding it — and the coverage
  // weights are now those of 93 m cells, so a border light pixel's light goes to the side its people
  // live on. One plain reducer: the outputs are named after the bands.
  var rn = ntlPos.reproject(ntlProj);
  var nat = popW.multiply(rn).rename('pwnum')
    .addBands(popW.multiply(raw.mask().reproject(ntlProj)).rename('pwobs'))
    .addBands(popT.multiply(rn).rename('tvnum'))
    .addBands(popT.rename('tvden'));
  if (LIGHT_SUBGRID) {
    // Each 93 m cell carries its light pixel's value x (its own area / the light pixel's area), so the
    // cells of one light pixel add back to that pixel, and a unit takes exactly the cells it covers.
    var frac = ee.Image.pixelArea().divide(ee.Image.pixelArea().reproject(ntlProj));
    var rv   = raw.reproject(ntlProj);
    var isPos = rv.gt(0), isLit = rv.gt(LIT_THRESHOLD), isObs = raw.mask().reproject(ntlProj);
    nat = nat.addBands(rv.multiply(isPos).multiply(frac).rename('posS'))
             .addBands(rv.multiply(isPos).multiply(ee.Image.pixelArea().divide(1e6)).rename('posAreaS'))
             .addBands(rv.multiply(isLit).multiply(frac).rename('litS'))
             .addBands(isLit.multiply(frac).rename('litwS'))
             .addBands(isObs.multiply(frac).rename('validwS'))
             .addBands(rv.multiply(rv.gt(63)).multiply(frac).rename('gt63S'));
    if (STRICT_SET) {
      var isLitT = rv.gt(LIT_THRESHOLD_STRICT);
      nat = nat.addBands(rv.multiply(isLitT).multiply(frac).rename('litTS'))
               .addBands(isLitT.multiply(frac).rename('litTwS'));
    }
  }
  return nat.reduceRegions({
    collection: lightOut,        // carries every light-grid output through to the same row
    reducer: ee.Reducer.sum(),
    crs: popProj,                // PINNED: WorldPop's own Projection, and NO metre scale
    tileScale: TILE_SCALE
  });
}

// Stage 2 — turn one year's reduction into one panel row per unit.
function perPeriod(img, coll) {
  var d = ee.Date(img.get('system:time_start'));
  var native = (PW_GRID === 'native');
  return reducePeriod(img, coll).map(function(f) {
    var posSumRaw   = f.get('pos_sum');       // 0 when fully masked (measured) — see the rule below
    var litSumRaw   = f.get('lit_sum');
    var litCountRaw = f.get('lit_count');
    var validRaw    = f.get('raw_count');     // N_Valid: pixels that HAD an observation
    var popRaw      = f.get('Population');    // carried through from the region table

    var posSum    = num(posSumRaw);
    var litSum    = num(litSumRaw);
    var litCount  = num(litCountRaw);
    var nValid    = num(validRaw);
    var pxSum     = num(f.get(native ? 'pwnum' : 'pwnum_sum'));
    var popObsSum = num(f.get(native ? 'pwobs' : 'pwobs_sum'));
    var tvNum     = num(f.get(native ? 'tvnum' : 'tvnum_sum'));
    var tvDen     = num(f.get(native ? 'tvden' : 'tvden_sum'));
    var popSum    = num(popRaw);
    var litW      = num(f.get('litw_sum'));      // coverage-weighted lit pixels (fractional at borders)
    var validW    = num(f.get('validw_sum'));    // coverage-weighted observed pixels
    var posAreaS  = num(f.get('posArea_sum'));   // DN x km^2, summed over positive pixels
    // This fork: the above-63 and strict-threshold quantities.
    var gt63CountRaw = f.get('gt63_count');             // whole light pixels above DN 63
    var gt63Sum      = num(f.get('gt63_sum'));
    var litTCountRaw = STRICT_SET ? f.get('litT_count') : null;
    var litTCount    = num(litTCountRaw);
    var litTSum      = num(f.get('litT_sum'));
    var litTW        = num(f.get('litTw_sum'));
    if (LIGHT_SUBGRID && native) {               // the same quantities, on the 93 m sub-grid
      posSum = num(f.get('posS')); posAreaS = num(f.get('posAreaS')); litSum = num(f.get('litS'));
      litW = num(f.get('litwS')); validW = num(f.get('validwS'));
      gt63Sum = num(f.get('gt63S'));
      if (STRICT_SET) { litTSum = num(f.get('litTS')); litTW = num(f.get('litTwS')); }
    }

    // THE LICENSING RULE. MEASURED 2026-08-08 (fully-masked-band probe): reduceRegions returns 0 —
    // not null — for both sum and count of a band with no valid pixel. So a fully masked unit and a
    // fully dark one produce BYTE-IDENTICAL reducer outputs, the raw 0 would claim darkness in a year
    // nobody looked, and the If() below is the ONLY thing that separates them (the reducer never
    // will). N_Valid is what tells them apart:
    //   N_Valid = 0             -> no observation at all  -> blank
    //   N_Valid > 0, N_Lit = 0  -> observed, and dark      -> an honest 0
    var sumNTL    = ee.Algorithms.If(nValid.gt(0), posSum, null);
    var sumArea   = ee.Algorithms.If(nValid.gt(0), posAreaS, null);
    var sumLit    = ee.Algorithms.If(nValid.gt(0), litSum, null);
    // The mean over lit land divides the coverage-weighted lit sum by the COVERAGE-WEIGHTED lit count.
    // litCount (whole light pixels) and litW (93 m sub-grid) almost always agree on zero, but not
    // always: MEASURED on the delivered panel (2026-12-03), in 15 unit-years the sub-grid holds a lit
    // sliver (at most 0.038 pixel-equivalents) that no whole lit pixel touches, and the mean is then blank.
    var meanNTL   = ee.Algorithms.If(litCount.gt(0), litSum.divide(litW.max(1e-12)), null);
    // Likewise the weighted mean is undefined when NO populated pixel was observed. Without this
    // guard it would report a confident 0 — an affirmative claim that the average resident saw no
    // light, in a year when nothing was looked at.
    var pwMeanNTL = ee.Algorithms.If(popSum.gt(0).and(popObsSum.gt(0)),
                                     pxSum.divide(popSum.max(1e-12)), null);
    var obsShare  = ee.Algorithms.If(popSum.gt(0), popObsSum.divide(popSum.max(1e-12)), null);
    // The time-varying mean exists only in years with a weight raster (tvDen > 0), and only if asked.
    var pwTV      = PW_TIMEVARYING
      ? ee.Algorithms.If(tvDen.gt(0), tvNum.divide(tvDen.max(1e-12)), null) : null;

    var props = idProps(f);
    props.year = d.get('year');
    if (GRAIN.hasMonth) { props.month = d.get('month'); }   // no blank column at annual grain
    props.date       = d.format(GRAIN.dateFormat);
    props.Sum_NTL    = sumNTL;
    props.Mean_NTL   = meanNTL;
    props.PWMean_NTL = pwMeanNTL;
    props.N_Lit      = litCountRaw;
    props.N_Valid    = validRaw;
    props.PWObsShare = obsShare;
    props.Population = popRaw;       // honest null, never a coerced 0
    props.Area_km2   = f.get('Area_km2');
    props.AreaEA_km2 = f.get('AreaEA_km2');
    props.SumArea_NTL = sumArea;
    // The coverage-weighted counts carry the same licence as N_Valid: blank only if nothing was observed.
    props.N_LitW     = ee.Algorithms.If(nValid.gt(0), litW, null);
    props.N_ValidW   = ee.Algorithms.If(nValid.gt(0), validW, null);
    props.SumLit_NTL = sumLit;
    props.PWMeanTV_NTL = pwTV;
    // This fork's columns, under the same licences as their twins (N_Lit, N_LitW, Mean_NTL,
    // SumLit_NTL): blank when nothing was observed, and the strict set blank until PT1 sets it.
    props.N_LitT       = STRICT_SET ? litTCountRaw : null;
    props.N_LitTW      = STRICT_SET ? ee.Algorithms.If(nValid.gt(0), litTW, null) : null;
    props.Mean_NTL_T   = STRICT_SET ? ee.Algorithms.If(litTCount.gt(0), litTSum.divide(litTW.max(1e-12)), null)
                                    : null;
    props.SumLit_NTL_T = STRICT_SET ? ee.Algorithms.If(nValid.gt(0), litTSum, null) : null;
    props.N_Gt63       = gt63CountRaw;
    props.SumGt63_NTL  = ee.Algorithms.If(nValid.gt(0), gt63Sum, null);
    return ee.Feature(null, props);  // null geometry -> a plain table row
  });
}

// Panel: stack every unit-year of a PERIOD SUBSET into one long-format FeatureCollection.
// No mapper factory is needed when chunking by TIME: the periods ARE the collection being mapped, so
// filtering them genuinely removes work and perPeriod can stay a plain function closing over
// `regions`. (The world siblings chunk by REGION instead, and there a factory is required.)
function buildPanel(lightsSubset) {
  return ee.FeatureCollection(lightsSubset.map(perPeriod)).flatten();
}

// v3.0 check (3) of Verify on Run, placed here because it needs the reduction defined above: in the fixed
// weight's own year the time-varying mean IS the fixed one — same raster, same grid.
// Checked on the three smallest units (cheap). MUST be 0 (or ~1e-15) whenever POP_YEAR is in the span.
if (PW_TIMEVARYING) {
  var _yImg = ee.Image(lightsKept.filter(ee.Filter.calendarRange(POP_YEAR, POP_YEAR, 'year')).first());
  var _probeRows = perPeriod(_yImg, regionTableOn(smallest, popW, pwProj));
  print('Time-varying vs fixed weight in ' + POP_YEAR + ' — max |PWMeanTV_NTL - PWMean_NTL| on the three '
      + 'smallest units (MUST be ~0):',
    _probeRows.map(function(f) {
      return f.set('dtv', ee.Number(f.get('PWMeanTV_NTL')).subtract(ee.Number(f.get('PWMean_NTL'))).abs());
    }).aggregate_max('dtv'));
}

// ================================
// 8️⃣ Previews & diagnostics (OFF by default — these are full-scale reductions)
// ================================
// The cost model here is counter-intuitive and worth internalising: `.limit(10)` runs AFTER the
// reduce, so a "preview of ten rows" costs a full reduction over every unit. In a lazy server-side
// graph the cost of an operation is not where it appears in your code.
if (RUN_PREVIEWS) {
  print('Preview — first ' + GRAIN.unit + ', first 10 unit-years:',
    perPeriod(ee.Image(lights.first())).limit(10));

  print('Preview — latest ' + GRAIN.unit + ':',
    perPeriod(ee.Image(lights.sort('system:time_start', false).first())).limit(400));

  // SUPPORT GATE. The weighted mean divides a per-year numerator built from pop500 by a Population
  // taken from the region table. Both must come off the SAME raster, on the SAME grid, or the ratio is
  // a ratio of two different things — the exact failure that adopting an optimisation asset (or
  // editing one reduction and not the other) can introduce. So reduce the weight raster afresh over
  // every unit and compare its total with the table's Population, as a relative difference.
  // (The original gate compared populated-pixel COUNTS; under the zero-fill in 4️⃣ those are equal by
  // construction, so the comparison moved to the totals.)
  // NOTE the output key: ONE band with ONE plain (non-combined) reducer is keyed by the REDUCER —
  // 'sum' — not by the band name (measured on live Runs in this repo, 2026-08-09).
  var probeWeights = popW.rename('pop').reduceRegions({
    collection: regionsAll, reducer: ee.Reducer.sum(),
    crs: pwProj, tileScale: TILE_SCALE
  });
  print('Support gate — max |weight total / table Population - 1| over all units (MUST be ~0; a '
      + 'drift means the weights and Population came off different rasters):',
    probeWeights.map(function(f) {
      var w = ee.Number(f.get('sum'));
      var p = ee.Number(f.get('Population'));
      return f.set('supportGap', w.subtract(p).abs().divide(p.max(1e-9)));
    }).aggregate_max('supportGap'));
}

// ================================
// 9️⃣ Boundaries (GeoJSON + Shapefile) — geometry + the fixed areas & population
// ================================
// You already hold this layer as a file, so why export it? Because the exported copy carries the
// Population and the geodesic area THIS panel used, attached to the geometry THIS panel reduced over
// — one join on geo_id puts a panel year on a map in QGIS or GeoDa.
//
// polygonize() keeps only the polygonal parts of a geometry. The geometry-type print in "Verify on
// Run" says whether this layer needs it at all (an uploaded Shapefile is Polygon / MultiPolygon by
// construction); it stays because a GeometryCollection with stray line or point parts makes OGR-based
// readers (GeoDa, some QGIS builds) reject the WHOLE layer as "line data", and the only test of a
// file format is opening the file in the tool you meant to use.
function polygonize(geom) {
  geom = ee.Geometry(geom);
  var perPart = geom.geometries().map(function(g) {
    g = ee.Geometry(g);
    var t = g.type();
    return ee.List(ee.Algorithms.If(t.equals('Polygon'),      ee.List([g.coordinates()]),
             ee.Algorithms.If(t.equals('MultiPolygon'),        g.coordinates(),
               ee.List([]))));                                 // drop LineString / Point parts
  });
  var polyCoords = ee.List(perPart.iterate(function(l, acc) {
    return ee.List(acc).cat(ee.List(l));
  }, ee.List([])));
  return ee.Geometry.MultiPolygon(polyCoords, null, false);    // planar coords for a clean export
}

// `regionsAll` already carries Population and both areas, so the boundary layer needs NO reduction of
// its own — it is the same table with cleaned geometry. polygonize leaves the statistics untouched
// (line parts have zero area), so it is applied only to the exported geometry.
var boundaries = regionsAll.map(function(f) {
  return ee.Feature(polygonize(f.geometry()), idProps(f))
    .set('Population', f.get('Population'))
    .set('Area_km2',   f.get('Area_km2'))
    .set('AreaEA_km2', f.get('AreaEA_km2'));
});

// polygonize() has silent failure modes — a NESTED GeometryCollection falls through both branches and
// its polygons are dropped — and each changes the area enormously, so one number catches them.
// Geodesic and planar area integration differ slightly, so expect a small residual rather than 0.
//
// The gate runs on the geometry the export will actually read, fetched where it is cheap: the live
// uploaded features inline, or the frozen table once REGIONS_ASSET is adopted (a toAsset round trip
// can re-nest a geometry into exactly the form polygonize() drops, so post-adoption the asset is the
// object that must pass). It does NOT run on `boundaries`, which descends from a reduceRegions —
// gating there would make this always-on print pay for the whole population reduction a second time.
print('Geometry gate — max |rel diff| polygonized area vs geodesic Area_km2 (MUST be ~0; RECORDED '
    + '1.2e-11 — anything above ~1e-9 means polygonize dropped or redrew a part):',
  (REGIONS_ASSET ? regionsAll : regionsRaw).map(function(f) {
    var stored = ee.Number(f.get('Area_km2'));
    return f.set('d', polygonize(f.geometry()).area(AREA_MAXERR).divide(1e6)
      .subtract(stored).abs().divide(stored.abs().max(1e-9)));
  }).aggregate_max('d'));

// ================================
// 🔟 Outputs — export tasks, OR the classroom panel
// ================================
// One fork, not N guards. When this Run is a class demo, a verification Run or an asset-build Run,
// the Export calls are not merely skipped — they are unreachable.
if (QUEUE_EXPORTS) {
  // One task per chunk, suffixed _c01, _c02, ... (zero-padded so they sort). Each reduces ONLY its
  // own block of years, so a failure costs one chunk and re-runs alone. Concatenate the CSVs after
  // download (they share one header); the chunk manifest says which years are in which file. With
  // one task the suffix is dropped and this is a single CSV. If N_CHUNKS exceeds the year count
  // the surplus tasks still queue and export a header-only CSV each — the manifest names them
  // ('EMPTY — lower N_CHUNKS'); read it before starting anything.
  for (var i = 0; i < N_TASKS; i++) {
    var tag  = (N_TASKS === 1) ? '' : ('_c' + (i < 9 ? '0' : '') + (i + 1));
    var name = CSV_PREFIX + tag;
    Export.table.toDrive({
      collection: buildPanel(chunkLights(i)),
      description: taskName(name),
      folder: DRIVE_FOLDER,
      fileNamePrefix: name,
      fileFormat: 'CSV',
      selectors: OUT_COLS
    });
  }

  // Boundaries in two formats: GeoJSON (web / general use) and Shapefile (GeoDa's native format — a
  // .shp declares its geometry type in the header, so it opens regardless of OGR's type-guessing).
  // All field names are <= 10 characters, so none is truncated in the .dbf.
  //
  // THE GeoJSON SELECTORS MUST NAME '.geo'. MEASURED 2026-12-01 on this script's first delivery: with
  // selectors = GEO_COLS alone, the GeoJSON came back with "geometry": null on ALL 343 features (92 KB),
  // while the Shapefile written from the SAME collection with the SAME selectors carried full geometry
  // (3.1 MB; areas reproduce AreaEA_km2 to 3e-5). The Shapefile writer always writes shapes; the GeoJSON
  // writer treats the geometry as the '.geo' column and drops it unless it is selected — silently.
  // ALSO MEASURED: the Shapefile's .cpg says UTF-8 but its .dbf is LATIN-1 (accented names), so read it
  // with an explicit encoding (geopandas: encoding='latin1'); the GeoJSON is proper UTF-8.
  if (EXPORT_SHARED) {
  Export.table.toDrive({
    collection: boundaries,
    description: taskName(GEO_PREFIX),
    folder: DRIVE_FOLDER,
    fileNamePrefix: GEO_PREFIX,
    fileFormat: 'GeoJSON',
    selectors: GEO_COLS.concat(['.geo'])
  });
  Export.table.toDrive({
    collection: boundaries,
    description: taskName(GEO_PREFIX + '_shp'),
    folder: DRIVE_FOLDER,
    fileNamePrefix: GEO_PREFIX,
    fileFormat: 'SHP',
    selectors: GEO_COLS
  });
  // VIIRS-like v2.0 — the yearly population series (CONFIG 1.7b): one long CSV, unit x year, separate from the
  // panel because it is a different product (a population, not a light measure) with its own span.
  }
  if (EXPORT_SHARED && EXPORT_POP_SERIES) {
    Export.table.toDrive({
      collection: popSeries,
      description: taskName(POPSERIES_PREFIX),
      folder: DRIVE_FOLDER,
      fileNamePrefix: POPSERIES_PREFIX,
      fileFormat: 'CSV',
      selectors: POPSERIES_COLS
    });
  }
  print('EXPORTS QUEUED: ' + N_TASKS + ' panel task(s)' +
        (EXPORT_SHARED ? (', two boundary tasks' + (EXPORT_POP_SERIES ? ' and one population-series task' : ''))
                       : ' (the shared boundary and population files are copied, not exported: EXPORT_SHARED)') +
        '. Nothing runs until you start them in the Tasks tab, and starting them spends the project\'s '
      + 'compute quota.');

} else if (CLASS_MODE) {
  var classPanel = buildPanel(lights);
  print('CLASS_MODE — rows in this panel (' + UNIT_LABEL + ' x ' + GRAIN.unit + '):', classPanel.size());
  print('CLASS_MODE — the panel:', classPanel.limit(500));
  // ui.Chart infers each column's TYPE from the first data row and throws "unable to guess column
  // type" if that cell is null. This panel writes honest nulls, so the default y is PWMean_NTL (null
  // only where nothing populated was observed) over the most recent, best-observed years. If a chart
  // ever throws, that is the cause — build an explicit {cols, rows} DataTable instead.
  // Series on the unit NAME. Names repeat across departments (San Pedro x3, El Puente, Santa Rosa …),
  // and two same-named units would merge into one line; with CLASS_UNITS = 8 most-populous units that
  // does not happen, and real analysis joins on geo_id, never on names.
  print(ui.Chart.feature.groups({
      features: classPanel,
      xProperty: 'date',
      yProperty: CLASS_CHART_Y,
      seriesProperty: NAME_FIELD
    }).setChartType('LineChart')
      .setOptions({
        title: CLASS_CHART_Y + ' by ' + UNIT_LABEL + ' (' + LIGHTS.units + ')',
        hAxis: {title: GRAIN.unit}, vAxis: {title: CLASS_CHART_Y},
        interpolateNulls: false, pointSize: 3
      }));
  print('CLASS_MODE is ON: the span is the last ' + CLASS_PERIODS + ' ' + GRAIN.units + ', the panel '
      + 'covers the ' + (CLASS_UNITS || 'all') + ' most populous ' + UNIT_LABEL + ' units, and NO '
      + 'export task was queued. Set CLASS_MODE = false to produce data.');

} else {
  print('EXPORTS SUPPRESSED — this is a verification or asset-build Run (VERIFY_ASSETS / '
      + 'EXPORT_POPDEN / EXPORT_REGIONS is on), or LIT_THRESHOLD_STRICT is not set yet (it is '
      + (STRICT_SET ? 'set' : 'NOT set') + '). Read the gates below, clear those flags, then re-Run '
      + 'to queue the delivery tasks. Do NOT deliver a panel built on an unverified asset. '
      + '(CLASS_MODE = false + VERIFY_ASSETS = true is also the way to see the full delivery '
      + 'manifest without queueing anything — EXERCISES E5 uses exactly this.)');
}

// ================================
// ⚙️ ADVANCED APPENDIX — materialising the two time-invariant inputs (OFF by default; see CONFIG 1.9)
// ================================
// Nothing in this appendix runs unless you turn a flag on in 1.9 — and NOTHING in it runs under
// CLASS_MODE, whatever the flags say: every block below carries !CLASS_MODE, because the header's
// promise that a class Run queues no export task at all must hold even when a teacher forgets an
// asset-build flag from a previous session. The main pipeline above is complete and correct
// without this appendix. Read README §4.5 first: the lesson here is that an optimisation
// you cannot falsify is not an optimisation, it is a risk. A grid mismatch does not raise an error —
// it shifts every Population and every PWMean_NTL by a constant factor. Hence the gates.

// Max |relative difference| between two aligned lists of per-unit values. ee.List.zip truncates to
// the shorter list, so an unequal length would silently compare only the overlap and could "pass".
function maxRelDiff(listA, listB) {
  var a = ee.List(listA), b = ee.List(listB);
  return ee.Algorithms.If(a.size().eq(b.size()),
    ee.Number(a.zip(b).map(function(p) {
      var x = ee.Number(ee.List(p).get(0));
      var y = ee.Number(ee.List(p).get(1));
      // The denominator is floored so a zero cannot divide. Below that floor this is an ABSOLUTE
      // difference, not a relative one — irrelevant for populations, real for near-empty units.
      return x.subtract(y).abs().divide(x.abs().max(y.abs()).max(1e-9));
    }).reduce(ee.Reducer.max())),
    ee.String('LENGTH MISMATCH — GATE INVALID'));
}

if (!CLASS_MODE && VERIFY_ASSETS && POPDEN_ASSET) {
  // A1 — the density asset must reproduce the inline chain's Population. Both reductions are pinned
  // to the light grid, which is the asset's BASE level (it was written with that crs + crsTransform),
  // so no pyramid is consulted and — because the stored density is zero-filled, not masked — no
  // fractional mask was quantised either. The only expected difference is float noise.
  var popInlineList = regionTableOn(regionsRaw, popInline).sort(KEY_FIELD).aggregate_array('Population');
  var popAssetList  = regionTableOn(regionsRaw, toCount(ee.Image(POPDEN_ASSET)))
                        .sort(KEY_FIELD).aggregate_array('Population');
  print('A1 GATE — max |rel diff| Population, density asset vs inline (MUST be < 1e-6, else REVERT '
      + 'to the inline chain):', maxRelDiff(popInlineList, popAssetList));
  print('A1 GATE — totals (inline, asset) — both MUST be plausible for the geography:',
    ee.Number(popInlineList.reduce(ee.Reducer.sum())),
    ee.Number(popAssetList.reduce(ee.Reducer.sum())));
}

if (!CLASS_MODE && VERIFY_ASSETS && REGIONS_ASSET) {
  // A2 — the frozen table must match what the live reduction produces, and its geometry must survive
  // the asset round trip (the boundary export reads that geometry).
  var ra = ee.FeatureCollection(REGIONS_ASSET);
  print('A2 GATE — rows in the region asset (MUST equal the unit count above):', ra.size());
  print('A2 GATE — rows with a non-null Population (MUST equal the row count above):',
    ra.filter(ee.Filter.notNull(['Population'])).size());
  print('A2 GATE — max |rel diff| Population, table asset vs live reduction (MUST be ~0):',
    maxRelDiff(regionsLive.sort(KEY_FIELD).aggregate_array('Population'),
               ra.sort(KEY_FIELD).aggregate_array('Population')));
  print('A2 GATE — max |rel diff| Area_km2 recomputed from the asset geometry vs stored (MUST be ~0):',
    ra.map(function(f) {
      var stored = ee.Number(f.get('Area_km2'));
      return f.set('area_rel',
        f.geometry().area(AREA_MAXERR).divide(1e6).subtract(stored).abs()
          .divide(stored.abs().max(1e-9)));
    }).aggregate_max('area_rel'));
}

// (A) The population DENSITY raster (people / m^2) — NOT the count, and ZERO-FILLED (4️⃣), not masked.
// An exported image bakes in ONE grid, so it is written with the light grid's crs AND crsTransform
// (never `scale`, which does not pin the origin) and `mean` pyramiding, which is meaningful precisely
// because density is intensive. getInfo() is used once, client-side, purely to read that grid: this
// is an export script, not an app, so one blocking round trip on Run is acceptable — and it is inside
// a flag that is off.
if (!CLASS_MODE && EXPORT_POPDEN && !POPDEN_ASSET) {
  var projInfo = ntlProj.getInfo();   // {crs: ..., transform: [...]}
  // The export region is the study area's bounding box, with an error margin so the union of 343
  // polygons stays cheap. PRINT IT: Bolivia's box spans ~69.6-57.5 W, 22.9-9.7 S; anything much
  // larger means the geometry is not what you think it is.
  var exportRegion = regionsRaw.geometry(1000).bounds(1000);
  print('Density asset — export grid (crs / transform):', projInfo.crs, projInfo.transform);
  print('Density asset — export region bounds (check it is Bolivia-sized):',
    exportRegion.coordinates());
  Export.image.toAsset({
    image: popDenInline.rename('popden'),
    description: taskName(POPDEN_NAME),
    assetId: POPDEN_ASSET_ID,
    region: exportRegion,
    crs: projInfo.crs,
    crsTransform: projInfo.transform,
    maxPixels: 1e13,
    pyramidingPolicy: {'.default': 'mean'}
  });
  print('QUEUED the DENSITY asset export (units: people / m^2) as ' + POPDEN_ASSET_ID + '. When it '
      + 'finishes: set EXPORT_POPDEN = false, then POPDEN_ASSET = POPDEN_ASSET_ID TOGETHER WITH '
      + 'VERIFY_ASSETS = true — adoption stays provisional (no delivery can queue) — re-Run and '
      + 'read the A1 GATE. Revert POPDEN_ASSET to null if it fails. Do NOT deliver a panel built '
      + 'on an unverified asset.');
} else if (!CLASS_MODE && EXPORT_POPDEN && POPDEN_ASSET) {
  print('EXPORT_POPDEN is on but POPDEN_ASSET is already set, so the density asset is adopted and '
      + 'nothing was queued — re-exporting over an existing asset id fails at task start. Clear '
      + 'EXPORT_POPDEN.');
}

// (B) The region table (geometry + both areas + Population + PopPixels). Export this only AFTER the
// density asset is adopted, so the frozen Population comes from the same raster the per-year
// weighted-mean numerator will use.
if (!CLASS_MODE && EXPORT_REGIONS && !REGIONS_ASSET) {
  Export.table.toAsset({
    collection: regionsLive,
    description: taskName(REGIONS_NAME),
    assetId: REGIONS_ASSET_ID
  });
  print('QUEUED the region-table asset export as ' + REGIONS_ASSET_ID + '. When it finishes: set '
      + 'EXPORT_REGIONS = false, then REGIONS_ASSET = REGIONS_ASSET_ID with VERIFY_ASSETS still '
      + 'true, re-Run and read the A2 GATE. Only after it passes turn VERIFY_ASSETS back off.');
  if (!POPDEN_ASSET) {
    print('NOTE: the density asset is not yet adopted, so this table is being frozen from the INLINE '
        + 'weight. That is self-consistent, but adopting the density asset afterwards would leave the '
        + 'frozen denominator and the live numerator on different rasters — adopt A before B.');
  }
} else if (!CLASS_MODE && EXPORT_REGIONS && REGIONS_ASSET) {
  print('EXPORT_REGIONS is on but REGIONS_ASSET is already set, so nothing was queued. Clear '
      + 'EXPORT_REGIONS.');
}

// The class-Run guarantee, made auditable: if a stray appendix flag survived from another session,
// say so out loud instead of silently ignoring it.
if (CLASS_MODE && (VERIFY_ASSETS || EXPORT_POPDEN || EXPORT_REGIONS)) {
  print('CLASS_MODE note: VERIFY_ASSETS / EXPORT_POPDEN / EXPORT_REGIONS is on but the whole '
      + 'appendix is disabled under CLASS_MODE — no gate ran and no asset export was queued. '
      + 'Turn CLASS_MODE off for asset work.');
}
