// NTL4Bolivia: copy the datasets' Markdown documents into the site, unchanged in substance.
//
// datasets/<id>/*.md, datasets/_shared/README.md, evaluation/{CRITERIA,RECOMMENDATION,scorecard,MONTHLY}.md and the
// root FINDINGS.md are the single source of truth: this script copies each into src/content/techdocs/<group>/<slug>.md
// (git-ignored, never edited by hand), adds frontmatter (title, group, source path, sha256), drops the
// document's own H1 and navigation line (the page renders its own), and rewrites every relative link to a
// site route: a document to its page, a data file to its download, anything else in the repository to
// GitHub. A relative link it cannot resolve FAILS the build, so a new link can never break silently.
// It also writes src/content/techdocs/_links.json, the registry the renderer (rehype-doc-links.mjs) uses to
// link L-codes (QUALITY), D-codes (DECISIONS), C-codes (the evaluation's criteria) and variable names.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = resolve(SITE, '..');
const OUT = resolve(SITE, 'src/content/techdocs');
export const REPO = 'https://github.com/quarcs-lab/ntl4bolivia/blob/main';

// The six datasets, in the registry's order (pipelines/registry.py): the four annual ones from the built meta.json,
// then the two monthly ones (2.1) from monthly.json.
const meta = JSON.parse(readFileSync(resolve(SITE, 'public/app-data/v3/meta.json'), 'utf8'));
const monthly = JSON.parse(readFileSync(resolve(SITE, 'public/app-data/v3/monthly.json'), 'utf8'));
export const DATASETS = [...meta.order, ...monthly.order];

// slug, file, group, order, EN title, ES title
export const DOCS = [
  ['readme', 'README.md', 'core', 1, 'Overview', 'Resumen'],
  ['data-guide', 'DATA_GUIDE.md', 'core', 2, 'Data guide', 'Guía de datos'],
  ['methods', 'METHODS.md', 'core', 3, 'Methods', 'Métodos'],
  ['inequality', 'INEQUALITY.md', 'core', 4, 'Inequality inside the units', 'Desigualdad dentro de las unidades'],
  ['quality', 'QUALITY.md', 'core', 5, 'Quality and limitations', 'Calidad y limitaciones'],
  ['replication', 'REPLICATION.md', 'core', 6, 'Replication', 'Replicación'],
  ['license', 'LICENSE.md', 'core', 7, 'Licence', 'Licencia'],
  ['primer', 'PRIMER.md', 'teaching', 1, 'Primer', 'Introducción'],
  ['exercises', 'EXERCISES.md', 'teaching', 2, 'Exercises', 'Ejercicios'],
  ['audit', 'AUDIT.md', 'audit', 1, 'Audit', 'Auditoría'],
  ['claims', 'CLAIMS.md', 'audit', 2, 'Claims register', 'Registro de afirmaciones'],
  ['decisions', 'DECISIONS.md', 'audit', 3, 'Decision log', 'Registro de decisiones'],
  ['changelog', 'CHANGELOG.md', 'audit', 4, 'Changelog', 'Historial de cambios'],
];
// documents that belong to the project rather than one dataset: group, slug, repository path, EN, ES
export const PROJECT_DOCS = [
  ['shared', 'readme', 'datasets/_shared/README.md', 'The shared files', 'Los archivos compartidos'],
  ['evaluation', 'criteria', 'evaluation/CRITERIA.md', 'Evaluation criteria (frozen)', 'Criterios de evaluación (congelados)'],
  ['evaluation', 'recommendation', 'evaluation/RECOMMENDATION.md', 'Recommendation', 'Recomendación'],
  ['evaluation', 'scorecard', 'evaluation/scorecard.md', 'Scorecard', 'Tabla de resultados'],
  ['evaluation', 'monthly', 'evaluation/MONTHLY.md', 'The monthly seam check (amendment 2)', 'La prueba de la costura mensual (enmienda 2)'],
  ['project', 'findings', 'FINDINGS.md', 'Main findings', 'Hallazgos principales'],
];
const ROUTE_OF = {}; // repository path -> site route
for (const id of DATASETS) for (const [slug, file] of DOCS) ROUTE_OF[`datasets/${id}/${file}`] = `/docs/${id}/${slug}/`;
for (const [g, slug, path] of PROJECT_DOCS) ROUTE_OF[path] = g === 'project' && slug === 'findings' ? '/findings/' : `/docs/${g}/${slug}/`;
const published = new Set(JSON.parse(readFileSync(resolve(SITE, 'public/data/catalog.json'), 'utf8')).files.map((f) => f.path));

