// Build-time access to the generated web data (public/app-data/v3) and the download catalogue.
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { bounds, normAgg, scaled, type Agg, type AggFile, type Core, type LinkFile, type Meta, type StatFile, type UnitFile } from '../lib/data';
import { isRH, type DatasetId, type StatId } from '../lib/eras';
import type { MonthlyMeta } from '../lib/periods';
import type { DictFile, DictIndex } from '../lib/dictionary';

const APP = resolve(process.cwd(), 'public/app-data/v3');
const cache = new Map<string, any>();
const read = <T,>(p: string): T => {
  if (!cache.has(p)) {
    const f = resolve(APP, p);
    if (!existsSync(f)) throw new Error(`${f} is missing: run "npm run data" first`);
    cache.set(p, JSON.parse(readFileSync(f, 'utf8')));
  }
  return cache.get(p);
};
export const meta = () => read<Meta>('meta.json');
/** The two monthly datasets (2.1): app-data/v3/monthly.json. */
export const monthlyMeta = () => read<MonthlyMeta>('monthly.json');
export const statFile = (ds: DatasetId, stat: StatId) => read<StatFile>(`ds/${ds}/stat/${stat}.json`);
export const link = (ds: DatasetId) => read<LinkFile>(`ds/${ds}/link.json`);
export const agg = (ds: DatasetId): Agg => { const k = `agg:${ds}`; if (!cache.has(k)) cache.set(k, normAgg(read<AggFile>(`ds/${ds}/agg.json`))); return cache.get(k); };
/** Statistics of a dataset as a Core, as lib/data.ts loadCore gives them in the browser. */
export function core(ds: DatasetId, stats: StatId[]): Core {
  const M = meta(), want = stats.filter((s) => M.datasets[ds].stats.includes(s));
  const L = isRH(ds) ? link(ds) : null;
  const c: Core = { ds, years: M.years, stats: want, data: {}, bands: {}, ...(L ? { lo: {}, hi: {}, link: { mean: L.mean, pw: L.pw } } : {}) };
  for (const s of want) {
    const f = statFile(ds, s);
    c.data[s] = f.data; c.bands[s] = f.bands;
    if (L && scaled(M.stats[s])) [c.lo![s], c.hi![s]] = bounds(ds, f.data, L[M.stats[s].family]);
  }
  return c;
}
export const summary = (ds: DatasetId) => read<any>(`ds/${ds}/summary.json`);
export const evaluation = () => read<any>('evaluation.json');
export const story = () => read<any>('story.json');
export const topo = () => read<any>('geo.topojson');
export const unitFile = (id: string) => read<UnitFile>(`unit/${id}.json`);
/** The data dictionary (scripts/build_dictionary.py). */
export const dictIndex = () => read<DictIndex>('dict/index.json');
export const dictFile = (id: string) => read<DictFile>(`dict/${id}.json`);
export type CatalogFile = { path: string; ds: string; group: string; format: string; bytes: number; sha256: string; rows: number | null; cols: number | null;
  title: { en: string; es: string } };
export const catalog = () => {
  if (!cache.has('catalog')) cache.set('catalog', JSON.parse(readFileSync(resolve(process.cwd(), 'public/data/catalog.json'), 'utf8')));
  return cache.get('catalog') as { version: string; built: string; files: CatalogFile[] };
};
export const citation = (ds: string) => {
  const p = resolve(process.cwd(), `public/data/${ds}/CITATION.cff`);
  return existsSync(p) ? readFileSync(p, 'utf8') : '';
};
