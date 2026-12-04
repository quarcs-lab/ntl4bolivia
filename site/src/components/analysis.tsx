// Shared pieces of the analysis pages (Rankings, Compare the series, Validation, Anomalies, Explorer):
// data loading, the dataset / measure / year / department controls, and small table helpers.
import { useEffect, useState } from 'preact/hooks';
import type { ComponentChildren } from 'preact';
import { getJSON, loadMeta, measuresFor, type Meta, type Measure } from '../lib/data';
import { logChange } from '../lib/scales';
import { SERIES } from '../lib/palette';
import { DATASETS, DEFAULT_DS, dsOf, isDataset, isRH, kindOf, seriesOf, weightOf, type DatasetId, type Kind, type SeriesKey, type Weight } from '../lib/eras';
import { link } from '../lib/links';
import { t as ui } from '../i18n/ui';
import type { Lang } from '../lib/format';

/** Load several JSON files (paths relative to app-data/v2/); null until all have arrived. */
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

/** The dataset named in the page's URL (?ds=…), or the default. */
export const urlDS = (fallback: DatasetId = DEFAULT_DS): DatasetId => {
  if (typeof location === 'undefined') return fallback;
  const q = new URLSearchParams(location.search).get('ds');
  return q && isDataset(q) ? q : fallback;
};
/** Keep ?ds= in the URL, so the view can be shared (no new history entry); the default is left out. */
export function syncDS(ds: DatasetId, fallback: DatasetId = DEFAULT_DS) {
  if (typeof history === 'undefined') return;
  const u = new URL(location.href);
  if (ds === fallback) u.searchParams.delete('ds'); else u.searchParams.set('ds', ds);
  if (u.href !== location.href) history.replaceState(history.state, '', u);
}
/** A dataset state that starts from the URL and writes itself back to it. */
export function useDS(fallback: DatasetId = DEFAULT_DS): [DatasetId, (d: DatasetId) => void] {
  const [ds, setDs] = useState<DatasetId>(() => urlDS(fallback));
  useEffect(() => { syncDS(ds, fallback); }, [ds]);
  return [ds, setDs];
}

function Seg<T extends string>({ label, value, options, set }: { label: string; value: T; options: [T, ComponentChildren][]; set: (v: T) => void }) {
  return (
    <div class="seg" role="group" aria-label={label}>
      {options.map(([v, l]) => <button aria-pressed={value === v} onClick={() => set(v)} class="inline-flex items-center gap-1.5">{l}</button>)}
    </div>
  );
}

/** The dataset switch: series x kind x weight (eight datasets). `series` fixes the series (the switch then
 *  shows kind and weight only); `noSeries` hides the series control for pages that show both series. */
export function DatasetSwitch({ ds, set, lang, series, noSeries }: { ds: DatasetId; set: (d: DatasetId) => void; lang: Lang; series?: SeriesKey; noSeries?: boolean }) {
  const s = ui(lang);
  const S = series ?? seriesOf(ds), K = kindOf(ds), W = weightOf(ds);
  return (
    <div class="flex flex-wrap items-center gap-2" role="group" aria-label={s.dataset}>
      {!series && !noSeries && <Seg label={s.series} value={S} set={(v) => set(dsOf(v, K, W))}
        options={(['viirs-like', 'dmsp-like'] as SeriesKey[]).map((k) => [k, <><span class="w-2 h-2 rounded-full" style={{ background: SERIES[k] }} />{s.ds[k]}</>])} />}
      <Seg label={lang === 'es' ? 'Tipo' : 'Kind'} value={K} set={(v) => set(dsOf(S, v, W))}
        options={(['original', 'reharmonized'] as Kind[]).map((k) => [k, s.kind[k]])} />
      <Seg label={lang === 'es' ? 'Ponderación' : 'Weight'} value={W} set={(v) => set(dsOf(S, K, v))}
        options={(['mean', 'pw'] as Weight[]).map((k) => [k, s.weight[k]])} />
    </div>
  );
}

/** The dataset's id as a chip, linking to its data page. */
export const DatasetChip = ({ ds, lang }: { ds: DatasetId; lang: Lang }) => (
  <a href={link('data', lang, ds)} class="chip !text-[12px] font-mono hover:!text-ink" title={lang === 'es' ? 'Página del conjunto de datos' : 'The dataset’s page'}>{ds}</a>
);

/** One line under the switch: what the dataset is, and what it allows. */
export function DatasetNote({ ds, lang }: { ds: DatasetId; lang: Lang }) {
  const s = ui(lang), t = tr(lang);
  return (
    <p class={`text-[12.5px] ${isRH(ds) ? 'text-ink-3' : 'text-sand'}`}>
      {isRH(ds) ? s.rh.rhNote : s.rh.origNote}{' '}
      <a class="underline hover:text-ink" href={link(isRH(ds) ? 'methods' : 'evaluation', lang)}>{isRH(ds) ? t('How', 'Cómo') : t('Which dataset for what', 'Qué conjunto para qué')}</a>
    </p>
  );
}

/** The measures that can be shown with a dataset: its own first, then its series' auxiliaries. */
export function MeasureSelect({ meta, ds, v, set, lang, only }: { meta: Meta; ds: DatasetId; v: string; set: (v: string) => void; lang: Lang; only?: (m: Measure) => boolean }) {
  const list = measuresFor(meta, ds).filter((m) => !only || only(m));
  const own = list.filter((m) => m.panels.includes(ds)), aux = list.filter((m) => !m.panels.includes(ds));
  return (
    <select class="ctl" value={v} onChange={(e) => set((e.target as HTMLSelectElement).value)} aria-label={lang === 'es' ? 'Medida' : 'Measure'}>
      <optgroup label={lang === 'es' ? 'Medida del conjunto' : 'The dataset’s measure'}>{own.map((m) => <option value={m.id}>{m[lang].name}</option>)}</optgroup>
      {aux.length > 0 && <optgroup label={ui(lang).aux}>{aux.map((m) => <option value={m.id}>{m[lang].name}</option>)}</optgroup>}
    </select>
  );
}
/** The measure to show after a dataset switch: v if the new dataset has it, else the dataset's own measure. */
export const keepMeasure = (meta: Meta, ds: DatasetId, v: string) => (measuresFor(meta, ds).some((m) => m.id === v) ? v : meta.datasets[ds].measure);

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
