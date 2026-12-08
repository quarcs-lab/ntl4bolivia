// The machine-readable layer, built at build time (English only): llms.txt, llms-full.txt, and a Markdown copy of
// every English page (<page>/index.md). Reads the synced documents (src/content/techdocs), the web data
// (public/app-data/v3) and the JSON API (public/api/v2, written by scripts/api.py).
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { getCollection } from 'astro:content';
import { meta, monthlyMeta, evaluation, catalog, dictIndex } from './load';
import { MONTHLY } from '../lib/periods';
import { DATASETS, EVALUATED, isRH, seriesOf, type DatasetId } from '../lib/eras';
import { SOURCES } from '../lib/sources';
import { GEO_ARTICLES } from '../lib/geometricsArticles';
import { articleMarkdown } from './geometrics';
import { installs, PROMPTS, apiExamples } from '../lib/aiContent';
import { geeAppUrl, geeScriptUrl, GEE_FOLDER, DAILY_APP, DAILY_CATALOG } from '../lib/geeApps';
import { doiOf, projectApa } from '../lib/cite';
import { GDO, GDO_ORDER, GDO_PROJECT, GEO4BOLIVIA_BREAKS, GEO4BOLIVIA_CASE, GEO4BOLIVIA_DEVELOPMENT, GEO4BOLIVIA_DOCS, GEO4BOLIVIA_GUIDE, GEO4BOLIVIA_MONTHLY, GEO4BOLIVIA_PIP, gdoArticles, gdoSnippet } from '../lib/gdo';
import type { MonthlyId } from '../lib/periods';

const BASE = import.meta.env.BASE_URL.replace(/\/?$/, '/');
/** The site's absolute base URL, e.g. https://quarcs-lab.github.io/ntl4bolivia/ */
export const SITE = `${(import.meta.env.SITE ?? 'https://quarcs-lab.github.io').replace(/\/$/, '')}${BASE}`;
export const url = (p = '') => SITE + p.replace(/^\//, '');
export const REPO = 'https://github.com/quarcs-lab/ntl4bolivia';
const API = resolve(process.cwd(), 'public/api/v2');
const cache = new Map<string, any>();
export const api = <T = any>(p: string): T => {
  if (!cache.has(p)) {
    const f = resolve(API, p);
    if (!existsSync(f)) throw new Error(`${f} is missing: run "npm run data" first`);
    cache.set(p, JSON.parse(readFileSync(f, 'utf8')));
  }
  return cache.get(p);
};

/** Root-relative links in synced Markdown (/docs/…, /data/…) as absolute URLs. */
export const absolute = (md: string) => md.replace(/\]\(\/(?!\/)/g, `](${SITE}`).replace(/href="\/(?!\/)/g, `href="${SITE}`);

export const RULES = [
  'Name the dataset (its id, e.g. `viirs-like-original`), the statistic (its id, e.g. `ntl_mean`) and the version (every dataset is NTL4Bolivia 2.2) with every number you report.',
  'Only two statistics were judged by the common evaluation: the plain mean (`ntl_mean`) and the population-weighted mean (`ntl_pw`). Say "not evaluated" for any other statistic (the minimum, maximum, percentiles, SD, lit shares, Gini, the inequality statistics, …).',
  'Compute change within one satellite era only: VIIRS-like 1992–2011 and 2012–2024; DMSP-like 1992–2013 and 2014–2024. Never compare levels across the seam (VIIRS-like 2011→2013, DMSP-like 2013→2014) with an original dataset.',
  'If a change across the seam is needed, use the reharmonized dataset of the series (it carries the statistics that scale with light, linked, and the inequality statistics, recomputed on its own images), report the 95 % interval, and say that the common evaluation recommends no series for that use. Counts and lit shares have no reharmonized version, and no link fixes the inequality statistics (the CV, the Gini and the others): compare them within one era.',
  'VIIRS-like 1992 and 2012 cover April–December only: use 1993 and 2013 as endpoints.',
  'Zeros are real darkness (no detected light), not missing values; they are common in DMSP-like and in most percentiles. A log drops them, so say how many units a growth rate uses.',
  'The January 2017 change of the VIIRS input lifts dim units; the original datasets do not correct it.',
  'Light is not income: the mean and the PW mean track census electrification and assets across units within departments (rank correlation about 0.6), much less well over time.',
  'The inequality statistics inside each unit (2.2; each dataset\'s INEQUALITY.md: the Gini, Theil, Atkinson, Hoover and top shares of three views, area, people and light per person, with the NLDI, the clusters of lit land and its settlements) describe how light is spread over the pixels and people, not income. Where many people live in dark pixels, the full people and light-per-person indices mostly measure who has light at all: read them with `pop_share_lit`, or use the `_lit` versions (inequality among the lit). A department\'s or Bolivia\'s value is computed over all its pixels, not averaged over its units; `aggregates.csv` splits each view\'s Theil index and MLD of the lit into the parts within and between units.',
  'Cite the dataset you use and its source series (Cheng et al. 2026 for VIIRS-like, Chiovelli et al. 2026 for DMSP-like); licence CC BY 4.0.',
  'Monthly datasets (2.1: `viirs-like-monthly-original`, `viirs-like-monthly-reharmonized`, 1992-04 to 2024-12): the seam is between 2012-03 and 2012-04; read change within one era, preferably the same month of another year. They are not evaluated against benchmarks (only amendment 2\'s seam check ran on them, and it fails); the reharmonized one reduces the January 2017 step but does not remove it. Drop or report the flagged months (`flag_obs_gap` clouds, `flag_fire` fires, `flag_repeat_months` repeated reconstructed months, `flag_viirs_2012` the low first VIIRS months). The months do not average to the annual datasets: use the annual datasets for yearly levels and growth.',
];

const titles = () => Object.fromEntries(DATASETS.map((d) => [d, meta().datasets[d].title.en])) as Record<DatasetId, string>;
const recLines = () => {
  const R = evaluation().recommendation as Record<string, any>;
  const p = { L: 'Levels (a cross-section in one year)', W: 'Growth within an era', S: 'Growth across the seam' } as const;
  return (['L', 'W', 'S'] as const).map((k) => {
    const cell = (s: string) => (R[`${k}:${s}`]?.choice ? `\`${R[`${k}:${s}`].choice}\`` : 'none recommended');
    return `| ${p[k]} | ${cell('viirs-like')} | ${cell('dmsp-like')} | ${k === 'L' ? cell('overall') : 'not compared'} |`;
  });
};
/** The recommendation: each cell is an evaluated series, dataset/statistic. */
export const recTable = () => ['| purpose | VIIRS-like | DMSP-like | among all eight evaluated series |', '|---|---|---|---|', ...recLines()].join('\n')
  + '\n\nA cell names a dataset and a statistic (`dataset/statistic`): the evaluation judged eight series, the plain mean and the PW mean of each of the four datasets.';
