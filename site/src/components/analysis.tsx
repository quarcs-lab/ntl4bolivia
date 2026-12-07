// Shared pieces of the analysis pages (Rankings, Compare the series, Validation, Anomalies, Explorer):
// data loading, the dataset / statistic / year / department controls, and small table helpers.
import { useEffect, useState } from 'preact/hooks';
import type { ComponentChildren } from 'preact';
import { getJSON, loadMeta, type Meta } from '../lib/data';
import { GROUP_LABEL, NOT_SCALED, hasStat, isEvaluated, keepStat, menuOf, nearConstant, statName } from '../lib/statistics';
import { logChange } from '../lib/scales';
import { SERIES } from '../lib/palette';
import { DEFAULT_DS, DEFAULT_STAT, KINDS, SERIES_KEYS, dsOf, isDataset, isRH, kindOf, originalOf, seriesOf, type DatasetId, type SeriesKey, type StatId } from '../lib/eras';
import { link, linkQ } from '../lib/links';
import { t as ui } from '../i18n/ui';
import type { Lang } from '../lib/format';

/** Load several JSON files (paths relative to app-data/v3/); null until all have arrived. */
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

/** A 1.0 dataset id in an old shared link (?ds=viirs-like-original-mean) as its 2.0 dataset and statistic. */
export function fromV1(q: string | null): Sel | null {
  const m = q?.match(/^((?:viirs|dmsp)-like-(?:original|reharmonized))-(mean|pw)$/);
  return m && isDataset(m[1]) ? { ds: m[1], stat: m[2] === 'pw' ? 'ntl_pw' : 'ntl_mean' } : null;
}
export type Sel = { ds: DatasetId; stat: StatId };
export const DEFAULT_SEL: Sel = { ds: DEFAULT_DS, stat: DEFAULT_STAT };
/** The dataset and statistic named in the page's URL (?ds=…&stat=…), or the fallback. A 1.0 id maps to its 2.0 pair. */
export function urlSel(fallback: Sel = DEFAULT_SEL): Sel {
  if (typeof location === 'undefined') return fallback;
  const q = new URLSearchParams(location.search);
  const v1 = fromV1(q.get('ds'));
  if (v1) return v1;
  const ds = q.get('ds'), stat = q.get('stat');
  return { ds: ds && isDataset(ds) ? ds : fallback.ds, stat: stat && /^[a-z0-9_]+$/.test(stat) ? stat : fallback.stat };
}
export const urlDS = (fallback: DatasetId = DEFAULT_DS): DatasetId => urlSel({ ds: fallback, stat: DEFAULT_STAT }).ds;
/** Keep ?ds= and ?stat= in the URL, so the view can be shared (no new history entry); defaults are left out. */
export function syncSel(sel: Partial<Sel>, fallback: Sel = DEFAULT_SEL) {
  if (typeof history === 'undefined') return;
  const u = new URL(location.href);
  for (const k of ['ds', 'stat'] as const) {
    const v = sel[k];
    if (v === undefined || v === fallback[k]) u.searchParams.delete(k); else u.searchParams.set(k, v);
  }
  if (u.href !== location.href) history.replaceState(history.state, '', u);
}
/** A dataset state that starts from the URL and writes itself back to it (pages without a statistic choice). */
export function useDS(fallback: DatasetId = DEFAULT_DS): [DatasetId, (d: DatasetId) => void] {
  const [ds, setDs] = useState<DatasetId>(() => urlDS(fallback));
  useEffect(() => { syncSel({ ds }, { ...DEFAULT_SEL, ds: fallback }); }, [ds]);
  return [ds, setDs];
}
/** A dataset-and-statistic state that starts from the URL and writes itself back to it. Once the metadata has arrived,
 *  a statistic the dataset lacks (or that `only` refuses) becomes its family's headline. */
export function useSel(meta: Meta | null, fallback: Sel = DEFAULT_SEL, only?: (id: StatId) => boolean): [Sel, (s: Partial<Sel>) => void] {
  const [sel, setSel] = useState<Sel>(() => urlSel(fallback));
  const ok = (m: Meta, x: Sel) => hasStat(m, x.ds, x.stat) && (!only || only(x.stat));
  const fix = (m: Meta, x: Sel): Sel => (ok(m, x) ? x : { ds: x.ds, stat: only && !only(keepStat(m, x.ds, x.stat)) ? fallback.stat : keepStat(m, x.ds, x.stat) });
  useEffect(() => { if (meta && !ok(meta, sel)) setSel(fix(meta, sel)); }, [meta]);
  useEffect(() => { syncSel(sel, fallback); }, [sel.ds, sel.stat]);
  return [sel, (p) => setSel((o) => { const n = { ...o, ...p }; return meta ? fix(meta, n) : n; })];
}

function Seg<T extends string>({ label, value, options, set }: { label: string; value: T; options: [T, ComponentChildren][]; set: (v: T) => void }) {
  return (
    <div class="seg" role="group" aria-label={label}>
      {options.map(([v, l]) => <button aria-pressed={value === v} onClick={() => set(v)} class="inline-flex items-center gap-1.5">{l}</button>)}
    </div>
  );
}

/** The dataset switch: series x kind (four datasets). `series` fixes the series (the switch then shows the kind
 *  only); `noSeries` hides the series control for pages that show both series. */
