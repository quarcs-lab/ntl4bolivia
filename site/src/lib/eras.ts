// The caveat rules that depend only on the year: eras, seams, partial years, the 2017 step.
// Unit-tested in scripts/tests/eras.test.mjs.
//
// Four panels: the two series (VIIRS-like, DMSP-like) in two editions. The reharmonized edition
// (viirs_rh, dmsp_rh) is the site's default: its two eras are linked onto one scale and its January
// 2017 step is removed, so a change may span the whole period. The original edition (viirs, dmsp) keeps
// the published values: its eras do not match, so change is read within one era only.
export type Series = 'viirs' | 'dmsp';
export type Edition = 'rh' | 'orig';
export type DS = 'viirs' | 'dmsp' | 'viirs_rh' | 'dmsp_rh';
export const ALL_DS: DS[] = ['viirs_rh', 'dmsp_rh', 'viirs', 'dmsp'];
export const SEAM: Record<DS, [number, number]> = { viirs: [2011, 2012], dmsp: [2013, 2014], viirs_rh: [2011, 2012], dmsp_rh: [2013, 2014] };
export const PARTIAL: Record<DS, number[]> = { viirs: [1992, 2012], dmsp: [], viirs_rh: [1992, 2012], dmsp_rh: [] };
export const STEP_2017 = 2017; // January 2017 VIIRS input step (viirs_phase / vnl_phase)
export const YEARS = Array.from({ length: 33 }, (_, i) => 1992 + i);

export const isRH = (ds: DS) => ds === 'viirs_rh' || ds === 'dmsp_rh';
export const seriesOf = (ds: DS): Series => (ds === 'viirs' || ds === 'viirs_rh' ? 'viirs' : 'dmsp');
export const editionOf = (ds: DS): Edition => (isRH(ds) ? 'rh' : 'orig');
export const dsOf = (s: Series, ed: Edition): DS => (ed === 'rh' ? (`${s}_rh` as DS) : s);
/** The two series of one edition, VIIRS-like first. */
export const editionDS = (ed: Edition): [DS, DS] => [dsOf('viirs', ed), dsOf('dmsp', ed)];
/** Bridged: the two eras are on one scale, so change may cross the seam. */
export const bridged = isRH;

export const eraOf = (ds: DS, y: number) => (y <= SEAM[ds][0] ? 1 : 2);
/** Whether a change from a to b can be read: always in a bridged panel, within one era otherwise. */
export const sameEra = (ds: DS, a: number, b: number) => bridged(ds) || eraOf(ds, a) === eraOf(ds, b);
export const isPartial = (ds: DS, y: number) => PARTIAL[ds].includes(y);
/** Whether a window crosses the January 2017 input step (removed in the reharmonized panels). */
export const crossesStep = (a: number, b: number, ds?: DS) =>
  !(ds && bridged(ds)) && Math.min(a, b) < STEP_2017 && Math.max(a, b) >= STEP_2017;
export const eraRange = (ds: DS, era: 1 | 2): [number, number] => (era === 1 ? [1992, SEAM[ds][0]] : [SEAM[ds][1], 2024]);
/** The span a change window may cover: one era, or the whole period in a bridged panel. */
const span = (ds: DS, y: number): [number, number] => (bridged(ds) ? [1992, 2024] : eraRange(ds, eraOf(ds, y) as 1 | 2));

/** First year of the span that is not partial (the automatic start of a change window). */
const firstFull = (ds: DS, y: number) => { let [a] = span(ds, y); while (isPartial(ds, a)) a++; return a; };

/** Default change window around a year, for read-outs: within the span, y0 < y1, start not partial. */
export function defaultWindow(ds: DS, year: number): [number, number] {
  const s = firstFull(ds, year), b = span(ds, year)[1];
  return year <= s ? [s, b] : [s, year];
}

/** The valid change window [y0, y1] nearest to the one asked for: inside the span and y0 < y1.
 *  y1 is kept, unless it is the first year of its span: then it becomes the start, ending at the span's last year.
 *  y0 is kept when valid; otherwise the span's first full year (or its first year if that is the only option). */
export function changeWindow(ds: DS, y0: number, y1: number): [number, number] {
  const [a, b] = span(ds, y1);
  if (y1 === a) return [a, b];
  if (sameEra(ds, y0, y1) && y0 < y1) return [y0, y1];
  const s = firstFull(ds, y1);
  return [s < y1 ? s : a, y1];
}

/** Badges for a year, in display order. */
export function badges(ds: DS, y: number): string[] {
  const out: string[] = [];
  const e1 = eraOf(ds, y) === 1;
  if (isRH(ds)) out.push(e1 ? 'linked' : seriesOf(ds) === 'viirs' ? 'viirs' : 'viirs-derived');
  else if (ds === 'viirs') out.push(e1 ? 'reconstructed' : 'viirs');
  else out.push(e1 ? 'dmsp' : 'viirs-derived');
  if (isPartial(ds, y)) out.push('partial');
  return out;
}
