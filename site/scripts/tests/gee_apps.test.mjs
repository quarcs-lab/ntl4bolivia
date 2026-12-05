// The four Earth Engine apps (gee-apps/): each published script is the source with its dataset set, is valid
// JavaScript, and builds the right dataset's images (build() run with a stub of the Earth Engine client).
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

test('the four published scripts are up to date with ntl4bolivia_app.js', () => {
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
