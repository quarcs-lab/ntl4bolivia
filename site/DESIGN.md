# NTL4Bolivia — design document

2026-12-05 (NTL4Bolivia 2.0; 1.0 was released in commit `7808eaa` and is kept as the GitHub release `v1.0`). This
document describes the site as designed and as built, and its known limitations.
The site is live at https://quarcs-lab.github.io/ntl4bolivia/ (repository: https://github.com/quarcs-lab/ntl4bolivia).
It lives with the code: change it when the design changes.

**What NTL4Bolivia is:** a bilingual (EN/ES) website to explore, understand, cite, download and analyse nighttime
light for Bolivia's 343 municipalities and indigenous territories (TIOCs) × 33 years (1992–2024), built around
**four datasets**, each with **many zonal statistics**, and **one common evaluation**, with a machine-readable layer
for AI tools.

**The four datasets** (`datasets/<id>/`, built by `pipelines/`, version 2.0): two light series × two kinds.

| | original | reharmonized |
|---|---|---|
| VIIRS-like | `viirs-like-original` (29 statistics; the default) | `viirs-like-reharmonized` (20 statistics, `_rh` columns + 95 % bounds) |
| DMSP-like | `dmsp-like-original` (37 statistics) | `dmsp-like-reharmonized` (20 statistics) |

| series | source | unit, pixel | era 1 → era 2 | partial years |
|---|---|---|---|---|
| VIIRS-like | Cheng et al. (2026), doi:10.5194/essd-18-3449-2026 | radiance, nW/cm²/sr, ~464 m | reconstructed from DMSP 1992–2011 → VIIRS 2012–2024 | 1992, 2012 (April–December) |
| DMSP-like | Chiovelli et al. (2026), doi:10.1093/ej/ueaf134 | digital number (DN), ~928 m | DMSP 1992–2013 → VIIRS-derived 2014–2024 | none |

- **A selection is a dataset and a statistic.** The statistics (`pipelines/registry.py` `STATS`, 37 in all) fall in
  two families: **area** statistics over the year's land pixels, a dark pixel as 0 (the plain mean `ntl_mean` is the
  headline and the default; total, minimum, percentiles, maximum, SD, CV, Gini, lit counts and shares, light per
  census person) and **people** statistics over all pixels weighted by WorldPop 2024 (the PW mean `ntl_pw` is the
  headline; PW percentiles and SD, people in lit pixels). Each dataset also carries the same statistics for the nine
  departments and Bolivia (`data/aggregates.csv`), computed over all their pixels.
- **Original:** the source's values reduced over the units by the local exact zonal engine (the source of record;
  Earth Engine and a second implementation check it). Levels and change are comparable within one era only.
