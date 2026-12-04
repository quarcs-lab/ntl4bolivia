/**
 * Diagnostic tables for the DMSP-like panel of Bolivia's 343 municipalities (AUDIT.md §1).
 *
 * The unit-year tables that the pre-registered rules need, exported ONCE before any rule is decided.
 * Nothing here changes a delivered value. Built on the VIIRS-like audit's diagnostics script
 * (../ntl-popweighted-bolivia-adm3-viirs-like/tools/ee_diagnostics_bolivia343.js, families D3 and D8), whose
 * reductions were measured there.
 *
 * 🔹 Families (one export task each; the owner approves every task before it is started):
 *   H hist    — per unit-year 1992-2024, on the light grid: the coverage-weighted pixel-equivalents at
 *               each DN value 1..10 and above 10, all positive light, and the observed pixels (PT1, the
 *               strict lit threshold)
 *   N nonres  — light on light-grid pixels with no residents in GHS-POP R2023A, nearest 5-year epoch,
 *               and under the fixed WorldPop 2024 weight, 1992-2024 (PT5; the VIIRS-like D8 method)
 *   F fire    — 2014-2024: the light on 30" pixels with at least one NIGHT fire detection that year
 *               (VNP14A1 FireMask >= 7, QA bit 4 = 0, dilated by one light pixel) (PT4)
 *   V vnl     — EOG's annual VNL v2 (Earth Engine ANNUAL_V21 + ANNUAL_V22), unit sums on its own 15"
 *               grid, every year Earth Engine holds: the secondary yardstick of PT2
 *
 * Every reduction pins its grid with a Projection and no metre scale. ee.Reducer.sum() alone over a
 * multi-band image names the reduceRegions outputs by BAND (measured 2026-12-02, VIIRS-like probes4).
 *
 * Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
 */

// ================================
// 1️⃣ CONFIG
// ================================
var QUEUE    = false;          // false = print-only check on three units and CHECK_YEARS; true = queue tasks
var FAMILIES = ['H', 'N', 'F', 'V'];                          // which tasks to queue when QUEUE = true
var CHECK_UNITS = ['020105', '021703', '070101'];             // El Alto, Tito Yupanqui, Santa Cruz
var CHECK_YEARS = [2013, 2019];                               // one DMSP year, one VIIRS-derived year
var DRIVE_FOLDER = 'gee';
var PREFIX = 'diag_dmsplike_bolivia343_';
var TILE_SCALE = 8;
var DL_ID    = 'projects/ee-carlosmendez777/assets/dmsp_like_econ';
var UNITS_ID = 'projects/ee-carlosmendez777/assets/bolivia/bolivia343';
var BAND     = 'b1';
var FIRST_YEAR = 1992, LAST_YEAR = 2024;                      // the panel's span (owner decision)
var FIRE_FIRST = 2014;                                        // the VIIRS-derived years
var EMPTY = 0.5;      // fewer than half a person in a light pixel = no residents (the VIIRS-like D8 rule)

// ================================
// 2️⃣ Inputs
// ================================
var DL    = ee.ImageCollection(DL_ID).select(BAND)
              .filterDate(FIRST_YEAR + '-01-01', (LAST_YEAR + 1) + '-01-01').sort('system:time_start');
var UNITS = ee.FeatureCollection(UNITS_ID).select(['geo_id', 'ine_mun_id', 'name', 'dept']);
var proj  = ee.Image(DL.first()).projection();               // the 30" light grid
var units = QUEUE ? UNITS : UNITS.filter(ee.Filter.inList('ine_mun_id', CHECK_UNITS));
function yearsList(a, b) { var out = []; for (var y = a; y <= b; y++) { out.push(y); } return out; }
function yearsFor(a, b) {
  return QUEUE ? yearsList(a, b) : CHECK_YEARS.filter(function(y) { return y >= a && y <= b; });
}

function annual(y) {
  return ee.Image(DL.filter(ee.Filter.calendarRange(y, y, 'year')).first()).rename('r');
}

