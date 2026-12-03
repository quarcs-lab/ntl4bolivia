// Build-time access to the generated web data (public/app-data/v1) and the download catalogue.
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Agg, Core, Meta, RHSummary } from '../lib/data';
import type { DS } from '../lib/eras';

const APP = resolve(process.cwd(), 'public/app-data/v1');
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
export const core = (ds: DS) => read<Core>(`${ds}/core.json`);
export const agg = (ds: DS) => read<Agg>(`${ds}/agg.json`);
export const topo = () => read<any>('geo.topojson');
export const rhSummary = () => read<Record<'viirs_rh' | 'dmsp_rh', RHSummary>>('rh.json');
export const unitFile = (id: string) => read<any>(`unit/${id}.json`);
export const catalog = () => JSON.parse(readFileSync(resolve(process.cwd(), 'public/data/catalog.json'), 'utf8')) as { built: string; files: any[] };
export const citation = (ds: string) => {
  const p = resolve(process.cwd(), `public/data/${ds}/CITATION.cff`);
  return existsSync(p) ? readFileSync(p, 'utf8') : '';
};
