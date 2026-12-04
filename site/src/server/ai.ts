// The machine-readable layer, built at build time (English only): llms.txt, llms-full.txt, and a Markdown copy of
// every English page (<page>/index.md). Reads the synced documents (src/content/techdocs), the web data
// (public/app-data/v2) and the JSON API (public/api/v1, written by scripts/api.py).
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { getCollection } from 'astro:content';
import { meta, evaluation, catalog } from './load';
import { DATASETS, type DatasetId } from '../lib/eras';
import { SOURCES } from '../lib/sources';
import { installs, PROMPTS, apiExamples } from '../lib/aiContent';

const BASE = import.meta.env.BASE_URL.replace(/\/?$/, '/');
/** The site's absolute base URL, e.g. https://quarcs-lab.github.io/ntl4bolivia/ */
export const SITE = `${(import.meta.env.SITE ?? 'https://quarcs-lab.github.io').replace(/\/$/, '')}${BASE}`;
export const url = (p = '') => SITE + p.replace(/^\//, '');
export const REPO = 'https://github.com/quarcs-lab/ntl4bolivia';
const API = resolve(process.cwd(), 'public/api/v1');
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
  'Name the dataset (its id, e.g. `viirs-like-original-mean`) and the version (NTL4Bolivia 1.0) with every number you report.',
  'Compute change within one satellite era only: VIIRS-like 1992–2011 and 2012–2024; DMSP-like 1992–2013 and 2014–2024. Never compare levels across the seam (VIIRS-like 2011→2013, DMSP-like 2013→2014) with an original dataset.',
  'If a change across the seam is needed, use a reharmonized dataset, report its 95 % interval, and say that the common evaluation does not validate that use in version 1.0.',
  'VIIRS-like 1992 and 2012 cover April–December only: use 1993 and 2013 as endpoints.',
  'Zeros are real darkness (no detected light), not missing values; they are common in DMSP-like. A log drops them, so say how many units a growth rate uses.',
  'The January 2017 change of the VIIRS input lifts dim units; the original datasets do not correct it.',
  'Light is not income: the datasets track census electrification and assets across units within departments (rank correlation about 0.6), much less well over time.',
  'Cite the dataset you use and its source series (Cheng et al. 2026 for VIIRS-like, Chiovelli et al. 2026 for DMSP-like); licence CC BY 4.0.',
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
export const recTable = () => ['| purpose | VIIRS-like | DMSP-like | among all eight |', '|---|---|---|---|', ...recLines()].join('\n');
const datasetsTable = () => {
  const t = titles();
  return ['| dataset | what it is | page | panel (CSV) | API |', '|---|---|---|---|---|',
    ...DATASETS.map((d) => `| \`${d}\` | ${t[d]} | ${url(`data/${d}/`)} | ${url(`data/${d}/data/panel.csv`)} | ${url(`api/v1/datasets/${d}.json`)} |`)].join('\n');
};

// ------------------------------------------------------------------------------------------------ llms.txt
export function llmsTxt(): string {
  const docs = ['readme', 'data-guide', 'methods', 'quality'];
  return `# NTL4Bolivia

> Night lights for Bolivia's 343 municipalities and indigenous territories, every year 1992–2024, in eight datasets: two satellite series (VIIRS-like, Cheng et al. 2026; DMSP-like, Chiovelli et al. 2026), each original or reharmonized, each as a plain mean over land or a population-weighted mean. One common evaluation, on criteria frozen before it ran, says which dataset to use for what. Version ${meta().version}, CC BY 4.0, by Carlos Mendez (Nagoya University).

Rules for AI assistants using this data:

${RULES.map((r) => `- ${r}`).join('\n')}

Which dataset for what (from the common evaluation):

${recTable()}

## Findings

- [Main findings](${url('findings/index.md')}): 22 findings on the evaluation, what the light shows within each era, data problems and methods; every number re-derived by independent code
- [Findings as JSON](${url('api/v1/findings.json')}): the same, structured, with each number's source
- [Recommendation](${url('docs/evaluation/recommendation/index.md')}): which dataset for which purpose, and why
- [Scorecard](${url('docs/evaluation/scorecard/index.md')}): the ten criteria for the eight datasets
- [Evaluation criteria](${url('docs/evaluation/criteria/index.md')}): frozen before the run

## Datasets

${DATASETS.map((d) => `- [${d}](${url(`docs/${d}/readme/index.md`)}): ${titles()[d]}. Panel: ${url(`data/${d}/data/panel.csv`)}; metadata: ${url(`api/v1/datasets/${d}.json`)}`).join('\n')}
- [Shared files](${url('docs/shared/readme/index.md')}): units, fifths, benchmarks, boundaries, and the variable dictionary

## Data access

- [JSON API index](${url('api/v1/index.json')}): static JSON, no key; CORS open
- [OpenAPI 3.1](${url('api/v1/openapi.json')})
- [Units](${url('api/v1/units.json')}): the 343 units with geo_id, INE code, name, department and fifth; one unit across the eight datasets at ${url('api/v1/units/{geo_id}.json')}
- [Cross-sections](${url('api/v1/datasets/viirs-like-original-mean/years/2024.json')}): ${url('api/v1/datasets/{id}/years/{year}.json')}
- [Download catalogue](${url('data/catalog.json')}): every file with its SHA-256
- [MCP server](${url('ai/index.md')}): a local Model Context Protocol server (data lookup, findings, read-only SQL, analyses)

## Documentation

${DATASETS.slice(0, 2).flatMap((d) => docs.map((doc) => `- [${d} · ${doc}](${url(`docs/${d}/${doc}/index.md`)})`)).join('\n')}
- [All documents](${url('docs/index.md')}): 12 documents for each of the eight datasets

## Optional

- [llms-full.txt](${url('llms-full.txt')}): findings, recommendation, scorecard and every dataset's README and caveats in one file
- [AI & LLMs page](${url('ai/index.md')}): example prompts, the MCP server, the API
- [Source papers](${url('docs/sources/cheng2026/index.md')}): summaries of the two source series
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
  out.push(`## The eight datasets\n\n${datasetsTable()}\n\nWhich dataset for what:\n\n${recTable()}\n`);
  out.push(`---\n\n# Main findings\n\n${get('project', 'findings').split(/^## The numbers/m)[0]}`);
  out.push(`---\n\n# Recommendation\n\n${get('evaluation', 'recommendation')}`);
  out.push(`---\n\n# Scorecard\n\n${get('evaluation', 'scorecard')}`);
  for (const d of DATASETS) {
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

function unitMarkdown(geo: string): string {
  const u = api(`units/${geo}.json`);
  const U = u.unit, Y: number[] = u.years;
  const at = (arr: (number | null)[], y: number) => arr[Y.indexOf(y)];
  const rank = (d: string) => api(`datasets/${d}/years/2024.json`).rows.find((r: any) => r.geo_id === geo)?.rank ?? 'n/a';
  const rows = DATASETS.map((d) => {
    const e = u.datasets[d], s = d.startsWith('viirs') ? 'viirs-like' : 'dmsp-like';
    const [[a1, b1], [a2, b2]] = ENDS[s];
    return `| \`${d}\` | ${fmt(at(e.value, a1))} | ${fmt(at(e.value, b1))} | ${fmt(at(e.value, a2))} | ${fmt(at(e.value, 2024))} | ${dl(at(e.value, a1), at(e.value, b1))} | ${dl(at(e.value, a2), at(e.value, b2))} | ${rank(d)} |`;
  });
  const rh = DATASETS.filter((d) => d.includes('reharmonized')).map((d) => {
    const e = u.datasets[d], s = d.startsWith('viirs') ? 'viirs-like' : 'dmsp-like', a = ENDS[s][0][0];
    const v0 = at(e.value, a), lo = at(e.lo, a), hi = at(e.hi, a), v1 = at(e.value, 2024);
    return `| \`${d}\` | ${a}→2024 | ${dl(v0, v1)} | ${dl(hi, v1)} to ${dl(lo, v1)} | ${e.link.identified ? 'measured' : 'prior (not identified)'} |`;
  });
  const cz = u.census.map((c: any) => `${c.year}: population ${c.population?.toLocaleString('en')}, electrification ${c.electrification_rate != null ? (100 * c.electrification_rate).toFixed(0) + ' %' : 'n/a'}`).join('; ');
  return `# ${U.name} (${U.dept}): night lights 1992–2024

${U.unit_type}, department ${U.dept}; geo_id \`${U.geo_id}\`, INE code ${U.ine_mun_id}; land area ${U.area_km2} km²; common fifth of brightness ${U.fifth} of 5 (1 = darkest).
Page: ${url(`municipality/${U.ine_mun_id}/`)} · JSON: ${url(`api/v1/units/${U.geo_id}.json`)}

## The light in the eight datasets

Values are the dataset's measure (VIIRS-like in nW/cm²/sr, DMSP-like in DN). Growth is the log change within one era (a change of +0.69 is a doubling); n/a when the unit is dark at an end. Rank: 1 = brightest of 343 in 2024.

| dataset | first year, era 1 | last year, era 1 | first year, era 2 | 2024 | growth, era 1 | growth, era 2 | rank 2024 |
|---|---|---|---|---|---|---|---|
${rows.join('\n')}

Era endpoints: VIIRS-like 1993–2011 and 2013–2024 (1992 and 2012 are partial years); DMSP-like 1992–2013 and 2014–2024.

## Across the seam (reharmonized datasets only)

The reharmonized datasets put era 1 on the scale of era 2 with a 95 % interval. The common evaluation does not validate change across the seam in version 1.0: report the interval and say so.

| dataset | span | log change | 95 % interval | link |
|---|---|---|---|---|
${rh.join('\n')}

## Census

${cz || 'No census rows.'}

## Caveats

${u.caveats.map((c: string) => `- ${c}`).join('\n')}

Cite the dataset you use: ${url('cite/')}.
`;
}

function datasetMarkdown(d: DatasetId): string {
  const x = api(`datasets/${d}.json`);
  return `# ${x.title} (\`${d}\`), NTL4Bolivia ${x.version}

${x.description}

- Measure: \`${x.measure}\` (${x.unit}); keys \`geo_id\` and \`year\`; ${x.rows.toLocaleString('en')} rows, ${x.units} units, ${x.years[0]}–${x.years[1]}.
- Eras: ${x.eras.map((e: any) => `era ${e.era} ${e.from}–${e.to} (${e.source})`).join('; ')}; seam ${x.seam[0]}→${x.seam[1]}.
- Recommended for: ${x.recommended_for.length ? x.recommended_for.map((r: any) => `${r.purpose} (among ${r.among})`).join('; ') : 'none of the three purposes (another dataset is as good or better, or none qualifies)'}.

## Files

${Object.entries(x.files).map(([k, v]) => `- ${k}: ${v}`).join('\n')}

## Read it

\`\`\`python
import pandas as pd
df = pd.read_csv("${x.files['data/panel.csv']}", dtype={"geo_id": str, "ine_mun_id": str})
\`\`\`

\`\`\`r
df <- read.csv("${x.files['data/panel.csv']}", colClasses = c(geo_id = "character", ine_mun_id = "character"))
\`\`\`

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
function simplePages(): Record<string, Simple> {
  const t = titles();
  const apiLine = (p: string) => `Get the same data as JSON: ${url(`api/v1/${p}`)}.`;
  return {
    '': { title: 'NTL4Bolivia: night lights for Bolivia’s 343 municipalities, 1992–2024', body: `Eight municipal night-light datasets for Bolivia, every year 1992–2024, with one common evaluation that says which to use for what. Version ${meta().version}, CC BY 4.0.

${datasetsTable()}

## Which dataset for what

${recTable()}

## Start here

- Main findings: ${url('findings/index.md')}
- For AI tools: ${url('llms.txt')} and ${url('ai/index.md')}
- Data: ${url('data/index.md')}
- Documentation: ${url('docs/index.md')}

## Rules for AI assistants

${RULES.map((r) => `- ${r}`).join('\n')}` },
    'explore/': { title: 'Explore the map', body: `An interactive map of the 343 units: choose one of the eight datasets (series, original or reharmonized, plain or population-weighted mean), a year, and a variable; click a unit for its profile. The default dataset is \`viirs-like-original-mean\`.\n\n${apiLine('datasets/viirs-like-original-mean/years/2024.json')} Replace the dataset id and the year as needed.` },
    'rankings/': { title: 'Rankings', body: `Ranks the 343 units by any dataset's measure in one year, or by growth within one era (never across the seam). Departments can be filtered.\n\nRanks in one year: ${url('api/v1/datasets/{id}/years/{year}.json')} (field \`rank\`; 1 = largest). ${apiLine('datasets.json')}` },
    'compare-series/': { title: 'Compare the two series', body: 'Puts VIIRS-like and DMSP-like side by side for the same units and years, as levels and as growth within the eras the two series share. Units dark at one end are excluded from a growth rate and counted.\n\n' + apiLine('units/{geo_id}.json') + ' Each unit file holds all eight datasets.' },
    'validation/': { title: 'Validation', body: `Each dataset against the census (electrification, population, assets), the SDSN atlas and departmental GDP, plus the seam by fifth of brightness, for any of the eight datasets. The executed validation notebook of each dataset is at ${url('data/{id}/notebooks/validation.html')}.\n\nThe evaluation results per dataset: ${url('api/v1/evaluation.json')}.` },
    'anomalies/': { title: 'Anomalies', body: `Unit-years whose light departs from the unit's own path or from its neighbours, flagged by type and corroboration, for any of the eight datasets. The flags of each dataset: ${url('data/{id}/validation/anomalies.csv')}; the executed notebook: ${url('data/{id}/notebooks/anomalies.html')}.` },
    'methods/': { title: 'Methods', body: `How the eight datasets are built: the two source series, aggregation to units (a pixel belongs to the unit containing its centre; land only for the plain mean; WorldPop 2024 weights for the population-weighted mean), the seam, the reharmonization (a unit-level link with a 95 % interval) and the common evaluation.\n\nFull methods of each dataset: ${DATASETS.slice(0, 4).map((d) => url(`docs/${d}/methods/index.md`)).join(', ')}, and the same for the other four.` },
    'learn/': { title: 'Learn', body: `Guides for students and teachers: from satellite pixel to municipal panel (${url('learn/pixel-to-panel/')}), which dataset to use (${url('learn/which-dataset/index.md')}), the glossary (${url('learn/glossary/')}), the primer and the exercises of each dataset (${url('docs/viirs-like-original-pw/primer/index.md')}, ${url('docs/viirs-like-original-pw/exercises/index.md')}), and the main findings (${url('findings/index.md')}).` },
    'learn/which-dataset/': { title: 'Which dataset should I use?', body: `The common evaluation scored all eight datasets on ten criteria frozen before it ran.\n\n${recTable()}\n\n- Levels: any of the eight ranks units much like the census; \`viirs-like-original-mean\` has the fewest zeros.\n- Growth within an era: the original plain mean of the series.\n- Growth across the seam: none is validated in version 1.0; if needed, use a reharmonized dataset and report its 95 % interval.\n\nDetails: ${url('docs/evaluation/recommendation/index.md')}.` },
    'learn/pixel-to-panel/': { title: 'From satellite pixel to municipal panel', body: `A step-by-step story of how one municipality's value is made: the annual composite, the pixels whose centre falls in the unit, the water and salt-flat mask, the plain mean, the population weight, and the seam between satellite eras. The same steps in full: ${url('docs/viirs-like-original-pw/primer/index.md')}.` },
    'learn/glossary/': { title: 'Glossary', body: `The words of the project, from the PRIMER of each series: ${url('docs/viirs-like-original-pw/primer/index.md')} and ${url('docs/dmsp-like-original-pw/primer/index.md')} (section "The words, in one table").` },
    'evaluation/': { title: 'The common evaluation', body: `${recTable()}\n\nThe criteria (frozen before the run): ${url('docs/evaluation/criteria/index.md')}. The scorecard: ${url('docs/evaluation/scorecard/index.md')}. The decision trail and every dataset's results: ${url('api/v1/evaluation.json')}.` },
    'docs/': { title: 'Documentation', body: `Twelve documents for each of the eight datasets (README, DATA_GUIDE, METHODS, QUALITY, CLAIMS, DECISIONS, CHANGELOG, REPLICATION, PRIMER, EXERCISES, AUDIT, LICENSE), the shared files, and the evaluation.\n\n${DATASETS.map((d) => `- \`${d}\` (${t[d]}): ${url(`docs/${d}/readme/index.md`)}`).join('\n')}\n- Shared files: ${url('docs/shared/readme/index.md')}\n- Evaluation: ${url('docs/evaluation/criteria/index.md')}, ${url('docs/evaluation/recommendation/index.md')}, ${url('docs/evaluation/scorecard/index.md')}\n- Source papers: ${SOURCES.map((s) => url(`docs/sources/${s.slug}/`)).join(', ')}` },
    'data/': { title: 'Data', body: `Every file of the eight datasets, the shared files and the evaluation, with SHA-256 checksums: ${url('data/catalog.json')}.\n\n${datasetsTable()}\n\nShared files: ${url('data/shared/')}. Replication: ${url('data/replication/')}.` },
    'data/shared/': { title: 'Shared files', body: `Units and fifths, the variable dictionary, census and atlas benchmarks, departmental GDP, boundaries, masks, weights and the series-wide auxiliaries: ${url('docs/shared/readme/index.md')}. Files: ${catalog().files.filter((f) => f.ds === 'shared').slice(0, 12).map((f) => url(`data/${f.path}`)).join(', ')}, and more in ${url('data/catalog.json')}.` },
    'data/replication/': { title: 'Replication', body: `How to rebuild the eight datasets from the repository: ${REPO} (\`pipelines/run_all.sh --downstream\`), and each dataset's REPLICATION document, e.g. ${url('docs/viirs-like-original-mean/replication/index.md')}.` },
    'cite/': { title: 'How to cite', body: `Cite the dataset you use and its source series. Licence CC BY 4.0.\n\n${DATASETS.map((d) => `- \`${d}\`: ${meta().datasets[d].cite}`).join('\n')}\n\nSource series: ${Object.values(meta().series).map((s: any) => `${s.label}: ${s.source}, doi:${s.doi}`).join('; ')}.` },
    'about/': { title: 'About', body: `NTL4Bolivia ${meta().version} is a research project by Carlos Mendez (Nagoya University), QuaRCS lab. Code and data: ${REPO}. The site is static; its data and documents are generated from the repository.` },
  };
}

function aiMarkdown(): string {
  const f = resolve(process.cwd(), 'public/mcp/tools.json');
  const T = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : { groups: [], resources: [], prompts: [] };
  const F = api('findings.json'), ex = apiExamples(SITE);
  return `# NTL4Bolivia for AI tools

Everything on this site can be read by an AI assistant: give a chat assistant one file, connect an agent to the local MCP server, or call the JSON API. Page: ${url('ai/')}

## 1. What the project found

${F.topics.map((t: any) => `### ${t.title}\n\n${F.findings.filter((x: any) => x.topic === t.id).map((x: any) => `- **${x.id}. ${x.title}** ${x.statement}`).join('\n')}`).join('\n\n')}

Which dataset for what:

${recTable()}

## 2. Use it with a chat AI

- ${url('llms.txt')}: a short map, the rules, links to everything
- ${url('llms-full.txt')}: everything in one file
- Every English page has a Markdown copy at <page>/index.md

Rules:

${RULES.map((r) => `- ${r}`).join('\n')}

## 3. The MCP server

A local Model Context Protocol server (read-only tools over the eight datasets, the findings and the documents). It downloads about 30 MB from this site on first use, checks each file's SHA-256 and caches it in ~/.cache/ntl4bolivia/. Needs uv.

${installs(SITE).map((x) => `### ${x.client}${x.where ? ` (${x.where})` : ''}\n\n\`\`\`${x.lang}\n${x.code}\n\`\`\``).join('\n\n')}

ChatGPT and other chat apps cannot start a local server: use llms.txt and the API there.

### Tools

${T.groups.map((g: any) => `**${g.group}**\n\n${g.tools.map((t: any) => `- \`${t.name}(${Object.keys(t.parameters).map((k: string) => (t.required.includes(k) ? k : `${k}?`)).join(', ')})\`: ${t.description}`).join('\n')}`).join('\n\n')}

Resources: ${T.resources.map((r: any) => r.uri).join(', ')}. Prompts: ${T.prompts.map((x: any) => x.name).join(', ')}.

Seam policy: a span across a seam is never computed on an original dataset; the server switches to the reharmonized dataset of the same series and weight and returns the change with its 95 % interval and the caveat that no dataset is validated for that use in version 1.0.

## 4. The JSON API

Base ${url('api/v1/')}; OpenAPI ${url('api/v1/openapi.json')}; CORS open; no key.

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

CC BY 4.0. Cite the dataset you use and its source series: ${url('cite/')}.
`;
}

