// Audit probes, round 4 — the v3.0 audit (PRINT-ONLY: queues no task). 2026-12-02.
// P7   detection floor in EVERY year: positive pixels and radiance below candidate thresholds
// P11  identity of the owner's dmsp_like_econ asset (the seam-bridge reference), and its Bolivia series
// P8a  fire-data feasibility: VNP14A1 fire pixel-months on the light grid, and their share of monthly light
// P9a  population-weighted mean on WorldPop's native grid vs the light grid, for a few units (cost check)
// P12a does a 93 m sub-grid shrink the neighbour overlap of coverage weights (AUDIT A9)?
// Results are printed as JSON strings (evaluate + JSON.stringify) so they can be read off the Console.
// Naming note (measured on this run): a SINGLE, uncombined reducer over a multi-band image names its
// reduceRegions outputs by BAND ('w', 'wr'), not '<band>_sum' — the latter is the combined-reducer rule.
var ANN   = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_annual').select('b1');
var MON   = ee.ImageCollection('projects/ee-carlosmendez777/assets/viirs_like_monthly').select([0]);
var UNITS = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343');
var DL    = ee.ImageCollection('projects/ee-carlosmendez777/assets/dmsp_like_econ');
var proj  = ee.Image(ANN.sort('system:time_start').first()).projection();
var BOX   = ee.Geometry.Rectangle([-69.7, -22.95, -57.4, -9.6], null, false);
var inUnits = ee.Image().byte().paint(UNITS, 1).reproject(proj).mask();   // pixel centre inside a unit
var RUN = {P7: true, P11: true, P8a: true, P9a: true, P12a: true};

function yr(c, y) { return ee.Image(c.filter(ee.Filter.calendarRange(y, y, 'year')).first()); }
function show(label, obj) {
  obj.evaluate(function(v, err) {
    print(label + ' ' + (err ? ('ERROR ' + err) : JSON.stringify(v)));
  });
}

// ---- P7: the floor, every year -------------------------------------------------------------------
var CAND = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 1];
if (RUN.P7) {
  show('P7', ee.List.sequence(1992, 2024).map(function(y) {
    var r = yr(ANN, ee.Number(y).toInt()).rename('r').updateMask(inUnits);
    var pos = r.gt(0);
    var bands = [pos.rename('n_pos'), r.multiply(pos).rename('s_pos')];
    CAND.forEach(function(t, k) {
      var sel = pos.and(r.lte(t));
      bands.push(sel.rename('n_le' + k));
      bands.push(r.multiply(sel).rename('s_le' + k));
    });
    var sums = ee.Image.cat(bands).reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX, crs: proj,
                                                 maxPixels: 1e10});
    var pct = r.updateMask(pos).reduceRegion({
      reducer: ee.Reducer.percentile([0.5, 1, 2, 5, 10, 50], ['p005', 'p01', 'p02', 'p05', 'p10', 'p50'])
        .combine(ee.Reducer.min(), '', true),
      geometry: BOX, crs: proj, maxPixels: 1e10});
    return ee.List([y, sums, pct]);
  }));
}

// ---- P11: dmsp_like_econ ---------------------------------------------------------------------------
if (RUN.P11) {
  var dl0 = ee.Image(DL.sort('system:time_start').first());
  var dlProj = dl0.projection();
  show('P11 identity', ee.Dictionary({
    n: DL.size(),
    index: DL.sort('system:time_start').aggregate_array('system:index'),
    dates: DL.sort('system:time_start').map(function(i) {
      return i.set('d', ee.Date(i.get('system:time_start')).format('YYYY-MM-dd'));
    }).aggregate_array('d'),
    bands: dl0.bandNames(), types: dl0.bandTypes(), props: dl0.propertyNames(),
    crs: dlProj.crs(), transform: ee.String(dlProj.transform()), scale: dlProj.nominalScale()
  }));
  var dlIn = ee.Image().byte().paint(UNITS, 1).reproject(dlProj).mask();
  show('P11 bolivia', DL.sort('system:time_start').map(function(i) {
    var v = i.select([0]).rename('v').updateMask(dlIn);
    var st = v.reduceRegion({
      reducer: ee.Reducer.sum().combine(ee.Reducer.max(), '', true)
        .combine(ee.Reducer.percentile([50, 99, 99.9]), '', true),
      geometry: BOX, crs: dlProj, maxPixels: 1e10});
    var npos = v.gt(0).rename('p').reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX, crs: dlProj,
                                                 maxPixels: 1e10}).get('p');
    return ee.Feature(null, {row: ee.List([ee.Date(i.get('system:time_start')).format('YYYY'), st, npos])});
  }).aggregate_array('row'));
}

