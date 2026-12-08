// GDO-Bolivia (src/lib/gdo.ts): every dataset folder has its GDO id, page and data folder, and the geo4bolivia code
// tab loads its own id with the right variable and periods, in lines that fit the code box.
// Run: npm test (Node >= 23 strips the types of src/lib/gdo.ts; its imports are type-only).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { DATASETS } from '../../src/lib/eras.ts';
import { GDO, GDO_ORDER, GDO_SITE, GDO_REPO, GEO4BOLIVIA_GUIDE, gdoArticles, gdoSnippet } from '../../src/lib/gdo.ts';

const ROOT = new URL('../../../', import.meta.url).pathname;
const folders = readdirSync(join(ROOT, 'datasets')).filter((f) => !f.startsWith('_') && statSync(join(ROOT, 'datasets', f)).isDirectory());

test('the six dataset folders, and no other, have a GDO counterpart', () => {
  assert.deepEqual([...GDO_ORDER].sort(), [...folders].sort());
  assert.equal(GDO_ORDER.length, 6);
  for (const d of DATASETS) assert.ok(GDO[d], `annual dataset ${d}`);
});

test('the GDO ids, pages and data folders', () => {
  const ids = {
    'viirs-like-original': 'ntl_viirs', 'viirs-like-reharmonized': 'ntl_viirs_rh', 'dmsp-like-original': 'ntl_dmsp',
    'dmsp-like-reharmonized': 'ntl_dmsp_rh', 'viirs-like-monthly-original': 'ntl_viirs_m', 'viirs-like-monthly-reharmonized': 'ntl_viirs_m_rh',
  };
  for (const [d, id] of Object.entries(ids)) {
    assert.equal(GDO[d].id, id);
    assert.equal(GDO[d].page, `${GDO_SITE}indicators/municipalities343-${id.replace(/_/g, '-')}/`);
    assert.equal(GDO[d].data, `${GDO_REPO}/tree/main/data/${id}`);
  }
  assert.equal(GDO_SITE, 'https://quarcs-lab.github.io/gdo4bolivia/');
});

test('each snippet installs geo4bolivia, loads its own id, the right variable and periods, and fits the code box', () => {
  for (const d of GDO_ORDER) {
    const s = gdoSnippet(d), id = GDO[d].id;
    const v = d.endsWith('-reharmonized') ? 'ln_ntl_mean_rh' : 'ln_ntl_mean';
    assert.match(s, /^!pip install -q "geo4bolivia>=0\.10"\nimport geo4bolivia as geo\n/);
    assert.ok(s.includes(`geo.load("${id}", variables="${v}"`), `${d}: loads ${id}/${v}`);
    assert.ok(s.includes(`geo.load("${id}", scale="department")`), `${d}: department values`);
    const p = d.includes('-monthly-') ? '"2013-12", "2024-12"' : d.startsWith('dmsp-like') ? '2014, 2024' : '2013, 2024';
    assert.ok(s.includes(d.includes('-monthly-') ? `periods=[${p}]` : `years=[${p}]`), `${d}: periods`);
    assert.ok(s.includes(`geo.map(df, "${v}", year=[${p}])`), `${d}: map`);
    for (const line of s.split('\n')) assert.ok(line.length <= 84, `${d}: ${line.length} > 84: ${line}`);
  }
});

test('each snippet points to the guide, and each dataset to the articles that fit it', () => {
  const docs = 'https://quarcs-lab.github.io/geo4bolivia/articles/';
  assert.equal(GEO4BOLIVIA_GUIDE, `${docs}ntl-guide.html`);
  for (const d of GDO_ORDER) {
    assert.ok(gdoSnippet(d).includes(`\n\n# Guide: ${GEO4BOLIVIA_GUIDE}\n`), `${d}: the guide comment after the imports`);
    const urls = gdoArticles(d).map((a) => a.url.replace(docs, ''));
    const fit = d.includes('-monthly-') ? 'ntl-monthly.html' : 'ntl-development.html';
    assert.deepEqual(urls.slice(0, 1), ['ntl-guide.html'], d);
    assert.ok(urls.includes('case-study-ntl.html') && urls.includes(fit), `${d}: ${urls}`);
    for (const a of gdoArticles(d)) assert.ok(a.en && a.es, `${d}: both languages`);
  }
});
