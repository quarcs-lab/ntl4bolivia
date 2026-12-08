// The geometrics articles (Learn → Spatial analysis with geometrics): every article in the registry has its prose, its
// executed results and its figures; every number, table and figure the prose names exists; the notebooks are
// registered with the generator. The results are made by hand (npm run geometrics), so this is what keeps them in step.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const REPO = join(SITE, '..');
const reg = JSON.parse(readFileSync(join(SITE, 'scripts', 'geometrics_articles.json'), 'utf8'));
const CAP = 3_000_000;
const mdx = (slug) => readFileSync(join(SITE, 'src', 'content', 'geometrics', `${slug}.mdx`), 'utf8');
const data = (slug) => JSON.parse(readFileSync(join(SITE, 'src', 'data', 'geometrics', `${slug}.json`), 'utf8'));
const attr = (tag, name) => (tag.match(new RegExp(`\\b${name}="([^"]*)"`)) ?? [])[1];

test('the registry: nine articles, unique slugs and notebooks, one geometrics version', () => {
  assert.equal(reg.articles.length, 9);
  assert.equal(new Set(reg.articles.map((a) => a.slug)).size, 9);
  assert.equal(new Set(reg.articles.map((a) => a.notebook)).size, 9);
  assert.match(reg.geometrics, /^\d+\.\d+\.\d+$/);
  const mod = readFileSync(join(SITE, 'scripts', 'notebooks_geometrics.py'), 'utf8');
  assert.match(mod, new RegExp(`^GEOMETRICS = "${reg.geometrics.replace(/\./g, '\\.')}"`, 'm'), 'notebooks_geometrics.py pins the same version');
});

for (const a of reg.articles) {
  test(`${a.slug}: prose, results, figures and notebook agree`, () => {
    const body = mdx(a.slug);
    const d = data(a.slug);
    assert.equal(d.slug, a.slug);
    assert.equal(d.notebook, a.notebook);
    assert.equal(d.geometrics, reg.geometrics, 'the results were made with the registry\'s geometrics');
    for (const id of Object.keys(a.figs)) {
      assert.ok(d.figs[id], `figure ${id} was exported`);
      const f = join(SITE, 'public', 'geometrics', a.slug, `${id}.json`);
      assert.ok(existsSync(f), `public/geometrics/${a.slug}/${id}.json exists`);
      assert.ok(statSync(f).size <= CAP, `${id}.json is at most 3 MB`);
    }
    for (const id of Object.keys(a.tables)) assert.ok(d.tables[id], `table ${id} was exported`);
    for (const [k, v] of Object.entries(d.facts)) assert.ok(v !== null && !(typeof v === 'number' && !Number.isFinite(v)), `fact ${k} is a value`);
    for (const m of body.matchAll(/<N\s[^>]*\/>/g)) { const k = attr(m[0], 'k'); assert.ok(k in d.facts, `<N k="${k}"> is a fact`); }
    for (const m of body.matchAll(/<Fig\s[^>]*\/>/g)) { const id = attr(m[0], 'id'); assert.ok(id in a.figs, `<Fig id="${id}"> is a registered figure`); assert.ok(attr(m[0], 'caption'), `<Fig id="${id}"> has a caption`); }
    for (const m of body.matchAll(/<Table\s[^>]*\/>/g)) { const id = attr(m[0], 'id'); assert.ok(id in a.tables, `<Table id="${id}"> is a registered table`); }
    for (const id of Object.keys(a.figs)) assert.match(body, new RegExp(`<Fig id="${id}"`), `figure ${id} is shown`);
    assert.match(body, /^---\ndescription: "/, 'front matter with a description');
    assert.ok(existsSync(join(REPO, 'notebooks', a.notebook)), `notebooks/${a.notebook} exists`);
    const nb = JSON.parse(readFileSync(join(REPO, 'notebooks', a.notebook), 'utf8'));
    assert.ok(nb.cells.every((c) => c.cell_type !== 'code' || (c.outputs.length === 0 && c.execution_count === null)), 'the notebook is saved without outputs');
    assert.ok(JSON.stringify(nb).includes(`geometrics[dynamics]==${reg.geometrics}`), 'the notebook installs the pinned geometrics');
  });
}

test('the article prose has no hand-typed sample sizes for the main samples', () => {
  // The counts most likely to drift if the data change are always facts.
  for (const a of reg.articles) assert.doesNotMatch(mdx(a.slug).replace(/<N\s[^>]*\/>/g, ''), /\b(322|293|340|339|328|329) (units|changes|local)\b|\b(322|293|340), /, `${a.slug}: use <N> for sample sizes`);
});