const datasetsTable = () => {
  const t = titles();
  return ['| dataset | what it is | statistics | page | panel (CSV) | API |', '|---|---|---|---|---|---|',
    ...DATASETS.map((d) => `| \`${d}\` | ${t[d]} | ${meta().datasets[d].stats.length} | ${url(`data/${d}/`)} | ${url(`data/${d}/data/panel.csv`)} | ${url(`api/v2/datasets/${d}.json`)} |`)].join('\n');
};
const monthlyTable = () => ['| dataset | what it is | statistics on the menu | page | panel (gzip CSV) | API |', '|---|---|---|---|---|---|',
  ...MONTHLY.map((d) => `| \`${d}\` | ${monthlyMeta().datasets[d].title.en} | ${monthlyMeta().datasets[d].stats.length} | ${url(`data/${d}/`)} | ${url(`data/${d}/data/panel.csv.gz`)} | ${url(`api/v2/datasets/${d}.json`)} |`)].join('\n');
/** The statistics of the dashboard menu, one line each. */
const statsList = () => meta().stat_order.filter((s) => meta().stats[s].menu)
  .map((s) => { const st = meta().stats[s]; return `- \`${s}\` (${st.family === 'pw' ? 'people' : 'area'}${st.evaluated ? ', evaluated' : ''}${st.rh || st.shape ? '' : ', originals only'}): ${st.en.name}`; }).join('\n');

/** The six datasets in GDO-Bolivia and its package, in one line (llms.txt, llms-full.txt, the AI page's copy). */
const gdoLine = () => `The six datasets are also part of GDO-Bolivia, the GeoDevelopment Observatory of Bolivia (${GDO_PROJECT}), on its 343-unit map with every statistic and NTL4Bolivia's own department and country values, and load in Python with its package geo4bolivia (${GEO4BOLIVIA_DOCS}; \`pip install ${GEO4BOLIVIA_PIP}\`, \`geo.load("ntl_viirs")\`) by the GDO's ids: ${GDO_ORDER.map((d) => `\`${GDO[d].id}\` = \`${d}\``).join(', ')}; it warns when a comparison crosses a break of the series (${GEO4BOLIVIA_BREAKS}). Its articles show how to use and analyse them: which dataset and statistic (${GEO4BOLIVIA_GUIDE}), a case study (${GEO4BOLIVIA_CASE}), the lights and development (${GEO4BOLIVIA_DEVELOPMENT}), and the seasons and shocks of the monthly data (${GEO4BOLIVIA_MONTHLY}).`;
/** A dataset page's "Also in GDO-Bolivia" (its Markdown copy), with the geo4bolivia tab's code. */
const gdoMarkdown = (d: DatasetId | MonthlyId) => `## Also in GDO-Bolivia

In the GeoDevelopment Observatory of Bolivia as \`${GDO[d].id}\`: page ${GDO[d].page} · data ${GDO[d].data}. geo4bolivia (${GEO4BOLIVIA_DOCS}) loads it:

\`\`\`python
${gdoSnippet(d)}
\`\`\`

geo4bolivia's articles on it: ${gdoArticles(d).map((a) => `${a.en} (${a.url})`).join(' · ')} · Breaks and monthly data (${GEO4BOLIVIA_BREAKS}).
`;

