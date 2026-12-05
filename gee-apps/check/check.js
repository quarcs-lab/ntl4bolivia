// Runs the app's Earth Engine part (../ntl4bolivia_app.js, build()) under Node: the statistic of the
// app's rings, over municipal polygons instead of rings, for the given dataset, units and years.
// check_apps.py compares the result with the dataset's panel. The access token comes from the
// environment (EE_TOKEN), set by check_apps.py; nothing is stored.
// Usage: EE_TOKEN=... node check.js <dataset> <geo_id,geo_id,...> [--rings lon,lat]
const path = require('path');
const ee = require(path.resolve(__dirname, '../../pipelines/ee/node/node_modules/@google/earthengine'));
const build = require('../ntl4bolivia_app.js');

const [dataset, ids, flag, lonlat] = process.argv.slice(2);
const token = process.env.EE_TOKEN;
const project = process.env.EE_PROJECT || 'ee-carlosmendez777';

// One request, given up after 4 minutes (a request Earth Engine never answers would otherwise hang the check);
// retry() then sends it again.
const TIMEOUT_MS = 240000;
const info = (obj) => new Promise((resolve, reject) => {
  const timer = setTimeout(() => reject(new Error(`no answer in ${TIMEOUT_MS / 1000} s`)), TIMEOUT_MS);
  obj.evaluate((v, err) => { clearTimeout(timer); if (err) reject(new Error(err)); else resolve(v); });
});

async function retry(f) {
  for (let attempt = 0; ; attempt++) {
    try { return await f(); } catch (e) {
      process.stderr.write(`  attempt ${attempt + 1} failed: ${e.message}\n`);
      if (attempt >= 3) throw e;
      await new Promise((s) => setTimeout(s, 10000 * (attempt + 1)));
    }
  }
}

ee.data.setAuthToken('', 'Bearer', token, 3600, [], () => {
  ee.initialize(null, null, async () => {
    try {
      const api = build(ee, dataset);
      const out = { dataset, units: {}, rings: null, timing_s: {} };
      const geo = ids.split(',');
      for (const g of geo) {
        const unit = api.units.filter(ee.Filter.eq('geo_id', g)).first();
        const geom = ee.Feature(unit).geometry();
        out.units[g] = {};
        for (const stat of ['mean', 'pw']) {
          const fc = await retry(() => info(api.table(stat, [geom], ['v'])));
          out.units[g][stat] = Object.fromEntries(fc.features.map((f) => [f.properties.year, f.properties.v ?? null]));
        }
        process.stderr.write(`${dataset} ${g} done\n`);
      }
      if (flag === '--rings') {
        const [lon, lat] = lonlat.split(',').map(Number);
        const point = ee.Geometry.Point([lon, lat]);
        const unit = await retry(() => info(api.unitAt(point)));
        out.rings = { point: [lon, lat], unit: unit && unit.properties };
        for (const stat of ['mean', 'pw']) {
          const t0 = Date.now();
          const fc = await retry(() => info(api.table(stat, api.rings(point), ['ring_1km', 'ring_5km', 'ring_10km'])));
          out.timing_s[stat] = (Date.now() - t0) / 1000;
          out.rings[stat] = fc.features.map((f) => f.properties);
        }
        const t0 = Date.now();
        await retry(() => info(api.mapImage(stat0(), 'max').reduceRegion({ reducer: ee.Reducer.max(), geometry: point.buffer(10000), scale: 1000 })));
        out.timing_s.map_max = (Date.now() - t0) / 1000;
      }
      // Exit once written: a request given up on may still hold a socket open.
      process.stdout.write(JSON.stringify(out), () => process.exit(0));
    } catch (e) {
      console.error(e);
      process.exit(1);
    }
  }, (e) => { console.error('init failed', e); process.exit(1); }, null, project);
}, false);

function stat0() { return 'mean'; }
