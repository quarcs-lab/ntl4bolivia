2026-12-01

# Remote sensing from zero — a primer for the nighttime-lights lab (Bolivia)

**Repository:** `gee`
**Read this when:** you are about to take the lab in `EXERCISES.md` and have never worked with
satellite data. Nothing here requires code; there is nothing to install and nothing to run. Twenty
minutes of reading, once.
**Then:** do `EXERCISES.md` **E0** (a one-time account setup and tour), and start the lab.
**Companion documents (same folder):** `README.md` (the methods appendix — its §2 is the next layer
up), `EXERCISES.md` (the lab sheet), `ntl-popweighted-bolivia-adm3-viirs-like.js` (the pipeline itself).

---

## 1. What a satellite actually measures

A sensor on a satellite does one thing: it counts the light arriving from a patch of ground and writes
down **one number per patch**. Fly the sensor along its orbit and the patches tile the Earth; the
numbers form a grid. That grid — numbers plus a rule saying where on the planet each cell sits — is a
**raster**, and it is the only data structure in this whole lab. A satellite "image" is not a
photograph that someone later turned into data; it is *born* as a table of measurements, and treating
it as data is the entire discipline.

Two consequences follow immediately, and both do real work later:

- **Every number has units.** A cell value might be a physical measurement of light
  (**radiance**, here in nanowatts per square centimetre per steradian, nW/cm²/sr) or an
  uncalibrated instrument reading (a **digital number**, DN — an integer the sensor emitted, with no
  physical unit). Radiance from two dates, or two sensors, can be compared; DNs cannot, and the lab's
  E6 exists to make that distinction hurt.
- **Every cell has a footprint.** The patch behind one number is the **pixel**, and its size —
  about 464 m × 464 m for the lights used here (a little narrower east–west, §5) — is the finest
  thing the data can ever resolve. No administrative cleverness recovers anything smaller. Bolivia's
  smallest municipality, Tito Yupanqui on the shore of Lake Titicaca, is 12.9 km² — about sixty
  light pixels in all — and E4 shows what that does and does not let you say.

## 2. Nighttime lights, specifically

Two instrument families measured the Earth at night over the period this panel covers:

| family | years | value | quirks that survive into the data |
|---|---|---|---|
| **DMSP-OLS** | 1992–2013 | DN, 0–63 | a 6-bit military cloud sensor pressed into service: values **top-code at 63** — the brightest core of Santa Cruz de la Sierra or La Paz–El Alto can read the same 63 as any other saturated city core — no onboard calibration, several satellites flying at once with different sensitivities |
| **VIIRS DNB** | Apr 2012– | radiance | properly calibrated and much finer; early years carry **stray-light** artifacts; sensitive enough to see gas flares, wildfires and small towns that DMSP missed |

The default asset in this pipeline is a **harmonized reconstruction**: a model that extends a
VIIRS-like radiance series back to 1992 using the DMSP record. Before 2012 its values are therefore
*modelled, not observed* — usable, but a zero there is a statement about a model's output, not about
photons. The source paper (Cheng et al. 2026, in `docs/cheng2026_mvnl_essd.md`) says how:
- **1992–2011** are each the mean of the monthly images that a deep-learning model predicted from
  DMSP, with Landsat imagery and built-up area as extra inputs;
- **2012–2024** are averages of VIIRS monthly composites.

Both monthly series begin in **April**: the reconstruction in April 1992, VIIRS in April 2012. So the
**1992 and 2012** annual values average April–December only. Treat both with care, and never compare a
level, or a growth rate, across the 2011 → 2012 boundary. The lab returns to
this repeatedly (E9, E10, and README §6.1).

What makes a pixel bright at night? Street lighting, buildings, vehicles, industry, mines — but also
snow on the Cordillera Real reflecting moonlight, cloud edges, and seasonal burning in the lowlands.
What makes it dark? Absence of lighting, but also cloud cover and the compositing process itself.
**A bright pixel is evidence of human activity; a dark pixel is not evidence of its absence.** That
asymmetry is the single most important habit of thought in this lab.

Bolivia makes the geography of light unusually easy to see. The **altiplano** metro of La Paz and El
Alto sits at 3,600–4,100 m; **Cochabamba** fills a valley below it; **Santa Cruz de la Sierra** is the
lowland boom city that grew past both. North and east, the Amazonian lowlands of **Beni and Pando**
hold a few towns in a great deal of darkness: in 2024 four whole units — Puerto Siles, Ingavi, Santos
Mercado and the TIOC Territorio Indígena Multiétnico, between 2,000 and 6,600 km² each and home to a
few thousand people — had **not one lit pixel** (measured; E9 is about what that zero means).

## 3. What an "annual composite" is