- **Reharmonized:** era 1 linked to era 2 unit by unit, with **two links per unit, one per family** (the plain mean's
  for the area statistics, the PW mean's for the people statistics), the January 2017 input step removed; era-1
  values carry a 95 % interval. Statistics a multiplicative link cannot fix (counts, lit shares, the CV, the Gini)
  are only in the originals.
- **The evaluation** (`evaluation/`, criteria frozen before the run; amendment 1 relabels 1.0's eight datasets as
  the eight series `<dataset>/<ntl_mean|ntl_pw>`, with no number changed) says which dataset and statistic to use for
  levels, for change within an era, and for change across the seam (no series is recommended for that). Every other
  statistic is "not evaluated". The main findings (`FINDINGS.md`, every number re-derived) are on `/findings/`.
- **1.0 users** find notice pages at the eight 1.0 dataset ids (data and docs), notices in the 1.0 shapes at
  `/api/v1/`, and the 1.0 packages in the GitHub release `v1.0`. The pre-1.0 packages are archived in `legacy/`.

All four share keys (`geo_id`, `ine_mun_id`: 6-digit text with a leading zero), the boundaries, the units' common
fifths and the census and atlas benchmarks (`datasets/_shared/`).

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

Top nav (the full menu from `xl`, so EN and ES fit; a disclosure menu below; at `xl` the tabs and the search box are
narrower, so the Spanish row fits 1280 px, and full size from `2xl`):

- **GEE Apps · Explore · Dictionary**;
- **Analyze ▾**: Monthly series (2.1), Rankings, Compare the two series, Validation, Anomalies;
- **Evaluation · Methods · Learn · Docs · Data · AI & LLMs** (AI & LLMs in the accent colour; the Spanish menu's
  "IA y LLM" opens the English page);
- search (⌘K: municipalities first, then pages through Pagefind) and EN|ES.

The footer carries the version (from the registry), the cite link and the legacy archive.

**The selector** (`Selector`, `src/components/analysis.tsx`): **Series | Kind | Statistic**, kept in the URL as
`?ds=<id>&stat=<statistic>` (1.0's `?ds=<1.0 id>` and `?var=` are read and mapped). The statistic is a grouped menu
(level, spread, extent of light, where people live) of the statistics the frozen menu rule admits
(`lib/statistics.ts` `menuOf`); the Explorer adds "All statistics" with the near-constant ones and their note. Under
Reharmonized the statistics a link cannot rescale stay in the menu, disabled, with the reason; after a dataset switch
the statistic is kept if the dataset has it, else its family's headline (`keepStat`). The evaluated pair carries an
"evaluated" badge, every other statistic "not evaluated". Every page opens on `viirs-like-original`, `ntl_mean`.
Validation and Anomalies offer only the two evaluated statistics; Compare offers those both series carry.

Spanish lives under `/es/`. The UI and story pages are bilingual; the long technical docs, the findings and the AI
page are English only and show a "solo en inglés" banner in Spanish.

| Page | Path | Status |
|---|---|---|
| Home | `/` | **built**: a dashboard of one dataset and statistic in six synced panels (a 2 × 3 grid, one column below `xl`; a slim timeline under the selector), search, figures, the four datasets with their recommendation badges, the seam by fifth, can / cannot / how we know |
| Explorer | `/explore` | **built**: the selector with the menu and "All statistics", levels mun/dept/nat, Level / Change / Swipe (change as growth on a log scale, or a difference for shares and the Gini), timeline with era rail and play, read-out card, trajectory with bands (and the 95 % interval of a reharmonized dataset), top/bottom 10, department strip, compare up to 4, URL state, imagery toggle |
| Profile | `/municipality/{ine_mun_id}` ×343 | **built**: total-light headline with ranks; change within one era; trajectory with the selector (the plain mean, PW mean and total embedded, any other statistic from `unit/<ine>.json`); census and atlas tables; anomaly flags; a CSV of every statistic of the four datasets |
| Story | `/learn/pixel-to-panel` | **built**: from the pixel to the panel value, numbers from `story.json` |
| Which dataset | `/learn/which-dataset` | **built** (the evaluation's recommendation in plain words, the four datasets, the menu's statistics by group; `/learn/which-measure` is a notice) |
| Learn hub, Docs hub, Glossary | `/learn/`, `/docs/`, `/learn/glossary` | **built** |
| Spatial analysis with geometrics | `/learn/geometrics/{slug}` ×9 (EN only; the Spanish Learn hub shows the cards with the EN chip) | **built** (2026-12-08): a case study and eight method articles (spatial dependence, β/σ-convergence, convergence clubs, distribution dynamics, regional inequality, spatial regression, spatial panel, GWR/MGWR) applying [geometrics](https://quarcs-lab.github.io/geometrics/) 0.2.5 to `viirs-like-reharmonized` (`ntl_mean_rh`) and the SDSN IDS. Prose in `src/content/geometrics/*.mdx` (KaTeX, Shiki); every number is `<N k>` from `src/data/geometrics/<slug>.json`, tables `<Table id>`, figures `<Fig id>` = Plotly JSON in `public/geometrics/<slug>/` drawn by `components/geo/PlotlyFig.tsx` (`plotly.js-dist-min`, imported only on these pages). Registry: `scripts/geometrics_articles.json`. Each page links its Colab notebook (07–15); an `index.md` copy for AI tools |
| Findings | `/findings/` | **built**: `FINDINGS.md` rendered, with a TOC; links to `findings.json`, the Markdown and the evaluation |
| Evaluation | `/evaluation/` | **built**, server-rendered: the recommendation by purpose, the scorecard, the criteria C1–C10 and their results; `#monthly`: amendment 2's seam check of the monthly datasets (M1–M4 by fifth, the rule's verdict, the re-run on the reharmonized monthly dataset) |
| Methods | `/methods/` | **built**: the four datasets, how they are made, the statistics (definitions and the catalogue), the two links and their interval, the seam by fifth, the replication kit |
| Docs | `/docs/{dataset}/{doc}` (12 docs × 6: four annual, two monthly), `/docs/shared/readme`, `/docs/evaluation/{criteria,recommendation,scorecard}`, `/docs/sources/{cheng2026,chiovelli2026}` | **built**: rendered from the datasets, KaTeX, left tree (core, teaching, audit; project docs; sources), right TOC |
| Data | `/data/` (catalogue), `/data/{dataset}/` ×4 annual and ×2 monthly, `/data/shared/`, `/data/replication/` | **built**: catalogue-driven; code tabs, Colab and GeoLibre links (one per evaluated statistic), cite; JSON-LD `Dataset` on each dataset page. A monthly dataset's page (`MonthlyDatasetView`) offers the compressed panel (`panel.csv.gz`, `panel.dta.zip`: each decompresses to the file its SHA256SUMS lists), the aggregates and dictionary, code tabs (Stata: `xtset mun_id ym`), notebook 06 on Colab, the flags, limitations and cite |
| Analysis | `/rankings/`, `/compare-series/`, `/validation/`, `/anomalies/` | **built**, for the four datasets (§4) |
| GEE Apps | `/gee-apps/` | **built**: the four annual Earth Engine apps of `gee-apps/` (one per dataset; map the dataset's light images, click for the plain or PW mean in rings of 1, 5 and 10 km, every year), embedded one at a time under the dataset switch (`?ds=`, read after hydration: the page is server-rendered), how they work, each app and script (`src/lib/geeApps.ts`); the two monthly apps (any month mapped; a click gives the 12 months of the chosen year), listed with their app and script links; the daily app (NASA's Black Marble nights over a chosen window of 1–24 months, the map one month or one night), embedded below them (`loading="lazy"`) |
| Dictionary | `/dictionary/` | **built** (2026-12-07, after 2.2): every column of the six datasets' `panel.csv` and `aggregates.csv` (`scripts/build_dictionary.py` → `app-data/v3/dict/`; `src/lib/dictionary.ts`, `components/DictionaryView.tsx`). Dataset pills, Panel / Aggregates / Across datasets, a Beginner / Expert switch; grouped rows with search (accents ignored) and filters (start here, dashboard, evaluated, inequality, new); a card per column: the plain meaning (EN/ES), its name decoded part by part, codes, caveat, related columns, an example (a unit or zone and a period, with its series) and its typical values that year (a histogram, log bins for log-scale statistics); the expert adds the construction note (English), the facts and the column's name in the six datasets. `?ds=&file=&v=` deep links; the first dataset's panel is server-rendered; "How to read a column name" with the legend of every part; `variables.csv` and the view as CSV |
| Monthly series | `/monthly/` | **built** (2.1), client-only (§4 "Monthly series"): the two monthly datasets, any month on the map, the selection's monthly series with the annual values, its flags, its typical month by era and the year × month grid; `?ds&stat&p&u&z` |
| AI & LLMs | `/ai/` (English) | **built** (§10) |
| Cite, About | `/cite/`, `/about/` | **built** |
| Notices | `/original/`, `/learn/which-measure/`, the eight 1.0 ids (`/data/<1.0 id>/`, `/docs/<1.0 id>/<doc>/`), the pre-1.0 `/docs/{viirs-like,dmsp-like}/…` and `/data/{viirs-like,dmsp-like}/` | `noindex` pages that name the 2.0 dataset and statistic (1.0 ids, from `meta.v1`) or the archived package (pre-1.0), point to the new pages and to the release `v1.0` or `legacy/` (`src/lib/legacy.ts`) |
| 404 | `/404.html` | links to Home, Explore, Data, Findings, AI & LLMs |

The build makes 1,138 pages (EN and ES); the sitemap lists the 836 that are not `noindex`.

## 4. Page designs

### Home
```
┌ NTL4Bolivia   Explore  Analyze▾  Evaluation  Methods  Learn  Docs  Data  AI & LLMs  [search]  ES ┐
│ BOLIVIA AT NIGHT · 1992–2024                lede · [search box] · [Explore the map →] …          │
│ [VIIRS-like | DMSP-like] [Original | Reharmonized] [Statistic ▾] evaluated   Same selection, year  │
│ [▶] 2013  ·······················●··  ·············   one slim row, in its place (not sticky)    │
│           1992 · DMSP era                VIIRS era · 2024                                        │
│ ┌ 1 What the satellite sees ┐ ┌ 2 What the dataset records ┐ ┌ 3 One municipality over time ┐  │
│ │ annual composite, pixels; │ │ 343 municipalities, the    │ │ the selected unit, its dept. │  │
│ │ selected unit outlined    │ │ the statistic (log/linear);│ │ and Bolivia; 95 % interval;  │  │
│ │ (click = pick)            │ │ selected outlined          │ │ [another…] [Explore →]       │  │
│ └───────────────────────────┘ └────────────────────────────┘ └──────────────────────────────┘  │
│ ┌ 4 Big and small municipal. ┐ ┌ 5 Every municipality, by dept. ┐ ┌ 6 Brightest and dimmest ───┐ │
│ │ treemap: departments, then │ │ Chuquisaca  ··•·|··•·   [Lin|Log] │ │ Top 10  ████████ 18.6 nW   │ │
│ │ municipalities; area =     │ │ La Paz    ·•··•|•···•◯            │ │ Bottom 10 (dimmest first)  │ │
│ │ people (2024 census);      │ │ dots + a box plot per department  │ │ "17 units record 0 …"      │ │
│ │ colour = panel 2's         │ │ fixed axis for all 33 years       │ └────────────────────────────┘ │
│ └────────────────────────────┘ └───────────────────────────────────┘  Selected: rank 2 of 343       │
│ Panel 2 is computed from panel 1 … Which dataset for what →                                   │
├ the four datasets with their recommendation badges · the seam by fifth ───────────────────────┤
└ four doors: Research · Policy · Teaching · Press ─────────────────────────────────────────────┘
  Below xl:  panels 1–6 one after another down the page; below sm the timeline's track takes a line of its own
```- **Two panels, one framing.** The left panel draws the year's frame from `public/imagery/`; the right
  is the canvas choropleth of the selected statistic (`ntl_mean` of `viirs-like-original` by default; its colour domain is fixed over the 33 years at p0.5–p99.5 of the dataset and statistic, on a log scale or, for shares and the Gini, a linear one). Both fit Bolivia with the same `geoMercator().fitExtent`
  (12 px inset), and the frames are EPSG:3857, so a pixel and its municipality sit at the same spot in
  both panels. The selector changes both (the imagery follows the dataset's series). Every panel reads the statistic's record: its unit and number format (nW, DN, pixels, %, people, nW per person), scale and name.
- **Panel 3, one municipality over time** (the Explorer's trajectory in brief): the statistic for the
  selected municipality (with its 95 % interval before the seam on a reharmonized dataset), its department and
  Bolivia (`agg.json`: the same statistic over all the department's or the country's pixels, not an average of units; counts and sums are not drawn on a unit's scale), a rule and dots on the timeline's year (`trajectory`'s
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
  the selected unit in the accent) for the ten highest values of the statistic in the year and the ten lowest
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
  another down the page, in order: the owner found scrolling more natural there
  than tabs (which an earlier version had). There panel 3 is out of sight when a click in panels 4–6 changes the
  selection, so each of them carries a link back up to it ("See it over time (panel 3) ↑"; `scroll-mt-20` keeps
  the panel clear of the sticky header); from `xl` the links are hidden. Every panel redraws itself on resize.
- **Playback:** the shared `Timeline` (era rail, seam gap, hollow partial years, the 2017 tick), here
  with `loop`, a controlled play state and no page-wide keys (Space must keep scrolling Home). The owner found the
  earlier sticky, two-row card too tall and in the way of the panels, so it is now one slim row in its place, right
  under the selector (not sticky; a light card, no shadow): play, the year at 16 px, and the track of the 33 years,
  under which a hairline era rail and a 10 px caption name the two eras, "1992 · DMSP era" and "VIIRS era · 2024"
  (ES "Era DMSP", "Era VIIRS"; the same short names for every dataset, `eraShort`: era 1 always comes from DMSP and
  era 2 from VIIRS, and panels 1 and 2 use them in their era chips too; the charts' era bands keep the long names).
  About 55 px tall on a computer; below `sm` the track takes a line of its own under play and the year (about 90 px).
  480 ms a year, a 1.5 s pause at the seam, 2.6 s on 2024, then 1992 again. During the pause at the seam the second
  era's caption and rail turn rose (no banner: the earlier floating "data source changes" chip drew the eye from the
  maps); screen readers hear the message through a status line. Each era label is cut to its era's width. The
  button shows the reader's choice (`want`), so Pause works while the frames still load or the hero is off screen.
  The Explorer uses the same slim row; in Change and Swipe the "From … → To …" stays inline after the year, and the
  click / shift+click hint is in the years' tooltips and the play button's title (and described to screen readers).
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
- **The selector** (§3): series, kind and a statistic from the menu, or "All statistics" (every statistic of the
  dataset, the near-constant ones with their note: "most units share one value in 2024").
- **Change mode:** growth in log points for statistics on a log scale (`changeColor`), a difference for shares
  (percentage points) and the Gini (`diffColor`); the window is always normalised by `changeWindow()` (§5). On a
  reharmonized dataset a window may cross the seam; the read-out then gives the interval from the link of the
  statistic's family.
- **Swipe mode:** a second map, clipped, compares two years. On an original dataset a swipe across the seam
  triggers the "crosses a change of instrument" caveat.
- **URL state:** `ds, stat, year, level, mode, y0, unit, cmp, all`. Defaults are omitted, values are validated (1.0's
  `?ds=<1.0 id>`, `?var=` and `?adv=` are mapped), and a shared link carrying an invalid change window is normalised
  on load.

### Profile (`/municipality/020101`)
Breadcrumb, title, chips (type, department, INE code, geo_id, area, population), locator SVG. Then: the total-light
headline with national and department ranks; change within one era; the trajectory with the selector, the unit
against its department and Bolivia and the municipal bands (the plain mean, PW mean and total are embedded in the
page; any other statistic is read from `unit/<ine>.json`); the census (population, electricity, assets) and SDSN
atlas tables; the anomaly flags of the evaluated statistic of the selected family; a CSV of every statistic of the
four datasets (with the 95 % bounds) and cite. Each profile also has a Markdown copy (`index.md`) with the two
evaluated statistics in the four datasets and the menu's other statistics in 2024.

### Docs
A left tree in three groups (core, teaching, audit) for the dataset in view, a series and kind switch that keeps the document, the project docs
(shared files, the evaluation) and Findings, and the source summaries. A right "On this page" TOC from 1280 px.
Formulas render with KaTeX. **Cross-links** (`scripts/rehype-doc-links.mjs`): every limitation (`L03`), decision
(`D29`) or claim ID links to its row with the headline as a tooltip, and inline code that names a variable links to
its dictionary row; an unknown relative link fails the build.

### Data (`/data/…`)
Each page serializes only its own files from `catalog.json` (the index gets counts). File rows: format, title,
name, size, rows × columns, sha256, download. A dataset page lists the panel (every statistic), `aggregates.csv`
(the departments and Bolivia), the dictionary, the links (reharmonized, long by family), the wide maps of the two
evaluated statistics, the rasters (reharmonized: the mean-link and PW-link images, by year), the notebooks (validation
and anomalies per evaluated statistic, and an overview of every statistic) and the documents. The aside: code tabs
(Python, R, Stata, geopandas, rasterio, geo4bolivia), five Colab notebooks, two GeoLibre projects (one per evaluated
statistic), "Also in GDO-Bolivia", cite. **GDO-Bolivia** (2.2.1, links only): the six datasets are also in the
GeoDevelopment Observatory of Bolivia (`ntl_viirs`, `ntl_viirs_rh`, `ntl_dmsp`, `ntl_dmsp_rh`, `ntl_viirs_m`,
`ntl_viirs_m_rh`), and its package geo4bolivia (≥ 0.10) loads them. `src/lib/gdo.ts` holds every link and the
geo4bolivia tab's code (`gdoSnippet`: the log of the plain mean in the two periods of the GDO's maps, NTL4Bolivia's
own department values, both mapped in common classes; each run against geo4bolivia 0.10.0); the card names the GDO
id and links its page (with `?lang=es` in Spanish) and data folder, then geo4bolivia's documentation, its article on
breaks and monthly data and (2.2.2) its articles on the dataset (`gdoArticles`: which dataset and statistic and the
case study for all six, the lights and development for the annual ones, seasons and shocks for the monthly ones;
`hreflang="en"` on the Spanish pages), and the tab's code starts with a `# Guide:` comment to the first. Home, About,
the AI page and the llms files carry one line each, and each dataset page's Markdown copy the card, the code and the
articles (`scripts/tests/gdo.test.mjs`). The shared page carries the boundaries, benchmarks, shared rasters, Earth Engine exports, the 66 source rasters
and the evaluation files. The replication page carries the kit
(§8).

### Analysis pages
All four share `src/components/analysis.tsx` (file loading, the selector, `growth`, `spearman`, Fisher-z intervals,
sortable headers). Growth on an original dataset is always computed within one era.
- **Rankings:** the selector (any statistic of the menu), year and department pickers; every trajectory with bands; a
  sortable ranking table with the total and the lit share beside it (from the original dataset where a reharmonized
  one lacks them, marked so); a strip plot by department; departments and Bolivia, the same statistic over all their
  pixels (reharmonized additive statistics with their envelope).
- **Compare the two series:** the statistics both series carry. Spearman ρ by year with the number of units above 0 in
  both series; change scatters in the common within-era windows (growth, or a difference for shares and the Gini),
  leaving out units dark at an end (their count is shown); Bolivia indexed (or as a difference); the largest rank
  disagreements.
- **Validation:** the two evaluated statistics of each dataset: the evaluation's results and the fitness table,
  scatters against census population, electricity, assets and the SDSN atlas indicators with ρ and its interval
  (any other statistic of the dataset can be put on the scatter, marked "not evaluated"), department GDP small
  multiples, and the executed validation notebook of the statistic.
- **Anomalies:** the two evaluated statistics of each dataset: filters, a flag-count map, the most-flagged units, a
  picked unit's series with its flags, and the executed anomaly notebook of the statistic.

### Monthly series (2.1)

`/monthly/` (`MonthlyView.tsx`, `lib/periods.ts`; data from `app-data/v3/monthly.json` and `ds/<monthly id>/`). One
page, separate from the annual views, which stay annual: the monthly data never enter `unit/<ine>.json` or the
profiles; the Profile, Explorer and Home link here instead (`?u=<ine>`).

- **Controls:** Original | Reharmonized, the statistic (the monthly menu, grouped; under Reharmonized a statistic
  it lacks reads "· original only" and switches the dataset), the month (previous / play / next, year and month
  menus, a slider), context chips (era, the seam, `VIIRS_2012`, the 2017 step). URL state `?ds&stat&p&u&z`;
  defaults are left out.
- **Map:** the month on fixed classes for all 393 months (the legend says so), with the undefined hatch.
- **Side card:** a zone (Bolivia or a department); the value with its 95 % interval (reharmonized, era 1) or its
  envelope, the same month a year earlier (or "across the seam"), the rank; the unit's flags; the 10 brightest
  units.
- **Series:** era band, the seam rule (dashed under Reharmonized, where era 1 is linked), the dotted 2017 rule, the
  municipalities' percentile bands (p10–p90) for a zone, the interval, the annual dataset's value of each year as a
  rule over its months (1992 and 2012 start at +0.25: their months begin in April); click to pick a month.
- **Flags strip** (a unit) or **shares** (a zone: the light without a clear-sky observation, the light in a fire).
- **Typical month by era:** the median over the era's full years (1993–2011, 2013–2024) of month ÷ year mean − 1
  (or month − year mean for shares and the Gini), two lines with direct labels.
- **Year × month grid:** one cell per month on linear scales, the seam as a stepped line between 2012-03 and
  2012-04, the selected month outlined.
- **Reading notes:** the seam, the 2017 step (reduced, not removed, under Reharmonized), clouds, fires, the
  repeated months; links to the data, docs, the notebook, the apps, the evaluation (`#monthly`) and AI & LLMs.

### Glossary, source papers, About
- **Glossary:** parsed at build time from the PRIMER's table "The words, in one table" (the build fails if fewer
  than 10 rows parse), plus the site's own words.
- **Source papers:** summaries written for the site (the full texts stay unpublished), with DOIs and how the
  datasets use each source.
- **About:** what is here, what lights can and cannot tell, authorship and citation, licences, how the site is built.

## 5. Statistics and caveat rules

### Statistics (`pipelines/registry.py` `STATS` + `scripts/stats_text.json` → `app-data/v3/meta.json`)
Each statistic's record (`meta.stats[id]`) carries its family (area or people), kind (level, spread, extent, size),
unit (bright, sum, count, share, persons, pc, ratio), scale (log or linear: shares and the Gini are linear), whether a
link rescales it (`rh`), whether the frozen menu rule admits it (`menu`: fewer than half of the units share one value
in 2024, in every series that has it; evidence in `pipelines/originals/results/stats_menu.json`), whether it was
evaluated (only `ntl_mean` and `ntl_pw`), the series that carry it, and EN/ES names, descriptions and a caveat that
links to its QUALITY limitation. Each dataset's record (`meta.datasets[id].vars[stat]`) adds the column (`_rh` in a
reharmonized dataset), the dictionary label, the log offset ε (the anomaly notebook's for the evaluated statistics,
else 10 % of the median positive value), the colour domain p0.5–p99.5 over the 33 years, and the menu rule's evidence.
`src/lib/statistics.ts` holds the pure functions over them (menu, groups, units, formats, change kind), unit-tested
in `scripts/tests/`.

| dataset | statistics | menu |
|---|---|---|
| `viirs-like-original` | 29 | the area statistics (mean, total, max, p99, SD, CV, Gini, lit share, brightness of lit land, light per census person) and the people statistics (PW mean, PW SD, PW p90, share of people in lit pixels) |
| `dmsp-like-original` | 37 | the same, plus the DMSP-like bright-core shares (DN > 9, DN > 63) |
| `*-reharmonized` | 20 | the scaled statistics of the menu; the others shown disabled with the reason |

### Department and national aggregates (`ds/<id>/agg.json`, from `data/aggregates.csv`)
- every statistic over all the member pixels of the zone, computed directly by the zonal engine (Bolivia's median
  land pixel is the median of all of Bolivia's land pixels); for the plain and PW means this equals the average of
  the units weighted by `n_px` and `pop_wp_2024`;
- reharmonized lo/hi for the additive statistics (mean, PW mean, total, light per person): every unit at the end of
  its 95 % interval, labelled as an envelope (not an interval of the aggregate; the API and the MCP server compute
  the aggregate interval from the fifths' common link error). The national figures in the documents are build
  assertions.

### Colour classes
- **Fixed scale:** each dataset × statistic × level keeps one scale across all 33 years.
- **Log statistics:** 9 equal steps of ln(1 + x/ε) between p0.5 and p99.5; the legend shows "≥ max". **Linear
  statistics** (the shares, the Gini): 9 classes at the ninths of the positive unit-years of all 33 years (`q9` in
  `meta.json`; the Explorer's department and Bolivia levels from their own values). Equal steps failed them: 81 % of
  Gini unit-years fell in the top class and 76–87 % of the share of land lit in the bottom one.
- **0 and missing values:** 0 is solid `#1d3236`, labelled by the statistic: "observed dark" for a level of light,
  "none lit" for a share, plain "0" otherwise; the swatch is left out when the statistic never reaches 0. A unit-year
  without a value (the CV, the Gini, the mean of the lit pixels where a unit has no light) is `#0e2125`, labelled
  "no value (no light)" or "(no pixel lit)", and counted under panels 5 and 6.
- **Change maps:** breaks at [−1, −0.4, −0.1, 0.1, 0.4, 1] log points; differences (shares, the Gini) at
  [−0.25, −0.1, −0.025, 0.025, 0.1, 0.25] (`DIFF_BREAKS`).

### Year rules (`src/lib/eras.ts`, tested in `scripts/tests/eras.test.mjs`)
- **Eras and seams:** VIIRS-like 1992–2011 | 2012–2024 (change from 2013: 2012 is partial), DMSP-like
  1992–2013 | 2014–2024. VIIRS-like 1992 and 2012 are partial years (hollow markers). A dotted rule marks the
  January 2017 input step on the original datasets.
- **`changeWindow(ds, y0, y1)`:** returns a window inside one era (original datasets), always with y0 < y1, never
  starting on a partial year; tests cover every year pair for every dataset.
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
| Monthly: eras (typical month) | era 1 `#338ced`, era 2 `#d28e05` | **pass** on `#0b1e22` (re-run 2026-12-06): CVD ΔE 28.4 (protan; tritan 24.8), normal 32.0, both ≥ 3:1. `#338ced`/`#9887ef` was tried first and **failed** (CVD ΔE 1.4) |
| Monthly: shares | no clear-sky observation `#338ced`, fire `#dc4a63` | **pass** on `#0b1e22`: CVD ΔE 21.6 (protan; tritan 33.8), normal 30.4, both ≥ 3:1 |

The monthly series line is the VIIRS-like series colour `#d98a26`; the accent `#dc4a63` marks the selected month
(rule, dot, the grid cell's outline).

Colours follow the entity, never its rank: the selected unit is always slot 0.
## 7. Architecture

**Stack:** Astro 5 (static output) + Preact islands + Tailwind 4 + MapLibre GL + Observable Plot + d3-geo and
d3-hierarchy (the home dashboard) + Pagefind + KaTeX;
Python 3.12+ (uv) for the data build; mapshaper for geometry; the MCP server in Python (`mcp/`).

```
site/
  DESIGN.md  package.json  astro.config.mjs (SITE_URL, SITE_BASE)
  scripts/   geo.mjs · build_data.py · api.py · docs_sync.mjs · rehype-doc-links.mjs · geolibre.mjs · make_notebooks.py
             imagery.py · stats_text.json · postbuild.mjs (sitemap) · check_links.mjs · replication_kit/ · tests/
  src/lib/        data · statistics · links · eras · evaluation · legacy · scales · palette · format · stats · cite · glossary · sources · aiContent · profile · geeApps · gdo
  src/server/     load.ts (build-time reads) · ai.ts (llms.txt, llms-full.txt, the Markdown copies)
  src/components/ Header Search Footer MapView Timeline Explorer HomeView PopTreemap DashPanels ProfileView StoryView DataView SmallViews
                  charts analysis RankingsView CompareView ValidationView AnomaliesView EvaluationView MethodsView GlossaryView GeeAppsView
  src/views/      *Page.astro (shared EN/ES bodies; AiPage, FindingsPage, NoticePage, DocPage …)
  src/pages/      thin EN and es/ routes; llms.txt.ts · llms-full.txt.ts · robots.txt.ts · [...md].md.ts · 404.astro
  public/  favicon.svg · imagery/ (committed) · app-data/ data/ api/ evaluation/ geolibre/ mcp/ (generated)
mcp/         the MCP server (pyproject.toml, src/ntl4bolivia_mcp/, tests/)
notebooks/   01–15, generated by site/scripts/make_notebooks.py (06: the monthly datasets; 07–15: the geometrics articles)
```

- **Links:** every internal link goes through `link(route, lang, arg)`, so the base path and the `/es/` prefix live
  in one place; links in the rendered docs get the base from `rehypeBaseLinks`.
- **Absolute URLs** (the API, llms files, Markdown copies, GeoLibre, the sitemap) join `SITE_URL` (the origin,
  default `https://quarcs-lab.github.io`) and `SITE_BASE` (the path, default `/ntl4bolivia/` in the data scripts).
- **Data loading:** the islands read `app-data/v3/`; fetches are memoised. A (dataset, statistic) is one file,
  loaded when it is picked (`loadCore(meta, ds, stats)`, which adds the 95 % bounds of a reharmonized dataset's scaled
  statistics from its family's link). Each page serializes only what it shows.
- **Map:** colours travel as MapLibre feature-state, with `promoteId` = `ine_mun_id` / `dept`; changing year never
  re-uploads geometry; a d3-geo canvas fallback takes over if WebGL fails; no glyphs or tiles.
- **Charts:** Observable Plot inside `PlotBox` (the accessible image). Plot ignores functions for `dx`, `dy` and
  `strokeDasharray`, so dashed series are drawn as one mark per series.
- **Head:** `Base.astro` writes the canonical URL, hreflang (EN, ES, x-default), Open Graph, the JSON-LD a page
  passes, `rel=alternate type=text/markdown` (English pages) and `rel=help` → `llms.txt`.
- **Link preview:** every page names a 1200 × 630 card in its language (`og:image`, `twitter:card`
  `summary_large_image`, with alt text): `public/og/ntl4bolivia-{en,es}.png`, made by `scripts/og_image.py` from the
  VIIRS-like 2024 imagery frame (brightest pixel per block, as the timelapse frames) over the municipality,
  department and country lines, in the site's palette and Inter. Rerun it if the imagery or the title changes.

## 8. Data build

`npm run data` runs `geo.mjs` → `build_data.py` → `docs_sync.mjs` → `geolibre.mjs` → `npm run mcp` (about a minute).

1. **`geo.mjs`:** simplifies `datasets/_shared/boundaries/bolivia343.geojson` (mapshaper) into `geo.topojson` with
   `mun` (343), `dept` (9) and `nation`, joined with `units.csv`; fails on any unit it cannot join.
2. **`build_data.py`** (reads `pipelines/registry.py`: the datasets and `STATS`; no hard-coded dataset or statistic lists):
   1. **integrity:** each dataset's `SHA256SUMS` strictly (no unlisted file), `_shared/SHA256SUMS`,
      `rasters/SHA256SUMS`, the evaluation files;
   2. **panels and aggregates:** balanced 343 × 33 in `units.csv` order, every statistic of `STATS` the dataset
      carries, under its registry column; `aggregates.csv` 10 zones × 33 years; `variables.csv` lists the columns;
      `stats_text.json` covers exactly the registry's statistics;
   3. **identities:** `ntl_sum = ntl_mean × n_px`; Σ `pop_wp_2024` equals the notebook summary; reharmonized era 1 =
      original × exp(`link_ln` of the statistic's family) (DMSP-like 2009 apart); lo ≤ v ≤ hi; `flag_rh_dark_<family>`
      ⇒ v = 0; the site's interval formula equals the panel's own bounds of the two headlines; the menu rule's
      evidence recomputed; the criteria and amendment 1 match `criteria.lock` (`evaluation/lock.py`);
   4. **web data** (`public/app-data/v3/`): `meta.json`, `geo.topojson`, `ds/<id>/stat/<stat>.json` (one per dataset
      and statistic: the unit matrix and yearly bands), `ds/<id>/{agg,link,summary}.json`,
      `ds/<id>/anomalies/{ntl_mean,ntl_pw}.json`, `unit/<ine>.json` (every statistic of the four datasets),
      `bench.json`, `evaluation.json`, `story.json`;
   5. **downloads** (`public/data/`, 824 files, 386 MB): each dataset mirrored byte for byte and re-checked, plus its
      wide maps (CSV, GPKG with `municipalities` and `departments`, GeoJSON, Shapefile ZIP); the shared files with a
      boundaries GPKG and the Earth Engine exports as one ZIP; the 66 source rasters; the evaluation files (also at
      `/evaluation/`, where the executed notebooks' relative links land); the **replication kit**
      (`replication_kit/build_kit.py`: the part of the repository that `run_all.sh --downstream` reads, an explicit
      list filtered by `.gitignore`, without WorldPop and the reharmonized pixel rasters, which the run rebuilds;
      deterministic ZIPs with `replicate.sh`, `compare_outputs.py` and a README, each under 95 MB); `catalog.json` and
      `SHA256SUMS`; no file over 95 MB;
   6. **the JSON API** (`public/api/v2/`, `scripts/api.py`, 22 MB, and the 1.0 notices at `public/api/v1/`; §10).
3. **`docs_sync.mjs`:** 12 docs × 4 datasets, the shared README, the evaluation's documents and the findings into the
   content collection, with frontmatter and the registry of IDs and variables for the cross-links.
4. **`geolibre.mjs`:** 16 GeoLibre projects (4 datasets × the two evaluated statistics × EN/ES), each a two-year swipe
   inside one era.
5. **`npm run mcp`:** builds the MCP wheel into `public/mcp/`, copies the 1.0.0 wheel (`mcp/legacy/`, so that 1.0
   setups still install and get the upgrade notice), and writes `tools.json` from the server itself
   (`python -m ntl4bolivia_mcp.describe`), which the AI page reads.

`npm run build` = `astro build` + Pagefind + `postbuild.mjs` (the sitemap, from the built pages without `noindex`,
with hreflang alternates). The built site is 566 MB (downloads 432 MB, of which the kit 89 MB; profiles 27 + 25 MB;
the API 22 MB; app data 16 MB; imagery 12 MB; Pagefind 5 MB), within the 1 GB Pages limit and CI's 900 MB budget.
1,136 HTML pages, 834 of them in the sitemap (the rest are notices for old URLs and `noindex`).

**Notebooks** (`notebooks/`, from `scripts/make_notebooks.py`, saved without outputs; `--check` fails CI if one is
stale): 01 Python quick start (`viirs-like-original`, `ntl_mean`, change within an era, the reharmonized dataset
across the seam with its interval, other statistics); 02 maps from the wide GeoPackage; 03 the two originals' PW means compared by rank and growth,
units dark at an end left out and counted; 04 R quick start; 05 zonal statistics, which rebuilds `ntl_mean`,
`n_px` and `ntl_pw` from the source raster and the shared rasters and checks a reharmonized raster (§9). They read
from the site (`NTL4B_BASE` overrides it); all five ran against the local build on 2026-12-04 (04 through Rscript).
07–15 are the geometrics articles' notebooks (cells in `scripts/notebooks_geometrics.py`; geometrics pinned in the
registry and in that module, which must agree). They are executed only by hand, never in CI:
`npm run geometrics [-- slug…]` (its own uv project, `scripts/geometrics/`, Python 3.12) runs each notebook with a
dark theme, exports the figures, tables and facts the registry names, and fails on a missing fact, a NaN, a figure
over 3 MB or a counter-clockwise polygon (Plotly/d3 fill the outside of one). The outputs are committed.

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
- **`/llms.txt`** (llmstxt.org format): summary, the rules for AI assistants (name the dataset, the statistic and
  the version; only `ntl_mean` and `ntl_pw` were evaluated), the recommendation table, links to the findings, the
  datasets, the statistics, data access (with the GDO-Bolivia ids and geo4bolivia) and documentation.
  **`/llms-full.txt`**: rules, datasets, the GDO-Bolivia line, the menu's statistics, findings, recommendation,
  scorecard, each dataset's README and caveats, the shared README, the API.
- **Markdown copies:** every English page at `<page>/index.md`, advertised in the page head: the docs' source
  Markdown with absolute links; generated copies for the profiles (the two evaluated statistics in the four datasets,
  change within eras and across the seam with intervals, the menu's other statistics in 2024, caveats), the data
  pages (every statistic with its column) and the interactive pages (what they show and how to get their data).
- **JSON API** (`/api/v2/`, static, CORS open): `index.json`, `openapi.json` (OpenAPI 3.1, enums for datasets,
  statistics and years), `datasets.json` (with the `v1` id map), `statistics.json` (37), `datasets/<id>.json`,
  `datasets/<id>/years/<year>.json` (132: 343 units × every statistic, ranks of the evaluated pair),
  `datasets/<id>/aggregates.json`, `units.json`, `units/<geo_id>.json` (343: every statistic of the four datasets,
  intervals and links), `findings.json`, `evaluation.json`; `index.html` lists them for people. **`/api/v1/`** keeps
  the 1.0 paths, in the shapes a 1.0 client parses, as notices: the site serves 2.0, how to upgrade, and where each
  1.0 id now lives (`dataset/statistic`).
- **Discovery:** `robots.txt` allows every crawler and points to the sitemap and llms.txt; canonical URLs and
  hreflang; JSON-LD `WebSite` (Home), `DataCatalog` (`/data/`) and `Dataset` (each dataset page).
- **The MCP server** (`mcp/`, `ntl4bolivia-mcp` 2.0.0; MCP Python SDK 2.x, DuckDB, httpx): runs locally, installed
  with `uvx` from the wheel the site serves (`/mcp/`); reads the website's files and caches them (`~/.cache/
  ntl4bolivia/2.0/`, SHA-256 checked, refreshed when `catalog.json` changes). 20 read-only tools in four groups (data
  lookup, with `list_statistics`; findings and documents; read-only SQL; analyses), each taking a `statistic`; four
  resources and three prompts. SQL tables include a long `panels(dataset, geo_id, year, era, statistic, value, lo,
  hi)` (1.2 million rows) and `aggregates`. Seam policy: a change across the seam is never computed on an original
  dataset; for a statistic that scales with light the server switches to the reharmonized dataset of the same series
  and returns the change with its 95 % interval and the evaluation's caveat; counts, shares, the CV and the Gini are
  refused across the seam, with the change within each era instead. A 1.0 id gets the 2.0 dataset and statistic to
  use. SQL: one SELECT, external access and configuration locked, 10 s, ≤ 1000 rows. Every answer names the dataset,
  the statistic and the version, says "not evaluated" where it applies, and carries caveats, sources and a citation.
- **Findings** (`pipelines/docs/findings.yaml` → `FINDINGS.md`, `findings.json`): 24 findings in four topics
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
- **2.0** replaces 1.0 with one commit, on the owner's yes. 1.0 stays reachable three ways: the tag `v1.0` (the
  commit before 2.0), a GitHub Release `v1.0` with the eight dataset ZIPs and the 1.0.0 wheel (on the owner's yes),
  and `/mcp/ntl4bolivia_mcp-1.0.0-py3-none-any.whl`, still served so that pinned setups install and get the
  upgrade notice from `/api/v1/`. No step of the workflow needs git history or the tag.
- **Licence:** everything in the repository (data, documents, code) is CC BY 4.0, the owner's choice at checkpoint 5
  (2026-12-05). `LICENSE` holds the legal code (Creative Commons' `legalcode.txt`); `mcp/` carries its own copy and
  `license = "CC-BY-4.0"`, so the wheel declares it; the kit carries `LICENSE` too.

## 12. Verification

### 2.0 (2026-12-05)

- **Pipeline** (phases 1–3): every gate of the plan passes. The 1.0 columns of the four panels are string-identical
  to `v1.0`; the evaluation is byte-identical after relabelling; the 1.0 claims give the same text; the local engine
  equals Earth Engine and the independent reference implementation; the reharmonized pixel rasters reproduce the
  panels; the aggregates are exact zonal statistics. `verify_claims` and `render --check` pass.
- **Data build:** every dataset's `SHA256SUMS`, the rasters and the evaluation's lock check; 50 identities pass (era 1
  of the reharmonized datasets = original × exp(link of the family) for 17 statistics, the interval formula, the
  department and Bolivia lines from the units, the WorldPop totals); `ine_mun_id` stays text in every format.
- **Code:** `npm test` (16 tests: the year rules and the statistics of a selection, on a fixture) passes; `tsc` is
  clean.
- **Build:** 1,136 pages; the sitemap lists 834. `check_links.mjs`: 57,917 internal links in 1,136 HTML pages and
  1,546 text files, with anchors, none broken. The site is 566 MB, no file over 95 MB.
- **Dashboard:** all 56 combinations of dataset and menu statistic load with a full menu and six drawn panels, no
  `NaN`/`undefined` and no script error. A reharmonized dataset asked (by URL) for a statistic it lacks falls back
  to its family's headline; picked from the menu, the statistic switches the kind to Original with a notice. The
  legends follow the statistic: no "observed dark" for a statistic that is not a level of light, and the unit-years
  without a value (the CV, the Gini, the mean of the lit pixels where a unit has no light) are named and counted in
  panels 2, 5 and 6 and in the Explorer.
- **Narrow screens:** in 390 px and 820 px frames (Chrome will not make a window narrower than 500 px), 52 pages
  of every type, EN and ES, and the 46 dashboard views of the menu statistics in ES (the longest labels) have no
  horizontal overflow. The review fixed four at 390 px: long paths in inline code and in plain document text (now
  `overflow-wrap`), the shared-files grid (a `grid-cols-1` base), the Spanish findings note (a chip that did not
  wrap), and the new legend swatches (their own line on a phone).
- **Other fixes from the review:** linear statistics get quantile colour classes (§5); panel 2's subtitle no longer
  lower-cases acronyms ("PW SD"); the Explorer shows the near-constant note first; the Data pages' switch names the
  series ("VIIRS-like: Original | Reharmonized", not 1.0's "Original · mean"); a zipped shapefile row reads "343
  rows", not "343 × null"; the profile's SDG Atlas year columns no longer run together.
- **MCP:** 39 tests pass against the built site. The served 2.0.0 wheel (`uvx --from <preview>/mcp/…whl`): 20 tools;
  El Alto 2013 → 2024 +0.55 log points in `viirs-like-original/ntl_mean`, as in 1.0; 1993 → 2024 switches to
  `viirs-like-reharmonized` (2.42, as in 1.0); `share_lit` across the seam is refused with the reason; SQL holds
  1,199,814 rows. The 1.0.0 wheel with an empty cache answers every tool with the upgrade notice and does not fail.

### 1.0 (2026-12-04 and 2026-12-05)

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
3. **Maps and GeoLibre projects exist for the two evaluated statistics only** (the plain mean and the PW mean of each
   dataset). One per statistic would break the size budget; every statistic is in the panels, the API and the
   dashboard.
4. **The Astro content layer caches rendered documents** by their Markdown (`node_modules/.astro/data-store.json`).
   A change to a rehype plugin (`scripts/rehype-doc-links.mjs`, `rehype-base-links.mjs`) does not show until that
   file is deleted; CI starts cold and is not affected.

## 14. Commands

```sh
cd site
npm install
npm run data        # geometry + web data + API + downloads + kit + docs + GeoLibre + MCP wheel (≈1 min)
npm run dev         # http://localhost:4321
npm run build       # astro build && pagefind && sitemap
npm run check:links # every internal link of dist/ (with SITE_BASE=/ntl4bolivia/, as built)
rm node_modules/.astro/data-store.json   # after changing a rehype plugin (§13)
npm test            # year rules and the statistics of a selection (scripts/tests/*.test.mjs)
npm run notebooks   # rewrite notebooks/ (python3 scripts/make_notebooks.py --check to test only)
npm run geometrics  # execute notebooks 07–15 and write the articles' results (needs uv; by hand, not CI)
cd ../mcp && uv run pytest                    # the MCP server against site/dist
uv run --project scripts scripts/imagery.py   # rasters/ → public/imagery/ (≈6 min)
```
