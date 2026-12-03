// NTL4Bolivia — copy the pipelines' Markdown documentation into the site, unchanged in substance.
//
// The pipeline folders are the single source of truth: this script copies each document into
// src/content/techdocs/<dataset>/<slug>.md (git-ignored, never edited by hand), adds frontmatter
// (title, group, source path, sha256) and rewrites the few relative links so they point at site
// routes. A relative link it does not know FAILS the build, so a new link can never break silently.
// Links to the source papers' full texts go to the site's summary pages: the site does not republish them.
// The two reharmonized packages are copied the same way (RH_DATASETS below): their README, METHODS,
// PREREGISTRATION, REPLICATION, DECISIONS, CHANGELOG and inputs README.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = resolve(SITE, '..');
const OUT = resolve(SITE, 'src/content/techdocs');
const REPO = 'https://github.com/quarcs-lab/ntl4bolivia/blob/main';

const DATASETS = {
  'viirs-like': { pipe: 'ntl-popweighted-bolivia-adm3-viirs-like', data: 'viirs-like-via-bolivia343-boundaries' },
  'dmsp-like': { pipe: 'ntl-popweighted-bolivia-adm3-dmsp-like', data: 'dmsp-like-via-bolivia343-boundaries' },
};
// slug, file, where (pipe | data), group, order, EN title, ES title
export const DOCS = [
  ['data-guide', 'DATA_GUIDE.md', 'data', 'core', 1, 'Data guide', 'Guía de datos'],
  ['methods', 'METHODS.md', 'data', 'core', 2, 'Data and methods', 'Datos y métodos'],
  ['quality', 'QUALITY.md', 'data', 'core', 3, 'Quality and limitations', 'Calidad y limitaciones'],
  ['replication', 'REPLICATION.md', 'data', 'core', 4, 'Replication', 'Replicación'],
  ['pipeline', 'README.md', 'pipe', 'core', 5, 'Pipeline reference (Earth Engine)', 'Referencia del pipeline (Earth Engine)'],
  ['primer', 'PRIMER.md', 'pipe', 'teaching', 1, 'Primer: remote sensing from zero', 'Introducción: teledetección desde cero'],
  ['exercises', 'EXERCISES.md', 'pipe', 'teaching', 2, 'Exercises (lab sheet)', 'Ejercicios (guía de laboratorio)'],
  ['audit', 'AUDIT.md', 'pipe', 'audit', 1, 'Audit', 'Auditoría'],
  ['claims', 'CLAIMS.md', 'data', 'audit', 2, 'Claims register', 'Registro de afirmaciones'],
  ['decisions', 'DECISIONS.md', 'data', 'audit', 3, 'Decision log', 'Registro de decisiones'],
  ['changelog', 'CHANGELOG.md', 'data', 'audit', 4, 'Changelog', 'Historial de cambios'],
];
const SLUG_OF = Object.fromEntries(DOCS.map(([slug, file]) => [file, slug]));

