# NTL4Bolivia — design document

2026-12-04. This document describes the site as designed and as built, and what remains open. The site
is live at https://quarcs-lab.github.io/ntl4bolivia/ (repository: https://github.com/quarcs-lab/ntl4bolivia).
It lives with the code: change it when the design changes.

**What NTL4Bolivia is:** a bilingual (EN/ES) website to explore, understand, cite and download nighttime
light for Bolivia's 343 municipalities and indigenous territories (TIOCs) × 33 years (1992–2024). It is
meant as the extended version of a paper.

**The paper's argument, and the site's.**

1. Both light sources are global products. Each joins two satellite eras with a model trained and
   checked on data from around the world.
2. A harmonization that holds for the world need not hold for the municipalities of one country.
3. In Bolivia it does not. Across the change of sensor:
   - the dimmest municipalities jump far more than in any ordinary window;
   - the national total looks ordinary.
4. The reharmonized panels correct this for Bolivia. They are the contribution.

**What the site shows.**

- **It features the reharmonized panels.**
- **It keeps the original panels** behind an edition tab, as the original harmonization, so that
  both can be read and compared.
- **Where the argument is stated:** the Methods page (`/methods`, §1 "Why") and each reharmonized
  package's METHODS §1.5. Both say what each source calibrates and checks, and at what scale.

| | reharmonized VIIRS-like | reharmonized DMSP-like |
|---|---|---|
| Package | `ntl-reharmonized-bolivia-adm3-viirs-like/` v1.1 | `ntl-reharmonized-bolivia-adm3-dmsp-like/` v1.0 |
| Join corrected | 2011→2012 seam (link through an emulated 2013 reconstruction) | 2013→2014 switch (link through an emulated derived 2013) |
| Also corrected | January 2017 offset, one detection floor | January 2017 offset (transferred), 2009 top coding |
| Measures | total light, per person, population-weighted mean, each with 95 % bounds before the seam | the same |

The original panels they start from:

| | VIIRS-like | DMSP-like |
|---|---|---|
| Pipeline | `ntl-popweighted-bolivia-adm3-viirs-like/` v3.1.1 | `ntl-popweighted-bolivia-adm3-dmsp-like/` v1.0 |
| Source | Cheng et al. (2026), doi:10.5194/essd-18-3449-2026 | Chiovelli et al. (2026), doi:10.1093/ej/ueaf134 |
| Unit, pixel | radiance, nW/cm²/sr, ~464 m | digital number (DN), ~928 m |
| Era 1 → era 2 | reconstructed from DMSP 1992–2011 → VIIRS 2012–2024 | DMSP 1992–2013 → VIIRS-derived 2014–2024 |
| Partial years | 1992, 2012 (April–December) | none |
| Variables | 60 | 65 |

Both panels share keys (`ine_mun_id`, 6-digit text with a leading zero; `geo_id`), the boundaries, the
census and WorldPop population, and the benchmark tables.

---

## 1. Principles

1. **Never compare levels across a seam.** Every time axis shows the era band, every line breaks at the
   seam, and change is only ever computed inside one era. The two series are compared by growth and rank,
   never by level.
2. **Caveats without clutter.** The marks and badges are always there. At most one sentence of caveat is
   shown under a map or chart; any others sit behind a "+n" chip. Each caveat links to the item in the
   quality register that explains it.
3. **The pipeline is the single source of truth.** Docs are rendered from the pipelines' Markdown, numbers
   are read from the panels at build time, and the downloads are byte-identical to the pipeline files
   (each is checked against its `SHA256SUMS`).
4. **Four audiences, one site.** The story and the "which measure" guide come first; the dense material
   (all variables, audit, replication) is always one click deeper, never in the way.
5. **No third parties at runtime.** No map tiles, fonts or analytics come from outside. The site works
   from static files on GitHub Pages.

## 2. Audiences and journeys (≤ 3 clicks)

| Audience | Journey |
|---|---|
| Researcher | Data → series → copy a snippet, or download the `.dta` / wide GPKG; Docs → Methods / Quality |
| Policymaker | Search a municipality → profile; Analyze → Rankings → department |
| Student / teacher | Learn → "From pixel to panel" story → Exercises → Open in Colab |
| Journalist / public | Search → profile → cite; Home → timelapse → Explore |

## 3. Information architecture

Top nav:

- **Explore**;
- **Analyze ▾**: Rankings and Compare the series; then, under "On the original panels", Validation and
  Anomalies;
- **Methods · Learn · Docs · Data · Original**;
- search (⌘K) and EN|ES.

**Editions.** Explorer, profiles, Rankings and Compare open on the reharmonized panels. An edition tab
switches them to the original panels. `?ed=orig` in the URL opens and keeps that tab. Spanish lives under `/es/`. The UI and story pages are bilingual; the long
technical docs are English only and show a "solo en inglés" banner.

