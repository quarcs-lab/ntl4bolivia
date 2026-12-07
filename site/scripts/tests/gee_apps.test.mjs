// The Earth Engine apps (gee-apps/), four annual and two monthly: each published script is the source with its dataset set, is valid
// JavaScript, and builds the right dataset's images (build() run with a stub of the Earth Engine client). The daily app
// (black-marble-daily.js) opens NASA's Black Marble collection, and its windows stay inside the catalog.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const APPS = join(ROOT, 'gee-apps');
const DATASETS = ['viirs-like-original', 'viirs-like-reharmonized', 'dmsp-like-original', 'dmsp-like-reharmonized'];
const require = createRequire(import.meta.url);

test('the six published scripts are up to date with their sources (build.mjs --check)', () => {
  execFileSync(process.execPath, [join(APPS, 'build.mjs'), '--check'], { stdio: 'pipe' });
});

test('each published script is valid JavaScript and names its dataset', () => {
  for (const d of DATASETS) {
    const f = join(APPS, `${d}.js`);
    execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' });
    assert.match(readFileSync(f, 'utf8'), new RegExp(`^var DATASET = '${d}';$`, 'm'));
  }
});

test('the site links the four apps by dataset id', () => {
  const ts = readFileSync(join(ROOT, 'site', 'src', 'lib', 'geeApps.ts'), 'utf8');
  assert.match(ts, /view\/\$\{geeAppName\(ds\)\}/);
  assert.match(ts, /gee-apps\/\$\{ds\}\.js/);
});

// A stub of the ee client: records the asset ids the app opens.
function stubEE() {
  const opened = [];
  const chain = () => new Proxy(function () {}, {
    get: (_, k) => (k === 'then' ? undefined : chain()),
    apply: () => chain(),
  });
  const ee = {
    ImageCollection: (id) => { opened.push(id); return chain(); },
    Image: (id) => { if (typeof id === 'string') opened.push(id); return chain(); },
    FeatureCollection: (id) => { if (typeof id === 'string') opened.push(id); return chain(); },
    Filter: chain(), Reducer: chain(), String: chain(), Number: chain(), Feature: chain(),
  };
  ee.Image.cat = chain();
  ee.Image.constant = chain();
  return { ee, opened };
}

test('build() opens the dataset’s own images', () => {
  const build = require(join(APPS, 'ntl4bolivia_app.js'));
  for (const d of DATASETS) {
    const { ee, opened } = stubEE();
    const api = build(ee, d);
    assert.equal(api.id, d);
    assert.equal(api.years.length, 33);
    assert.deepEqual(api.radii, [1000, 5000, 10000]);
    api.light('mean', 2013); api.light('pw', 2013); api.land(2013);
    const A = 'projects/ee-carlosmendez777/assets';
    const grid = d.startsWith('viirs') ? '15s' : '30s';
    const expect = d.endsWith('original')
      ? [`${A}/${d.startsWith('viirs') ? 'viirs_like_annual' : 'dmsp_like_econ'}`]
      : [`${A}/ntl4bolivia/rh/${d}-mean`, `${A}/ntl4bolivia/rh/${d}-pw`];
    for (const id of [...expect, `${A}/bolivia/bolivia343`, `${A}/ntl4bolivia/aux/pop2024_${grid}`, `${A}/ntl4bolivia/aux/water_${grid}`, `${A}/ntl4bolivia/aux/saltB_${grid}`]) {
      assert.ok(opened.includes(id), `${d}: opens ${id}`);
    }
    assert.ok(!opened.some((id) => /aux\/\w+_(15s|30s)$/.test(id) && !id.endsWith(grid)), `${d}: only its own grid`);
  }
  assert.throws(() => build(stubEE().ee, 'viirs-like-original-mean'));
});

// ------------------------------------------------------------------------------------------------ monthly (2.1)
const MONTHLY = ['viirs-like-monthly-original', 'viirs-like-monthly-reharmonized'];

