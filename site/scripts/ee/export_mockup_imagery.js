/*
 * NTL4Bolivia — sample night-light imagery for the dashboard mockup
 * =================================================================
 * Run in the Earth Engine Code Editor (https://code.earthengine.google.com) with the account that
 * owns projects/ee-carlosmendez777. Press Run, then start the TWO tasks in the Tasks tab.
 *
 * What it exports (one multi-band Cloud-Optimized GeoTIFF per light series, to Google Drive,
 * folder "ntl4bolivia_imagery"):
 *   ntl4bolivia_viirslike_mockup.tif  band b1 of viirs_like_annual (radiance, nW/cm2/sr, float32)
 *                                     years 1993, 2001, 2011, 2013, 2024 -> bands y1993 ... y2024
 *   ntl4bolivia_dmsplike_mockup.tif   band b1 of dmsp_like_econ (digital numbers, uint16)
 *                                     years 1993, 2001, 2013, 2014, 2024
 *
 * Why these years: 1992 and 2012 (VIIRS-like) are April-December means, so they are skipped;
 * each set brackets its series' seam (VIIRS-like 2011 | 2013; DMSP-like 2013 | 2014); 2013 is the
 * La Paz worked example of the documentation; 2024 is the last year.
 *
 * RAW VALUES, NOT COLOURED: the dashboard applies its colour ramp locally (site/scripts/imagery.py),
 * so restyling the maps never needs a new export.
 *
 * GRID: every image is written on its asset's OWN grid (crs + crsTransform read from the asset's
 * projection), never with a metre `scale`, which would resample onto a different lattice
 * (pipeline README §2.4). Reprojection to Web Mercator happens locally, once, for display only.
 *
 * Expected sizes (12.3 deg x 13.33 deg box): VIIRS-like (15") ~2,950 x 3,200 px x 5 bands float32
 * (~190 MB); DMSP-like (30") ~1,480 x 1,600 px x 5 bands uint16 (~24 MB).
 * Cost: two light export tasks over Bolivia's bounding box; nothing else is queued.
 *
 * AFTER THE TASKS FINISH: download both .tif files from Drive into
 *   site/.imagery-work/ in this repository     (git-ignored)
 * and run:  cd site && uv run --project scripts scripts/imagery.py
 */

// Bolivia's bounding box (the 343-unit layer spans ~69.6-57.5 W, 22.9-9.7 S) plus a small margin.
var BBOX = ee.Geometry.Rectangle([-69.70, -22.95, -57.40, -9.62], null, false);

var SERIES = {
  viirslike: {
    id: 'projects/ee-carlosmendez777/assets/viirs_like_annual',
    years: [1993, 2001, 2011, 2013, 2024],
    cast: function (img) { return img.toFloat(); }
  },
  dmsplike: {
    id: 'projects/ee-carlosmendez777/assets/dmsp_like_econ',
    years: [1993, 2001, 2013, 2014, 2024],
    cast: function (img) { return img.toUint16(); }   // whole DNs, all >= 0 (pipeline README §3)
  }
};

Object.keys(SERIES).forEach(function (key) {
  var s = SERIES[key];
  var col = ee.ImageCollection(s.id).select('b1');

  // The native grid, read client-side once (an export needs client-side crs/transform values).
  var proj = ee.Image(col.first()).projection().getInfo();
  print(key + ' — native grid (crs, transform):', proj.crs, proj.transform);

  var bands = s.years.map(function (y) {
    var one = col.filterDate(y + '-01-01', (y + 1) + '-01-01');
    // Exactly one composite per year is expected; this print MUST read 1 for every year.
    print(key + ' ' + y + ' — composites in the year (MUST be 1):', one.size());
    return ee.Image(one.first()).unmask(0).rename('y' + y);
  });
  var stack = s.cast(ee.Image.cat(bands));
  print(key + ' — band names:', stack.bandNames());

  Export.image.toDrive({
    image: stack,
    description: 'ntl4bolivia_' + key + '_mockup',
    fileNamePrefix: 'ntl4bolivia_' + key + '_mockup',
    folder: 'ntl4bolivia_imagery',
    region: BBOX,
    crs: proj.crs,
    crsTransform: proj.transform,
    maxPixels: 1e10,
    fileFormat: 'GeoTIFF',
    formatOptions: {cloudOptimized: true}
  });
});

print('Two export tasks are ready in the Tasks tab: start ntl4bolivia_viirslike_mockup and ' +
      'ntl4bolivia_dmsplike_mockup.');
