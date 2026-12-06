# `gee-apps/`: six Google Earth Engine apps, one per dataset

Each app maps the light images of one NTL4Bolivia dataset over Bolivia's 343 units. Click a place: the app draws
three rings around it (1, 5 and 10 km) and Earth Engine computes, on the fly, the dataset's plain mean or PW mean
of the pixels in each ring. The four annual apps (NTL4Bolivia 2.0) chart every year 1992–2024; the two monthly
apps (2.1) chart the 12 months of a chosen year. The website embeds the annual apps on its
[GEE Apps](https://quarcs-lab.github.io/ntl4bolivia/gee-apps/) page.

| dataset | script | app |
|---|---|---|
| `viirs-like-original` | [`viirs-like-original.js`](viirs-like-original.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-original` |
| `viirs-like-reharmonized` | [`viirs-like-reharmonized.js`](viirs-like-reharmonized.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-reharmonized` |
| `dmsp-like-original` | [`dmsp-like-original.js`](dmsp-like-original.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-dmsp-like-original` |
| `dmsp-like-reharmonized` | [`dmsp-like-reharmonized.js`](dmsp-like-reharmonized.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-dmsp-like-reharmonized` |
| `viirs-like-monthly-original` | [`viirs-like-monthly-original.js`](viirs-like-monthly-original.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-monthly-original` |
| `viirs-like-monthly-reharmonized` | [`viirs-like-monthly-reharmonized.js`](viirs-like-monthly-reharmonized.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-monthly-reharmonized` |

Add `#lang=es` to an app's URL for Spanish (the site's Spanish page does).

## What an annual app shows

- **The map.** The dataset's light image of one year (2024 when the app opens) or the per-pixel maximum over
  1992–2024, on the 343 units, with a square-root colour stretch (0–60 nW/cm²/sr for VIIRS-like, 0–63 DN for
  DMSP-like; brighter city cores saturate). An original dataset has the source's image
  (`viirs_like_annual`, Cheng et al. 2026; `dmsp_like_econ`, Chiovelli et al. 2026). A reharmonized dataset has
  two per year (`ntl4bolivia/rh/<dataset>-mean` and `-pw`): the mean-link image, which serves the area
  statistics, and the PW-link image, which serves the people statistics. The statistic menu picks the image.
- **The chart.** For the clicked point, the statistic in each ring, every year:
  - *plain mean*: `ee.Reducer.mean().unweighted()` of the light on the year's land (permanent water and salt
    flats masked, as in the dataset; a dark pixel counts as 0);
  - *PW mean*: `ee.Reducer.mean().splitWeights()` of the light weighted by WorldPop R2025A 2024 people per pixel.

  Both run on the dataset's own grid (15″ or 30″, its `crsTransform`), so a pixel counts if its centre is in the
  ring, and only pixels of the 343 units count. In an original dataset the lines break at the seam
  (VIIRS-like 2011 → 2013, DMSP-like 2013 → 2014); a reharmonized one runs through it on one scale.
- **The place.** The unit that contains the point, with a link to its profile on the site, and the series as a
  CSV file (`year, ring_1km, ring_5km, ring_10km`).

## What a monthly app shows

- **The map.** The light image of one month (a year menu and a month menu; December 2024 when the app opens), with
  the annual apps' stretch and legend (0–60 nW/cm²/sr). The source is the monthly VIIRS-like collection
  `viirs_like_monthly` (Cheng et al. 2026; 393 months, April 1992 – December 2024, the annual series' 15″ grid).
- **The chart.** For the clicked point, the statistic in each ring for the 12 months of the year in the year menu
  (1992 has April–December only), with the annual apps' reducers and masks (the water of the month's year). A
  click computes 36 statistics; the 393 months at once would time out. In the original app the lines break
  between March and April 2012, the seam (era 1, reconstructed from DMSP, ends in 2012-03; era 2, VIIRS, starts in
  2012-04). The CSV has `period, ring_1km, ring_5km, ring_10km`.
- **The reharmonized images are built on the fly.** No reharmonized monthly image is stored in Earth Engine. The
  reharmonized app builds the image of the statistic's family (the mean link for the plain mean, the PW link for
  the PW mean) from the source V, as `check_monthly()` in `pipelines/ee/reharmonized_ee.py` does:
  era 1 (to 2012-03) V × exp(`link_ln_<family>`) of the pixel's unit, painted through the unit labels
  `ntl4bolivia/units/units_15s` (label k = the k-th unit of `datasets/_shared/units.csv`); from 2012-04 a value
  below F set to 0, and from 2017-01 the offset subtracted first: max(V − c0, 0), then 0 below F. c0 and F
  (`pipelines/reharmonize/results/viirs_like_monthly.json`) and each unit's two links
  (`datasets/viirs-like-monthly-reharmonized/data/links.csv`) are written into the published script by
  `build.mjs`, so the script needs no other file.
- **The text** (English and Spanish): what a month adds (the seasons, short shocks); the zeros of cloudy months in
  the VIIRS era (mostly December–March), the fires the source does not screen (mostly August–October), and that the
  months do not average to the annual dataset exactly; the seam and the January 2017 step; in the reharmonized app,
  the links (re-fit on the yearly means of the months), the downward seam they leave in the middle fifths of
  brightness, the offset that reduces but does not remove the 2017 step in dim units, and the links' uncertainty.
  It links the dataset's page, the site's monthly page (`monthly/`, `es/monthly/`) and the clicked unit's profile.

## The apps compute the datasets' statistics

`build()` in [`ntl4bolivia_app.js`](ntl4bolivia_app.js) holds all the Earth Engine work and no `ui`, so it
also runs under Node. [`check/check_apps.py`](check/check_apps.py) runs it over municipal polygons instead of
rings and compares the plain mean and the PW mean with each dataset's panel (`ntl_mean`, `ntl_pw`;
`ntl_mean_rh`, `ntl_pw_rh`), every year, for a sample of units: the cities of La Paz, El Alto and Santa Cruz,
salt flats (Tahua), the lake shore (Copacabana, Puerto Pérez), a border town (Cobija) and a large dim unit
(San Buenaventura). The result is in [`check/results.json`](check/results.json).