test('the two monthly scripts are valid JavaScript, name their dataset, and the reharmonized one carries 343 links', () => {
  for (const d of MONTHLY) {
    const f = join(APPS, `${d}.js`);
    execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' });
    const js = readFileSync(f, 'utf8');
    assert.match(js, new RegExp(`^var DATASET = '${d}';$`, 'm'));
    assert.match(js, /Written by gee-apps\/build\.mjs from gee-apps\/ntl4bolivia_monthly_app\.js/);
    const rows = js.match(/^\s+\['BO-\d\d-\d\d-\d\d', -?[\d.e-]+, -?[\d.e-]+\],?$/gm) ?? [];
    assert.equal(rows.length, d.endsWith('reharmonized') ? 343 : 0, d);
  }
});

test('a monthly build() opens the monthly source, knows its months, and only the reharmonized one rescales', () => {
  const A = 'projects/ee-carlosmendez777/assets';
  for (const d of MONTHLY) {
    const build = require(join(APPS, `${d}.js`));
    const { ee, opened } = stubEE();
    ee.Array = () => ({});
    const api = build(ee, d);
    assert.equal(api.id, d);
    assert.equal(api.kind, d.endsWith('reharmonized') ? 'reharmonized' : 'original');
    assert.equal(api.years.length, 33);
    assert.deepEqual(api.months(1992), [4, 5, 6, 7, 8, 9, 10, 11, 12]);
    assert.equal(api.months(2012).length, 12);
    assert.equal(api.period(2012, 4), '2012-04');
    assert.equal(api.seam, '2012-04');
    assert.equal(api.step, '2017-01');
    assert.deepEqual(api.radii, [1000, 5000, 10000]);
    assert.equal(!!api.rh, d.endsWith('reharmonized'));
    if (api.rh) assert.equal(api.rh.links.length, 343);
    api.light('mean', 2011, 6); api.light('pw', 2018, 6); api.land(2011);
    for (const id of [`${A}/viirs_like_monthly`, `${A}/bolivia/bolivia343`, `${A}/ntl4bolivia/aux/pop2024_15s`, `${A}/ntl4bolivia/aux/water_15s`, `${A}/ntl4bolivia/aux/saltB_15s`]) {
      assert.ok(opened.includes(id), `${d}: opens ${id}`);
    }
    assert.equal(opened.includes(`${A}/ntl4bolivia/units/units_15s`), d.endsWith('reharmonized'), `${d}: unit labels only to rescale`);
    assert.throws(() => build(stubEE().ee, 'viirs-like-original'));
  }
});

test('the site links the two monthly apps by dataset id', () => {
  const ts = readFileSync(join(ROOT, 'site', 'src', 'lib', 'geeApps.ts'), 'utf8');
  assert.match(ts, /import type \{ MonthlyId \} from '\.\/periods'/);
  const view = readFileSync(join(ROOT, 'site', 'src', 'components', 'GeeAppsView.tsx'), 'utf8');
  assert.match(view, /MONTHLY\.map\(\(d\) =>/);
});

test('the daily app opens Black Marble, and its windows stay inside the catalog', () => {
  const f = join(APPS, 'black-marble-daily.js');
  execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' });
  const { ee, opened } = stubEE();
  const api = require(f)(ee);
  assert.ok(opened.includes('NASA/VIIRS/002/VNP46A2'));
  assert.ok(opened.includes('projects/ee-carlosmendez777/assets/bolivia/bolivia343'));
  assert.deepEqual(api.radii, [1000, 5000, 10000]);
  assert.deepEqual(api.lengths, [1, 3, 6, 12, 24]);
  // the six months that end with the latest night (the app's opening window), cut the day after it
  assert.deepEqual(api.window(2026, 6, 6, '2026-11-02'), { start: '2026-06-01', end: '2026-11-03', t0: Date.UTC(2026, 5, 1), days: 155 });
  // the catalog starts on 19 January 2012; a leap February has 29 nights
  assert.deepEqual(api.window(2012, 1, 1, '2026-11-02'), { start: '2012-01-19', end: '2012-02-01', t0: Date.UTC(2012, 0, 19), days: 13 });
  assert.equal(api.window(2024, 2, 1, '2026-11-02').days, 29);
  assert.equal(api.window(2024, 12, 24, '2026-11-02').days, 702);
  const ts = readFileSync(join(ROOT, 'site', 'src', 'lib', 'geeApps.ts'), 'utf8');
  assert.match(ts, /DAILY_APP = 'black-marble-daily'/);
});