/** A relative link in the document at repository path `from`, as a site route (or a GitHub URL). */
function rewrite(href, from) {
  if (/^(https?:|mailto:|#)/.test(href)) return href;
  const [path, hash = ''] = href.split('#');
  const anchor = hash ? `#${hash}` : '';
  const target = posix.normalize(posix.join(posix.dirname(from), path)).replace(/\/$/, '');
  if (ROUTE_OF[target]) return ROUTE_OF[target] + anchor;
  if (target === 'README.md') return '/';
  // a file of a dataset, of _shared or of the evaluation: its download
  let m = target.match(/^datasets\/([a-z-]+|_shared)\/(.+)$/);
  if (m) {
    const dl = `${m[1] === '_shared' ? 'shared' : m[1]}/${m[2]}`;
    if (published.has(dl)) return `/data/${dl}`;
  }
  m = target.match(/^evaluation\/(.+)$/);
  if (m && published.has(`evaluation/${m[1]}`)) return `/data/evaluation/${m[1]}`;
  // anything else that exists in the repository: GitHub
  if (existsSync(resolve(ROOT, target))) return `${REPO}/${target}${anchor}`;
  throw new Error(`${from}: unknown relative link "${href}" (resolved to ${target}); map it in docs_sync.mjs`);
}

// ---- Link registry
const plain = (md) => md.replace(/\*\*|`|\\/g, '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').trim();
const cells = (line) => line.split(/(?<!\\)\|/).slice(1, -1).map((c) => c.trim());
const short = (t) => (t.length > 110 ? `${t.slice(0, 107).replace(/\s+\S*$/, '')}…` : t.replace(/[.:]$/, ''));
function registry(id) {
  const read = (f) => readFileSync(resolve(ROOT, 'datasets', id, f), 'utf8');
  const reg = { ids: {}, vars: {} };
  for (const m of read('QUALITY.md').matchAll(/^\*\*(L\d{2})\. ([^*]+?)\.?\*\*/gm)) reg.ids[m[1]] = { doc: 'quality', title: short(plain(m[2])) };
  for (const line of read('DECISIONS.md').split('\n')) {
    const m = line.match(/^\| *(D\d{2}) *\|/);
    // tables are `| id | decision | by | why |` or `| id | concerns | decision | by | why |`
    if (m && !reg.ids[m[1]]) { const c = cells(line); reg.ids[m[1]] = { doc: 'decisions', title: short(plain(c.length >= 5 ? c[2] : c[1])) }; }
  }
  // the variable dictionary: DATA_GUIDE §7 (its panel and aggregates tables), rows whose second cell names a variable
  const dict = read('DATA_GUIDE.md').split(/^## /m).find((sec) => /^7\. (The statistics|Variable dictionary)/.test(sec)) ?? '';
  for (const line of dict.split('\n')) {
    const c = cells(line);
    const v = c[1]?.match(/^`([a-z][a-z0-9_]*)`$/);
    if (v && !reg.vars[v[1]]) reg.vars[v[1]] = { anchor: `var-${v[1]}`, title: short(plain(c[2] ?? '')) };
  }
  if (Object.keys(reg.ids).length < 20 || Object.keys(reg.vars).length < 12) throw new Error(`docs_sync: the link registry of ${id} looks too small; did a format change?`);
  return reg;
}
function criteria() {
  const out = {};
  for (const line of readFileSync(resolve(ROOT, 'evaluation/CRITERIA.md'), 'utf8').split('\n')) {
    const m = line.match(/^\| *(C\d{1,2}) *\|/);
    if (m) out[m[1]] = { doc: 'criteria', title: short(plain(cells(line)[1])) };
  }
  if (Object.keys(out).length !== 10) throw new Error('docs_sync: CRITERIA.md should define C1-C10');
  return out;
}

// ---- Copy
function copy(group, slug, rel, en, es, extra = {}) {
  const raw = readFileSync(resolve(ROOT, rel), 'utf8');
  const sha = createHash('sha256').update(raw).digest('hex');
  let body = raw
    .replace(/^# .*\n+/, '')                                        // the H1: the page renders its own
    .replace(/^`[a-z-]+` · NTL4Bolivia [^\n]*\n+/, '');            // the documents' navigation line
  body = body.replace(/\]\(([^)\s]+)\)/g, (m, href) => `](${rewrite(href, rel)})`);
  const fm = ['---', `title: ${JSON.stringify(en)}`, `title_es: ${JSON.stringify(es)}`, `dataset: ${group}`, `doc: ${slug}`,
    ...Object.entries(extra).map(([k, v]) => `${k}: ${JSON.stringify(v)}`),
    `source: ${JSON.stringify(rel)}`, `source_url: ${JSON.stringify(`${REPO}/${rel}`)}`, `sha256: ${sha}`, '---', ''].join('\n');
  mkdirSync(resolve(OUT, group), { recursive: true });
  writeFileSync(resolve(OUT, group, `${slug}.md`), fm + body);
}

rmSync(OUT, { recursive: true, force: true });
let n = 0;
const links = { _criteria: criteria() };
for (const id of DATASETS) {
  links[id] = registry(id);
  for (const [slug, file, group, order, en, es] of DOCS) { copy(id, slug, `datasets/${id}/${file}`, en, es, { group, order }); n++; }
}
for (const [g, slug, path, en, es] of PROJECT_DOCS) {
  if (!existsSync(resolve(ROOT, path))) { if (slug === 'findings') continue; throw new Error(`docs_sync: ${path} is missing`); }
  copy(g, slug, path, en, es, { group: 'core', order: 1 }); n++;
}
writeFileSync(resolve(OUT, '_links.json'), JSON.stringify(links));
const left = readdirSync(OUT).length;
console.log(`docs_sync: ${n} documents copied into src/content/techdocs/ (${left - 1} folders); link registry: `
  + `${DATASETS.map((id) => `${Object.keys(links[id].ids).length}+${Object.keys(links[id].vars).length}`).join(', ')} (IDs+variables per dataset), 10 criteria`);
