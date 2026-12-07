// The data dictionary (/dictionary/): the files scripts/build_dictionary.py writes to app-data/v3/dict/, and the pure
// helpers of components/DictionaryView.tsx (tested in scripts/tests/dictionary.test.mjs): decoding a column's name,
// grouping, searching and filtering, the example cell of a unit and period, the histogram's geometry, the CSV of a view.
import type { Lang } from './format';

export type Txt = { name: string; plain: string; caveat: string };
export type Facts = {
  family: 'area' | 'people'; kind: string; view: string; scale: 'log' | 'linear'; unit: string; evaluated: boolean; menu: boolean;
  why: string; rh: 'unchanged' | 'scaled' | 'recomputed' | 'original'; years: [number, number]; source: string; threshold: string; limit: string;
};
/** One column of panel.csv or aggregates.csv. */
export type Entry = {
  v: string; pos: number; type: string; fmt: string; units: string; vl: [number, string][]; label: string; def: string;
  g: string; key: string; since: string; en: Txt; es: Txt; stat?: string; role?: 'value' | 'lo' | 'hi' | 'rs' | 'ds' | 'within' | 'between';
  x?: Facts; rel?: string[];
};
export type DictFile = { id: string; freq: 'annual' | 'monthly'; panel: Entry[]; aggregates: Entry[] };
export type Group = { id: string; en: string; es: string; about_en: string; about_es: string; parent?: string };
export type DsInfo = { id: string; freq: 'annual' | 'monthly'; kind: 'original' | 'reharmonized'; series: string; base: string; unit: string;
  title: { en: string; es: string }; n: { panel: number; aggregates: number }; agg_anchor: string; from: number | string; to: number | string };
export type MatrixRow = { key: string; g: string; en: string; es: string; cols: Record<string, string> };
export type DictIndex = {
  version: string; groups: Group[]; parts: Record<string, { en: string; es: string }>; start_here: string[]; datasets: DsInfo[];
  matrix: MatrixRow[]; units: [string, string, string][]; featured: string[]; default_unit: string; default_ds: string;
};
/** Per year: [n, missing share, zero share, min, p10, p25, p50, p75, p90, max]; c: counts per bin or per code. */
export type Dist = { q: Record<string, (number | null)[]>; c: Record<string, number[]>; codes?: number[];
  h?: { lo: number; hi: number; log: boolean }; z?: Record<string, number> };
export type DistFile = { years: number[]; of: 'units' | 'unit-months'; cols: Record<string, Dist> };
export type AggFile = { zones: string[]; names: string[]; years?: number[]; periods?: string[]; values: Record<string, (number | null)[][]> };
export type Cell = number | string | null;
/** A unit's column over time: one value if it never changes. */
export type ColSeries = Cell | Cell[];

export const FILES = ['panel', 'aggregates'] as const;
export type FileId = (typeof FILES)[number];
export const FILTERS = ['start', 'menu', 'evaluated', 'inequality', 'new'] as const;
export type FilterId = (typeof FILTERS)[number];

export const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

/** A column's name split at the underscores, each part with its meaning (null if the part is not in the legend). */
export function decode(name: string, parts: DictIndex['parts'], lang: Lang): { part: string; means: string | null }[] {
  return name.split('_').filter(Boolean).map((p) => ({ part: p, means: parts[p]?.[lang] ?? null }));
}

/** Does a column match the search? Every word of the query must be found in its name, the meanings of its name's
 *  parts, its plain names, label or meaning, accents and case ignored. */
export function matches(e: Entry, q: string, lang: Lang, parts: DictIndex['parts'] = {}): boolean {
  const words = fold(q).split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const decoded = decode(e.v, parts, lang).map((p) => p.means ?? '');
  const hay = fold([e.v, e.v.replace(/_/g, ' '), ...decoded, e[lang].name, e[lang].plain, e.en.name, e.label].join(' '));
  return words.every((w) => hay.includes(w));
}

export function passes(e: Entry, f: FilterId, start: string[], release: string): boolean {
  switch (f) {
    case 'start': return e.role === 'value' && start.includes(e.stat!);
    case 'menu': return e.role === 'value' && !!e.x?.menu;
    case 'evaluated': return e.role === 'value' && !!e.x?.evaluated;
    case 'inequality': return e.g.startsWith('ineq_');
    case 'new': return e.since === release;
  }
}

export function select(entries: Entry[], q: string, filters: FilterId[], lang: Lang, start: string[], release: string,
  parts: DictIndex['parts'] = {}): Entry[] {
  return entries.filter((e) => matches(e, q, lang, parts) && filters.every((f) => passes(e, f, start, release)));
}

/** The entries in the order of the groups (parents first, their children after), each group's in file order. */
export function grouped(entries: Entry[], groups: Group[]): { group: Group; entries: Entry[] }[] {
  const by = new Map<string, Entry[]>();
  for (const e of entries) (by.get(e.g) ?? by.set(e.g, []).get(e.g)!).push(e);
  return groups.filter((g) => by.has(g.id)).map((g) => ({ group: g, entries: by.get(g.id)!.slice().sort((a, b) => a.pos - b.pos) }));
}

