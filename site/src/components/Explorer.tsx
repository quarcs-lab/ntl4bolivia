// The explorer: one map, one year, one statistic, one dataset at a time; everything else follows.
// Four datasets (series x original/reharmonized), each with many zonal statistics, chosen with the selection bar
// (?ds=&stat=); the menu holds the informative statistics, "all statistics" every one. Every statistic has its
// department and Bolivia values (the same statistic over their pixels). Change is read within one era, in every dataset.
import { useEffect, useMemo, useState } from 'preact/hooks';
import MapView, { type Level } from './MapView';
import Timeline from './Timeline';
import Search from './Search';
import { PlotBox, trajectory, rankBars, deptStrip, type Series } from './charts';
import { loadAgg, loadCore, loadGeo, loadMeta, type Agg, type Core, type Meta } from '../lib/data';
import { badges, changeWindow, crossesStep, eraOf, isPartial, defaultWindow, seamOf, seriesOf, isRH, isDataset, originalOf, DEFAULT_DS, DEFAULT_STAT, type DS, type DatasetId, type StatId } from '../lib/eras';
import { DatasetNote, Selector, StatNote, fromV1 } from './analysis';
import { stretchAt, stretchPos, type FrameStretch } from '../lib/imagery';
import { seqScale, changeColor, diffColor, logChange, CHANGE_BREAKS, DIFF_BREAKS, type ClassScale } from '../lib/scales';
import { NIGHT, DIVERGING, DARK0, SERIES, COMPARE, INK, ACCENT, ORIGINAL } from '../lib/palette';
import { bands, ranks, finite } from '../lib/stats';
import { changeKind, epsOf, fmtDiff, fmtStat, hasInterval, hasStat, isEvaluated, keepStat, nearConstant, statName, unitOf, varOf } from '../lib/statistics';
import { fmt, signedPct, int, type Lang } from '../lib/format';
import { asset, link } from '../lib/links';
import { isLight, noValueWhy } from './DashPanels';
import { t } from '../i18n/ui';

type Mode = 'level' | 'change' | 'swipe';
type State = { ds: DatasetId; stat: StatId; year: number; level: Level; mode: Mode; y0: number; unit: string | null; cmp: string[]; all: boolean };
const DEFAULT: State = { ds: DEFAULT_DS, stat: DEFAULT_STAT, year: 2024, level: 'mun', mode: 'level', y0: 2013, unit: '020101', cmp: [], all: false };
const imageryFolder = (ds: DS) => (seriesOf(ds) === 'viirs-like' ? 'viirslike' : 'dmsplike');

function readUrl(): Partial<State> {
  const q = new URLSearchParams(location.search), o: Partial<State> = {};
  const v1 = fromV1(q.get('ds'));   // a 1.0 link: its dataset is a statistic of a 2.0 dataset
  if (v1) Object.assign(o, v1);
  const ds = q.get('ds'); if (ds && isDataset(ds)) o.ds = ds;
  const stat = q.get('stat') ?? q.get('var'); if (stat && /^[a-z0-9_]+$/.test(stat)) o.stat = stat;
  const y = +q.get('year')!; if (y >= 1992 && y <= 2024) o.year = y;
  const lv = q.get('level'); if (lv === 'dept' || lv === 'nat') o.level = lv;
  const m = q.get('mode'); if (m === 'change' || m === 'swipe') o.mode = m;
  const y0 = +q.get('y0')!; if (y0 >= 1992 && y0 <= 2024) o.y0 = y0;
  const u = q.get('unit'); if (u && /^\d{5,6}$/.test(u)) o.unit = u.padStart(6, '0');
  if (q.get('cmp')) o.cmp = q.get('cmp')!.split(',').filter((x) => /^\d{6}$/.test(x)).slice(0, 4);
  if (q.get('all') === '1' || q.get('adv') === '1') o.all = true;
  return o;
}
function writeUrl(s: State) {
  const q = new URLSearchParams();
  if (s.ds !== DEFAULT.ds) q.set('ds', s.ds);
  if (s.stat !== DEFAULT.stat) q.set('stat', s.stat);
  if (s.year !== DEFAULT.year) q.set('year', String(s.year));
  if (s.level !== 'mun') q.set('level', s.level);
  if (s.mode !== 'level') { q.set('mode', s.mode); q.set('y0', String(s.y0)); }
  if (s.unit && s.unit !== DEFAULT.unit) q.set('unit', s.unit);
  if (s.cmp.length) q.set('cmp', s.cmp.join(','));
  if (s.all) q.set('all', '1');
  const qs = q.toString();
  history.replaceState(null, '', location.pathname + (qs ? `?${qs}` : '') + location.hash);
}

