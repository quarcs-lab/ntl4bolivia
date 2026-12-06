// Runs the Code Editor twin (../ntl_bolivia343.js) under Node for the given series and years, and
// writes the reductions as JSON to stdout, in the layout of pipelines/ee/originals.py's cache.
// The access token comes from the environment (EE_TOKEN), set by js_parity.py; nothing is stored.
// Usage: EE_TOKEN=... EE_PROJECT=... node parity.js viirs-like 1992 2013 2024
//        ... node parity.js viirs-like 2012-03 2012-04     (2.1: months of the monthly VIIRS-like)
//        EE_STATS=1 ... node parity.js ...   (the 2.0 statistics' check: originals.py --stats)
const ee = require('@google/earthengine');
const build = require('../ntl_bolivia343.js');

const [series, ...years] = process.argv.slice(2);
const token = process.env.EE_TOKEN;
const project = process.env.EE_PROJECT || 'ee-carlosmendez777';

function info(obj) {
  return new Promise((resolve, reject) => obj.evaluate((v, err) => (err ? reject(new Error(err)) : resolve(v))));
}

function rows(fc) {
  const out = {};
  for (const f of fc.features) {
    const p = Object.assign({}, f.properties);
    const id = p.geo_id;
    delete p.geo_id;
    out[id] = p;
  }
  return out;
}

ee.data.setAuthToken('', 'Bearer', token, 3600, [], async () => {
  ee.initialize(null, null, async () => {
    const api = build(ee);
    const result = {};
    for (const key of years) {
      const [y, m] = key.split('-').map(Number);           // a year, or a month 'YYYY-MM'
      const r = process.env.EE_STATS ? api.statistics(series, y, m) : api.reductions(series, y, m);
      const one = {};
      for (const k of Object.keys(r)) {
        let attempt = 0;
        for (;;) {
          try { one[k] = rows(await info(r[k])); break; } catch (e) {
            if (++attempt > 4) throw e;
            await new Promise((s) => setTimeout(s, 15000 * attempt));
          }
        }
      }
      result[key] = one;
      process.stderr.write(`${series} ${key} done\n`);
    }
    process.stdout.write(JSON.stringify(result));
  }, (e) => { console.error('init failed', e); process.exit(1); }, null, project);
}, false);
