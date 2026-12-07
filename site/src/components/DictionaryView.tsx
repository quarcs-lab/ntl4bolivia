// The data dictionary (/dictionary/): every column of the six datasets' panel.csv and aggregates.csv, grouped, searchable,
// with a plain meaning, an example value, its typical values and, for experts, how it was constructed. The data are
// scripts/build_dictionary.py's (app-data/v3/dict/); the pure helpers are lib/dictionary.ts.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import type { Lang } from '../lib/format';
import { fmt, pct } from '../lib/format';
import { asset, link } from '../lib/links';
import { getJSON } from '../lib/data';
import { dsColor, dsDash, ACCENT } from '../lib/palette';
import {
  FILTERS, at, codeLabel, decode, grouped, histogram, parseQuery, select, stateQuery, toCsv,
  type AggFile, type Cell, type ColSeries, type DictFile, type DictIndex, type Dist, type DistFile, type DsInfo, type Entry,
  type FileId, type FilterId, type Group,
} from '../lib/dictionary';

type Mode = 'beginner' | 'expert';
type Tab = FileId | 'across';
type Props = { lang: Lang; index: Omit<DictIndex, 'matrix'>; initial: DictFile };

const T = {
  en: {
    eyebrow: 'Data', title: 'Data dictionary',
    lead: 'Every column of the six datasets: what it means, how it was made and what values it takes. New here? Start with the two headline statistics, the plain mean and the PW mean, and open any row.',
    annual: 'Annual, 1992–2024', monthly: 'Monthly, 1992-04 to 2024-12',
    panel: 'Panel', panelSub: 'one row per unit and period', aggregates: 'Aggregates', aggSub: 'departments and Bolivia', across: 'Across datasets', acrossSub: 'which dataset has which column',
    beginner: 'Beginner', expert: 'Expert', modeHelp: 'Beginner: plain meanings, examples, typical values. Expert: adds the construction notes, the codes and the facts of each column.',
    search: 'Search columns…', searchLabel: 'Search the columns', filters: 'Show only', groups: 'Groups',
    f: { start: 'Start here', menu: 'In the dashboard', evaluated: 'Evaluated', inequality: 'Inequality', new: 'New in' } as Record<FilterId, string>,
    showing: (n: number, of: number) => `${n} of ${of} columns`, none: 'No column matches. Clear the search or the filters.', clear: 'Clear',
    example: 'Example', exampleFor: 'Examples for', unit: 'Unit', year: 'Year', month: 'Month', zone: 'Zone', featuredOnly: 'The monthly examples are six featured units.',
    typical: (y: string, of: string) => `Typical values in ${y}, across the ${of}`, median: 'median', mid80: '80 % between', zero: 'are 0', missing: 'missing',
    zones: (y: string) => `The nine departments in ${y}`, bolivia: 'Bolivia', care: 'Read with care', related: 'Read with', codes: 'Codes',
    how: 'How it was made', facts: 'Facts', name: 'How to read the name', nameUnknown: 'not a part of the legend',
    readName: 'How to read a column name', readNameLead: 'A name is a few short parts joined by underscores. Each part means one thing: decode any name by reading its parts from left to right.',
    allParts: (n: number) => `All ${n} name parts`, tryName: 'Try', overTime: (u: string) => `${u} over time`,
    type: 'Type', format: 'Stata format', units: 'Units', position: 'Position', label: 'Label', family: 'Family', view: 'View', scale: 'Scale',
    rh: 'In the reharmonized datasets', years: 'Years', source: 'Computed', dashboard: 'Dashboard menu', evaluatedF: 'Common evaluation', since: 'In the data since',
    ofStat: 'Of the statistic', ofStatNote: 'the facts below are the statistic’s', yes: 'yes', no: 'no', eeSrc: 'in Earth Engine', localSrc: 'from the rasters (pipelines/lib)', fam: { area: 'area (land pixels)', people: 'people (WorldPop 2024)' },
    rhB: { unchanged: 'carried unchanged (a size)', scaled: 'scaled by the unit’s link (era 1)', recomputed: 'recomputed on its own images', original: 'not carried: original datasets only' },
    inMenu: 'in the menu', notMenu: 'not in the menu', starred: 'evaluated (★)',
    sixRow: 'In the six datasets', guide: 'In the data guide', ineqDoc: 'INEQUALITY.md', methods: 'Methods',
    downloads: 'Download', varsCsv: 'variables.csv of this dataset', viewCsv: 'This view as CSV', en: '', open: 'Open', close: 'Close',
    acrossLead: 'One row per column of panel.csv (a statistic, its interval or scale, or another column), one column per dataset: the name it has there, or — if the dataset does not carry it. Click a name to open it.',
    loading: 'Loading…', badgeDash: 'dashboard', badgeEval: 'evaluated', offLog: '(not drawn on the log axis)',
    bin: (from: string, to: string, n: string, of: string) => `${from} to ${to}: ${n} ${of}`, codeBin: (l: string, n: string, of: string) => `${l}: ${n} ${of}`,
    yourUnit: 'the example', unitsOf: { units: 'units', 'unit-months': 'unit-months' } as Record<string, string>,
    alsoTitle: 'Also', glossary: 'Glossary', explore: 'Explore the data',
  },
  es: {
    eyebrow: 'Datos', title: 'Diccionario de datos',
    lead: 'Cada columna de los seis conjuntos de datos: qué significa, cómo se hizo y qué valores toma. ¿Primera vez? Empiece por los dos estadísticos principales, la media simple y la media PW, y abra cualquier fila.',
    annual: 'Anuales, 1992–2024', monthly: 'Mensuales, 1992-04 a 2024-12',
    panel: 'Panel', panelSub: 'una fila por unidad y período', aggregates: 'Agregados', aggSub: 'departamentos y Bolivia', across: 'Entre conjuntos', acrossSub: 'qué conjunto tiene qué columna',
    beginner: 'Principiante', expert: 'Experto', modeHelp: 'Principiante: significados simples, ejemplos, valores típicos. Experto: añade las notas de construcción, los códigos y los datos de cada columna.',
    search: 'Buscar columnas…', searchLabel: 'Buscar en las columnas', filters: 'Mostrar solo', groups: 'Grupos',
    f: { start: 'Empiece aquí', menu: 'En el tablero', evaluated: 'Evaluados', inequality: 'Desigualdad', new: 'Nuevo en' } as Record<FilterId, string>,
    showing: (n: number, of: number) => `${n} de ${of} columnas`, none: 'Ninguna columna coincide. Borre la búsqueda o los filtros.', clear: 'Borrar',
    example: 'Ejemplo', exampleFor: 'Ejemplos para', unit: 'Unidad', year: 'Año', month: 'Mes', zone: 'Zona', featuredOnly: 'Los ejemplos mensuales son seis unidades destacadas.',
    typical: (y: string, of: string) => `Valores típicos en ${y}, entre las ${of}`, median: 'mediana', mid80: '80 % entre', zero: 'son 0', missing: 'faltantes',
    zones: (y: string) => `Los nueve departamentos en ${y}`, bolivia: 'Bolivia', care: 'Léase con cuidado', related: 'Leer junto con', codes: 'Códigos',
    how: 'Cómo se hizo', facts: 'Datos', name: 'Cómo leer el nombre', nameUnknown: 'no es una parte de la leyenda',
    readName: 'Cómo leer el nombre de una columna', readNameLead: 'Un nombre son unas pocas partes cortas unidas por guiones bajos. Cada parte significa una cosa: descifre cualquier nombre leyendo sus partes de izquierda a derecha.',
    allParts: (n: number) => `Las ${n} partes de los nombres`, tryName: 'Pruebe', overTime: (u: string) => `${u} en el tiempo`,
    type: 'Tipo', format: 'Formato Stata', units: 'Unidades', position: 'Posición', label: 'Etiqueta', family: 'Familia', view: 'Vista', scale: 'Escala',
    rh: 'En los conjuntos rearmonizados', years: 'Años', source: 'Calculado', dashboard: 'Menú del tablero', evaluatedF: 'Evaluación común', since: 'En los datos desde',
    ofStat: 'Del estadístico', ofStatNote: 'los datos de abajo son del estadístico', yes: 'sí', no: 'no', eeSrc: 'en Earth Engine', localSrc: 'desde los rásteres (pipelines/lib)', fam: { area: 'área (píxeles de tierra)', people: 'personas (WorldPop 2024)' },
    rhB: { unchanged: 'sin cambios (un tamaño)', scaled: 'escalado por el enlace de la unidad (era 1)', recomputed: 'recalculado sobre sus propias imágenes', original: 'no está: solo en los conjuntos originales' },
    inMenu: 'en el menú', notMenu: 'fuera del menú', starred: 'evaluado (★)',
    sixRow: 'En los seis conjuntos', guide: 'En la guía de datos', ineqDoc: 'INEQUALITY.md', methods: 'Métodos',
    downloads: 'Descargar', varsCsv: 'variables.csv de este conjunto', viewCsv: 'Esta vista como CSV', en: 'EN', open: 'Abrir', close: 'Cerrar',
    acrossLead: 'Una fila por columna de panel.csv (un estadístico, su intervalo o escala, u otra columna), una columna por conjunto: el nombre que tiene allí, o — si el conjunto no la tiene. Haga clic en un nombre para abrirlo.',
    loading: 'Cargando…', badgeDash: 'tablero', badgeEval: 'evaluado', offLog: '(no se dibujan en el eje logarítmico)',
    bin: (from: string, to: string, n: string, of: string) => `${from} a ${to}: ${n} ${of}`, codeBin: (l: string, n: string, of: string) => `${l}: ${n} ${of}`,
    yourUnit: 'el ejemplo', unitsOf: { units: 'unidades', 'unit-months': 'unidades-mes' } as Record<string, string>,
    alsoTitle: 'Vea también', glossary: 'Glosario', explore: 'Explorar los datos',
  },
};

