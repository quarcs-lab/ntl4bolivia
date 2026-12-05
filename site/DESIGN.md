# NTL4Bolivia — design document

2026-12-05 (NTL4Bolivia 1.0, released in commit `7808eaa`). This document describes the site as designed and as
built, and its known limitations.
The site is live at https://quarcs-lab.github.io/ntl4bolivia/ (repository: https://github.com/quarcs-lab/ntl4bolivia).
It lives with the code: change it when the design changes.

**What NTL4Bolivia is:** a bilingual (EN/ES) website to explore, understand, cite, download and analyse nighttime
light for Bolivia's 343 municipalities and indigenous territories (TIOCs) × 33 years (1992–2024), built around
**eight datasets** and **one common evaluation**, with a machine-readable layer for AI tools.

**The eight datasets** (`datasets/<id>/`, built by `pipelines/`, version 1.0): two light series × two kinds × two
weights.

| | plain mean over land (`-mean`) | population-weighted mean (`-pw`) |
|---|---|---|
| VIIRS-like, original | `viirs-like-original-mean` (`ntl_mean`, the default) | `viirs-like-original-pw` (`ntl_pw`) |
| VIIRS-like, reharmonized | `viirs-like-reharmonized-mean` (`ntl_mean_rh` + 95 % bounds) | `viirs-like-reharmonized-pw` (`ntl_pw_rh`) |
| DMSP-like, original | `dmsp-like-original-mean` | `dmsp-like-original-pw` |
| DMSP-like, reharmonized | `dmsp-like-reharmonized-mean` | `dmsp-like-reharmonized-pw` |

| series | source | unit, pixel | era 1 → era 2 | partial years |
|---|---|---|---|---|
| VIIRS-like | Cheng et al. (2026), doi:10.5194/essd-18-3449-2026 | radiance, nW/cm²/sr, ~464 m | reconstructed from DMSP 1992–2011 → VIIRS 2012–2024 | 1992, 2012 (April–December) |
| DMSP-like | Chiovelli et al. (2026), doi:10.1093/ej/ueaf134 | digital number (DN), ~928 m | DMSP 1992–2013 → VIIRS-derived 2014–2024 | none |

- **Original:** the source's values, reduced over the units in Earth Engine. Levels and change are comparable within
  one era only.