| Page | Path | Mockup status |
|---|---|---|
| Home | `/` | **built**: three-panel hero timelapse (satellite pixels, the municipal choropleth, and one municipality over time with its department and Bolivia; one shared timeline; a click on either map picks the municipality, Santa Cruz de la Sierra by default), search, figures, four audience doors, the two series, can / cannot / how we know |
| Explorer | `/explore` | **built**: series switch, 10 curated measures + All variables, levels mun/dept/nat, Level / Change / Swipe, timeline with era rail and play, read-out card, trajectory with bands, top/bottom 10, department strip, compare up to 4, URL state, imagery toggle (appears when frames exist) |
| Profile | `/municipality/{ine_mun_id}` ×343 | **built**; La Paz (`020101`) is the design-reviewed example |
| Story | `/learn/pixel-to-panel` | **built**: 14 steps, La Paz 2013, numbers from `story.json` |
| Which measure | `/learn/which-measure` | **built** |
| Learn hub, Docs hub | `/learn/`, `/docs/` | **built** |
| Methods | `/methods` | **built**: the reharmonization on one page. Its sections: (1) why: what each source calibrates and checks and at what scale, what Bolivia shows (national change ordinary, dimmest fifth abnormal), the contribution; (2) the evidence, the seam by fifth before and after; (3) the steps of each package; (4) the link in four formulas, with link and missing-value counts; (5) the README status tables and every pre-registered test, grouped by the series it tests; Bolivia's total in both editions; (6) use and cautions; (7) the replication kit; (8) the documents |
| Original | `/original` | **built**: the original harmonization. Both panels, why their eras do not match, how to read them, links to every original-panel view, document and download |
| Docs | `/docs/{viirs-like,dmsp-like}/{doc}` ×22, `/docs/{viirs-like,dmsp-like}-reharmonized/{doc}` ×13 | **built**: rendered from the pipelines and packages, KaTeX, left tree with edition and series switches, right TOC |
| Data | `/data/{viirs-like-reharmonized,dmsp-like-reharmonized,replication}`, `/data/{viirs-like,dmsp-like,shared}` | **built**: catalogue-driven; reharmonized panels (panel, Stata, maps, tests, figures, corrected images, docs, code), the replication kit page, and the original panels' pages with code tabs, Colab and GeoLibre links, cite |
| Cite | `/cite` | **built** |
| Rankings | `/rankings` | **built** (§4) |
| Compare the series | `/compare-series` | **built** (§4) |
| Validation | `/validation` | **built** (§4) |
| Anomalies | `/anomalies` | **built** (§4) |
| Glossary | `/learn/glossary` | **built**: PRIMER §8 of both series, merged, plus the site's own words |
| Source papers | `/docs/sources/{cheng2026,chiovelli2026}` | **built**: summaries written for the site, DOIs, how each panel uses the source |
| About | `/about` | **built** |

`/data/` redirects to `/data/viirs-like-reharmonized/`. All pages exist in EN and ES (794 pages in all).

## 4. Page designs

### Home
```
┌ NTL4Bolivia   Explore  Analyze▾  Learn  Docs  Data          [search ⌘K]  ES ┐
│ BOLIVIA AT NIGHT · 1992–2024                lede                            │
│ Where Bolivia lights up,                    [search box]                    │
│ municipality by municipality                [Explore the map →] [How…]      │
│ 343 units · 33 years · 2 series                                             │
│ [VIIRS-like | DMSP-like]                 Same series, same year: …          │
│ 1 What the satellite sees  2 What the panel records  3 One municipality     │
│ ┌──────────────────────┐   ┌──────────────────────┐  ┌──────────────────────┐│
│ │ 2013 [VIIRS]         │   │ 2013                 │  │ SANTA CRUZ · mun.    ││
│ │  annual composite,   │   │  343 municipalities, │  │ Santa Cruz de la S.  ││
│ │  pixels, soft glow,  │   │  brightness where    │  │ 31.3 nW · 95 % int.  ││
│ │  crossfade; selected │   │  people live (log);  │  │ [Linear|Log]         ││
│ │  unit outlined       │   │  selected outlined   │  │ ╱╲ chart, year rule  ││
│ │  (click = pick)      │   │  (click = pick)      │  │ ─ unit ┈ dept ╌ Bol. ││
│ └──────────────────────┘   └──────────────────────┘  │ [another…] [Explore→]││
│ Light in each pixel ▭▭▭    Brightness … ▭▭▭▭▭        └──────────────────────┘│
│ [▶] 2013  ●●●●●●●●●●●●●●●●●●●●  ●●●●●●●●●●●●●  (era rail, seam gap)         │
│ Panel 2 is computed from panel 1 … From pixel to panel →                    │
├ four doors: Research · Policy · Teaching · Press ───────────────────────────┤
├ the two series (cards with era rails) ──────────────────────────────────────┤
└ what lights can tell you / cannot / how we know ────────────────────────────┘
```
- **Two panels, one framing.** The left panel draws the year's frame from `public/imagery/`; the right
  is the canvas choropleth of `ntl_pw_mean`. Both fit Bolivia with the same `geoMercator().fitExtent`
  (12 px inset), and the frames are EPSG:3857, so a pixel and its municipality sit at the same spot in
  both panels. The series switch changes both.
- **Panel 3, one municipality over time** (the Explorer's trajectory in brief): `ntl_pw_mean` of the
  selected municipality with its 95 % interval before the seam, its department and Bolivia (the
  population-weighted means of `agg.json`), a rule and dots on the timeline's year (`trajectory`'s
  `mark`), and a legend below the chart that names each line and gives its value in that year (one
  column in a narrow panel, three when the panel spans the row). The chart draws no names at the line
  ends (`endLabels: false`), so names never collide with the lines or with each other. Linear scale by default, Log on
  demand. It opens on Santa Cruz de la Sierra (`070101`), whose light rises to 2018 and then falls
  while Bolivia's keeps rising. A click on either map picks another municipality: panel 2 by its
  canvas paths, panel 1 by `geoContains` at the inverted point. A hover label on both maps gives the
  name and the year's value. The keyboard way is the panel's own search box (`hotkey={false}`, so
  ⌘K stays with the header). "Explore" opens the Explorer on the same unit and series.
- **Layout:** three columns from `xl`; at `md`–`lg` the two maps share a row and panel 3 spans it
  below; one column on phones. Each figure is a CSS subgrid (caption, panel, legend), so the panels
  line up whatever the caption length.
