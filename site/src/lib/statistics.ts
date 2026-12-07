// The statistics of a selection, read from meta.json: which a dataset has, the dashboard menu, the groups, units,
// number formats, log offsets and change. Pure functions of the metadata (unit-tested in scripts/tests/).
import type { Meta, Stat, VarMeta } from './data';
import { EVALUATED, HEADLINE, isRH, seriesOf, type DatasetId, type StatId } from './eras';
import { fmt, pct, type Lang } from './format';

/** The menu's groups: the area statistics by kind, the people statistics, and (all statistics only) the inequality
 *  statistics of 2.2 (every view: area, people, light per person, NLDI, spatial, settlements) and size. */
export type Group = 'level' | 'spread' | 'extent' | 'people' | 'inequality' | 'size';
export const GROUPS: Group[] = ['level', 'spread', 'extent', 'people', 'inequality', 'size'];
export const GROUP_LABEL: Record<Lang, Record<Group, string>> = {
  en: { level: 'Level of light (land pixels)', spread: 'Spread (land pixels)', extent: 'Extent of light (land pixels)', people: 'Where people live (WorldPop 2024)', inequality: 'Inequality inside the unit', size: 'Size and weights' },
  es: { level: 'Nivel de luz (píxeles de tierra)', spread: 'Dispersión (píxeles de tierra)', extent: 'Extensión de la luz (píxeles de tierra)', people: 'Donde vive la gente (WorldPop 2024)', inequality: 'Desigualdad dentro de la unidad', size: 'Tamaño y ponderaciones' },
};
export const groupOf = (st: Stat): Group =>
  (st.kind === 'size' ? 'size' : st.kind === 'inequality' ? 'inequality' : st.family === 'pw' ? 'people' : (st.kind as Group));
/** Why a statistic is missing from a reharmonized dataset. */
export const NOT_SCALED: Record<Lang, string> = {
  en: 'A link rescales light; it cannot fix counts or shares. This statistic is only in the original datasets.',
  es: 'Un enlace reescala la luz; no puede corregir conteos ni proporciones. Este estadístico solo está en los conjuntos originales.',
};

export const isEvaluated = (id: StatId) => EVALUATED.includes(id);
export const hasStat = (meta: Meta, ds: DatasetId, id: StatId) => meta.datasets[ds].stats.includes(id);
/** The column of a statistic in a dataset's files (reharmonized scaled statistics carry _rh). */
export const colOf = (meta: Meta, ds: DatasetId, id: StatId) => meta.datasets[ds].vars[id]?.col ?? id;
export const varOf = (meta: Meta, ds: DatasetId, id: StatId): VarMeta | undefined => meta.datasets[ds].vars[id];
/** A dataset's statistics, in the registry's order. */
export const statsOf = (meta: Meta, ds: DatasetId) => meta.stat_order.filter((s) => hasStat(meta, ds, s));
/** Statistics both series have (for the pages that compare them): the same kind in both. */
export const commonStats = (meta: Meta, a: DatasetId, b: DatasetId) => statsOf(meta, a).filter((s) => hasStat(meta, b, s));

export type MenuItem = { stat: Stat; enabled: boolean; reason?: string };
/** The statistics a selector offers for a dataset, grouped. The menu (all = false) holds the series' statistics of the
 *  curated menu (registry: admitted by the frozen rule, D22, and chosen, D47); all = true holds every statistic of the series. In a reharmonized dataset the statistics a link
 *  cannot rescale stay in the list, disabled, with the reason. */
export function menuOf(meta: Meta, ds: DatasetId, lang: Lang, all = false): { group: Group; items: MenuItem[] }[] {
  const s = seriesOf(ds);
  const items = meta.stat_order.map((id) => meta.stats[id]).filter((st) => st.series.includes(s) && (all || st.menu))
    .map((st) => (hasStat(meta, ds, st.id) ? { stat: st, enabled: true } : { stat: st, enabled: false, reason: NOT_SCALED[lang] }));
  return GROUPS.map((g) => ({ group: g, items: items.filter((x) => groupOf(x.stat) === g) })).filter((g) => g.items.length > 0);
}
/** The statistic to keep after a dataset switch: the same one if the dataset has it, else its family's headline. */
export const keepStat = (meta: Meta, ds: DatasetId, id: StatId): StatId =>
  hasStat(meta, ds, id) ? id : HEADLINE[meta.stats[id]?.family ?? 'mean'];
