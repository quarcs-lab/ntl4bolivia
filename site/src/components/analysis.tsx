// Shared pieces of the four analysis pages (Rankings, Compare the series, Validation, Anomalies):
// data loading, the series / measure / year / department controls, and small table helpers.
import { useEffect, useState } from 'preact/hooks';
import type { ComponentChildren } from 'preact';
import { getJSON, loadMeta, type Meta, type Measure } from '../lib/data';
import { logChange } from '../lib/scales';
import { SERIES } from '../lib/palette';
import { seriesOf, editionOf, dsOf, type DS, type Edition } from '../lib/eras';
import { link } from '../lib/links';
import type { Lang } from '../lib/format';

/** Load several JSON files (paths relative to app-data/v1/); null until all have arrived. */
export function useFiles<T extends Record<string, any>>(paths: Record<keyof T, string | null>, deps: any[]): { data: T | null; err: string | null } {
  const [data, setData] = useState<T | null>(null);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    let live = true;
    setData(null);
    const keys = Object.keys(paths) as (keyof T)[];
    Promise.all(keys.map((k) => (paths[k] ? getJSON(paths[k]!) : Promise.resolve(null))))
      .then((vals) => { if (live) setData(Object.fromEntries(keys.map((k, i) => [k, vals[i]])) as T); })
      .catch((e) => live && setErr(String(e)));
    return () => { live = false; };
  }, deps);
  return { data, err };
}

export function useMeta() {
  const [meta, setMeta] = useState<Meta | null>(null);
  useEffect(() => { loadMeta().then(setMeta).catch(() => {}); }, []);
  return meta;
}

export const tr = (lang: Lang) => (en: string, es: string) => (lang === 'es' ? es : en);

/** The two series of the current edition (reharmonized or original). */
export function SeriesSwitch({ ds, set, lang }: { ds: DS; set: (d: DS) => void; lang: Lang }) {
  const ed = editionOf(ds);
  return (
    <div class="seg" role="group" aria-label={lang === 'es' ? 'Serie' : 'Series'}>
      {(['viirs', 'dmsp'] as const).map((s) => (
        <button aria-pressed={seriesOf(ds) === s} onClick={() => set(dsOf(s, ed))} class="inline-flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full" style={{ background: SERIES[s] }} />{s === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}
        </button>
      ))}
    </div>
  );
}

/** The edition tabs: the reharmonized panels (the default) and the original panels. */
/** The edition named in the page's URL: ?ed=orig opens a page on the original panels (links from the Original hub). */
export const urlEdition = (): Edition => (typeof location !== 'undefined' && new URLSearchParams(location.search).get('ed') === 'orig' ? 'orig' : 'rh');
/** Keep ?ed=orig in the URL while the original tab is open, so the view can be shared (no new history entry). */
export function syncEdition(ed: Edition) {
  if (typeof history === 'undefined') return;
  const u = new URL(location.href);
  if (ed === 'orig') u.searchParams.set('ed', 'orig'); else u.searchParams.delete('ed');
  if (u.href !== location.href) history.replaceState(history.state, '', u);
}

export function EditionTabs({ ed, set, lang }: { ed: Edition; set: (e: Edition) => void; lang: Lang }) {
  const t = tr(lang);
  return (
    <div class="tabs" role="tablist" aria-label={t('Edition', 'Edición')}>
      <button role="tab" aria-selected={ed === 'rh'} onClick={() => set('rh')}>{t('Reharmonized', 'Rearmonizados')}</button>
      <button role="tab" aria-selected={ed === 'orig'} onClick={() => set('orig')}>{t('Original panels', 'Paneles originales')}</button>
    </div>
  );
}

