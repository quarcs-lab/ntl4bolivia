2026-12-03

# Remote sensing from zero — a primer for the DMSP-like nighttime-lights lab (Bolivia)

**Repository:** `gee`
**Read this when:** you are about to take the lab in `EXERCISES.md` and have never worked with satellite
data. Nothing here requires code; there is nothing to install and nothing to run. Twenty-five minutes of
reading, once.
**Then:** do `EXERCISES.md` **E0** (a one-time account setup and tour), and start the lab.
**Companion documents (same folder):** `README.md` (the methods appendix; its §2 is the next layer up),
`EXERCISES.md` (the lab sheet), `ntl-popweighted-bolivia-adm3-dmsp-like.js` (the pipeline itself).

---

## 1. What a satellite actually measures

A sensor on a satellite does one thing: it counts the light arriving from a patch of ground and writes
down **one number per patch**. Fly the sensor along its orbit and the patches tile the Earth; the numbers
form a grid. That grid — numbers plus a rule saying where on the planet each cell sits — is a **raster**,
and it is the only data structure in this whole lab. A satellite "image" is not a photograph that someone
later turned into data; it is *born* as a table of measurements.

Two consequences follow immediately, and both do real work later:
- **Every number has units.** A cell value can be:
  - a physical measurement of light: **radiance**, in nanowatts per square centimetre per steradian
    (nW/cm²/sr);
  - an instrument reading: a **digital number (DN)**, an integer the sensor emitted, with no physical
    unit.

  **This lab's light data are digital numbers.** Two DNs are comparable only if the same processing made
  them. A DN is never comparable to a radiance, and E6 makes that distinction concrete.
- **Every cell has a footprint.** The patch behind one number is the **pixel**, and its size is the finest
  thing the data can ever resolve. For the lights used here it is 30 arc-seconds: in Bolivia about 922 m
  north–south and 855–915 m east–west (§5). No administrative cleverness recovers anything smaller.
  Bolivia's smallest municipality, Tito Yupanqui on the shore of Lake Titicaca, is 12.9 km²: about **16**
  of these pixels in all (measured; E4).

## 2. Nighttime lights, specifically

### 2.1 Two instrument families

Two instrument families measured the Earth at night over the period this panel covers:

| family | years | value | quirks that survive into the data |
|---|---|---|---|
| **DMSP-OLS** | 1992–2013 | DN, 0–63 | a military weather sensor, built to see clouds by moonlight, pressed into service; **six satellites** (F10 to F18), often two flying at once, with different and drifting sensitivities; values **top-code at 63**; light **blooms** onto neighbouring pixels |
| **VIIRS DNB** | 2012– | radiance | calibrated, finer (15 arc-seconds) and far more sensitive: it sees small towns that DMSP missed |

### 2.2 The digital number, and saturation

The DMSP sensor stores each pixel as a small integer from **0 to 63** (a 6-bit range). 0 means no light
detected; 63 is the ceiling. The sensor was tuned to see clouds, not cities, so a city core reaches 63 long
before it reaches its real brightness. A pixel at 63 might be a small town's main square or the centre of
Santa Cruz de la Sierra. This is **saturation**, or **top-coding**: above a point, the instrument stops
telling bright places apart. In this lab's `TRY IT #2`, every one of the twelve raw DMSP images loaded has a
maximum of **exactly 63** (measured).

### 2.3 Blooming

DMSP pixels are coarse and the sensor's geolocation is loose, so light from a bright pixel spills onto its
neighbours. A lit city appears as a halo several pixels wider than the city. This is **blooming**. It
inflates the lit area around every bright place, and it lends light to small dark municipalities next to a
big one.

### 2.4 Inter-calibration

Six satellites with different sensitivities mean the same town can read 40 on one satellite and 50 on
another in the same year. **Inter-calibration** maps every satellite onto a common scale, using years when
two flew together. This panel's DMSP years start from Li et al.'s (2020) inter-calibrated series.

### 2.5 The source of this lab: a harmonized, DMSP-like series

This lab's lights come from **Chiovelli, Michalopoulos, Papaioannou and Regan (2026)**, *The Economic
Journal* (the paper is in `docs/chiovelli2026.md`). They build one series from 1992 to 2025 in DMSP units,
in three steps:
1. **They remove blooming** from the DMSP years with a model of how light spills onto neighbours (Cao et
   al. 2019, a 7 × 7 pixel window). Light that was halo is subtracted, and more pixels become dark.
2. **They fix the top-coding.** Every pixel at DN ≥ 55 is treated as saturated (mid-50s values are already
   averages of saturated readings). Each year, these pixels are ranked by their brightness in a
   *radiance-calibrated* DMSP product, a rarer version of DMSP that is not top-coded. They are then given
   values drawn from a **truncated Pareto distribution** (between 55 and 2,000), in that rank order: the
   brightest pixel gets the highest draw. **So values above 63 are part of the design.** They are not
   observations: they are a model of how bright a saturated city core is.
