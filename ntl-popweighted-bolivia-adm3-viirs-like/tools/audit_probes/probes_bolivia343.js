// Audit probes for the Bolivia 343 panel (print-only; queues nothing). 2026-12-02.
var ANN  = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').select('b1');
var MON  = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_monthly');
var UNITS = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343');
var proj = ee.Image(ANN.sort('system:time_start').first()).projection();
var BOX = ee.Geometry.Rectangle([-69.7, -22.95, -57.4, -9.6], null, false);
var inUnits = ee.Image().byte().paint(UNITS, 1).reproject(proj).mask();   // pixel centre inside a unit
var RUN = {P1: true, P2: true, P3: true, P4: true, P5: true};

function yr(c, y) { return ee.Image(c.filter(ee.Filter.calendarRange(y, y, 'year')).first()); }

// P1 — asset identity
if (RUN.P1) {
  var first = ee.Image(ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').first());
  print('P1', ee.Dictionary({
    n: ANN.size(),
    index: ANN.sort('system:time_start').aggregate_array('system:index'),
    years: ANN.sort('system:time_start').map(function(i) {
      return i.set('y', ee.Date(i.get('system:time_start')).format('YYYY-MM-dd'));
    }).aggregate_array('y'),
    bandTypes: first.bandTypes(),
    props: first.propertyNames(),
    crs: proj.crs(), transform: ee.String(proj.transform()), scale: proj.nominalScale(),
    monN: MON.size(),
    monFirst: ee.Date(MON.aggregate_min('system:time_start')).format('YYYY-MM'),
    monLast: ee.Date(MON.aggregate_max('system:time_start')).format('YYYY-MM'),
    monBands: ee.Image(MON.first()).bandNames(),
    monTypes: ee.Image(MON.first()).bandTypes(),
    monGrid: ee.String(ee.Image(MON.first()).projection().transform())
  }));
}

// P2 — annual composite vs the mean of the monthly composites (same box, pinned grid, pixel-centre mask)
function sumIn(img) {
  return ee.Number(img.rename('v').updateMask(inUnits).reduceRegion({
    reducer: ee.Reducer.sum(), geometry: BOX, crs: proj, maxPixels: 1e10}).get('v'));
}
function mad(a, b) {
  return a.subtract(b).abs().rename('v').updateMask(inUnits).reduceRegion({
    reducer: ee.Reducer.mean().combine(ee.Reducer.max(), '', true), geometry: BOX, crs: proj,
    maxPixels: 1e10});
}
if (RUN.P2) {
  var monB = MON.select([0]);
  [2011, 2012, 2013, 2020].forEach(function(y) {
    var a = yr(ANN, y);
    var m12 = monB.filter(ee.Filter.calendarRange(y, y, 'year'));
    var mAD = m12.filter(ee.Filter.calendarRange(4, 12, 'month'));
    var mJM = m12.filter(ee.Filter.calendarRange(1, 3, 'month'));
    print('P2 ' + y, ee.Dictionary({
      nMonths: m12.size(),
      sumAnnual: sumIn(a),
      sumMean12: sumIn(m12.mean()),
      sumMeanAprDec: sumIn(mAD.mean()),
      sumMeanJanMar: sumIn(mJM.mean()),
      madVsMean12: mad(a, m12.mean()),
      madVsAprDec: mad(a, mAD.mean())
    }));
  });
}

// P3 — partition integrity: sum over the dissolved union vs the sum over the 343 units
if (RUN.P3) {
  var union = UNITS.geometry(30);
  [1995, 2012, 2024].forEach(function(y) {
    var lit = yr(ANN, y);
    lit = lit.updateMask(lit.gt(0)).rename('lit');
    var whole = lit.reduceRegion({reducer: ee.Reducer.sum(), geometry: union, crs: proj,
                                  maxPixels: 1e10}).get('lit');
    var parts = lit.reduceRegions({collection: UNITS, reducer: ee.Reducer.sum(), crs: proj,
                                   tileScale: 8}).aggregate_sum('sum');
    print('P3 ' + y, ee.Dictionary({union: whole, sumOfUnits: parts}));
  });
}

// P4 — population conservation: native 100 m sum vs the light-grid Population of the panel
if (RUN.P4) {
  var ic = ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop').filter(ee.Filter.eq('year', 2024))
             .filter(ee.Filter.eq('country', 'BOL'));
  var pproj = ee.Image(ic.first()).projection();
  var pop = ic.select('population').mosaic();
  pop = pop.updateMask(pop.gte(0)).setDefaultProjection(pproj).unmask(0, false).setDefaultProjection(pproj);
  var small = UNITS.sort('area_km2').limit(40);
  var nat = pop.updateMask(pop.gt(0)).reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX,
                                                    crs: pproj, maxPixels: 1e11, tileScale: 16});
  print('P4 national raster total (BOL, 2024):', nat);
  print('P4 native per-unit (40 smallest)', pop.rename('pop').reduceRegions({
      collection: small, reducer: ee.Reducer.sum(), crs: pproj, tileScale: 16})
    .map(function(f) { return ee.Feature(null, {g: f.get('geo_id'), n: f.get('sum')}); })
    .aggregate_array('n'),
    small.aggregate_array('geo_id'));
}

// P5 — where the radiance mass sits near zero, by year (pixel centres inside units)
if (RUN.P5) {
  var edges = [0, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 1e9];
  [1995, 2005, 2011, 2012, 2013, 2018, 2024].forEach(function(y) {
    var img = yr(ANN, y).updateMask(inUnits);
    var bins = edges.slice(0, -1).map(function(lo, k) {
      var hi = edges[k + 1];
      var sel = (k === 0) ? img.gt(lo).and(img.lte(hi)) : img.gt(lo).and(img.lte(hi));
      return sel;
    });
    var zero = img.eq(0);
    var stack = ee.Image.cat([zero].concat(bins)).rename(['z', 'b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'b8']);
    print('P5 ' + y, stack.reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX, crs: proj,
                                          maxPixels: 1e10}));
  });
}