- **Playback:** the shared `Timeline` (era rail, seam gap, hollow partial years, the 2017 tick), here
  with `loop`, a controlled play state and no page-wide keys (Space must keep scrolling Home). 480 ms a
  year, 1.5 s with the "data source changes" banner at the seam, 2.6 s on 2024, then 1992 again.
- **Frames:** the 33 `_lo` frames of the series are decoded before playback starts; each year fades
  in over the previous one (which leaves once the fade ends: fading both would dim the lights
  mid-way). The hero always shows the `_lo` frames, also when paused: they keep the brightest pixel of
  each block, while a full frame shrunk by the browser would average faint lights away. A soft CSS
  glow is applied in the hero only; the Explorer's image layer shows the plain pixels.
- **Orientation:** the national border (bright line), the departments (faint lines), a faint land
  tint, and the nine department capitals labelled; the legend follows the era's stretch and marks the
  lit threshold (0.4 nW).
- **Quiet when unseen:** playback stops while the hero is off screen (IntersectionObserver). With
  `prefers-reduced-motion`, no autoplay and no fades: a still 2024.

### Explorer
```
[VIIRS-like|DMSP-like] [measure ▾] [Municipalities|Departments|Bolivia] [Level|Change|Swipe] [☐ All variables] [Satellite image]
┌──────────────── map (MapLibre; canvas fallback) ───────────────┐ ┌ read-out ──────────────┐
│                                                                 │ │ LA PAZ · MUNICIPALITY  │
│                                                                 │ │ Nuestra Señora de La Paz│
│  legend: classes + "0 = observed dark" + "not defined" hatch    │ │ 48 nW · rank 5/343     │
└─────────────────────────────────────────────────────────────────┘ │ change 2013→2024 +13%  │
 timeline 1992 ─────────── seam ┊ ─────── 2017 step ┆ ───── 2024 ▶   │ [Open profile →]       │
 one caveat line  (+n)                                              │ compare (0/4)          │
┌ trajectory 1992–2024 · Chart | Table ─┐ ┌ top 10 ┐ ┌ bottom 10 ┐  └────────────────────────┘
└ unit vs department vs Bolivia, bands ─┘ └────────┘ └───────────┘  department strip / change explainer
```
- **Change mode:** maps show log points ln((x₁+ε)/(x₀+ε)), labelled as % change. The window is always
  normalised by `changeWindow()` (§5); shift-click on the timeline sets the start year.
- **Swipe mode:** a second map, clipped, compares two years side by side. A swipe across the seam
  triggers the "crosses a change of instrument" caveat.
- **URL state:** `ds, var, year, level, mode, y0, unit, cmp, adv`. Defaults are omitted, values are
  validated, and a shared link carrying an invalid change window is normalised on load.

### Profile (`/municipality/020101`)
Breadcrumb, title, chips (type, department, INE code, geo_id, area, population at 1 July 2024), locator
SVG. Below that:
- **5 KPI tiles:** brightness where people live with rank, growth within the current era, share of land
  lit, light per person, DMSP-like growth.
- **Trajectory:** a series/measure switch, the unit against its department and Bolivia, and the
  municipal p10–p90 / p25–p75 bands from `{ds}/bands.json`; Chart | Table.
- **Two more charts:** rank over time; both series indexed (2014 = 100, DMSP-like dashed).
- **Tables:** census (population, electricity, grid, assets), SDSN SDG Atlas, anomaly flags.
- **Actions:** CSV of the unit and cite.

Each page embeds only its own profile, about 84 KB of HTML (it was 239 KB before the bands moved to a
shared file).

### Story: "From satellite pixel to municipal panel"
Sticky visual on the right, 14 steps on the left (IntersectionObserver). Every number comes from
`story.json`, which `build_data.py` computes from the panels:
- **The construction:** La Paz 2013 is a 2,042 km² unit. 12.5 % of its pixels are lit above 0.4 nW;
  its total light is 19,623.6 and its lit mean **15.70 nW**.
- **The weighting:** 697,994 WorldPop residents give a population-weighted mean of **42.54 nW**, 2.71×
  the lit mean. The contrasts are Santa Cruz 2.0×, El Alto 1.65× and Tito Yupanqui 0.455×; the median
  unit is 0.58×.
- **The weight swap:** the unconstrained weight gives 21.14 nW.
- **The DMSP-like twin:** lit mean 53.23 DN, population-weighted mean 138.94 DN, 68 % of the light
  modelled above DN 63.

The pixel grid is a labelled schematic that uses the real numbers.

### Docs
Each page has a left tree in three groups (Guide and methods · Teaching · Audit trail), plus a VIIRS-like
| DMSP-like switch and links to the source summaries. A right "On this page" TOC appears at ≥ 1280 px. The
header names the source file and its sha256. Formulas render with KaTeX; wide ones scroll inside the
column.

**Cross-links** (`scripts/rehype-doc-links.mjs`): every mention of a limitation (`L03`), decision (`D29`)
or claim (`VAL-01`) links to its row, with the row's headline as a tooltip, and inline code that names a
variable links to its row in the DATA_GUIDE dictionary. Defining rows get anchors and a highlight when
targeted. An ID written after the other series' name ("VIIRS-like D29" in a DMSP-like doc) links to that
series. Code blocks, headings, links and math are left alone. On the Spanish site, links between docs
stay under `/es/`.