3. **They extend the series past 2013 with VIIRS.** DMSP ends in 2013, so they train a machine-learning
   model (**extremely randomised trees**, an ensemble of decision trees) to predict the DMSP-like value of
   each 30″ pixel from the VIIRS pixels inside and around it. It is trained on **2013**, the only full year
   both instruments observed, and from 2014 on every value is the model's prediction from that year's
   VIIRS.

### 2.6 The switch, and two more irregularities

The year 2013 → 2014 is where the source switches from one instrument to the other. In Bolivia it is above
all a **change of composition** (measured; README §6.1):
- national total light changes by only +0.2 %;
- but the lit area grows by about 27 %;
- and unit totals shift by brightness: dim units gain light, bright ones lose a little.

Why is still open. One candidate is that the VIIRS-derived values light up dim pixels that DMSP left dark;
another is a change in how the VIIRS input was processed between 2013 and 2014 (README §6.1).

So a measure of *where* light is, such as the lit share, jumps at the switch, even though the national total
does not. Never compare a lit share across 2013 → 2014. The lab returns to this repeatedly (E12, and README
§6.1).

Two more irregularities are worth knowing:
- **2009 has no top-coding correction in Bolivia.** In that year no pixel reaches DN 55, so step 2 of §2.5
  changes nothing (measured: the year's maximum is 54).
- **The VIIRS input itself steps up in January 2017** for dim places. The Stata panel carries an indicator,
  `vnl_phase`, to control for it.

### 2.7 What "lit" means here

A pixel is **lit** when its DN is above 0, that is, at least 1. Three reasons make this the natural rule:
- the values are whole numbers, so DN > 0 is an exact rule, with no rounding question;
- DMSP's annual composites already set the faint background to 0;
- it is the convention of the source paper, which defines lit pixels as DN > 0.

The panel also ships a **stricter** version, DN > 9, chosen by a pre-registered test. It does not remove
the switch either (README §6.1).

### 2.8 Bright and dark

What makes a pixel bright at night? Street lighting, buildings, vehicles, industry, mines, gas flares.
What makes it dark? Absence of lighting, but also the limits of the instrument: DMSP misses dim lights that
VIIRS sees. **A bright pixel is evidence of human activity; a dark pixel is not evidence of its absence.**
That asymmetry is the single most important habit of thought in this lab. In this panel, 48 municipalities
are dark in every one of the 33 years (measured; E9 is about what such a zero means).

Bolivia makes the geography of light easy to see:
- the **Altiplano** metro of La Paz and El Alto sits at 3,600–4,100 m;
- **Cochabamba** fills a valley below it;
- **Santa Cruz de la Sierra** is the lowland boom city that grew past both;
- north and east, the Amazonian lowlands of **Beni and Pando** hold a few towns in a great deal of
  darkness.

## 3. What an "annual composite" is

The satellite passes over Bolivia every night, but most single nights are useless: cloud, moonlight,
stray light. A **composite** takes many overpasses, screens each pixel of each night for those problems,
and averages the survivors into one image. The images this pipeline reduces are **annual** composites: one
value per pixel per year. DMSP's annual composites keep only light that persists across the year's usable
nights, so passing fires and other short-lived lights are left out.

If no night survived the screening for some pixel, the composite has **no value there at all**: the pixel
is **masked**. It is not zero and not dark; it is *unmeasured*. A whole year of overpasses almost always
contains some usable nights, and in this panel every unit-year was fully observed (measured: `PWObsShare = 1`
everywhere). That is why the coverage diagnostics (`N_Valid`, `PWObsShare`) sit at full coverage, and why a
shortfall would be a finding (E9, README §5.5). The principle still holds: a masked pixel and a dark pixel
look identical in a naive average and mean entirely different things.

## 4. Why economists look at lights at all

Because the alternative is often nothing. Sub-national GDP is published late, coarsely, on administrative
definitions that shift, or not at all: Bolivia's national accounts go down to the nine departments, not to
the 343 municipalities this panel covers. Lights are measured identically for every square kilometre on
Earth, year after year, by an instrument that does not care what any statistics office reports. Henderson,
Storeygard & Weil (2012) made the canonical case that **growth in lights tracks growth in GDP** well enough
to use lights as a proxy where accounts are weak.

Chiovelli and co-authors built their series for exactly the places where that matters most: the Global
South, where much of the land is dim and a long, consistent series counts for more than a fine one.

The honest limits, in one breath:
- lights respond to lighting *technology* and *policy* as well as to output;
- they spill across boundaries (blooming);
- levels are not comparable across instruments or processing (here: across the switch);
- mining and agriculture can produce a great deal of output and very little light;
- and the relationship is an elasticity estimated on averages, not an accounting identity for any one
  place.

README's "honest brochure" (the section after §1) and §6 spell out when a lights-based column is the right
variable and when it is not.

## 5. A pixel has no size until you ask for one

The stored grid of the lights is **30 arc-seconds** (Earth Engine's nominal scale: **927.66 m**,
measured). The population raster's grid is
about **93 m**. Your screen, when you zoom the map out, shows one display pixel per several kilometres.
None of these is *the* resolution: a raster can be read at any cell size, and the reading is an act with
consequences. Three of them matter here:
- **The grid is the unit of observation, so the pipeline names the grid, not a size.** Every reduction
  passes a raster's own *projection* (its grid's origin *and* pixel size) instead of a round number of
  metres. The difference is not pedantry: asking for "500 m" instead of the population's own grid makes
  Earth Engine *sample* the 93 m counts instead of summing them, and 95 % of Bolivia's people vanish
  (measured: 12.33 million → 0.60 million; E4, `TRY IT #8`).
