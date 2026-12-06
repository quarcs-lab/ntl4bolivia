// The monthly datasets (2.1): their ids, the 393 months, the eras by month, the seam and step months, and the web data
// that scripts/build_monthly_data.py writes (app-data/v3/monthly.json and ds/<monthly id>/…). Kept apart from eras.ts,
// whose rules (and tests) are the annual datasets'. The values mirror pipelines/registry.py MSERIES.
import type { DatasetId, Family, StatId } from './eras';
import { getJSON, type BandRow, type VarMeta } from './data';

export type MonthlyId = 'viirs-like-monthly-original' | 'viirs-like-monthly-reharmonized';
export const MONTHLY: MonthlyId[] = ['viirs-like-monthly-original', 'viirs-like-monthly-reharmonized'];
export const DEFAULT_MDS: MonthlyId = 'viirs-like-monthly-original';
export const isMonthly = (k: unknown): k is MonthlyId => (MONTHLY as unknown[]).includes(k);
export const isMRH = (d: MonthlyId) => d === 'viirs-like-monthly-reharmonized';
/** The annual dataset of the same kind (its statistics' units and dictionary words are the VIIRS-like series'). */
export const annualOf = (d: MonthlyId): DatasetId => (isMRH(d) ? 'viirs-like-reharmonized' : 'viirs-like-original');
export const monthlyOf = (d: DatasetId): MonthlyId | null =>
  d === 'viirs-like-original' ? 'viirs-like-monthly-original' : d === 'viirs-like-reharmonized' ? 'viirs-like-monthly-reharmonized' : null;

/** The months, 1992-04 … 2024-12 (393). */
export const PERIODS: string[] = (() => {
  const out: string[] = [];
  for (let y = 1992; y <= 2024; y++) for (let m = y === 1992 ? 4 : 1; m <= 12; m++) out.push(`${y}-${String(m).padStart(2, '0')}`);
  return out;
})();
export const SEAM_M: [string, string] = ['2012-03', '2012-04'];
export const STEP_M = '2017-01';
export const VIIRS_2012: [string, string] = ['2012-04', '2012-12'];
/** The full years of each era, over which a seasonal profile is read (1992 has nine months; 2012 is split). */
export const FULL_YEARS: Record<1 | 2, [number, number]> = { 1: [1993, 2011], 2: [2013, 2024] };

export const periodIndex = (p: string) => PERIODS.indexOf(p);
export const yearOf = (p: string) => +p.slice(0, 4);
export const monthOf = (p: string) => +p.slice(5, 7);
/** Era 1 (reconstructed from DMSP) to 2012-03, era 2 (VIIRS) from 2012-04. */
export const eraOfP = (p: string): 1 | 2 => (p <= SEAM_M[0] ? 1 : 2);
/** A month as a point on a time axis: its middle, in years (1992-04 → 1992.29). */
export const tOf = (p: string) => yearOf(p) + (monthOf(p) - 0.5) / 12;
/** The time of the seam and of the 2017 step on that axis (between two months). */
export const T_SEAM = 2012 + 3 / 12;
export const T_STEP = 2017;

const MONTH_NAMES = {
  en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
  es: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
};
export const monthName = (m: number, lang: 'en' | 'es', short = false) => {
  const n = MONTH_NAMES[lang][m - 1];
  return short ? n.slice(0, 3).replace(/^./, (c) => c.toUpperCase()) : n;
};
/** "December 2024" / "diciembre de 2024". */
export const periodLabel = (p: string, lang: 'en' | 'es', short = false) =>
  short ? `${monthName(monthOf(p), lang, true)} ${yearOf(p)}` : lang === 'es' ? `${monthName(monthOf(p), 'es')} de ${yearOf(p)}` : `${monthName(monthOf(p), 'en')} ${yearOf(p)}`;

/** monthly.json: the two monthly datasets and the rules of their months. */
export type MonthlyDatasetMeta = { id: MonthlyId; kind: 'original' | 'reharmonized'; order: number; version: string; stem: string;
  title: { en: string; es: string }; annual: DatasetId; twin: MonthlyId; stats: StatId[]; all_stats: string[]; vars: Record<StatId, VarMeta>;
  limits: { code: string; title: string }[]; cite: string; rows: number; flag_counts: Record<string, number> };
