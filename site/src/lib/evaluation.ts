// The common evaluation (evaluation/: criteria frozen before the run), as the site reads it from
// app-data/v2/evaluation.json: the recommendation by purpose and the criteria C1–C10.
import type { DatasetId, SeriesKey } from './eras';
import type { Lang } from './format';

export type Purpose = 'L' | 'W' | 'S';
export const PURPOSES: Purpose[] = ['L', 'W', 'S'];
export const PURPOSE: Record<Purpose, { en: string; es: string; crit: string }> = {
  L: { en: 'Levels (a cross-section in one year)', es: 'Niveles (un corte transversal en un año)', crit: 'C5' },
  W: { en: 'Growth within an era', es: 'Crecimiento dentro de una era', crit: 'C4' },
  S: { en: 'Growth across the seam', es: 'Crecimiento a través de la costura', crit: 'C1, C2, C3' },
};
export const PURPOSE_SHORT: Record<Purpose, { en: string; es: string }> = {
  L: { en: 'Levels', es: 'Niveles' }, W: { en: 'Growth within an era', es: 'Crecimiento en una era' }, S: { en: 'Growth across the seam', es: 'Crecimiento a través de la costura' },
};

export type Criterion = { id: string; en: string; es: string; purposes: Purpose[]; rhOnly?: boolean };
/** evaluation/CRITERIA.md §3. */
export const CRITERIA: Criterion[] = [
  { id: 'C1', en: 'Seam continuity by fifth', es: 'Continuidad en la costura por quinto', purposes: ['S'] },
  { id: 'C2', en: 'Power of C1', es: 'Potencia de C1', purposes: ['S'] },
  { id: 'C3', en: 'Census change across the seam', es: 'Cambio censal a través de la costura', purposes: ['S'] },
  { id: 'C4', en: 'Census change within an era', es: 'Cambio censal dentro de una era', purposes: ['W'] },
  { id: 'C5', en: 'Levels', es: 'Niveles', purposes: ['L'] },
  { id: 'C6', en: 'Agreement between the series', es: 'Acuerdo entre las series', purposes: ['S', 'W'] },
  { id: 'C7', en: 'Missingness (zeros)', es: 'Valores faltantes (ceros)', purposes: ['L', 'W', 'S'] },
  { id: 'C8', en: 'Placebo-seam accuracy', es: 'Precisión en costuras placebo', purposes: ['S'], rhOnly: true },
  { id: 'C9', en: 'Interval coverage', es: 'Cobertura de los intervalos', purposes: ['S'], rhOnly: true },
  { id: 'C10', en: 'Anchor noise', es: 'Ruido del ancla', purposes: ['S'], rhOnly: true },
];

export type Rec = { choice: DatasetId | null; detail: { trail?: { step: string; best?: string; tied?: string[]; kept?: string[] }[]; holm_adjusted_p?: Record<string, number>;
  failed?: string[] | Record<string, string>; reason?: string } };
export type Evaluation = { frozen: string; seed: number; lock: Record<string, string>; results: Record<DatasetId, Record<string, any>>; recommendation: Record<string, Rec> };

/** The recommendation for a purpose: among all eight (scope 'overall', levels only) or within a series. */
export const recOf = (ev: Evaluation, p: Purpose, scope: SeriesKey | 'overall'): Rec | undefined => ev.recommendation[`${p}:${scope}`];
/** The purposes for which a dataset is the recommended one, within its series or overall. */
export function recommendedFor(ev: Evaluation, ds: DatasetId) {
  return Object.entries(ev.recommendation).filter(([, r]) => r.choice === ds)
    .map(([k]) => { const [p, scope] = k.split(':'); return { purpose: p as Purpose, scope: scope as SeriesKey | 'overall' }; });
}
/** A short label for a recommendation badge. */
export const recLabel = (r: { purpose: Purpose; scope: string }, lang: Lang) =>
  `${PURPOSE_SHORT[r.purpose][lang]}${r.scope === 'overall' ? (lang === 'es' ? ' · entre los ocho' : ' · among all eight') : ''}`;
/** The C1 statistic by fifth: the seam change in units of the ordinary within-era changes (z), and whether it fails. */
export const seamByFifth = (ev: Evaluation, ds: DatasetId) => {
  const c1 = ev.results[ds]?.C1;
  return c1 ? [1, 2, 3, 4, 5].map((q) => ({ q, z: c1.by_fifth[q].z as number, fails: !!c1.by_fifth[q].fails, change: c1.by_fifth[q].seam_median_change as number, p: c1.by_fifth[q].rank_p as number })) : [];
};