// ------------------------------------------------------------------------------------------------ llms.txt
export function llmsTxt(): string {
  const docs = ['readme', 'data-guide', 'methods', 'inequality', 'quality'];
  return `# NTL4Bolivia

> Night lights for Bolivia's 343 municipalities and indigenous territories, every year 1992–2024, in four annual datasets: two satellite series (VIIRS-like, Cheng et al. 2026; DMSP-like, Chiovelli et al. 2026), each original or reharmonized; and, since 2.1, every month from April 1992 to December 2024 in two monthly VIIRS-like datasets (original and reharmonized). Each dataset carries many zonal statistics per unit and period (the plain mean, the population-weighted mean, the total, minimum, maximum, percentiles, SD, lit shares, Gini, …; since 2.2 also the inequality of light inside each unit, in three views), and the same statistics for the departments and Bolivia. One common evaluation, on criteria frozen before it ran, judged the plain mean and the PW mean of each annual dataset and says which to use for what. Version ${meta().version}, CC BY 4.0, by Carlos Mendez (Nagoya University).

Rules for AI assistants using this data:

${RULES.map((r) => `- ${r}`).join('\n')}

Which dataset and statistic for what (from the common evaluation):

${recTable()}

## Findings

- [Main findings](${url('findings/index.md')}): the findings on the evaluation, what the light shows within each era, data problems and methods; every number re-derived by independent code
- [Findings as JSON](${url('api/v2/findings.json')}): the same, structured, with each number's source
- [Recommendation](${url('docs/evaluation/recommendation/index.md')}): which dataset and statistic for which purpose, and why
- [Scorecard](${url('docs/evaluation/scorecard/index.md')}): the ten criteria for the eight evaluated series
- [The monthly seam check](${url('docs/evaluation/monthly/index.md')}): amendment 2, the monthly datasets' seam by fifth, and its verdict
- [Evaluation criteria](${url('docs/evaluation/criteria/index.md')}): frozen before the run, with the dated amendment that relabels the 1.0 datasets as 2.0 dataset/statistic pairs

## Datasets

${DATASETS.map((d) => `- [${d}](${url(`docs/${d}/readme/index.md`)}): ${titles()[d]}, ${meta().datasets[d].stats.length} statistics. Panel: ${url(`data/${d}/data/panel.csv`)}; departments and Bolivia: ${url(`data/${d}/data/aggregates.csv`)}; metadata: ${url(`api/v2/datasets/${d}.json`)}`).join('\n')}
${MONTHLY.map((d) => `- [${d}](${url(`docs/${d}/readme/index.md`)}): ${monthlyMeta().datasets[d].title.en}, every month 1992-04 to 2024-12, ${monthlyMeta().datasets[d].stats.length} statistics on the site's menu, flags. Panel: ${url(`data/${d}/data/panel.csv.gz`)} (gzip CSV); departments and Bolivia: ${url(`data/${d}/data/aggregates.csv`)}; metadata: ${url(`api/v2/datasets/${d}.json`)}`).join('\n')}
- [Monthly series page](${url('monthly/index.md')}): the monthly datasets, their seam, flags and seasonality
- [The statistics](${url('api/v2/statistics.json')}): every statistic with its family, unit, definition, columns and which datasets carry it
- [Shared files](${url('docs/shared/readme/index.md')}): units, fifths, benchmarks, boundaries, and the variable dictionary

## Data access

- [JSON API index](${url('api/v2/index.json')}): static JSON, no key; CORS open
- [OpenAPI 3.1](${url('api/v2/openapi.json')})
- [Units](${url('api/v2/units.json')}): the 343 units with geo_id, INE code, name, department and fifth; one unit, every statistic of the four datasets, at ${url('api/v2/units/{geo_id}.json')}
- [Cross-sections](${url('api/v2/datasets/viirs-like-original/years/2024.json')}): ${url('api/v2/datasets/{id}/years/{year}.json')} (343 units × every statistic)
- [Departments and Bolivia](${url('api/v2/datasets/viirs-like-original/aggregates.json')}): ${url('api/v2/datasets/{id}/aggregates.json')}
- [Monthly](${url('api/v2/datasets/viirs-like-monthly-original.json')}): one unit's monthly headline series at ${url('api/v2/datasets/{monthly id}/units/{geo_id}.json')}; departments and Bolivia by month at ${url('api/v2/datasets/{monthly id}/aggregates.json')}
- [Download catalogue](${url('data/catalog.json')}): every file with its SHA-256
- [MCP server](${url('ai/index.md')}): a local Model Context Protocol server (data lookup, findings, read-only SQL, analyses)
- [GDO-Bolivia and geo4bolivia](${GDO_PROJECT}): ${gdoLine()}
- Version 1.0 (eight datasets, one statistic each) is in the GitHub release v1.0; each 1.0 id is a statistic of a 2.0 dataset with every value unchanged (${url('api/v2/datasets.json')}, field \`v1\`)

## Documentation

${DATASETS.slice(0, 2).flatMap((d) => docs.map((doc) => `- [${d} · ${doc}](${url(`docs/${d}/${doc}/index.md`)})`)).join('\n')}
- [All documents](${url('docs/index.md')}): 13 documents for each of the six datasets

## Optional

- [llms-full.txt](${url('llms-full.txt')}): findings, recommendation, scorecard and every dataset's README and caveats in one file
- [AI & LLMs page](${url('ai/index.md')}): example prompts, the MCP server, the API
- [Source papers](${url('docs/sources/cheng2026/index.md')}): summaries of the two source series
- [Data dictionary](${url('dictionary/index.md')}): every column of the six datasets' panel.csv and aggregates.csv, in plain words (English and Spanish), with how it was constructed, its units and codes, and the parts of a column name
- [GEE Apps](${url('gee-apps/index.md')}): Google Earth Engine apps, one per dataset: the light images mapped, and the plain mean or PW mean in rings of 1, 5 and 10 km around a clicked point, computed on the fly (the monthly apps: the 12 months of a year); and a daily app, NASA's Black Marble nights over a chosen window
- [Repository](${REPO}): code, pipelines and the replication kit
`;
}

// ------------------------------------------------------------------------------------------------ llms-full.txt
const section = (md: string, heading: RegExp) => {
  const parts = md.split(/^## /m);
  const s = parts.find((p) => heading.test(p));
  return s ? `## ${s}` : '';
};
export async function llmsFull(): Promise<string> {
  const docs = await getCollection('techdocs');
  const get = (ds: string, doc: string) => docs.find((e) => e.data.dataset === ds && e.data.doc === doc)?.body ?? '';
  const out: string[] = [];
  out.push(`# NTL4Bolivia ${meta().version}: everything an AI assistant needs in one file\n\nSource: ${SITE} · licence CC BY 4.0 · generated from the repository's documents at build time.\n`);
  out.push(`## Rules for AI assistants\n\n${RULES.map((r) => `- ${r}`).join('\n')}\n`);
  out.push(`## The four annual datasets\n\n${datasetsTable()}\n\nWhich dataset and statistic for what:\n\n${recTable()}\n`);
  out.push(`## The two monthly datasets (2.1)\n\n${monthlyTable()}\n\nNot evaluated against benchmarks; the seam is between 2012-03 and 2012-04. The page: ${url('monthly/')}.\n`);
  out.push(`## Also in GDO-Bolivia\n\n${gdoLine()}\n`);
  out.push(`## The statistics of the dashboard menu\n\n${statsList()}\n\nEvery statistic, with its definition: ${url('api/v2/statistics.json')} and each dataset's DATA_GUIDE §7.\n`);
  out.push(`---\n\n# Main findings\n\n${get('project', 'findings').split(/^## The numbers/m)[0]}`);
  out.push(`---\n\n# Recommendation\n\n${get('evaluation', 'recommendation')}`);
  out.push(`---\n\n# Scorecard\n\n${get('evaluation', 'scorecard')}`);
  for (const d of DATASETS) {
    out.push(`---\n\n# Dataset \`${d}\`: README\n\n${get(d, 'readme')}`);
    out.push(`## \`${d}\`: caveats (DATA_GUIDE)\n\n${section(get(d, 'data-guide'), /^\d+\.\s+Caveats/).replace(/^## /, '### ')}`);
  }
  for (const d of MONTHLY) {
    out.push(`---\n\n# Dataset \`${d}\`: README\n\n${get(d, 'readme')}`);
    out.push(`## \`${d}\`: caveats (DATA_GUIDE)\n\n${section(get(d, 'data-guide'), /^\d+\.\s+Caveats/).replace(/^## /, '### ')}`);
  }
  out.push(`---\n\n# Shared files and dictionary\n\n${get('shared', 'readme')}`);
  out.push(`---\n\n# The JSON API\n\n${api('index.json').endpoints.map((e: any) => `- \`${e.path}\` (${e.url}): ${e.description}`).join('\n')}\n`);
  return absolute(out.join('\n\n')).replace(/\n{3,}/g, '\n\n');
}

// ------------------------------------------------------------------------------------------------ Markdown copies
const fmt = (x: number | null | undefined, n = 3) => (x == null ? 'n/a' : Math.abs(x) >= 100 ? x.toFixed(1) : x.toPrecision(n));
const dl = (a: number | null, b: number | null) => (a && b && a > 0 && b > 0 ? (Math.log(b / a) >= 0 ? '+' : '−') + Math.abs(Math.log(b / a)).toFixed(2) : 'n/a');
const ENDS: Record<'viirs-like' | 'dmsp-like', [[number, number], [number, number]]> = { 'viirs-like': [[1993, 2011], [2013, 2024]], 'dmsp-like': [[1992, 2013], [2014, 2024]] };
/** Each unit's rank in 2024 by an evaluated statistic of a dataset (1 = largest), from the API's cross-section. */
const ranks = new Map<string, Map<string, number>>();
const rank2024 = (d: DatasetId, s: string, geo: string) => {
  const k = `${d}|${s}`;
  if (!ranks.has(k)) {
    const y = api(`datasets/${d}/years/2024.json`), f: string[] = y.fields, g = f.indexOf('geo_id'), r = f.indexOf(`rank_${s}`);
    ranks.set(k, new Map(y.rows.map((row: any[]) => [row[g], row[r]])));
  }
  return ranks.get(k)!.get(geo) ?? 'n/a';
};
const statLabel = (s: string) => meta().stats[s]?.en.short ?? s;

function unitMarkdown(geo: string): string {
  const u = api(`units/${geo}.json`);
  const U = u.unit, Y: number[] = u.years;
  const at = (arr: (number | null)[] | undefined, y: number) => (arr ? arr[Y.indexOf(y)] : null);
  const rows = DATASETS.flatMap((d) => EVALUATED.map((s) => {
    const v = u.datasets[d].statistics[s], [[a1, b1], [a2, b2]] = ENDS[seriesOf(d)];
    return `| \`${d}\` | \`${s}\` | ${fmt(at(v, a1))} | ${fmt(at(v, b1))} | ${fmt(at(v, a2))} | ${fmt(at(v, 2024))} | ${dl(at(v, a1), at(v, b1))} | ${dl(at(v, a2), at(v, b2))} | ${rank2024(d, s, geo)} |`;
  }));
  const rh = DATASETS.filter(isRH).flatMap((d) => EVALUATED.map((s) => {
    const e = u.datasets[d], a = ENDS[seriesOf(d)][0][0], fam = meta().stats[s].family;
    const v0 = at(e.statistics[s], a), lo = at(e.interval?.[s]?.lo, a), hi = at(e.interval?.[s]?.hi, a), v1 = at(e.statistics[s], 2024);
    return `| \`${d}\` | \`${s}\` | ${a}→2024 | ${dl(v0, v1)} | ${dl(hi, v1)} to ${dl(lo, v1)} | ${e.link?.[fam]?.identified ? 'measured' : 'prior (not identified)'} |`;
  }));
  // the other statistics of the dashboard menu, in 2024, in the two original datasets
  const orig = DATASETS.filter((d) => !isRH(d));
  const others = meta().stat_order.filter((s) => meta().stats[s].menu && !EVALUATED.includes(s))
    .map((s) => `| \`${s}\` | ${statLabel(s)} | ${orig.map((d) => fmt(at(u.datasets[d].statistics[s], 2024))).join(' | ')} |`);
  const cz = u.census.map((c: any) => `${c.year}: population ${c.population?.toLocaleString('en')}, electrification ${c.electrification_rate != null ? (100 * c.electrification_rate).toFixed(0) + ' %' : 'n/a'}`).join('; ');
  return `# ${U.name} (${U.dept}): night lights 1992–2024

${U.unit_type}, department ${U.dept}; geo_id \`${U.geo_id}\`, INE code ${U.ine_mun_id}; land area ${U.area_km2} km²; common fifth of brightness ${U.fifth} of 5 (1 = darkest).
Page: ${url(`municipality/${U.ine_mun_id}/`)} · JSON (every statistic of the four datasets): ${url(`api/v2/units/${U.geo_id}.json`)}

## The two evaluated statistics in the four datasets

\`ntl_mean\` is the plain mean over land; \`ntl_pw\` the population-weighted mean (VIIRS-like in nW/cm²/sr, DMSP-like in DN). Growth is the log change within one era (a change of +0.69 is a doubling); n/a when the unit is dark at an end. Rank: 1 = brightest of 343 in 2024.

| dataset | statistic | first year, era 1 | last year, era 1 | first year, era 2 | 2024 | growth, era 1 | growth, era 2 | rank 2024 |
|---|---|---|---|---|---|---|---|---|
${rows.join('\n')}

Era endpoints: VIIRS-like 1993–2011 and 2013–2024 (1992 and 2012 are partial years); DMSP-like 1992–2013 and 2014–2024.

## Across the seam (reharmonized datasets only)

The reharmonized datasets put era 1 on the scale of era 2 with a 95 % interval, one link per family (the plain mean's for the area statistics, the PW mean's for the people statistics). The common evaluation recommends no series for change across the seam: report the interval and say so.

| dataset | statistic | span | log change | 95 % interval | link |
|---|---|---|---|---|---|
${rh.join('\n')}

## Other statistics in 2024 (not evaluated)

| statistic | name | ${orig.map((d) => `\`${d}\``).join(' | ')} |
|---|---|${orig.map(() => '---').join('|')}|
${others.join('\n')}