- **Small units are few pixels.** Tito Yupanqui's 12.9 km² is about 16 light pixels, and most of them
  straddle its border. How the reducer counts a border pixel stops being a rounding detail at that size: by
  its share inside the polygon for a sum, as a whole pixel for a count (E2, E4, README §6.3).
- **A "928 m" cell is only that wide at the equator.** The grid is laid out in longitude–latitude, and a
  degree of longitude shrinks with the cosine of latitude. Bolivia spans roughly 10 °S to 23 °S, so a cell
  in Pando covers about 7 % more ground than one in Tarija. It is a small tilt, but it means pixel counts are
  not areas (E2).

**Projection** is the rule that maps grid cells to places on the curved Earth. Different products use
different rules: the population raster and the lights raster do not share a grid. Moving data between
grids without losing what it measures is genuinely hard, so the pipeline does not move the people: each
population cell reads the light of the light pixel that holds it. For this lab you need only the concept:
*a grid is a choice, and every product made its own.*

## 6. Zonal statistics: the one operation this pipeline performs

Lay the boundary polygons over the raster. For each polygon, summarise the pixels inside it. Done.

```
   raster (pixels)            polygons (municipalities)      table (one row per polygon)
  ┌──┬──┬──┬──┬──┐                                        ┌─────────────┬─────────┐
  │ 0│ 3│ 7│ 2│ 0│           ╭─────╮  ╭──────╮            │ El Alto     │ sum=12  │
  ├──┼──┼──┼──┼──┤     +     │  A  │  │  B   │     →      │ La Paz      │ sum=31  │
  │ 1│ 9│12│ 4│ 1│           ╰─────╯  ╰──────╯            │ …           │ …       │
  └──┴──┴──┴──┴──┘                                        └─────────────┴─────────┘
```

That is a **zonal statistic**. If you have ever written `group_by(municipio) |> summarise(sum(x))`, you have
already computed one: the raster is micro-data with millions of observations, the polygon layer is the
grouping variable, and the "reducer" (sum, mean, count) is the aggregation. The output — one row per
municipality per year, 343 × 33 = 11,319 rows — is a **panel** in exactly the sense your statistics course
used the word.

## 7. The other two datasets in the room

**Population rasters** (WorldPop) put a person-count in every ~100 m cell. They are **modelled
disaggregations of censuses**, not head counts: a national or census total spread over the map by a
statistical model. The model's rule for *where* people may go matters enormously:
- An **unconstrained** raster (the older WorldPop "GP" series, `worldpop_gp` in the script) spreads people
  over all land, so a rural municipality's population is smeared across hillside, puna and forest, much of
  it unlit.
- A **constrained** raster (WorldPop release 2025A, `worldpop_r2025a`, the default here) puts people **only
  on cells where a building was detected** from satellite imagery. Everywhere else is zero.

The pipeline uses population as a fixed *weight*: "how bright is the night where the people are". The
choice moves that weight. Swapping the constrained 2024 raster for the unconstrained 2020 one changes
Bolivia's total by only about 4 %, but it lowers the population-weighted brightness of La Paz by 46 %
(measured; E7). The default uses **Bolivia's own raster only** (`country = 'BOL'`), for the census year
**2024**. Its total on the 343 units is 12.33 million, because R2025A is adjusted to international
population totals, which sit above the 2024 census count (README §6.2).

