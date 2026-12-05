# `gee-apps/`: four Google Earth Engine apps, one per dataset

Each app maps the light images of one NTL4Bolivia 2.0 dataset over Bolivia's 343 units. Click a place: the app
draws three rings around it (1, 5 and 10 km) and Earth Engine computes, on the fly, the dataset's plain mean or
PW mean of the pixels in each ring, every year 1992–2024. The website embeds the four apps on its
[GEE Apps](https://quarcs-lab.github.io/ntl4bolivia/gee-apps/) page.

| dataset | script | app |
|---|---|---|
| `viirs-like-original` | [`viirs-like-original.js`](viirs-like-original.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-original` |
| `viirs-like-reharmonized` | [`viirs-like-reharmonized.js`](viirs-like-reharmonized.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-viirs-like-reharmonized` |
| `dmsp-like-original` | [`dmsp-like-original.js`](dmsp-like-original.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-dmsp-like-original` |
| `dmsp-like-reharmonized` | [`dmsp-like-reharmonized.js`](dmsp-like-reharmonized.js) | `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-dmsp-like-reharmonized` |

Add `#lang=es` to an app's URL for Spanish (the site's Spanish page does).

## What an app shows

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

## The apps compute the dataset's statistics

`build()` in [`ntl4bolivia_app.js`](ntl4bolivia_app.js) holds all the Earth Engine work and no `ui`, so it
also runs under Node. [`check/check_apps.py`](check/check_apps.py) runs it over municipal polygons instead of
rings and compares the plain mean and the PW mean with each dataset's panel (`ntl_mean`, `ntl_pw`;
`ntl_mean_rh`, `ntl_pw_rh`), every year, for a sample of units: the cities of La Paz, El Alto and Santa Cruz,
salt flats (Tahua), the lake shore (Copacabana, Puerto Pérez), a border town (Cobija) and a large dim unit
(San Buenaventura). The result is in [`check/results.json`](check/results.json).

```sh
unset VIRTUAL_ENV; uv run --project pipelines python gee-apps/check/check_apps.py
```

It needs the Earth Engine credentials of `earthengine authenticate` and the Node client installed in
`pipelines/ee/node` (`npm ci` there). The site's tests (`site/scripts/tests/gee_apps.test.mjs`) check that the
four scripts are up to date, valid JavaScript, and open their own dataset's assets.

## Change an app

Edit [`ntl4bolivia_app.js`](ntl4bolivia_app.js), never the four `<dataset>.js` files, then:

```sh
node gee-apps/build.mjs
```

and republish each app whose script changed (below). Every asset an app reads is public ("anyone can read"):
the four source and reharmonized collections, `ntl4bolivia/aux/{pop2024,water,saltB}_{15s,30s}` and
`bolivia/bolivia343`. A new asset must be made public too, or the published app cannot read it.

## Run or publish an app

1. Open the [Earth Engine Code Editor](https://code.earthengine.google.com), paste `gee-apps/<dataset>.js`
   into a new script and press **Run**: the app fills the output pane.
2. **Apps → New app**: Cloud project `carlos-mendez` (the owner's apps project; the assets the apps read live
   in `ee-carlosmendez777` and are public), name `ntl4bolivia-<dataset>`, source code "current contents of
   editor", access unrestricted. Publish. The app's URL is
   `https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-<dataset>`, the one the site embeds
   (`site/src/lib/geeApps.ts`).
3. To update a published app: open its script, **Apps**, the app's pencil, "update source", publish.

After Jeff Howarth's (Middlebury College) *lights change time neighborhood* app, as adapted for the VIIRS-like
annual series by Carlos Mendez (Nagoya University). CC BY 4.0, as the rest of NTL4Bolivia.