### Data (`/data/{ds}`)
Groups come from `catalog.json`:
- **Groups:** panel, ready-to-map, annual rasters, benchmarks, diagnostics, notebooks, code, licence.
- **Each file row:** format, title, file name, size, rows × columns, sha256 and a Download button.
- **Annual rasters:** one line of grid facts (dtype, units, resolution, size, EPSG:4326, total size),
  then the 33 GeoTIFFs as a grid of year chips (download links; file, size and sha256 in the tooltip),
  then the README as an ordinary row.
- **The aside:** code tabs (Python, geopandas, R, Stata) reading from the site URLs; five Colab notebooks
  and GeoLibre projects for four measures (both work once the repo and site are public); cite (APA /
  BibTeX copy) and "before you use".
- **Shared files** (`/data/shared`): the boundaries and benchmark tables, byte-identical in both
  packages and published once, with their own snippets and a sources card.

### Analysis pages
All four share `src/components/analysis.tsx` (file loading, selectors, `growth`, `spearman`, Fisher-z
intervals, sortable headers). Growth is always computed within one era (`changeWindow`).
- **Rankings:** series, measure, year and department pickers. "343 lives": every trajectory, faint, with
  p10–p90 and p25–p75 bands and Bolivia in white; a picked unit or department is highlighted. A sortable
  ranking table with growth from the era's first full year; a strip plot by department; a department and
  Bolivia table with total and residential light.
- **Compare the series:** three explainer cards; Spearman ρ between the series by year (both seams and the
  2017 step marked); a growth scatter for four same-era windows (1993→2011, 2014→2024, 2014→2016,
  2017→2024) on log1p axes with the diagonal, leaving out units dark at both ends; Bolivia indexed; the 15
  largest rank disagreements in a chosen year.
- **Validation:** the QUALITY §1 fitness verdicts as expandable rows; scatters against census population,
  electricity and the asset index, and any of the 68 Atlas indicators, with ρ and its interval; an Atlas
  forest plot (expected sign coloured; composites left out); department GDP small multiples, each era
  indexed to its first full year ("a consistency check, not an estimate"); the executed notebook.
- **Anomalies:** filters for series, measure, type, era, corroboration, candidates and the shortlist; a
  flag-count map; the 25 most-flagged units; for a picked unit, its four measures with the flags drawn as
  rules, a flag table with context tags, and "how to read a flag".

### Glossary, source papers, About
- **Glossary:** parsed at build time from PRIMER §8 of both series; a word both define the same way shows
  once, otherwise each series' meaning is labelled. Spanish meanings are keyed by the English cell, so an
  edited PRIMER row falls back to English and the build warns. Nine site words (era, seam, partial year,
  the 2017 step, …) link to their QUALITY / DECISIONS rows. A filter box narrows both lists.
- **Source papers:** short summaries written for the site from the local copies (which stay unpublished):
  how each source is built and checked, the limits its authors note, how the panel uses it, the DOIs of the
  paper, data and code. Doc links to the full texts now land here.
