// Build-time access to the generated web data (public/app-data/v2) and the download catalogue.
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { normAgg, type Agg, type Bands, type Core, type Meta } from '../lib/data';
import type { DS, DatasetId } from '../lib/eras';

const APP = resolve(process.cwd(), 'public/app-data/v2');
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
export const core = (k: DS) => read<Core>(`ds/${k}/core.json`);
export const agg = (k: DS): Agg => normAgg(read<any>(`ds/${k}/agg.json`));
export const bands = (k: DS) => read<Bands>(`ds/${k}/bands.json`);
export const summary = (ds: DatasetId) => read<any>(`ds/${ds}/summary.json`);
export const evaluation = () => read<any>('evaluation.json');
export const story = () => read<any>('story.json');
export const topo = () => read<any>('geo.topojson');
export const unitFile = (id: string) => read<any>(`unit/${id}.json`);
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
