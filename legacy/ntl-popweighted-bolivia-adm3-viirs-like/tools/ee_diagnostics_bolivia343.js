/**
 * Diagnostic tables for the v3.0 audit of the Bolivia 343 night-light panel (AUDIT.md §6).
 *
 * Every variant the pre-registered decision rules (AUDIT.md §6.2 + amendment 1) need, as unit-year
 * (or unit-month) tables, so that each rule is decided ONCE, on exported numbers, before the main
 * script changes. Nothing here changes a delivered value.
 *
 * 🔹 Families (one export task each; the owner approves every task before it is queued):
 *   D1 annual   — the annual composite: all-positive light, and the light, lit count and PW numerator
 *                 at or below each candidate threshold T (PR1, the detection floor)
 *   D2 monthly  — per-pixel statistics of the authors' MONTHLY images within each year: mean, median
 *                 (B0), mean over non-zero months, zero months in persistently lit pixels (P2c, PR6 B0)
 *   D3 fire     — VIIRS years: NIGHT fire pixel-months (VNP14A1 FireMask >= 7, QA bit 4 = 0, dilated
 *                 one light pixel); the fire EXCESS over the pixel's non-fire median (M3), and EOG's
 *                 own fire-filtered annual composite for comparison (PR2)
 *   D4 pwnative — the population-weighted mean on WorldPop's native 3" grid: fixed 2024/2020/2015
 *                 weights, the time-varying 2015-2024 weight, two thresholds, and a weight built WITHOUT
 *                 night lights (GHS-POP 2020) for the circularity check (PR3, PR4)
 *   D5 unitmon  — unit totals for every month 1992-04 -> 2024-12 (precision, seasonality, smoke)
 *   D6 dmspgaia — the owner's dmsp_like_econ on the units, 1992-2025, and GAIA impervious area by year
 *                 (PR6 bridge reference, PR7 reconstruction test)
 *   D7 partition— coverage weights on the light grid vs a 93 m sub-grid, per unit and for the union (PR5)
 *   D8 nonres   — light in pixels with no residents in GHS-POP (nearest 5-year epoch), all years (PR9,
 *                 added by amendment 2 after the fresh-eyes review found the hydrocarbon units)
 *
 * Every reduction pins its grid with a Projection and no metre scale. The light grid is the annual
 * asset's own; the sub-grid and the native population grid are WorldPop R2025A's own.
 * Naming (measured 2026-12-02, probes4): a SINGLE, uncombined reducer over a multi-band image names
 * reduceRegions outputs by BAND; these tables use ee.Reducer.sum() alone, so keys = band names.
 *
 * Author: Carlos Mendez (Nagoya University), 2026 — v3.0 audit tooling.
 */

// ================================
// 1️⃣ CONFIG
// ================================
var QUEUE  = false;            // false = print-only check on a few units and one year; true = queue tasks
var FAMILIES = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7'];   // which tasks to queue when QUEUE = true
var CHECK_UNITS = ['020105', '021703', '070101'];             // El Alto, Tito Yupanqui, Santa Cruz
var CHECK_YEAR  = 2019;
var DRIVE_FOLDER = 'gee';
var PREFIX = 'diag_v3_bolivia343_';
var TILE_SCALE = 8;
var ANNUAL_ID  = 'projects/ee-carlosmendez777/assets/viirs_like_annual';
var MONTHLY_ID = 'projects/ee-carlosmendez777/assets/viirs_like_monthly';
var UNITS_ID   = 'projects/ee-carlosmendez777/assets/bolivia/bolivia343';
var DMSP_ID    = 'projects/ee-carlosmendez777/assets/dmsp_like_econ';
var LIGHT_BAND = 'b1';
var THRESHOLDS = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0];
var VIIRS_FIRST_MONTH = '2012-04-01';   // the monthly asset is VIIRS from April 2012 (paper §3.4)
var PERSIST_MIN = 6;                    // a pixel lit in >= 6 of the year's months is "persistently lit"
var D4_CHUNKS = [[1992, 2002], [2003, 2013], [2014, 2024]];   // D4 is the heavy one: three tasks