- **About:** what is here, what lights can and cannot tell, authorship and citation, licences (CC BY 4.0;
  the sources' own terms in L17), how the site is built, and the data build date.

## 5. Measures and caveat rules

### Curated measures (`scripts/measures.json`)

| id | EN / ES | Series | Scale |
|---|---|---|---|
| `ntl_pw_mean` (default) | Brightness where people live / Brillo donde vive la gente | both | log |
| `ntl_sum` | Total light / Luz total | both | log |
| `ntl_pc_census` | Light per person / Luz por habitante | both | log |
| `lit_share` | Share of land lit / Territorio iluminado | both | log |
| `ntl_mean_lit` | Brightness of lit areas / Brillo de las zonas iluminadas | both | log |
| `nonres_share` | Light where nobody lives / Luz donde no vive nadie | both | linear |
| `ntl_sum_res` | Residential light / Luz residencial | VIIRS-like | log |
| `pop_census` | Population (census) / Población (censo) | VIIRS-like | log |
| `lit_share_t` | Brightly lit land (DN > 9) / Territorio con luz intensa | DMSP-like | log |
| `gt63_share` = `ntl_sum_gt63 / ntl_sum` | Modelled bright-core share / Núcleo brillante modelado | DMSP-like | linear |

"All variables" opens every other numeric column of the panel; these load lazily from `{ds}/var/*.json`.

### Department and national aggregates (`agg.json`)
- **Totals:** Σ.
- **`ntl_pw_mean`:** Σ(pw·pop_2024) / Σ pop_2024.
- **`ntl_mean_lit`:** Σ ntl_sum_lit / Σ n_px_lit_w.
- **`lit_share`:** Σ n_px_lit_w / Σ n_px_valid_w.
- **`ntl_pc_census`:** Σ ntl_sum / Σ pop_census.
- **`nonres_share`:** weighted by `ntl_sum`.
- **`gt63_share`:** Σ ntl_sum_gt63 / Σ ntl_sum.

Whole-pixel counts are never summed. The national figures quoted in the dictionaries are build assertions.

### Colour classes
- **Fixed scale:** each dataset × measure × level keeps one scale across all 33 years.
- **Log measures:** t = ln(1 + x/ε), with ε from the dictionary's `ln_<var>` rows, in 9 equal steps of t
  between p0.5 and p99.5. The legend shows "≥ max".
- **Missing values:** 0 is "observed dark" (solid `#1d3236`); not defined is a hatch over `#0e2125`.
- **Change maps:** breaks at [−1, −0.4, −0.1, 0.1, 0.4, 1] log points.

### Year rules (`src/lib/eras.ts`, tested in `scripts/tests/eras.test.mjs`)
- **Eras and seams:** seams fall at VIIRS-like 2011 | 2012 and DMSP-like 2013 | 2014. VIIRS-like 1992
  and 2012 are partial years (hollow markers). A dotted rule marks the January 2017 VIIRS input step.
- **`changeWindow(ds, y0, y1)`:** returns a window inside one era, always with y0 < y1.
  - The end year is kept unless it is the first year of its era. Then it becomes the start and the window
    runs to the era's last year.
  - A valid start is kept. Otherwise the start is the era's first full year.
  - Tests cover all 2 × 33 × 33 year pairs.
- **`defaultWindow(ds, year)`:** the read-out window. It never starts on a partial year.
- **Badges:** [Reconstructed] [VIIRS] [DMSP] [VIIRS-derived] [Partial year].
- **Conditional caveat line:** partial year, window crossing the seam (swipe), window crossing the 2017
  step (QUALITY L25 / L02).
- **Reharmonized panels (`viirs_rh`, `dmsp_rh`) are "bridged":**
  - `sameEra` is always true, and `crossesStep` is false;
  - windows may run across the seam, over 1992–2024;
  - lines run through the seam, which is drawn as a dashed "linked here" rule;
  - the 2017 rule goes;
  - values before the seam carry a 95 % band;
  - the badge before the seam is [Linked].

## 6. Visual system

- **Theme:** GDO-Bolivia "night sky". Page `#071417`; surfaces `#0b1e22 / #122b30 / #1b3c42`; ink
  `#f2f7f6 / #a9bebb / #87a09d`; rose accent `#dc4a63`. Inter (self-hosted on the site; Google Fonts in the
  preview); tabular figures.
- **Charts (Observable Plot):**
  - lines are split by `z: id|era`, so they break at seams;
  - era band, seam rule, dotted 2017 rule, hollow partial-year markers;
  - direct labels nudged apart at ≥ 13 px;
  - a `pointerX` tip on every chart;
  - a Chart | Table toggle on every trajectory.
- **Plot gotcha:** `dx`, `dy` and `strokeDasharray` are constants, never functions. A function is
  silently ignored, so a per-series dash is drawn as one mark per series.

### Palettes and validator results (dataviz `validate_palette.js`, re-run 2026-12-03)

| Set | Colours | Result |
|---|---|---|
| NIGHT, sequential, 9 steps | `#6e2e87 #a02c78 #c83852 #e05533 #ea7a09 #eca004 #ecc13d #f0de72 #faf6af` | **pass** vs map background `#071417`: monotone L, ΔL ≥ 0.06, hue spread 30°, darkest step 2.14:1. On the card surface `#0b1e22` (legend) the darkest step is 1.97:1, just under the 2:1 floor; the legend's labelled ticks carry it |
| DIVERGING (change) | `#7fe3d6 #3fa9a0 #2a7a74` · `#454d4f` · `#93692c #c9953f #f1dcae` | each arm **passes** the ordinal checks (warm: hue spread 13°, 3.83:1; cool: 3°, 3.69:1); the grey midpoint is deliberately low-contrast ("no change") |
| SERIES | VIIRS-like `#d98a26`, DMSP-like `#27aa9c` | **pass**: CVD ΔE 13.6 (protan), normal 21.9, all ≥ 3:1 |
| COMPARE (5 slots) | `#dc4a63 #338ced #d28e05 #9887ef #0aac23` | **pass**: CVD ΔE ≥ 21.6 adjacent (tritan 10.8), normal ≥ 28.4, all ≥ 3:1 |

Colours follow the entity, never its rank: the selected unit is always slot 0.

## 7. Architecture

**Stack:** Astro 5 (static output) + Preact islands + Tailwind 4 + MapLibre GL + Observable Plot +
Pagefind + KaTeX; Python 3.11+ (uv) for the data build; mapshaper for geometry.

```
site/
  DESIGN.md  package.json  astro.config.mjs (SITE_URL, SITE_BASE)
  scripts/   geo.mjs · build_data.py · docs_sync.mjs · rehype-doc-links.mjs · geolibre.mjs · make_notebooks.py
             imagery.py · measures.json · pyproject.toml · tests/eras.test.mjs
  src/lib/        data · links · eras · scales · palette · format · stats · cite · profile · glossary · sources
  src/components/ Header Search Footer MapView Timeline Explorer HomeView ProfileView StoryView DataView SmallViews charts
                  analysis RankingsView CompareView ValidationView AnomaliesView GlossaryView
  src/views/      *Page.astro (shared EN/ES bodies)     src/pages/ thin EN and es/ routes
  src/content.config.ts  (techdocs collection ← src/content/techdocs, generated)
  public/  favicon.svg · app-data/ data/ (generated) · imagery/ (generated, committed)
  artifact/ index.html · main.tsx · vite.config.mjs · pack.mjs  (hash-routed preview)
notebooks/   01_quickstart_python · 02_maps_geopandas · 03_compare_series · 04_quickstart_r · 05_zonal_statistics (generated by make_notebooks.py)
rasters/     {viirs-like,dmsp-like}/*.tif · SHA256SUMS · fetch_log.json · fetch_rasters.py · README.md (§9)
.github/workflows/pages.yml
```

- **Links:** every internal link goes through `link(route, lang, arg)`, so the base path and the
  `/es/` prefix live in one place. The preview swaps in a hash linker (`setLinker`), and `linkQ` drops
  query strings there.
- **Data loading:** `setDataBase()` points the islands at `app-data/v1/`, relative in the preview.
  Fetches are memoised.
- **Map:** colours travel as MapLibre feature-state (`c` colour, `u` hatch, `h` hover, `s` selected,
  `k/kOn` compare), with `promoteId` = `ine_mun_id` / `dept`. Changing year never re-uploads geometry.
  `cooperativeGestures` stops page scroll from zooming the map. A d3-geo canvas fallback (`CanvasMap`)
  takes over if WebGL fails. There are no glyphs or tiles: labels are HTML.
- **Tailwind 4:** component classes sit in `@layer components`, otherwise they beat utilities. MapLibre's
  CSS sets `position: relative` on the container, so map containers position with inline styles. A grid
  column that holds long unbreakable text needs `grid-cols-1` (minmax(0, 1fr)); `min-w-0` alone does not
  stop it widening the page.
- **Charts:** Observable Plot inside `PlotBox`, which is the accessible image (`role="img"` and a label)
  and strips Plot's per-mark `aria-label`s. Plot ignores functions for `dx`, `dy` and `strokeDasharray`,
  so dashed series are drawn as one mark per series.
- **Base path:** `SITE_BASE` sets Astro's base. Links in the rendered docs are root-relative and get the
  base from `rehypeBaseLinks` in `astro.config.mjs`. Tested with `SITE_BASE=/ntl4bolivia/`.

## 8. Data build

`npm run data` runs `geo.mjs` → `build_data.py` → `docs_sync.mjs` → `geolibre.mjs`, about 20 s in all.

1. **`geo.mjs`:** simplifies the boundaries (mapshaper, 7 %, shared edges kept) into `geo.topojson`
   with objects `mun` (343), `dept` (9) and `nation` (1). It also writes a 25 % version for the wide
   downloads. Ids are asserted as text.
2. **`build_data.py`:** checks every source file against its pipeline's `SHA256SUMS` and checks that the
   7 shared files are byte-identical in both pipelines. It then writes:
   - `meta.json`: units, departments, dictionaries with ε and domains, measures, ES labels;
   - per series, `{ds}/core.json`, `{ds}/agg.json` (with assertions), `{ds}/bands.json` and
     `{ds}/var/*.json`;
   - `unit/{id}.json` and `story.json`;
   - for the analysis pages: `bench.json` (census, assets, the 68 Atlas indicators, department GDP;
     283 KB), and per series `{ds}/anomalies.json` (every flag with type, window, effect, tags and
     corroboration; ~0.5 MB) and `{ds}/fitness.json` (the QUALITY §1 verdicts, parsed; fails if fewer than
     8 rows parse);
   - the downloads: panels (CSV, full CSV, `.dta`), dictionary, codebook, benchmarks, diagnostics,
     tests, notebooks, code, LICENSE, CITATION.cff, references.bib;
   - the wide ready-to-map files: CSV, a GPKG with `mun_wide` and `dept_wide`, GeoJSON, and one
     Shapefile per variable (fields ≤ 10 characters, UTF-8 `.cpg`);
   - the boundaries as GPKG and Shapefile;
   - the annual rasters, after checking `rasters/SHA256SUMS` (one GeoTIFF per year 1992–2024 or the
     build fails), to `{ds}/rasters/` with the raster README;
   - `catalog.json` and `SHA256SUMS`.

   Today: 127 files, 131.1 MB (the rasters are 66 of them, 36 MB).
3. **`docs_sync.mjs`:** copies 11 docs per series into the content collection with frontmatter (title
   EN/ES, group, order, source, sha256), and writes `_links.json`, the registry of IDs and variables for
   the cross-links (265 IDs + 60 variables VIIRS-like, 342 + 65 DMSP-like; fails if a table stops
   parsing). It rewrites the links:
   - paper full texts → the site's summary pages;
   - `references.bib` → the Data page;
   - `AGENTS.md` → GitHub;
   - pipeline docs → `/docs/…`.

   An unknown relative link fails the build.
4. **`build_rh.py`** (called by `build_data.py`, step 2), for the reharmonized packages:
   - **Checks:** each package's `outputs/SHA256SUMS`. Each panel's published columns must equal the
     original panel, `ntl_pc_rh` must equal sum / population, every 95 % bound must bracket its value,
     and the national totals must match the package's step 5.
   - **Web data:** it writes `viirs_rh/` and `dmsp_rh/` (core, agg, bands, var), with missing values
     kept as missing.
   - **`rh.json`:** the seam tests by fifth and national, the README status tables, the test results
     grouped by the series they test, national totals in both editions, link and missing counts.
   - **Downloads:** each package's panel (CSV, Stata with labels), dictionary, wide maps (CSV, GPKG,
     GeoJSON, Shapefiles), validation JSON, links, figures, corrected images, docs and code.
   - **The replication kit:** `replication/ntl4bolivia_reharmonization_kit.zip`, under 95 MB. It holds
     both packages' tracked files, the 66 rasters, the original panels' input files with their
     `SHA256SUMS`, and `replication_kit/{README.md, replicate.sh, compare_outputs.py}`. The zip is
     deterministic.
   - **Tested on 2026-12-03:** the kit was unzipped and run from an empty folder. It took 12.8 min and
     ended with REPRODUCED; every file that is not JSON was byte-identical.