/** One line under the edition tabs: what the edition is, with a link to the methods or the original hub. */
export function EditionNote({ ed, lang }: { ed: Edition; lang: Lang }) {
  const t = tr(lang);
  return ed === 'rh'
    ? <p class="text-[12.5px] text-ink-3">{t('Reharmonized: both eras on one scale, so change can span 1992–2024.', 'Rearmonizados: ambas eras en una sola escala, así que el cambio puede abarcar 1992–2024.')} <a class="underline hover:text-ink" href={link('methods', lang)}>{t('How', 'Cómo')}</a></p>
    : <p class="text-[12.5px] text-sand">{t('Original panels: the published values. Their two eras do not match, so change is read within one era only.', 'Paneles originales: los valores publicados. Sus dos eras no coinciden, así que el cambio se lee solo dentro de una era.')} <a class="underline hover:text-ink" href={link('original', lang)}>{t('Why', 'Por qué')}</a></p>;
}

/** Measures of one panel, or (given a pair) the measures both panels have. */
export function MeasureSelect({ measures, ds, v, set, lang, only }: { measures: Measure[]; ds: DS | DS[]; v: string; set: (v: string) => void; lang: Lang; only?: (m: Measure) => boolean }) {
  const want = Array.isArray(ds) ? ds : [ds];
  const list = measures.filter((m) => want.every((d) => m.datasets.includes(d)) && (!only || only(m)));
  return (
    <select class="ctl" value={v} onChange={(e) => set((e.target as HTMLSelectElement).value)} aria-label={lang === 'es' ? 'Medida' : 'Measure'}>
      {list.map((m) => <option value={m.id}>{m[lang].name}</option>)}
    </select>
  );
}

export function YearSelect({ years, y, set, lang, label }: { years: number[]; y: number; set: (y: number) => void; lang: Lang; label?: string }) {
  return (
    <label class="inline-flex items-center gap-2 text-[13px] text-ink-2">{label ?? (lang === 'es' ? 'Año' : 'Year')}
      <select class="ctl" value={y} onChange={(e) => set(+(e.target as HTMLSelectElement).value)}>{years.map((x) => <option value={x}>{x}</option>)}</select>
    </label>
  );
}

export function DeptSelect({ meta, d, set, lang }: { meta: Meta; d: number; set: (d: number) => void; lang: Lang }) {
  return (
    <select class="ctl" value={d} onChange={(e) => set(+(e.target as HTMLSelectElement).value)} aria-label={lang === 'es' ? 'Departamento' : 'Department'}>
      <option value={0}>{lang === 'es' ? 'Todos los departamentos' : 'All departments'}</option>
      {meta.depts.map((x) => <option value={x.code}>{x.name}</option>)}
    </select>
  );
}

export function Card({ title, sub, children, class: cls = '' }: { title?: ComponentChildren; sub?: ComponentChildren; children: ComponentChildren; class?: string }) {
  return (
    <section class={`card p-5 min-w-0 ${cls}`}>
      {title && <h2 class="text-[16px] font-semibold">{title}{sub && <span class="text-ink-3 font-normal text-[13px]"> · {sub}</span>}</h2>}
      {children}
    </section>
  );
}

export function PageHead({ eyebrow, title, lead, children }: { eyebrow: string; title: string; lead: ComponentChildren; children?: ComponentChildren }) {
  return (
    <div class="pt-8 pb-5">
      <div class="eyebrow">{eyebrow}</div>
      <h1 class="mt-2 text-[34px] leading-[1.1] font-semibold tracking-tight [text-wrap:balance]">{title}</h1>
      <p class="mt-3 text-ink-2 max-w-[78ch]">{lead}</p>
      {children && <div class="mt-5 flex flex-wrap items-center gap-2.5">{children}</div>}
    </div>
  );
}