// WorldPop R2025A, BOL raster, zero-filled on its own 3" grid, moved onto the light grid by the
// conserving density round trip (the main script's popWeightFor; 100 cells per 30" pixel)
function popLight(year) {
  var ic = ee.ImageCollection('WorldPop/GP/100m/R2025A/v1/pop').filter(ee.Filter.eq('year', year))
             .filter(ee.Filter.eq('country', 'BOL'));
  var p = ee.Image(ic.first()).projection();
  var m = ic.select('population').mosaic();
  var z = m.updateMask(m.gte(0)).setDefaultProjection(p).unmask(0, false).setDefaultProjection(p);
  return z.divide(ee.Image.pixelArea()).reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})
    .reproject(proj).multiply(ee.Image.pixelArea());
}

function reduceUnits(img, p, extra) {
  return img.reduceRegions({collection: units, reducer: ee.Reducer.sum(), crs: p, tileScale: TILE_SCALE})
    .map(function(f) { return ee.Feature(null, f.toDictionary()).set(extra); });
}
function outputs(fc, family, cols) {
  if (QUEUE) {
    Export.table.toDrive({collection: fc, description: PREFIX + family, folder: DRIVE_FOLDER,
                          fileNamePrefix: PREFIX + family, fileFormat: 'CSV', selectors: cols});
  } else {
    fc.limit(6).evaluate(function(v, err) {
      print(family + ' ' + (err ? ('ERROR ' + err) :
        JSON.stringify(v.features.map(function(f) { return f.properties; }))));
    });
  }
}
var KEYS = ['geo_id', 'ine_mun_id', 'year'];

// ---- Identity prints (always; metadata only) ------------------------------------------------------
print('DMSP-like: images in the span (RECORDED 33, 1992-2024), band names, grid scale (m):',
  DL.size(), ee.Image(ee.ImageCollection(DL_ID).first()).bandNames(), proj.nominalScale());

// ================================
// 3️⃣ H — the DN histogram (PT1)
// ================================
var DN_VALUES = yearsList(1, 10);           // DN 1..10, plus "above 10"
var Hcols = KEYS.concat(['s_all', 'n_valid']);
DN_VALUES.forEach(function(d) { Hcols.push('h' + (d < 10 ? '0' : '') + d); });
Hcols.push('h11p');
function hTable(y) {
  var r = annual(y);
  var bands = [r.max(0).rename('s_all'), r.mask().rename('n_valid')];
  DN_VALUES.forEach(function(d) { bands.push(r.eq(d).rename('h' + (d < 10 ? '0' : '') + d)); });
  bands.push(r.gt(10).rename('h11p'));
  return reduceUnits(ee.Image.cat(bands).reproject(proj), proj, {year: y});
}