5. **`geolibre.mjs`:** 16 GeoLibre projects (2 series × 4 measures × EN/ES), each a two-year swipe inside
   one era, with the Explorer's classes and colours, reading the wide GeoJSON from the site.

Built site: 768 pages and about 190 MB (downloads 105 MB, profiles 2 × 29 MB, app data 13 MB, Pagefind
about 6 MB), within the 1 GB Pages limit.

**Notebooks** (`notebooks/`, from `scripts/make_notebooks.py`, saved without outputs): Python
quick-start, maps with geopandas, comparing the two series (growth and ranks only), R quick-start, and
zonal statistics from the annual rasters (05: rasterio + exactextract; a map with the national border,
whole-pixel and coverage-weighted statistics, La Paz by hand with `rasterio.mask`, the check against the
panel, a 1992–2024 series from the 33 rasters broken at the seam, the DMSP-like case, exercises). They
read from the site (`NTL4B_BASE` overrides the URL) and ran cleanly against the local build.
`make_notebooks.py --check` fails CI if a notebook is stale.

## 9. Imagery and the annual rasters

- **The rasters** (`rasters/` at the repository root, committed): one Cloud-Optimized GeoTIFF per series
  and year, 1992–2024, cropped to the bounding box of the 343 units (W −69.6451, S −22.9066,
  E −57.4544, N −9.6696) on the source's own grid, values unchanged. They are a data product: published
  under `/data/{series}/rasters/`, listed on the Data pages, read by notebook 05, and the input of the
  web frames.
  - VIIRS-like: float32 radiance (nW/cm²/sr), 15″, 2,927 × 3,178 px, 0.4–1.8 MB a year (34 MB).
  - DMSP-like: uint16 DN, 30″, 1,464 × 1,589 px, ~40 KB a year (1.3 MB).
  - DEFLATE, 512 px tiles, **no overviews**: at ~3,000 px a side they nearly doubled the files
    (2.31 → 1.30 MB for 2024). LERC would be smaller still (0.86 MB) but not every tool reads it.
  - No masked pixel inside the box in any year (checked on every fetch), so no nodata value: 0 is dark.
  - Tags: series, year, units, source with DOI and licence (both sources CC BY 4.0), the Earth Engine
    image. `SHA256SUMS` is checked by `build_data.py` before publishing; `fetch_log.json` keeps the
    image behind each file.
