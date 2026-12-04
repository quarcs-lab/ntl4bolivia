// The explorer: one map, one year, one measure, one dataset at a time; everything else follows.
// Eight datasets (series x original/reharmonized x plain/PW mean), chosen with the dataset switch (?ds=);
// each shows its own measure and its series' auxiliaries (total light, lit share, ...: original scale).
// Change is read within one era, in every dataset.
import { useEffect, useMemo, useState } from 'preact/hooks';
import MapView, { type Level } from './MapView';
import Timeline from './Timeline';
import Search from './Search';
import { PlotBox, trajectory, rankBars, deptStrip, type Series } from './charts';
import { loadAgg, loadCore, loadGeo, loadMeta, loadVar, measuresFor, panelOf, varMeta, unitUnits, limitOf, epsOf, type Agg, type Core, type Meta, type Measure } from '../lib/data';
import { badges, changeWindow, crossesStep, eraOf, isPartial, defaultWindow, seamOf, seriesOf, isRH, isDataset, originalOf, DEFAULT_DS, type DS, type DatasetId } from '../lib/eras';
import { DatasetSwitch, DatasetNote, keepMeasure } from './analysis';
import { stretchAt, stretchPos, type FrameStretch } from '../lib/imagery';
import { seqScale, changeColor, logChange, CHANGE_BREAKS, type ClassScale } from '../lib/scales';
import { NIGHT, DIVERGING, DARK0, SERIES, COMPARE, INK, ACCENT, ORIGINAL } from '../lib/palette';
import { bands, ranks, finite } from '../lib/stats';
import { fmt, signedPct, int, type Lang } from '../lib/format';
import { asset, link } from '../lib/links';
import { t } from '../i18n/ui';

type Mode = 'level' | 'change' | 'swipe';
/** v = '' means the dataset's own measure. */
type State = { ds: DatasetId; v: string; year: number; level: Level; mode: Mode; y0: number; unit: string | null; cmp: string[]; adv: boolean };
const DEFAULT: State = { ds: DEFAULT_DS, v: '', year: 2024, level: 'mun', mode: 'level', y0: 2013, unit: '020101', cmp: [], adv: false };
const imageryFolder = (ds: DS) => (seriesOf(ds) === 'viirs-like' ? 'viirslike' : 'dmsplike');