The satellite passes over Bolivia every night, but most single nights are useless: cloud, moonlight,
stray light. A **composite** takes many overpasses, screens each pixel of each night for those
problems, and averages the survivors into one image. The images this pipeline reduces are **annual**
composites — one value per pixel per year, summarising all of that year's usable nights.

The screening matters even at this grain. In a *monthly* composite, if no night in the month
survived the screening for some pixel, the composite has **no value there at all**. The pixel is
**masked** — not zero, not dark: *unmeasured*. In the rainy season the lowlands can lose large areas
to cloud month after month. A whole *year* of overpasses almost always contains some usable nights,
so annual composites arrive far **less** masked — in 2024, every one of the 343 units was fully
observed (measured: `PWObsShare = 1` everywhere). That is why this pipeline's coverage diagnostics
(`N_Valid`, `PWObsShare`) should sit at full coverage, and why a shortfall here is a finding rather
than routine (E9, README §5.5). The principle survives the grain change: a masked pixel and a dark
pixel look identical in a naive average and mean entirely different things.

## 4. Why economists look at lights at all

Because the alternative is often nothing. Sub-national GDP is published late, coarsely, on
administrative definitions that shift — or not at all: Bolivia's national accounts go down to the nine
departments, not to the 343 municipalities this panel covers. Lights are measured identically for
every square kilometre on Earth, year after year for more than three decades, by an instrument that
does not care what any statistics office reports. Henderson, Storeygard & Weil (2012) made the
canonical case that **growth in lights tracks growth in GDP** well enough to use lights as a proxy
where accounts are weak, and a large literature has followed them to district-level, conflict-zone and
long-run questions no other data could touch.

The honest limits, in one breath: lights respond to lighting *technology* and *policy* as well as to
output; they spill across boundaries (**blooming**); levels are not comparable across instrument
eras; mining and agriculture can produce a great deal of output and very little light; and the
relationship is an elasticity estimated on averages, not an accounting identity for any one place.
README's "honest brochure" (the section after §1) and §6 spell out when a lights-based column is the
right variable and when it is not.

## 5. A pixel has no size until you ask for one

The stored grid of the default lights asset is **463.83 m** (measured on this asset, 2026-12-01); the
population raster's is about **93 m**; your screen, when you zoom the map out, shows one display
pixel per several kilometres. None of these is *the* resolution — a raster can be read at any cell
size, and the reading is an act with consequences. Three of them matter here:

- **The grid is the unit of observation — so the pipeline names the grid, not a size.** Every
  reduction passes a raster's own *projection* (its grid's origin *and* pixel size) instead of a round
  number of metres: the lights' grid for the pixel counts, the population raster's own 93 m grid for
  the people and the weighted means. The difference is not pedantry: asking for "500 m" instead of the
  population's own grid makes Earth Engine *sample* the 93 m counts instead of summing them, and 95 %
  of Bolivia's people vanish (measured; E4, `TRY IT #8`).
- **Small units are few pixels.** Tito Yupanqui's 12.9 km² is about sixty light cells, and a fair
  share of them straddle its border. How the reducer counts a border pixel — by its share inside the
  polygon for a sum, as a whole pixel for a count — stops being a rounding detail at that size
  (E2, E4, README §6.3).
- **A "464 m" cell is only 464 m wide at the equator.** The grid is laid out in longitude–latitude,
  and a degree of longitude shrinks with the cosine of latitude. Bolivia spans roughly 10 °S to 23 °S,
  so a cell in Pando covers about 5 % more ground than one in Tarija — a small tilt, but it means
  pixel counts are not areas (E2).

**Projection** is the rule that maps grid cells to places on the curved Earth. Different products use
different rules — the population raster and the lights raster do not share a grid — and moving data
between grids without losing what it measures is genuinely hard: §4.2 of the README shows how moving
*people* to the light grid naively can silently lose 96 % of them. So the pipeline does not move them:
each population cell reads the light of the light pixel that holds it. For this lab you need only the
concept: *a grid is a choice, and every product made its own.*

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

That is a **zonal statistic**, and if you have ever written `group_by(municipio) |> summarise(sum(x))`
you have already computed one: the raster is micro-data with millions of observations, the polygon
layer is the grouping variable, and the "reducer" (sum, mean, count) is the aggregation. Everything
above the reduction in the script prepares its inputs; everything below writes the answer down. The
output — one row per municipality per year, 343 × 33 = 11,319 rows — is a **panel** in exactly the
sense your statistics course used the word.

## 7. The other two datasets in the room

**Population rasters** (WorldPop) put a person-count in every ~100 m cell. Know what they are:
**modelled disaggregations of censuses**, not head counts — a national or census total spread over
the map by a statistical model. The model's rule for *where* people may go matters enormously:

- An **unconstrained** raster (the older WorldPop "GP" series, `worldpop_gp` in the script) spreads
  people over all land, so a rural municipality's population is smeared across hillside, puna and
  forest — much of it unlit.
