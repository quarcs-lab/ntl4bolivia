// The rules that depend only on the dataset and the year: datasets, eras, seams, partial years, the 2017
// step, change windows. Unit-tested in scripts/tests/eras.test.mjs. The values mirror pipelines/registry.py.
//
// NTL4Bolivia 2.0 has four datasets: two series (VIIRS-like, DMSP-like) x original or reharmonized. Each
// carries many zonal statistics (lib/data.ts, meta.stats); a selection is a dataset and a statistic. The
// statistics fall in two families: the area statistics (land pixels; the plain mean is the headline) and the
// people statistics (pixels weighted by WorldPop 2024; the PW mean is the headline). A reharmonized dataset
// carries only the statistics a link can rescale, each linked by its family's link.
//
// Change is read within one era, in every dataset. The reharmonized datasets link era 1 to era 2 with an
// uncertain, unit-level factor, and the common evaluation recommends no series for growth across the seam,
// so the site does not compute changes that cross it (the API and the MCP server give such a change from a
// reharmonized dataset, with its 95 % interval).
export type SeriesKey = 'viirs-like' | 'dmsp-like';
export type Kind = 'original' | 'reharmonized';
export type Family = 'mean' | 'pw';
export type DatasetId = `${SeriesKey}-${Kind}`;
/** A dataset id (kept as a short alias: every panel is a dataset in 2.0). */
export type DS = DatasetId;
/** A statistic id of pipelines/registry.py STATS (meta.stats), e.g. 'ntl_mean', 'ntl_pw', 'share_lit'. */
export type StatId = string;

export const SERIES_KEYS: SeriesKey[] = ['viirs-like', 'dmsp-like'];
export const KINDS: Kind[] = ['original', 'reharmonized'];
/** The datasets by id: the lookup every name function reads (never string parsing). */
const TABLE: Record<DatasetId, { series: SeriesKey; kind: Kind; order: number }> = {
  'dmsp-like-original': { series: 'dmsp-like', kind: 'original', order: 1 },
  'viirs-like-original': { series: 'viirs-like', kind: 'original', order: 2 },
  'dmsp-like-reharmonized': { series: 'dmsp-like', kind: 'reharmonized', order: 3 },
  'viirs-like-reharmonized': { series: 'viirs-like', kind: 'reharmonized', order: 4 },
};
/** The registry's order: original before reharmonized, DMSP-like before VIIRS-like. */
export const DATASETS = (Object.keys(TABLE) as DatasetId[]).sort((a, b) => TABLE[a].order - TABLE[b].order);
export const DEFAULT_DS: DatasetId = 'viirs-like-original';
export const DEFAULT_STAT: StatId = 'ntl_mean';
/** The two statistics of the common evaluation; every other statistic is "not evaluated". */
export const EVALUATED: StatId[] = ['ntl_mean', 'ntl_pw'];
/** The headline statistic of each family. */
export const HEADLINE: Record<Family, StatId> = { mean: 'ntl_mean', pw: 'ntl_pw' };
export const YEARS = Array.from({ length: 33 }, (_, i) => 1992 + i);
export const STEP_2017 = 2017; // the January 2017 change of VIIRS input (viirs_phase / vnl_phase)

/** The two eras of each series. */
export const ERAS: Record<SeriesKey, [[number, number], [number, number]]> = {
  'viirs-like': [[1992, 2011], [2012, 2024]],
  'dmsp-like': [[1992, 2013], [2014, 2024]],
};
/** The two years the evaluation compares across the seam (VIIRS-like skips the nine-month 2012). */
export const SEAM: Record<SeriesKey, [number, number]> = { 'viirs-like': [2011, 2013], 'dmsp-like': [2013, 2014] };
export const PARTIAL: Record<SeriesKey, number[]> = { 'viirs-like': [1992, 2012], 'dmsp-like': [] };

