// Runtime data access (browser): the web data that scripts/build_data.py writes to /app-data/v3/.
// A selection is a dataset and a statistic; each (dataset, statistic) is one file, loaded when it is picked.
import type { DatasetId, Family, Kind, SeriesKey, StatId } from './eras';
import { eraOf, isRH, YEARS } from './eras';

export type Unit = { g: string; i: string; n: string; a: string; d: number; t: string; area: number; q: number; p: string; pop24: number; popc24: number;
  c: [number, number]; b: [number, number, number, number] };
export type StatText = { name: string; short: string; desc: string; caveat: string; note?: string };
export type StatUnit = 'bright' | 'sum' | 'pc' | 'count' | 'clusters' | 'persons' | 'share' | 'ratio';
export type StatKind = 'level' | 'spread' | 'extent' | 'size' | 'inequality';
/** A zonal statistic (pipelines/registry.py STATS, with the site's descriptions from scripts/stats_text.json).
 *  rh: a link rescales it, so the reharmonized datasets carry it; shape: an inequality statistic (2.2, or the CV and the
 *  Gini), which ignores scale, so the reharmonized datasets recompute it on their images; view: its view (INEQUALITY.md);
 *  menu: in the dashboard's menu (admitted by the frozen rule, then chosen: DECISIONS D22, D47);
 *  limit: the topic of the QUALITY.md limitation behind its caveat; note: why it is left out of the menu. */
export type Stat = { id: StatId; family: Family; kind: StatKind; unit: StatUnit; scale: 'log' | 'linear'; rh: boolean; shape?: boolean; view?: string; menu: boolean; evaluated: boolean;
  series: SeriesKey[]; years: [number, number]; source: string; threshold: string; q: number; limit: string; en: StatText; es: StatText };
/** A statistic in one dataset: its column, dictionary entry, log offset and fixed colour domain (over all 33 years),
 *  and the menu rule's evidence (share of units with one value and with 0 in 2024, share missing). */
export type VarMeta = { col: string; label: string; units: string; definition: string; eps: number | null; eps_auto: number | null;
  min: number | null; max: number | null; p005: number | null; p995: number | null; one2024: number | null; zero2024: number | null; missing: number | null;
  /** the 8 inner ninths of the positive unit-years: the colour classes of a linear statistic */
  q9?: number[] | null };
export type Limit = { code: string; topic: string; title: string };
/** QUALITY.md §1: bullets, and per purpose the recommended series and this dataset's evidence for each evaluated statistic. */
export type Fitness = { bullets: string[]; rows: { purpose: string; recommended: string; evidence: Record<StatId, string> }[] };
export type DatasetMeta = { id: DatasetId; series: SeriesKey; kind: Kind; order: number; version: string; stem: string;
  title: { en: string; es: string }; stats: StatId[]; vars: Record<StatId, VarMeta>; limits: Limit[]; fitness: Fitness; cite: string;
  anomalies: Record<StatId, { rows: number; candidates: number }> };
export type Era = { id: 1 | 2; from: number; to: number; en: string; es: string };
export type SeriesMeta = { key: SeriesKey; label: string; source: string; doi: string; unit: string; unit_short: string; grid: string; pixel: string;
  seam: [number, number]; partial: number[]; step: number; eras: Era[]; lit: Record<string, number> };
/** A 1.0 dataset id's place in 2.0. */
export type V1Entry = { dataset: DatasetId; family: Family; stat: StatId; column: string };
export type Meta = { version: string; built: string; years: number[]; default: { ds: DatasetId; stat: StatId }; order: DatasetId[];
  depts: { code: number; name: string; n: number }[]; units: Unit[]; shared_names: string[];
  series: Record<SeriesKey, SeriesMeta>; stats: Record<StatId, Stat>; stat_order: StatId[]; datasets: Record<DatasetId, DatasetMeta>;
  units_text: Record<SeriesKey, Record<string, string>>; menu_rule: { year: number; max_share_one_value: number };
  v1: Record<string, V1Entry>; atlas: Record<string, { title: string; sdg: number; sign: number }> };

export type Values = (number | null)[];
export type Cube = Record<StatId, Values[]>;
type Series = Record<StatId, Values>;
export type BandRow = { year: number; p10: number | null; p25: number | null; p50: number | null; p75: number | null; p90: number | null };
/** Each unit's link of one family (reharmonized): ln factor, its sd, the common sd of its fifth, 1 if identified,
 *  and flag_rh_dark per year. */
export type Link = { ln: number[]; sd: number[]; csd: number[]; id: number[]; dark: number[][] };
/** Statistics of one dataset as units x years cubes. A reharmonized dataset adds, for every statistic a link
 *  rescales, the 95 % bounds (lo, hi: in era 1 the value x exp(-/+1.96 link_sd of its family), in era 2 the value)
 *  and each family's links. */
export type Core = { ds: DatasetId; years: number[]; stats: StatId[]; data: Cube; bands: Record<StatId, BandRow[]>; lo?: Cube; hi?: Cube;
  link?: Partial<Record<Family, Link>> };
/** Departments (by code) and Bolivia, per year, for every statistic (data/aggregates.csv). A reharmonized dataset adds
 *  lo and hi for the additive statistics (mean, PW mean, total, light per person): the envelope with every unit at the
 *  end of its 95 % interval (not a 95 % interval of the aggregate). */
