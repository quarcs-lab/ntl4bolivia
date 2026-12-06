// Writes the six published apps, gee-apps/<dataset>.js:
//   the four annual ones   ntl4bolivia_app.js with DATASET set;
//   the two monthly ones   ntl4bolivia_monthly_app.js with DATASET set and, in the reharmonized one, the
//                          reharmonization's constants written into reharmonization(): c0 and F from
//                          pipelines/reharmonize/results/viirs_like_monthly.json, each unit's links from
//                          datasets/viirs-like-monthly-reharmonized/data/links.csv, in the order of the unit labels
//                          (ntl4bolivia/units/units_15s: label k = the k-th unit of datasets/_shared/units.csv).
// node gee-apps/build.mjs          write them
// node gee-apps/build.mjs --check  fail if any is missing or differs (CI, tests)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = join(HERE, '..');
const outputs = [];          // [dataset, body]

// ------------------------------------------------------------------------------------------- annual
const DATASETS = ['viirs-like-original', 'viirs-like-reharmonized', 'dmsp-like-original', 'dmsp-like-reharmonized'];
const LINE = "var DATASET = 'viirs-like-original';";
const src = readFileSync(join(HERE, 'ntl4bolivia_app.js'), 'utf8');
if (src.split(LINE).length !== 2) throw new Error(`ntl4bolivia_app.js must hold the line ${LINE} once`);
for (const d of DATASETS) {
  const body = src
    .replace(LINE, `var DATASET = '${d}';`)
    .replace(' * NTL4Bolivia 2.0: an Earth Engine app for one dataset.', ` * NTL4Bolivia 2.0: the Earth Engine app of the dataset ${d}.\n * Written by gee-apps/build.mjs from gee-apps/ntl4bolivia_app.js: edit that file, not this one.`);
  outputs.push([d, body]);
}

// ------------------------------------------------------------------------------------------- monthly
const MONTHLY = ['viirs-like-monthly-original', 'viirs-like-monthly-reharmonized'];
const MLINE = "var DATASET = 'viirs-like-monthly-original';";
const MHEAD = ' * NTL4Bolivia 2.1: an Earth Engine app for one monthly dataset.';
const STUB = 'function reharmonization() {\n  return null;\n}\n';
const msrc = readFileSync(join(HERE, 'ntl4bolivia_monthly_app.js'), 'utf8');
for (const [s, what] of [[MLINE, 'the line'], [MHEAD, 'the header line'], [STUB, 'the stub']]) {
  if (msrc.split(s).length !== 2) throw new Error(`ntl4bolivia_monthly_app.js must hold ${what} ${JSON.stringify(s)} once`);
}

// One CSV line into fields (double quotes allowed).
function fields(line) {
  const out = [];
  let cur = '', q = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (q) {
      if (c === '"' && line[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c;
    } else if (c === '"') q = true; else if (c === ',') { out.push(cur); cur = ''; } else cur += c;
  }
  out.push(cur);
  return out;
}
function csv(path) {
  const [head, ...rows] = readFileSync(path, 'utf8').split(/\r?\n/).filter((l) => l.length);
  const h = fields(head);
  return rows.map((l) => { const f = fields(l); return Object.fromEntries(h.map((k, i) => [k, f[i]])); });
}
// A number as the file writes it (the same double in JavaScript), refused if it is not a plain finite number.
function literal(s, what) {
  if (!/^-?\d+(\.\d+)?([eE][-+]?\d+)?$/.test(s) || !Number.isFinite(Number(s))) throw new Error(`${what}: not a number: ${s}`);
  return s;
}

function reharmonization() {
  const r = JSON.parse(readFileSync(join(REPO, 'pipelines/reharmonize/results/viirs_like_monthly.json'), 'utf8')).results;
  if (!Number.isFinite(r.c0) || !Number.isFinite(r.floor)) throw new Error('viirs_like_monthly.json: no c0 or floor');
  const order = csv(join(REPO, 'datasets/_shared/units.csv')).map((u) => u.geo_id);
  const links = { mean: new Map(), pw: new Map() };
  for (const row of csv(join(REPO, 'datasets/viirs-like-monthly-reharmonized/data/links.csv'))) {
    if (!(row.family in links) || links[row.family].has(row.geo_id)) throw new Error(`links.csv: row ${row.family} ${row.geo_id}`);
    links[row.family].set(row.geo_id, literal(row.ln_L, `links.csv ${row.family} ${row.geo_id}`));
  }
  if (order.length !== 343 || links.mean.size !== 343 || links.pw.size !== 343) throw new Error('343 units and 343 links per family expected');
  const rows = order.map((g) => {
    if (!links.mean.has(g) || !links.pw.has(g)) throw new Error(`links.csv: no link for ${g}`);
    return `      ['${g}', ${links.mean.get(g)}, ${links.pw.get(g)}]`;
  });
  const c0 = `    c0: ${r.c0},`, floor = `    floor: ${r.floor},`;
  const w = Math.max(c0.length, floor.length) + 2;
  return [
    'function reharmonization() {',
    '  return {',
    `${c0.padEnd(w)}// nW/cm²/sr: from 2017-01, subtracted from every pixel (max(V - c0, 0))`,
    `${floor.padEnd(w)}// F, nW/cm²/sr: from 2012-04, a value below it reads 0`,
    '    // Each unit\'s links, one row per unit label (label k = row k): [geo_id, link_ln_mean, link_ln_pw];',
    '    // an era-1 pixel is multiplied by exp(link) of its unit (the mean link for the plain mean, the PW link',
    '    // for the PW mean).',
    '    links: [',
    rows.join(',\n'),
    '    ]',
    '  };',
    '}',
    '',
  ].join('\n');
}

for (const d of MONTHLY) {
  let body = msrc
    .replace(MLINE, `var DATASET = '${d}';`)
    .replace(MHEAD, ` * NTL4Bolivia 2.1: the Earth Engine app of the dataset ${d}.\n * Written by gee-apps/build.mjs from gee-apps/ntl4bolivia_monthly_app.js: edit that file, not this one.`);
  if (d.endsWith('reharmonized')) { const rh = reharmonization(); body = body.replace(STUB, () => rh); }
  outputs.push([d, body]);
}

// ------------------------------------------------------------------------------------------- write or check
const check = process.argv.includes('--check');
let stale = 0;
for (const [d, body] of outputs) {
  const f = join(HERE, `${d}.js`);
  if (check) {
    if (!existsSync(f) || readFileSync(f, 'utf8') !== body) { console.error(`stale: gee-apps/${d}.js`); stale++; }
  } else {
    writeFileSync(f, body);
    console.log(`wrote gee-apps/${d}.js`);
  }
}
if (stale) { console.error('run: node gee-apps/build.mjs'); process.exit(1); }