**Administrative boundaries** supply the polygons. This pipeline uses SDSN Bolivia's **2025 municipal
limits**: 343 units, of which 335 are municipalities, 5 indigenous autonomies and 3 TIOCs (*territorios
indígena originario campesinos*; one autonomy is typed from INE's list, since its name carries no label).
They were cleaned and checked for this project (the QA report is `data-quarcs/bolivia343/QA_REPORT.md` in
the companion data repository). Three properties of the layer do real work in the lab:
- **Water and salt belong to nobody.** The Salar de Uyuni, Lake Poopó and Lake Uru Uru are **holes** in the
  layer: no unit owns them, so their pixels appear in no row. Lake Titicaca, on the border, is a notch in
  the outline. The units are land.
- **Names are labels, not keys.** San Pedro occurs three times, in three departments, and other names repeat
  too. The pipeline joins on `geo_id` (or on the official INE code `ine_mun_id`, which is **text** with a
  leading zero: `'031304'`, not `31304`).
- **Boundaries have vintages and disputes.** These are the latest official limits, not settled ones; a 2025
  polygon applied to 1992 describes 1992's light inside 2025's borders (README §6.7).

## 8. The words, in one table

| word | meaning here |
|---|---|
| **raster** | a grid of measured values plus a rule placing each cell on Earth |
| **vector / polygon** | a boundary described by coordinates — here, the 343 municipal units |
| **band** | one variable within a raster (`b1` = the DN of this lab's lights; an image can carry several) |
| **pixel** | one cell of the grid; its footprint is the finest resolvable unit |
| **composite** | one image summarising many overpasses (here: a year), after quality screening |
| **radiance** | a physical light measurement (nW/cm²/sr) — what VIIRS records |
| **DN** (digital number) | an instrument integer; DMSP's runs from 0 to 63. Comparable only within one processing chain |
| **saturation / top-coding** | the sensor's ceiling: every pixel brighter than the ceiling reads 63 |
| **top-coding fix** | this source's replacement of saturated pixels (DN ≥ 55) by ranked draws from a fitted distribution — hence values above 63 |
| **blooming** | light spilling from a bright pixel onto its neighbours; this source removes most of it |
| **inter-calibration** | mapping several satellites onto one scale |
| **the switch** | 2013 → 2014, where the source changes from DMSP to VIIRS-derived values |
| **lit** | DN > 0 (the main definition); **strictly lit**: DN > 9 |
| **mask** | the marking of a pixel as *unmeasured*; a masked pixel is not a zero |
| **reducer** | the aggregation handed to the server as a value: sum, mean, count (README §2.2) |
| **projection / grid** | the rule mapping cells to the curved Earth; this pipeline reduces *on* each raster's own grid |
| **scale** | a cell size in metres — a size without an origin, which is why the pipeline does not use one |
| **constrained population** | people placed only where buildings were detected; zero elsewhere |
| **zonal statistic** | a per-polygon summary of the raster cells inside it — this pipeline's one operation |
| **panel** | a unit × period table, balanced, joinable on a key (`geo_id`) — the deliverable |

## 9. Where to go next

1. `EXERCISES.md` **E0**: make an account, tour the Code Editor, prove the pipe works (once, about 20
   minutes).
2. `README.md` **§2.0–§2.6**: the six JavaScript idioms translated into R/Python/Stata terms, the Earth
   Engine concepts the script leans on, and the thirteen `TRY IT` edits.
3. The lab itself, starting at **E1**. The core track for a first course is E0 → E1 → E2 → E3 → E5 → E9 →
   E12; the exercises marked *(advanced — econometrics)* can wait.

## References

- Chiovelli, G., S. Michalopoulos, E. Papaioannou & T. Regan (2026), "Illuminating the Global South," *The
  Economic Journal*, doi:10.1093/ej/ueaf134. Data: *Harmonized Nighttime Lights, 1992–2025*, Zenodo,
  doi:10.5281/zenodo.20558766 (the `bloomtopcode_fix` file).
- Li, X., Y. Zhou, M. Zhao & X. Zhao (2020), "A harmonized global nighttime light dataset 1992–2018,"
  *Scientific Data* 7: 168.
- Cao, X., Y. Hu, X. Zhu, F. Shi, L. Zhuo & J. Chen (2019), "A simple self-adjusting model for correcting
  the blooming effects in DMSP-OLS nighttime light images," *Remote Sensing of Environment* 224.
- Henderson, J. V., A. Storeygard & D. N. Weil (2012), "Measuring Economic Growth from Outer Space,"
  *American Economic Review* 102(2): 994–1028.
- SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*, the boundary source (fact sheet and QA in
  `data-quarcs/bolivia343/`).
- WorldPop: Global 100 m population, release 2025A (Earth Engine id `WorldPop/GP/100m/R2025A/v1/pop`), and
  the Global Project series ([catalog](https://developers.google.com/earth-engine/datasets/catalog/WorldPop_GP_100m_pop)).
- Earth Engine Data Catalog: [DMSP-OLS nighttime lights](https://developers.google.com/earth-engine/datasets/catalog/NOAA_DMSP-OLS_NIGHTTIME_LIGHTS).
