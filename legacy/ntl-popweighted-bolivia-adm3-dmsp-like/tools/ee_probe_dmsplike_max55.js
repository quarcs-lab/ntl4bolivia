/**
 * Bolivia 343, DMSP-like — print-only probe: each unit's maximum DN over 2007-2012
 *
 * AUDIT.md §1.7, amendment 1, item 2, last bullet: "Units with any pixel >= 55 DN are reported separately,
 * because the top-coding correction exists only in D." The exported tables cannot tell which units those
 * are: the histogram H stops at "above 10", and the panel's N_Gt63 counts only pixels ABOVE 63, while the
 * correction draws values from 55 up. This probe reads each unit's maximum DN over the years the PT3
 * statistics use (2007-2012) on the light grid, and prints it as ONE string "geo_id:max,…" that
 * tools/build_probe_max55.py turns into inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv.
 *
 * 🔹 Key functionalities
 *   - one reduceRegions (max) over the 343 units, PINNED to the light grid (crs: the Projection, no scale);
 *   - prints only: it queues NO export task.
 *
 * Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
 */

// ================================
// 1️⃣ CONFIG
// ================================
var BOUNDARY_ASSET = 'projects/ee-carlosmendez777/assets/bolivia/bolivia343';
var KEY_FIELD      = 'geo_id';
var LIGHTS_ASSET   = 'projects/ee-carlosmendez777/assets/dmsp_like_econ';
var LIGHTS_BAND    = 'b1';
var START = '2007-01-01';   // filterDate's end is exclusive: 2007-2012
var END   = '2013-01-01';
var TILE_SCALE = 4;

// ================================
// 2️⃣ Reduce and print
// ================================
var units = ee.FeatureCollection(BOUNDARY_ASSET).select([KEY_FIELD]);
var col = ee.ImageCollection(LIGHTS_ASSET).filterDate(START, END);
print('Images (MUST be the six years 2007-2012):', col.aggregate_array('system:index'));
print('Band names of the first image (MUST contain "' + LIGHTS_BAND + '"):', col.first().bandNames());
var proj = col.first().projection();
var mx = col.select(LIGHTS_BAND).max();
var fc = mx.reduceRegions({collection: units, reducer: ee.Reducer.max(), crs: proj, tileScale: TILE_SCALE});
print('Units (MUST be 343) and units with no value (MUST be 0):', fc.size(),
      fc.filter(ee.Filter.notNull(['max'])).size().multiply(-1).add(fc.size()));
print('Units with a pixel >= 55 DN in some year 2007-2012:', fc.filter(ee.Filter.gte('max', 55)).size());
var pairs = fc.map(function(f) {
  return f.set('s', ee.String(f.get(KEY_FIELD)).cat(':').cat(ee.Number(f.get('max')).format('%d')));
}).aggregate_array('s');
print('MAXDN', ee.List(pairs).join(','));
