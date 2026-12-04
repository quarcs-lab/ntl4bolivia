// The URLs of the site before NTL4Bolivia 1.0 (four packages, now archived in legacy/ on GitHub). They are not
// served any more: each gets a notice page (noindex) that points to the current datasets and to the archive.
import { dsOf, type DatasetId, type Kind, type SeriesKey } from './eras';

export const LEGACY_TREE = 'https://github.com/quarcs-lab/ntl4bolivia/tree/main/legacy';
/** The old dataset slugs, the archived package each was, and the series and kind of the current datasets that replace it. */
export const OLD_DATA: Record<string, { pkg: string; series: SeriesKey; kind: Kind }> = {
  'viirs-like': { pkg: 'ntl-popweighted-bolivia-adm3-viirs-like', series: 'viirs-like', kind: 'original' },
  'dmsp-like': { pkg: 'ntl-popweighted-bolivia-adm3-dmsp-like', series: 'dmsp-like', kind: 'original' },
  'viirs-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-viirs-like', series: 'viirs-like', kind: 'reharmonized' },
  'dmsp-like-reharmonized': { pkg: 'ntl-reharmonized-bolivia-adm3-dmsp-like', series: 'dmsp-like', kind: 'reharmonized' },
};
/** The old document slugs of each kind of package, and the current document each maps to (a dataset doc slug, or a site path). */
const ORIGINAL_DOCS = ['data-guide', 'methods', 'quality', 'replication', 'pipeline', 'primer', 'exercises', 'audit', 'claims', 'decisions', 'changelog'];
const RH_DOCS = ['overview', 'methods', 'preregistration', 'replication', 'inputs', 'decisions', 'changelog'];
const DOC_MAP: Record<string, string> = { overview: 'readme', pipeline: 'methods', preregistration: 'evaluation/criteria', inputs: 'shared/readme' };
export const OLD_DOCS: [string, string][] = Object.entries(OLD_DATA).flatMap(([slug, o]) => (o.kind === 'original' ? ORIGINAL_DOCS : RH_DOCS).map((d) => [slug, d] as [string, string]));
/** The two current datasets (plain and population-weighted) that replace an old dataset slug. */
export const replacements = (slug: string): DatasetId[] => { const o = OLD_DATA[slug]; return (['mean', 'pw'] as const).map((w) => dsOf(o.series, o.kind, w)); };
/** The current docs path (under /docs/) for an old document. */
export const newDoc = (ds: DatasetId, doc: string) => { const m = DOC_MAP[doc] ?? doc; return m.includes('/') ? m : `${ds}/${m}`; };
