// Audit probe 3 (print-only): how does reduceRegions weight a border pixel, on THIS grid and THESE units?
var ANN  = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').select('b1');
var UNITS = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343');
var proj = ee.Image(ANN.sort('system:time_start').first()).projection();
var names = ['Colcapirhua', 'Tito Yupanqui', 'Puerto Pérez', 'Huatajata', 'Sucre', 'Ascensión de Guarayos'];
var sel = UNITS.filter(ee.Filter.inList('name', names));
var stack = ee.Image.constant(1).rename('one')
  .addBands(ee.Image.pixelArea().divide(1e6).rename('akm2'))
  .addBands(ee.Image(ANN.filter(ee.Filter.calendarRange(2024, 2024, 'year')).first()).rename('ntl'))
  .reproject(proj);
var red = stack.reduceRegions({collection: sel, reducer: ee.Reducer.sum().combine(ee.Reducer.count(), '', true),
                               crs: proj, tileScale: 8});
print('P6 weights', red.map(function(f) {
  return ee.Feature(null, {name: f.get('name'), one_sum: f.get('one_sum'), one_count: f.get('one_count'),
    akm2_sum: f.get('akm2_sum'), geomKm2: f.geometry().area(1).divide(1e6), ntl_sum: f.get('ntl_sum'),
    ntl_count: f.get('ntl_count')});
}).aggregate_array('name').zip(red.map(function(f) {
  return ee.Feature(null, {v: ee.List([f.get('one_sum'), f.get('one_count'), f.get('akm2_sum'),
    f.geometry().area(1).divide(1e6), f.get('ntl_sum')])});
}).aggregate_array('v')));
// The same with the single-geometry reduceRegion, for one unit
var col = ee.Feature(sel.filter(ee.Filter.eq('name', 'Colcapirhua')).first());
print('P6 reduceRegion Colcapirhua', stack.reduceRegion({reducer: ee.Reducer.sum().combine(ee.Reducer.count(), '', true),
  geometry: col.geometry(), crs: proj, maxPixels: 1e9}));
// And with an explicit crs STRING + crsTransform instead of the Projection object
var info = {crs: 'EPSG:4326', crsTransform: [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335]};
print('P6 reduceRegions crsTransform', stack.reduceRegions({collection: sel,
  reducer: ee.Reducer.sum().combine(ee.Reducer.count(), '', true), crs: info.crs, crsTransform: info.crsTransform,
  tileScale: 8}).map(function(f) { return ee.Feature(null, {v: ee.List([f.get('name'), f.get('one_sum'),
  f.get('one_count'), f.get('akm2_sum')])}); }).aggregate_array('v'));
