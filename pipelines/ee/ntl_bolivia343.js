/**
 * NTL4Bolivia 2.0: the original datasets in the Earth Engine Code Editor.
 *
 * This is the JavaScript twin of pipelines/ee/originals.py. It builds the same expressions and must
 * give the same numbers. pipelines/ee/js_parity.py runs this file under Node and compares every unit,
 * year and series with the Python results. Paste it into the Code Editor to see the reductions for one
 * year, or to export a series as a table to Google Drive.
 *
 * For each of Bolivia's 343 units and each year, 1992-2024:
 *   PLAIN MEAN   ee.Reducer.mean().unweighted() of the light, over the unit's LAND that year. A light
 *                pixel belongs to a unit if its centre is inside the unit. Dark pixels count as 0. Land
 *                excludes permanent water (JRC Yearly Water Classification, by year) and salt flats
 *                (bright, barren, flat ground above 3,500 m: MODIS albedo and NDVI, SRTM; at least half
 *                of the light pixel).
 *   PW MEAN      ee.Reducer.mean().splitWeights() of [light, people], over all of the unit's pixels.
 *                People = WorldPop R2025A 2024 per light pixel, the same weights in every year.
 *   AUXILIARIES  total light, pixel counts, lit pixels and their light, population, and the PW mean
 *                with each year's own WorldPop (2015-2024).
 *   2.0 CHECKS   the Earth Engine check of statistics 2.0 adds (statistics(series, year)): the darkest and
 *                brightest land pixel and the SD of the land pixels (population SD), the PW mean of the
 *                squared light (PW SD = sqrt of it minus the PW mean squared), and the people in lit pixels.
 *
 * The auxiliary rasters (population per light pixel, water masks, salt shares) are public assets
 * under projects/ee-carlosmendez777/assets/ntl4bolivia/aux, built by pipelines/ee/aux_rasters.py.
 */

var CONFIG = {
  series: 'viirs-like',       // 'viirs-like' (Cheng et al. 2026, 15") or 'dmsp-like' (Chiovelli et al. 2026, 30")
  year: 2013,                 // the year the Code Editor previews
  exportAll: false            // true: queue one Drive export of all 33 years of the series
};