// ================================
// 2️⃣ Inputs
// ================================
var ANN   = ee.ImageCollection(ANNUAL_ID).select(LIGHT_BAND);
var MON   = ee.ImageCollection(MONTHLY_ID).select([0]);
var UNITS = ee.FeatureCollection(UNITS_ID).select(['geo_id', 'ine_mun_id', 'name', 'dept']);
var proj  = ee.Image(ANN.sort('system:time_start').first()).projection();
var units = QUEUE ? UNITS : UNITS.filter(ee.Filter.inList('ine_mun_id', CHECK_UNITS));
function yearsList(a, b) { var out = []; for (var y = a; y <= b; y++) { out.push(y); } return out; }
var YEARS = QUEUE ? yearsList(1992, 2024) : [CHECK_YEAR];

function annual(y) {
  return ee.Image(ANN.filter(ee.Filter.calendarRange(y, y, 'year')).first()).rename('r');
}
// The months that make up year y in the annual composite: 1992 and 2012 are April-December (A5).
function monthsOf(y) {
  var c = MON.filter(ee.Filter.calendarRange(y, y, 'year'));
  if (y === 2012) { c = c.filterDate(VIIRS_FIRST_MONTH, '2013-01-01'); }
  return c;
}

// WorldPop R2025A, BOL raster, zero-filled on its own 3" grid (the main script's popNativeFor)
function popNative(year) {
  var ic = ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop').filter(ee.Filter.eq('year', year))
             .filter(ee.Filter.eq('country', 'BOL'));
  var p = ee.Image(ic.first()).projection();
  var m = ic.select('population').mosaic();
  return m.updateMask(m.gte(0)).setDefaultProjection(p).unmask(0, false).setDefaultProjection(p);
}
var popProj = ee.Image(ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop')
  .filter(ee.Filter.eq('year', 2024)).filter(ee.Filter.eq('country', 'BOL')).first()).projection();
// The main script's density round trip onto the light grid (the v2.1 weight)
function popLight(year) {
  return popNative(year).divide(ee.Image.pixelArea())
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096}).reproject(proj)
    .multiply(ee.Image.pixelArea());
}
// GHS-POP 2020 (no night-light covariate), -200 nodata masked then zero-filled (CLAUDE.md gotcha)
var ghs = ee.Image('JRC/GHSL/P2023A/GHS_POP/2020').select('population_count');
var ghsProj = ghs.projection();
var ghsPop = ghs.updateMask(ghs.gte(0)).unmask(0, false).setDefaultProjection(ghsProj);

function reduceUnits(img, p, extra) {
  return img.reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: p, tileScale: TILE_SCALE})
    .map(function(f) { return ee.Feature(null, f.toDictionary()).set(extra); });
}
function outputs(fc, family, cols) {
  if (QUEUE) {
    Export.table.toDrive({collection: fc, description: PREFIX + family, folder: DRIVE_FOLDER,
                          fileNamePrefix: PREFIX + family, fileFormat: 'CSV', selectors: cols});
  } else {
    fc.limit(3).evaluate(function(v, err) {
      print(family + ' ' + (err ? ('ERROR ' + err) :
        JSON.stringify(v.features.map(function(f) { return f.properties; }))));
    });
  }
}
var KEYS = ['geo_id', 'ine_mun_id', 'year'];

// ================================
// 3️⃣ D1 — the annual composite and the floor
// ================================
var D1cols = KEYS.concat(['s_all', 'n_all', 'pw_all']);
THRESHOLDS.forEach(function(t, k) { D1cols.push('s_le' + k, 'n_le' + k, 'pw_le' + k); });
function d1(y) {
  var r = annual(y);
  var w = popLight(2024);
  var pos = r.gt(0);
  var bands = [r.multiply(pos).rename('s_all'), pos.rename('n_all'), w.multiply(r.max(0)).rename('pw_all')];
  THRESHOLDS.forEach(function(t, k) {
    var sel = pos.and(r.lte(t));
    bands.push(r.multiply(sel).rename('s_le' + k), sel.rename('n_le' + k),
               w.multiply(r).multiply(sel).rename('pw_le' + k));
  });
  return reduceUnits(ee.Image.cat(bands).reproject(proj), proj, {year: y});
}

