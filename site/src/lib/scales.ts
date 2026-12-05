// Colour scales: fixed per dataset × statistic × level over all 33 years (never re-fitted per year),
// log statistics on t = ln(1 + x/ε) with the dataset's ε, 9 classes equal in t, top clipped at p99.5.
import { NIGHT, DARK0, UNDEF, DIVERGING } from './palette';

export type ClassScale = {
  kind: 'log' | 'linear' | 'quantile';
  breaks: number[];      // 8 inner breaks, in data units
  max: number;           // clip ("≥ max" in the legend)
  colorOf: (v: number | null | undefined) => string;
  classOf: (v: number | null | undefined) => number; // -2 undefined, -1 zero, 0..8
};

export function seqScale(kind: 'log' | 'linear', eps: number, max: number, min = 0, n = NIGHT.length, given?: number[] | null): ClassScale {
  const t = kind === 'log' ? (x: number) => Math.log1p(x / eps) : (x: number) => x;
  const inv = kind === 'log' ? (u: number) => eps * Math.expm1(u) : (u: number) => u;
  // classes span [p0.5, p99.5] of the positive values in t; values outside fall in the end classes. A linear
  // statistic passes its own breaks instead (`given`): the ninths of its positive unit-years, fixed for all 33 years
  // like the others, since its values can crowd at one end (the Gini near 1, the share of land lit near 0).
  const tmin = t(Math.max(0, min)), tmax = t(max);
  const q = given && given.length === n - 1 && given.every((b, i) => i === 0 || b > given[i - 1]) ? given : null;
  const breaks = q ?? Array.from({ length: n - 1 }, (_, i) => inv(tmin + ((tmax - tmin) * (i + 1)) / n));
  const classOf = (v) => {
    if (v === null || v === undefined || Number.isNaN(v)) return -2;
    if (v <= 0) return -1;
    let k = 0;
    while (k < breaks.length && v >= breaks[k]) k++;
    return k;
  };
  return { kind: q ? 'quantile' : kind, breaks, max, classOf, colorOf: (v) => { const k = classOf(v); return k === -2 ? UNDEF : k === -1 ? DARK0 : NIGHT[k]; } };
}

/** Change maps: log points ln((x1+ε)/(x0+ε)), symmetric breaks; label in % change. */
export const CHANGE_BREAKS = [-1, -0.4, -0.1, 0.1, 0.4, 1];
export function changeClass(lp: number | null) {
  if (lp === null || !Number.isFinite(lp)) return -2;
  let k = 0;
  while (k < CHANGE_BREAKS.length && lp >= CHANGE_BREAKS[k]) k++;
  return k;
}
export const changeColor = (lp: number | null) => { const k = changeClass(lp); return k < 0 ? UNDEF : DIVERGING[k]; };
/** Change maps of shares and the Gini (a difference, not a ratio): symmetric breaks in the statistic's own units
 *  (for shares, 2.5, 10 and 25 percentage points). */
export const DIFF_BREAKS = [-0.25, -0.1, -0.025, 0.025, 0.1, 0.25];
export const diffColor = (d: number | null) => {
  if (d === null || !Number.isFinite(d)) return UNDEF;
  let k = 0;
  while (k < DIFF_BREAKS.length && d >= DIFF_BREAKS[k]) k++;
  return DIVERGING[k];
};
export const logChange = (x0: number | null, x1: number | null, eps: number) =>
  x0 === null || x1 === null || x0 === undefined || x1 === undefined ? null : Math.log((x1 + eps) / (x0 + eps));