function readUrl(): Partial<State> {
  const q = new URLSearchParams(location.search), o: Partial<State> = {};
  const ds = q.get('ds'); if (ds && isDataset(ds)) o.ds = ds;
  if (q.get('var')) o.v = q.get('var')!;
  const y = +q.get('year')!; if (y >= 1992 && y <= 2024) o.year = y;
  const lv = q.get('level'); if (lv === 'dept' || lv === 'nat') o.level = lv;
  const m = q.get('mode'); if (m === 'change' || m === 'swipe') o.mode = m;
  const y0 = +q.get('y0')!; if (y0 >= 1992 && y0 <= 2024) o.y0 = y0;
  const u = q.get('unit'); if (u && /^\d{5,6}$/.test(u)) o.unit = u.padStart(6, '0');
  if (q.get('cmp')) o.cmp = q.get('cmp')!.split(',').filter((x) => /^\d{6}$/.test(x)).slice(0, 4);
  if (q.get('adv') === '1') o.adv = true;
  return o;
}
function writeUrl(s: State, measure: string) {
  const q = new URLSearchParams();
  if (s.ds !== DEFAULT.ds) q.set('ds', s.ds);
  if (s.v && s.v !== measure) q.set('var', s.v);
  if (s.year !== DEFAULT.year) q.set('year', String(s.year));
  if (s.level !== 'mun') q.set('level', s.level);
  if (s.mode !== 'level') { q.set('mode', s.mode); q.set('y0', String(s.y0)); }
  if (s.unit && s.unit !== DEFAULT.unit) q.set('unit', s.unit);
  if (s.cmp.length) q.set('cmp', s.cmp.join(','));
  if (s.adv) q.set('adv', '1');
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
  const [core, setCore] = useState<Partial<Record<DS, Core>>>({});
  const [agg, setAgg] = useState<Partial<Record<DS, Agg>>>({});
  const [extra, setExtra] = useState<Record<string, (number | null)[][]>>({});
  const [hover, setHover] = useState<{ id: string; x: number; y: number } | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [showAllCaveats, setShowAllCaveats] = useState(false);
  const [tableView, setTableView] = useState(false);
  const [imgManifest, setImgManifest] = useState<any>(null);
  const [imgOn, setImgOn] = useState(false);
  const [showOrig, setShowOrig] = useState(false);

  const need = (k: DS) => {
    if (!core[k]) loadCore(k).then((c) => setCore((o) => ({ ...o, [k]: c }))).catch((e) => setErr(String(e)));
    if (!agg[k]) loadAgg(k).then((a) => setAgg((o) => ({ ...o, [k]: a }))).catch(() => {});
  };
  useEffect(() => { Promise.all([loadMeta(), loadGeo()]).then(([m, g]) => { setMeta(m); setTopo(g); }).catch((e) => setErr(String(e))); }, []);
  useEffect(() => {
    need(st.ds); need(seriesOf(st.ds));
    setImgManifest(null);
    fetch(asset(`imagery/${imageryFolder(st.ds)}/manifest.json`)).then((r) => (r.ok ? r.json() : null)).then(setImgManifest).catch(() => setImgManifest(null));
  }, [st.ds]);
  const dsMeta = meta?.datasets[st.ds];
  const measure = dsMeta?.measure ?? '';
  const v = st.v || measure;
  // the original counterpart (same series and weight), drawn behind a reharmonized trajectory on request
  const origDs = originalOf(st.ds);
  const onOwn = v === measure;
  useEffect(() => { if (showOrig && isRH(st.ds) && onOwn) need(origDs); }, [showOrig, st.ds, onOwn]);
  useEffect(() => { if (urlState && meta) writeUrl(st, measure); }, [st, meta]);

  const measures = useMemo(() => (meta ? measuresFor(meta, st.ds) : []), [meta, st.ds]);
  const m: Measure | undefined = measures.find((x) => x.id === v);
  const pk: DS = meta ? panelOf(meta, st.ds, v) : st.ds;
  const C = core[pk], A = agg[pk], own = core[st.ds];
  const curated = !!m;
  // "Other columns": one file per column, loaded on demand
  const key = `${st.ds}/${v}`;
  useEffect(() => { if (meta && !m && dsMeta?.vars[v] && !extra[key]) loadVar(st.ds, v).then((d) => setExtra((o) => ({ ...o, [key]: d.data }))).catch(() => {}); }, [meta, v, st.ds]);
  const cube = (curated ? C?.data[v] : extra[key]) as (number | null)[][] | undefined;
  const level: Level = curated ? st.level : 'mun';
  const yi = st.year - 1992;

  const vm = meta ? varMeta(meta, st.ds, v) : undefined;
  const scaleKind: 'log' | 'linear' = m ? m.scale : (vm && (vm.min ?? 0) >= 0 && (vm.max ?? 0) > 1 && !/^adj|flag/.test(v) ? 'log' : 'linear');
  const unitLbl = meta && m ? unitUnits(meta, st.ds, m) : vm?.units ?? '';
  const isShare = m?.unit === 'share';
  const fv = (x: number | null | undefined) => (isShare && x !== null && x !== undefined ? `${fmt(x * 100, lang)}%` : fmt(x, lang, unitLbl));

  const deptNames = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.code, d.name])) : {}), [meta]);
  const deptCodeByName = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.name, d.code])) : {}), [meta]);
  const idx = useMemo(() => (meta ? Object.fromEntries(meta.units.map((u, i) => [u.i, i])) : {}), [meta]);

  // colour scale: fixed per dataset x measure x level over all 33 years
  const scale: ClassScale | null = useMemo(() => {
    if (!vm || !cube) return null;
    const eps = epsOf(vm);
    if (level === 'mun') return seqScale(scaleKind, eps, scaleKind === 'linear' ? Math.min(vm.p995 ?? vm.max ?? 1, vm.max ?? 1) || 1 : (vm.p995 ?? vm.max ?? 1), scaleKind === 'log' ? vm.p005 ?? 0 : 0);
    const vals = finite(level === 'dept' && A ? Object.values(A.dept).flatMap((d) => d[v] ?? []) : (A?.nat[v] ?? []));
    const pos = vals.filter((x) => x > 0).sort((a, b) => a - b);
    return seqScale(scaleKind, pos.length ? pos[Math.floor(pos.length / 2)] * 0.1 : eps, Math.max(...vals, 1e-9), scaleKind === 'log' && pos.length ? pos[0] : 0);
  }, [vm, cube, level, A, v, scaleKind]);
  const epsCh = epsOf(vm);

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
        const lp = logChange(valueOf(id, st.y0), valueOf(id, y), epsCh);
        colors[id] = changeColor(lp); if (lp === null) undef.add(id);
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
  const chg = selId ? logChange(valueOf(selId, w0), valueOf(selId, w1), epsCh) : null;
  // reharmonized, on the dataset's own measure: the value's 95 % interval (era 1) and the unit's link
  const rh = isRH(st.ds) && onOwn;
  const boundOf = (b: 'lo' | 'hi', id: string, y: number) => {
    const j = y - 1992;
    if (level === 'mun') { const i = idx[id]; return i === undefined ? null : own?.[b]?.[v]?.[i]?.[j] ?? null; }
    if (level === 'dept') return A?.dept[String(deptCodeByName[id] ?? id)]?.[b]?.[j] ?? null;
    return A?.nat[b]?.[j] ?? null;
  };
  const ivl = rh && selId && st.mode !== 'change' ? [boundOf('lo', selId, st.year), boundOf('hi', selId, st.year)] as const : null;
  const showIvl = !!ivl && ivl[0] !== null && ivl[1] !== null && (ivl[0] !== curV || ivl[1] !== curV);
  const L = rh && sel && own?.link ? own.link : null;
  const li = sel ? idx[sel.i] : -1;
  const dark = L && li >= 0 ? L.dark[li][yi] === 1 : false;

  // ---- caveats: one line, the rest behind "+n"
  const lim = (topic: string) => (meta ? limitOf(meta, st.ds, topic) : undefined);
  const caveats: { text: string; code?: string }[] = [];
  if (dark) caveats.push({ text: s.rh.dark });
  if (isPartial(st.ds, st.year) || (st.mode !== 'level' && isPartial(st.ds, st.y0))) caveats.push({ text: s.partialNote, code: lim('partial')?.code });
  if (st.mode !== 'level' && crossesStep(st.y0, st.year, st.ds)) caveats.push({ text: s.crossStep, code: lim('step')?.code });
  if (sel && sel.area < 50) caveats.push({ text: es ? `Unidad pequeña (${fmt(sel.area, lang)} km²): pocos píxeles; lea los cambios con cuidado.` : `Small unit (${fmt(sel.area, lang)} km²): few pixels; read changes with care.`, code: lim('small')?.code });
  if (m) caveats.push({ text: m[lang].caveat, code: lim(m.limit)?.code });

  // ---- trajectories
  const origV = meta ? meta.datasets[origDs].measure : '';
  const O = core[origDs], OA = agg[origDs];
  const series: Series[] = useMemo(() => {
    if (!meta || !cube) return [];
    const out: Series[] = [];
    const withOrig = rh && showOrig;
    if (level === 'mun') {
      if (sel) {
        const i = idx[sel.i];
        out.push({ id: sel.i, label: sel.n, color: ACCENT, values: cube[i], width: 2.4, dots: true,
          ...(rh && own?.lo?.[v] ? { lo: own.lo[v][i], hi: own.hi![v][i] } : {}) });
        if (withOrig && O?.data[origV]) out.push({ id: 'orig', label: `${sel.n} · ${origDs}`, color: ORIGINAL, values: O.data[origV][i], width: 1.5, dash: '4,3' });
        if (A?.dept[String(sel.d)]?.[v] && m?.unit === 'bright')
          out.push({ id: 'dept', label: `${deptNames[sel.d]} (${es ? 'departamento' : 'department'})`, color: INK[2], values: A.dept[String(sel.d)][v], width: 1.4, dash: '1.5,2.5' });
      }
      st.cmp.forEach((c, k) => { const i = idx[c]; if (i !== undefined) out.push({ id: c, label: meta.units[i].n, color: COMPARE[(k + 1) % COMPARE.length], values: cube[i], width: 1.8 }); });
    } else if (level === 'dept' && A) {
      const code = deptCodeByName[selId!];
      if (code !== undefined) {
        const d = A.dept[String(code)];
        out.push({ id: 'd', label: selId!, color: ACCENT, values: d[v], width: 2.4, dots: true, ...(rh && d.lo ? { lo: d.lo, hi: d.hi } : {}) });
        if (withOrig && OA?.dept[String(code)]?.[origV]) out.push({ id: 'orig', label: `${selId} · ${origDs}`, color: ORIGINAL, values: OA.dept[String(code)][origV], width: 1.5, dash: '4,3' });
      }
      out.push({ id: 'nat', label: 'Bolivia', color: INK[2], values: A.nat[v], width: 1.6 });
    } else if (A) {
      out.push({ id: 'nat', label: 'Bolivia', color: ACCENT, values: A.nat[v], width: 2.4, dots: true, ...(rh && A.nat.lo ? { lo: A.nat.lo, hi: A.nat.hi } : {}) });
      if (withOrig && OA?.nat[origV]) out.push({ id: 'orig', label: `Bolivia · ${origDs}`, color: ORIGINAL, values: OA.nat[origV], width: 1.5, dash: '4,3' });
    }
    return out;
  }, [meta, cube, level, sel?.i, selId, st.cmp, A, v, showOrig, O, OA, rh, own]);

  // ---- ranked lists
  const listRows = useMemo(() => {
    if (!meta || !cube) return [];
    return ids.map((id) => {
      const x = st.mode === 'level' ? valueOf(id, st.year) : logChange(valueOf(id, st.y0), valueOf(id, st.year), epsCh);
      const u = level === 'mun' ? meta.units[idx[id]] : null;
      return { id, name: u ? u.n : id === 'nat' ? 'Bolivia' : id, sub: u ? deptNames[u.d] : undefined, v: x as number | null, dept: u ? deptNames[u.d] : id };
    });
  }, [meta, cube, ids, st.year, st.y0, st.mode, A, v]);
  const sorted = useMemo(() => listRows.filter((r) => r.v !== null && Number.isFinite(r.v)).sort((a, b) => (b.v as number) - (a.v as number)), [listRows]);
  const changeFmt = (x: number) => signedPct(Math.expm1(x), lang);

  if (err) return <div class="card p-6 text-ink-2">{es ? 'No se pudieron cargar los datos' : 'Could not load the data'}: {err}</div>;
  if (!meta || !topo || !own || !cube) return <div class="card p-10 text-center text-ink-2 animate-pulse">{s.loading}</div>;

  const hu = hover && (level === 'mun' ? meta.units[idx[hover.id]] : null);
  const hv = hover ? (st.mode === 'change' ? logChange(valueOf(hover.id, st.y0), valueOf(hover.id, st.year), epsCh) : valueOf(hover.id, st.mode === 'swipe' && hover.x < 0 ? st.y0 : st.year)) : null;
  const allVars = st.adv ? Object.keys(dsMeta!.vars).filter((k) => !measures.some((x) => x.id === k)) : [];
  const setDs = (d: DatasetId) => {
    const keep = st.v && (keepMeasure(meta, d, st.v) === st.v || (st.adv && meta.datasets[d].vars[st.v])) ? st.v : '';
    const p: Partial<State> = { ds: d, v: keep };
    if (st.mode === 'change') [p.y0, p.year] = changeWindow(d, st.y0, st.year);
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
      {/* dataset: series x original/reharmonized x plain/PW mean */}
      <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
        <DatasetSwitch ds={st.ds} set={setDs} lang={lang} />
        <a href={link('data', lang, st.ds)} class="chip !text-[12px] font-mono hover:!text-ink">{st.ds}</a>
        <a class="ml-auto text-[13px] text-sand hover:underline" href={link('evaluation', lang)}>{s.which} →</a>
      </div>
      <DatasetNote ds={st.ds} lang={lang} />
      {/* controls */}
      <div class="flex flex-wrap items-center gap-2.5">
        <select class="ctl max-w-[300px]" aria-label={s.measure} value={v} onChange={(e) => { const x = (e.target as HTMLSelectElement).value; set({ v: x === measure ? '' : x }); }}>
          <optgroup label={es ? 'Medida del conjunto' : 'The dataset’s measure'}>
            {measures.filter((x) => x.panels.includes(st.ds)).map((x) => <option value={x.id}>{x[lang].name}</option>)}
          </optgroup>
          <optgroup label={s.aux}>
            {measures.filter((x) => !x.panels.includes(st.ds)).map((x) => <option value={x.id}>{x[lang].name}</option>)}
          </optgroup>
          {st.adv && allVars.length > 0 && <optgroup label={s.allVars}>{allVars.map((k) => <option value={k}>{k}</option>)}</optgroup>}
        </select>
        <div class="seg" role="group" aria-label="Level">
          {(['mun', 'dept', 'nat'] as Level[]).map((l) => <button aria-pressed={level === l} disabled={!curated && l !== 'mun'} onClick={() => set({ level: l })}>{s.level[l]}</button>)}
        </div>
        <div class="seg" role="group" aria-label="Mode">
          {(['level', 'change', 'swipe'] as Mode[]).map((x) => <button aria-pressed={st.mode === x} onClick={() => setMode(x)}>{s.mode[x]}</button>)}
        </div>
        <label class="flex items-center gap-1.5 text-[13px] text-ink-2 ml-1 cursor-pointer">
          <input type="checkbox" checked={st.adv} onChange={() => set({ adv: !st.adv, v: st.adv && !m ? '' : st.v })} class="accent-[#dc4a63]" /> {s.allVars}
        </label>
        <button class={`btn !py-1.5 text-[13px] ${imgOn ? '!border-sand/60' : ''}`} disabled={!imgManifest} onClick={() => setImgOn(!imgOn)}
          title={imgManifest ? (es ? 'La luz de cada píxel de la serie' : 'The light in each pixel of the series') : ''} style={{ opacity: imgManifest ? 1 : 0.45 }}>
          {es ? 'Imagen satelital' : 'Satellite image'}
        </button>
      </div>

      <div class="grid gap-4 lg:grid-cols-[minmax(0,1fr)_380px]">
        {/* map column */}
        <div class="grid gap-3 min-w-0">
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
              : <Legend lang={lang} scale={scale} mode={st.mode} isShare={isShare} unit={unitLbl} title={m ? m[lang].short : v} kind={scaleKind} y0={st.y0} y1={st.year} />}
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
                  <div class="text-[12.5px] text-ink-2">{m ? m[lang].name : v} · {st.year}</div>
                  <div class="text-[34px] font-semibold num leading-tight mt-0.5">{st.mode === 'change' ? (() => { const c = logChange(valueOf(selId!, st.y0), curV, epsCh); return c === null ? '—' : changeFmt(c); })() : fv(curV)}</div>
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
                    <span class="text-ink">{es ? 'Enlace' : 'Link'} {seam[0]}→{seam[1]}: ×{fmt(Math.exp(L.ln[li]), lang)}</span>
                    {' '}<span class="num">({s.rh.interval} ×{fmt(Math.exp(L.ln[li] - 1.96 * L.sd[li]), lang)} – ×{fmt(Math.exp(L.ln[li] + 1.96 * L.sd[li]), lang)})</span>
                    <div class="text-ink-3 mt-0.5">{L.id[li] ? s.rh.own : s.rh.prior} · <a class="underline hover:text-ink" href={link('methods', lang)}>{s.readMethods}</a></div>
                  </div>
                )}
                {sel && (
                  <div class="mt-4 flex flex-wrap gap-2">
                    <a class="btn btn-primary !py-1.5 text-[13px]" href={`${link('municipality', lang, sel.i)}${st.ds !== DEFAULT_DS ? `?ds=${st.ds}` : ''}`}>{s.openProfile} →</a>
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
                  deps={[series, bandRows, st.ds, scaleKind, lang, level]}
                  build={(w) => trajectory({ ds: st.ds, lang, years: meta.years, series, bands: level === 'mun' ? bandRows : null, bandColor: sColor,
                    log: scaleKind === 'log', width: w, height: 270, unit: isShare ? undefined : unitLbl, eraLabels: (isRH(pk) ? s.eraRH : s.era)[seriesOf(st.ds)] as any, stepLabel: s.step2017 })} />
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
            build={(w) => rankBars({ rows: level === 'mun' ? sorted.slice(0, 10) : sorted, color: sColor, width: w, lang, unit: unitLbl, selected: selId, diverging: st.mode === 'change',
              format: st.mode === 'change' ? changeFmt : isShare ? (x) => `${fmt(x * 100, lang)}%` : undefined, onPick: level === 'mun' ? pick : undefined })} />
        </div>
        {level === 'mun' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{st.mode === 'change' ? (es ? 'Mayor caída' : 'Largest decline') : s.bottom10} <span class="text-ink-3 font-normal">· {st.mode === 'change' ? `${st.y0}→${st.year}` : st.year}</span></h3>
            <PlotBox label="Bottom 10" height={260} deps={[sorted, st.mode, lang, selId]}
              build={(w) => rankBars({ rows: sorted.slice(-10).reverse(), color: sColor, width: w, lang, unit: unitLbl, selected: selId, diverging: st.mode === 'change',
                format: st.mode === 'change' ? changeFmt : isShare ? (x) => `${fmt(x * 100, lang)}%` : undefined, onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode !== 'change' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{s.distribution} <span class="text-ink-3 font-normal">· {st.year}</span></h3>
            <PlotBox label={s.distribution} height={300} deps={[listRows, selId, lang, scaleKind]}
              build={(w) => deptStrip({ rows: listRows as any, depts: meta.depts.map((d) => d.name), color: sColor, log: scaleKind === 'log', width: w, lang, unit: unitLbl, selected: selId, onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode === 'change' && (
          <div class="card p-4 text-[13.5px] text-ink-2 leading-relaxed">
            <h3 class="text-[14px] font-semibold mb-2 text-ink">{es ? 'Cómo leer el cambio' : 'How to read change'}</h3>
            <p>{es
              ? 'El cambio se mide en puntos logarítmicos, ln((x₁+ε)/(x₀+ε)), y se muestra como porcentaje, siempre dentro de una era: las dos eras vienen de instrumentos distintos.'
              : 'Change is measured in log points, ln((x₁+ε)/(x₀+ε)), and shown as a percentage, always within one era: the two eras come from different instruments.'}</p>
            <p class="mt-2">{s.acrossSeam}</p>
            <p class="mt-2">ε = {fmt(epsCh, lang)} {unitLbl} ({vm?.eps !== null && vm?.eps !== undefined ? (es ? 'el del cuaderno de anomalías del conjunto' : 'the dataset’s anomaly notebook') : (es ? 'fijado por el sitio: el 10 % de la mediana de los valores positivos' : 'set by the site: 10 % of the median positive value')})</p>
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

function Legend({ lang, scale, mode, isShare, unit, title, kind, y0, y1, undefLabel }: { lang: Lang; scale: ClassScale | null; mode: Mode; isShare: boolean; unit: string; title: string; kind: string; y0: number; y1: number; undefLabel?: string }) {
  const s = t(lang);
  if (!scale) return null;
  const lab = (v: number) => (isShare ? `${fmt(v * 100, lang)}%` : fmt(v, lang));
  const ramp = mode === 'change' ? DIVERGING : NIGHT;
  const ticks = mode === 'change' ? CHANGE_BREAKS.map((b) => signedPct(Math.expm1(b), lang)) : scale.breaks.map(lab);
  return (
    <div class="absolute left-3 bottom-3 z-10 card !bg-night/85 backdrop-blur px-3 py-2.5 max-w-[calc(100%-24px)] w-[330px]">
      <div class="text-[12px] text-ink font-semibold">{title}{!isShare && unit && mode !== 'change' ? <span class="text-ink-3 font-normal"> · {unit}</span> : null}{mode === 'change' ? <span class="text-ink-3 font-normal"> · {y0}→{y1}</span> : null}</div>
      <div class="mt-1.5 flex h-[10px] rounded-sm overflow-hidden">{ramp.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
      <div class="relative h-[14px] mt-0.5 text-[9.5px] text-ink-3 num">
        {ticks.map((tk, i) => (mode === 'change' || [1, 3, 5].includes(i) ? <span class="absolute -translate-x-1/2 whitespace-nowrap" style={{ left: `${((i + 1) / ramp.length) * 100}%` }}>{tk}</span> : null))}
        {mode !== 'change' && <span class="absolute right-0 whitespace-nowrap">≥{lab(scale.max)}</span>}
      </div>
      <div class="mt-1.5 flex flex-wrap gap-x-3 gap-y-1 text-[10.5px] text-ink-2">
        {mode !== 'change' && <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px]" style={{ background: DARK0 }} />{s.legend.dark}</span>}
        <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px] border border-white/10" style={{ background: 'repeating-linear-gradient(135deg, rgba(169,190,187,.55) 0 1px, #0e2125 1px 4px)' }} />{undefLabel ?? s.legend.undef}</span>
        <span class="text-ink-3">{mode === 'change' ? s.legend.change : kind === 'log' ? s.legend.log : s.legend.classes}</span>
      </div>
    </div>
  );
}