// ================================
// 4️⃣ D2 — the monthly images inside each year
// ================================
var D2cols = KEYS.concat(['n_months', 's_mmean', 's_mmed', 's_mmednz', 's_mmeannz', 'n_mmed_lit',
                          'pw_mmed', 'pw_mmean', 'zero_persist', 'n_persist', 'zero_anylit', 'n_anylit']);
function d2(y) {
  var c = monthsOf(y);
  var w = popLight(2024);
  var nM = c.size();
  var mean = c.mean().rename('mmean');
  var med  = c.median().rename('mmed');
  var nz   = c.map(function(i) { return i.updateMask(i.gt(0)); });
  var meanNZ = nz.mean().unmask(0).rename('mmeannz');
  var medNZ  = nz.median().unmask(0).rename('mmednz');
  var nPos  = c.map(function(i) { return i.gt(0); }).sum();
  var nZero = c.map(function(i) { return i.eq(0); }).sum();
  var persist = nPos.gte(PERSIST_MIN);
  var anyLit  = nPos.gte(1);
  var img = ee.Image.cat([
    mean.rename('s_mmean'), med.rename('s_mmed'), medNZ.rename('s_mmednz'), meanNZ.rename('s_mmeannz'),
    med.gt(0).rename('n_mmed_lit'), w.multiply(med).rename('pw_mmed'), w.multiply(mean).rename('pw_mmean'),
    nZero.multiply(persist).rename('zero_persist'), persist.rename('n_persist'),
    nZero.multiply(anyLit).rename('zero_anylit'), anyLit.rename('n_anylit')
  ]).reproject(proj);
  return reduceUnits(img, proj, {year: y, n_months: nM});
}