[`check/check_apps_monthly.py`](check/check_apps_monthly.py) does the same for the two monthly apps: it runs
`build()` of each published monthly script (with the constants `build.mjs` wrote into it) under Node
([`check/check_monthly.js`](check/check_monthly.js)), over the same units, for nine months on both sides of the
seam and of the January 2017 step (1992-04, 2000-01, 2011-12, 2012-03, 2012-04, 2016-12, 2017-01, 2020-04,
2024-12), and compares both statistics with the monthly panels; it checks the reharmonized script's constants
against `links.csv` (every unit, in the label order) and `viirs_like_monthly.json`, and times the rings of one
year at La Paz. The result is in [`check/results_monthly.json`](check/results_monthly.json).

```sh
unset VIRTUAL_ENV; uv run --project pipelines python gee-apps/check/check_apps.py
unset VIRTUAL_ENV; uv run --project pipelines python gee-apps/check/check_apps_monthly.py
```

They need the Earth Engine credentials of `earthengine authenticate` and the Node client installed in
`pipelines/ee/node` (`npm ci` there). The site's tests (`site/scripts/tests/gee_apps.test.mjs`) run
`build.mjs --check` (all six scripts up to date) and check that the annual scripts are valid JavaScript and open
their own dataset's assets.

## Change an app

Edit [`ntl4bolivia_app.js`](ntl4bolivia_app.js) (the annual apps) or
[`ntl4bolivia_monthly_app.js`](ntl4bolivia_monthly_app.js) (the monthly apps), never the six `<dataset>.js`
files, then:

```sh
node gee-apps/build.mjs
```

and republish each app whose script changed (below). A new `links.csv` or `viirs_like_monthly.json` changes the
reharmonized monthly script too: rebuild and republish it. Every asset an app reads is public ("anyone can read"):
the source collections (`viirs_like_annual`, `dmsp_like_econ`, `viirs_like_monthly`), the four reharmonized
annual collections, `ntl4bolivia/aux/{pop2024,water,saltB}_{15s,30s}`, `ntl4bolivia/units/units_15s` and
`bolivia/bolivia343`. A new asset must be made public too, or the published app cannot read it.

## Run or publish an app

1. Open the [Earth Engine Code Editor](https://code.earthengine.google.com), paste `gee-apps/<dataset>.js`
   into a new script and press **Run**: the app fills the output pane.
2. **Apps → New app**: Cloud project `carlos-mendez` (the owner's apps project; the assets the apps read live
   in `ee-carlosmendez777` and are public), name `ntl4bolivia-<dataset>` (for the monthly apps
   `ntl4bolivia-viirs-like-monthly-original` and `ntl4bolivia-viirs-like-monthly-reharmonized`), source code
   "current contents of editor", access unrestricted. Publish. The app's URL is
   `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-<dataset>`; the site embeds the annual ones
   (`site/src/lib/geeApps.ts`).
3. To update a published app: open its script, **Apps**, the app's pencil, "update source", publish.

After Jeff Howarth's (Middlebury College) *lights change time neighborhood* app, as adapted for the VIIRS-like
annual series by Carlos Mendez (Nagoya University). CC BY 4.0, as the rest of NTL4Bolivia.