// The reharmonized packages: slug, file (in the package), group, order, EN title, ES title
const RH_DATASETS = {
  'viirs-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-viirs-like' },
  'dmsp-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-dmsp-like' },
};
export const RH_DOCS = [
  ['overview', 'README.md', 'core', 1, 'Overview: what passes and what does not', 'Resumen: qué pasa y qué no'],
  ['methods', 'METHODS.md', 'core', 2, 'Methods', 'Métodos'],
  ['preregistration', 'PREREGISTRATION.md', 'core', 3, 'Pre-registration', 'Prerregistro'],
  ['replication', 'REPLICATION.md', 'core', 4, 'Replication', 'Replicación'],
  ['inputs', 'inputs/README.md', 'core', 5, 'Downloaded inputs', 'Insumos descargados'],
  ['decisions', 'DECISIONS.md', 'audit', 1, 'Decision log', 'Registro de decisiones'],
  ['changelog', 'CHANGELOG.md', 'audit', 2, 'Changelog', 'Historial de cambios'],
];
function rewriteRH(href, ds, from) {
  const [path, hash = ''] = href.split('#');
  if (/^(https?:|mailto:|#)/.test(href) || path === '') return href;
  // the package's figures are published with its downloads
  const fig = path.match(/^outputs\/figures\/([\w.-]+\.png)$/);
  if (fig) return `/data/${ds}/figures/${fig[1]}`;
  const doc = RH_DOCS.find(([, file]) => file === path);
  if (doc) return `/docs/${ds}/${doc[0]}/${hash ? `#${hash}` : ''}`;
  throw new Error(`${from}: unknown relative link "${href}" — map it in docs_sync.mjs`);
}

function rewrite(href, ds, from) {
  const [path, hash = ''] = href.split('#');
  const anchor = hash ? `#${hash}` : '';
  if (/^(https?:|mailto:|#)/.test(href) || path === '') return href;
  const file = path.replace(/^\.\.\//, '').replace(/^(viirs|dmsp)-like-via-bolivia343-boundaries\//, '');
  // the papers' full texts are not republished: link to the site's summary page (which gives the DOI)
  if (file === 'docs/cheng2026_mvnl_essd.md') return '/docs/sources/cheng2026/';
  if (file === 'docs/chiovelli2026.md') return '/docs/sources/chiovelli2026/';
  if (file === 'references.bib') return `/data/${ds}/#references`;
  if (file === 'AGENTS.md') return `${REPO}/${DATASETS[ds].pipe}/AGENTS.md`;
  if (/^ntl-popweighted-bolivia-adm3-(viirs|dmsp)-like\/?$/.test(file)) return `/docs/${file.includes('viirs') ? 'viirs' : 'dmsp'}-like/pipeline/`;
  if (/^ntl-popweighted-(japan|world)-/.test(file)) return null; // sibling pipelines outside this repo: keep the text
  if (SLUG_OF[file]) return `/docs/${ds}/${SLUG_OF[file]}/${anchor}`;
  throw new Error(`${from}: unknown relative link "${href}" — map it in docs_sync.mjs`);
}

// ---- Link registry: which document defines each ID, so the renderer (scripts/rehype-doc-links.mjs)
// can link "L03", "D29", "VAL-01" and variable names wherever the docs mention them.
const plain = (md) => md.replace(/\*\*|`|\\/g, '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').trim();
const cells = (line) => line.split(/(?<!\\)\|/).slice(1, -1).map((c) => c.trim());
function headline(cell) {
  const bold = cell.match(/^\*\*(.+?)\*\*/);
  const t = plain(bold ? bold[1] : cell);
  return t.length > 110 ? `${t.slice(0, 107).replace(/\s+\S*$/, '')}…` : t.replace(/[.:]$/, '');
}
function registry(read) {
  const reg = { ids: {}, vars: {} };
  const rows = (slug, re, title = (c) => headline(c[1] ?? '')) => {
    for (const line of read(slug).split('\n')) {
      const m = line.match(re);
      if (m && !reg.ids[m[1]]) reg.ids[m[1]] = { doc: slug, title: title(cells(line)) };
    }
  };
  rows('quality', /^\| *(L\d{2}) *\|/);
  rows('decisions', /^\| *(D\d{2}) *\|/);
  // claims: id | verdict | statement | …
  rows('claims', /^\| *([A-Z]{2,6}-\d{2}[a-z]?) *\|/, (c) => `${plain(c[1] ?? '')}: ${headline(c[2] ?? '')}`);
  // the variable dictionary: DATA_GUIDE §7, rows whose first cell names one or more variables
  const dict = read('data-guide').split(/^## /m).find((sec) => /^7\. Variable dictionary/.test(sec)) ?? '';
  for (const line of dict.split('\n')) {
    if (!/^\| *`/.test(line)) continue;
    const [first, ...rest] = cells(line);
    const names = [...first.matchAll(/`([a-z][a-z0-9_]*)`/g)].map((m) => m[1]);
    const desc = rest.length >= 3 ? rest[1] : rest[rest.length - 1] ?? '';
    for (const v of names) if (!reg.vars[v]) reg.vars[v] = { anchor: `var-${names[0]}`, title: headline(desc) };
  }
  if (Object.keys(reg.ids).length < 50 || Object.keys(reg.vars).length < 40) throw new Error('docs_sync: the link registry looks too small; did a table format change?');
  return reg;
}

rmSync(OUT, { recursive: true, force: true });
let n = 0;
const links = {};
for (const [ds, cfg] of Object.entries(DATASETS)) {
  mkdirSync(resolve(OUT, ds), { recursive: true });
  const srcOf = (slug) => { const [, file, where] = DOCS.find((d) => d[0] === slug); return where === 'pipe' ? `${cfg.pipe}/${file}` : `${cfg.pipe}/${cfg.data}/${file}`; };
  links[ds] = registry((slug) => readFileSync(resolve(ROOT, srcOf(slug)), 'utf8'));
  for (const [slug, file, where, group, order, en, es] of DOCS) {
    const rel = where === 'pipe' ? `${cfg.pipe}/${file}` : `${cfg.pipe}/${cfg.data}/${file}`;
    const raw = readFileSync(resolve(ROOT, rel), 'utf8');
    const sha = createHash('sha256').update(raw).digest('hex');
    let body = raw.replace(/\]\(([^)\s]+)\)/g, (m, href) => {
      const to = rewrite(href, ds, rel);
      return to === null ? ']()' : `](${to})`;
    });
    body = body.replace(/\[([^\]]+)\]\(\)/g, '$1'); // unlinked sibling-pipeline references keep their text
    // The pipeline READMEs start with a version line; drop the first H1 (the page renders its own).
    const fm = [
      '---',
      `title: ${JSON.stringify(en)}`,
      `title_es: ${JSON.stringify(es)}`,
      `dataset: ${ds}`,
      `doc: ${slug}`,
      `group: ${group}`,
      `order: ${order}`,
      `source: ${JSON.stringify(rel)}`,
      `source_url: ${JSON.stringify(`${REPO}/${rel}`)}`,
      `sha256: ${sha}`,
      '---',
      '',
    ].join('\n');
    writeFileSync(resolve(OUT, ds, `${slug}.md`), fm + body);
    n++;
  }
}
for (const [ds, cfg] of Object.entries(RH_DATASETS)) {
  mkdirSync(resolve(OUT, ds), { recursive: true });
  for (const [slug, file, group, order, en, es] of RH_DOCS) {
    const rel = `${cfg.pkg}/${file}`;
    let raw;
    try { raw = readFileSync(resolve(ROOT, rel), 'utf8'); } catch { continue; } // inputs/README.md: VIIRS-like only
    const sha = createHash('sha256').update(raw).digest('hex');
    // formulas written in plain text: "PW[i](x)" is notation, not a link
    let body = raw.replace(/\]\(x\)/g, ']\\(x)');
    body = body.replace(/\]\(([^)\s]+)\)/g, (m, href) => `](${rewriteRH(href, ds, rel)})`);
    const fm = ['---', `title: ${JSON.stringify(en)}`, `title_es: ${JSON.stringify(es)}`, `dataset: ${ds}`, `doc: ${slug}`, `group: ${group}`,
      `order: ${order}`, `source: ${JSON.stringify(rel)}`, `source_url: ${JSON.stringify(`${REPO}/${rel}`)}`, `sha256: ${sha}`, '---', ''].join('\n');
    writeFileSync(resolve(OUT, ds, `${slug}.md`), fm + body);
    n++;
  }
}
writeFileSync(resolve(OUT, '_links.json'), JSON.stringify(links));
console.log(`docs_sync: ${n} documents copied into src/content/techdocs/; link registry ${Object.entries(links).map(([k, r]) => `${k} ${Object.keys(r.ids).length} IDs + ${Object.keys(r.vars).length} variables`).join(', ')}`);
