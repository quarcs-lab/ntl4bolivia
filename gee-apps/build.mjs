// Writes the four published apps, gee-apps/<dataset>.js: ntl4bolivia_app.js with DATASET set.
// node gee-apps/build.mjs          write them
// node gee-apps/build.mjs --check  fail if any is missing or differs (CI, tests)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const DATASETS = ['viirs-like-original', 'viirs-like-reharmonized', 'dmsp-like-original', 'dmsp-like-reharmonized'];
const LINE = "var DATASET = 'viirs-like-original';";
const src = readFileSync(join(HERE, 'ntl4bolivia_app.js'), 'utf8');
if (src.split(LINE).length !== 2) throw new Error(`ntl4bolivia_app.js must hold the line ${LINE} once`);

const check = process.argv.includes('--check');
let stale = 0;
for (const d of DATASETS) {
  const body = src
    .replace(LINE, `var DATASET = '${d}';`)
    .replace(' * NTL4Bolivia 2.0: an Earth Engine app for one dataset.', ` * NTL4Bolivia 2.0: the Earth Engine app of the dataset ${d}.\n * Written by gee-apps/build.mjs from gee-apps/ntl4bolivia_app.js: edit that file, not this one.`);
  const f = join(HERE, `${d}.js`);
  if (check) {
    if (!existsSync(f) || readFileSync(f, 'utf8') !== body) { console.error(`stale: gee-apps/${d}.js`); stale++; }
  } else {
    writeFileSync(f, body);
    console.log(`wrote gee-apps/${d}.js`);
  }
}
if (stale) { console.error('run: node gee-apps/build.mjs'); process.exit(1); }