/** The value of a column for a unit (or zone) and a period: s is the unit's column over time (one value if constant),
 *  k the period's index. */
export const at = (s: ColSeries | undefined, k: number): Cell => (Array.isArray(s) ? (s[k] ?? null) : (s ?? null));

/** The label of a code, if the column is coded. */
export const codeLabel = (e: Entry, v: Cell) => (typeof v === 'number' ? e.vl.find(([c]) => c === v)?.[1] : undefined);

/** The bins of a histogram as rectangles in a w x h box (the counts scaled to the tallest bin), with each bin's range
 *  (on a log grid: 10^edge); 'mark' is the bin of the value v, or -1. */
export function histogram(d: Dist, year: string, w: number, h: number, v?: Cell, gap = 2) {
  const counts = d.c[year] ?? [];
  const n = counts.length;
  const max = Math.max(1, ...counts);
  const bw = n ? w / n : 0;
  const edge = (k: number) => {
    if (!d.h) return k;
    const e = d.h.lo + ((d.h.hi - d.h.lo) * k) / n;
    return d.h.log ? 10 ** e : e;
  };
  let mark = -1;
  if (typeof v === 'number' && d.h) {
    if (!(d.h.log && v <= 0)) {
      const x = d.h.log ? Math.log10(v) : v;
      mark = Math.min(n - 1, Math.max(0, Math.floor(((x - d.h.lo) / (d.h.hi - d.h.lo)) * n)));
    }
  } else if (typeof v === 'number' && d.codes) mark = d.codes.indexOf(v);
  const bars = counts.map((c, k) => {
    const bh = c ? Math.max(1.5, (c / max) * h) : 0;
    return { x: k * bw + gap / 2, y: h - bh, w: Math.max(1, bw - gap), h: bh, count: c, from: edge(k), to: edge(k + 1), code: d.codes?.[k] };
  });
  return { bars, mark, max };
}

const csvCell = (s: unknown) => {
  const t = s == null ? '' : String(s);
  return /[",\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
};
/** The view as CSV: one row per column shown, in both languages' plain names and the English construction note. */
export function toCsv(ds: string, file: FileId, entries: Entry[], lang: Lang): string {
  const head = ['dataset', 'file', 'position', 'variable', 'type', 'format', 'units', 'value_labels', 'group', 'name', 'meaning',
    'caveat', 'label_en', 'definition_en', 'statistic', 'role', 'in_dashboard', 'evaluated', 'reharmonized', 'since'];
  const rows = entries.map((e) => [ds, `data/${file}.csv`, e.pos, e.v, e.type, e.fmt, e.units, e.vl.map(([c, l]) => `${c} = ${l}`).join('; '),
    e.g, e[lang].name, e[lang].plain, e[lang].caveat, e.label, e.def, e.stat ?? '', e.role ?? '', e.x ? (e.x.menu ? 1 : 0) : '',
    e.x ? (e.x.evaluated ? 1 : 0) : '', e.x?.rh ?? '', e.since]);
  return [head, ...rows].map((r) => r.map(csvCell).join(',')).join('\r\n') + '\r\n';
}

/** The page's state in its address: ?ds=…&file=…&v=… (the defaults left out). */
export function stateQuery(s: { ds: string; file: FileId | 'across'; v?: string | null }, dflt: string): string {
  const p = new URLSearchParams();
  if (s.ds !== dflt) p.set('ds', s.ds);
  if (s.file !== 'panel') p.set('file', s.file);
  if (s.v) p.set('v', s.v);
  const q = p.toString();
  return q ? `?${q}` : '';
}

export function parseQuery(search: string, ids: string[], dflt: string): { ds: string; file: FileId | 'across'; v: string | null } {
  const p = new URLSearchParams(search);
  const ds = ids.includes(p.get('ds') ?? '') ? p.get('ds')! : dflt;
  const f = p.get('file');
  const file = f === 'aggregates' || f === 'across' ? f : 'panel';
  return { ds, file, v: p.get('v') };
}

/** The slim entry the server renders: what a closed row shows (its names in one language and its badges), so the
 *  page lists every column without JavaScript; the full file, which the cards need, loads in the browser. */
export const slim = (e: Entry, lang: Lang): Entry => {
  const none: Txt = { name: '', plain: '', caveat: '' };
  return { v: e.v, pos: e.pos, type: e.type, fmt: '', units: e.units, vl: [], label: '', def: '', g: e.g, key: e.key, since: e.since,
    stat: e.stat, role: e.role, x: e.x ? ({ evaluated: e.x.evaluated, menu: e.x.menu } as Facts) : undefined,
    en: lang === 'en' ? { ...none, name: e.en.name } : none, es: lang === 'es' ? { ...none, name: e.es.name } : none };
};