const SHORT: Record<string, { en: string; es: string }> = {
  'viirs-like-original': { en: 'VIIRS-like original', es: 'VIIRS-like original' },
  'viirs-like-reharmonized': { en: 'VIIRS-like reharmonized', es: 'VIIRS-like rearmonizado' },
  'dmsp-like-original': { en: 'DMSP-like original', es: 'DMSP-like original' },
  'dmsp-like-reharmonized': { en: 'DMSP-like reharmonized', es: 'DMSP-like rearmonizado' },
  'viirs-like-monthly-original': { en: 'Monthly original', es: 'Mensual original' },
  'viirs-like-monthly-reharmonized': { en: 'Monthly reharmonized', es: 'Mensual rearmonizado' },
};
const MONTHS = { en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], es: ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'] };

/** `code` in the construction notes. */
function Md({ s }: { s: string }) {
  return <>{s.split(/(`[^`]+`)/g).map((p) => (p.startsWith('`') ? <code class="text-[0.92em] text-sand">{p.slice(1, -1)}</code> : p))}</>;
}

/** The periods of a dataset: years (annual) or YYYY-MM (monthly). */
function periodsOf(d: DsInfo): string[] {
  if (d.freq === 'annual') return Array.from({ length: Number(d.to) - Number(d.from) + 1 }, (_, k) => String(Number(d.from) + k));
  const [y0, m0] = String(d.from).split('-').map(Number);
  const [y1, m1] = String(d.to).split('-').map(Number);
  const out: string[] = [];
  for (let y = y0, m = m0; y < y1 || (y === y1 && m <= m1); m === 12 ? (y++, m = 1) : m++) out.push(`${y}-${String(m).padStart(2, '0')}`);
  return out;
}

function show(v: Cell, e: Entry, lang: Lang): string {
  if (v === null || v === undefined) return '—';
  if (typeof v === 'string') return v;
  const l = codeLabel(e, v);
  if (l) return `${v} = ${l}`;
  if (e.type === 'integer') return String(v);
  if (e.units.startsWith('share')) return `${fmt(v, lang)} (${pct(v, lang)})`;
  return fmt(v, lang);
}
const unitOf = (e: Entry) => (e.units && !e.units.startsWith('share') && !e.vl.length ? e.units : '');

function Spark({ s, k, label }: { s: Cell[]; k: number; label: string }) {
  const v = s.map((x) => (typeof x === 'number' ? x : null));
  const fin = v.filter((x): x is number => x !== null);
  if (fin.length < 2 || Math.min(...fin) === Math.max(...fin)) return null;
  const w = 168, h = 34, lo = Math.min(...fin), hi = Math.max(...fin);
  const X = (i: number) => 1 + (i * (w - 2)) / (v.length - 1);
  const Y = (x: number) => h - 3 - ((x - lo) / (hi - lo)) * (h - 6);
  let d = '';
  v.forEach((x, i) => { d += x === null ? '' : `${d && v[i - 1] !== null ? 'L' : 'M'}${X(i).toFixed(1)},${Y(x).toFixed(1)}`; });
  const cur = v[k];
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={label} class="block">
      <path d={d} fill="none" stroke="var(--color-ink-2)" stroke-width="1.5" stroke-linejoin="round" />
      {cur !== null && cur !== undefined && <circle cx={X(k)} cy={Y(cur)} r="3.5" fill={ACCENT} stroke="var(--color-surface-1)" stroke-width="2" />}
    </svg>
  );
}

function Hist({ d, year, v, color, lang, of }: { d: Dist; year: string; v: Cell; color: string; lang: Lang; of: string }) {
  const s = T[lang];
  const [hover, setHover] = useState<number | null>(null);
  const W = 300, H = 64;
  const g = histogram(d, year, W, H, v);
  const q = d.q[year];
  if (!q || !g.bars.length) return null;
  const n = q[0] as number;
  const X = (x: number | null) => {
    if (x === null || !d.h) return null;
    const t = d.h.log ? (x > 0 ? Math.log10(x) : null) : x;
    return t === null ? null : Math.max(0, Math.min(W, ((t - d.h.lo) / (d.h.hi - d.h.lo)) * W));
  };
  const b = hover === null ? null : g.bars[hover];
  const readout = b ? (d.codes ? s.codeBin(String(b.code), fmt(b.count, lang), of) : s.bin(fmt(b.from, lang), fmt(b.to, lang), fmt(b.count, lang), of)) : '';
  const p10 = X(q[4] as number), p90 = X(q[8] as number), med = X(q[6] as number);
  return (
    <figure class="m-0">
      <svg width="100%" viewBox={`0 0 ${W} ${H + 16}`} class="block max-w-[340px] overflow-visible" role="img"
        aria-label={`${s.median} ${fmt(q[6] as number, lang)}; ${s.mid80} ${fmt(q[4] as number, lang)}–${fmt(q[8] as number, lang)}`}
        onMouseLeave={() => setHover(null)}>
        <line x1="0" x2={W} y1={H + 0.5} y2={H + 0.5} stroke="rgb(255 255 255 / .18)" />
        {g.bars.map((r, k) => (
          <g onMouseEnter={() => setHover(k)}>
            <rect x={k * (W / g.bars.length)} y="0" width={W / g.bars.length} height={H} fill="transparent" />
            {r.h > 0 && <rect x={r.x} y={r.y} width={r.w} height={r.h} rx={Math.min(2, r.w / 2)}
              fill={k === g.mark ? ACCENT : color} fill-opacity={k === g.mark ? 1 : hover === k ? 0.95 : 0.62} />}
          </g>
        ))}
        {!d.codes && p10 !== null && p90 !== null && <rect x={p10} y={H + 6} width={Math.max(2, p90 - p10)} height="4" rx="2" fill="var(--color-ink-3)" fill-opacity=".55" />}
        {!d.codes && med !== null && <rect x={med - 1} y={H + 3} width="2" height="10" rx="1" fill="var(--color-ink)" />}
        {d.codes && g.bars.map((r) => <text x={r.x + r.w / 2} y={H + 13} text-anchor="middle" font-size="10" fill="var(--color-ink-3)">{r.code}</text>)}
      </svg>
      <figcaption class="mt-1 text-[12.5px] text-ink-3 num min-h-[18px]">
        {readout || (d.codes
          ? `${fmt(n, lang)} ${of}${(q[1] as number) > 0 ? ` · ${pct(q[1] as number, lang)} ${s.missing}` : ''}`
          : <>{s.median} <span class="text-ink">{fmt(q[6] as number, lang)}</span> · {s.mid80} {fmt(q[4] as number, lang)}–{fmt(q[8] as number, lang)}
            {(q[2] as number) > 0 && <> · {pct(q[2] as number, lang, 0)} {s.zero}{d.h?.log ? ` ${s.offLog}` : ''}</>}
            {(q[1] as number) > 0 && <> · {pct(q[1] as number, lang, 0)} {s.missing}</>}</>)}
      </figcaption>
    </figure>
  );
}

function ZoneBars({ vals, names, k, zone, color, lang, e }: { vals: (number | null)[][]; names: string[]; k: number; zone: number; color: string; lang: Lang; e: Entry }) {
  const rows = names.map((n, i) => ({ n, i, v: vals[i]?.[k] ?? null })).filter((r) => r.n !== 'Bolivia');
  const fin = rows.map((r) => r.v).filter((x): x is number => x !== null);
  if (!fin.length || e.vl.length) return null;
  const lo = Math.min(0, ...fin), hi = Math.max(...fin, 0);
  const span = hi - lo || 1;
  rows.sort((a, b) => (b.v ?? -Infinity) - (a.v ?? -Infinity));
  return (
    <div class="grid gap-[3px] max-w-[360px]">
      {rows.map((r) => (
        <div class="grid grid-cols-[96px_1fr_64px] items-center gap-2 text-[12px]">
          <span class={`truncate ${r.i === zone ? 'text-ink' : 'text-ink-3'}`}>{r.n}</span>
          <span class="h-[9px] relative">
            {r.v !== null && <span class="absolute top-0 h-full rounded-[2px]" style={{
              left: `${((Math.min(0, r.v) - lo) / span) * 100}%`, width: `${Math.max(0.6, (Math.abs(r.v) / span) * 100)}%`,
              background: r.i === zone ? ACCENT : color, opacity: r.i === zone ? 1 : 0.62 }} />}
          </span>
          <span class="num text-right text-ink-2">{fmt(r.v, lang)}</span>
        </div>
      ))}
    </div>
  );
}

/** The dataset's line, as in the site's charts: its series' colour, dashed if reharmonized. */
const DsDot = ({ id }: { id: string }) => (
  <svg width="18" height="8" viewBox="0 0 18 8" aria-hidden="true" class="shrink-0">
    <line x1="1" x2="17" y1="4" y2="4" stroke={dsColor(id)} stroke-width="2.4" stroke-dasharray={dsDash(id)} stroke-linecap="round" />
  </svg>
);

export default function DictionaryView({ lang, index, initial }: Props) {
  const s = T[lang];
  const es = lang === 'es';
  const ids = index.datasets.map((d) => d.id);
  const dflt = index.default_ds;
  const [ds, setDs] = useState(initial.id);
  const [tab, setTab] = useState<Tab>('panel');
  const [mode, setMode] = useState<Mode>('beginner');
  const [q, setQ] = useState('');
  const [filters, setFilters] = useState<FilterId[]>([]);
  const [open, setOpen] = useState<string | null>(null);
  const [docs, setDocs] = useState<Record<string, DictFile>>({ [initial.id]: initial });
  const [full, setFull] = useState<Record<string, boolean>>({});
  const [dists, setDists] = useState<Record<string, DistFile>>({});
  const [aggs, setAggs] = useState<Record<string, AggFile>>({});
  const [unit, setUnit] = useState(index.default_unit);
  const [per, setPer] = useState<Record<'annual' | 'monthly', string>>({ annual: '2024', monthly: '2024-12' });
  const [zone, setZone] = useState(9);
  const [ex, setEx] = useState<Record<string, any>>({});
  const [matrix, setMatrix] = useState<DictIndex['matrix'] | null>(null);
  const [nameDemo, setNameDemo] = useState('ntl_pw_gini_lit');
  const scrollTo = useRef<string | null>(null);

  const info = index.datasets.find((d) => d.id === ds)!;
  const monthly = info.freq === 'monthly';
  const file: FileId = tab === 'aggregates' ? 'aggregates' : 'panel';
  const doc = docs[ds];
  const periods = useMemo(() => periodsOf(info), [ds]);
  const period = monthly ? per.monthly : per.annual;
  const k = Math.max(0, periods.indexOf(period));
  const year = period.slice(0, 4);
  const exUnit = monthly && !index.featured.includes(unit) ? index.featured[0] : unit;
  const color = dsColor(ds);
  const groups = index.groups;
  const gname = (g: Group) => (es ? g.es : g.en);

  // the address: ?ds=…&file=…&v=… on arrival, and follows the reader
  useEffect(() => {
    const st = parseQuery(location.search, ids, dflt);
    if (st.ds !== ds) setDs(st.ds);
    setTab(st.file);
    if (st.v) { setOpen(st.v); scrollTo.current = st.v; }
  }, []);
  useEffect(() => {
    history.replaceState(null, '', location.pathname + stateQuery({ ds, file: tab, v: open }, dflt) + location.hash);
  }, [ds, tab, open]);

  // the dataset's full file (the server rendered a slim one), its distributions and aggregates
  useEffect(() => {
    if (!full[ds]) getJSON<DictFile>(`dict/${ds}.json`).then((f) => { setDocs((m) => ({ ...m, [ds]: f })); setFull((m) => ({ ...m, [ds]: true })); });
  }, [ds]);
  useEffect(() => {
    if (open && tab === 'panel' && !dists[ds]) getJSON<DistFile>(`dict/${ds}/dist.json`).then((f) => setDists((m) => ({ ...m, [ds]: f })));
    if (open && tab === 'aggregates' && !aggs[ds]) getJSON<AggFile>(`dict/${ds}/agg.json`).then((f) => setAggs((m) => ({ ...m, [ds]: f })));
  }, [ds, open, tab]);
  // the example unit's values: annual statistics in unit/<ine>.json, the other annual columns in dict/x/<ine>.json,
  // every monthly column of the featured units in dict/m/<id>/<ine>.json
  useEffect(() => {
    if (!open || tab !== 'panel') return;
    const keys = monthly ? [`m/${ds}/${exUnit}`] : [`u/${exUnit}`, `x/${exUnit}`];
    for (const key of keys) {
      if (ex[key]) continue;
      const path = key.startsWith('u/') ? `unit/${exUnit}.json` : `dict/${key}.json`;
      getJSON(path).then((f) => setEx((m) => ({ ...m, [key]: f })));
    }
  }, [open, tab, ds, exUnit]);
  useEffect(() => {
    if (tab === 'across' && !matrix) getJSON<DictIndex>('dict/index.json').then((f) => setMatrix(f.matrix));
    if (mode === 'expert' && open && !matrix) getJSON<DictIndex>('dict/index.json').then((f) => setMatrix(f.matrix));
  }, [tab, mode, open]);
  useEffect(() => {
    if (!scrollTo.current || !doc) return;
    const el = document.getElementById(`v-${scrollTo.current}`);
    if (el) { el.scrollIntoView({ block: 'start' }); scrollTo.current = null; }
  }, [doc, tab]);

  const entries = doc ? doc[file] : [];
  const shown = useMemo(() => select(entries, q, filters, lang, index.start_here, index.version, index.parts), [entries, q, filters, lang]);
  const sections = useMemo(() => grouped(shown, groups), [shown]);
  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const e of shown) c[e.g] = (c[e.g] ?? 0) + 1;
    return c;
  }, [shown]);

  const valueOf = (e: Entry): { v: Cell; series: Cell[] | null } => {
    if (tab === 'aggregates') {
      const a = aggs[ds];
      if (!a) return { v: null, series: null };
      const z = monthly ? 0 : zone;
      if (e.v === 'zone') return { v: a.zones[z], series: null };
      if (e.v === 'name') return { v: a.names[z], series: null };
      if (e.v === 'level') return { v: a.zones[z] === 'BO' ? 'nation' : 'dept', series: null };
      if (e.v === 'period') return { v: a.periods?.[k] ?? null, series: null };
      const s = a.values[e.v]?.[z];
      return { v: s ? (s[k] ?? null) : null, series: s ?? null };
    }
    let s: ColSeries | undefined;
    if (monthly) s = ex[`m/${ds}/${exUnit}`]?.[e.v];
    else if (e.role === 'value') s = ex[`u/${exUnit}`]?.values?.[ds]?.[e.stat!];
    else s = ex[`x/${exUnit}`]?.[ds]?.[e.v];
    return { v: at(s, k), series: Array.isArray(s) ? s : null };
  };

  const toggle = (f: FilterId) => setFilters((x) => (x.includes(f) ? x.filter((y) => y !== f) : [...x, f]));
  const openCol = (v: string, file2: FileId = file, ds2 = ds) => {
    if (ds2 !== ds) setDs(ds2);
    if (file2 !== tab) setTab(file2);
    setOpen(v);
    scrollTo.current = v;
    setQ(''); setFilters([]);
  };
  const csv = () => {
    const blob = new Blob(['﻿' + toCsv(ds, file, shown, lang)], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `ntl4bolivia_${ds}_${file}_dictionary${q || filters.length ? '_filtered' : ''}.csv`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  const unitName = (ine: string) => index.units.find((u) => u[0] === ine)?.[1] ?? ine;
  const zoneNames = aggs[ds]?.names ?? [];

  // ---------------------------------------------------------------------------------------------- the card
  const card = (e: Entry) => {
    if (!full[ds]) return <p class="px-5 pb-4 text-[13px] text-ink-3">{s.loading}</p>;
    const t = e[lang];
    const dist = dists[ds]?.cols[e.v];
    const { v, series } = valueOf(e);
    const expert = mode === 'expert';
    const parts = decode(e.v, index.parts, lang);
    const mrow = matrix?.find((r) => r.key === e.key);
    const guide = link('docs', lang, `${ds}/data-guide`) + (file === 'panel' ? `#var-${e.v}` : `#${info.agg_anchor}`);
    const where = tab === 'aggregates' ? (monthly ? `${s.bolivia}, ${period}` : `${zoneNames[zone] ?? ''}, ${period}`) : `${unitName(exUnit)}, ${period}`;
    const of = s.unitsOf[dists[ds]?.of ?? 'units'];
    return (
      <div class="px-4 sm:px-5 pb-5 pt-1 grid gap-5 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
        <div class="grid gap-4 content-start">
          <p class="text-[15px] text-ink leading-relaxed">{t.plain}</p>
          <div>
            <div class="eyebrow !text-[11px]">{s.name}</div>
            <div class="mt-1.5 flex flex-wrap gap-1.5">
              {parts.map((p) => (
                <span class="inline-flex flex-col rounded-lg border border-white/10 bg-surface-2/60 px-2 py-1">
                  <code class="text-[12.5px] text-sand">{p.part}</code>
                  <span class="text-[11.5px] text-ink-2">{p.means ?? s.nameUnknown}</span>
                </span>
              ))}
            </div>
          </div>
          {e.vl.length > 0 && (
            <div>
              <div class="eyebrow !text-[11px]">{s.codes}</div>
              <ul class="mt-1 text-[13.5px] text-ink-2 grid gap-0.5">{e.vl.map(([c, l]) => <li><code class="text-sand">{c}</code> = {l}{es && <span class="chip !py-0 ml-1.5">EN</span>}</li>)}</ul>
            </div>
          )}
          {t.caveat && (
            <div class="rounded-xl border border-[#e7c27d33] bg-[#e7c27d0d] px-3.5 py-2.5 text-[13.5px] text-ink-2">
              <span class="font-semibold text-sand">{s.care}. </span>{t.caveat}
            </div>
          )}
          {e.rel && e.rel.length > 0 && (
            <div class="text-[13px] text-ink-3">{s.related}: {e.rel.map((r, i) => <>{i > 0 && ' · '}<button class="font-mono text-[12.5px] text-sand hover:underline" onClick={() => openCol(r)}>{r}</button></>)}</div>
          )}
          {expert && (
            <div class="grid gap-3">
              <div>
                <div class="eyebrow !text-[11px]">{s.how}{es && <span class="chip !py-0 ml-2 normal-case tracking-normal">EN</span>}</div>
                <p class="mt-1 text-[13.5px] text-ink-2 leading-relaxed" lang="en">{e.def ? <Md s={e.def} /> : s.loading}</p>
              </div>
              <div class="text-[13px] text-ink-3 flex flex-wrap gap-x-4 gap-y-1">
                <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={guide}>{s.guide}</a>
                {e.g.startsWith('ineq') && <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={link('docs', lang, `${ds}/inequality`)}>{s.ineqDoc}</a>}
                <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={link('methods', lang)}>{s.methods}</a>
              </div>
            </div>
          )}
        </div>
        <div class="grid gap-4 content-start">
          <div class="rounded-xl bg-surface-2/50 border border-white/[.06] px-3.5 py-3">
            <div class="eyebrow !text-[11px]">{s.example} · {where}</div>
            <div class="mt-1 flex flex-wrap items-center gap-x-4 gap-y-2">
              <span class="text-[20px] font-semibold num text-ink">{show(v, e, lang)}{unitOf(e) && typeof v === 'number' && <span class="ml-1 text-[13px] font-normal text-ink-3">{unitOf(e)}</span>}</span>
              {series && !e.vl.length && <Spark s={series} k={k} label={s.overTime(where)} />}
            </div>
          </div>
          {tab === 'panel' && dist && (
            <div>
              <div class="eyebrow !text-[11px] mb-1.5">{s.typical(year, of)}</div>
              <Hist d={dist} year={year} v={v} color={color} lang={lang} of={of} />
            </div>
          )}
          {tab === 'aggregates' && !monthly && aggs[ds]?.values[e.v] && (
            <div>
              <div class="eyebrow !text-[11px] mb-1.5">{s.zones(year)}</div>
              <ZoneBars vals={aggs[ds].values[e.v]} names={aggs[ds].names} k={k} zone={zone} color={color} lang={lang} e={e} />
            </div>
          )}
          {expert && (
            <dl class="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-[13px]">
              <dt class="text-ink-3">{s.type}</dt><dd class="text-ink-2 font-mono text-[12.5px]">{e.type} · {e.fmt}</dd>
              {e.units && <><dt class="text-ink-3">{s.units}</dt><dd class="text-ink-2">{e.units}</dd></>}
              <dt class="text-ink-3">{s.position}</dt><dd class="text-ink-2 num">{e.pos} / {entries.length}</dd>
              <dt class="text-ink-3">{s.label}</dt><dd class="text-ink-2" lang="en">{e.label || s.loading}</dd>
              {e.x && <>
                {e.role !== 'value' && <><dt class="text-ink-3">{s.ofStat}</dt><dd class="text-ink-2"><code class="text-sand">{e.stat}</code> <span class="text-ink-3">({s.ofStatNote})</span></dd></>}
                <dt class="text-ink-3">{s.family}</dt><dd class="text-ink-2">{s.fam[e.x.family]}{e.x.view ? ` · ${e.x.view}` : ''}</dd>
                <dt class="text-ink-3">{s.scale}</dt><dd class="text-ink-2">{e.x.scale}</dd>
                <dt class="text-ink-3">{s.rh}</dt><dd class="text-ink-2">{s.rhB[e.x.rh]}</dd>
                <dt class="text-ink-3">{s.years}</dt><dd class="text-ink-2 num">{e.x.years[0]}–{e.x.years[1]}</dd>
                <dt class="text-ink-3">{s.source}</dt><dd class="text-ink-2">{e.x.source === 'ee' ? s.eeSrc : s.localSrc}</dd>
                <dt class="text-ink-3">{s.dashboard}</dt><dd class="text-ink-2">{e.x.menu ? s.inMenu : s.notMenu}{!e.x.menu && e.x.why && <span class="text-ink-3" lang="en"> — {e.x.why}</span>}</dd>
                <dt class="text-ink-3">{s.evaluatedF}</dt><dd class="text-ink-2">{e.x.evaluated ? s.starred : s.no}</dd>
              </>}
              <dt class="text-ink-3">{s.since}</dt><dd class="text-ink-2 num">{e.since}</dd>
            </dl>
          )}
          {expert && file === 'panel' && (
            <div>
              <div class="eyebrow !text-[11px] mb-1">{s.sixRow}</div>
              {mrow ? (
                <ul class="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-0.5 text-[12.5px]">
                  {ids.map((i) => (
                    <li class="contents">
                      <span class={`flex items-center gap-1.5 ${i === ds ? 'text-ink' : 'text-ink-3'}`}><DsDot id={i} />{SHORT[i][lang]}</span>
                      {mrow.cols[i] ? <button class="text-left font-mono text-sand hover:underline break-all" onClick={() => openCol(mrow.cols[i], 'panel', i)}>{mrow.cols[i]}</button> : <span class="text-ink-3">—</span>}
                    </li>
                  ))}
                </ul>
              ) : <p class="text-[12.5px] text-ink-3">{s.loading}</p>}
            </div>
          )}
        </div>
      </div>
    );
  };

  const row = (e: Entry) => {
    const isOpen = open === e.v;
    const expert = mode === 'expert';
    return (
      <li id={`v-${e.v}`} class={`scroll-mt-[84px] ${isOpen ? 'bg-surface-2/40' : ''}`}>
        <button class="w-full text-left px-4 sm:px-5 py-3 flex items-start gap-3 hover:bg-surface-2/50 focus-visible:bg-surface-2/50" aria-expanded={isOpen}
          aria-controls={`c-${e.v}`} onClick={() => { setOpen(isOpen ? null : e.v); scrollTo.current = null; }}>
          <span class={`mt-1 text-[11px] text-ink-3 transition-transform ${isOpen ? 'rotate-90' : ''}`} aria-hidden="true">▶</span>
          <span class="min-w-0 flex-1">
            {expert ? (
              <>
                <code class="text-[14px] text-sand break-all">{e.v}</code>
                <span class="block text-[13px] text-ink-2 mt-0.5">{e[lang].name}</span>
              </>
            ) : (
              <>
                <span class="block text-[15px] text-ink">{e[lang].name}</span>
                <code class="text-[12.5px] text-sand/90 break-all">{e.v}</code>
              </>
            )}
          </span>
          <span class="hidden sm:flex flex-wrap justify-end gap-1 max-w-[46%] pt-0.5">
            {e.x?.evaluated && e.role === 'value' && <span class="chip !border-sand/40 !text-sand">★ {s.badgeEval}</span>}
            {e.x?.menu && e.role === 'value' && <span class="chip">◎ {s.badgeDash}</span>}
            {e.since === index.version && <span class="chip !border-[#5ad6c655] !text-turq">{index.version}</span>}
            {e.units && !e.vl.length && <span class="chip">{e.units.replace(/ \(0-1\)/, '')}</span>}
            {expert && <span class="chip font-mono">{e.type}</span>}
          </span>
        </button>
        {isOpen && <div id={`c-${e.v}`}>{card(e)}</div>}
      </li>
    );
  };

  const pill = (d: DsInfo) => (
    <button aria-pressed={ds === d.id} onClick={() => { setDs(d.id); setOpen(null); }}
      class={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-[13px] ${ds === d.id ? 'border-white/30 bg-surface-3 text-ink' : 'border-white/10 text-ink-2 hover:text-ink hover:bg-surface-2'}`}>
      <DsDot id={d.id} />{SHORT[d.id][lang]}
    </button>
  );

  const nTotal = entries.length;
  const demoParts = decode(nameDemo, index.parts, lang);
  const partList = Object.entries(index.parts);

  return (
    <div class="pt-10 pb-16">
      <div class="max-w-[900px]">
        <div class="eyebrow">{s.eyebrow}</div>
        <h1 class="mt-1 text-[36px] font-semibold tracking-tight">{s.title}</h1>
        <p class="mt-3 text-ink-2 max-w-[72ch] text-[16px]">{s.lead}</p>
      </div>

      {/* datasets, files, mode */}
      <div class="mt-7 card p-4 sm:p-5 grid gap-4">
        <div class="grid gap-2.5 md:grid-cols-[auto_1fr] md:items-center md:gap-x-4">
          <span class="text-[12.5px] text-ink-3">{s.annual}</span>
          <div class="flex flex-wrap gap-1.5">{index.datasets.filter((d) => d.freq === 'annual').map(pill)}</div>
          <span class="text-[12.5px] text-ink-3">{s.monthly}</span>
          <div class="flex flex-wrap gap-1.5">{index.datasets.filter((d) => d.freq === 'monthly').map(pill)}</div>
        </div>
        <div class="flex flex-wrap items-end justify-between gap-3 border-t border-white/[.06] pt-4">
          <div class="flex flex-wrap gap-1" role="tablist" aria-label={s.title}>
            {(['panel', 'aggregates', 'across'] as Tab[]).map((x) => (
              <button role="tab" aria-selected={tab === x} onClick={() => { setTab(x); setOpen(null); }}
                class={`text-left px-3.5 py-2 rounded-xl border ${tab === x ? 'border-white/25 bg-surface-2' : 'border-transparent hover:bg-surface-2/60'}`}>
                <span class={`block text-[14px] ${tab === x ? 'text-ink' : 'text-ink-2'}`}>
                  {x === 'panel' ? <>{s.panel} <code class="text-[12px] text-ink-3">panel.csv</code></> : x === 'aggregates' ? <>{s.aggregates} <code class="text-[12px] text-ink-3">aggregates.csv</code></> : s.across}
                  {x !== 'across' && <span class="ml-1.5 text-[12px] text-ink-3 num">{info.n[x]}</span>}
                </span>
                <span class="block text-[11.5px] text-ink-3">{x === 'panel' ? s.panelSub : x === 'aggregates' ? s.aggSub : s.acrossSub}</span>
              </button>
            ))}
          </div>
          <div class="grid gap-1 justify-items-end">
            <div class="seg" role="group" aria-label={`${s.beginner} / ${s.expert}`}>
              <button aria-pressed={mode === 'beginner'} onClick={() => setMode('beginner')}>{s.beginner}</button>
              <button aria-pressed={mode === 'expert'} onClick={() => setMode('expert')}>{s.expert}</button>
            </div>
            <p class="text-[11.5px] text-ink-3 max-w-[340px] text-right">{s.modeHelp}</p>
          </div>
        </div>
      </div>

      {/* how to read a name */}
      <details class="mt-4 card px-4 sm:px-5 py-3 group" open={mode === 'beginner'}>
        <summary class="cursor-pointer text-[15px] font-semibold text-ink list-none flex items-center gap-2">
          <span class="text-[11px] text-ink-3 transition-transform group-open:rotate-90" aria-hidden="true">▶</span>{s.readName}
        </summary>
        <p class="mt-2 text-[14px] text-ink-2 max-w-[80ch]">{s.readNameLead}</p>
        <div class="mt-3 flex flex-wrap items-center gap-1.5 text-[12.5px]">
          <span class="text-ink-3 mr-1">{s.tryName}:</span>
          {['ntl_mean', 'ntl_pw', 'ntl_pw_gini_lit', 'ntl_mean_rh_lo', 'n_px_lit', 'pop_share_lit', 'ntl_lpp_top10_tv', 'flag_obs_gap'].map((n) => (
            <button aria-pressed={nameDemo === n} onClick={() => setNameDemo(n)}
              class={`font-mono rounded-md px-2 py-0.5 border ${nameDemo === n ? 'border-sand/50 text-sand bg-[#e7c27d14]' : 'border-white/10 text-ink-2 hover:text-ink'}`}>{n}</button>
          ))}
        </div>
        <div class="mt-3 flex flex-wrap items-stretch gap-1" aria-live="polite">
          {demoParts.map((p, i) => (
            <>
              {i > 0 && <span class="self-start mt-1.5 text-ink-3 font-mono">_</span>}
              <span class="inline-flex flex-col rounded-lg border border-white/10 bg-surface-2/60 px-2.5 py-1.5 max-w-[200px]">
                <code class="text-[15px] text-sand">{p.part}</code>
                <span class="text-[12px] text-ink-2 leading-snug">{p.means ?? s.nameUnknown}</span>
              </span>
            </>
          ))}
        </div>
        <details class="mt-3">
          <summary class="cursor-pointer text-[13px] text-ink-2 hover:text-ink">{s.allParts(partList.length)}</summary>
          <dl class="mt-2 grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-1 text-[13px]">
            {partList.map(([p, m]) => <div class="flex gap-2 min-w-0"><dt class="font-mono text-sand shrink-0">{p}</dt><dd class="text-ink-2">{m[lang]}</dd></div>)}
          </dl>
        </details>
      </details>

      {tab === 'across' ? (
        <section class="mt-6">
          <p class="text-[14px] text-ink-2 max-w-[90ch]">{s.acrossLead}</p>
          <input type="search" value={q} onInput={(ev) => setQ((ev.target as HTMLInputElement).value)} placeholder={s.search} aria-label={s.searchLabel}
            class="mt-3 w-full max-w-[360px] rounded-xl border border-white/10 bg-surface-1 px-3 py-2 text-[14px] placeholder:text-ink-3 focus:outline-none focus:border-sand/60" />
          {!matrix ? <p class="mt-4 text-ink-3">{s.loading}</p> : (
            <div class="mt-4 card overflow-x-auto">
              <table class="w-full text-[12.5px] border-collapse">
                <thead class="sticky top-0 bg-surface-1">
                  <tr class="text-left text-ink-3">
                    <th class="px-3 py-2 font-medium min-w-[220px]">{es ? 'Columna' : 'Column'}</th>
                    {ids.map((i) => <th class="px-3 py-2 font-medium whitespace-nowrap"><span class="inline-flex items-center gap-1.5"><DsDot id={i} />{SHORT[i][lang]}</span></th>)}
                  </tr>
                </thead>
                <tbody>
                  {grouped(matrix.filter((r) => !q.trim() || matchesRow(r, q)).map((r) => ({ ...r, v: r.key, pos: 0 } as any)), groups).map(({ group, entries: rows }) => (
                    <>
                      <tr><th colSpan={7} class="text-left px-3 pt-4 pb-1 text-[12px] uppercase tracking-wide text-ink-3 font-semibold">{gname(group)}</th></tr>
                      {rows.map((r: any) => (
                        <tr class="border-t border-white/[.05] hover:bg-surface-2/40">
                          <td class="px-3 py-1.5 text-ink-2">{es ? r.es : r.en}</td>
                          {ids.map((i) => <td class="px-3 py-1.5 whitespace-nowrap">{r.cols[i]
                            ? <button class="font-mono text-sand/90 hover:text-sand hover:underline" onClick={() => openCol(r.cols[i], 'panel', i)}>{r.cols[i]}</button>
                            : <span class="text-ink-3">—</span>}</td>)}
                        </tr>
                      ))}
                    </>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      ) : (
        <div class="mt-6 grid gap-6 lg:grid-cols-[250px_minmax(0,1fr)]">
          {/* the side bar: search, filters, groups */}
          <aside class="lg:sticky lg:top-[76px] lg:self-start lg:max-h-[calc(100vh-92px)] lg:overflow-y-auto grid grid-cols-[minmax(0,1fr)] gap-4 content-start">
            <input type="search" value={q} onInput={(ev) => setQ((ev.target as HTMLInputElement).value)} placeholder={s.search} aria-label={s.searchLabel}
              class="w-full rounded-xl border border-white/10 bg-surface-1 px-3 py-2 text-[14px] placeholder:text-ink-3 focus:outline-none focus:border-sand/60" />
            <div>
              <div class="eyebrow !text-[11px]">{s.filters}</div>
              <div class="mt-1.5 flex flex-wrap gap-1.5">
                {FILTERS.map((f) => (
                  <button aria-pressed={filters.includes(f)} onClick={() => toggle(f)}
                    class={`rounded-full border px-2.5 py-1 text-[12.5px] ${filters.includes(f) ? 'border-sand/50 bg-[#e7c27d1a] text-sand' : 'border-white/12 text-ink-2 hover:text-ink'}`}>
                    {f === 'evaluated' ? '★ ' : f === 'menu' ? '◎ ' : ''}{s.f[f]}{f === 'new' ? ` ${index.version}` : ''}
                  </button>
                ))}
              </div>
            </div>
            <nav aria-label={s.groups} class="hidden lg:block">
              <div class="eyebrow !text-[11px]">{s.groups}</div>
              <ul class="mt-1 grid grid-cols-[minmax(0,1fr)] text-[13px]">
                {groups.map((g) => {
                  const kids = groups.filter((c) => c.parent === g.id).reduce((a, c) => a + (counts[c.id] ?? 0), 0);
                  if (!counts[g.id] && kids) return <li class="flex justify-between gap-2 px-2 pt-2 pb-0.5 text-ink-3"><span class="truncate min-w-0">{gname(g)}</span><span class="num">{kids}</span></li>;
                  if (!counts[g.id]) return null;
                  return <li><a href={`#g-${g.id}`} class={`flex justify-between gap-2 rounded-md px-2 py-1 text-ink-2 hover:text-ink hover:bg-surface-2/60 ${g.parent ? 'pl-5' : ''}`}>
                    <span class="truncate min-w-0">{gname(g)}</span><span class="num text-ink-3">{counts[g.id]}</span></a></li>;
                })}
              </ul>
            </nav>
            <div class="grid gap-1.5 text-[13px]">
              <div class="eyebrow !text-[11px]">{s.downloads}</div>
              <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={asset(`data/${ds}/data/variables.csv`)} download>{s.varsCsv}</a>
              <button class="text-left text-sand underline decoration-sand/30 hover:decoration-sand" onClick={csv}>{s.viewCsv}</button>
            </div>
          </aside>

          <div class="min-w-0">
            {/* the examples' unit (or zone) and period */}
            <div class="card px-4 py-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-[13px]">
              <span class="text-ink-3">{s.exampleFor}</span>
              {tab === 'panel' && (
                <label class="flex items-center gap-2"><span class="sr-only">{s.unit}</span>
                  <select class="ctl !py-1 max-w-[260px]" value={exUnit} onChange={(ev) => setUnit((ev.target as HTMLSelectElement).value)}>
                    {(monthly ? index.featured.map((i) => index.units.find((u) => u[0] === i)!) : index.units).map((u) => <option value={u[0]}>{u[1]} ({u[2]})</option>)}
                  </select>
                </label>
              )}
              {tab === 'aggregates' && !monthly && (
                <label class="flex items-center gap-2"><span class="sr-only">{s.zone}</span>
                  <select class="ctl !py-1" value={zone} onChange={(ev) => setZone(Number((ev.target as HTMLSelectElement).value))}>
                    {(zoneNames.length ? zoneNames : ['Bolivia']).map((n, i) => <option value={zoneNames.length ? i : 9}>{n}</option>)}
                  </select>
                </label>
              )}
              {tab === 'aggregates' && monthly && <span class="text-ink">{s.bolivia}</span>}
              <label class="flex items-center gap-2"><span class="sr-only">{s.year}</span>
                <select class="ctl !py-1" value={year} onChange={(ev) => {
                  const y = (ev.target as HTMLSelectElement).value;
                  if (monthly) { const m = period.slice(5); const p = periods.includes(`${y}-${m}`) ? `${y}-${m}` : periods.find((x) => x.startsWith(y))!; setPer((o) => ({ ...o, monthly: p })); }
                  else setPer((o) => ({ ...o, annual: y }));
                }}>
                  {[...new Set(periods.map((p) => p.slice(0, 4)))].map((y) => <option value={y}>{y}</option>)}
                </select>
              </label>
              {monthly && (
                <label class="flex items-center gap-2"><span class="sr-only">{s.month}</span>
                  <select class="ctl !py-1" value={period} onChange={(ev) => setPer((o) => ({ ...o, monthly: (ev.target as HTMLSelectElement).value }))}>
                    {periods.filter((p) => p.startsWith(year)).map((p) => <option value={p}>{MONTHS[lang][Number(p.slice(5)) - 1]}</option>)}
                  </select>
                </label>
              )}
              {monthly && tab === 'panel' && <span class="text-[12px] text-ink-3">{s.featuredOnly}</span>}
              <span class="ml-auto text-ink-3 num">{s.showing(shown.length, nTotal)}{(q || filters.length > 0) && <button class="ml-2 text-sand underline" onClick={() => { setQ(''); setFilters([]); }}>{s.clear}</button>}</span>
            </div>

            {!shown.length && <p class="mt-6 text-ink-3">{full[ds] ? s.none : s.loading}</p>}
            {sections.map(({ group, entries: rows }) => (
              <section id={`g-${group.id}`} class="mt-6 scroll-mt-[80px]">
                <h2 class={`font-semibold ${group.parent ? 'text-[16px]' : 'text-[19px]'}`}>
                  {group.parent && <span class="text-ink-3 font-normal">{gname(groups.find((g) => g.id === group.parent)!)} · </span>}{gname(group)}
                  <span class="ml-2 text-[13px] font-normal text-ink-3 num">{rows.length}</span>
                </h2>
                <p class="mt-0.5 text-[13.5px] text-ink-3 max-w-[90ch]">{es ? group.about_es : group.about_en}</p>
                <ul class="mt-2.5 card divide-y divide-white/[.06] overflow-hidden">{rows.map((e) => row(e))}</ul>
              </section>
            ))}
            <p class="mt-8 text-[13px] text-ink-3">{s.alsoTitle}: <a class="text-sand underline decoration-sand/30" href={link('glossary', lang)}>{s.glossary}</a> · <a class="text-sand underline decoration-sand/30" href={link('explore', lang)}>{s.explore}</a> · <a class="text-sand underline decoration-sand/30" href={link('docs', lang, `${ds}/data-guide`)}>DATA_GUIDE</a> · <a class="text-sand underline decoration-sand/30" href={link('methods', lang)}>{s.methods}</a></p>
          </div>
        </div>
      )}
    </div>
  );
}

function matchesRow(r: { key: string; en: string; es: string; cols: Record<string, string> }, q: string) {
  const f = (x: string) => x.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const hay = f([r.key, r.en, r.es, ...Object.values(r.cols)].join(' '));
  return f(q).split(/\s+/).filter(Boolean).every((w) => hay.includes(w));
}