Units, definitions and every year: ${url('api/v2/statistics.json')} and the unit's JSON.

## Census

${cz || 'No census rows.'}

## Caveats

${u.caveats.map((c: string) => `- ${c}`).join('\n')}

Cite the dataset and statistic you use: ${url('cite/')}.
`;
}

function datasetMarkdown(d: DatasetId): string {
  const x = api(`datasets/${d}.json`);
  const main = x.files.main as Record<string, string>;
  return `# ${x.title} (\`${d}\`), NTL4Bolivia ${x.version}

${x.description}

- ${x.statistics.length} statistics; evaluated: ${Object.entries(x.headline_columns).map(([s, c]) => `\`${s}\` (column \`${c}\`)`).join(', ')}; keys \`geo_id\` and \`year\`; ${x.rows.toLocaleString('en')} rows, ${x.units} units, ${x.years[0]}–${x.years[1]}.
- Eras: ${x.eras.map((e: any) => `era ${e.era} ${e.from}–${e.to} (${e.source})`).join('; ')}; seam ${x.seam[0]}→${x.seam[1]}.
- Recommended for: ${x.recommended_for.length ? x.recommended_for.map((r: any) => `${r.purpose}, with \`${r.statistic}\` (among ${r.among})`).join('; ') : 'none of the three purposes (another series is as good or better, or none qualifies)'}.