// ================================
// 5️⃣ D3 — night fires in the VIIRS years
// ================================
var FIRE = ee.ImageCollection('NASA/VIIRS/002/VNP14A1');
var VNL  = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21').merge(ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V22'));
// EOG's own annual grid (read from a known image: 2012 has no VNL image, so never from the year's own)
var vnlProj = ee.Image(ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21').first()).select('average').projection();
var D3cols = KEYS.concat(['n_months', 'n_fire_px', 'fire_pxmonths', 's_firemonths', 's_excess', 's_m3',
                          'pw_excess', 'pw_m3', 's_eph_firepx', 'vnl_avg', 'vnl_avg_masked', 'vnl_med',
                          'vnl_med_masked']);
function nightFire(start, end) {    // 1 where a night fire was detected on any day of [start, end)
  return FIRE.filterDate(start, end).map(function(i) {
    return i.select('FireMask').gte(7).and(i.select('QA').bitwiseAnd(16).eq(0));
  }).max().unmask(0).reproject(proj).focal_max({radius: 1, kernelType: 'square', units: 'pixels'})
    .reproject(proj).rename('f');
}
function d3(y) {
  var c = monthsOf(y);
  var nM = c.size();
  var withF = c.map(function(i) {
    var d = ee.Date(i.get('system:time_start'));
    return i.rename('r').addBands(nightFire(d, d.advance(1, 'month')));
  });
  var medNF = withF.map(function(i) { return i.select('r').updateMask(i.select('f').not()); })
    .median().unmask(0);
  var excess = withF.map(function(i) {
    return i.select('r').subtract(medNF).max(0).multiply(i.select('f'));
  }).sum().divide(nM);
  var fMonths = withF.select('f').sum();
  var lightInFire = withF.map(function(i) { return i.select('r').multiply(i.select('f')); }).sum().divide(nM);
  var mean = c.mean();
  var med  = c.median();
  var r = annual(y);
  var adj = r.subtract(excess).max(0);
  var w = popLight(2024);
  var firePx = fMonths.gte(1);
  var vnl = ee.Image(VNL.filter(ee.Filter.calendarRange(y, y, 'year')).first());
  var hasVnl = VNL.filter(ee.Filter.calendarRange(y, y, 'year')).size().gt(0);
  var vnlImg = ee.Image(ee.Algorithms.If(hasVnl,
    vnl.select(['average', 'average_masked', 'median', 'median_masked'],
               ['vnl_avg', 'vnl_avg_masked', 'vnl_med', 'vnl_med_masked']).unmask(0),
    ee.Image.constant([0, 0, 0, 0]).rename(['vnl_avg', 'vnl_avg_masked', 'vnl_med', 'vnl_med_masked'])));
  var img = ee.Image.cat([
    firePx.rename('n_fire_px'), fMonths.rename('fire_pxmonths'), lightInFire.rename('s_firemonths'),
    excess.rename('s_excess'), adj.multiply(adj.gt(0)).rename('s_m3'),
    w.multiply(excess).rename('pw_excess'), w.multiply(adj).rename('pw_m3'),
    mean.subtract(med).multiply(firePx).rename('s_eph_firepx')
  ]).reproject(proj);
  var t = reduceUnits(img, proj, {year: y, n_months: nM});
  var v = vnlImg.reproject(vnlProj).reduceRegions({collection: units, reducer: ee.Reducer.sum(),
                                                   crs: vnlProj, tileScale: TILE_SCALE});
  return t.map(function(f) {
    var g = ee.Feature(v.filter(ee.Filter.eq('ine_mun_id', f.get('ine_mun_id'))).first());
    return f.set({vnl_avg: g.get('vnl_avg'), vnl_avg_masked: g.get('vnl_avg_masked'),
                  vnl_med: g.get('vnl_med'), vnl_med_masked: g.get('vnl_med_masked')});
  });
}

// ================================
// 6️⃣ D4 — the population-weighted mean on the native grid
// ================================
var D4cols = KEYS.concat(['w24', 'w20', 'w15', 'wtv', 'wghs', 'pw24', 'pw20', 'pw15', 'pwtv', 'pw24_t025',
                          'pw24_t050', 'pwghs', 'wlight24', 'pwlight24']);
var W24 = popNative(2024), W20 = popNative(2020), W15 = popNative(2015);
function d4(y) {
  var r = annual(y).max(0);
  var rn = r.reproject(proj).reproject(popProj);          // nearest neighbour onto the 3" grid
  var wtv = (y >= 2015) ? popNative(y) : ee.Image.constant(0);
  var img = ee.Image.cat([
    W24.rename('w24'), W20.rename('w20'), W15.rename('w15'), wtv.rename('wtv'),
    W24.multiply(rn).rename('pw24'), W20.multiply(rn).rename('pw20'), W15.multiply(rn).rename('pw15'),
    wtv.multiply(rn).rename('pwtv'),
    W24.multiply(rn).multiply(rn.gt(0.25)).rename('pw24_t025'),
    W24.multiply(rn).multiply(rn.gt(0.5)).rename('pw24_t050')
  ]).reproject(popProj);
  var nat = reduceUnits(img, popProj, {year: y});
  var rg = r.reproject(proj).reproject(ghsProj);
  var g = ghsPop.rename('wghs').addBands(ghsPop.multiply(rg).rename('pwghs')).reproject(ghsProj)
    .reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: ghsProj, tileScale: TILE_SCALE});
  var wl = popLight(2024);
  var l = wl.rename('wlight24').addBands(wl.multiply(r).rename('pwlight24')).reproject(proj)
    .reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: proj, tileScale: TILE_SCALE});
  return nat.map(function(f) {
    var a = ee.Feature(g.filter(ee.Filter.eq('ine_mun_id', f.get('ine_mun_id'))).first());
    var b = ee.Feature(l.filter(ee.Filter.eq('ine_mun_id', f.get('ine_mun_id'))).first());
    return f.set({wghs: a.get('wghs'), pwghs: a.get('pwghs'),
                  wlight24: b.get('wlight24'), pwlight24: b.get('pwlight24')});
  });
}