export const isDataset = (k: unknown): k is DatasetId => typeof k === 'string' && Object.prototype.hasOwnProperty.call(TABLE, k);
export const isSeries = (k: unknown): k is SeriesKey => (SERIES_KEYS as unknown[]).includes(k);
const row = (ds: DatasetId) => {
  const r = TABLE[ds];
  if (!r) throw new Error(`not a dataset: ${ds}`);
  return r;
};
export const seriesOf = (ds: DatasetId): SeriesKey => row(ds).series;
export const kindOf = (ds: DatasetId): Kind => row(ds).kind;
export const isRH = (ds: DatasetId) => kindOf(ds) === 'reharmonized';
export const dsOf = (s: SeriesKey, k: Kind): DatasetId => {
  const id = `${s}-${k}` as DatasetId;
  row(id);
  return id;
};
/** The same kind in the other series. */
export const twinOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds) === 'viirs-like' ? 'dmsp-like' : 'viirs-like', kindOf(ds));
/** The reharmonized counterpart of a dataset (itself if reharmonized), and the original one. */
export const rhOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds), 'reharmonized');
export const originalOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds), 'original');
/** Short labels. */
export const SERIES_LABEL: Record<SeriesKey, string> = { 'viirs-like': 'VIIRS-like', 'dmsp-like': 'DMSP-like' };
export const KIND_LABEL = { en: { original: 'original', reharmonized: 'reharmonized' }, es: { original: 'original', reharmonized: 'rearmonizado' } };
export const FAMILY_LABEL = { en: { mean: 'area statistics', pw: 'people statistics' }, es: { mean: 'estadísticos de área', pw: 'estadísticos de población' } };

/** The two seam years of a dataset, and the last year of era 1 and the first of era 2 (where lines break). */
export const seamOf = (ds: DatasetId): [number, number] => SEAM[seriesOf(ds)];
export const eraBreak = (ds: DatasetId): [number, number] => { const e = ERAS[seriesOf(ds)]; return [e[0][1], e[1][0]]; };
export const eraOf = (ds: DatasetId, y: number): 1 | 2 => (y <= ERAS[seriesOf(ds)][0][1] ? 1 : 2);
export const eraRange = (ds: DatasetId, era: 1 | 2): [number, number] => ERAS[seriesOf(ds)][era - 1];
/** Whether a change from a to b can be read: within one era. */
export const sameEra = (ds: DatasetId, a: number, b: number) => eraOf(ds, a) === eraOf(ds, b);
export const isPartial = (ds: DatasetId, y: number) => PARTIAL[seriesOf(ds)].includes(y);
/** Whether a window crosses the January 2017 input step, which the reharmonized datasets remove. */
export const crossesStep = (a: number, b: number, ds?: DatasetId) =>
  !(ds && isRH(ds)) && Math.min(a, b) < STEP_2017 && Math.max(a, b) >= STEP_2017;

/** First year of the era of y that is not partial (the automatic start of a change window). */
const firstFull = (ds: DatasetId, y: number) => { let [a] = eraRange(ds, eraOf(ds, y)); while (isPartial(ds, a)) a++; return a; };

/** Default change window around a year, for read-outs: within the era, y0 < y1, start not partial. */
export function defaultWindow(ds: DatasetId, year: number): [number, number] {
  const s = firstFull(ds, year), b = eraRange(ds, eraOf(ds, year))[1];
  return year <= s ? [s, b] : [s, year];
}

/** The valid change window [y0, y1] nearest to the one asked for: inside one era and y0 < y1.
 *  y1 is kept, unless it is the first year of its era: then it becomes the start, ending at the era's last year.
 *  y0 is kept when valid; otherwise the era's first full year (or its first year if that is the only option). */
export function changeWindow(ds: DatasetId, y0: number, y1: number): [number, number] {
  const [a, b] = eraRange(ds, eraOf(ds, y1));
  if (y1 === a) return [a, b];
  if (sameEra(ds, y0, y1) && y0 < y1) return [y0, y1];
  const s = firstFull(ds, y1);
  return [s < y1 ? s : a, y1];
}

/** Badges for a year, in display order. */
export function badges(ds: DatasetId, y: number): string[] {
  const out: string[] = [];
  const e1 = eraOf(ds, y) === 1, viirs = seriesOf(ds) === 'viirs-like';
  if (isRH(ds) && e1) out.push('linked');
  else out.push(viirs ? (e1 ? 'reconstructed' : 'viirs') : e1 ? 'dmsp' : 'viirs-derived');
  if (isPartial(ds, y)) out.push('partial');
  return out;
}