## Statistics

| statistic | column | family | units | menu | evaluated |
|---|---|---|---|---|---|
${x.statistics.map((st: any) => `| \`${st.id}\` | \`${st.column}\` | ${st.family === 'pw' ? 'people' : 'area'} | ${st.units ?? ''} | ${st.menu ? 'yes' : ''} | ${st.evaluated ? 'yes' : ''} |`).join('\n')}
${x.statistics_elsewhere?.length ? `\nOnly in the original dataset (a link rescales light; it cannot fix counts or shares): ${x.statistics_elsewhere.map((e: any) => `\`${e.id}\``).join(', ')}.\n` : ''}${x.interval ? `\n95 % interval: ${x.interval.rule}\n` : ''}
## Files

${Object.entries(main).map(([k, v]) => `- ${k}: ${v}`).join('\n')}
- every file: ${x.files.catalog}

## Read it

\`\`\`python
import pandas as pd
df = pd.read_csv("${main.panel_csv}", dtype={"geo_id": str, "ine_mun_id": str})
\`\`\`

\`\`\`r
df <- read.csv("${main.panel_csv}", colClasses = c(geo_id = "character", ine_mun_id = "character"))
\`\`\`

${gdoMarkdown(d)}
## Executed notebooks

${Object.entries(x.notebooks).map(([k, v]) => `- ${k}: ${v}`).join('\n')}

## Limitations

${x.limitations.map((l: any) => `- ${l.code}. ${l.title} (${l.url})`).join('\n')}

## Caveats

${x.caveats.map((c: string) => `- ${c}`).join('\n')}

## Documents

${Object.entries(x.documents).map(([k, v]: any) => `- ${k}: ${v.markdown}`).join('\n')}

## Cite

${x.cite}
`;
}

/** A monthly dataset's page as Markdown, from its API metadata. */
function monthlyMarkdown(d: string): string {
  const x = api(`datasets/${d}.json`);
  const main = x.files.main as Record<string, string>;
  return `# ${x.title} (\`${d}\`), NTL4Bolivia ${x.version}

${x.description}

- Every month ${x.periods[0]} to ${x.periods[1]} (${x.n_periods} months); keys \`${x.keys.unit}\` and ${x.keys.time}; ${x.rows.toLocaleString('en')} rows, ${x.units} units. Stata: ${x.keys.stata}.
- Eras: ${x.eras.map((e: any) => `era ${e.era} ${e.from} to ${e.to} (${e.source})`).join('; ')}; seam ${x.seam[0]} | ${x.seam[1]}; the January 2017 VIIRS input step: ${x.step_2017.corrected}; April–December 2012 sit low (\`flag_viirs_2012\`).
- Not evaluated against benchmarks: only amendment 2's seam check ran on it (${x.evaluation.scope}).
- The annual dataset of the same kind: \`${x.annual_dataset}\`. The months do not average to it.

## Statistics

| statistic | column | family | units | on the site's menu |
|---|---|---|---|---|
${x.statistics.map((st: any) => `| \`${st.id}\` | \`${st.column}\` | ${st.family === 'pw' ? 'people' : 'area'} | ${st.units ?? ''} | ${st.menu ? 'yes' : ''} |`).join('\n')}
${x.statistics_elsewhere?.length ? `\nOnly in the original dataset (a link rescales light; it cannot fix counts or shares): ${x.statistics_elsewhere.map((e: any) => `\`${e.id}\``).join(', ')}.\n` : ''}${x.interval ? `\n95 % interval: ${x.interval.rule}\n` : ''}
## Flags

${x.flags.map((f: any) => `- \`${f.name}\`: ${f.label}`).join('\n')}

## Files

${Object.entries(main).map(([k, v]) => `- ${k}: ${v}`).join('\n')}
- every file: ${x.files.catalog}

## Read it

\`\`\`python
import pandas as pd
df = pd.read_csv("${main.panel_csv_gz}", dtype={"geo_id": str, "ine_mun_id": str})
\`\`\`

${gdoMarkdown(d as MonthlyId)}
## Executed notebook

${Object.entries(x.notebooks).map(([k, v]) => `- ${k}: ${v}`).join('\n')}

## Limitations

${x.limitations.map((l: any) => `- ${l.code}. ${l.title} (${l.url})`).join('\n')}

## Caveats

${x.caveats.map((c: string) => `- ${c}`).join('\n')}

## Documents

${Object.entries(x.documents).map(([k, v]: any) => `- ${k}: ${v.markdown}`).join('\n')}

## Cite

${x.cite}
`;
}

type Simple = { title: string; body: string };
/** The dictionary page's Markdown copy: where the machine-readable dictionaries are, and how to read a column name. */
function dictionaryMd(): string {
  const x = dictIndex();
  const n = x.datasets.reduce((a, d) => a + d.n.panel + d.n.aggregates, 0);
  return `Every column of the six datasets' \`data/panel.csv\` (one row per unit and year, or unit and month) and \`data/aggregates.csv\` (the nine departments and Bolivia), ${n} in all: its meaning in plain words (English and Spanish), how it was constructed, its type, Stata format, units and codes, whether the dashboard offers it and the common evaluation judges it, the version that added it, an example value and its typical values in each year. The page has a beginner and an expert view.

Each dataset's own dictionary, one row per column of every file (position, type, format, label, value labels, units, definition):

${x.datasets.map((d) => `- \`${d.id}\` (${d.n.panel} panel columns, ${d.n.aggregates} aggregates columns): ${url(`data/${d.id}/data/variables.csv`)}`).join('\n')}