// ================================
// 4️⃣ N — non-residential light (PT5; the VIIRS-like D8 method on this grid)
// ================================
var Ncols = KEYS.concat(['ghs_epoch', 's_all', 's_nores_ghs', 'n_nores_ghs', 's_nores_wp24', 'n_lit_px']);
function ghsEpoch(y) { var e = Math.round(y / 5) * 5; return Math.max(1990, Math.min(2025, e)); }
function ghsLight(epoch) {
  var g = ee.Image('JRC/GHSL/P2023A/GHS_POP/' + epoch).select('population_count');
  var gp = g.projection();
  var z = g.updateMask(g.gte(0)).unmask(0, false).setDefaultProjection(gp);   // -200 nodata -> 0
  return z.divide(ee.Image.pixelArea()).reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 4096})
    .reproject(proj).multiply(ee.Image.pixelArea());
}
var WP24L = popLight(2024);
function nTable(y) {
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
// 5️⃣ F — night fires in the VIIRS-derived years (PT4)
// ================================
var FIRE = ee.ImageCollection('NASA/VIIRS/002/VNP14A1');
var Fcols = KEYS.concat(['s_all', 's_fire', 'n_fire_px', 'n_lit_px', 'fire_days']);
function fTable(y) {
  var start = ee.Date.fromYMD(y, 1, 1), end = start.advance(1, 'year');
  var days = FIRE.filterDate(start, end);
  // 1 where a NIGHT fire was detected on any day of the year (the VIIRS-like D3 definition), on the
  // light grid, dilated by one light pixel
  var f = days.map(function(i) {
    return i.select('FireMask').gte(7).and(i.select('QA').bitwiseAnd(16).eq(0));
  }).max().unmask(0).reproject(proj).focal_max({radius: 1, kernelType: 'square', units: 'pixels'})
    .reproject(proj).rename('f');
  var r = annual(y).max(0);
  var img = ee.Image.cat([r.rename('s_all'), r.multiply(f).rename('s_fire'), f.rename('n_fire_px'),
                          r.gt(0).rename('n_lit_px')]).reproject(proj);
  return reduceUnits(img, proj, {year: y, fire_days: days.size()});
}

// ================================
// 6️⃣ V — EOG's annual VNL v2 (the secondary yardstick of PT2)
// ================================
var VNL = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21').merge(ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V22'));
var vnlProj = ee.Image(ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21').first()).select('average').projection();
print('VNL v2 in Earth Engine: [year, system:index] for every image (the years V can cover):',
  VNL.sort('system:time_start').map(function(i) {
    return ee.Feature(null, {v: ee.List([ee.Date(i.get('system:time_start')).get('year'), i.get('system:index')])});
  }).aggregate_array('v'));
print('VNL v2: properties and bands of the first image (look for the input configuration):',
  ee.Image(VNL.sort('system:time_start').first()).propertyNames(),
  ee.Image(VNL.sort('system:time_start').first()).bandNames());
var Vcols = KEYS.concat(['vnl_index', 'v_avg_masked', 'v_avg', 'v_lit_px', 'v_valid_px']);
function vTable(y) {
  var img = ee.Image(VNL.filter(ee.Filter.calendarRange(y, y, 'year')).first());
  var am = img.select('average_masked').unmask(0);
  var x = ee.Image.cat([am.rename('v_avg_masked'), img.select('average').unmask(0).rename('v_avg'),
                        am.gt(0).rename('v_lit_px'), img.select('average').mask().rename('v_valid_px')])
            .reproject(vnlProj);
  return reduceUnits(x, vnlProj, {year: y, vnl_index: img.get('system:index')});
}
function vYears() {
  // only the years Earth Engine holds (the VIIRS-like D3 code records that 2012 has no VNL image)
  return yearsFor(2012, LAST_YEAR);
}

// ================================
// 7️⃣ Run: print-only check, or queue the approved tasks
// ================================
function want(f) { return FAMILIES.indexOf(f) >= 0; }
function flat(list) { return ee.FeatureCollection(list).flatten(); }
if (want('H')) { outputs(flat(yearsFor(FIRST_YEAR, LAST_YEAR).map(hTable)), 'H_hist', Hcols); }
if (want('N')) { outputs(flat(yearsFor(FIRST_YEAR, LAST_YEAR).map(nTable)), 'N_nonres', Ncols); }
if (want('F')) { outputs(flat(yearsFor(FIRE_FIRST, LAST_YEAR).map(fTable)), 'F_fire', Fcols); }
if (want('V')) {
  // A year without a VNL image would make first() null and fail the whole task, so the years are
  // filtered to those the collection holds, server-side.
  var held = VNL.aggregate_array('system:time_start').map(function(t) { return ee.Date(t).get('year'); });
  var vy = ee.List(vYears()).filter(ee.Filter.inList('item', held));
  outputs(ee.FeatureCollection(vy.map(function(y) { return vTable(ee.Number(y).int()); })).flatten(),
          'V_vnl', Vcols);
}
print('Diagnostics — ' + (QUEUE ? ('QUEUED families: ' + FAMILIES.join(', ')) :
  'PRINT-ONLY check on ' + CHECK_UNITS.join(', ') + ', years ' + CHECK_YEARS.join(', ') + ' — no task queued'));
