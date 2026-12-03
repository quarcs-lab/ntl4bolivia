// Runtime data access (browser). The base is the site's /app-data/v1/ on the web build and a
// relative path in the claude.ai preview; both set it through setDataBase().
import type { DS } from './eras';
export type Unit = { g: string; i: string; n: string; a: string; d: number; t: string; area: number; pop24: number; popc24: number; c: [number, number]; b: [number, number, number, number] };
export type Measure = { id: string; datasets: DS[]; unit: string; scale: 'log' | 'linear'; default?: boolean; context?: boolean; derived?: string;
  en: { name: string; short: string; desc: string; caveat: string }; es: { name: string; short: string; desc: string; caveat: string }; quality: Partial<Record<DS, string>> };
export type VarMeta = { label: string; units: string; formula: string; notes: string; eps: number | null; eps_auto: number | null; min: number; max: number; p005: number; p995: number };
export type DatasetMeta = { slug: string; label: string; units: string; grid_m: number; eras: { id: number; from: number; to: number; en: string; es: string; badge: string }[];
  seam: [number, number]; step: number | null; partial: number[]; source: string; source_doi: string; data_doi: string; curated: string[]; vars: Record<string, VarMeta>; shortlist: number;
  rh?: boolean; series?: 'viirs' | 'dmsp'; version?: string };
export type Meta = { version: Record<DS, string>; built: string; years: number[]; depts: { code: number; name: string; n: number }[]; units: Unit[];
  datasets: Record<DS, DatasetMeta>; units_text: Record<DS, Record<string, string>>; measures: Measure[]; shared_names: string[];
  atlas: Record<string, { title: string; sdg: number; sign: number }> };
type Cube = Record<string, (number | null)[][]>;
type Series = Record<string, (number | null)[]>;
/** Reharmonized panels add 95 % bounds (lo, hi: equal to the value where the link does not apply) and each
 *  unit's links: [ln factor, sd, weight of its own estimate, 1 if the prior stands in], for sum and PW. */
export type Core = { years: number[]; vars: string[]; data: Cube; lo?: Cube; hi?: Cube; link?: { sum: number[][]; pw: number[][] } };
export type Agg = { vars: string[]; dept: Record<string, Series>; nat: Series;
  lo?: { dept: Record<string, Series>; nat: Series }; hi?: { dept: Record<string, Series>; nat: Series };
  miss?: { dept: Record<string, { sum: number[]; pw: number[] }>; nat: { sum: number[]; pw: number[] } } };
/** The reharmonization summary (rh.json): seam tests by fifth, the README status table, national series. */
export type Fifth = { q: number; change: number | null; lo: number | null; hi: number | null; passed: boolean | null; n: number };
export type Nat = { value: number; lo: number; hi: number; passed: boolean };
export type RHSummary = { version: string; slug: string; seam: [number, number]; window: [number, number];
  seam_tests: Record<'sum' | 'pw', { raw: Fifth[]; rh: Fifth[]; gradient: [number, number];
    /** national change across the seam window, published then reharmonized (total light only) */
    national?: [Nat, Nat] }>; status: [string, string][]; tests: Record<string, boolean | null>;
  test_group: Record<string, 'published' | 'method' | 'alternative'>;
  national: { published: number[]; rh: number[]; lo: number[]; hi: number[] }; missing: { sum: number; pw: number };
  links: Record<'sum' | 'pw', Record<string, number>> };

let BASE = (typeof window !== 'undefined' && (window as any).__NTL_DATA__) || `${import.meta.env.BASE_URL.replace(/\/?$/, '/')}app-data/v1/`;
export const setDataBase = (b: string) => { BASE = b; };
export const dataUrl = (p: string) => BASE + p;
const memo = new Map<string, Promise<any>>();
export const getJSON = <T = any>(p: string): Promise<T> => {
  if (!memo.has(p)) memo.set(p, fetch(dataUrl(p)).then((r) => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }));
  return memo.get(p)!;
};
export const loadMeta = () => getJSON<Meta>('meta.json');
export const loadCore = (ds: DS) => getJSON<Core>(`${ds}/core.json`);
export const loadAgg = (ds: DS) => getJSON<Agg>(`${ds}/agg.json`);
export const loadVar = (ds: DS, v: string) => getJSON<{ var: string; data: (number | null)[][] }>(`${ds}/var/${v}.json`);
export const loadGeo = () => getJSON<any>('geo.topojson');
export const loadRH = () => getJSON<Record<'viirs_rh' | 'dmsp_rh', RHSummary>>('rh.json');
export const unitUnits = (meta: Meta, ds: DS, m: Measure) => m.unit === 'share' ? '' : m.unit === 'persons' ? '' : meta.units_text[ds][m.unit === 'bright' ? 'bright_short' : m.unit] || '';