All six as JSON, with the plain texts in English and Spanish: ${x.datasets.map((d) => url(`app-data/v3/dict/${d.id}.json`)).join(', ')}; which dataset has which column: ${url('app-data/v3/dict/index.json')} (\`matrix\`).

## How to read a column name

A name is short parts joined by underscores, read from left to right: \`ntl_pw_gini_lit\` is night-time light (\`ntl\`), weighted by people (\`pw\`), its Gini coefficient (\`gini\`), among the lit pixels only (\`lit\`). A reharmonized dataset adds \`_rh\` to the statistics it rescales or recomputes, and \`_lo\`/\`_hi\` for the ends of the 95 % interval of its two headline statistics.

${Object.entries(x.parts).map(([p, m]) => `- \`${p}\`: ${m.en}`).join('\n')}`;
}

function simplePages(): Record<string, Simple> {
  const t = titles();
  const apiLine = (p: string) => `Get the same data as JSON: ${url(`api/v2/${p}`)}.`;
  return {
    '': { title: 'NTL4Bolivia: The Subnational Nighttime Lights Atlas of Bolivia', body: `Night lights for Bolivia's 343 municipalities and indigenous territories at three time scales. Yearly: four annual municipal night-light datasets, every year 1992–2024: two satellite series, each original or reharmonized, each with many zonal statistics per unit and year. Monthly: two monthly datasets, every month from April 1992 to December 2024. Daily: every night since 19 January 2012 in a Google Earth Engine app of NASA's Black Marble (${geeAppUrl(DAILY_APP)}): click a place to chart its light night by night in rings of 1, 5 and 10 km and download the series; a viewer, not one of the datasets. One common evaluation judged the plain mean and the PW mean of each annual dataset and says which to use for what. Version ${meta().version}, CC BY 4.0.

${datasetsTable()}

The monthly datasets (${url('monthly/')}):

${monthlyTable()}

${gdoLine()}

## Which dataset and statistic for what

${recTable()}

## Start here

- Main findings: ${url('findings/index.md')}
- For AI tools: ${url('llms.txt')} and ${url('ai/index.md')}
- Data: ${url('data/index.md')}
- Documentation: ${url('docs/index.md')}

## How to cite

${projectApa({ version: meta().version, doi: doiOf(meta().datasets[DATASETS[0]]) })}

Also name the dataset and the statistic you use, and cite the light source it is built from; each dataset's citation: ${url('cite/index.md')}. The DOI covers every version, archived on Zenodo, and always resolves to the latest.

## Rules for AI assistants

