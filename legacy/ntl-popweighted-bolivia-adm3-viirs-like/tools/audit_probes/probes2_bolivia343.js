// Audit probes, round 2 (print-only). 2026-12-02.
var ANN  = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').select('b1');
var MON  = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_monthly').select([0]);
var UNITS = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343');
var proj = ee.Image(ANN.sort('system:time_start').first()).projection();
var BOX = ee.Geometry.Rectangle([-69.7, -22.95, -57.4, -9.6], null, false);
var inUnits = ee.Image().byte().paint(UNITS, 1).reproject(proj).mask();
function yr(c, y) { return ee.Image(c.filter(ee.Filter.calendarRange(y, y, 'year')).first()); }

// P2b — 1992: the monthly series starts in April 1992, so is the 1992 annual an Apr-Dec mean too?
var m92 = MON.filter(ee.Filter.calendarRange(1992, 1992, 'year'));
function sumIn(img) {
  return ee.Number(img.rename('v').updateMask(inUnits).reduceRegion({
    reducer: ee.Reducer.sum(), geometry: BOX, crs: proj, maxPixels: 1e10}).get('v'));
}
print('P2b 1992', ee.Dictionary({nMonths: m92.size(), sumAnnual: sumIn(yr(ANN, 1992)),
  sumMeanMonths: sumIn(m92.mean()),
  mad: yr(ANN, 1992).subtract(m92.mean()).abs().rename('v').updateMask(inUnits).reduceRegion({
    reducer: ee.Reducer.mean(), geometry: BOX, crs: proj, maxPixels: 1e10}).get('v')}));

// P5b — the smallest positive annual radiance inside the units, every year (detection floor)
print('P5b floor', ee.List.sequence(1992, 2024).map(function(y) {
  var img = yr(ANN, ee.Number(y).toInt()).rename('v').updateMask(inUnits);
  var pos = img.updateMask(img.gt(0));
  var st = pos.reduceRegion({reducer: ee.Reducer.min().combine(ee.Reducer.percentile([1, 5, 50]), '', true)
                               .combine(ee.Reducer.count(), '', true),
                             geometry: BOX, crs: proj, maxPixels: 1e10});
  return ee.List([y, st.get('v_min'), st.get('v_p1'), st.get('v_p5'), st.get('v_p50'), st.get('v_count')]);
}));

// P5c — the same floor in the MONTHLY series, a few months per era
print('P5c monthly floor', ee.List(['1995-06', '2005-06', '2011-06', '2012-06', '2013-06', '2018-06', '2024-06'])
  .map(function(s) {
    var d = ee.Date.parse('YYYY-MM', s);
    var img = ee.Image(MON.filterDate(d, d.advance(1, 'month')).first()).rename('v').updateMask(inUnits);
    var pos = img.updateMask(img.gt(0));
    var st = pos.reduceRegion({reducer: ee.Reducer.min().combine(ee.Reducer.percentile([1, 5, 50]), '', true)
                                 .combine(ee.Reducer.count(), '', true),
                               geometry: BOX, crs: proj, maxPixels: 1e10});
    return ee.List([s, st.get('v_min'), st.get('v_p1'), st.get('v_p5'), st.get('v_p50'), st.get('v_count')]);
  }));

// P3b — is the sum over the 343 units larger than over their union for a CONSTANT image? If so, the
// overcount in P3 is a property of the coverage weights at shared borders, not of the light data.
var one = ee.Image.constant(1).rename('o').reproject(proj);
var union = UNITS.geometry(1);
print('P3b', ee.Dictionary({
  unionPixels: one.reduceRegion({reducer: ee.Reducer.sum(), geometry: union, crs: proj, maxPixels: 1e10}).get('o'),
  sumUnitPixels: one.reduceRegions({collection: UNITS, reducer: ee.Reducer.sum(), crs: proj, tileScale: 8})
                    .aggregate_sum('sum'),
  sumUnitCount: one.reduceRegions({collection: UNITS, reducer: ee.Reducer.count(), crs: proj, tileScale: 8})
                    .aggregate_sum('count'),
  unionAreaKm2: union.area(1).divide(1e6),
  sumUnitAreaKm2: UNITS.map(function(f) { return f.set('a', f.geometry().area(1).divide(1e6)); })
                    .aggregate_sum('a')
}));
