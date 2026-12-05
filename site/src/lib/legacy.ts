// Old URLs. None is served as it was: each gets a notice page (noindex) that points to where its content is now.
//  - Before NTL4Bolivia 1.0 the site had four packages (now archived in legacy/ on GitHub). Their slugs viirs-like and
//    dmsp-like keep notices. The slugs viirs-like-reharmonized and dmsp-like-reharmonized are 2.0 dataset ids now, so
//    their data page and the documents they share with 2.0 are the 2.0 pages; their other documents keep notices.
//  - NTL4Bolivia 1.0 had eight datasets, {series}-{kind}-{mean|pw}: each is now a statistic (ntl_mean or ntl_pw) of a
//    2.0 dataset, with every value unchanged (meta.v1, from pipelines/registry.py V1). Their data and document pages
//    keep notices; the 1.0 packages are in the GitHub release v1.0.
import { dsOf, KINDS, SERIES_KEYS, type DatasetId, type Kind, type SeriesKey, type StatId } from './eras';

export const LEGACY_TREE = 'https://github.com/quarcs-lab/ntl4bolivia/tree/main/legacy';
export const V1_RELEASE = 'https://github.com/quarcs-lab/ntl4bolivia/releases/tag/v1.0';
/** The pre-1.0 dataset slugs that still get notices, the archived package each was, and the 2.0 dataset that replaces it. */
export const OLD_DATA: Record<string, { pkg: string; series: SeriesKey; kind: Kind }> = {
  'viirs-like': { pkg: 'ntl-popweighted-bolivia-adm3-viirs-like', series: 'viirs-like', kind: 'original' },
  'dmsp-like': { pkg: 'ntl-popweighted-bolivia-adm3-dmsp-like', series: 'dmsp-like', kind: 'original' },
};
/** The pre-1.0 reharmonized packages: their slugs are 2.0 ids; only their documents without a 2.0 namesake get notices. */
const OLD_RH: Record<string, { pkg: string; series: SeriesKey }> = {
  'viirs-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-viirs-like', series: 'viirs-like' },
  'dmsp-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-dmsp-like', series: 'dmsp-like' },
};
/** The old document slugs of each kind of package, and the current document each maps to (a dataset doc slug, or a site path). */
const ORIGINAL_DOCS = ['data-guide', 'methods', 'quality', 'replication', 'pipeline', 'primer', 'exercises', 'audit', 'claims', 'decisions', 'changelog'];
const RH_ONLY_DOCS = ['overview', 'preregistration', 'inputs'];
const DOC_MAP: Record<string, string> = { overview: 'readme', pipeline: 'methods', preregistration: 'evaluation/criteria', inputs: 'shared/readme' };
/** The 2.0 documents of a dataset (docs/<id>/<slug>/), which the 1.0 datasets had too. */
export const DOC_SLUGS = ['readme', 'data-guide', 'methods', 'quality', 'replication', 'license', 'primer', 'exercises', 'audit', 'claims', 'decisions', 'changelog'];

/** A notice: the old slug, the archived package (pre-1.0) or the 1.0 statistic it became. */
export type Old = { from: 'pre'; pkg: string; ds: DatasetId } | { from: 'v1'; ds: DatasetId; stat: StatId };
/** The eight 1.0 dataset ids, each with its 2.0 dataset and statistic. */
export const V1_IDS: Record<string, { ds: DatasetId; stat: StatId }> = Object.fromEntries(
  SERIES_KEYS.flatMap((s) => KINDS.flatMap((k) => (['mean', 'pw'] as const).map((w) => [`${s}-${k}-${w}`, { ds: dsOf(s, k), stat: w === 'pw' ? 'ntl_pw' : 'ntl_mean' }]))));

/** Every old data slug with a notice. */
export const OLD_DATA_PAGES: [string, Old][] = [
  ...Object.entries(OLD_DATA).map(([slug, o]) => [slug, { from: 'pre', pkg: o.pkg, ds: dsOf(o.series, o.kind) }] as [string, Old]),
  ...Object.entries(V1_IDS).map(([slug, o]) => [slug, { from: 'v1', ...o }] as [string, Old]),
];
/** Every old document with a notice: [dataset slug, document slug, what it is now]. */
export const OLD_DOC_PAGES: [string, string, Old][] = [
  ...Object.entries(OLD_DATA).flatMap(([slug, o]) => ORIGINAL_DOCS.map((d) => [slug, d, { from: 'pre', pkg: o.pkg, ds: dsOf(o.series, o.kind) }] as [string, string, Old])),
  ...Object.entries(OLD_RH).flatMap(([slug, o]) => RH_ONLY_DOCS.map((d) => [slug, d, { from: 'pre', pkg: o.pkg, ds: dsOf(o.series, 'reharmonized') }] as [string, string, Old])),
  ...Object.entries(V1_IDS).flatMap(([slug, o]) => DOC_SLUGS.map((d) => [slug, d, { from: 'v1', ...o }] as [string, string, Old])),
];
/** The current docs path (under /docs/) for an old document. */
export const newDoc = (ds: DatasetId, doc: string) => { const m = DOC_MAP[doc] ?? doc; return m.includes('/') ? m : `${ds}/${m}`; };
