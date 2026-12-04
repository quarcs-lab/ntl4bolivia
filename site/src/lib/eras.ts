// The caveat rules that depend only on the dataset and the year: eras, seams, partial years, the 2017
// step, change windows. Unit-tested in scripts/tests/eras.test.mjs. The values mirror pipelines/registry.py.
//
// Eight datasets: two series (VIIRS-like, DMSP-like) x original or reharmonized x plain mean or
// population-weighted (PW) mean. A panel key (DS) is a dataset id, or a series key for the series-wide
// auxiliaries (total light, lit share, light per person), which are on the source's original scale.
//
// Change is read within one era, in every dataset. The reharmonized datasets link era 1 to era 2 with an
// uncertain, unit-level factor, and the common evaluation recommends no dataset for growth across the seam
// in version 1.0, so the site does not compute changes that cross it (the API and the MCP server give such
// a change from a reharmonized dataset, with its 95 % interval).
export type SeriesKey = 'viirs-like' | 'dmsp-like';
export type Kind = 'original' | 'reharmonized';
export type Weight = 'mean' | 'pw';
export type DatasetId = `${SeriesKey}-${Kind}-${Weight}`;
export type DS = DatasetId | SeriesKey;

export const SERIES_KEYS: SeriesKey[] = ['viirs-like', 'dmsp-like'];
/** The registry's order: original before reharmonized, plain mean before PW mean, DMSP-like before VIIRS-like. */
export const DATASETS: DatasetId[] = (['original', 'reharmonized'] as Kind[]).flatMap((k) =>
  (['mean', 'pw'] as Weight[]).flatMap((w) => SERIES_KEYS.slice().reverse().map((s) => `${s}-${k}-${w}` as DatasetId)));
export const DEFAULT_DS: DatasetId = 'viirs-like-original-mean';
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
/** The two seam years of a panel key, and the last year of era 1 and the first of era 2 (where lines break). */
export const seamOf = (ds: DS): [number, number] => SEAM[ds.startsWith('viirs-like') ? 'viirs-like' : 'dmsp-like'];
export const eraBreak = (ds: DS): [number, number] => { const e = ERAS[ds.startsWith('viirs-like') ? 'viirs-like' : 'dmsp-like']; return [e[0][1], e[1][0]]; };

export const isDataset = (k: string): k is DatasetId => (DATASETS as string[]).includes(k);
export const isSeries = (k: string): k is SeriesKey => (SERIES_KEYS as string[]).includes(k);
export const seriesOf = (ds: DS): SeriesKey => (ds.startsWith('viirs-like') ? 'viirs-like' : 'dmsp-like');
/** A series key (the auxiliaries) is on the original scale. */
export const kindOf = (ds: DS): Kind => (ds.includes('-reharmonized-') ? 'reharmonized' : 'original');
export const weightOf = (ds: DatasetId): Weight => (ds.endsWith('-pw') ? 'pw' : 'mean');
export const isRH = (ds: DS) => kindOf(ds) === 'reharmonized';
export const dsOf = (s: SeriesKey, k: Kind, w: Weight): DatasetId => `${s}-${k}-${w}`;
/** The same kind and weight in the other series. */
export const twinOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds) === 'viirs-like' ? 'dmsp-like' : 'viirs-like', kindOf(ds), weightOf(ds));
/** The reharmonized counterpart of a dataset (itself if reharmonized), and the original one. */
export const rhOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds), 'reharmonized', weightOf(ds));
export const originalOf = (ds: DatasetId): DatasetId => dsOf(seriesOf(ds), 'original', weightOf(ds));
/** Short labels. */
export const SERIES_LABEL: Record<SeriesKey, string> = { 'viirs-like': 'VIIRS-like', 'dmsp-like': 'DMSP-like' };
export const KIND_LABEL = { en: { original: 'original', reharmonized: 'reharmonized' }, es: { original: 'original', reharmonized: 'rearmonizado' } };
export const WEIGHT_LABEL = { en: { mean: 'plain mean', pw: 'PW mean' }, es: { mean: 'media simple', pw: 'media ponderada' } };

export const eraOf = (ds: DS, y: number): 1 | 2 => (y <= ERAS[seriesOf(ds)][0][1] ? 1 : 2);
export const eraRange = (ds: DS, era: 1 | 2): [number, number] => ERAS[seriesOf(ds)][era - 1];
/** Whether a change from a to b can be read: within one era. */
export const sameEra = (ds: DS, a: number, b: number) => eraOf(ds, a) === eraOf(ds, b);
export const isPartial = (ds: DS, y: number) => PARTIAL[seriesOf(ds)].includes(y);
/** Whether a window crosses the January 2017 input step, which the reharmonized datasets remove. */
export const crossesStep = (a: number, b: number, ds?: DS) =>
  !(ds && isRH(ds)) && Math.min(a, b) < STEP_2017 && Math.max(a, b) >= STEP_2017;

/** First year of the era of y that is not partial (the automatic start of a change window). */
const firstFull = (ds: DS, y: number) => { let [a] = eraRange(ds, eraOf(ds, y)); while (isPartial(ds, a)) a++; return a; };

/** Default change window around a year, for read-outs: within the era, y0 < y1, start not partial. */
export function defaultWindow(ds: DS, year: number): [number, number] {
  const s = firstFull(ds, year), b = eraRange(ds, eraOf(ds, year))[1];
  return year <= s ? [s, b] : [s, year];
}

/** The valid change window [y0, y1] nearest to the one asked for: inside one era and y0 < y1.
 *  y1 is kept, unless it is the first year of its era: then it becomes the start, ending at the era's last year.
 *  y0 is kept when valid; otherwise the era's first full year (or its first year if that is the only option). */
export function changeWindow(ds: DS, y0: number, y1: number): [number, number] {
  const [a, b] = eraRange(ds, eraOf(ds, y1));
  if (y1 === a) return [a, b];
  if (sameEra(ds, y0, y1) && y0 < y1) return [y0, y1];
  const s = firstFull(ds, y1);
  return [s < y1 ? s : a, y1];
}

/** Badges for a year, in display order. */
export function badges(ds: DS, y: number): string[] {
  const out: string[] = [];
  const e1 = eraOf(ds, y) === 1, viirs = seriesOf(ds) === 'viirs-like';
  if (isRH(ds) && e1) out.push('linked');
  else out.push(viirs ? (e1 ? 'reconstructed' : 'viirs') : e1 ? 'dmsp' : 'viirs-derived');
  if (isPartial(ds, y)) out.push('partial');
  return out;
}