// ================================
// 7️⃣ D5 — unit totals for every month
// ================================
var D5cols = ['geo_id', 'ine_mun_id', 'ym', 's_m', 'n_lit_m', 'n_zero_m', 'pw_m'];
function d5(img) {
  var d = ee.Date(img.get('system:time_start'));
  var r = img.rename('r');
  var w = popLight(2024);
  var x = ee.Image.cat([r.multiply(r.gt(0)).rename('s_m'), r.gt(0).rename('n_lit_m'),
                        r.eq(0).rename('n_zero_m'), w.multiply(r.max(0)).rename('pw_m')]).reproject(proj);
  return reduceUnits(x, proj, {ym: d.format('YYYY-MM')});
}

// ================================
// 8️⃣ D6 — dmsp_like_econ and GAIA impervious area
// ================================
var DL = ee.ImageCollection(DMSP_ID);
var dlProj = ee.Image(DL.first()).projection();
var D6cols = KEYS.concat(['dl_sum', 'dl_pos', 'dl_area_km2']);
function d6(img) {
  var v = ee.Image(img).select([0]).rename('v');
  var x = ee.Image.cat([v.max(0).rename('dl_sum'), v.gt(0).rename('dl_pos'),
                        ee.Image.pixelArea().divide(1e6).rename('dl_area_km2')]).reproject(dlProj);
  return reduceUnits(x, dlProj, {year: ee.Date(ee.Image(img).get('system:time_start')).get('year')});
}
// GAIA v10: change_year_index 1..34 = impervious since 2018..1985 (34 = 1985 or earlier); 0 = never
var GAIA = ee.Image('Tsinghua/FROM-GLC/GAIA/v10').select('change_year_index');
var gaiaProj = GAIA.projection();
var GAIAcols = ['geo_id', 'ine_mun_id', 'gaia_hist'];

// ================================
// 9️⃣ D7 — the partition: light grid vs a 93 m sub-grid
// ================================
var D7cols = ['geo_id', 'ine_mun_id', 'one_light', 'one_sub', 'area_light', 'area_sub', 's24_light', 's24_sub'];
function d7() {
  var r = annual(2024).max(0);
  var akmL = ee.Image.pixelArea().divide(1e6);
  var light = ee.Image.cat([ee.Image.constant(1).rename('one_light'), akmL.rename('area_light'),
                            r.rename('s24_light')]).reproject(proj);
  // Sub-grid: each 93 m cell carries its parent light pixel's radiance x (its area / the parent's area)
  var parentArea = ee.Image.pixelArea().reproject(proj).reproject(popProj);
  var sub = ee.Image.cat([ee.Image.constant(1).rename('one_sub'),
                          ee.Image.pixelArea().divide(1e6).rename('area_sub'),
                          r.reproject(proj).reproject(popProj).multiply(ee.Image.pixelArea())
                            .divide(parentArea).rename('s24_sub')]).reproject(popProj);
  var a = light.reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: proj, tileScale: TILE_SCALE});
  var b = sub.reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: popProj, tileScale: 16});
  var union = ee.Feature(units.geometry(1), {geo_id: 'UNION', ine_mun_id: 'UNION'});
  var ua = light.reduceRegion({reducer: ee.Reducer.sum(), geometry: union.geometry(), crs: proj, maxPixels: 1e10});
  var ub = sub.reduceRegion({reducer: ee.Reducer.sum(), geometry: union.geometry(), crs: popProj, maxPixels: 1e11,
                             tileScale: 16});
  var rows = a.map(function(f) {
    var g = ee.Feature(b.filter(ee.Filter.eq('ine_mun_id', f.get('ine_mun_id'))).first());
    return ee.Feature(null, f.toDictionary()).set({one_sub: g.get('one_sub'), area_sub: g.get('area_sub'),
                                                   s24_sub: g.get('s24_sub')});
  });
  return rows.merge(ee.FeatureCollection([ee.Feature(null, ua.combine(ub)).set({geo_id: 'UNION',
                                                                                ine_mun_id: 'UNION'})]));
}

