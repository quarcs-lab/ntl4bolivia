export type Lang = 'en' | 'es';
const cache = new Map<string, Intl.NumberFormat>();
const nf = (lang: Lang, o: Intl.NumberFormatOptions) => {
  const k = lang + JSON.stringify(o);
  if (!cache.has(k)) cache.set(k, new Intl.NumberFormat(lang === 'es' ? 'es-BO' : 'en-US', o));
  return cache.get(k)!;
};
/** Compact, honest number: 3 significant digits below 1,000, grouped integers above. */
export function fmt(v: number | null | undefined, lang: Lang = 'en', unit?: string): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—';
  const a = Math.abs(v);
  const s = a >= 1000 ? nf(lang, { maximumFractionDigits: 0 }).format(v)
    : a >= 100 ? nf(lang, { maximumFractionDigits: 1 }).format(v)
    : a === 0 ? '0' : nf(lang, { maximumSignificantDigits: 3 }).format(v);
  return unit ? `${s} ${unit}` : s;
}
export const pct = (v: number | null | undefined, lang: Lang = 'en', digits = 1) =>
  v === null || v === undefined || Number.isNaN(v) ? '—' : nf(lang, { style: 'percent', maximumFractionDigits: digits }).format(v);
export const signedPct = (v: number | null | undefined, lang: Lang = 'en') =>
  v === null || v === undefined || Number.isNaN(v) ? '—' : (v > 0 ? '+' : '') + pct(v, lang, Math.abs(v) < 0.1 ? 1 : 0);
export const int = (v: number, lang: Lang = 'en') => nf(lang, { maximumFractionDigits: 0 }).format(v);
export const bytes = (b: number, lang: Lang = 'en') =>
  b >= 1e6 ? `${nf(lang, { maximumFractionDigits: 1 }).format(b / 1e6)} MB` : `${nf(lang, { maximumFractionDigits: 0 }).format(Math.max(1, b / 1e3))} KB`;
/** Strip accents for search. */
export const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