- A **constrained** raster (WorldPop release 2025A, `worldpop_r2025a` — the default here) puts people
  **only on cells where a building was detected** from satellite imagery. Everywhere else is zero.

The pipeline uses population as a fixed *weight* — "how bright is the night where the people are" —
so the choice moves that weight. Swapping the constrained 2024 raster for the unconstrained 2020 one
changes Bolivia's total by only about 4 %, but it **halves** the population-weighted brightness of La
Paz (measured; E7). The default uses **Bolivia's own raster only** (`country = 'BOL'`), for the
census year **2024**; its total on the 343 units is 12.33 million, because R2025A is adjusted to
international population totals, which sit above the 2024 census count (README §6.2).

**Administrative boundaries** supply the polygons. This pipeline uses SDSN Bolivia's **2025 municipal
limits** — 343 units: 335 municipalities, 5 indigenous autonomies and 3 TIOCs (*territorios
indígena originario campesinos*; one autonomy typed from INE's list, since its name carries no label)
— cleaned and checked for this project (the QA report is
`data-quarcs/bolivia343/QA_REPORT.md` in the companion data repository). Three properties of that
layer do real work in the lab:

- **Water and salt belong to nobody.** The Salar de Uyuni, Lake Poopó and Lake Uru Uru are **holes**
  in the layer — no unit owns them, so their pixels appear in no row — and Lake Titicaca, on the
  border, is a notch in the outline. The units are land.
- **Names are labels, not keys.** San Pedro occurs three times, in three departments; El Puente,
  Santa Rosa and others repeat too. The pipeline joins on `geo_id` (or on the official INE code
  `ine_mun_id`, which is **text** with a leading zero — `'031304'`, not `31304`).
- **Boundaries have vintages and disputes.** These are the latest official limits, not settled ones;
  a 2025 polygon applied to 1992 describes 1992's light inside 2025's borders (README §6.7).

## 8. The words, in one table

| word | meaning here |
|---|---|
| **raster** | a grid of measured values plus a rule placing each cell on Earth |
| **vector / polygon** | a boundary described by coordinates — here, the 343 municipal units |
| **band** | one variable within a raster (`b1` = radiance; an image can carry several) |
| **pixel** | one cell of the grid; its footprint is the finest resolvable unit |
| **composite** | one image summarising many overpasses (here: a year), after quality screening |
| **radiance** | physical light measurement (nW/cm²/sr) — comparable across time and sensors |
| **DN** (digital number) | an uncalibrated instrument integer (DMSP: 0–63, top-coded) — comparable to nothing |
| **mask** | the marking of a pixel as *unmeasured*; a masked pixel is not a zero |
| **reducer** | the aggregation handed to the server as a value: sum, mean, count (README §2.2) |
| **projection / grid** | the rule mapping cells to the curved Earth; this pipeline reduces *on* the lights' own grid |
| **scale** | a cell size in metres — a size without an origin, which is why the pipeline does not use one |
| **constrained population** | people placed only where buildings were detected; zero elsewhere |
| **zonal statistic** | per-polygon summary of the raster cells inside it — this pipeline's one operation |
| **panel** | a unit × period table, balanced, joinable on a key (`geo_id`) — the deliverable |

## 9. Where to go next

1. `EXERCISES.md` **E0** — make an account, tour the Code Editor, prove the pipe works (once, ~20
   minutes).
2. `README.md` **§2.0–§2.6** — the six JavaScript idioms translated into R/Python/Stata terms, and
   the five Earth Engine concepts the script leans on.
3. The lab itself, starting at **E1**. The core track for a first course is E0 → E1 → E2 → E3 → E5 →
   E9; the exercises marked *(advanced — econometrics)* can wait.

## References

- Henderson, J. V., A. Storeygard & D. N. Weil (2012), "Measuring Economic Growth from Outer Space,"
  *American Economic Review* 102(2): 994–1028.
- Elvidge, C. D., et al. (2017), "VIIRS night-time lights," *International Journal of Remote Sensing*
  38(21): 5860–5879 — the DNB product this series is calibrated toward.
- SDSN Bolivia (2025), *Límites Municipales Bolivia 2025* — the boundary source (fact sheet and QA in
  `data-quarcs/bolivia343/`).
- WorldPop — Global 100 m population, release 2025A (Earth Engine id `WorldPop/GP/100m/R2025A/v1/pop`)
  and the Global Project series ([catalog](https://developers.google.com/earth-engine/datasets/catalog/WorldPop_GP_100m_pop)).
- Earth Engine Data Catalog — [DMSP-OLS nighttime lights](https://developers.google.com/earth-engine/datasets/catalog/NOAA_DMSP-OLS_NIGHTTIME_LIGHTS).