export default function Explorer({ lang, urlState = true }: { lang: Lang; urlState?: boolean }) {
  const s = t(lang), es = lang === 'es';
  const [st, setSt] = useState<State>(() => {
    const s0: State = { ...DEFAULT, ...(urlState && typeof location !== 'undefined' ? readUrl() : {}) };
    if (s0.mode === 'change') [s0.y0, s0.year] = changeWindow(s0.ds, s0.y0, s0.year); // a shared link can carry any pair
    return s0;
  });
  const set = (p: Partial<State>) => setSt((o) => ({ ...o, ...p }));
  const [meta, setMeta] = useState<Meta | null>(null);
  const [topo, setTopo] = useState<any>(null);
  const [core, setCore] = useState<Record<string, Core>>({});
  const [agg, setAgg] = useState<Partial<Record<DS, Agg>>>({});
  const [hover, setHover] = useState<{ id: string; x: number; y: number } | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [showAllCaveats, setShowAllCaveats] = useState(false);
  const [tableView, setTableView] = useState(false);
  const [imgManifest, setImgManifest] = useState<any>(null);
  const [imgOn, setImgOn] = useState(false);
  const [showOrig, setShowOrig] = useState(false);

  const need = (m: Meta, d: DatasetId, x: StatId) => {
    const k = `${d}|${x}`;
    if (!core[k] && hasStat(m, d, x)) loadCore(m, d, x).then((c) => setCore((o) => ({ ...o, [k]: c }))).catch((e) => setErr(String(e)));
    if (!agg[d]) loadAgg(d).then((a) => setAgg((o) => ({ ...o, [d]: a }))).catch(() => {});
  };
  useEffect(() => { Promise.all([loadMeta(), loadGeo()]).then(([m, g]) => { setMeta(m); setTopo(g); }).catch((e) => setErr(String(e))); }, []);
  // a statistic the dataset lacks (an old or edited link) becomes its family's headline
  useEffect(() => { if (meta && !hasStat(meta, st.ds, st.stat)) set({ stat: keepStat(meta, st.ds, st.stat) }); }, [meta, st.ds, st.stat]);
  useEffect(() => { if (meta) need(meta, st.ds, st.stat); }, [meta, st.ds, st.stat]);
  useEffect(() => {
    setImgManifest(null);
    fetch(asset(`imagery/${imageryFolder(st.ds)}/manifest.json`)).then((r) => (r.ok ? r.json() : null)).then(setImgManifest).catch(() => setImgManifest(null));
  }, [seriesOf(st.ds)]);
  const v = st.stat;
  const stat = meta?.stats[v];
  // the original counterpart (same series and statistic), drawn behind a reharmonized trajectory on request
  const origDs = originalOf(st.ds);
  const rh = !!meta && hasInterval(meta, st.ds, v);
  useEffect(() => { if (meta && showOrig && rh) need(meta, origDs, v); }, [meta, showOrig, st.ds, v, rh]);
  useEffect(() => { if (urlState && meta) writeUrl(st); }, [st, meta]);

  const own = core[`${st.ds}|${v}`], A = agg[st.ds];
  const cube = own?.data[v];
  const level: Level = st.level;
  const yi = st.year - 1992;

  const vm = meta ? varOf(meta, st.ds, v) : undefined;
  const scaleKind: 'log' | 'linear' = stat?.scale ?? 'log';
  const unitLbl = meta && stat ? unitOf(meta, st.ds, v, lang) : '';
  const isShare = stat?.unit === 'share';
  const fv = (x: number | null | undefined) => (meta ? fmtStat(meta, st.ds, v, x, lang) : '');
  const ratio = !meta || changeKind(meta, v) === 'ratio';

  const deptNames = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.code, d.name])) : {}), [meta]);
  const deptCodeByName = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.name, d.code])) : {}), [meta]);
  const idx = useMemo(() => (meta ? Object.fromEntries(meta.units.map((u, i) => [u.i, i])) : {}), [meta]);

  // colour scale: fixed per dataset x statistic x level over all 33 years
  const scale: ClassScale | null = useMemo(() => {
    if (!vm || !cube) return null;
    const eps = epsOf(vm);
    if (level === 'mun') return seqScale(scaleKind, eps, scaleKind === 'linear' ? Math.min(vm.p995 ?? vm.max ?? 1, vm.max ?? 1) || 1 : (vm.p995 ?? vm.max ?? 1), scaleKind === 'log' ? vm.p005 ?? 0 : 0,
      undefined, scaleKind === 'linear' ? vm.q9 : null);
    const vals = finite(level === 'dept' && A ? Object.values(A.dept).flatMap((d) => d[v] ?? []) : (A?.nat[v] ?? []));
    if (!vals.length) return null;
    const pos = vals.filter((x) => x > 0).sort((a, b) => a - b);
    // a linear statistic: the ninths of the level's own positive values (all 33 years), as the units' classes
    const q9 = scaleKind === 'linear' && pos.length >= 9 ? Array.from({ length: 8 }, (_, k) => pos[Math.floor(((k + 1) / 9) * (pos.length - 1))]) : null;
    return seqScale(scaleKind, pos.length ? pos[Math.floor(pos.length / 2)] * 0.1 : eps, Math.max(...vals, 1e-9), scaleKind === 'log' && pos.length ? pos[0] : 0, undefined, q9);
  }, [vm, cube, level, A, v, scaleKind]);
  const epsCh = epsOf(vm);
  /** change from a to b: log points for a statistic read as a ratio, a difference for shares and the Gini */
  const changeOf = (a: number | null, b: number | null) => (ratio ? logChange(a, b, epsCh) : a === null || b === null || a === undefined || b === undefined ? null : b - a);

  const valueOf = (id: string, y: number) => {
    const j = y - 1992;
    if (level === 'mun') { const i = idx[id]; return i === undefined || !cube ? null : cube[i][j]; }
    if (level === 'dept') return A?.dept[String(deptCodeByName[id] ?? id)]?.[v]?.[j] ?? null;
    return A?.nat[v]?.[j] ?? null;
  };
  const ids = useMemo(() => (!meta ? [] : level === 'mun' ? meta.units.map((u) => u.i) : level === 'dept' ? meta.depts.map((d) => d.name) : ['nat']), [meta, level]);
  const colorFor = (y: number) => {
    const colors: Record<string, string> = {}, undef = new Set<string>();
    if (!scale) return { colors, undef };
    for (const id of ids) {
      if (st.mode === 'change') {
        const lp = changeOf(valueOf(id, st.y0), valueOf(id, y));
        colors[id] = ratio ? changeColor(lp) : diffColor(lp); if (lp === null) undef.add(id);
      } else {
        const x = valueOf(id, y); colors[id] = scale.colorOf(x); if (x === null || x === undefined) undef.add(id);
      }
    }
    return { colors, undef };
  };
  const paintA = useMemo(() => colorFor(st.mode === 'swipe' ? st.y0 : st.year), [scale, ids, st.year, st.y0, st.mode, cube, A, level]);
  const paintB = useMemo(() => (st.mode === 'swipe' ? colorFor(st.year) : null), [scale, ids, st.year, st.mode, cube, A, level]);

  const selId = level === 'mun' ? st.unit : level === 'dept' ? (st.unit && idx[st.unit] !== undefined ? deptNames[meta!.units[idx[st.unit]].d] : st.unit) : 'nat';
  const pick = (id: string) => { if (level !== 'nat') set({ unit: id }); };

  const bandRows = useMemo(() => (cube && meta ? bands(cube, meta.years) : null), [cube, meta]);

  // ---- readout
  const sel = level === 'mun' && st.unit && idx[st.unit] !== undefined ? meta!.units[idx[st.unit]] : null;
  const curV = selId ? valueOf(selId, st.year) : null;
  const yearCol = useMemo(() => (level === 'mun' && cube ? cube.map((r) => r[yi]) : null), [cube, yi, level]);
  const rk = useMemo(() => (yearCol ? ranks(yearCol) : null), [yearCol]);
  const deptRank = useMemo(() => {
    if (!sel || !yearCol || !meta) return null;
    const members = meta.units.map((u, i) => [u, i] as const).filter(([u]) => u.d === sel.d);
    const r = ranks(members.map(([, i]) => yearCol[i]));
    const k = members.findIndex(([u]) => u.i === sel.i);
    return { rank: r.rank[k], n: members.length };
  }, [sel, yearCol, meta]);
  const [w0, w1] = st.mode === 'level' ? defaultWindow(st.ds, st.year) : [st.y0, st.year];
  const chg = selId ? changeOf(valueOf(selId, w0), valueOf(selId, w1)) : null;
  // reharmonized, a statistic a link rescales: the value's 95 % interval (era 1) and the unit's link of its family
  const boundOf = (b: 'lo' | 'hi', id: string, y: number) => {
    const j = y - 1992;
    if (level === 'mun') { const i = idx[id]; return i === undefined ? null : own?.[b]?.[v]?.[i]?.[j] ?? null; }
    if (level === 'dept') return A?.[b]?.dept[String(deptCodeByName[id] ?? id)]?.[v]?.[j] ?? null;
    return A?.[b]?.nat[v]?.[j] ?? null;
  };
  const ivl = rh && selId && st.mode !== 'change' ? [boundOf('lo', selId, st.year), boundOf('hi', selId, st.year)] as const : null;
  const showIvl = !!ivl && ivl[0] !== null && ivl[1] !== null && (ivl[0] !== curV || ivl[1] !== curV);
  const L = rh && sel && stat ? own?.link?.[stat.family] ?? null : null;
  const li = sel ? idx[sel.i] : -1;
  const dark = L && li >= 0 ? L.dark[li][yi] === 1 : false;

  // ---- caveats: one line, the rest behind "+n"
  const lim = (topic: string) => meta?.datasets[st.ds].limits.find((l) => l.topic === topic);
  const caveats: { text: string; code?: string }[] = [];
  // first: a near-constant statistic's map says little, whatever the year
  if (meta && nearConstant(meta, st.ds, v)) caveats.push({ text: s.nearConstant });
  if (dark) caveats.push({ text: s.rh.dark });
  if (isPartial(st.ds, st.year) || (st.mode !== 'level' && isPartial(st.ds, st.y0))) caveats.push({ text: s.partialNote, code: lim('partial')?.code });
  if (st.mode !== 'level' && crossesStep(st.y0, st.year, st.ds)) caveats.push({ text: s.crossStep, code: lim('step')?.code });
  if (sel && sel.area < 50) caveats.push({ text: es ? `Unidad pequeña (${fmt(sel.area, lang)} km²): pocos píxeles; lea los cambios con cuidado.` : `Small unit (${fmt(sel.area, lang)} km²): few pixels; read changes with care.`, code: lim('small')?.code });
  if (stat) caveats.push({ text: stat[lang].caveat, code: lim(stat.limit)?.code });
  if (stat && !isEvaluated(v)) caveats.push({ text: s.notEvaluatedTip, code: lim('untested')?.code });

  // ---- trajectories
  const O = core[`${origDs}|${v}`], OA = agg[origDs];
  const series: Series[] = useMemo(() => {
    if (!meta || !cube) return [];
    const out: Series[] = [];
    const withOrig = rh && showOrig;
    if (level === 'mun') {
      if (sel) {
        const i = idx[sel.i];
        out.push({ id: sel.i, label: sel.n, color: ACCENT, values: cube[i], width: 2.4, dots: true,
          ...(rh && own?.lo?.[v] ? { lo: own.lo[v][i], hi: own.hi![v][i] } : {}) });
        if (withOrig && O?.data[v]) out.push({ id: 'orig', label: `${sel.n} · ${origDs}`, color: ORIGINAL, values: O.data[v][i], width: 1.5, dash: '4,3' });
        if (A?.dept[String(sel.d)]?.[v])
          out.push({ id: 'dept', label: `${deptNames[sel.d]} (${es ? 'departamento' : 'department'})`, color: INK[2], values: A.dept[String(sel.d)][v], width: 1.4, dash: '1.5,2.5' });
      }
      st.cmp.forEach((c, k) => { const i = idx[c]; if (i !== undefined) out.push({ id: c, label: meta.units[i].n, color: COMPARE[(k + 1) % COMPARE.length], values: cube[i], width: 1.8 }); });
    } else if (level === 'dept' && A) {
      const code = deptCodeByName[selId!];
      if (code !== undefined) {
        const d = A.dept[String(code)];
        const lo = A.lo?.dept[String(code)]?.[v], hi = A.hi?.dept[String(code)]?.[v];
        out.push({ id: 'd', label: selId!, color: ACCENT, values: d[v], width: 2.4, dots: true, ...(rh && lo && hi ? { lo, hi } : {}) });
        if (withOrig && OA?.dept[String(code)]?.[v]) out.push({ id: 'orig', label: `${selId} · ${origDs}`, color: ORIGINAL, values: OA.dept[String(code)][v], width: 1.5, dash: '4,3' });
      }
      out.push({ id: 'nat', label: 'Bolivia', color: INK[2], values: A.nat[v], width: 1.6 });
    } else if (A) {
      const lo = A.lo?.nat[v], hi = A.hi?.nat[v];
      out.push({ id: 'nat', label: 'Bolivia', color: ACCENT, values: A.nat[v], width: 2.4, dots: true, ...(rh && lo && hi ? { lo, hi } : {}) });
      if (withOrig && OA?.nat[v]) out.push({ id: 'orig', label: `Bolivia · ${origDs}`, color: ORIGINAL, values: OA.nat[v], width: 1.5, dash: '4,3' });
    }
    return out;
  }, [meta, cube, level, sel?.i, selId, st.cmp, A, v, showOrig, O, OA, rh, own]);

  // ---- ranked lists
  const listRows = useMemo(() => {
    if (!meta || !cube) return [];
    return ids.map((id) => {
      const x = st.mode === 'level' ? valueOf(id, st.year) : changeOf(valueOf(id, st.y0), valueOf(id, st.year));
      const u = level === 'mun' ? meta.units[idx[id]] : null;
      return { id, name: u ? u.n : id === 'nat' ? 'Bolivia' : id, sub: u ? deptNames[u.d] : undefined, v: x as number | null, dept: u ? deptNames[u.d] : id };
    });
  }, [meta, cube, ids, st.year, st.y0, st.mode, A, v]);
  const sorted = useMemo(() => listRows.filter((r) => r.v !== null && Number.isFinite(r.v)).sort((a, b) => (b.v as number) - (a.v as number)), [listRows]);
  const changeFmt = (x: number) => (ratio ? signedPct(Math.expm1(x), lang) : meta ? fmtDiff(meta, v, x, lang) : String(x));

  if (err) return <div class="card p-6 text-ink-2">{es ? 'No se pudieron cargar los datos' : 'Could not load the data'}: {err}</div>;
  if (!meta || !topo || !own || !cube || !stat) return <div class="card p-10 text-center text-ink-2 animate-pulse">{s.loading}</div>;

  const hu = hover && (level === 'mun' ? meta.units[idx[hover.id]] : null);
  const hv = hover ? (st.mode === 'change' ? changeOf(valueOf(hover.id, st.y0), valueOf(hover.id, st.year)) : valueOf(hover.id, st.mode === 'swipe' && hover.x < 0 ? st.y0 : st.year)) : null;
  const setSel = (x: { ds: DatasetId; stat: StatId }) => {
    const p: Partial<State> = { ds: x.ds, stat: x.stat };
    if (st.mode === 'change') [p.y0, p.year] = changeWindow(x.ds, st.y0, st.year);
    set(p);
  };
  const setMode = (mode: Mode) => {
    if (mode === 'level') return set({ mode });
    if (mode === 'change') { const [y0, year] = changeWindow(st.ds, st.y0, st.year); set({ mode, y0, year }); return; }
    const y0 = st.y0 !== st.year ? st.y0 : st.year > 1993 ? 1993 : 2024;
    set({ mode, y0 });
  };
  const onYear = (y: number) => {
    if (st.mode === 'change') { const [y0, year] = changeWindow(st.ds, st.y0, y); set({ y0, year }); }
    else set({ year: y });
  };
  const onFrom = (y: number) => { if (st.mode === 'change' && (eraOf(st.ds, y) !== eraOf(st.ds, st.year) || y >= st.year)) return; set({ y0: y }); };
  const imagery = imgOn && imgManifest ? (() => {
    const yy = imgManifest.years.includes(st.year) ? st.year : null;
    return yy ? { url: asset(`imagery/${imageryFolder(st.ds)}/${yy}.webp`), coordinates: imgManifest.coordinates } : null;
  })() : null;
  const qualityHref = (code: string) => `${link('docs', lang, `${st.ds}/quality`)}#${code}`;
  const seam = seamOf(st.ds);
  const sColor = SERIES[seriesOf(st.ds)];

  return (
    <div class="grid gap-4">
      {/* the selection: series x original/reharmonized x statistic */}
      <div class="flex flex-wrap items-start gap-x-4 gap-y-2">
        <Selector meta={meta} sel={{ ds: st.ds, stat: v }} set={setSel} lang={lang} all={st.all} />
        <a href={link('data', lang, st.ds)} class="chip !text-[12px] font-mono hover:!text-ink mt-2">{st.ds}</a>
        <a class="ml-auto mt-2 text-[13px] text-sand hover:underline" href={link('evaluation', lang)}>{s.which} →</a>
      </div>
      <DatasetNote ds={st.ds} lang={lang} />
      <StatNote meta={meta} ds={st.ds} stat={v} lang={lang} caveat={false} />
      {/* controls */}
      <div class="flex flex-wrap items-center gap-2.5">
        <div class="seg" role="group" aria-label="Level">
          {(['mun', 'dept', 'nat'] as Level[]).map((l) => <button aria-pressed={level === l} onClick={() => set({ level: l })}>{s.level[l]}</button>)}
        </div>
        <div class="seg" role="group" aria-label="Mode">
          {(['level', 'change', 'swipe'] as Mode[]).map((x) => <button aria-pressed={st.mode === x} onClick={() => setMode(x)}>{s.mode[x]}</button>)}
        </div>
        <label class="flex items-center gap-1.5 text-[13px] text-ink-2 ml-1 cursor-pointer">
          <input type="checkbox" checked={st.all} onChange={() => set({ all: !st.all, ...(st.all && !stat.menu ? { stat: keepStat(meta, st.ds, stat.family === 'pw' ? 'ntl_pw' : 'ntl_mean') } : {}) })} class="accent-[#dc4a63]" /> {s.allStats}
        </label>
        <button class={`btn !py-1.5 text-[13px] ${imgOn ? '!border-sand/60' : ''}`} disabled={!imgManifest} onClick={() => setImgOn(!imgOn)}
          title={imgManifest ? (es ? 'La luz de cada píxel de la serie' : 'The light in each pixel of the series') : ''} style={{ opacity: imgManifest ? 1 : 0.45 }}>
          {es ? 'Imagen satelital' : 'Satellite image'}
        </button>
      </div>

      <div class="grid gap-4 lg:grid-cols-[minmax(0,1fr)_380px]">
        {/* map column; content-start: the rows keep their own height when the side column is taller (the timeline
            would otherwise be stretched) */}
        <div class="grid gap-3 min-w-0 content-start">
          <div class="relative h-[440px] sm:h-[540px] lg:h-[max(520px,calc(100vh-240px))] lg:max-h-[700px]">
            <MapView topo={topo} level={level} colors={paintA.colors} undef={paintA.undef} selected={selId} compare={level === 'mun' ? st.cmp : []}
              swipe={st.mode === 'swipe' && paintB ? { colors: paintB.colors, undef: paintB.undef, labelA: String(st.y0), labelB: String(st.year) } : null}
              imagery={imagery} onPick={pick} fallbackLabel={s.mapFallback}
              onHover={(id, x, y) => setHover(id ? { id, x, y } : null)} />
            {hover && (
              <div class="absolute z-10 pointer-events-none card px-3 py-2 text-[12.5px] shadow-xl" style={{ left: Math.min(hover.x + 14, 520), top: hover.y + 14 }}>
                <div class="font-semibold text-ink">{hu ? hu.n : hover.id === 'nat' ? 'Bolivia' : hover.id}</div>
                {hu && <div class="text-ink-3">{deptNames[hu.d]}</div>}
                <div class="num mt-0.5">{st.mode === 'change' ? (hv === null ? '—' : changeFmt(hv as number)) : fv(hv)}</div>
              </div>
            )}
            {imagery
              ? <ImageLegend lang={lang} stretch={stretchAt(imgManifest.stretch, st.year)} />
              : <Legend lang={lang} scale={scale} mode={st.mode} isShare={isShare} unit={unitLbl} title={stat[lang].short} kind={scale?.kind ?? scaleKind} y0={st.y0} y1={st.year}
                  ratio={ratio} diffFmt={(x) => fmtDiff(meta, v, x, lang)}
                  zeroLabel={!vm || (vm.min ?? 0) <= 0 ? (isLight(meta, v) ? undefined : isShare ? (lang === 'es' ? '0 = nada iluminado' : '0 = none lit') : '0') : null}
                  undefLabel={st.mode !== 'change' && (vm?.missing ?? 0) > 0 ? `${lang === 'es' ? 'Sin valor' : 'No value'} (${noValueWhy(meta, v, lang === 'es')})` : undefined} />}
          </div>
          <Timeline ds={st.ds} lang={lang} year={st.year} onYear={onYear} from={st.y0} onFrom={onFrom} mode={st.mode} />
          {caveats.length > 0 && (
            <div class="text-[13px] text-ink-2 flex items-start gap-2">
              <span class="mt-[3px] inline-flex items-center justify-center w-4 h-4 rounded-full border border-ink-3 text-[10px] text-ink-3 shrink-0" aria-hidden="true">i</span>
              <div class="grid gap-1">
                {(showAllCaveats ? caveats : caveats.slice(0, 1)).map((c) => (
                  <span>{c.text}{c.code && <> <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={qualityHref(c.code)}>{c.code}</a></>}</span>
                ))}
              </div>
              {caveats.length > 1 && <button class="chip ml-1 shrink-0" onClick={() => setShowAllCaveats(!showAllCaveats)}>{showAllCaveats ? '−' : `+${caveats.length - 1}`}</button>}
            </div>
          )}
        </div>

        {/* readout column */}
        <aside class="grid gap-4 content-start min-w-0">
          <div class="card p-5">
            {level === 'mun' && !sel ? <p class="text-ink-2 text-[14px]">{s.clickMap}</p> : (
              <>
                <div class="eyebrow">{level === 'mun' ? `${deptNames[sel!.d]} · ${sel!.t === 'municipality' ? (es ? 'municipio' : 'municipality') : sel!.t === 'tioc' ? 'TIOC' : (es ? 'autonomía indígena' : 'indigenous autonomy')}` : level === 'dept' ? (es ? 'Departamento' : 'Department') : (es ? 'País' : 'Country')}</div>
                <h2 class="text-[22px] font-semibold leading-tight mt-1">{level === 'mun' ? sel!.n : selId === 'nat' ? 'Bolivia' : selId}</h2>
                <div class="mt-3 flex flex-wrap gap-1.5">
                  {badges(st.ds, st.year).map((b) => <span class={`chip ${b === 'partial' ? '!border-sand/50 !text-sand' : ''}`}>{(s.badge as any)[b]}</span>)}
                  {sel && sel.area < 50 && <span class="chip">{s.badge.small}</span>}
                </div>
                <div class="mt-4">
                  <div class="text-[12.5px] text-ink-2">{statName(meta, v, lang)} · {st.year}</div>
                  <div class="text-[34px] font-semibold num leading-tight mt-0.5">{st.mode === 'change' ? (() => { const c = changeOf(valueOf(selId!, st.y0), curV); return c === null ? '—' : changeFmt(c); })() : fv(curV)}</div>
                  {st.mode === 'change' && <div class="text-[12.5px] text-ink-3">{st.y0} → {st.year}</div>}
                  {showIvl && <div class="text-[12.5px] text-ink-2 num">{level === 'mun' ? s.rh.interval : (es ? 'Envolvente' : 'Envelope')}: {fv(ivl![0])} – {fv(ivl![1])}</div>}
                </div>
                <dl class="mt-4 grid grid-cols-2 gap-3 text-[13px]">
                  {level === 'mun' && rk && sel && st.mode !== 'change' && (
                    <div><dt class="text-ink-3">{s.rank}</dt><dd class="num text-ink"><span class="font-semibold">{rk.rank[idx[sel.i]] ?? '—'}</span> {s.of} {rk.n}</dd></div>
                  )}
                  {level === 'mun' && deptRank && st.mode !== 'change' && (
                    <div><dt class="text-ink-3">{s.rank} {s.inDept}</dt><dd class="num text-ink"><span class="font-semibold">{deptRank.rank ?? '—'}</span> {s.of} {deptRank.n}</dd></div>
                  )}
                  {st.mode === 'level' && (
                    <div><dt class="text-ink-3">{s.change} {w0}→{w1}</dt><dd class="num text-ink font-semibold">{w0 === w1 || chg === null ? '—' : changeFmt(chg)}</dd></div>
                  )}
                  {sel && <div><dt class="text-ink-3">{es ? 'Población, 1 jul 2024' : 'Population, 1 Jul 2024'}</dt><dd class="num text-ink">{int(sel.popc24, lang)}</dd></div>}
                </dl>
                {L && li >= 0 && (
                  <div class="mt-3 rounded-lg bg-surface-2/60 px-3 py-2 text-[12.5px] text-ink-2">
                    <span class="text-ink">{es ? (stat.family === 'pw' ? 'Enlace de los estadísticos de población' : 'Enlace de los estadísticos de área') : (stat.family === 'pw' ? 'Link of the people statistics' : 'Link of the area statistics')} {seam[0]}→{seam[1]}: ×{fmt(Math.exp(L.ln[li]), lang)}</span>
                    {' '}<span class="num">({s.rh.interval} ×{fmt(Math.exp(L.ln[li] - 1.96 * L.sd[li]), lang)} – ×{fmt(Math.exp(L.ln[li] + 1.96 * L.sd[li]), lang)})</span>
                    <div class="text-ink-3 mt-0.5">{L.id[li] ? s.rh.own : s.rh.prior} · <a class="underline hover:text-ink" href={link('methods', lang)}>{s.readMethods}</a></div>
                  </div>
                )}
                {sel && (
                  <div class="mt-4 flex flex-wrap gap-2">
                    <a class="btn btn-primary !py-1.5 text-[13px]" href={`${link('municipality', lang, sel.i)}${[st.ds !== DEFAULT_DS ? `ds=${st.ds}` : '', v !== DEFAULT_STAT ? `stat=${v}` : ''].filter(Boolean).join('&').replace(/^./, (c) => `?${c}`)}`}>{s.openProfile} →</a>
                    <a class="btn !py-1.5 text-[13px]" href={`${link('monthly', lang)}?u=${sel.i}`}>{s.nav.monthly} →</a>
                  </div>
                )}
                {level === 'mun' && (
                  <div class="mt-4">
                    <div class="text-[12px] text-ink-3 mb-1.5">{s.compareAdd} ({st.cmp.length}/4)</div>
                    <div class="flex flex-wrap gap-1.5 mb-2">
                      {st.cmp.map((c, k) => (
                        <button class="chip hover:border-white/40" onClick={() => set({ cmp: st.cmp.filter((x) => x !== c) })} title={s.compareRemove}>
                          <span class="w-2 h-2 rounded-full" style={{ background: COMPARE[(k + 1) % COMPARE.length] }} />{meta.units[idx[c]]?.n} ×
                        </button>
                      ))}
                    </div>
                    {st.cmp.length < 4 && <Search lang={lang} compact hotkey={false} placeholder={es ? '+ añadir municipio' : '+ add a municipality'}
                      onPick={(u) => { if (u.i !== st.unit && !st.cmp.includes(u.i)) set({ cmp: [...st.cmp, u.i] }); }} />}
                  </div>
                )}
              </>
            )}
          </div>

          <div class="card p-4">
            <div class="flex items-center justify-between mb-1">
              <h3 class="text-[14px] font-semibold">{es ? 'Trayectoria 1992–2024' : 'Trajectory 1992–2024'}</h3>
              {rh && <label class="ml-auto mr-2 flex items-center gap-1.5 text-[12px] text-ink-2 cursor-pointer">
                <input type="checkbox" checked={showOrig} onChange={() => setShowOrig(!showOrig)} class="accent-[#dc4a63]" />{es ? 'Ver el original' : 'Show the original'}</label>}
              <div class="seg !p-[2px]"><button aria-pressed={!tableView} onClick={() => setTableView(false)}>{s.chart}</button><button aria-pressed={tableView} onClick={() => setTableView(true)}>{s.table}</button></div>
            </div>
            {!tableView ? (
              <>
                <PlotBox label={es ? 'Trayectoria' : 'Trajectory'} height={270}
                  deps={[series, bandRows, st.ds, v, scaleKind, lang, level]}
                  build={(w) => trajectory({ ds: st.ds, lang, years: meta.years, series, bands: level === 'mun' ? bandRows : null, bandColor: sColor,
                    log: scaleKind === 'log', width: w, height: 270, format: (x) => fv(x), eraLabels: (isRH(st.ds) ? s.eraRH : s.era)[seriesOf(st.ds)] as any, stepLabel: s.step2017 })} />
                <div class="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11.5px] text-ink-2">
                  {series.map((x) => <span class="inline-flex items-center gap-1.5"><span class="w-3 h-[2px]" style={x.dash ? { borderTop: `2px dashed ${x.color}` } : { background: x.color }} />{x.label}</span>)}
                  {series.some((x) => x.lo) && <span class="inline-flex items-center gap-1.5"><span class="w-3 h-2 rounded-sm" style={{ background: ACCENT, opacity: 0.3 }} />{level === 'mun' ? s.rh.band : s.rh.bandAgg}</span>}
                  {level === 'mun' && <><span class="inline-flex items-center gap-1.5"><span class="w-3 h-2 rounded-sm" style={{ background: sColor, opacity: 0.35 }} />{s.p1090} / {s.p2575}</span>
                    <span class="inline-flex items-center gap-1.5"><span class="w-3 border-t border-dashed border-ink-3" />{es ? 'Municipio mediano' : 'Median municipality'}</span></>}
                </div>
              </>
            ) : (
              <div class="max-h-[300px] overflow-auto text-[12.5px]" tabIndex={0}>
                <table class="w-full num"><thead class="text-ink-3 sticky top-0 bg-surface-1"><tr><th class="text-left py-1">{s.year}</th>{series.map((x) => <th class="text-right py-1">{x.label}</th>)}</tr></thead>
                  <tbody>{meta.years.map((y, j) => <tr class={`border-t border-white/5 ${isPartial(st.ds, y) ? 'text-sand' : ''}`}><td class="py-1">{y}{eraOf(st.ds, y) === 2 && eraOf(st.ds, y - 1) === 1 ? ' ▸' : ''}</td>{series.map((x) => <td class="text-right">{fv(x.values[j])}</td>)}</tr>)}</tbody></table>
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* lists and distribution */}
      <div class={`grid gap-4 ${level === 'mun' ? 'lg:grid-cols-3' : 'lg:grid-cols-2'}`}>
        <div class="card p-4">
          <h3 class="text-[14px] font-semibold mb-2">{st.mode === 'change' ? (es ? 'Mayor crecimiento' : 'Largest growth') : level === 'mun' ? s.top10 : s.level[level]} <span class="text-ink-3 font-normal">· {st.mode === 'change' ? `${st.y0}→${st.year}` : st.year}</span></h3>
          <PlotBox label="Top 10" height={260} deps={[sorted, st.mode, lang, selId]}
            build={(w) => rankBars({ rows: level === 'mun' ? sorted.slice(0, 10) : sorted, color: sColor, width: w, lang, selected: selId, diverging: st.mode === 'change',
              format: st.mode === 'change' ? changeFmt : (x) => fv(x), onPick: level === 'mun' ? pick : undefined })} />
        </div>
        {level === 'mun' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{st.mode === 'change' ? (es ? 'Mayor caída' : 'Largest decline') : s.bottom10} <span class="text-ink-3 font-normal">· {st.mode === 'change' ? `${st.y0}→${st.year}` : st.year}</span></h3>
            <PlotBox label="Bottom 10" height={260} deps={[sorted, st.mode, lang, selId]}
              build={(w) => rankBars({ rows: sorted.slice(-10).reverse(), color: sColor, width: w, lang, selected: selId, diverging: st.mode === 'change',
                format: st.mode === 'change' ? changeFmt : (x) => fv(x), onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode !== 'change' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{s.distribution} <span class="text-ink-3 font-normal">· {st.year}</span></h3>
            <PlotBox label={s.distribution} height={300} deps={[listRows, selId, lang, scaleKind]}
              build={(w) => deptStrip({ rows: listRows as any, depts: meta.depts.map((d) => d.name), color: sColor, log: scaleKind === 'log', width: w, lang, format: (x) => fv(x), selected: selId, onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode === 'change' && (
          <div class="card p-4 text-[13.5px] text-ink-2 leading-relaxed">
            <h3 class="text-[14px] font-semibold mb-2 text-ink">{es ? 'Cómo leer el cambio' : 'How to read change'}</h3>
            <p>{ratio ? (es
              ? 'El cambio se mide en puntos logarítmicos, ln((x₁+ε)/(x₀+ε)), y se muestra como porcentaje, siempre dentro de una era: las dos eras vienen de instrumentos distintos.'
              : 'Change is measured in log points, ln((x₁+ε)/(x₀+ε)), and shown as a percentage, always within one era: the two eras come from different instruments.')
              : (es ? `El cambio de ${isShare ? 'una proporción' : 'este estadístico'} se mide como diferencia, x₁ − x₀${isShare ? ' (en puntos porcentuales)' : ''}, siempre dentro de una era: las dos eras vienen de instrumentos distintos.`
                : `The change of ${isShare ? 'a share' : 'this statistic'} is measured as a difference, x₁ − x₀${isShare ? ' (in percentage points)' : ''}, always within one era: the two eras come from different instruments.`)}</p>
            <p class="mt-2">{s.acrossSeam}</p>
            {ratio && <p class="mt-2">ε = {fmt(epsCh, lang)} {unitLbl} ({vm?.eps !== null && vm?.eps !== undefined ? (es ? 'el del cuaderno de anomalías del conjunto' : 'the dataset’s anomaly notebook') : (es ? 'fijado por el sitio: el 10 % de la mediana de los valores positivos' : 'set by the site: 10 % of the median positive value')})</p>}
          </div>
        )}
      </div>
    </div>
  );
}

/** Legend of the satellite image layer: the era's log stretch of scripts/imagery.py, from its manifest. */
function ImageLegend({ lang, stretch: st }: { lang: Lang; stretch: FrameStretch }) {
  const es = lang === 'es';
  const pos = (v: number) => stretchPos(st, v);
  return (
    <div class="absolute left-3 bottom-3 z-10 card !bg-night/85 backdrop-blur px-3 py-2.5 max-w-[calc(100%-24px)] w-[330px]">
      <div class="text-[12px] text-ink font-semibold">{es ? 'Luz en cada píxel' : 'Light in each pixel'}<span class="text-ink-3 font-normal"> · {st.units}</span></div>
      <div class="mt-1.5 h-[10px] rounded-sm" style={{ background: `linear-gradient(90deg, ${st.stops.map(([p, c]) => `${c} ${p * 100}%`).join(', ')})` }} />
      <div class="relative h-[14px] mt-0.5 text-[9.5px] text-ink-3 num">
        {st.ticks.map((v, i) => (
          <span class="absolute whitespace-nowrap" style={{ left: `${pos(v)}%`, transform: i === 0 ? 'none' : i === st.ticks.length - 1 ? 'translateX(-100%)' : 'translateX(-50%)' }}>{i === st.ticks.length - 1 ? '≥' : ''}{v}</span>
        ))}
      </div>
      <div class="mt-1.5 text-[10.5px] text-ink-3">{es ? `Escala logarítmica de esta era, ${st.from}–${st.to} · todo píxel con luz se dibuja · blanco: el 5 % más brillante · píxeles tal como los registra la serie` : `Log scale for this era, ${st.from}–${st.to} · every pixel with light is drawn · white: the brightest 5 % · pixels as the series records them`}</div>
    </div>
  );
}

function Legend({ lang, scale, mode, isShare, unit, title, kind, y0, y1, undefLabel, zeroLabel, ratio = true, diffFmt }: { lang: Lang; scale: ClassScale | null; mode: Mode; isShare: boolean; unit: string; title: string; kind: string;
  y0: number; y1: number; undefLabel?: string; zeroLabel?: string | null; ratio?: boolean; diffFmt?: (x: number) => string }) {
  const s = t(lang);
  if (!scale) return null;
  const lab = (v: number) => (isShare ? `${fmt(v * 100, lang)}%` : fmt(v, lang));
  const ramp = mode === 'change' ? DIVERGING : NIGHT;
  const ticks = mode === 'change' ? (ratio ? CHANGE_BREAKS.map((b) => signedPct(Math.expm1(b), lang)) : DIFF_BREAKS.map((b) => (diffFmt ? diffFmt(b) : String(b)))) : scale.breaks.map(lab);
  return (
    <div class="absolute left-3 bottom-3 z-10 card !bg-night/85 backdrop-blur px-3 py-2.5 max-w-[calc(100%-24px)] w-[330px]">
      <div class="text-[12px] text-ink font-semibold">{title}{!isShare && unit && mode !== 'change' ? <span class="text-ink-3 font-normal"> · {unit}</span> : null}{mode === 'change' ? <span class="text-ink-3 font-normal"> · {y0}→{y1}</span> : null}</div>
      <div class="mt-1.5 flex h-[10px] rounded-sm overflow-hidden">{ramp.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
      <div class="relative h-[14px] mt-0.5 text-[9.5px] text-ink-3 num">
        {ticks.map((tk, i) => (mode === 'change' || [1, 3, 5].includes(i) ? <span class="absolute -translate-x-1/2 whitespace-nowrap" style={{ left: `${((i + 1) / ramp.length) * 100}%` }}>{tk}</span> : null))}
        {mode !== 'change' && <span class="absolute right-0 whitespace-nowrap">≥{lab(scale.max)}</span>}
      </div>
      <div class="mt-1.5 flex flex-wrap gap-x-3 gap-y-1 text-[10.5px] text-ink-2">
        {mode !== 'change' && zeroLabel !== null && <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px]" style={{ background: DARK0 }} />{zeroLabel ?? s.legend.dark}</span>}
        <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px] border border-white/10" style={{ background: 'repeating-linear-gradient(135deg, rgba(169,190,187,.55) 0 1px, #0e2125 1px 4px)' }} />{undefLabel ?? s.legend.undef}</span>
        <span class="text-ink-3">{mode === 'change' ? (ratio ? s.legend.change : (lang === 'es' ? 'Cambio: diferencia' : 'Change: difference')) : kind === 'log' ? s.legend.log : kind === 'quantile' ? (lang === 'es' ? 'Clases fijas para los 33 años: cada una, un noveno de las unidades-año por encima de 0' : 'Fixed classes for all 33 years: each a ninth of the unit-years above 0') : s.legend.classes}</span>
      </div>
    </div>
  );
}