${RULES.map((r) => `- ${r}`).join('\n')}` },
    'explore/': { title: 'Explore the map', body: `An interactive map of the 343 units: choose a series (VIIRS-like or DMSP-like), original or reharmonized, a statistic, and a year; click a unit for its profile. The menu holds the most useful statistics, one for each question, among those that vary across units (four of them measure inequality inside the unit); "All statistics" lists every one. The default is \`viirs-like-original\`, \`ntl_mean\`.\n\nThe statistics of the menu:\n\n${statsList()}\n\n${apiLine('datasets/viirs-like-original/years/2024.json')} Replace the dataset id and the year as needed.` },
    'rankings/': { title: 'Rankings', body: `Ranks the 343 units by any statistic of a dataset in one year, or by its change within one era (never across the seam). Departments can be filtered; departments and Bolivia are the same statistic over all their pixels.\n\nIn one year: ${url('api/v2/datasets/{id}/years/{year}.json')} (fields \`rank_ntl_mean\`, \`rank_ntl_pw\`; 1 = largest). ${apiLine('datasets/{id}/aggregates.json')}` },
    'compare-series/': { title: 'Compare the two series', body: 'Puts VIIRS-like and DMSP-like side by side for the same units, years and statistic (one both series carry), as levels and as change within the eras the two series share. Units dark at one end are excluded from a growth rate and counted.\n\n' + apiLine('units/{geo_id}.json') + ' Each unit file holds every statistic of the four datasets.' },
    'validation/': { title: 'Validation', body: `The two evaluated statistics (the plain mean and the PW mean) of each dataset against the census (electrification, population, assets), the SDSN atlas and departmental GDP, plus the seam by fifth of brightness. The executed notebooks: ${url('data/{id}/notebooks/validation_ntl_mean.html')} and ${url('data/{id}/notebooks/validation_ntl_pw.html')}; an overview of every statistic: ${url('data/{id}/notebooks/statistics.html')}.\n\nThe evaluation results: ${url('api/v2/evaluation.json')}.` },
    'anomalies/': { title: 'Anomalies', body: `Unit-years whose light departs from the unit's own path or from its neighbours, flagged by type and corroboration, for the two evaluated statistics of each dataset. The flags: ${url('data/{id}/validation/anomalies.csv')} (column \`statistic\`); the executed notebooks: ${url('data/{id}/notebooks/anomalies_ntl_mean.html')} and ${url('data/{id}/notebooks/anomalies_ntl_pw.html')}.` },
    'methods/': { title: 'Methods', body: `How the four datasets are built: the two source series; aggregation to units (a pixel belongs to the unit containing its centre); the zonal statistics (area statistics over the year's land pixels, dark pixels as 0; people statistics over all pixels weighted by WorldPop 2024; percentiles are observed pixel values); the seam; the reharmonization (two unit-level links with a 95 % interval, one per family; counts and lit shares are not rescaled, and the inequality statistics are recomputed on the reharmonized images); the inequality of light inside each unit (2.2: three views, the NLDI, clusters and settlements, and the within/between parts of the departments and Bolivia); and the common evaluation of the plain mean and the PW mean.\n\nFull methods of each dataset: ${DATASETS.map((d) => url(`docs/${d}/methods/index.md`)).join(', ')}.` },
    'learn/': { title: 'Learn', body: `Guides for students and teachers: from satellite pixel to municipal panel (${url('learn/pixel-to-panel/')}), which dataset and statistic to use (${url('learn/which-dataset/index.md')}), the glossary (${url('learn/glossary/')}), the primer and the exercises of each dataset (${url('docs/viirs-like-original/primer/index.md')}, ${url('docs/viirs-like-original/exercises/index.md')}), and the main findings (${url('findings/index.md')}).\n\nSpatial analysis with geometrics (English; each article has a Google Colab notebook that replicates it):\n\n${GEO_ARTICLES.map((g) => `- ${g.title}: ${url(`learn/geometrics/${g.slug}/index.md`)}`).join('\n')}` },
    'learn/which-dataset/': { title: 'Which dataset and statistic should I use?', body: `The common evaluation scored eight series, the plain mean and the PW mean of each of the four datasets, on ten criteria frozen before it ran.\n\n${recTable()}\n\n- Levels: every evaluated series ranks units much like the census; \`viirs-like-original/ntl_mean\` has the fewest zeros.\n- Growth within an era: the original plain mean of the series.\n- Growth across the seam: no series is recommended; if needed, use a reharmonized dataset and report its 95 % interval.\n- Another statistic (maximum, percentiles, SD, lit shares, Gini, …): available in every original dataset, described in DATA_GUIDE §7, not evaluated.\n\nDetails: ${url('docs/evaluation/recommendation/index.md')}.` },
    'learn/pixel-to-panel/': { title: 'From satellite pixel to municipal panel', body: `A step-by-step story of how one municipality's value is made: the annual composite, the pixels whose centre falls in the unit, the water and salt-flat mask, the plain mean, the population weight, and the seam between satellite eras. The same steps in full: ${url('docs/viirs-like-original/primer/index.md')}.` },
    'learn/glossary/': { title: 'Glossary', body: `The words of the project, from the PRIMER of each series: ${url('docs/viirs-like-original/primer/index.md')} and ${url('docs/dmsp-like-original/primer/index.md')} (section "The words, in one table").` },
    'evaluation/': { title: 'The common evaluation', body: `${recTable()}\n\nThe criteria (frozen before the run, with the dated amendment that relabels them for 2.0): ${url('docs/evaluation/criteria/index.md')}. The scorecard: ${url('docs/evaluation/scorecard/index.md')}. The decision trail and every series' results: ${url('api/v2/evaluation.json')}.` },
    'docs/': { title: 'Documentation', body: `Twelve documents for each of the six datasets (README, DATA_GUIDE, METHODS, QUALITY, CLAIMS, DECISIONS, CHANGELOG, REPLICATION, PRIMER, EXERCISES, AUDIT, LICENSE), the shared files, and the evaluation.\n\n${DATASETS.map((d) => `- \`${d}\` (${t[d]}): ${url(`docs/${d}/readme/index.md`)}`).join('\n')}\n${MONTHLY.map((d) => `- \`${d}\` (${monthlyMeta().datasets[d].title.en}): ${url(`docs/${d}/readme/index.md`)}`).join('\n')}\n- Shared files: ${url('docs/shared/readme/index.md')}\n- Evaluation: ${url('docs/evaluation/criteria/index.md')}, ${url('docs/evaluation/recommendation/index.md')}, ${url('docs/evaluation/scorecard/index.md')}, ${url('docs/evaluation/monthly/index.md')}\n- Source papers: ${SOURCES.map((s) => url(`docs/sources/${s.slug}/`)).join(', ')}` },
    'data/': { title: 'Data', body: `Every file of the six datasets, the shared files and the evaluation, with SHA-256 checksums: ${url('data/catalog.json')}.\n\n${datasetsTable()}\n\n${monthlyTable()}\n\nThe monthly panels are served compressed (panel.csv.gz, panel.dta.zip); each decompresses to the file its SHA256SUMS lists. Shared files: ${url('data/shared/')}. Replication: ${url('data/replication/')}.` },
    'monthly/': { title: 'Monthly series', body: `Every month from April 1992 to December 2024 for the 343 units, from Cheng et al.'s monthly VIIRS-like series, in two datasets: \`viirs-like-monthly-original\` (the source's values) and \`viirs-like-monthly-reharmonized\` (era 1 linked to era 2 unit by unit, links re-fitted on the monthly images, 95 % interval in era 1). The page maps any month, draws the selection's monthly series (a municipality, a department or Bolivia) with the annual dataset's value of each year, its flagged months, its typical month in each era (full years 1993–2011 and 2013–2024) and every month as a year × month grid.\n\nRules: the seam is between 2012-03 and 2012-04 (read change within one era, preferably the same month of another year); the January 2017 VIIRS input step is reduced, not removed, in the reharmonized dataset; April–December 2012 sit low (\`flag_viirs_2012\`); clouds read as darkness (\`flag_obs_gap\`), fires are not screened (\`flag_fire\`), some reconstructed months repeat another month of their year exactly (\`flag_repeat_months\`). The months do not average to the annual datasets. Not evaluated against benchmarks.\n\n${monthlyTable()}\n\nOne unit: ${url('api/v2/datasets/{monthly id}/units/{geo_id}.json')}. Departments and Bolivia: ${url('api/v2/datasets/{monthly id}/aggregates.json')}. The executed notebooks: ${MONTHLY.map((d) => url(`data/${d}/notebooks/monthly.html`)).join(', ')}.` },
    'data/shared/': { title: 'Shared files', body: `Units and fifths, the variable dictionary, census and atlas benchmarks, departmental GDP, boundaries, masks and weights: ${url('docs/shared/readme/index.md')}. Files: ${catalog().files.filter((f) => f.ds === 'shared').slice(0, 12).map((f) => url(`data/${f.path}`)).join(', ')}, and more in ${url('data/catalog.json')}.` },
    'data/replication/': { title: 'Replication', body: `How to rebuild the four datasets from the repository: ${REPO} (\`pipelines/run_all.sh --downstream\`), and each dataset's REPLICATION document, e.g. ${url('docs/viirs-like-original/replication/index.md')}.` },
    'cite/': { title: 'How to cite', body: `Name the dataset, the statistic and the version, cite the dataset you use and its source series. Licence CC BY 4.0.\n\n${DATASETS.map((d) => `- \`${d}\`: ${meta().datasets[d].cite}`).join('\n')}\n${MONTHLY.map((d) => `- \`${d}\`: ${monthlyMeta().datasets[d].cite}`).join('\n')}\n\nSource series: ${Object.values(meta().series).map((s: any) => `${s.label}: ${s.source}, doi:${s.doi}`).join('; ')}.` },
    'dictionary/': { title: 'Data dictionary', body: dictionaryMd() },
    'gee-apps/': { title: 'GEE Apps', body: `Four Google Earth Engine apps, one per dataset. Each maps the dataset's light images over the 343 units (one year, 2024 when an app opens, or the maximum over 1992–2024); a click draws rings of 1, 5 and 10 km around the point, and Earth Engine computes, for every year 1992–2024, the dataset's plain mean (land pixels; water and salt flats left out) or PW mean (weighted by WorldPop 2024 people) in each ring, from the dataset's own images, masks, weights, grid and reducers. A reharmonized dataset has two images per year: the mean-link image (area statistics) and the PW-link image (people statistics). Run over a municipality instead of a ring, the apps give the panel's value (checked for eight units, every year, in all four datasets: gee-apps/check/). Only the part of a ring inside Bolivia counts. Read change within one era in an original dataset.\n\n${DATASETS.map((d) => `- \`${d}\`: app ${geeAppUrl(d)} · script ${geeScriptUrl(d)}`).join('\n')}\n\nThe two monthly apps (2.1) map any month and, on a click, give the 12 months of the chosen year in the same rings (checked against the panels for eight units and nine months):\n\n${MONTHLY.map((d) => `- \`${d}\`: app ${geeAppUrl(d)} · script ${geeScriptUrl(d)}`).join('\n')}\n\nThe daily app maps NASA's Black Marble daily night lights (VNP46A2, Collection 2, ${DAILY_CATALOG}: one image per night since 19 January 2012, 15″ pixels) and, on a click, charts night by night the mean light in the same rings over a window of 1 to 24 months; the app opens on the gap-filled nights (a pixel without a good retrieval repeats its latest good night); as an option, good-quality nights only, where a ring's night is shown when at least half of its pixels have a good-quality retrieval. The map shows the median of one month of the window, or one night. A viewer, not a dataset: Black Marble's values do not match the VIIRS-like datasets.\n\n- \`${DAILY_APP}\`: app ${geeAppUrl(DAILY_APP)} · script ${geeScriptUrl(DAILY_APP)}\n\nThe scripts, the check and how to publish: ${GEE_FOLDER}` },
    'about/': { title: 'About', body: `NTL4Bolivia ${meta().version} is a research project by Carlos Mendez (Nagoya University), QuaRCS lab. Code and data: ${REPO}. The site is static; its data and documents are generated from the repository. The six datasets are also part of GDO-Bolivia, the GeoDevelopment Observatory of Bolivia (${GDO_PROJECT}), and load in Python with its package geo4bolivia (${GEO4BOLIVIA_DOCS}).` },
  };
}