// ================================
// 9️⃣b D8 — non-residential light (AUDIT §6.2.1, amendment 2, PR9)
// ================================
// Light in light-grid pixels that hold no residents in GHS-POP R2023A, the nearest 5-year epoch.
// GHS-POP uses no night-light covariate and allocates people to RESIDENTIAL built-up only, so a lit
// pixel without residents is gas-field, mining, industrial, transport or other non-residential light.
// The population is moved to the light grid by the same conserving density round trip as the weight.
// Also: the same split under the fixed WorldPop 2024 weight, for comparison.
var D8cols = KEYS.concat(['ghs_epoch', 's_all', 's_nores_ghs', 'n_nores_ghs', 's_nores_wp24', 'n_lit_px']);
var EMPTY = 0.5;          // fewer than half a person in a ~0.2 km^2 light pixel = no residents
function ghsEpoch(y) { var e = Math.round(y / 5) * 5; return Math.max(1990, Math.min(2025, e)); }
function ghsLight(epoch) {
  var g = ee.Image('JRC/GHSL/P2023A/GHS_POP/' + epoch).select('population_count');
  var gp = g.projection();
  var z = g.updateMask(g.gte(0)).unmask(0, false).setDefaultProjection(gp);   // -200 nodata -> 0
  return z.divide(ee.Image.pixelArea()).reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})
    .reproject(proj).multiply(ee.Image.pixelArea());
}
var WP24L = popLight(2024);
function d8(y) {
  var e = ghsEpoch(y);
  var r = annual(y);
  var lit = r.gt(0);
  var noRes = ghsLight(e).lt(EMPTY);
  var img = ee.Image.cat([r.multiply(lit).rename('s_all'), r.multiply(lit).multiply(noRes).rename('s_nores_ghs'),
                          lit.multiply(noRes).rename('n_nores_ghs'),
                          r.multiply(lit).multiply(WP24L.lt(EMPTY)).rename('s_nores_wp24'),
                          lit.rename('n_lit_px')]).reproject(proj);
  return reduceUnits(img, proj, {year: y, ghs_epoch: e});
}

// ================================
// 🔟 Run: print-only check, or queue the approved tasks
// ================================
function want(f) { return FAMILIES.indexOf(f) >= 0; }
function flat(list) { return ee.FeatureCollection(list).flatten(); }
if (want('D1')) { outputs(flat(YEARS.map(d1)), 'D1_annual', D1cols); }
if (want('D2')) { outputs(flat(YEARS.map(d2)), 'D2_monthly', D2cols); }
if (want('D3')) {
  var y3 = QUEUE ? yearsList(2012, 2024) : [CHECK_YEAR];
  outputs(flat(y3.map(d3)), 'D3_fire', D3cols);
}
if (want('D4')) {
  if (QUEUE) {
    D4_CHUNKS.forEach(function(ch) {
      outputs(flat(yearsList(ch[0], ch[1]).map(d4)), 'D4_pwnative_' + ch[0] + '_' + ch[1], D4cols);
    });
  } else { outputs(flat(YEARS.map(d4)), 'D4_pwnative', D4cols); }
}
if (want('D5')) {
  var monthsAll = QUEUE ? MON : MON.filterDate(CHECK_YEAR + '-08-01', CHECK_YEAR + '-10-01');
  outputs(ee.FeatureCollection(monthsAll.map(d5)).flatten(), 'D5_unitmonth', D5cols);
}
if (want('D6')) {
  outputs(ee.FeatureCollection(DL.map(d6)).flatten(), 'D6_dmsplike', D6cols);
  var gaiaFc = GAIA.rename('g').reduceRegions({collection: units,
    reducer: ee.Reducer.frequencyHistogram(), crs: gaiaProj, tileScale: 16})
    .map(function(f) { return ee.Feature(null, {geo_id: f.get('geo_id'), ine_mun_id: f.get('ine_mun_id'),
                                                gaia_hist: ee.String.encodeJSON(f.get('histogram'))}); });
  outputs(gaiaFc, 'D6_gaia', GAIAcols);
}
if (want('D7')) { outputs(d7(), 'D7_partition', D7cols); }
if (want('D8')) { outputs(flat(YEARS.map(d8)), 'D8_nonresidential', D8cols); }
print('Diagnostics — ' + (QUEUE ? ('QUEUED families: ' + FAMILIES.join(', ')) :
  'PRINT-ONLY check on ' + CHECK_UNITS.join(', ') + ', year ' + CHECK_YEAR + ' — no task queued'));