function build(ee) {
  var ASSETS = 'projects/ee-carlosmendez777/assets';
  var AUX = ASSETS + '/ntl4bolivia/aux';
  var BOUNDARIES = ASSETS + '/bolivia/bolivia343';
  var SOURCE = {'viirs-like': ASSETS + '/viirs_like_annual', 'dmsp-like': ASSETS + '/dmsp_like_econ'};
  var MONTHLY = ASSETS + '/viirs_like_monthly';   // 2.1: the monthly VIIRS-like images (properties year, month)
  // Each grid's own crsTransform, exactly as the assets store it (pipelines/lib/grid.py).
  var GRID = {
    'viirs-like': {key: '15s', transform: [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335]},
    'dmsp-like': {key: '30s', transform: [0.0083333333, 0, -180.0, 0, -0.0083333333, 75.0]}
  };
  var LIT = {'viirs-like': [['lit', 0.4]], 'dmsp-like': [['lit', 0], ['litt', 9], ['gt63', 63]]};
  var TILE_SCALE = 4;
  var SALT_SHARE = 0.5;
  var SALT_BAND = 'B';

  // month (optional, 1-12): the monthly VIIRS-like image of that month, on the same grid and masks (2.1)
  function light(series, year, month) {
    var col = month ? ee.ImageCollection(MONTHLY).filter(ee.Filter.eq('month', month)) : ee.ImageCollection(SOURCE[series]);
    return col.filter(ee.Filter.eq('year', year)).first().select([0]).toDouble();
  }

  function land(series, year) {
    var g = GRID[series];
    var water = ee.Image(AUX + '/water_' + g.key).select('w' + year);
    var salt = ee.Image(AUX + '/salt' + SALT_BAND + '_' + g.key).select(SALT_BAND).gte(SALT_SHARE);
    return water.eq(0).and(salt.eq(0));
  }

  function unweightedImage(series, year, month) {
    var x = light(series, year, month);
    var m = land(series, year);
    var bands = [ee.Image.constant(1).toDouble().rename('all'), x.updateMask(m).rename('ntl')];
    LIT[series].forEach(function (kt) {
      var hit = x.gt(kt[1]);
      bands.push(hit.toDouble().updateMask(m).rename(kt[0]));
      bands.push(x.updateMask(m).updateMask(hit).rename('x' + kt[0]));
    });
    return ee.Image.cat(bands);
  }

  var UNW_REDUCER = ee.Reducer.mean().unweighted()
    .combine({reducer2: ee.Reducer.sum().unweighted(), sharedInputs: true})
    .combine({reducer2: ee.Reducer.count().unweighted(), sharedInputs: true});
  var PW_REDUCER = ee.Reducer.mean().splitWeights();

  function reduce(img, reducer, series) {
    var fc = ee.FeatureCollection(BOUNDARIES).select(['geo_id']);
    return img.reduceRegions({collection: fc, reducer: reducer, crs: 'EPSG:4326',
                              crsTransform: GRID[series].transform, tileScale: TILE_SCALE});
  }

  // The four reductions of one series and year, as FeatureCollections (pw_tv only for 2015-2024).
  function reductions(series, year, month) {
    var g = GRID[series];
    var x = light(series, year, month);
    var pop = ee.Image(AUX + '/pop2024_' + g.key).select('pop');
    var out = {
      unweighted: reduce(unweightedImage(series, year, month), UNW_REDUCER, series),
      pw: reduce(ee.Image.cat([x.rename('ntl'), pop.rename('w')]), PW_REDUCER, series),
      pop: reduce(pop.rename('pop'), ee.Reducer.sum().unweighted(), series)
    };
    if (year >= 2015 && year <= 2024) {
      var ptv = ee.Image(AUX + '/poptv_' + g.key).select('p' + year);
      out.pw_tv = reduce(ee.Image.cat([x.rename('ntl'), ptv.rename('w')]), PW_REDUCER, series);
    }
    return out;
  }

  // The Earth Engine check of the statistics 2.0 adds (pipelines/ee/originals.py --stats).
  var STATS_AREA_REDUCER = ee.Reducer.minMax().unweighted()
    .combine({reducer2: ee.Reducer.stdDev().unweighted(), sharedInputs: true});
  function statistics(series, year, month) {
    var g = GRID[series];
    var x = light(series, year, month);
    var pop = ee.Image(AUX + '/pop2024_' + g.key).select('pop');
    return {
      area: reduce(x.updateMask(land(series, year)).rename('ntl'), STATS_AREA_REDUCER, series),
      pw2: reduce(ee.Image.cat([x.multiply(x).rename('ntl'), pop.rename('w')]), PW_REDUCER, series),
      pop_lit: reduce(pop.updateMask(x.gt(LIT[series][0][1])).rename('pop'), ee.Reducer.sum().unweighted(), series)
    };
  }

  return {reductions: reductions, statistics: statistics, land: land, light: light, BOUNDARIES: BOUNDARIES};
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = build;                       // Node: pipelines/ee/node/parity.js
} else {
  // ---------------------------------------------------------------- the Code Editor
  var api = build(ee);
  var r = api.reductions(CONFIG.series, CONFIG.year);
  print('Plain mean and auxiliaries, ' + CONFIG.series + ' ' + CONFIG.year + ' (first 5 units)', r.unweighted.limit(5));
  print('Population-weighted mean (first 5 units)', r.pw.limit(5));
  Map.setCenter(-64.7, -16.7, 5);
  Map.addLayer(api.light(CONFIG.series, CONFIG.year).updateMask(api.land(CONFIG.series, CONFIG.year)),
               {min: 0, max: CONFIG.series === 'viirs-like' ? 20 : 63}, 'light on land ' + CONFIG.year);
  Map.addLayer(ee.FeatureCollection(api.BOUNDARIES).style({color: 'white', fillColor: '00000000', width: 0.5}), {}, 'units');
  if (CONFIG.exportAll) {
    var years = ee.List.sequence(1992, 2024).getInfo();
    var rows = ee.FeatureCollection(years.map(function (y) {
      var t = api.reductions(CONFIG.series, y);
      return t.unweighted.map(function (f) { return f.set('year', y); });
    })).flatten();
    Export.table.toDrive({collection: rows, description: 'ntl4bolivia_' + CONFIG.series.replace('-', '') + '_unweighted',
                          fileFormat: 'CSV'});
  }
}
