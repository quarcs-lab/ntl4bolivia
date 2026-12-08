// GDO-Bolivia, the GeoDevelopment Observatory of Bolivia, carries the six datasets on its 343-unit map (map343, the
// same units and geometry), with every statistic and NTL4Bolivia's own department and country values; its Python
// package, geo4bolivia (0.10 and later), loads them by the GDO's ids and warns when a comparison crosses a break of
// the series. One place for every link to them (2.2.1: links only, the data are those of 2.2): the Data pages (a
// geo4bolivia code tab and an "Also in GDO-Bolivia" card), Home, About, the AI page, llms.txt and llms-full.txt.
// 2.2.2 adds geo4bolivia's articles on the six datasets (the card, the snippets' first comment, the AI texts).
// Unit-tested in scripts/tests/gdo.test.mjs; each snippet was run against geo4bolivia 0.10.0.
import type { DatasetId } from './eras';
import type { MonthlyId } from './periods';

export const GDO_SITE = 'https://quarcs-lab.github.io/gdo4bolivia/';
export const GDO_REPO = 'https://github.com/quarcs-lab/gdo4bolivia';
/** The GDO's page for the atlas as one of its projects. */
export const GDO_PROJECT = `${GDO_SITE}projects/ntl4bolivia/`;
/** The GDO's notebook that analyses the six datasets with geo4bolivia, in Colab. */
export const GDO_NOTEBOOK = 'https://colab.research.google.com/github/quarcs-lab/gdo4bolivia/blob/main/notebooks/ntl_atlas.ipynb';
export const GEO4BOLIVIA_DOCS = 'https://quarcs-lab.github.io/geo4bolivia/';
export const GEO4BOLIVIA_REPO = 'https://github.com/quarcs-lab/geo4bolivia';
/** geo4bolivia's article on the breaks of a series (seams, steps, partial years) and on monthly data. */
export const GEO4BOLIVIA_BREAKS = `${GEO4BOLIVIA_DOCS}articles/time-breaks.html`;
/** geo4bolivia's articles on the six datasets (its 0.11 documentation): which dataset and statistic, a case study,
 * the lights and development, and the seasons and shocks of the monthly data. */
const ARTICLES = `${GEO4BOLIVIA_DOCS}articles/`;
export const GEO4BOLIVIA_GUIDE = `${ARTICLES}ntl-guide.html`;
export const GEO4BOLIVIA_CASE = `${ARTICLES}case-study-ntl.html`;
export const GEO4BOLIVIA_DEVELOPMENT = `${ARTICLES}ntl-development.html`;
export const GEO4BOLIVIA_MONTHLY = `${ARTICLES}ntl-monthly.html`;
export type GdoArticle = { url: string; en: string; es: string };
/** The articles that fit a dataset, in order: the guide and the case study for every one, the lights and development
 * for the annual ones, seasons and shocks for the monthly ones (the breaks article is linked on its own). */
export function gdoArticles(ds: DatasetId | MonthlyId): GdoArticle[] {
  const guide = { url: GEO4BOLIVIA_GUIDE, en: 'Which dataset, which statistic', es: 'Qué conjunto, qué estadístico' };
  const study = { url: GEO4BOLIVIA_CASE, en: 'Case study, 1992–2024', es: 'Estudio de caso, 1992–2024' };
  return ds.includes('-monthly-')
    ? [guide, { url: GEO4BOLIVIA_MONTHLY, en: 'Seasons and shocks', es: 'Estaciones y choques' }, study]
    : [guide, study, { url: GEO4BOLIVIA_DEVELOPMENT, en: 'Lights and development', es: 'Luces y desarrollo' }];
}
/** The pip requirement of the snippets: the first geo4bolivia that carries the six datasets. */
export const GEO4BOLIVIA_PIP = '"geo4bolivia>=0.10"';

export type GdoEntry = { id: string; page: string; data: string };
const ROWS: [DatasetId | MonthlyId, string, string][] = [
  ['viirs-like-original', 'ntl_viirs', 'municipalities343-ntl-viirs'],
  ['viirs-like-reharmonized', 'ntl_viirs_rh', 'municipalities343-ntl-viirs-rh'],
  ['dmsp-like-original', 'ntl_dmsp', 'municipalities343-ntl-dmsp'],
  ['dmsp-like-reharmonized', 'ntl_dmsp_rh', 'municipalities343-ntl-dmsp-rh'],
  ['viirs-like-monthly-original', 'ntl_viirs_m', 'municipalities343-ntl-viirs-m'],
  ['viirs-like-monthly-reharmonized', 'ntl_viirs_m_rh', 'municipalities343-ntl-viirs-m-rh'],
];
/** Each dataset (its folder in datasets/) in GDO-Bolivia: its id there, its indicator page and its data folder. */
export const GDO = Object.fromEntries(ROWS.map(([ds, id, slug]) => [ds, { id, page: `${GDO_SITE}indicators/${slug}/`, data: `${GDO_REPO}/tree/main/data/${id}` }])) as Record<DatasetId | MonthlyId, GdoEntry>;
/** The datasets in the order of the README's table. */
export const GDO_ORDER = ROWS.map((r) => r[0]);

/** The geo4bolivia code tab: the log of the plain mean (the GDO's name; `_rh` in a reharmonized dataset) in the two
 * periods the GDO's maps compare, within era 2 (VIIRS-like 2013 | 2024, DMSP-like 2014 | 2024, the months December
 * 2013 | December 2024), NTL4Bolivia's own department values, and both periods mapped in common classes. Both
 * periods straddle the January 2017 step, so geo.map warns (BreakWarning). */
export function gdoSnippet(ds: DatasetId | MonthlyId): string {
  const { id } = GDO[ds];
  const v = ds.endsWith('-reharmonized') ? 'ln_ntl_mean_rh' : 'ln_ntl_mean';
  const monthly = ds.includes('-monthly-');
  const p = monthly ? '"2013-12", "2024-12"' : ds.startsWith('dmsp-like') ? '2014, 2024' : '2013, 2024';
  return [
    `!pip install -q ${GEO4BOLIVIA_PIP}`,
    'import geo4bolivia as geo',
    '',
    `# Guide: ${GEO4BOLIVIA_GUIDE}`,
    monthly ? `df = geo.load("${id}", variables="${v}",\n              periods=[${p}])` : `df = geo.load("${id}", variables="${v}", years=[${p}])`,
    `dep = geo.load("${id}", scale="department")  # NTL4Bolivia's own values`,
    `geo.map(df, "${v}", year=[${p}])  # ${monthly ? 'common classes' : 'both years, common classes'}`,
  ].join('\n');
}
