// Runs a monthly app's Earth Engine part (build() of the published script ../<dataset>.js, which holds the
// reharmonized app's constants) under Node: the statistic of the app's rings, over municipal polygons instead of
// rings, for the given dataset, units and months. check_apps_monthly.py compares the result with the dataset's
// panel. The access token comes from the environment (EE_TOKEN), set by check_apps_monthly.py; nothing is stored.
// Usage: EE_TOKEN=... node check_monthly.js <dataset> <geo_id,...> <YYYY-MM,...> [--rings lon,lat year,year,...]
const path = require('path');
const ee = require(path.resolve(__dirname, '../../pipelines/ee/node/node_modules/@google/earthengine'));

const [dataset, ids, periods, flag, lonlat, ringYears] = process.argv.slice(2);
const build = require(path.resolve(__dirname, '..', `${dataset}.js`));
const token = process.env.EE_TOKEN;
const project = process.env.EE_PROJECT || 'ee-carlosmendez777';
const COLS = ['ring_1km', 'ring_5km', 'ring_10km'];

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
      // The constants the published script carries (null for the original), for the check against the files.
      const out = { dataset, constants: api.rh, units: {}, rings: null, timing_s: {} };
      const months = periods.split(',').map((t) => [Number(t.slice(0, 4)), Number(t.slice(5, 7))]);
      for (const g of ids.split(',')) {
        const unit = api.units.filter(ee.Filter.eq('geo_id', g)).first();
        const geom = ee.Feature(unit).geometry();
        out.units[g] = {};
        for (const stat of ['mean', 'pw']) {
          const fc = await retry(() => info(api.periodTable(stat, months, [geom], ['v'])));
          out.units[g][stat] = Object.fromEntries(fc.features.map((f) => [f.properties.period, f.properties.v ?? null]));
        }
        process.stderr.write(`${dataset} ${g} done\n`);
      }
      if (flag === '--rings') {
        // The app's chart: the 12 months of one year in the three rings around the point, timed as a click.
        const [lon, lat] = lonlat.split(',').map(Number);
        const point = ee.Geometry.Point([lon, lat]);
        const unit = await retry(() => info(api.unitAt(point)));
        out.rings = { point: [lon, lat], unit: unit && unit.properties, years: {} };
        for (const year of ringYears.split(',').map(Number)) {
          out.rings.years[year] = {};
          for (const stat of ['mean', 'pw']) {
            const t0 = Date.now();
            const fc = await retry(() => info(api.table(stat, year, api.rings(point), COLS)));
            out.timing_s[`${year}_${stat}`] = (Date.now() - t0) / 1000;
            out.rings.years[year][stat] = fc.features.map((f) => f.properties);
          }
          process.stderr.write(`${dataset} rings ${year} done\n`);
        }
        // The map's opening image (2024-12) and an era-1 month, each as one reduction over the 10 km ring.
        for (const [y, m] of [[2024, 12], [2000, 1]]) {
          const t0 = Date.now();
          await retry(() => info(api.mapImage('mean', y, m).reduceRegion({ reducer: ee.Reducer.max(), geometry: point.buffer(10000), scale: 1000 })));
          out.timing_s[`map_${api.period(y, m)}`] = (Date.now() - t0) / 1000;
        }
      }
      // Exit once written: a request given up on may still hold a socket open.
      process.stdout.write(JSON.stringify(out), () => process.exit(0));
    } catch (e) {
      console.error(e);
      process.exit(1);
    }
  }, (e) => { console.error('init failed', e); process.exit(1); }, null, project);
}, false);
