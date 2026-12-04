// Audit probe P12b (v3.0, PR5; PRINT-ONLY — queues no task). 2026-12-02.
// For EVERY unit: 2024 total light on the light grid (Earth Engine coverage weights on ~464 m pixels)
// vs on the 93 m sub-grid (each WorldPop cell carrying its light pixel's radiance x cell/pixel area).
// The pre-registered rule (AUDIT §6.2.1, amendment 4): move the light sums to the sub-grid if, in 2024,
// it changes Sum_NTL by more than 1 % for at least 5 % of units. Printed as JSON, 50 units per request.
var ANN   = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').select('b1');
var UNITS = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343').sort('geo_id');
var proj  = ee.Image(ANN.sort('system:time_start').first()).projection();
var popProj = ee.Image(ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop')
  .filter(ee.Filter.eq('year', 2024)).filter(ee.Filter.eq('country', 'BOL')).first()).projection();
var r = ee.Image(ANN.filter(ee.Filter.calendarRange(2024, 2024, 'year')).first()).rename('r');
var pos = r.gt(0);
var light = r.multiply(pos).rename('s_light').reproject(proj);
var frac = ee.Image.pixelArea().divide(ee.Image.pixelArea().reproject(proj));
var sub = r.reproject(proj).multiply(pos.reproject(proj)).multiply(frac).rename('s_sub');
var list = UNITS.toList(400);
// A single-band image with ONE plain reducer is keyed 'sum' by reduceRegions (CLAUDE.md naming rule),
// so the first pass's 'sum' is copied to 's_light' before the second pass writes its own 'sum'.
function chunk2(i0, i1) {
  var fc = ee.FeatureCollection(list.slice(i0, i1));
  var a = light.reduceRegions({collection: fc, reducer: ee.Reducer.sum(), crs: proj, tileScale: 8})
    .map(function(f) { return f.set('s_light', f.get('sum')); });
  var b = sub.reduceRegions({collection: a, reducer: ee.Reducer.sum(), crs: popProj, tileScale: 16});
  return b.map(function(f) { return ee.Feature(null, {v: ee.List([f.get('geo_id'), f.get('s_light'), f.get('sum')])}); })
          .aggregate_array('v');
}
for (var i = 0; i < 343; i += 50) {
  (function(lo) {
    chunk2(lo, Math.min(lo + 50, 343)).evaluate(function(v, e) {
      print('P12b ' + lo + ' ' + (e ? ('ERROR ' + e) : JSON.stringify(v)));
    });
  })(i);
}