/** For pages computed on the original panels (validation, anomalies, the story): says so, with the way to the reharmonized ones. */
export function OriginalBanner({ lang, what }: { lang: Lang; what: [string, string] }) {
  const t = tr(lang);
  return (
    <div class="mt-6 rounded-xl border border-sand/30 bg-sand/[.06] px-4 py-2.5 text-[13px] text-ink-2 flex flex-wrap items-center gap-x-3 gap-y-1">
      <span class="chip !py-0.5 !text-sand !border-sand/40">{t('Original panels', 'Paneles originales')}</span>
      <span>{t(what[0], what[1])}</span>
      <span class="flex gap-3"><a class="text-sand hover:underline" href={link('original', lang)}>{t('About the original panels', 'Sobre los paneles originales')}</a>
        <a class="text-sand hover:underline" href={link('methods', lang)}>{t('The reharmonized panels', 'Los paneles rearmonizados')}</a></span>
    </div>
  );
}

export const Loading = ({ lang }: { lang: Lang }) => <div class="card p-10 text-center text-ink-2 animate-pulse">{lang === 'es' ? 'Cargando datos…' : 'Loading data…'}</div>;

/** Growth as a fraction, x1/x0 − 1, as on the profile pages; null unless the start is positive. */
export const growthExact = (x0: number | null | undefined, x1: number | null | undefined) =>
  x0 !== null && x0 !== undefined && x1 !== null && x1 !== undefined && Number.isFinite(x0) && Number.isFinite(x1) && x0 > 0 ? x1 / x0 - 1 : null;

/** Growth as a fraction (e^lp − 1) from log points with ε added to both ends (the dictionary's ε, or the site's 10 % of the median positive value). */
export const growth = (x0: number | null | undefined, x1: number | null | undefined, eps: number) => {
  const lp = logChange(x0 ?? null, x1 ?? null, eps);
  return lp === null || !Number.isFinite(lp) ? null : Math.expm1(lp);
};

/** Spearman rank correlation over the pairs where both values are finite. */
export function spearman(a: (number | null)[], b: (number | null)[]) {
  const pairs = a.map((x, i) => [x, b[i]] as const).filter(([x, y]) => x !== null && y !== null && Number.isFinite(x) && Number.isFinite(y as number)) as [number, number][];
  const n = pairs.length;
  if (n < 5) return { rho: null as number | null, n };
  const rk = (vals: number[]) => {
    const idx = vals.map((v, i) => [v, i] as const).sort((p, q) => p[0] - q[0]);
    const r = new Array(n).fill(0);
    for (let k = 0; k < n;) { let j = k; while (j + 1 < n && idx[j + 1][0] === idx[k][0]) j++; const avg = (k + j) / 2 + 1; for (let m = k; m <= j; m++) r[idx[m][1]] = avg; k = j + 1; }
    return r;
  };
  const ra = rk(pairs.map((p) => p[0])), rb = rk(pairs.map((p) => p[1]));
  const ma = ra.reduce((s, v) => s + v, 0) / n, mb = rb.reduce((s, v) => s + v, 0) / n;
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { sab += (ra[i] - ma) * (rb[i] - mb); saa += (ra[i] - ma) ** 2; sbb += (rb[i] - mb) ** 2; }
  return { rho: sab / Math.sqrt(saa * sbb), n };
}

/** Approximate 95% interval for a rank correlation (Fisher z with the Bonett–Wright variance). */
export function rhoCI(rho: number, n: number): [number, number] {
  const z = Math.atanh(Math.max(-0.999999, Math.min(0.999999, rho)));
  const se = Math.sqrt((1 + rho * rho / 2) / (n - 3));
  return [Math.tanh(z - 1.96 * se), Math.tanh(z + 1.96 * se)];
}

export function Th({ children, right, onClick, active }: { children: ComponentChildren; right?: boolean; onClick?: () => void; active?: boolean }) {
  return (
    <th class={`sticky top-0 bg-surface-1 py-2 px-2 font-semibold text-[12px] text-ink-3 ${right ? 'text-right' : 'text-left'}`}>
      {onClick ? <button class={`hover:text-ink ${active ? 'text-ink' : ''}`} onClick={onClick}>{children}{active ? ' ▾' : ''}</button> : children}
    </th>
  );
}
