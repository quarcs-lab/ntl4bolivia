// Runtime data access (browser): the web data that scripts/build_data.py writes to /app-data/v2/.
import type { DS, DatasetId, SeriesKey, Kind, Weight } from './eras';
import { seriesOf } from './eras';

export type Unit = { g: string; i: string; n: string; a: string; d: number; t: string; area: number; q: number; p: string; pop24: number; popc24: number;
  c: [number, number]; b: [number, number, number, number] };
type Text = { name: string; short: string; desc: string; caveat: string };
/** A measure the site shows: the dataset's own (panels = dataset ids) or a series auxiliary (panels = series keys). */
export type Measure = { id: string; panels: DS[]; unit: string; scale: 'log' | 'linear'; default?: boolean; context?: boolean; derived?: string;
  limit: string; en: Text; es: Text };
export type VarMeta = { label: string; units: string; definition: string; eps: number | null; eps_auto: number | null; min: number | null; max: number | null;
  p005: number | null; p995: number | null; lo_hi?: boolean };
export type Limit = { code: string; topic: string; title: string };
export type Fitness = { lead: string; rows: { purpose: string; recommended: string; statistic: string }[] };
export type DatasetMeta = { id: DatasetId; series: SeriesKey; kind: Kind; weight: Weight; order: number; measure: string; version: string; stem: string;
  title: { en: string; es: string }; curated: string[]; vars: Record<string, VarMeta>; limits: Limit[]; fitness: Fitness; cite: string;
  anomalies: { rows: number; candidates: number } };
export type Era = { id: 1 | 2; from: number; to: number; en: string; es: string };
export type SeriesMeta = { key: SeriesKey; label: string; source: string; doi: string; unit: string; unit_short: string; grid: string; pixel: string;
  seam: [number, number]; partial: number[]; step: number; eras: Era[]; lit: Record<string, number>; curated: string[]; vars: Record<string, VarMeta> };
export type Meta = { version: string; built: string; years: number[]; default: DatasetId; order: DatasetId[];
  depts: { code: number; name: string; n: number }[]; units: Unit[]; shared_names: string[];
  series: Record<SeriesKey, SeriesMeta>; datasets: Record<DatasetId, DatasetMeta>; measures: Measure[];
  units_text: Record<SeriesKey, Record<string, string>>; atlas: Record<string, { title: string; sdg: number; sign: number }> };
export type Cube = Record<string, (number | null)[][]>;
type Series = Record<string, (number | null)[]>;
/** A panel's cubes (units x years). A reharmonized dataset adds its measure's 95 % bounds (lo, hi) and each
 *  unit's link: ln factor, its sd, the common sd of its fifth, 1 if identified; and flag_rh_dark per year. */
export type Core = { years: number[]; vars: string[]; data: Cube; lo?: Cube; hi?: Cube;
  link?: { ln: number[]; sd: number[]; csd: number[]; id: number[]; dark: number[][] } };
/** Departments (by code) and Bolivia, per year. A reharmonized dataset adds lo and hi to each: the envelope with
 *  every unit at the end of its 95 % interval (not a 95 % interval of the aggregate). The file keeps them under
 *  g: {code | nat}; normAgg splits them. */
export type Agg = { vars: string[]; weight?: string; dept: Record<string, Series>; nat: Series };
export const normAgg = (a: any): Agg => {
  if (!a.g) return a;
  const { g, ...rest } = a;
  return { ...rest, dept: Object.fromEntries(Object.entries(g).filter(([k]) => k !== 'nat')) as Record<string, Series>, nat: g.nat };
};
export type Bands = Record<string, { year: number; p10: number | null; p25: number | null; p50: number | null; p75: number | null; p90: number | null }[]>;
export type Anomalies = { measure: string; cols: string[]; types: string[]; windows: string[]; tags: string[]; rows: any[][] };

const BASE = `${import.meta.env.BASE_URL.replace(/\/?$/, '/')}app-data/v2/`;
export const dataUrl = (p: string) => BASE + p;
const memo = new Map<string, Promise<any>>();
export const getJSON = <T = any>(p: string): Promise<T> => {
  if (!memo.has(p)) memo.set(p, fetch(dataUrl(p)).then((r) => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }));
  return memo.get(p)!;
};
export const loadMeta = () => getJSON<Meta>('meta.json');
export const loadCore = (k: DS) => getJSON<Core>(`ds/${k}/core.json`);
export const loadAgg = (k: DS) => getJSON<any>(`ds/${k}/agg.json`).then(normAgg);
export const loadBands = (k: DS) => getJSON<Bands>(`ds/${k}/bands.json`);
export const loadVar = (ds: DatasetId, v: string) => getJSON<{ var: string; data: (number | null)[][] }>(`ds/${ds}/var/${v}.json`);
export const loadAnomalies = (ds: DatasetId) => getJSON<Anomalies>(`ds/${ds}/anomalies.json`);
export const loadSummary = (ds: DatasetId) => getJSON<any>(`ds/${ds}/summary.json`);
export const loadEvaluation = () => getJSON<any>('evaluation.json');
export const loadBench = () => getJSON<any>('bench.json');
export const loadUnit = (ine: string) => getJSON<any>(`unit/${ine}.json`);
export const loadGeo = () => getJSON<any>('geo.topojson');

/** The measures that can be shown with a dataset: its own, then its series' auxiliaries. */
export const measuresFor = (meta: Meta, ds: DatasetId) =>
  meta.measures.filter((m) => m.panels.includes(ds) || m.panels.includes(seriesOf(ds)));
/** Where a measure shown with dataset ds lives: the dataset itself, or its series' auxiliaries. */
export const panelOf = (meta: Meta, ds: DatasetId, v: string): DS => (meta.series[seriesOf(ds)].curated.includes(v) && meta.datasets[ds].measure !== v ? seriesOf(ds) : ds);
export const varMeta = (meta: Meta, ds: DatasetId, v: string): VarMeta | undefined => meta.datasets[ds].vars[v] ?? meta.series[seriesOf(ds)].vars[v];
/** A units x years cube of variable v, as shown with dataset ds (its measure, an auxiliary or another panel column). */
export async function loadCube(meta: Meta, ds: DatasetId, v: string) {
  const k = panelOf(meta, ds, v);
  const c = await loadCore(k);
  if (c.data[v]) return c.data[v];
  return (await loadVar(ds, v)).data;
}
export const unitUnits = (meta: Meta, ds: DS, m: Measure) => (m.unit === 'share' || m.unit === 'persons' ? '' :
  meta.units_text[seriesOf(ds)][m.unit === 'bright' ? 'bright_short' : m.unit] || '');
/** The QUALITY.md limitation of a dataset on a topic: its L-code and heading. */
export const limitOf = (meta: Meta, ds: DatasetId, topic: string) => meta.datasets[ds].limits.find((l) => l.topic === topic);
/** The log offset of a variable: the dataset's (anomaly notebook), else 10 % of the median positive value. */
export const epsOf = (vm: VarMeta | undefined) => vm?.eps ?? vm?.eps_auto ?? 1e-3;
