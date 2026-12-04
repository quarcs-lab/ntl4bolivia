// The explorer: one map, one year, one measure, one dataset at a time; everything else follows.
// The reharmonized panels are the default; the original panels sit behind a tab (?ed=orig).
import { useEffect, useMemo, useState } from 'preact/hooks';
import MapView, { type Level } from './MapView';
import Timeline from './Timeline';
import Search from './Search';
import { PlotBox, trajectory, rankBars, deptStrip, type Series } from './charts';
import { loadAgg, loadCore, loadGeo, loadMeta, loadVar, dataUrl, unitUnits, type Agg, type Core, type Meta, type Measure } from '../lib/data';
import { badges, changeWindow, crossesStep, eraOf, isPartial, sameEra, defaultWindow, SEAM, seriesOf, editionOf, dsOf, isRH, type DS, type Edition } from '../lib/eras';
import { EditionTabs, EditionNote } from './analysis';
import { stretchAt, stretchPos, type FrameStretch } from '../lib/imagery';
import { seqScale, changeColor, logChange, CHANGE_BREAKS, type ClassScale } from '../lib/scales';
import { NIGHT, DIVERGING, DARK0, SERIES, COMPARE, INK, ACCENT, ORIGINAL } from '../lib/palette';
import { bands, ranks, finite } from '../lib/stats';
import { fmt, signedPct, int, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { t } from '../i18n/ui';

type Mode = 'level' | 'change' | 'swipe';
type State = { ds: DS; v: string; year: number; level: Level; mode: Mode; y0: number; unit: string | null; cmp: string[]; adv: boolean };
const DEFAULT: State = { ds: 'viirs_rh', v: 'ntl_pw_mean', year: 2024, level: 'mun', mode: 'level', y0: 1993, unit: '020101', cmp: [], adv: false };
const imageryFolder = (ds: DS) => (seriesOf(ds) === 'viirs' ? 'viirslike' : 'dmsplike');

function readUrl(): Partial<State> {
  const q = new URLSearchParams(location.search), o: Partial<State> = {};
  const ds = q.get('ds'), ed: Edition = q.get('ed') === 'orig' ? 'orig' : 'rh';
  o.ds = dsOf(ds === 'dmsp-like' || ds === 'dmsp' ? 'dmsp' : 'viirs', ed);
  if (q.get('var')) o.v = q.get('var')!;
  const y = +q.get('year')!; if (y >= 1992 && y <= 2024) o.year = y;
  const lv = q.get('level'); if (lv === 'dept' || lv === 'nat') o.level = lv;
  const m = q.get('mode'); if (m === 'change' || m === 'swipe') o.mode = m;
  const y0 = +q.get('y0')!; if (y0 >= 1992 && y0 <= 2024) o.y0 = y0;
  if (q.get('unit')) o.unit = q.get('unit')!.padStart(q.get('unit')!.length > 2 ? 6 : 0, '0');
  if (q.get('cmp')) o.cmp = q.get('cmp')!.split(',').filter((x) => /^\d{6}$/.test(x)).slice(0, 4);
  if (q.get('adv') === '1') o.adv = true;
  return o;
}
function writeUrl(s: State) {
  const q = new URLSearchParams();
  if (seriesOf(s.ds) === 'dmsp') q.set('ds', 'dmsp-like');
  if (!isRH(s.ds)) q.set('ed', 'orig');
  if (s.v !== DEFAULT.v) q.set('var', s.v);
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
  const s = t(lang);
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

  useEffect(() => { Promise.all([loadMeta(), loadGeo()]).then(([m, g]) => { setMeta(m); setTopo(g); }).catch((e) => setErr(String(e))); }, []);
  useEffect(() => {
    if (!core[st.ds]) loadCore(st.ds).then((c) => setCore((o) => ({ ...o, [st.ds]: c }))).catch((e) => setErr(String(e)));
    if (!agg[st.ds]) loadAgg(st.ds).then((a) => setAgg((o) => ({ ...o, [st.ds]: a }))).catch(() => {});
    setImgManifest(null);
    fetch(dataUrl('').replace(/app-data\/v1\/$/, `imagery/${imageryFolder(st.ds)}/manifest.json`))
      .then((r) => (r.ok ? r.json() : null)).then(setImgManifest).catch(() => setImgManifest(null));
  }, [st.ds]);
  // the original panel of the same series, drawn next to the reharmonized trajectory on request
  const origDs = dsOf(seriesOf(st.ds), 'orig');
  useEffect(() => {
    if (!showOrig || !isRH(st.ds)) return;
    if (!core[origDs]) loadCore(origDs).then((c) => setCore((o) => ({ ...o, [origDs]: c }))).catch(() => {});
    if (!agg[origDs]) loadAgg(origDs).then((a) => setAgg((o) => ({ ...o, [origDs]: a }))).catch(() => {});
  }, [showOrig, st.ds]);
  useEffect(() => { if (urlState) writeUrl(st); }, [st]);

  const C = core[st.ds], A = agg[st.ds];
  const dsMeta = meta?.datasets[st.ds];
  const measures = useMemo(() => (meta ? meta.measures.filter((m) => m.datasets.includes(st.ds)) : []), [meta, st.ds]);
  const curated = !!C?.data[st.v];
  const m: Measure | undefined = measures.find((x) => x.id === st.v);
  // keep the measure valid for the dataset
  useEffect(() => { if (meta && C && !C.data[st.v] && !(st.adv && dsMeta?.vars[st.v])) set({ v: 'ntl_pw_mean' }); }, [meta, C, st.ds]);
  // lazy-load "All variables"
  const key = `${st.ds}/${st.v}`;
  useEffect(() => { if (C && !curated && dsMeta?.vars[st.v] && !extra[key]) loadVar(st.ds, st.v).then((d) => setExtra((o) => ({ ...o, [key]: d.data }))); }, [C, st.v, st.ds]);
  const cube = C?.data[st.v] ?? extra[key];
  const level: Level = curated ? st.level : 'mun';
  const yi = st.year - 1992, y0i = st.y0 - 1992;

  const vm = dsMeta?.vars[st.v];
  const scaleKind: 'log' | 'linear' = m ? m.scale : (vm && vm.min >= 0 && vm.max > 1 && !/^ln|^lnp|flag|anom|phase|partial|era|month/.test(st.v) ? 'log' : 'linear');
  const unitLbl = meta && m ? unitUnits(meta, st.ds, m) : vm?.units ?? '';
  const isShare = m?.unit === 'share';
  const fv = (v: number | null | undefined) => (isShare && v !== null && v !== undefined ? `${fmt(v * 100, lang)}%` : fmt(v, lang, unitLbl));

  const deptNames = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.code, d.name])) : {}), [meta]);
  const deptCodeByName = useMemo(() => (meta ? Object.fromEntries(meta.depts.map((d) => [d.name, d.code])) : {}), [meta]);
  const idx = useMemo(() => (meta ? Object.fromEntries(meta.units.map((u, i) => [u.i, i])) : {}), [meta]);

  // colour scale: fixed per dataset × measure × level over all 33 years
  const scale: ClassScale | null = useMemo(() => {
    if (!vm || !cube) return null;
    const eps = vm.eps ?? vm.eps_auto ?? 1;
    if (level === 'mun') return seqScale(scaleKind, eps, scaleKind === 'linear' ? Math.min(vm.p995 ?? vm.max, vm.max) || 1 : vm.p995, scaleKind === 'log' ? vm.p005 ?? 0 : 0);
    const vals = finite(level === 'dept' && A ? Object.values(A.dept).flatMap((d) => d[st.v] ?? []) : (A?.nat[st.v] ?? []));
    const pos = vals.filter((v) => v > 0).sort((a, b) => a - b);
    return seqScale(scaleKind, pos.length ? pos[Math.floor(pos.length / 2)] * 0.1 : eps, Math.max(...vals, 1e-9), scaleKind === 'log' && pos.length ? pos[0] : 0);
  }, [vm, cube, level, A, st.v, scaleKind]);
  const epsCh = vm?.eps ?? vm?.eps_auto ?? 1e-6;

  // values for the current view
  const valueOf = (id: string, y: number) => {
    const j = y - 1992;
    if (level === 'mun') { const i = idx[id]; return i === undefined || !cube ? null : cube[i][j]; }
    if (level === 'dept') return A?.dept[String(deptCodeByName[id] ?? id)]?.[st.v]?.[j] ?? null;
    return A?.nat[st.v]?.[j] ?? null;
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
        const v = valueOf(id, y); colors[id] = scale.colorOf(v); if (v === null || v === undefined) undef.add(id);
      }
    }
    return { colors, undef };
  };
  const paintA = useMemo(() => colorFor(st.mode === 'swipe' ? st.y0 : st.year), [scale, ids, st.year, st.y0, st.mode, cube, A, level]);
  const paintB = useMemo(() => (st.mode === 'swipe' ? colorFor(st.year) : null), [scale, ids, st.year, st.mode, cube, A, level]);

  // selection follows the level
  const selId = level === 'mun' ? st.unit : level === 'dept' ? (st.unit && idx[st.unit] !== undefined ? deptNames[meta!.units[idx[st.unit]].d] : st.unit) : 'nat';
  const pick = (id: string) => {
    if (level === 'dept') set({ unit: id });
    else if (level === 'mun') set({ unit: id });
  };

  // municipal distribution bands for this dataset × measure
  const bandRows = useMemo(() => (cube && meta ? bands(cube, meta.years, isRH(st.ds)) : null), [cube, meta, st.ds]);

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
  // reharmonized: the 95 % interval of the value (before the seam) and the unit's link
  const rh = isRH(st.ds);
  const boundOf = (b: 'lo' | 'hi', id: string, y: number) => {
    const j = y - 1992;
    if (level === 'mun') { const i = idx[id]; return i === undefined ? null : C?.[b]?.[st.v]?.[i]?.[j] ?? null; }
    if (level === 'dept') return A?.[b]?.dept[String(deptCodeByName[id] ?? id)]?.[st.v]?.[j] ?? null;
    return A?.[b]?.nat[st.v]?.[j] ?? null;
  };
  const ivl = rh && selId && curated && st.mode !== 'change' ? [boundOf('lo', selId, st.year), boundOf('hi', selId, st.year)] as const : null;
  const showIvl = !!ivl && ivl[0] !== null && ivl[1] !== null && (ivl[0] !== curV || ivl[1] !== curV);
  const linkRow = rh && sel && curated && C?.link ? C.link[st.v === 'ntl_pw_mean' ? 'pw' : 'sum'][idx[sel.i]] : null;

  // ---- caveats: one line, the rest behind "+n"
  const caveats: { text: string; q?: string }[] = [];
  if (st.mode !== 'level' && !sameEra(st.ds, st.y0, st.year)) caveats.push({ text: s.crossEra });
  if (isPartial(st.ds, st.year) || (st.mode !== 'level' && isPartial(st.ds, st.y0))) caveats.push({ text: s.partialNote });
  if (st.mode !== 'level' && crossesStep(st.y0, st.year, st.ds)) caveats.push({ text: s.crossStep, q: seriesOf(st.ds) === 'viirs' ? 'L25' : 'L02' });
  if (rh && selId && curated && (curV === null || curV === undefined)) caveats.unshift({ text: s.rh.missing });
  if (sel && sel.area < 50) caveats.push({ text: lang === 'es' ? `Unidad pequeña (${fmt(sel.area, lang)} km²): pocos píxeles; lea los cambios con cuidado.` : `Small unit (${fmt(sel.area, lang)} km²): few pixels; read changes with care.` });
  if (m) caveats.push({ text: m[lang].caveat, q: m.quality[st.ds] });

  // ---- trajectories
  const series: Series[] = useMemo(() => {
    if (!meta || !cube) return [];
    const out: Series[] = [];
    if (level === 'mun') {
      if (sel) {
        out.push({ id: sel.i, label: sel.n, color: ACCENT, values: cube[idx[sel.i]], width: 2.4, dots: true,
          ...(rh && C?.lo?.[st.v] ? { lo: C.lo[st.v][idx[sel.i]], hi: C.hi![st.v][idx[sel.i]] } : {}) });
        if (rh && showOrig && core[origDs]?.data[st.v])
          out.push({ id: 'orig', label: `${sel.n} · ${s.rh.orig}`, color: ORIGINAL, values: core[origDs]!.data[st.v][idx[sel.i]], width: 1.5, dash: '4,3', breakAtSeam: true });
        if (A?.dept[String(sel.d)]?.[st.v] && m?.unit === 'bright')
          out.push({ id: 'dept', label: `${deptNames[sel.d]} (${lang === 'es' ? 'departamento' : 'department'})`, color: INK[2], values: A.dept[String(sel.d)][st.v], width: 1.4, dash: '1.5,2.5' });
      }
      st.cmp.forEach((c, k) => { const i = idx[c]; if (i !== undefined) out.push({ id: c, label: meta.units[i].n, color: COMPARE[(k + 1) % COMPARE.length], values: cube[i], width: 1.8 }); });
    } else if (level === 'dept' && A) {
      const code = deptCodeByName[selId!];
      if (code !== undefined) out.push({ id: 'd', label: selId!, color: ACCENT, values: A.dept[String(code)][st.v], width: 2.4, dots: true,
        ...(rh && A.lo ? { lo: A.lo.dept[String(code)][st.v], hi: A.hi!.dept[String(code)][st.v] } : {}) });
      if (code !== undefined && rh && showOrig && agg[origDs]?.dept[String(code)]?.[st.v])
        out.push({ id: 'orig', label: `${selId} · ${s.rh.orig}`, color: ORIGINAL, values: agg[origDs]!.dept[String(code)][st.v], width: 1.5, dash: '4,3', breakAtSeam: true });
      out.push({ id: 'nat', label: 'Bolivia', color: INK[2], values: A.nat[st.v], width: 1.6 });
    } else if (A) {
      out.push({ id: 'nat', label: 'Bolivia', color: ACCENT, values: A.nat[st.v], width: 2.4, dots: true, ...(rh && A.lo ? { lo: A.lo.nat[st.v], hi: A.hi!.nat[st.v] } : {}) });
      if (rh && showOrig && agg[origDs]?.nat[st.v]) out.push({ id: 'orig', label: `Bolivia · ${s.rh.orig}`, color: ORIGINAL, values: agg[origDs]!.nat[st.v], width: 1.5, dash: '4,3', breakAtSeam: true });
    }
    return out;
  }, [meta, cube, level, sel?.i, selId, st.cmp, A, st.v, showOrig, core[origDs], agg[origDs], rh]);

  // ---- ranked lists
  const listRows = useMemo(() => {
    if (!meta || !cube) return [];
    return ids.map((id) => {
      const v = st.mode === 'level' ? valueOf(id, st.year) : logChange(valueOf(id, st.y0), valueOf(id, st.year), epsCh);
      const u = level === 'mun' ? meta.units[idx[id]] : null;
      return { id, name: u ? u.n : id === 'nat' ? 'Bolivia' : id, sub: u ? deptNames[u.d] : undefined, v: v as number | null, dept: u ? deptNames[u.d] : id };
    });
  }, [meta, cube, ids, st.year, st.y0, st.mode, A, st.v]);
  const sorted = useMemo(() => listRows.filter((r) => r.v !== null && Number.isFinite(r.v)).sort((a, b) => (b.v as number) - (a.v as number)), [listRows]);
  const changeFmt = (v: number) => signedPct(Math.expm1(v), lang);

  if (err) return <div class="card p-6 text-ink-2">Could not load the data: {err}</div>;
  if (!meta || !topo || !C) return <div class="card p-10 text-center text-ink-2 animate-pulse">{s.loading}</div>;

  const hu = hover && (level === 'mun' ? meta.units[idx[hover.id]] : null);
  const hv = hover ? (st.mode === 'change' ? logChange(valueOf(hover.id, st.y0), valueOf(hover.id, st.year), epsCh) : valueOf(hover.id, st.mode === 'swipe' && hover.x < 0 ? st.y0 : st.year)) : null;
  const allVars = st.adv ? Object.keys(dsMeta!.vars).filter((k) => !measures.some((x) => x.id === k)) : [];
  const setDs = (d: DS) => { if (st.mode === 'change') { const [y0, year] = changeWindow(d, st.y0, st.year); set({ ds: d, y0, year }); } else set({ ds: d }); };
  const setEd = (ed: Edition) => setDs(dsOf(seriesOf(st.ds), ed));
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
  const onFrom = (y: number) => { if (st.mode === 'change' && (!sameEra(st.ds, y, st.year) || y >= st.year)) return; set({ y0: y }); };
  const imagery = imgOn && imgManifest ? (() => {
    const yy = imgManifest.years.includes(st.year) ? st.year : null;
    return yy ? { url: dataUrl('').replace(/app-data\/v1\/$/, `imagery/${imageryFolder(st.ds)}/${yy}.webp`), coordinates: imgManifest.coordinates } : null;
  })() : null;

  return (
    <div class="grid gap-4">
      {/* edition: the reharmonized panels, or the original ones behind a tab */}
      <div class="flex flex-wrap items-end gap-x-4 gap-y-1.5">
        <EditionTabs ed={editionOf(st.ds)} set={setEd} lang={lang} />
        <EditionNote ed={editionOf(st.ds)} lang={lang} />
      </div>
      {/* controls */}
      <div class="flex flex-wrap items-center gap-2.5">
        <div class="seg" role="group" aria-label="Dataset">
          {(['viirs', 'dmsp'] as const).map((sr) => {
            const d = dsOf(sr, editionOf(st.ds));
            return (
              <button aria-pressed={st.ds === d} onClick={() => setDs(d)}>
                <span class="inline-block w-2 h-2 rounded-full mr-1.5 align-middle" style={{ background: SERIES[d] }} />{s.ds[d]}
              </button>
            );
          })}
        </div>
        <select class="ctl max-w-[260px]" aria-label={s.measure} value={st.v} onChange={(e) => set({ v: (e.target as HTMLSelectElement).value })}>
          <optgroup label={lang === 'es' ? 'Medidas principales' : 'Headline measures'}>
            {measures.map((x) => <option value={x.id}>{x[lang].name}</option>)}
          </optgroup>
          {st.adv && <optgroup label={s.allVars}>{allVars.map((k) => <option value={k}>{k}</option>)}</optgroup>}
        </select>
        <div class="seg" role="group" aria-label="Level">
          {(['mun', 'dept', 'nat'] as Level[]).map((l) => <button aria-pressed={level === l} disabled={!curated && l !== 'mun'} onClick={() => set({ level: l })}>{s.level[l]}</button>)}
        </div>
        <div class="seg" role="group" aria-label="Mode">
          {(['level', 'change', 'swipe'] as Mode[]).map((x) => <button aria-pressed={st.mode === x} onClick={() => setMode(x)}>{s.mode[x]}</button>)}
        </div>
        <label class="flex items-center gap-1.5 text-[13px] text-ink-2 ml-1 cursor-pointer">
          <input type="checkbox" checked={st.adv} onChange={() => set({ adv: !st.adv })} class="accent-[#dc4a63]" /> {s.allVars}
        </label>
        <button class={`btn !py-1.5 text-[13px] ${imgOn ? '!border-sand/60' : ''}`} disabled={!imgManifest} onClick={() => setImgOn(!imgOn)}
          title={imgManifest ? '' : (lang === 'es' ? 'Las imágenes llegan con la exportación de Earth Engine' : 'Imagery arrives with the Earth Engine export')}
          style={{ opacity: imgManifest ? 1 : 0.45 }}>
          {lang === 'es' ? 'Imagen satelital' : 'Satellite image'}
        </button>
        <a class="ml-auto text-[13px] text-sand hover:underline" href={link('which', lang)}>{s.which} →</a>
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
                <div class="num mt-0.5">{st.mode === 'change' ? changeFmt(hv as number) : fv(hv)}</div>
              </div>
            )}
            {imagery
              ? <ImageLegend lang={lang} stretch={stretchAt(imgManifest.stretch, st.year)} />
              : <Legend lang={lang} scale={scale} mode={st.mode} isShare={isShare} unit={unitLbl} title={m ? m[lang].short : st.v} kind={scaleKind} y0={st.y0} y1={st.year}
                  undefLabel={rh ? (lang === 'es' ? 'Sin valor (fuente oscura)' : 'No value (source dark)') : undefined} />}
          </div>
          <Timeline ds={st.ds} lang={lang} year={st.year} onYear={onYear} from={st.y0} onFrom={onFrom} mode={st.mode} />
          {caveats.length > 0 && (
            <div class="text-[13px] text-ink-2 flex items-start gap-2">
              <span class="mt-[3px] inline-flex items-center justify-center w-4 h-4 rounded-full border border-ink-3 text-[10px] text-ink-3 shrink-0" aria-hidden="true">i</span>
              <div class="grid gap-1">
                {(showAllCaveats ? caveats : caveats.slice(0, 1)).map((c) => (
                  <span>{c.text}{c.q && <> <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={link('docs', lang, `${seriesOf(st.ds) === 'viirs' ? 'viirs-like' : 'dmsp-like'}/quality`)}>{c.q}</a></>}</span>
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
                <div class="flex items-start gap-2">
                  <div class="min-w-0">
                    <div class="eyebrow">{level === 'mun' ? `${deptNames[sel!.d]} · ${sel!.t === 'municipality' ? (lang === 'es' ? 'municipio' : 'municipality') : sel!.t === 'tioc' ? 'TIOC' : (lang === 'es' ? 'autonomía indígena' : 'indigenous autonomy')}` : level === 'dept' ? (lang === 'es' ? 'Departamento' : 'Department') : (lang === 'es' ? 'País' : 'Country')}</div>
                    <h2 class="text-[22px] font-semibold leading-tight mt-1">{level === 'mun' ? sel!.n : selId === 'nat' ? 'Bolivia' : selId}</h2>
                  </div>
                </div>
                <div class="mt-3 flex flex-wrap gap-1.5">
                  {badges(st.ds, st.year).map((b) => <span class={`chip ${b === 'partial' ? '!border-sand/50 !text-sand' : ''}`}>{(s.badge as any)[b]}</span>)}
                  {sel && sel.area < 50 && <span class="chip">{s.badge.small}</span>}
                </div>
                <div class="mt-4">
                  <div class="text-[12.5px] text-ink-2">{m ? m[lang].name : st.v} · {st.year}</div>
                  <div class="text-[34px] font-semibold num leading-tight mt-0.5">{st.mode === 'change' ? changeFmt(logChange(valueOf(selId!, st.y0), curV, epsCh) as number) : fv(curV)}</div>
                  {st.mode === 'change' && <div class="text-[12.5px] text-ink-3">{st.y0} → {st.year}</div>}
                  {showIvl && <div class="text-[12.5px] text-ink-2 num">{s.rh.interval}: {fv(ivl![0])} – {fv(ivl![1])}</div>}
                </div>
                <dl class="mt-4 grid grid-cols-2 gap-3 text-[13px]">
                  {level === 'mun' && rk && sel && st.mode !== 'change' && (
                    <div><dt class="text-ink-3">{s.rank}</dt><dd class="num text-ink"><span class="font-semibold">{rk.rank[idx[sel.i]] ?? '—'}</span> {s.of} {rk.n}</dd></div>
                  )}
                  {level === 'mun' && deptRank && st.mode !== 'change' && (
                    <div><dt class="text-ink-3">{s.rank} {s.inDept}</dt><dd class="num text-ink"><span class="font-semibold">{deptRank.rank ?? '—'}</span> {s.of} {deptRank.n}</dd></div>
                  )}
                  {st.mode === 'level' && (
                    <div><dt class="text-ink-3">{s.change} {w0}→{w1}</dt><dd class="num text-ink font-semibold">{w0 === w1 ? '—' : changeFmt(chg as number)}</dd></div>
                  )}
                  {sel && <div><dt class="text-ink-3">{lang === 'es' ? 'Población, 1 jul 2024' : 'Population, 1 Jul 2024'}</dt><dd class="num text-ink">{int(sel.popc24, lang)}</dd></div>}
                </dl>
                {linkRow && linkRow[0] !== null && (
                  <div class="mt-3 rounded-lg bg-surface-2/60 px-3 py-2 text-[12.5px] text-ink-2">
                    <span class="text-ink">{lang === 'es' ? 'Enlace' : 'Link'} {SEAM[st.ds][0]}→{SEAM[st.ds][1]}: ×{fmt(Math.exp(linkRow[0]), lang)}</span>
                    {' '}<span class="num">({s.rh.interval} ×{fmt(Math.exp(linkRow[0] - 1.96 * linkRow[1]), lang)} – ×{fmt(Math.exp(linkRow[0] + 1.96 * linkRow[1]), lang)})</span>
                    <div class="text-ink-3 mt-0.5">{linkRow[3] ? s.rh.prior : s.rh.own} · <a class="underline hover:text-ink" href={link('methods', lang)}>{s.readMethods}</a></div>
                  </div>
                )}
                {sel && (
                  <div class="mt-4 flex flex-wrap gap-2">
                    <a class="btn btn-primary !py-1.5 text-[13px]" href={link('municipality', lang, sel.i)}>{s.openProfile} →</a>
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
                    {st.cmp.length < 4 && <Search lang={lang} compact placeholder={lang === 'es' ? '+ añadir municipio' : '+ add a municipality'}
                      onPick={(u) => { if (u.i !== st.unit && !st.cmp.includes(u.i)) set({ cmp: [...st.cmp, u.i] }); }} />}
                  </div>
                )}
              </>
            )}
          </div>

          <div class="card p-4">
            <div class="flex items-center justify-between mb-1">
              <h3 class="text-[14px] font-semibold">{lang === 'es' ? 'Trayectoria 1992–2024' : 'Trajectory 1992–2024'}</h3>
              {rh && curated && <label class="ml-auto mr-2 flex items-center gap-1.5 text-[12px] text-ink-2 cursor-pointer">
                <input type="checkbox" checked={showOrig} onChange={() => setShowOrig(!showOrig)} class="accent-[#dc4a63]" />{lang === 'es' ? 'Ver el original' : 'Show the original'}</label>}
              <div class="seg !p-[2px]"><button aria-pressed={!tableView} onClick={() => setTableView(false)}>{s.chart}</button><button aria-pressed={tableView} onClick={() => setTableView(true)}>{s.table}</button></div>
            </div>
            {!tableView ? (
              <>
                <PlotBox label={lang === 'es' ? 'Trayectoria' : 'Trajectory'} height={270}
                  deps={[series, bandRows, st.ds, scaleKind, lang, level]}
                  build={(w) => trajectory({ ds: st.ds, lang, years: meta.years, series, bands: level === 'mun' ? bandRows : null, bandColor: SERIES[st.ds],
                    log: scaleKind === 'log', width: w, height: 270, unit: isShare ? undefined : unitLbl, eraLabels: s.era[st.ds] as any, stepLabel: s.step2017 })} />
                <div class="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11.5px] text-ink-2">
                  {series.map((x) => <span class="inline-flex items-center gap-1.5"><span class="w-3 h-[2px]" style={x.dash ? { borderTop: `2px dashed ${x.color}` } : { background: x.color }} />{x.label}</span>)}
                  {series.some((x) => x.lo) && <span class="inline-flex items-center gap-1.5"><span class="w-3 h-2 rounded-sm" style={{ background: ACCENT, opacity: 0.3 }} />{level === 'mun' ? s.rh.band : s.rh.bandSum}</span>}
                  {level === 'mun' && <><span class="inline-flex items-center gap-1.5"><span class="w-3 h-2 rounded-sm" style={{ background: SERIES[st.ds], opacity: 0.35 }} />{s.p1090} / {s.p2575}</span>
                    <span class="inline-flex items-center gap-1.5"><span class="w-3 border-t border-dashed border-ink-3" />{lang === 'es' ? 'Municipio mediano' : 'Median municipality'}</span></>}
                </div>
              </>
            ) : (
              <div class="max-h-[300px] overflow-auto text-[12.5px]" tabIndex={0}>
                <table class="w-full num"><thead class="text-ink-3 sticky top-0 bg-surface-1"><tr><th class="text-left py-1">{s.year}</th>{series.map((x) => <th class="text-right py-1">{x.label}</th>)}</tr></thead>
                  <tbody>{meta.years.map((y, j) => <tr class={`border-t border-white/5 ${isPartial(st.ds, y) ? 'text-sand' : ''}`}><td class="py-1">{y}{eraOf(st.ds, y) === 2 && y === SEAM[st.ds][1] ? ' ▸' : ''}</td>{series.map((x) => <td class="text-right">{fv(x.values[j])}</td>)}</tr>)}</tbody></table>
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* lists and distribution */}
      <div class={`grid gap-4 ${level === 'mun' ? 'lg:grid-cols-3' : 'lg:grid-cols-2'}`}>
        <div class="card p-4">
          <h3 class="text-[14px] font-semibold mb-2">{st.mode === 'change' ? (lang === 'es' ? 'Mayor crecimiento' : 'Largest growth') : level === 'mun' ? s.top10 : s.level[level]} <span class="text-ink-3 font-normal">· {st.mode === 'change' ? `${st.y0}→${st.year}` : st.year}</span></h3>
          <PlotBox label="Top 10" height={260} deps={[sorted, st.mode, lang, selId]}
            build={(w) => rankBars({ rows: level === 'mun' ? sorted.slice(0, 10) : sorted, color: SERIES[st.ds], width: w, lang, unit: unitLbl, selected: selId, diverging: st.mode === 'change',
              format: st.mode === 'change' ? changeFmt : isShare ? (v) => `${fmt(v * 100, lang)}%` : undefined, onPick: level === 'mun' ? pick : undefined })} />
        </div>
        {level === 'mun' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{st.mode === 'change' ? (lang === 'es' ? 'Mayor caída' : 'Largest decline') : s.bottom10} <span class="text-ink-3 font-normal">· {st.mode === 'change' ? `${st.y0}→${st.year}` : st.year}</span></h3>
            <PlotBox label="Bottom 10" height={260} deps={[sorted, st.mode, lang, selId]}
              build={(w) => rankBars({ rows: sorted.slice(-10).reverse(), color: SERIES[st.ds], width: w, lang, unit: unitLbl, selected: selId, diverging: st.mode === 'change',
                format: st.mode === 'change' ? changeFmt : isShare ? (v) => `${fmt(v * 100, lang)}%` : undefined, onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode !== 'change' && (
          <div class="card p-4">
            <h3 class="text-[14px] font-semibold mb-2">{s.distribution} <span class="text-ink-3 font-normal">· {st.year}</span></h3>
            <PlotBox label={s.distribution} height={300} deps={[listRows, selId, lang, scaleKind]}
              build={(w) => deptStrip({ rows: listRows as any, depts: meta.depts.map((d) => d.name), color: SERIES[st.ds], log: scaleKind === 'log', width: w, lang, unit: unitLbl, selected: selId, onPick: pick })} />
          </div>
        )}
        {level === 'mun' && st.mode === 'change' && (
          <div class="card p-4 text-[13.5px] text-ink-2 leading-relaxed">
            <h3 class="text-[14px] font-semibold mb-2 text-ink">{lang === 'es' ? 'Cómo leer el cambio' : 'How to read change'}</h3>
            <p>{rh
              ? (lang === 'es'
                ? 'El cambio se mide en puntos logarítmicos, ln((x₁+ε)/(x₀+ε)), y se muestra como porcentaje. En los paneles rearmonizados puede cruzar la costura: antes de ella cada valor se lleva a la escala posterior con el factor de enlace de su municipio, que tiene su propia incertidumbre.'
                : 'Change is measured in log points, ln((x₁+ε)/(x₀+ε)), and shown as a percentage. In the reharmonized panels it may cross the seam: before it, each value is put on the later scale by its municipality’s link factor, which carries its own uncertainty.')
              : (lang === 'es'
                ? 'El cambio se mide en puntos logarítmicos, ln((x₁+ε)/(x₀+ε)), y se muestra como porcentaje. Solo se compara dentro de una misma era: cruzar el cambio de instrumento mezclaría dos sensores.'
                : 'Change is measured in log points, ln((x₁+ε)/(x₀+ε)), and shown as a percentage. It is only computed within one era: crossing the change of instrument would mix two sensors.')}</p>
            <p class="mt-2">ε = {fmt(epsCh, lang)} {unitLbl} ({vm?.eps !== null && vm?.eps !== undefined ? (lang === 'es' ? 'del diccionario' : 'from the dictionary') : (lang === 'es' ? 'fijado por el sitio: el 10 % de la mediana de los valores positivos' : 'set by the site: 10 % of the median positive value')})</p>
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