/** Every English page's Markdown copy: route (as in the URL, without the base; '' is the home page) -> Markdown. */
export async function markdownPages(): Promise<Record<string, string>> {
  const out: Record<string, string> = {};
  for (const [r, p] of Object.entries(simplePages())) out[r] = `# ${p.title}\n\n${p.body}\n\nSource: ${url(r)} · NTL4Bolivia ${meta().version} · CC BY 4.0\n`;
  for (const d of DATASETS) out[`data/${d}/`] = datasetMarkdown(d);
  out['ai/'] = aiMarkdown();
  for (const u of api('units.json').units) out[`municipality/${u.ine_mun_id}/`] = unitMarkdown(u.geo_id);
  for (const e of await getCollection('techdocs')) {
    const route = e.data.dataset === 'project' ? `${e.data.doc}/` : `docs/${e.data.dataset}/${e.data.doc}/`;
    out[route] = absolute(`# ${e.data.title}${e.data.dataset !== 'project' ? ` (${e.data.dataset})` : ''}\n\nSource: ${e.data.source_url} · page ${url(route)}\n\n${e.body ?? ''}`);
  }
  for (const s of SOURCES) out[`docs/sources/${s.slug}/`] = `# ${s.short}: ${s.title}\n\n${s.authors}. ${s.venue}. doi:${s.doi} (https://doi.org/${s.doi}).\n\nSummary page: ${url(`docs/sources/${s.slug}/`)}.\n`;
  return out;
}