- **Fetch:** `rasters/fetch_rasters.py` (run 2026-12-03 with Carlos's approval) reads each year with
  `ee.data.computePixels`: no export task, nothing written to Drive. Each request asks for the asset's
  **own grid** (CRS and affine transform, cut to the box in whole native pixels; never a metre `scale`),
  and the script checks the returned grid. Dependencies are declared inline (PEP 723):
  `uv run rasters/fetch_rasters.py`; CI never calls Earth Engine.
- **Check against the panel**, 2013 (notebook 05 runs the same check):

  | | Bolivia total light vs panel | median gap per unit | lit share, correlation |
  | --- | --- | --- | --- |
  | VIIRS-like, whole pixels (rasterio) | 257,044 vs 256,920 (+0.05 %) | 0.26 % | 0.9999 |
  | VIIRS-like, coverage-weighted (exactextract) | 256,958 vs 256,920 (+0.015 %) | 0.16 % | 1.0000 |
  | DMSP-like, coverage-weighted | 215,045 vs 215,040 | | 1.0000 |

  Total light from the rasters stays within ~0.03 % of the panel in every year, 1992–2024.
- **Web frames:** `scripts/imagery.py` turns the rasters into `public/imagery/{viirslike,dmsplike}/`
  (committed):
  1. reprojects to EPSG:3857 (nearest), because MapLibre image sources are linear in Mercator;
  2. masks everything outside Bolivia's outline;
  3. colours with a log stretch **set for each era**, to show as much light as possible: from the
     faintest light the era records (every lit pixel is drawn) to about its 95th percentile of lit
     pixels inside Bolivia (the brightest 5 % are white). Levels are comparable within an era only, so
     each era has its own scale, and the legends follow the year shown (`src/lib/imagery.ts`).

     | era | lit pixels: min, median, p95 | stretch |
     | --- | --- | --- |
     | VIIRS-like 1992–2011, reconstructed | 0.05, 0.13, 6.0 nW | 0.05 → 6 nW |
     | VIIRS-like 2012–2024, VIIRS | 0.05, 0.55, 15.9 nW | 0.05 → 16 nW |
     | DMSP-like 1992–2013, DMSP | 1, 3, 49 DN | 1 → 50 DN |
     | DMSP-like 2014–2024, VIIRS-derived | 1, 2, 51 DN | 1 → 50 DN |

     The script recomputes these and fails if a floor would hide lit pixels or a top drifts more than
     25 % from the era's 95th percentile. The ramp runs orange → amber → cream → white and is nearly
     opaque from its first step, so the faintest light reads as a clear orange. (The first fixed stretch,
     0.1 → 50 nW and 1 → 150 DN for all years, hid 40 % of the reconstructed era's lit pixels and left
     most DMSP light in dark ember.) The manifest also records the lit threshold (0.4 nW) for the legends;
  4. writes `{year}.webp` (full resolution, for the Explorer) and `{year}_lo.webp` (at most ~960 px), in
     which each pixel keeps the **brightest** value of its k × k block, k = ⌈width / 960⌉ (3 for
     VIIRS-like, 2 for DMSP-like), so a single lit village survives the reduction and the browser hardly
     shrinks the frame again (shrinking averages a lone light with its dark neighbours); plus
     `manifest.json`. About 6 minutes.
- **In the Explorer**, the "Satellite image" toggle shows the year's full frame in place of the fills,
  with its own legend (the era's stretch, from the manifest).
- **On Home**, the two-panel hero (§4).

## 10. Preview on claude.ai

`npm run artifact` builds `artifact/` with Vite: the same components behind hash routes. The routes are
`#home #explore #la-paz` (and `#m-{id}` for any profile), `#learn #which-measure #glossary #data
#data-dmsp #data-shared #docs #cite #rankings #compare #validation #anomalies #about`. `pack.mjs` copies
the web data next to the page (including `bench.json`, the anomaly and fitness files, and a
`glossary.json` parsed from the PRIMERs); bundle names are hashed.

The preview leaves out three things, all marked on the page:
- **Downloads:** disabled, because the viewer blocks them; snippets and citations get Copy buttons.
- **URL state:** not kept.
- **Docs and source summaries:** listed, not rendered.

## 11. Deployment (live since 2026-12-03)

- **Workflow:** `.github/workflows/pages.yml`, adapted from GDO-Bolivia with actions pinned to SHAs,
  `contents: read` by default and Pages write only in the deploy job:
  1. sparse checkout (skips `inputs/`);
  2. uv + Node 22 with caches; `npm ci`;
  3. `npm test` and `make_notebooks.py --check`;
  4. `npm run data` (integrity checks, web data, downloads, docs, GeoLibre);
  5. `npm run build` (`astro build && pagefind`), with `SITE_BASE=/ntl4bolivia/`;
  6. budget check (dist < 900 MB, no file > 95 MB);
  7. `upload-pages-artifact`.

  The deploy job runs only when the repo variable `PAGES_DEPLOY == 'true'`. The YAML parses and passed
  actionlint 1.7.12.
- **Every push to `main` rebuilds and redeploys the site** (about 1.5 minutes; the build itself takes
  under a minute). Set `PAGES_DEPLOY` to anything but `true` to build without deploying. A run can also
  be started by hand from the Actions tab (`workflow_dispatch`).
- **Launch, done 2026-12-03 with Carlos's approval:**
  1. a scan of the 389 files for keys, tokens and personal email addresses (none found); `.gitignore`
     keeps out the raw INE archives and both paper full texts;
  2. first commit and push to `main` (the push needed `http.postBuffer` raised, set in this clone only);
  3. the repository renamed from `project2026h-data` to `ntl4bolivia` and made public;
  4. Pages source: GitHub Actions;
  5. `PAGES_DEPLOY=true`, then a first deploying run.

## 12. Verification

- **Data build:** SHA256 and shared-file identity checks pass; national aggregates match the
  dictionaries; `ine_mun_id` stays text in every format; 11,319 rows per panel and 343 per wide file.
- **Code:** `npm test` passes (7 tests, every year pair); `tsc --noEmit` is clean.
- **Build:** `astro build` makes 768 pages; Pagefind indexes both languages. A build with
  `SITE_BASE=/ntl4bolivia/` leaves no root-relative link behind; all 1,555 in-doc anchor links
  resolve to an element on their target page.
- **Browser (Chrome, 1440 px and Chrome's narrowest window, about 485–600 px):**
  - Home, Explorer (level, change, swipe, levels), the La Paz profile, Story, Docs (KaTeX), Data and the
    small pages, in EN and ES;
  - Rankings, Compare, Validation (35 of 38 signed Atlas indicators with the expected sign) and Anomalies
    (Sorata: 16 flags on its four series) in EN and ES;
  - a 390 px check in iframes: Home, Explorer, profile, Rankings, Compare, Validation, Anomalies, Data
    (all three), Docs, Story and Glossary, none wider than the screen;
  - figures checked against the panel: La Paz 2024 48 nW, rank 5/343 and 2/87, +13 % 2013→2024;
    DMSP-like +19 % 2014→2024.
- **Accessibility:** axe-core 4 on 12 pages (Home EN/ES, Explorer, profile, the four analysis pages,
  Story, a doc page, Data, Glossary, About): no violations after the fixes (primary-button contrast,
  chart ARIA, focusable scroll regions, underlined inline links). A bar injected by the browser extension
  was excluded.
- **Preview:** checked locally on every route with no console errors, and in the claude.ai viewer, where
  the MapLibre map renders.
- **Live site** (after the first deploy):
  - 23 URLs return 200: pages in both languages, docs, the four analysis pages, Data (all three), app
    data, catalogue, panels, the search index and a GeoLibre project; a missing page returns 404;
  - four downloaded files (CSV, `.dta`, GeoPackage, a shared table) match the SHA-256 in `catalog.json`;
  - Home, Explorer and the La Paz profile render with no console errors;
  - the notebooks load from GitHub, which Colab reads; the GeoLibre files are served with
    `access-control-allow-origin: *`.
  - Not confirmed: GeoLibre itself never finished loading in the test browser, even without a project,
    so its buttons still need one check in an ordinary browser.

## 13. Open items

Decisions for Carlos:
1. **Pipeline doc fixes** (not edited, per AGENTS.md):
   - the VIIRS-like README §1/§5.2 quotes pre-v3.0 La Paz 2013 values (12.3 / 42.4) instead of
     15.70 / 42.54;
   - README §6.7 says "nine" shared names where DATA_GUIDE §5.3 says 8 names shared by 17 units.
2. **Version labels:** the VIIRS-like `.dta` labels and codebook say v3.1 and use the old script name.
   The site takes versions from CITATION.cff.
3. **GeoLibre:** open one GeoLibre button from a Data page in an ordinary browser (§12).

No build work remains from the plan. The
notebooks read the analysis panel (`_panel_full.csv`, readable column names), not the Earth Engine CSV.

## 14. Commands

```sh
cd site
npm install
npm run data        # geometry + web data + downloads + docs + GeoLibre (≈20 s)
npm run dev         # http://localhost:4321
npm run build       # astro build && pagefind
npm test            # year rules
npm run notebooks   # rewrite notebooks/ (add -- --check to test only)
npm run artifact    # claude.ai preview in artifact/dist
uv run ../rasters/fetch_rasters.py            # Earth Engine → rasters/ (needs an EE login; ask first)
uv run --project scripts scripts/imagery.py   # rasters/ → public/imagery/ (≈6 min)
```