export type Agg = { stats: StatId[]; dept: Record<string, Series>; nat: Series; lo?: { dept: Record<string, Series>; nat: Series }; hi?: { dept: Record<string, Series>; nat: Series } };
export type Anomalies = { stat: StatId; col: string; cols: string[]; types: string[]; windows: string[]; tags: string[]; rows: any[][] };
/** One unit: every statistic in the four datasets, census, assets, atlas, and the evaluated statistics' anomaly flags. */
export type UnitFile = { values: Record<DatasetId, Record<StatId, Values>>; census: any[]; assets: any[]; atlas: Record<string, Record<string, number | null>>;
  anomalies: Record<DatasetId, Record<StatId, { y: number; w: string; t: string; tag: string; c: number }[]>> };

const BASE = `${(import.meta as any).env?.BASE_URL?.replace(/\/?$/, '/') ?? '/'}app-data/v3/`;
export const dataUrl = (p: string) => BASE + p;
const memo = new Map<string, Promise<any>>();
export const getJSON = <T = any>(p: string): Promise<T> => {
  if (!memo.has(p)) memo.set(p, fetch(dataUrl(p)).then((r) => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }));
  return memo.get(p)!;
};
export type StatFile = { stat: StatId; col: string; data: Values[]; bands: BandRow[] };
export type AggFile = { stats: StatId[]; zones: string[]; v: Record<StatId, Record<string, Values>>; lo: Record<StatId, Record<string, Values>>; hi: Record<StatId, Record<string, Values>> };
export type LinkFile = { era1: [number, number] } & Record<Family, Link>;

export const statPath = (ds: DatasetId, stat: StatId) => `ds/${ds}/stat/${stat}.json`;
export const loadMeta = () => getJSON<Meta>('meta.json');
export const loadStatFile = (ds: DatasetId, stat: StatId) => getJSON<StatFile>(statPath(ds, stat));
export const loadLink = (ds: DatasetId) => getJSON<LinkFile>(`ds/${ds}/link.json`);
export const loadAgg = (ds: DatasetId) => getJSON<AggFile>(`ds/${ds}/agg.json`).then(normAgg);
export const loadAnomalies = (ds: DatasetId, stat: StatId) => getJSON<Anomalies>(`ds/${ds}/anomalies/${stat}.json`);
export const loadSummary = (ds: DatasetId) => getJSON<any>(`ds/${ds}/summary.json`);
export const loadEvaluation = () => getJSON<any>('evaluation.json');
export const loadBench = () => getJSON<any>('bench.json');
export const loadUnit = (ine: string) => getJSON<UnitFile>(`unit/${ine}.json`);
export const loadGeo = () => getJSON<any>('geo.topojson');

/** agg.json (zones '1'..'9' and 'BO', per statistic) as departments by code and Bolivia. */
export function normAgg(a: AggFile): Agg {
  const split = (o: Record<StatId, Record<string, Values>>) => {
    const dept: Record<string, Series> = {}, nat: Series = {};
    for (const [st, z] of Object.entries(o)) for (const [k, v] of Object.entries(z)) {
      if (k === 'BO') nat[st] = v; else (dept[k] ??= {})[st] = v;
    }
    return { dept, nat };
  };
  const v = split(a.v), has = Object.keys(a.lo ?? {}).length > 0;
  return { stats: a.stats, ...v, ...(has ? { lo: split(a.lo), hi: split(a.hi) } : {}) };
}

/** Whether a link rescales a statistic (and so whether it has an interval in a reharmonized dataset). */
export const scaled = (st: Stat | undefined) => !!st && st.rh && st.kind !== 'size';

/** A statistic's 95 % bounds in a reharmonized dataset, from its family's links: in era 1 the value x exp(-/+1.96 sd),
 *  in era 2 the value itself. build_data.py checks this formula on the panel's own bounds of the two headlines. */
export function bounds(ds: DatasetId, cube: Values[], link: Link): [Values[], Values[]] {
  const e1 = YEARS.map((y) => eraOf(ds, y) === 1);
  const b = (sgn: number) => cube.map((r, i) => r.map((v, j) => (v === null || !e1[j] ? v : v * Math.exp(sgn * 1.96 * link.sd[i]))));
  return [b(-1), b(1)];
}

/** One or more statistics of a dataset as a Core (cubes, yearly percentile bands, and for a reharmonized dataset
 *  the bounds of the scaled statistics and the links). Statistics the dataset lacks are left out. */
export async function loadCore(meta: Meta, ds: DatasetId, stats: StatId | StatId[]): Promise<Core> {
  const want = (Array.isArray(stats) ? stats : [stats]).filter((s, k, a) => a.indexOf(s) === k && meta.datasets[ds].stats.includes(s));
  const [files, L] = await Promise.all([Promise.all(want.map((s) => loadStatFile(ds, s))), isRH(ds) ? loadLink(ds) : Promise.resolve(null)]);
  const core: Core = { ds, years: meta.years, stats: want, data: {}, bands: {} };
  if (L) { core.lo = {}; core.hi = {}; core.link = { mean: L.mean, pw: L.pw }; }
  want.forEach((s, k) => {
    core.data[s] = files[k].data;
    core.bands[s] = files[k].bands;
    const st = meta.stats[s];
    if (L && scaled(st)) [core.lo![s], core.hi![s]] = bounds(ds, files[k].data, L[st.family]);
  });
  return core;
}
/** A units x years cube of one statistic of a dataset. */
export const loadCube = async (ds: DatasetId, stat: StatId) => (await loadStatFile(ds, stat)).data;