export function DatasetSwitch({ ds, set, lang, series, noSeries }: { ds: DatasetId; set: (d: DatasetId) => void; lang: Lang; series?: SeriesKey; noSeries?: boolean }) {
  const s = ui(lang);
  const S = series ?? seriesOf(ds), K = kindOf(ds);
  return (
    <div class="flex flex-wrap items-center gap-2" role="group" aria-label={s.dataset}>
      {!series && !noSeries && <Seg label={s.series} value={S} set={(v) => set(dsOf(v, K))}
        options={SERIES_KEYS.map((k) => [k, <><span class="w-2 h-2 rounded-full" style={{ background: SERIES[k] }} />{s.ds[k]}</>])} />}
      <Seg label={s.kindLabel} value={K} set={(v) => set(dsOf(S, v))} options={KINDS.map((k) => [k, s.kind[k]])} />
    </div>
  );
}

/** The statistic menu of a dataset, grouped (level, spread, extent, people; and size with `all`). In a reharmonized
 *  dataset the statistics a link cannot rescale are listed as "original only": picking one switches to the original. */
export function StatSelect({ meta, ds, stat, pick, lang, all, only }: { meta: Meta; ds: DatasetId; stat: StatId; pick: (id: StatId) => void; lang: Lang; all?: boolean; only?: (id: StatId) => boolean }) {
  const s = ui(lang);
  const groups = menuOf(meta, ds, lang, all).map((g) => ({ ...g, items: g.items.filter((x) => !only || only(x.stat.id)) })).filter((g) => g.items.length);
  const listed = groups.some((g) => g.items.some((x) => x.stat.id === stat));
  return (
    <select class="ctl max-w-[19rem]" value={stat} onChange={(e) => pick((e.target as HTMLSelectElement).value)} aria-label={s.statistic}>
      {!listed && meta.stats[stat] && <option value={stat}>{meta.stats[stat][lang].name}</option>}
      {groups.map((g) => (
        <optgroup label={GROUP_LABEL[lang][g.group]}>
          {g.items.map((x) => <option value={x.stat.id} title={x.reason ?? x.stat[lang].desc}>{x.stat[lang].name}{x.enabled ? '' : ` · ${s.originalOnly}`}{x.stat.evaluated ? ' ★' : ''}</option>)}
        </optgroup>
      ))}
    </select>
  );
}

/** "Evaluated" on the mean and the PW mean, "not evaluated" on every other statistic. */
export function EvalBadge({ stat, lang }: { stat: StatId; lang: Lang }) {
  const s = ui(lang), ev = isEvaluated(stat);
  return (
    <a href={link('evaluation', lang)} title={ev ? s.evaluatedTip : s.notEvaluatedTip}
      class={`chip !text-[11.5px] hover:!text-ink ${ev ? '!border-turq/50 !text-turq' : '!text-ink-3'}`}>
      {ev ? `★ ${s.evaluated}` : s.notEvaluated}
    </a>
  );
}

/** The selection bar: series, kind, statistic and its evaluation badge, with a one-line notice when a switch had to
 *  change the statistic or the kind. `noStat` hides the statistic (pages where it is fixed); `only` limits the menu. */
export function Selector({ meta, sel, set, lang, series, noSeries, all, only, noStat }: {
  meta: Meta; sel: Sel; set: (s: Sel) => void; lang: Lang; series?: SeriesKey; noSeries?: boolean; all?: boolean; only?: (id: StatId) => boolean; noStat?: boolean }) {
  const s = ui(lang);
  const [notice, setNotice] = useState<string | null>(null);
  useEffect(() => { if (!notice) return; const t = setTimeout(() => setNotice(null), 9000); return () => clearTimeout(t); }, [notice]);
  const toDs = (d: DatasetId) => {
    const k = keepStat(meta, d, sel.stat);
    const stat = only && !only(k) ? sel.stat : k;
    setNotice(stat === sel.stat ? null : seriesOf(d) !== seriesOf(sel.ds) ? s.otherSeriesInstead(statName(meta, stat, lang)) : s.headlineInstead(statName(meta, stat, lang)));
    set({ ds: d, stat });
  };
  const pick = (id: StatId) => {
    if (hasStat(meta, sel.ds, id)) { setNotice(null); set({ ds: sel.ds, stat: id }); return; }
    setNotice(`${NOT_SCALED[lang]} ${s.switchedOriginal}`);
    set({ ds: originalOf(sel.ds), stat: id });
  };
  return (
    <div class="flex flex-col gap-1.5">
      <div class="flex flex-wrap items-center gap-2">
        <DatasetSwitch ds={sel.ds} set={toDs} lang={lang} series={series} noSeries={noSeries} />
        {!noStat && <StatSelect meta={meta} ds={sel.ds} stat={sel.stat} pick={pick} lang={lang} all={all} only={only} />}
        {!noStat && <EvalBadge stat={sel.stat} lang={lang} />}
      </div>
      {notice && <p role="status" class="text-[12.5px] text-sand">{notice}</p>}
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

/** One line about the statistic: what it is, and its caveat (and a note when most units share one value). */
export function StatNote({ meta, ds, stat, lang, caveat = true }: { meta: Meta; ds: DatasetId; stat: StatId; lang: Lang; caveat?: boolean }) {
  const st = meta.stats[stat];
  if (!st) return null;
  return (
    <p class="text-[12.5px] text-ink-3 max-w-[110ch]">
      <span class="text-ink-2">{st[lang].desc}</span>{caveat ? ` ${st[lang].caveat}` : ''}{caveat && nearConstant(meta, ds, stat) ? ` ${ui(lang).nearConstant}` : ''}
      {' '}<a class="text-sand/90 hover:text-sand underline decoration-sand/30 whitespace-nowrap" href={linkQ('dictionary', lang, `ds=${ds}&v=${meta.datasets[ds]?.vars?.[stat]?.col ?? stat}`)}>{lang === 'es' ? 'En el diccionario' : 'In the dictionary'} →</a>
    </p>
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