/** Whether most units share one value in the menu rule's year (the statistic says little across units). */
export const nearConstant = (meta: Meta, ds: DatasetId, id: StatId) => (varOf(meta, ds, id)?.one2024 ?? 0) >= meta.menu_rule.max_share_one_value;
/** Whether the statistic has a 95 % interval in this dataset (reharmonized, rescaled by a link; an inequality statistic is
 *  recomputed on the reharmonized images, with no interval). */
export const hasInterval = (meta: Meta, ds: DatasetId, id: StatId) => isRH(ds) && !!meta.stats[id]?.rh && meta.stats[id]?.kind !== 'size';

/** The unit of a statistic, short (axis ticks, read-outs) or long (legends, tables). Shares are shown as %. */
export function unitOf(meta: Meta, ds: DatasetId, id: StatId, lang: Lang, long = false): string {
  const st = meta.stats[id], u = meta.units_text[seriesOf(ds)];
  const es = lang === 'es';
  switch (st?.unit) {
    case 'bright': return long ? u.bright : u.bright_short;
    case 'sum': return long ? u.sum : u.sum_short;
    case 'pc': return long ? u.pc : u.pc_short;
    case 'count': return long ? (es ? 'píxeles' : 'pixels') : 'px';
    case 'clusters': return es ? 'grupos' : 'clusters';
    case 'persons': return es ? 'personas' : 'people';
    case 'share': return long ? (es ? 'proporción (%)' : 'share (%)') : '%';
    default: return long ? (es ? 'sin unidades' : 'unitless') : '';
  }
}
/** A value of a statistic, formatted for its unit: shares as %, the rest with the unit (unless unit = false). */
export function fmtStat(meta: Meta, ds: DatasetId, id: StatId, v: number | null | undefined, lang: Lang, unit = true): string {
  const st = meta.stats[id];
  if (st?.unit === 'share') return pct(v, lang, 1);
  const s = fmt(v, lang), u = unit ? unitOf(meta, ds, id, lang) : '';
  return u && s !== '—' ? `${s} ${u}` : s;
}
/** The statistic's label in a language: its name (long = true) or short name. */
export const statName = (meta: Meta, id: StatId, lang: Lang, short = false) => {
  const t = meta.stats[id]?.[lang];
  return t ? (short ? t.short : t.name) : id;
};
/** The log offset of a statistic in a dataset: the anomaly notebook's (evaluated statistics), else 10 % of the
 *  median positive value over the 33 years. */
export const epsOf = (vm: VarMeta | undefined) => vm?.eps ?? vm?.eps_auto ?? 1e-3;

/** How change is read: a ratio (growth, x1/x0 - 1) for statistics on a log scale; a difference for shares and the
 *  Gini (percentage points for shares). */
export const changeKind = (meta: Meta, id: StatId): 'ratio' | 'diff' => (meta.stats[id]?.scale === 'linear' ? 'diff' : 'ratio');
export function fmtDiff(meta: Meta, id: StatId, d: number | null | undefined, lang: Lang) {
  if (d === null || d === undefined || !Number.isFinite(d)) return '—';
  const sgn = d > 0 ? '+' : d < 0 ? '−' : '';
  return meta.stats[id]?.unit === 'share' ? `${sgn}${fmt(Math.abs(d) * 100, lang)} ${lang === 'es' ? 'pp' : 'pp'}` : `${sgn}${fmt(Math.abs(d), lang)}`;
}
/** Exact change from x0 to x1: growth (x1/x0 - 1, none from 0) for a statistic read as a ratio, the difference for
 *  shares and the Gini. */
export function changeExact(meta: Meta, id: StatId, x0: number | null | undefined, x1: number | null | undefined): number | null {
  if (x0 === null || x0 === undefined || x1 === null || x1 === undefined || !Number.isFinite(x0) || !Number.isFinite(x1)) return null;
  if (changeKind(meta, id) === 'diff') return x1 - x0;
  return x0 > 0 ? x1 / x0 - 1 : null;
}
/** A change as changeExact gives it: a signed percentage, or a signed difference (percentage points for shares). */
export const fmtChange = (meta: Meta, id: StatId, c: number | null | undefined, lang: Lang) =>
  changeKind(meta, id) === 'diff' ? fmtDiff(meta, id, c, lang) : c === null || c === undefined || !Number.isFinite(c) ? '—' : `${c > 0 ? '+' : ''}${pct(c, lang, Math.abs(c) < 0.1 ? 1 : 0)}`;