export type MonthlyMeta = { version: string; periods: string[]; years: number[]; order: MonthlyId[]; default: { ds: MonthlyId; stat: StatId };
  seam: [string, string]; step: string; viirs2012: [string, string]; eras: { id: 1 | 2; from: string; to: string; en: string; es: string }[];
  full_years: Record<'1' | '2', [number, number]>; flags: string[]; menu: StatId[]; datasets: Record<MonthlyId, MonthlyDatasetMeta> };
/** One statistic of a monthly dataset: units × months, and the percentile bands of the units per month. */
export type MStatFile = { stat: StatId; col: string; data: (number | null)[][]; bands: Record<'p10' | 'p25' | 'p50' | 'p75' | 'p90', (number | null)[]> };
/** Departments ('1'..'9') and Bolivia ('BO') per month: values, the reharmonized envelope, and the shares of lit land
 *  with no observation and in a fire. */
export type MAggFile = { stats: StatId[]; zones: string[]; v: Record<StatId, Record<string, (number | null)[]>>;
  lo: Record<StatId, Record<string, (number | null)[]>>; hi: Record<StatId, Record<string, (number | null)[]>>;
  shares: Record<string, Record<string, (number | null)[]>> };
/** Each unit's flagged months (indices into PERIODS), per flag. */
export type MFlagsFile = { flags: string[]; units: Record<string, number[][]> };
/** The reharmonized links of the monthly dataset (one per unit and family). */
export type MLinkFile = { era1: [string, string] } & Record<Family, { ln: number[]; sd: number[]; csd: number[]; id: number[] }>;

export const loadMonthlyMeta = () => getJSON<MonthlyMeta>('monthly.json');
export const mStatPath = (d: MonthlyId, s: StatId) => `ds/${d}/stat/${s}.json`;
export const loadMStat = (d: MonthlyId, s: StatId) => getJSON<MStatFile>(mStatPath(d, s));
export const loadMAgg = (d: MonthlyId) => getJSON<MAggFile>(`ds/${d}/agg.json`);
export const loadMFlags = (d: MonthlyId) => getJSON<MFlagsFile>(`ds/${d}/flags.json`);
export const loadMLink = (d: MonthlyId) => getJSON<MLinkFile>(`ds/${d}/link.json`);
/** The bands of a monthly statistic as rows (the annual charts' shape), one per month. */
export const bandRows = (f: MStatFile): (BandRow & { t: number; p: string })[] =>
  PERIODS.map((p, j) => ({ year: yearOf(p), t: tOf(p), p, p10: f.bands.p10[j], p25: f.bands.p25[j], p50: f.bands.p50[j], p75: f.bands.p75[j], p90: f.bands.p90[j] }));

/** A month's 95 % bounds in the reharmonized dataset: in era 1 the value × exp(∓1.96 sd of the unit's link), in era 2
 *  the value itself (build_monthly_data.py checks the panel's own bounds of the two headlines against this). */
export function mBounds(values: (number | null)[], sd: number): [(number | null)[], (number | null)[]] {
  const b = (sgn: number) => values.map((v, j) => (v === null || eraOfP(PERIODS[j]) === 2 ? v : v * Math.exp(sgn * 1.96 * sd)));
  return [b(-1), b(1)];
}

/** The typical month of each era: over the era's full years, the median across years of each month's value over the
 *  year's 12-month mean (a ratio, shown as a % deviation), or minus it (a difference) for shares and the Gini. A year
 *  whose mean is 0 (or whose months are missing) is left out of a ratio profile. */
export function seasonal(values: (number | null)[], ratio: boolean): Record<1 | 2, { m: number; v: number | null; n: number }[]> {
  const out = {} as Record<1 | 2, { m: number; v: number | null; n: number }[]>;
  for (const e of [1, 2] as const) {
    const [y0, y1] = FULL_YEARS[e];
    const cols: number[][] = Array.from({ length: 12 }, () => []);
    for (let y = y0; y <= y1; y++) {
      const j0 = periodIndex(`${y}-01`);
      const row = values.slice(j0, j0 + 12);
      if (row.length < 12 || row.some((v) => v === null || !Number.isFinite(v as number))) continue;
      const mean = (row as number[]).reduce((a, b) => a + b, 0) / 12;
      if (ratio && !(mean > 0)) continue;
      row.forEach((v, k) => cols[k].push(ratio ? (v as number) / mean - 1 : (v as number) - mean));
    }
    out[e] = cols.map((c, k) => {
      const s = [...c].sort((a, b) => a - b), n = s.length;
      return { m: k + 1, n, v: n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : null };
    });
  }
  return out;
}
