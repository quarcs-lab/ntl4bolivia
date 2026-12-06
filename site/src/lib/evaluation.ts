// The common evaluation (evaluation/: criteria frozen before the run), as the site reads it from
// app-data/v3/evaluation.json: the recommendation by purpose and the criteria C1–C10. It evaluated eight series:
// the plain mean and the PW mean of the four datasets. Amendment 1 (2026-12-05) labels each `<dataset>/<statistic>`
// (the 1.0 dataset ids it was run on are in amendment.frozen_labels); no number changed.
import { EVALUATED, isDataset, type DatasetId, type SeriesKey, type StatId } from './eras';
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

/** An evaluated series: `<dataset>/<statistic>`, e.g. 'viirs-like-original/ntl_mean'. */
export type EvalId = `${DatasetId}/${StatId}`;
export const evalId = (ds: DatasetId, stat: StatId) => `${ds}/${stat}` as EvalId;
export const splitEval = (id: string): { ds: DatasetId; stat: StatId } | null => {
  const [ds, stat] = id.split('/');
  return isDataset(ds) && EVALUATED.includes(stat) ? { ds, stat } : null;
};
/** The eight evaluated series, in the amendment's order (the registry's datasets x the two statistics). */
export const evalIds = (ev: Evaluation) => ev.amendment.labels;

export type Rec = { choice: EvalId | null; detail: { trail?: { step: string; best?: string; tied?: string[]; kept?: string[] }[]; holm_adjusted_p?: Record<string, number>;
  failed?: string[] | Record<string, string>; reason?: string } };
export type Evaluation = { frozen: string; seed: number; amendment: { date: string; labels: EvalId[]; frozen_labels: Record<EvalId, string> };
  lock: { sha256: string; path: string; prefix: number | null }[]; results: Record<EvalId, Record<string, any>>; recommendation: Record<string, Rec>;
  monthly?: MonthlyEval };
/** One test of amendment 2 (M1, M3, or M4's two parts): z, rank p and fail by fifth and for the gradient Q1 − Q5. */
export type MTest = { by_fifth: Record<string, { z: number | null; rank_p: number | null; fails: boolean }>; gradient: { z: number; rank_p: number; fails: boolean }; passes: boolean };
/** Amendment 2's seam check of the monthly datasets (build_data.py monthly_eval). Runs are `<dataset>/<column>`; only
 *  the original's are the evaluation's (`evaluated`); the reharmonized's re-run the check after the links. */
export type MonthlyEval = { amendment: string; seam: [string, string]; decision: { missed: string[]; reharmonize: boolean; why: string };
  runs: Record<string, { M1: MTest; M2: { power: Record<string, number>; false_alarm: number; has_power: boolean };
    M3: MTest & { power: Record<string, number>; false_alarm: number }; M4: { block: MTest; one_month: MTest }; seam_check_passes: boolean; evaluated: boolean }> };

/** The recommendation for a purpose: among all eight series (scope 'overall', levels only) or within a series. */
export const recOf = (ev: Evaluation, p: Purpose, scope: SeriesKey | 'overall'): Rec | undefined => ev.recommendation[`${p}:${scope}`];
/** The purposes for which a statistic of a dataset is the recommended series (within its series or overall); without
 *  a statistic, those of either evaluated statistic of the dataset. */
export function recommendedFor(ev: Evaluation, ds: DatasetId, stat?: StatId) {
  return Object.entries(ev.recommendation).filter(([, r]) => r.choice && (stat ? r.choice === evalId(ds, stat) : r.choice.startsWith(`${ds}/`)))
    .map(([k, r]) => { const [p, scope] = k.split(':'); return { purpose: p as Purpose, scope: scope as SeriesKey | 'overall', stat: r.choice!.split('/')[1] as StatId }; });
}
/** A short label for a recommendation badge (withStat: name the statistic, for a dataset-level list). */
export const recLabel = (r: { purpose: Purpose; scope: string; stat?: StatId }, lang: Lang, withStat = false) =>
  `${PURPOSE_SHORT[r.purpose][lang]}${withStat && r.stat ? ` · ${r.stat}` : ''}${r.scope === 'overall' ? (lang === 'es' ? ' · entre las ocho series' : ' · among all eight series') : ''}`;
/** The C1 statistic by fifth: the seam change in units of the ordinary within-era changes (z), and whether it fails. */
export const seamByFifth = (ev: Evaluation, id: EvalId) => {
  const c1 = ev.results[id]?.C1;
  return c1 ? [1, 2, 3, 4, 5].map((q) => ({ q, z: c1.by_fifth[q].z as number, fails: !!c1.by_fifth[q].fails, change: c1.by_fifth[q].seam_median_change as number, p: c1.by_fifth[q].rank_p as number })) : [];
};