function aiMarkdown(): string {
  const f = resolve(process.cwd(), 'public/mcp/tools.json');
  const T = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : { groups: [], resources: [], prompts: [] };
  const F = api('findings.json'), ex = apiExamples(SITE);
  return `# NTL4Bolivia for AI tools

Everything on this site can be read by an AI assistant: give a chat assistant one file, connect an agent to the local MCP server, or call the JSON API. Page: ${url('ai/')}

${gdoLine()}

## 1. What the project found

${F.topics.map((t: any) => `### ${t.title}\n\n${F.findings.filter((x: any) => x.topic === t.id).map((x: any) => `- **${x.id}. ${x.title}** ${x.statement}`).join('\n')}`).join('\n\n')}

Which dataset and statistic for what:

${recTable()}

## 2. Use it with a chat AI

- ${url('llms.txt')}: a short map, the rules, links to everything
- ${url('llms-full.txt')}: everything in one file
- Every English page has a Markdown copy at <page>/index.md

Rules:

${RULES.map((r) => `- ${r}`).join('\n')}

## 3. The MCP server

A local Model Context Protocol server (read-only tools over the four datasets and their statistics, the findings and the documents). It downloads about 55 MB from this site on first use, checks each file's SHA-256 and caches it in ~/.cache/ntl4bolivia/. Needs uv. A 1.0 server still installed reports that the site now serves 2.0 and how to upgrade.

${installs(SITE).map((x) => `### ${x.client}${x.where ? ` (${x.where})` : ''}\n\n\`\`\`${x.lang}\n${x.code}\n\`\`\``).join('\n\n')}

ChatGPT and other chat apps cannot start a local server: use llms.txt and the API there.

### Tools

${T.groups.map((g: any) => `**${g.group}**\n\n${g.tools.map((t: any) => `- \`${t.name}(${Object.keys(t.parameters).map((k: string) => (t.required.includes(k) ? k : `${k}?`)).join(', ')})\`: ${t.description}`).join('\n')}`).join('\n\n')}

Resources: ${T.resources.map((r: any) => r.uri).join(', ')}. Prompts: ${T.prompts.map((x: any) => x.name).join(', ')}.

Seam policy: a span across a seam is never computed on an original dataset. For a statistic that scales with light the server switches to the reharmonized dataset of the same series and returns the change with its 95 % interval and the caveat that the evaluation recommends no series for that use; a count, a lit share or an inequality statistic (the CV, the Gini, …) is refused across the seam, with the change within each era offered instead.

## 4. The JSON API

Base ${url('api/v2/')}; OpenAPI ${url('api/v2/openapi.json')}; CORS open; no key.

${api('index.json').endpoints.map((e: any) => `- \`${e.path}\`: ${e.description}`).join('\n')}

\`\`\`python
${ex.python}
\`\`\`

\`\`\`r
${ex.r}
\`\`\`

## 5. Example prompts

${PROMPTS.map((a) => `### ${a.audience}\n\n${a.lead}\n\n${a.prompts.map((x) => `- **${x.title}**${x.needs === 'mcp' ? ' (needs the MCP server)' : ''}: ${x.text}`).join('\n')}`).join('\n\n')}

## 6. Citation and licence

CC BY 4.0. Name the dataset, the statistic and the version; cite the dataset you use and its source series: ${url('cite/')}.
`;
}

/** Every English page's Markdown copy: route (as in the URL, without the base; '' is the home page) -> Markdown. */
export async function markdownPages(): Promise<Record<string, string>> {
  const out: Record<string, string> = {};
  for (const [r, p] of Object.entries(simplePages())) out[r] = `# ${p.title}\n\n${p.body}\n\nSource: ${url(r)} · NTL4Bolivia ${meta().version} · CC BY 4.0\n`;
  for (const d of DATASETS) out[`data/${d}/`] = datasetMarkdown(d);
  for (const d of MONTHLY) out[`data/${d}/`] = monthlyMarkdown(d);
  out['ai/'] = aiMarkdown();
  for (const u of api('units.json').units) out[`municipality/${u.ine_mun_id}/`] = unitMarkdown(u.geo_id);
  for (const e of await getCollection('techdocs')) {
    const route = e.data.dataset === 'project' ? `${e.data.doc}/` : `docs/${e.data.dataset}/${e.data.doc}/`;
    out[route] = absolute(`# ${e.data.title}${e.data.dataset !== 'project' ? ` (${e.data.dataset})` : ''}\n\nSource: ${e.data.source_url} · page ${url(route)}\n\n${e.body ?? ''}`);
  }
  for (const e of await getCollection('geometrics')) out[`learn/geometrics/${e.id}/`] = articleMarkdown(e.id, e.body ?? '', url);
  for (const s of SOURCES) out[`docs/sources/${s.slug}/`] = `# ${s.short}: ${s.title}\n\n${s.authors}. ${s.venue}. doi:${s.doi} (https://doi.org/${s.doi}).\n\nSummary page: ${url(`docs/sources/${s.slug}/`)}.\n`;
  return out;
}