- **Reharmonized:** era 1 linked to era 2 unit by unit (the link and its uncertainty, by the units' common fifths),
  the January 2017 input step removed; era-1 values carry a 95 % interval.
- **The evaluation** (`evaluation/`, criteria frozen before the run) says which dataset to use for levels, for change
  within an era, and for change across the seam (none is validated for that in 1.0). The main findings
  (`FINDINGS.md`, 22 findings in four topics, every number re-derived) are on `/findings/`.
- **The legacy packages** (the four panels the site used to show) are archived in `legacy/` and linked from the
  footer; their old URLs give notice pages.

All eight share keys (`geo_id`, `ine_mun_id`: 6-digit text with a leading zero), the boundaries, the units' common
fifths, the census and atlas benchmarks and the series-wide auxiliaries (`datasets/_shared/`).

---

## 1. Principles

1. **Never compare an original dataset across a seam.** Every time axis shows the era band; lines of an original
   dataset break at the seam, and its change is only ever computed inside one era. Across the seam, the reharmonized
   datasets carry the change with its 95 % interval and the caveat that no dataset is validated for it. The two
   series are compared by growth and rank, never by level.
2. **Caveats without clutter.** The marks and badges are always there. At most one sentence of caveat is
   shown under a map or chart; any others sit behind a "+n" chip. Each caveat links to the limitation (L-code) in
   the dataset's QUALITY document that explains it.
3. **The pipeline is the single source of truth.** Docs are rendered from the datasets' Markdown, numbers are read
   from the panels at build time, and the downloads are byte-identical to the dataset files (each is checked
   against its `SHA256SUMS`).
4. **Every audience, one site.** The story, "which dataset" and the findings come first; the dense material (all
   variables, audit, replication) is one click deeper. AI tools get the same content in machine-readable form.
5. **No third parties at runtime.** No map tiles, fonts or analytics come from outside. The site works from static
   files on GitHub Pages.

## 2. Audiences and journeys (≤ 3 clicks)

| Audience | Journey |
|---|---|
| Researcher | Evaluation → the recommended dataset → Data → panel / `.dta` / wide GPKG; Docs → Methods / Quality |
| Policymaker | Search a municipality → profile; Analyze → Rankings → department |
| Student / teacher | Learn → "From pixel to panel" story → Exercises → Open in Colab |
| Journalist / public | Findings; Search → profile → cite; Home → timelapse → Explore |
| Researcher with a chat AI | AI & LLMs → llms-full.txt or a page's Markdown copy → the example prompts |
| Developer, agent | AI & LLMs → the JSON API (OpenAPI) or the local MCP server |

## 3. Information architecture

Top nav (the full menu from `xl`, so EN and ES fit; a disclosure menu below):

- **Explore**;
- **Analyze ▾**: Rankings, Compare the two series, Validation, Anomalies;
- **Evaluation · Methods · Learn · Docs · Data · AI & LLMs** (AI & LLMs in the accent colour; the Spanish menu's
  "IA y LLM" opens the English page);
- search (⌘K: municipalities first, then pages through Pagefind) and EN|ES.

The footer carries the version (from the registry), the cite link and the legacy archive.

**The dataset switch** (`DatasetSwitch`, `src/components/analysis.tsx`): series × kind × weight, kept in the URL as
`?ds=<id>`. Explorer, Rankings, profiles' trajectories, Validation and Anomalies use it; every page opens on
`viirs-like-original-mean`. The series-wide auxiliaries (total light, lit share, light per person, …) are measures
of the series (`?ds=viirs-like`) and stay era-bound in every dataset.

Spanish lives under `/es/`. The UI and story pages are bilingual; the long technical docs, the findings and the AI
page are English only and show a "solo en inglés" banner in Spanish.

| Page | Path | Status |
|---|---|---|
| Home | `/` | **built**: a dashboard of one dataset in six synced panels (a 2 × 3 grid, one column below `xl`; a sticky timeline), search, figures, the eight datasets with their recommendation badges, the seam by fifth, can / cannot / how we know |
| Explorer | `/explore` | **built**: dataset switch, the dataset's measure + series auxiliaries + All variables, levels mun/dept/nat, Level / Change / Swipe, timeline with era rail and play, read-out card, trajectory with bands (and the 95 % interval of a reharmonized dataset), top/bottom 10, department strip, compare up to 4, URL state, imagery toggle |
| Profile | `/municipality/{ine_mun_id}` ×343 | **built**: total-light headline with ranks; change within one era; trajectory with the dataset switch; census and atlas tables; anomaly flags |
| Story | `/learn/pixel-to-panel` | **built**: from the pixel to the panel value, numbers from `story.json` |
| Which dataset | `/learn/which-dataset` | **built** (the evaluation's recommendation in plain words; `/learn/which-measure` is a notice) |
| Learn hub, Docs hub, Glossary | `/learn/`, `/docs/`, `/learn/glossary` | **built** |
| Findings | `/findings/` | **built**: `FINDINGS.md` rendered, with a TOC; links to `findings.json`, the Markdown and the evaluation |
| Evaluation | `/evaluation/` | **built**, server-rendered: the recommendation by purpose, the scorecard, the criteria C1–C10 and their results |
| Methods | `/methods/` | **built**: what the eight datasets are, how they are made, the link and its interval, the seam by fifth, the replication kit |
| Docs | `/docs/{dataset}/{doc}` (11 docs × 8), `/docs/shared/readme`, `/docs/evaluation/{criteria,recommendation,scorecard}`, `/docs/sources/{cheng2026,chiovelli2026}` | **built**: rendered from the datasets, KaTeX, left tree (core, teaching, audit; project docs; sources), right TOC |
| Data | `/data/` (catalogue), `/data/{dataset}/` ×8, `/data/shared/`, `/data/replication/` | **built**: catalogue-driven; code tabs, Colab and GeoLibre links, cite; JSON-LD `Dataset` on each dataset page |
| Analysis | `/rankings/`, `/compare-series/`, `/validation/`, `/anomalies/` | **built**, for all eight datasets (§4) |
| AI & LLMs | `/ai/` (English) | **built** (§10) |
| Cite, About | `/cite/`, `/about/` | **built** |
| Notices | `/original/`, `/learn/which-measure/`, the old `/docs/{viirs-like,dmsp-like,…}/…` and `/data/{viirs-like,dmsp-like,…}/` | `noindex` pages that point to the new pages (and redirect where there is one target) and to `legacy/` on GitHub |
| 404 | `/404.html` | links to Home, Explore, Data, Findings, AI & LLMs |

The build makes 1,030 pages (EN and ES); the sitemap lists the 934 that are not `noindex`.

## 4. Page designs

### Home
```
┌ NTL4Bolivia   Explore  Analyze▾  Evaluation  Methods  Learn  Docs  Data  AI & LLMs  [search]  ES ┐
│ BOLIVIA AT NIGHT · 1992–2024                lede · [search box] · [Explore the map →] …          │
│ [VIIRS-like | DMSP-like] [Original | Reharmonized] [Plain mean | PW mean]   Same dataset, same year │
│ ┌ 1 What the satellite sees ┐ ┌ 2 What the dataset records ┐ ┌ 3 One municipality over time ┐  │
│ │ annual composite, pixels; │ │ 343 municipalities, the    │ │ the selected unit, its dept. │  │
│ │ selected unit outlined    │ │ dataset's measure (log);   │ │ and Bolivia; 95 % interval;  │  │
│ │ (click = pick)            │ │ selected outlined          │ │ [another…] [Explore →]       │  │
│ └───────────────────────────┘ └────────────────────────────┘ └──────────────────────────────┘  │
│ ┌ 4 Big and small municipal. ┐ ┌ 5 Every municipality, by dept. ┐ ┌ 6 Brightest and dimmest ───┐ │
│ │ treemap: departments, then │ │ Chuquisaca  ··•·|··•·   [Lin|Log] │ │ Top 10  ████████ 18.6 nW   │ │
│ │ municipalities; area =     │ │ La Paz    ·•··•|•···•◯            │ │ Bottom 10 (dimmest first)  │ │
│ │ people (2024 census);      │ │ dots + a box plot per department  │ │ "17 units record 0 …"      │ │
│ │ colour = panel 2's         │ │ fixed axis for all 33 years       │ └────────────────────────────┘ │
│ └────────────────────────────┘ └───────────────────────────────────┘  Selected: rank 2 of 343       │
│ [▶] 2013  ●●●●●●●●●●●●●●●●●●●●  ●●●●●●●●●●●●●   sticky at the screen's bottom while in view   │
│ Panel 2 is computed from panel 1 … Which dataset for what →                                   │
├ the eight datasets with their recommendation badges · the seam by fifth ──────────────────────┤
└ four doors: Research · Policy · Teaching · Press ─────────────────────────────────────────────┘
  Below xl:  panels 1–6 one after another down the page, the timeline sticky over them
```- **Two panels, one framing.** The left panel draws the year's frame from `public/imagery/`; the right
  is the canvas choropleth of the dataset's measure (`ntl_mean` of `viirs-like-original-mean` by default). Both fit Bolivia with the same `geoMercator().fitExtent`
  (12 px inset), and the frames are EPSG:3857, so a pixel and its municipality sit at the same spot in
  both panels. The dataset switch changes both (the imagery follows the dataset's series).
- **Panel 3, one municipality over time** (the Explorer's trajectory in brief): the dataset's measure for the
  selected municipality (with its 95 % interval before the seam on a reharmonized dataset), its department and
  Bolivia (the aggregates of `agg.json`), a rule and dots on the timeline's year (`trajectory`'s
  `mark`), and a legend below the chart that names each line and gives its value in that year (one
  column in a narrow panel, three when the panel spans the row). The chart draws no names at the line
  ends (`endLabels: false`), so names never collide with the lines or with each other. Linear scale by default, Log on
  demand; on Log the floor at three to four decades below the top trims only the bands' dark tail, never a series (a
  dim unit such as Tarvita, about 3e-5, was drawn below the axis, over the legend). It opens on Santa Cruz de la Sierra (`070101`). A click on either map or on a box of panel 4 picks another
  municipality, and so does a dot of panel 5 or a bar of panel 6: panel 2 by its canvas paths, panel 1 by
  `geoContains` at the inverted point. A hover label on the maps and the treemap gives the name and the year's value
  (panels 5 and 6 use Plot's tip); it flips left near a panel's right edge and up near its bottom, as the panels clip.
  Clicks select and never freeze Plot's tip (`noSticky`). Panel 2's canvas keeps its projected outlines per size
  (`CanvasMap`), so a year's redraw only fills them; its accessible name follows the language, dataset and year. The keyboard way is the panel's own search box (`hotkey={false}`, so
  ⌘K stays with the header). "Explore" opens the Explorer on the same unit and dataset.
- **Panel 4, big and small municipalities** (`PopTreemap.tsx`, d3-hierarchy): a treemap of the 343 units nested in
  their nine departments, both sorted by population (squarified tiling). A box's area is the unit's people in the
  2024 census (`popc24` in `meta.json`); its colour is panel 2's colour for the same dataset and year (the hero passes
  the same colour map), so the two panels always agree and the treemap plays with the timeline. Each department is
  outlined and labelled with its share of the people ("La Paz · 27 %"; just the name where both do not fit); boxes
  large enough carry the name and the population. A name is shown whole, or cut with "…" only when at least seven
  characters stay ("Nuestra Seño…"); a stub like "San I…" names nothing, so small boxes rely on the hover label. The
  layout depends only on the panel's size, so the boxes stay put while years and datasets change. Hover: a light
  outline on the box, and its name, department, people and the year's value. The selected and hovered outlines are at
  least 6 px a side, so a unit of a pixel or two still shows them. A department gets its label strip only if its box
  is tall enough (on a phone Pando's is not, and a strip would have left its 15 units, Cobija among them, no height).
  Labels switch from light to dark ink at a fill luminance of 0.18, where both give the same contrast. Until the data
  arrive the boxes take the maps' "not defined" colour, not "observed dark". A click selects the municipality
  everywhere (panel 3's chart, the outline on both maps and on the treemap). Under the legend, the selected unit's
  people and value, and below `xl` a link back up to panel 3.
- **Panel 5, every municipality by department** (`DashPanels.tsx`): the Explorer's strip (`deptStrip`): one dot per
  unit on its department's row, the selected unit ringed, Linear | Log (log by default). Over each department's dots
  lies a semi-transparent box plot (`box: true`; the Explorer's strip has none): the box from the 25th to the 75th
  percentile, the median as a tick, whiskers to the furthest values within 1.5 × the interquartile range (Tukey), so
  the dots beyond them read as outliers (`boxStats`). Quantiles are type 7; between two positive values on a log scale
  the interpolation is geometric and the fences are on log values, so the box is the one the axis shows. Units at 0
  count: they are rings at the axis's left edge, on the log scale too (`zeros: true`), with their number in the legend
  ("0 = observed dark (249), at the left edge"). A box of the lit units alone would hide that in an early DMSP-like
  year most of a department is dark (La Paz 1992: 78 of 87 at 0, so its box and median sit at the edge and its nine
  lit units are outliers); as the years play the rings thin out. Checked against the panel CSV, zeros included
  (La Paz, VIIRS-like, plain mean, 1999: Q1 0.000516, median 0.00272, Q3 0.0182 nW, the same on the page). The axis is fixed for the dataset over 1992–2024, so the dots and boxes move while the years
  play: how each department's distribution shifts and spreads over time. Linear: 0 to the largest value. Log: up to the
  largest value, and from the 0.1 % quantile of the positive values rounded down to a power of ten (`useRange`). The
  smallest positive values are real but rare: the population-weighted DMSP-like series reaches 1e-9, which would give
  the axis eleven decades with the data in the top six. The few unit-years below the low end (0 to 8 of a dataset's
  11,319) are drawn at the axis's left edge too (`clamp`), and the legend says so. The header names the unit
  (nW/cm²/sr or DN). For screen readers, a hidden list gives each department's count, median, middle half and range.
- **Panel 6, brightest and dimmest** (`DashPanels.tsx`): the Explorer's ranked bars (`rankBars`, the series colour,
  the selected unit in the accent) for the ten highest values of the dataset's measure in the year and the ten lowest
  above 0 ("Bottom 10 with light"); ties keep `units.csv` order, as in the Explorer. Units at 0 tie at the very bottom
  (up to 181 in a DMSP-like year), so ten of them would be an arbitrary pick: a line under the list counts them
  ("Below these, 181 of the 343 units tie at 0 (observed dark) in 2003"). Each list has its own scale, said in the
  header ("own scale"), and the dim list's bars are faded (`fade: 0.55`). The rows are compact (`rowH: 16`,
  `fontSize: 10.5`; the Explorer keeps 24 and 11) so both lists fit the 500 px panel; the right margin grows with the
  longest value label ("0.0000574 nW"), so the values stay inside a phone-width panel. A click anywhere on a row (the
  name too) selects that unit: the row comes from the y scale, not from the tip's pointer, which misses names far from
  a long bar. Hidden ordered lists give screen readers both rankings. Under the panel, the selected unit's rank
  (1 + the units with a higher value, ties named).
- **Layout:** the owner's design is a dashboard of two rows and three columns on a computer: row 1 is panels 1–3,
  row 2 panels 4–6. From `xl` the figures are cells of a three-column grid, each a CSS subgrid (caption, panel, legend) so the
  panels of a row line up whatever the caption length. Below `xl` (tablets and phones) the six figures follow one
  another down the page, in order, with the sticky timeline over them: the owner found scrolling more natural there
  than tabs (which an earlier version had). There panel 3 is out of sight when a click in panels 4–6 changes the
  selection, so each of them carries a link back up to it ("See it over time (panel 3) ↑"; `scroll-mt-20` keeps
  the panel clear of the sticky header); from `xl` the links are hidden. Every panel redraws itself on resize.
- **Playback:** the shared `Timeline` (era rail, seam gap, hollow partial years, the 2017 tick), here
  with `loop`, a controlled play state and no page-wide keys (Space must keep scrolling Home). It is the dashboard's
  key control, so it is always at hand: `position: sticky` at the bottom of the screen while any part of the
  dashboard is in view (with a shadow, over the panels), and back in its place under the panels at the end. 480 ms a
  year, 1.5 s with the "data source changes" banner at the seam, 2.6 s on 2024, then 1992 again. The banner floats
  just above the card (solid, wrapping), so on a phone it neither widens the page nor moves the layout; each era label
  is cut to its era's width (the reharmonized names would overlap on a phone). The button shows the reader's choice
  (`want`), so Pause works while the frames still load or the hero is off screen.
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
- **Dataset switch** (§3), then the measure: the dataset's own measure (default), the series auxiliaries, or "All
  variables" (the panel's other numeric columns, loaded lazily from `ds/<id>/var/*.json`).
- **Change mode:** maps show log points; the window is always normalised by `changeWindow()` (§5). On a
  reharmonized dataset a window may cross the seam; the read-out then gives the interval.
- **Swipe mode:** a second map, clipped, compares two years. On an original dataset a swipe across the seam
  triggers the "crosses a change of instrument" caveat.
- **URL state:** `ds, var, year, level, mode, y0, unit, cmp, adv`. Defaults are omitted, values are validated, and
  a shared link carrying an invalid change window is normalised on load.

### Profile (`/municipality/020101`)
Breadcrumb, title, chips (type, department, INE code, geo_id, area, population), locator SVG. Then: the total-light
headline with national and department ranks; change within one era; the trajectory with the dataset switch, the unit
against its department and Bolivia and the municipal bands; the census (population, electricity, assets) and SDSN
atlas tables; anomaly flags; CSV of the unit and cite. Each profile also has a Markdown copy (`index.md`) with its
values in all eight datasets.

### Docs
A left tree in three groups (core, teaching, audit) for the dataset in view, a dataset switch, the project docs
(shared files, the evaluation) and Findings, and the source summaries. A right "On this page" TOC from 1280 px.
Formulas render with KaTeX. **Cross-links** (`scripts/rehype-doc-links.mjs`): every limitation (`L03`), decision
(`D29`) or claim ID links to its row with the headline as a tooltip, and inline code that names a variable links to
its dictionary row; an unknown relative link fails the build.

### Data (`/data/…`)
Each page serializes only its own files from `catalog.json` (the index gets counts). File rows: format, title,
name, size, rows × columns, sha256, download. The aside: code tabs (Python, R, Stata), five Colab notebooks,
GeoLibre projects, cite. The shared page carries the boundaries, benchmarks, auxiliaries, shared rasters, Earth
Engine exports (one ZIP), the 66 source rasters and the evaluation files. The replication page carries the kit
(§8).

### Analysis pages
All four share `src/components/analysis.tsx` (file loading, the dataset switch, `growth`, `spearman`, Fisher-z
intervals, sortable headers). Growth on an original dataset is always computed within one era.
- **Rankings:** dataset, measure, year and department pickers; every trajectory with bands; a sortable ranking table;
  a strip plot by department; departments and Bolivia.
- **Compare the two series:** Spearman ρ by year with the number of units lit in both series; growth scatters in
  the common within-era windows, leaving out units dark at an end (their count is shown); Bolivia indexed; the
  largest rank disagreements.
- **Validation:** for all eight datasets: the evaluation's results for the dataset, scatters against census
  population, electricity, assets and the SDSN atlas indicators with ρ and its interval, department GDP small
  multiples, and the executed validation notebook.
- **Anomalies:** for all eight: filters, a flag-count map, the most-flagged units, a picked unit's series with its
  flags, and the executed anomaly notebook.

### Glossary, source papers, About
- **Glossary:** parsed at build time from the PRIMER's table "The words, in one table" (the build fails if fewer
  than 10 rows parse), plus the site's own words.
- **Source papers:** summaries written for the site (the full texts stay unpublished), with DOIs and how the
  datasets use each source.
- **About:** what is here, what lights can and cannot tell, authorship and citation, licences, how the site is built.

## 5. Measures and caveat rules

### Measures (`scripts/measures.json` → `app-data/v2/meta.json`)

| id | EN / ES | where | scale |
|---|---|---|---|
| `ntl_mean` (default) | Mean light over land / Luz media sobre tierra | the two original `-mean` datasets | log |
| `ntl_pw` | Brightness where people live / Brillo donde vive la gente | the two original `-pw` datasets | log |
| `ntl_mean_rh` | Mean light over land, reharmonized | the two reharmonized `-mean` datasets | log |
| `ntl_pw_rh` | Brightness where people live, reharmonized | the two reharmonized `-pw` datasets | log |
| `ntl_sum` | Total light / Luz total | series auxiliaries | log |
| `ntl_pc_census` | Light per person / Luz por habitante | series auxiliaries | log |
| `share_lit` | Share of land lit / Territorio iluminado | series auxiliaries | linear |
| `ntl_mean_lit` | Brightness of lit areas / Brillo de las zonas iluminadas | series auxiliaries | log |
| `share_litt` | Brightly lit land (DN > 9) | DMSP-like auxiliaries | linear |
| `gt63_share` | Modelled bright-core share | DMSP-like auxiliaries | linear |
| `pop_census` | Population (census) / Población (censo) | series auxiliaries | log |

### Department and national aggregates (`ds/<id>/agg.json`)
- plain mean: Σ(m · n_px) / Σ n_px (land pixels of the year);
- PW mean: Σ(pw · pop_wp_2024) / Σ pop_wp_2024;
- reharmonized lo/hi: the same weights applied to the bounds, labelled as an envelope (not an interval of the
  aggregate; the API and the MCP server compute the aggregate interval from the fifths' common link error);
- totals: Σ. Whole-pixel counts are never summed. The national figures in the documents are build assertions.

### Colour classes
- **Fixed scale:** each dataset × measure × level keeps one scale across all 33 years.
- **Log measures:** 9 equal steps of log between p0.5 and p99.5; the legend shows "≥ max".
- **Missing values:** 0 is "observed dark" (solid `#1d3236`); not defined is a hatch over `#0e2125`.
- **Change maps:** breaks at [−1, −0.4, −0.1, 0.1, 0.4, 1] log points.

### Year rules (`src/lib/eras.ts`, tested in `scripts/tests/eras.test.mjs`)
- **Eras and seams:** VIIRS-like 1992–2011 | 2012–2024 (change from 2013: 2012 is partial), DMSP-like
  1992–2013 | 2014–2024. VIIRS-like 1992 and 2012 are partial years (hollow markers). A dotted rule marks the
  January 2017 input step on the original datasets.
- **`changeWindow(ds, y0, y1)`:** returns a window inside one era (original datasets), always with y0 < y1, never
  starting on a partial year; tests cover every year pair for all ten keys.
- **Reharmonized datasets:** windows may cross the seam; lines run through it, drawn as a dashed "linked here"
  rule; values before the seam carry a 95 % band and the badge [Linked]; the 2017 rule goes.
- **Badges:** [Reconstructed] [VIIRS] [DMSP] [VIIRS-derived] [Linked] [Partial year].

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

**Stack:** Astro 5 (static output) + Preact islands + Tailwind 4 + MapLibre GL + Observable Plot + d3-geo and
d3-hierarchy (the home dashboard) + Pagefind + KaTeX;
Python 3.12+ (uv) for the data build; mapshaper for geometry; the MCP server in Python (`mcp/`).

```
site/
  DESIGN.md  package.json  astro.config.mjs (SITE_URL, SITE_BASE)
  scripts/   geo.mjs · build_data.py · api.py · docs_sync.mjs · rehype-doc-links.mjs · geolibre.mjs · make_notebooks.py
             imagery.py · measures.json · postbuild.mjs (sitemap) · check_links.mjs · replication_kit/ · tests/
  src/lib/        data · links · eras · evaluation · legacy · scales · palette · format · stats · cite · glossary · sources · aiContent
  src/server/     load.ts (build-time reads) · ai.ts (llms.txt, llms-full.txt, the Markdown copies)
  src/components/ Header Search Footer MapView Timeline Explorer HomeView PopTreemap DashPanels ProfileView StoryView DataView SmallViews
                  charts analysis RankingsView CompareView ValidationView AnomaliesView EvaluationView MethodsView GlossaryView
  src/views/      *Page.astro (shared EN/ES bodies; AiPage, FindingsPage, NoticePage, DocPage …)
  src/pages/      thin EN and es/ routes; llms.txt.ts · llms-full.txt.ts · robots.txt.ts · [...md].md.ts · 404.astro
  public/  favicon.svg · imagery/ (committed) · app-data/ data/ api/ evaluation/ geolibre/ mcp/ (generated)
mcp/         the MCP server (pyproject.toml, src/ntl4bolivia_mcp/, tests/)
notebooks/   01–05, generated by site/scripts/make_notebooks.py
```

- **Links:** every internal link goes through `link(route, lang, arg)`, so the base path and the `/es/` prefix live
  in one place; links in the rendered docs get the base from `rehypeBaseLinks`.
- **Absolute URLs** (the API, llms files, Markdown copies, GeoLibre, the sitemap) join `SITE_URL` (the origin,
  default `https://quarcs-lab.github.io`) and `SITE_BASE` (the path, default `/ntl4bolivia/` in the data scripts).
- **Data loading:** the islands read `app-data/v2/`; fetches are memoised. Each page serializes only what it shows.
- **Map:** colours travel as MapLibre feature-state, with `promoteId` = `ine_mun_id` / `dept`; changing year never
  re-uploads geometry; a d3-geo canvas fallback takes over if WebGL fails; no glyphs or tiles.
- **Charts:** Observable Plot inside `PlotBox` (the accessible image). Plot ignores functions for `dx`, `dy` and
  `strokeDasharray`, so dashed series are drawn as one mark per series.
- **Head:** `Base.astro` writes the canonical URL, hreflang (EN, ES, x-default), Open Graph, the JSON-LD a page
  passes, `rel=alternate type=text/markdown` (English pages) and `rel=help` → `llms.txt`.

## 8. Data build

`npm run data` runs `geo.mjs` → `build_data.py` → `docs_sync.mjs` → `geolibre.mjs` → `npm run mcp` (about a minute).

1. **`geo.mjs`:** simplifies `datasets/_shared/boundaries/bolivia343.geojson` (mapshaper) into `geo.topojson` with
   `mun` (343), `dept` (9) and `nation`, joined with `units.csv`; fails on any unit it cannot join.
2. **`build_data.py`** (reads `pipelines/registry.py`; no hard-coded dataset lists):
   1. **integrity:** each dataset's `SHA256SUMS` strictly (no unlisted file), `_shared/SHA256SUMS`,
      `rasters/SHA256SUMS`, the evaluation files;
   2. **panels:** balanced 343 × 33 in `units.csv` order; the measure column is the registry's; `variables.csv`
      lists the panel's columns;
   3. **identities:** `ntl_sum = ntl_mean × n_px`; Σ `pop_wp_2024` equals the notebook summary; reharmonized era 1 =
      original × exp(`link_ln`) (DMSP-like 2009 apart); lo ≤ v ≤ hi; `flag_rh_dark` ⇒ v = 0;
   4. **web data** (`public/app-data/v2/`, 7 MB): `meta.json`, `geo.topojson`, `ds/<id>/{core,agg,bands,anomalies,
      summary}.json` and `var/`, `ds/<series>/` (auxiliaries), `unit/<ine>.json`, `bench.json`, `evaluation.json`,
      `story.json`;
   5. **downloads** (`public/data/`, 824 files, 386 MB): each dataset mirrored byte for byte and re-checked, plus its
      wide maps (CSV, GPKG with `municipalities` and `departments`, GeoJSON, Shapefile ZIP); the shared files with a
      boundaries GPKG and the Earth Engine exports as one ZIP; the 66 source rasters; the evaluation files (also at
      `/evaluation/`, where the executed notebooks' relative links land); the **replication kit**
      (`replication_kit/build_kit.py`: the part of the repository that `run_all.sh --downstream` reads, an explicit
      list filtered by `.gitignore`, without WorldPop and the reharmonized pixel rasters, which the run rebuilds;
      one deterministic ZIP of 83.6 MB with `replicate.sh`, `compare_outputs.py` and a README); `catalog.json` and
      `SHA256SUMS`; no file over 95 MB;
   6. **the JSON API** (`public/api/v1/`, `scripts/api.py`, 17 MB; §10).
3. **`docs_sync.mjs`:** 11 docs × 8 datasets, the shared README and the evaluation's documents into the content
   collection, with frontmatter and the registry of IDs and variables for the cross-links.
4. **`geolibre.mjs`:** 16 GeoLibre projects (8 datasets × EN/ES), each a two-year swipe inside one era.
5. **`npm run mcp`:** builds the MCP wheel into `public/mcp/` and writes `tools.json` from the server itself
   (`python -m ntl4bolivia_mcp.describe`), which the AI page reads.

`npm run build` = `astro build` + Pagefind + `postbuild.mjs` (the sitemap, from the built pages without `noindex`,
with hreflang alternates). The built site is 565 MB (downloads 386 MB, profiles 2 × 34 MB, the API 17 MB, imagery
12 MB, app data 7 MB, Pagefind 6 MB), within the 1 GB Pages limit.

**Notebooks** (`notebooks/`, from `scripts/make_notebooks.py`, saved without outputs; `--check` fails CI if one is
stale): 01 Python quick start (`viirs-like-original-mean`, change within an era, the reharmonized dataset across the
seam with its interval); 02 maps from the wide GeoPackage; 03 the two PW originals compared by rank and growth,
units dark at an end left out and counted; 04 R quick start; 05 zonal statistics, which rebuilds `ntl_mean`,
`n_px` and `ntl_pw` from the source raster and the shared rasters and checks a reharmonized raster (§9). They read
from the site (`NTL4B_BASE` overrides it); all five ran against the local build on 2026-12-04 (04 through Rscript).

## 9. Imagery and the annual rasters

- **The rasters** (`rasters/` at the repository root, committed): one Cloud-Optimized GeoTIFF per series
  and year, 1992–2024, cropped to the bounding box of the 343 units (W −69.6451, S −22.9066,
  E −57.4544, N −9.6696) on the source's own grid, values unchanged. They are a data product: published
  under `/data/sources/{series}/`, listed on the shared Data page, read by notebook 05, and the input of the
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
- **Check against the panel** (notebook 05, 2013): with the unit labels Earth Engine used
  (`datasets/_shared/rasters/units_ee_15s.tif`), the water band of the year and the salt mask, `np.bincount`
  rebuilds `n_px` exactly and `ntl_mean` and `ntl_pw` within 4.4e-10 (relative) in every unit; DMSP-like the
  same. rasterio's centre rule reproduces `units_15s.tif` pixel for pixel; Earth Engine assigns 63 of
  5.2 million pixels differently (`_shared/membership/`).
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
- **On Home**, panel 1 of the dashboard (§4).
## 10. The AI layer

For researchers with a chat AI, developers and agents, and students and teachers (owner, Phase 5). English only.
No on-site chat.

- **`/ai/`, "AI & LLMs"** (`src/views/AiPage.astro`, content in `src/lib/aiContent.ts`): what the project found
  (from `findings.json`); how to use the site with a chat AI and the rules an AI must follow; the MCP server
  (install for Claude Code, Claude Desktop, Cursor, VS Code, a clone; the tool list generated from `tools.json`; an
  example session); the JSON API (endpoints; curl, Python, R, JavaScript); example prompts by audience with copy
  buttons; the machine-readable index; citation.
- **`/llms.txt`** (llmstxt.org format, 8.5 KB): summary, the rules for AI assistants, the recommendation table, links
  to the findings, the datasets, data access and documentation. **`/llms-full.txt`** (112 KB): rules, datasets,
  findings, recommendation, scorecard, each dataset's README and caveats, the shared README, the API.
- **Markdown copies:** every English page at `<page>/index.md` (473), advertised in the page head: the docs' source
  Markdown with absolute links; generated copies for the profiles (values in all eight datasets, change within
  eras, caveats), the data pages and the interactive pages (what they show and how to get their data).
- **JSON API** (`/api/v1/`, static, CORS open): `index.json`, `openapi.json` (OpenAPI 3.1), `datasets.json`,
  `datasets/<id>.json`, `datasets/<id>/years/<year>.json` (264), `datasets/<id>/departments.json`, `units.json`,
  `units/<geo_id>.json` (343), `findings.json`, `evaluation.json`; `index.html` lists them for people.
- **Discovery:** `robots.txt` allows every crawler and points to the sitemap and llms.txt; canonical URLs and
  hreflang; JSON-LD `WebSite` (Home), `DataCatalog` (`/data/`) and `Dataset` (each dataset page).
- **The MCP server** (`mcp/`, `ntl4bolivia-mcp` 1.0.0; MCP Python SDK 2.x, DuckDB, httpx): runs locally, installed
  with `uvx` from the wheel the site serves (`/mcp/`); reads the website's files and caches them (`~/.cache/
  ntl4bolivia/`, SHA-256 checked). 19 read-only tools in four groups (data lookup; findings and documents; read-only
  SQL; analyses), three resources and three prompts. Seam policy: a change across the seam is never computed on an
  original dataset; the server switches to the reharmonized dataset of the same series and weight and returns the
  change with its 95 % interval and the evaluation's caveat. SQL: one SELECT, external access and configuration
  locked, 10 s, ≤ 1000 rows. Every answer names the dataset and version and carries caveats, sources and a citation.
- **Findings** (`pipelines/docs/findings.yaml` → `FINDINGS.md`, `findings.json`): 22 findings in four topics
  (evaluation, what the light shows, data problems, methods); every number is a claim from `facts.py`, re-derived
  by `verify_claims.py`.

## 11. Deployment

- **Workflow:** `.github/workflows/pages.yml`, actions pinned to SHAs, `contents: read` by default and Pages write
  only in the deploy job:
  1. sparse checkout: everything but `legacy/` and `audit/` (the six legacy files the kit carries are added by path)
     and WorldPop;
  2. uv + Node 22 with caches; `npm ci`;
  3. `npm test` and `make_notebooks.py --check`;
  4. `npm run data` (integrity, identities, web data, API, downloads, kit, docs, GeoLibre, MCP wheel);
  5. `npm run build` (Astro, Pagefind, sitemap), with `SITE_BASE=/ntl4bolivia/`;
  6. `npm run check:links`;
  7. `uv run pytest` in `mcp/` (a real stdio client against the built site);
  8. budget (dist < 900 MB, no file > 95 MB); `upload-pages-artifact`.

  The deploy job runs only when the repo variable `PAGES_DEPLOY == 'true'`.
- **Every push to `main` rebuilds and redeploys the site.** A run can also be started by hand (`workflow_dispatch`).
- **Launched 2026-12-03** (the legacy site). NTL4Bolivia 1.0 replaced it on 2026-12-05 with one commit (`7808eaa`);
  its run (47363195778) built in 2 min 30 s and deployed in 32 s.
- **Licence:** everything in the repository (data, documents, code) is CC BY 4.0, the owner's choice at checkpoint 5
  (2026-12-05). `LICENSE` holds the legal code (Creative Commons' `legalcode.txt`); `mcp/` carries its own copy and
  `license = "CC-BY-4.0"`, so the wheel declares it; the kit carries `LICENSE` too.

## 12. Verification (2026-12-04 and 2026-12-05)

- **Pipeline:** `verify_claims` passes for the eight datasets and the findings (89 of 89 claims); `render --check`
  is up to date.
- **Data build:** every integrity check and identity passes; `ine_mun_id` stays text in every format.
- **Code:** `npm test` (9 tests) passes; `tsc --noEmit` is clean.
- **Build:** 1,030 pages; Pagefind indexes both languages; the sitemap lists 934 pages. `check_links.mjs`: 52,133
  internal links in 1,047 HTML pages and 1,107 text files (llms files, robots.txt, the sitemap, every API file, the
  Markdown copies), with anchors, and none broken. A URL on the site's origin but outside the base path counts as
  broken: the first CI replica built the API with `SITE_URL` alone and dropped `/ntl4bolivia/` from 1,771 URLs;
  every script now joins `SITE_URL` (the origin) and `SITE_BASE` (the path).
- **CI replica:** a scratch repository of exactly the files then to be committed (1,663), cloned with the workflow's
  sparse checkout (six legacy files, no `audit/`, no WorldPop), ran every step of the workflow green; its kit ZIP is
  byte-identical to the local one. The release tree has 1,666 entries: those, the two `LICENSE` files and the
  `legacy/rasters` link.
- **Narrow screens:** every page type fits a 485 px window (Chrome's narrowest), after giving the AI page's and the
  Data pages' grids a `grid-cols-1` base.
- **AI layer:** `openapi.json` validates (openapi-spec-validator, 3.1); the 20 JSON-LD blocks parse and the
  `Dataset` blocks carry name, description, licence, creator, distribution, coverage, URL and version.
- **MCP:** 22 tests through a real stdio client against the built site: values equal the panel CSVs, `find_unit`
  handles accents and INE codes, the seam policy switches to the reharmonized dataset with the right interval,
  writes and file or network access in SQL are refused, the correlation equals the evaluation's C5.
- **Notebooks:** all five executed against the local build; notebook 05 reproduces the panels from the pixels
  (§9).
- **Replication kit:** unzipped into an empty folder and run (`bash replicate.sh`): 28 minutes, peak memory 6.9 GB,
  Stata found; **REPRODUCED**. Of the 717 published files compared, 217 were rebuilt byte-identical, 131 documents,
  dictionaries and claims files were re-rendered unchanged, 24 differ in time stamps only (`.dta`, codebook PDF and
  those lines of `SHA256SUMS`) and 345 are inputs equal to their checksums; none was missing, different or not
  rebuilt. The regression gate printed `skipped` (no legacy pixel arrays in the kit) and kept its recorded result.
- **The MCP server from the served wheel:** `uvx --from <site>/mcp/…whl ntl4bolivia-mcp` against the local build: 19
  tools; El Alto 2013 → 2024 in `viirs-like-original-mean` +0.55 log points (+73 %), as the AI page's example says;
  1993 → 2024 switches to `viirs-like-reharmonized-mean` with its interval.
- **The deployed site** (2026-12-05, after the push): the pages, `llms.txt`, `llms-full.txt`, `robots.txt`, the
  sitemap, the API, the eight panel CSVs, the kit and the wheel all return 200; old URLs give their notice pages and
  unknown ones the 404 page. All 47 links in the live `llms.txt` resolve (two are URL templates, `{geo_id}` and
  `{id}/{year}`); every absolute URL in the live API keeps `/ntl4bolivia/`. The MCP server installed from the live
  wheel (`uvx --from https://quarcs-lab.github.io/ntl4bolivia/mcp/…whl`) answers from the live data: 19 tools; El
  Alto 2013 → 2024 +0.55 log points; 1993 → 2024 in `viirs-like-reharmonized-mean` 2.42 [2.15, 2.68]; 11,319 rows
  per dataset in SQL. GitHub detects the licence as CC-BY-4.0.

## 13. Known limitations

1. **Earth Engine:** the project's assets are readable by every Earth Engine user, not anonymously; `--ee` needs an
   account.
2. **The legacy codebook logs** (`legacy/*/…_codebook.log`) print a home folder path; they were public before 1.0
   and the archive is kept unchanged.

## 14. Commands

```sh
cd site
npm install
npm run data        # geometry + web data + API + downloads + kit + docs + GeoLibre + MCP wheel (≈1 min)
npm run dev         # http://localhost:4321
npm run build       # astro build && pagefind && sitemap
npm run check:links # every internal link of dist/
npm test            # year rules
npm run notebooks   # rewrite notebooks/ (python3 scripts/make_notebooks.py --check to test only)
cd ../mcp && uv run pytest                    # the MCP server against site/dist
uv run --project scripts scripts/imagery.py   # rasters/ → public/imagery/ (≈6 min)
```