// ---- P8a: fire data ----------------------------------------------------------------------------------
if (RUN.P8a) {
  var FIRE = ee.ImageCollection('NASA/VIIRS/002/VNP14A1');
  var f0 = ee.Image(FIRE.filterDate('2019-08-01', '2019-08-02').first());
  show('P8a fire identity', ee.Dictionary({
    n2019: FIRE.filterDate('2019-01-01', '2020-01-01').size(),
    first: ee.Date(FIRE.aggregate_min('system:time_start')).format('YYYY-MM-dd'),
    last: ee.Date(FIRE.aggregate_max('system:time_start')).format('YYYY-MM-dd'),
    bands: f0.bandNames(), scale: f0.select('FireMask').projection().nominalScale(),
    crs: f0.select('FireMask').projection().crs()
  }));
  var VNL21 = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21');
  var VNL22 = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V22');
  show('P8a VNL', ee.Dictionary({
    v21: VNL21.aggregate_array('system:index'), v22: VNL22.aggregate_array('system:index'),
    bands: ee.Image(VNL22.first()).bandNames()
  }));
  // Fire pixel-months of 2019 on the light grid (a 15" pixel is flagged when the 1 km fire cell holding
  // its centre had FireMask >= 7 on any day of the month), and the share of that month's light in them.
  var low = UNITS.filter(ee.Filter.inList('dept', ['Santa Cruz', 'Beni', 'Pando']));
  var lowIn = ee.Image().byte().paint(low, 1).reproject(proj).mask();
  [2014, 2019, 2024].forEach(function(y) {
    show('P8a months ' + y, ee.List.sequence(1, 12).map(function(m) {
      var d = ee.Date.fromYMD(y, m, 1);
      var fire = FIRE.filterDate(d, d.advance(1, 'month')).select('FireMask')
        .map(function(i) { return i.gte(7); }).max().unmask(0).reproject(proj);
      var r = ee.Image(MON.filterDate(d, d.advance(1, 'month')).first()).rename('r');
      var st = ee.Image.cat([r.rename('s_all'), r.multiply(fire).rename('s_fire'),
                             fire.rename('n_fire'), r.gt(0).rename('n_pos')])
        .updateMask(inUnits).reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX, crs: proj,
                                          maxPixels: 1e10});
      var lw = ee.Image.cat([r.rename('s_low'), r.multiply(fire).rename('s_fire_low')])
        .updateMask(lowIn).reduceRegion({reducer: ee.Reducer.sum(), geometry: BOX, crs: proj,
                                         maxPixels: 1e10});
      return ee.List([m, st, lw]);
    }));
  });
}

// ---- P9a: population-weighted mean, light grid vs native grid -----------------------------------------
if (RUN.P9a) {
  var ic = ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop').filter(ee.Filter.eq('year', 2024))
             .filter(ee.Filter.eq('country', 'BOL'));
  var pproj = ee.Image(ic.first()).projection();
  var m = ic.select('population').mosaic();
  var popNat = m.updateMask(m.gte(0)).setDefaultProjection(pproj).unmask(0, false).setDefaultProjection(pproj);
  var popLight = popNat.divide(ee.Image.pixelArea())
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096}).reproject(proj)
    .multiply(ee.Image.pixelArea());
  var r24 = yr(ANN, 2024).max(0).unmask(0, false).reproject(proj);
  var codes = ['030101', '031404', '030905', '021703', '020105', '020101', '020205', '020307', '040501',
               '050101', '070101'];
  var sel = UNITS.filter(ee.Filter.inList('ine_mun_id', codes));
  var light = popLight.rename('w').addBands(popLight.multiply(r24).rename('wr')).reduceRegions({
    collection: sel, reducer: ee.Reducer.sum(), crs: proj, tileScale: 8});
  var nat = popNat.rename('w').addBands(popNat.multiply(r24.reproject(pproj)).rename('wr'))
    .reduceRegions({collection: sel, reducer: ee.Reducer.sum(), crs: pproj, tileScale: 16});
  show('P9a light', light.map(function(f) {
    return ee.Feature(null, {v: ee.List([f.get('ine_mun_id'), f.get('name'), f.get('w'), f.get('wr')])});
  }).aggregate_array('v'));
  show('P9a native', nat.map(function(f) {
    return ee.Feature(null, {v: ee.List([f.get('ine_mun_id'), f.get('w'), f.get('wr')])});
  }).aggregate_array('v'));
}

// ---- P12a: neighbour overlap of coverage weights, light grid vs a 93 m sub-grid ------------------------
if (RUN.P12a) {
  var ic2 = ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop').filter(ee.Filter.eq('year', 2024))
              .filter(ee.Filter.eq('country', 'BOL'));
  var subProj = ee.Image(ic2.first()).projection();
  var cluster = UNITS.filterBounds(ee.Geometry.Rectangle([-68.45, -16.75, -67.95, -16.35], null, false));
  var union = cluster.geometry(1);
  var one = ee.Image.constant(1).rename('o');
  function overlap(p) {
    var parts = one.reproject(p).reduceRegions({collection: cluster, reducer: ee.Reducer.sum(), crs: p,
                                                tileScale: 8}).aggregate_sum('sum');
    var whole = one.reproject(p).reduceRegion({reducer: ee.Reducer.sum(), geometry: union, crs: p,
                                                maxPixels: 1e10}).get('o');
    return ee.Dictionary({parts: parts, whole: whole});
  }
  show('P12a', ee.Dictionary({units: cluster.size(), names: cluster.aggregate_array('name'),
    light: overlap(proj), sub93m: overlap(subProj)}));
}
