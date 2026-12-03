// The caveat rules that depend only on the year: eras, seams, partial years, the 2017 step.
// Unit-tested in scripts/tests/eras.test.mjs.
export type DS = 'viirs' | 'dmsp';
export const SEAM: Record<DS, [number, number]> = { viirs: [2011, 2012], dmsp: [2013, 2014] };
export const PARTIAL: Record<DS, number[]> = { viirs: [1992, 2012], dmsp: [] };
export const STEP_2017 = 2017; // January 2017 VIIRS input step (viirs_phase / vnl_phase)
export const YEARS = Array.from({ length: 33 }, (_, i) => 1992 + i);

export const eraOf = (ds: DS, y: number) => (y <= SEAM[ds][0] ? 1 : 2);
export const sameEra = (ds: DS, a: number, b: number) => eraOf(ds, a) === eraOf(ds, b);
export const isPartial = (ds: DS, y: number) => PARTIAL[ds].includes(y);
export const crossesStep = (a: number, b: number) => Math.min(a, b) < STEP_2017 && Math.max(a, b) >= STEP_2017;
export const eraRange = (ds: DS, era: 1 | 2): [number, number] => (era === 1 ? [1992, SEAM[ds][0]] : [SEAM[ds][1], 2024]);

/** First year of the era that is not partial (the automatic start of a change window). */
const firstFull = (ds: DS, era: 1 | 2) => { let [a] = eraRange(ds, era); while (isPartial(ds, a)) a++; return a; };

/** Default change window around a year, for read-outs: within one era, y0 < y1, start not partial. */
export function defaultWindow(ds: DS, year: number): [number, number] {
  const era = eraOf(ds, year) as 1 | 2;
  const s = firstFull(ds, era), b = eraRange(ds, era)[1];
  return year <= s ? [s, b] : [s, year];
}

/** The valid change window [y0, y1] nearest to the one asked for: same era and y0 < y1.
 *  y1 is kept, unless it is the first year of its era: then it becomes the start, ending at the era's last year.
 *  y0 is kept when valid; otherwise the era's first full year (or its first year if that is the only option). */
export function changeWindow(ds: DS, y0: number, y1: number): [number, number] {
  const era = eraOf(ds, y1) as 1 | 2;
  const [a, b] = eraRange(ds, era);
  if (y1 === a) return [a, b];
  if (sameEra(ds, y0, y1) && y0 < y1) return [y0, y1];
  const s = firstFull(ds, era);
  return [s < y1 ? s : a, y1];
}

/** Badges for a year, in display order. */
export function badges(ds: DS, y: number): string[] {
  const out: string[] = [];
  if (ds === 'viirs') out.push(eraOf(ds, y) === 1 ? 'reconstructed' : 'viirs');
  else out.push(eraOf(ds, y) === 1 ? 'dmsp' : 'viirs-derived');
  if (isPartial(ds, y)) out.push('partial');
  return out;
}
