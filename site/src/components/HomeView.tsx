// Home: a dashboard that plays 33 years of Bolivia at night in one dataset and statistic, in six panels (1, the
// satellite pixels; 2, the municipal values built from them; 3, one municipality over time with its department and
// Bolivia; 4, the municipalities as a treemap by department, sized by their people; 5, every municipality by
// department; 6, the ten highest and lowest), all driven by one selection (series, kind, statistic), one timeline and
// one selected municipality (a click in any panel). Every panel reads the statistic's record: its unit and number
// format, its scale, its fixed colour domain, its department and Bolivia values. On a computer the panels form two
// rows of three; below `xl` they follow one another down the page. The timeline is a slim row under the selector,
// in its place (not sticky). Then the four datasets and what the evaluation recommends, the seam by brightness
// fifth, and four ways in.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { geoContains, geoMercator, geoPath } from 'd3-geo';
import { CanvasMap, geoms } from './MapView';
import Search from './Search';
import Timeline from './Timeline';
import PopTreemap from './PopTreemap';
import { TopBottomPanel, RankLine, StripPanel, StripLegend, isLight, noValueWhy } from './DashPanels';
import { loadAgg, loadCore, loadEvaluation, loadGeo, loadMeta, type Agg, type Core, type Meta } from '../lib/data';
import { PlotBox, trajectory, type Series } from './charts';
import { seamFifths } from './evalCharts';
import { Selector, StatNote, useSel, DEFAULT_SEL } from './analysis';
import { seqScale } from '../lib/scales';
import { NIGHT, SERIES, DARK0, UNDEF, ACCENT, INK } from '../lib/palette';
import { DATASETS, eraOf, isPartial, isRH, seriesOf, SERIES_KEYS, type DS, type DatasetId, type StatId } from '../lib/eras';
import { epsOf, fmtStat, statName, statsOf, unitOf, varOf } from '../lib/statistics';
import { recommendedFor, recLabel, type Evaluation } from '../lib/evaluation';
import { stretchAt, stretchPos, type Stretch } from '../lib/imagery';
import { asset, link, linkQ } from '../lib/links';
import { PROJECT_TITLE, projectApa, projectBibtex, type ProjectCite } from '../lib/cite';
import { DAILY_APP, geeAppUrl } from '../lib/geeApps';
import { GDO_PROJECT, GEO4BOLIVIA_DOCS } from '../lib/gdo';
import { fmt, int, type Lang } from '../lib/format';
import { t } from '../i18n/ui';

type Manifest = { years: number[]; coordinates: [number, number][]; stretch: Stretch };
// The nine department capitals, to make the lights readable (lon, lat; label side)
const CITIES: [string, number, number, 'start' | 'end'][] = [
  ['La Paz', -68.13, -16.50, 'end'], ['Santa Cruz', -63.18, -17.78, 'start'], ['Cochabamba', -66.16, -17.39, 'start'],
  ['Sucre', -65.26, -19.03, 'start'], ['Oruro', -67.11, -17.97, 'end'], ['Potosí', -65.75, -19.58, 'end'],
  ['Tarija', -64.73, -21.53, 'start'], ['Trinidad', -64.90, -14.83, 'start'], ['Cobija', -68.77, -11.03, 'start'],
];
const imgUrl = (ds: DS, f: string) => asset(`imagery/${seriesOf(ds) === 'viirs-like' ? 'viirslike' : 'dmsplike'}/${f}`);
const PAD = 12; // the same inset as CanvasMap, so both panels frame Bolivia identically
const reducedMotion = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
/** Panel 3 opens on Santa Cruz de la Sierra, the largest city. */
const HERO_UNIT = '070101';
type Hover = { id: string; x: number; y: number; p: Pane } | null;
type Pane = 1 | 2 | 4;

/** The series' manifest and its 33 playback frames, decoded ahead of time. */
function useFrames(ds: DS) {
  const key = seriesOf(ds);
  const [man, setMan] = useState<Manifest | null>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'none'>('loading');
  const [n, setN] = useState(0);
  const keep = useRef<HTMLImageElement[]>([]);
  useEffect(() => {
    let dead = false; setMan(null); setState('loading'); setN(0);
    fetch(imgUrl(ds, 'manifest.json')).then((r) => (r.ok ? r.json() : null)).then((m: Manifest | null) => {
      if (dead) return;
      if (!m) { setState('none'); return; }
      setMan(m);
      let done = 0;
      keep.current = m.years.map((y) => {
        const im = new Image(); im.src = imgUrl(ds, `${y}_lo.webp`);
        (im.decode ? im.decode() : Promise.resolve()).catch(() => {}).then(() => {
          if (dead) return; done += 1; setN(done); if (done === m.years.length) setState('ready');
        });
        return im;
      });
    }).catch(() => !dead && setState('none'));
    return () => { dead = true; };
  }, [key]);
  return { man, state, n };
}

function useSize(ref: { current: HTMLElement | null }) {
  const [size, setSize] = useState({ w: 0, h: 0 });
  useEffect(() => {
    const el = ref.current!; const ro = new ResizeObserver(() => setSize({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el); return () => ro.disconnect();
  }, []);
  return size;
}

/** Left panel: the annual composite, placed by the same Mercator fit as the municipal map. */
function RasterPanel({ g, man, ds, year, label, sel, onPick, onHover }: { g: ReturnType<typeof geoms>; man: Manifest | null; ds: DS; year: number; label: string;
  sel: string; onPick: (id: string) => void; onHover: (id: string | null, x: number, y: number) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const size = useSize(box);
  const proj = useMemo(() => (size.w ? geoMercator().fitExtent([[PAD, PAD], [size.w - PAD, size.h - PAD]], g.nation) : null), [size, g]);
  const place = useMemo(() => {
    if (!proj || !man) return null;
    const a = proj(man.coordinates[0])!, b = proj(man.coordinates[2])!;
    return { left: `${a[0]}px`, top: `${a[1]}px`, width: `${b[0] - a[0]}px`, height: `${b[1] - a[1]}px` };
  }, [proj, man]);
  const lines = useMemo(() => { if (!proj) return null; const p = geoPath(proj); return { dept: p(g.dept) || '', nation: p(g.nation) || '' }; }, [proj, g]);
  const cities = useMemo(() => (proj ? CITIES.map(([n, lon, lat, side]) => { const [x, y] = proj([lon, lat])!; return { n, x, y, side }; }) : []), [proj]);
  const selPath = useMemo(() => { const f = g.mun.features.find((q: any) => q.properties.ine_mun_id === sel); return proj && f ? geoPath(proj)(f) || '' : ''; }, [proj, g, sel]);
  // the municipality under a point of the image (the same projection as the municipal map)
  const at = (e: MouseEvent) => {
    const r = box.current!.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    const ll = proj?.invert?.([x, y]);
    const f = ll ? g.mun.features.find((q: any) => geoContains(q, ll)) : undefined;
    return { id: f ? (f.properties.ine_mun_id as string) : null, x, y };
  };
  // Crossfade: the new frame fades in over the previous one, which leaves once the fade ends
  // (the frames are transparent where it is dark, so fading both would dim the lights mid-way).
  // Always the small frames: they keep the brightest pixel of each block, so faint, isolated lights
  // survive; a full frame shrunk by the browser would average them away.
  const [layers, setLayers] = useState<{ k: string; src: string }[]>([]);
  useEffect(() => {
    if (!man) { setLayers([]); return; }
    const k = `${ds}-${year}`, src = imgUrl(ds, `${year}_lo.webp`);
    setLayers((L) => (L.length && L[L.length - 1].k === k ? L : reducedMotion() ? [{ k, src }] : [...L.slice(-1), { k, src }]));
  }, [man, ds, year]);
  return (
    <div ref={box} class="absolute inset-0 cursor-pointer" role="img" aria-label={label}
      onClick={(e) => { const h = at(e); if (h.id) onPick(h.id); }}
      onMouseMove={(e) => { const h = at(e); onHover(h.id, h.x, h.y); }} onMouseLeave={() => onHover(null, 0, 0)}>
      {lines && (
        <svg class="absolute inset-0 pointer-events-none" width={size.w} height={size.h} aria-hidden="true">
          <path d={lines.nation} fill="rgba(242,247,246,.035)" stroke="none" />
        </svg>
      )}
      {place && layers.map((l, i) => (
        <img key={l.k} src={l.src} alt="" decoding="async" draggable={false} class={`hero-frame ${i === layers.length - 1 && layers.length > 1 ? 'frame-in' : ''}`}
          style={{ position: 'absolute', ...place }}
          onAnimationEnd={() => setLayers((L) => L.slice(-1))} />
      ))}
      {lines && (
        <svg class="absolute inset-0 pointer-events-none" width={size.w} height={size.h} aria-hidden="true">
          <path d={lines.dept} fill="none" stroke="rgba(242,247,246,.14)" stroke-width="0.7" />
          <path d={lines.nation} fill="none" stroke="rgba(242,247,246,.62)" stroke-width="1.3" stroke-linejoin="round" />
          {selPath && <><path d={selPath} fill="none" stroke="#071417" stroke-width="4.5" stroke-opacity=".8" stroke-linejoin="round" />
            <path d={selPath} fill="none" stroke={ACCENT} stroke-width="2.2" stroke-linejoin="round" /></>}
          {cities.map((c) => (
            <g>
              <circle cx={c.x} cy={c.y} r="1.6" fill="rgba(242,247,246,.85)" />
              <text x={c.x + (c.side === 'start' ? 6 : -6)} y={c.y + 3.5} text-anchor={c.side} class="hero-city">{c.n}</text>
            </g>
          ))}
        </svg>
      )}
    </div>
  );
}

/** Panel 3: the Explorer's trajectory in brief. One municipality on the statistic (with its 95 % interval in era 1
 *  when reharmonized), its department and Bolivia (the same statistic over their pixels: data/aggregates.csv), and a
 *  marker on the timeline's year. */
function UnitPanel({ lang, ds, stat: V, meta, C, A, unit, year, onUnit }: { lang: Lang; ds: DatasetId; stat: StatId; meta: Meta | null; C?: Core; A?: Agg;
  unit: string; year: number; onUnit: (id: string) => void }) {
  const es = lang === 'es', s = t(lang);
  const [log, setLog] = useState(false);
  const i = meta ? meta.units.findIndex((u) => u.i === unit) : -1;
  const u = i >= 0 ? meta!.units[i] : null;
  const dept = u ? meta!.depts.find((d) => d.code === u.d)?.name ?? '' : '';
  const series: Series[] = useMemo(() => {
    if (!u || !C?.data[V] || !A?.nat[V]) return [];
    const out: Series[] = [{ id: 'mun', label: u.n, color: ACCENT, values: C.data[V][i], width: 2.4, dots: true,
      ...(C.lo?.[V] && C.hi?.[V] ? { lo: C.lo[V][i], hi: C.hi[V][i] } : {}) }];
    if (A.dept[String(u.d)]?.[V]) out.push({ id: 'dept', label: `${dept} (${es ? 'departamento' : 'department'})`, color: INK[2], values: A.dept[String(u.d)][V], width: 1.6, dash: '1.5,2.5' });
    out.push({ id: 'nat', label: 'Bolivia', color: INK[1], values: A.nat[V], width: 1.4, dash: '5,3' });
    return out;
  }, [u?.i, C, A, lang, V]);
  const j = year - 1992;
  const v = series[0]?.values[j] ?? null, lo = series[0]?.lo?.[j] ?? null, hi = series[0]?.hi?.[j] ?? null;
  const showIvl = v !== null && lo !== null && hi !== null && (lo !== v || hi !== v);
  const f = (x: number | null) => (meta ? fmtStat(meta, ds, V, x, lang, false) : '');
  const units = meta ? unitOf(meta, ds, V, lang, true) : '';
  const kind = !u ? '' : u.t === 'municipality' ? (es ? 'municipio' : 'municipality') : u.t === 'tioc' ? 'TIOC' : (es ? 'autonomía indígena' : 'indigenous autonomy');
  const explore = linkQ('explore', lang, [`unit=${unit}`, ds !== DEFAULT_SEL.ds ? `ds=${ds}` : '', V !== DEFAULT_SEL.stat ? `stat=${V}` : ''].filter(Boolean).join('&'));
  return (
    <div class="rounded-3xl border border-white/[.08] bg-night p-4 sm:p-5 xl:h-[500px] flex flex-col">
      {!u || !series.length ? <div class="flex-1 min-h-[300px] animate-pulse bg-surface-1/40 rounded-2xl" /> : (
        <>
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0">
              <div class="eyebrow truncate">{dept} · {kind}</div>
              <h3 class="mt-0.5 text-[19px] font-semibold leading-tight"><a class="hover:underline decoration-white/30" href={link('municipality', lang, unit)}>{u.n}</a></h3>
            </div>
            <div class="text-right shrink-0">
              <div class="text-[24px] font-semibold num leading-none">{f(v)}</div>
              <div class="mt-1 text-[11.5px] text-ink-3 num">{units ? `${units} · ` : ''}{year}{isPartial(ds, year) ? ` · ${s.badge.partial.toLowerCase()}` : ''}</div>
            </div>
          </div>
          <p class="mt-1.5 min-h-[18px] text-[12px] text-ink-2 num">{showIvl ? `${s.rh.interval}: ${f(lo)} – ${f(hi)}` : ''}</p>
          <div class="mt-1 flex items-center justify-between gap-2">
            <span class="text-[11.5px] text-ink-3">{meta ? statName(meta, V, lang) : ''}</span>
            <div class="seg !p-[2px] text-[11.5px]" role="group" aria-label={es ? 'Escala' : 'Scale'}>
              <button aria-pressed={!log} onClick={() => setLog(false)}>{es ? 'Lineal' : 'Linear'}</button><button aria-pressed={log} onClick={() => setLog(true)}>Log</button></div>
          </div>
          <div class="mt-1 flex-1 min-h-0">
            <PlotBox label={es ? `${u.n}, su departamento y Bolivia, 1992–2024` : `${u.n}, its department and Bolivia, 1992–2024`} height={230}
              deps={[series, year, log, ds, V, lang]}
              build={(w) => trajectory({ ds, lang, years: meta!.years, series, log, width: w, height: 230, format: (x) => fmtStat(meta!, ds, V, x, lang),
                eraLabels: (isRH(ds) ? s.eraRH : s.era)[seriesOf(ds)] as unknown as [string, string], stepLabel: s.step2017, mark: year, endLabels: false })} />
          </div>
          <ul class="mt-2 grid gap-x-6 gap-y-1 text-[12.5px] md:grid-cols-3 xl:grid-cols-1" aria-label={es ? `Leyenda y valores en ${year}` : `Legend and values in ${year}`}>
            {series.map((x) => (
              <li class="grid grid-cols-[22px_minmax(0,1fr)_auto] items-center gap-2">
                <svg width="22" height="6" aria-hidden="true"><line x1="1" y1="3" x2="21" y2="3" stroke={x.color} stroke-width={x.width ?? 2} stroke-dasharray={x.dash} /></svg>
                <span class="truncate text-ink-2">{x.label}</span>
                <span class="num text-ink">{f(x.values[j])}</span>
              </li>
            ))}
          </ul>
          <div class="mt-3 flex flex-wrap items-center gap-2">
            <div class="flex-1 min-w-[170px]"><Search lang={lang} compact hotkey={false} placeholder={es ? 'Otro municipio…' : 'Another municipality…'} onPick={(x) => onUnit(x.i)} /></div>
            <a class="btn btn-primary !py-1.5 text-[13px]" href={explore}>{es ? 'Explorar' : 'Explore'} →</a>
          </div>
        </>
      )}
    </div>
  );
}

/** The hover label over either map: the municipality and its value in the timeline's year. */
/** The hover label of panels 1, 2 and 4: beside the pointer, flipped left near the right edge and up near the bottom
 *  (the panels clip their content). */
function HoverChip({ h, w, ht, name, sub, value }: { h: NonNullable<Hover>; w: number; ht: number; name: string; sub?: string; value: string }) {
  const left = h.x > w - 190, up = h.y > ht - (sub ? 96 : 72);
  return (
    <div class="absolute z-10 pointer-events-none rounded-lg border border-white/15 bg-surface-1/95 px-2.5 py-1.5 text-[12px] shadow-xl max-w-[180px]"
      style={{ left: `${h.x}px`, top: `${h.y}px`, transform: `translate(${left ? 'calc(-100% - 12px)' : '12px'}, ${up ? 'calc(-100% - 12px)' : '12px'})` }}>
      <div class="text-ink font-medium leading-tight">{name}</div>{sub && <div class="text-ink-3 text-[11px] num">{sub}</div>}<div class="text-ink-2 num">{value}</div>
    </div>
  );
}

function HeroStage({ lang }: { lang: Lang }) {
  const es = lang === 'es', s = t(lang);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [sel, setSel] = useSel(meta);
  const { ds, stat: V } = sel;
  const [topo, setTopo] = useState<any>(null);
  const [core, setCore] = useState<Record<string, Core>>({});
  const [year, setYear] = useState(() => (reducedMotion() ? 2024 : 1992));
  const [want, setWant] = useState(() => !reducedMotion()); // the reader's choice: play or pause
  const [vis, setVis] = useState(true);
  const [unit, setUnit] = useState(HERO_UNIT);
  const [agg, setAgg] = useState<Partial<Record<DS, Agg>>>({});
  const [hov, setHov] = useState<Hover>(null);
  const [stripLog, setStripLog] = useState(true); // panel 5's scale
  const p1 = useRef<HTMLDivElement>(null), p2 = useRef<HTMLDivElement>(null), p4 = useRef<HTMLDivElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const { man, state, n } = useFrames(ds);

  useEffect(() => { Promise.all([loadMeta(), loadGeo()]).then(([m, g]) => { setMeta(m); setTopo(g); }); }, []);
  const key = `${ds}|${V}`;
  useEffect(() => { if (meta && !core[key] && meta.datasets[ds].stats.includes(V)) loadCore(meta, ds, V).then((c) => setCore((o) => ({ ...o, [key]: c }))).catch(() => {}); }, [meta, key]);
  useEffect(() => { if (!agg[ds]) loadAgg(ds).then((a) => setAgg((o) => ({ ...o, [ds]: a }))).catch(() => {}); }, [ds]);
  useEffect(() => { // pause while the hero is off screen
    const io = new IntersectionObserver(([e]) => setVis(e.isIntersecting), { threshold: 0.15 });
    io.observe(stage.current!); return () => io.disconnect();
  }, []);
  const C = core[key];
  const ready = !!C && state !== 'loading';
  const playing = want && vis && ready;
  const st = meta?.stats[V];
  useEffect(() => { if (st) setStripLog(st.scale === 'log'); }, [V]);

  const g = useMemo(() => (topo ? geoms(topo) : null), [topo]);
  const colors = useMemo(() => {
    if (!meta || !C?.data[V]) return {};
    const vm = varOf(meta, ds, V)!;
    const sc = seqScale(meta.stats[V].scale, epsOf(vm), vm.p995 ?? vm.max ?? 1, vm.p005 ?? 0, undefined, meta.stats[V].scale === 'linear' ? vm.q9 : null);
    const o: Record<string, string> = {};
    meta.units.forEach((u, i) => (o[u.i] = sc.colorOf(C.data[V][i][year - 1992])));
    return o;
  }, [meta, C, ds, V, year]);

  const idx = useMemo(() => (meta ? Object.fromEntries(meta.units.map((u, i) => [u.i, i])) : {}) as Record<string, number>, [meta]);
  const valueAt = (id: string) => {
    const v = C?.data[V]?.[idx[id]]?.[year - 1992];
    return v === null || v === undefined ? (es ? 'sin valor' : 'no value') : `${fmtStat(meta!, ds, V, v, lang)} · ${year}`;
  };
  const people = (n: number) => `${int(n, lang)} ${es ? 'habitantes (censo 2024)' : 'people (2024 census)'}`;
  const chip = (p: Pane) => {
    if (!hov || hov.p !== p || !meta || idx[hov.id] === undefined) return null;
    const u = meta.units[idx[hov.id]];
    const el = (p === 1 ? p1 : p === 2 ? p2 : p4).current, w = el?.clientWidth ?? 400, ht = el?.clientHeight ?? 500;
    const sub = p === 4 ? `${meta.depts.find((d) => d.code === u.d)?.name ?? ''} · ${people(u.popc24)}` : undefined;
    return <HoverChip h={hov} w={w} ht={ht} name={u.n} sub={sub} value={valueAt(hov.id)} />;
  };
  const selU = meta && idx[unit] !== undefined ? meta.units[idx[unit]] : null;
  /** Below xl the figures follow one another down the page; on a computer each is a cell of the grid (a subgrid of
   *  caption, panel and legend, so the panels of a row line up). scroll-mt keeps a figure clear of the sticky header. */
  const fig = 'm-0 min-w-0 scroll-mt-20 xl:grid xl:grid-rows-subgrid xl:row-span-3 xl:gap-y-0';
  /** Below xl panel 3 is out of sight when panels 4–6 change the selection: a link back up to it. */
  const toP3 = (
    <button type="button" class="xl:hidden text-sand hover:underline" onClick={() => document.getElementById('hero-p3')?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>
      {es ? 'Verlo en el tiempo (panel 3)' : 'See it over time (panel 3)'} ↑</button>
  );
  const era = eraOf(ds, year);
  const viirs = seriesOf(ds) === 'viirs-like';
  const name = s.ds[seriesOf(ds)];
  const sch = man?.stretch ? stretchAt(man.stretch, year) : undefined;
  const tickPos = (v: number) => sch ? stretchPos(sch, v) : 0;
  const pixel = viirs ? '~464 m' : '~928 m';
  const pw = st?.family === 'pw';
  // in running text: lower-case the first letter only ("Mean light over land" → "mean light…"), never an acronym (PW SD, DE PP)
  const what = meta ? statName(meta, V, lang).replace(/^(\p{Lu})(?=\p{Ll})/u, (c) => c.toLowerCase()) : '';
  const scaleTxt = st?.scale === 'log' ? (es ? 'escala log' : 'log scale') : (es ? 'clases: novenos de todos los años' : 'classes: ninths of all years');
  const panel = 'relative h-[380px] sm:h-[460px] lg:h-[500px] rounded-3xl overflow-hidden border border-white/[.08] bg-night';
  const legendRow = 'mt-2 grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 items-center text-[12px]';
  // the swatches under the ramp: a 0 (observed dark for a level of light) if the statistic reaches 0, and the
  // unit-years without a value (the CV, the Gini, the mean of the lit pixels of a unit with no light)
  const vmV = meta ? varOf(meta, ds, V) : undefined;
  const lightV = !meta || isLight(meta, V);
  const zeroLab = lightV ? s.legend.dark : st?.unit === 'share' ? (es ? '0 = nada iluminado' : '0 = none lit') : '0';
  const hasZero = !vmV || (vmV.min ?? 0) <= 0, hasNone = !!vmV && (vmV.missing ?? 0) > 0;
  const ramp = ( // panel 2's colour scale, which panel 4 shares
    <div>
      <div class="flex h-[8px] rounded-sm overflow-hidden">{NIGHT.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
      <div class="flex flex-wrap justify-between items-center gap-x-2 text-[10px] text-ink-3 mt-0.5"><span>{lightV ? (es ? 'tenue' : 'dim') : (es ? 'bajo' : 'low')}</span>
        {/* on a phone the swatches take a line of their own, under the ends of the ramp */}
        <span class="order-last w-full sm:order-none sm:w-auto flex flex-wrap justify-center gap-x-3">
          {hasZero && <span class="flex items-center gap-1 text-ink-2"><span class="w-2.5 h-2.5 rounded-[2px]" style={{ background: DARK0 }} />{zeroLab}</span>}
          {hasNone && <span class="flex items-center gap-1 text-ink-2"><span class="w-2.5 h-2.5 rounded-[2px] border border-white/10" style={{ background: UNDEF }} />{es ? 'sin valor' : 'no value'} ({noValueWhy(meta, V, es)})</span>}
        </span>
        <span>{lightV ? (es ? 'brillante' : 'bright') : (es ? 'alto' : 'high')}</span></div>
    </div>
  );
  return (
    <div ref={stage} class="mt-10 grid gap-3">
      <div class="flex flex-wrap items-start justify-between gap-3">
        {meta ? <Selector meta={meta} sel={sel} set={setSel} lang={lang} /> : <div class="h-[38px]" />}
        <p class="text-[13px] text-ink-3 max-w-[70ch] text-pretty">{es ? 'Mismo conjunto, mismo año, seis miradas: los píxeles (1), los valores municipales calculados a partir de ellos (2), un municipio en el tiempo (3), los municipios según su población (4), cada municipio por departamento (5) y los más y menos iluminados (6). Haga clic en un municipio en cualquier panel para seguirlo.' : 'Same dataset, same year, six views: the pixels (1), the municipal values computed from them (2), one municipality over time (3), the municipalities by population (4), every municipality by department (5) and the brightest and dimmest (6). Click a municipality in any panel to follow it.'}</p>
      </div>
      <Timeline ds={ds} lang={lang} year={year} onYear={setYear} mode="level" keyboard={false} loop playing={playing} want={want} onPlaying={setWant} />
      <div class="grid gap-x-4 gap-y-10 xl:grid-cols-3">
        <figure id="hero-p1" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">1</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Lo que ve el satélite' : 'What the satellite sees'}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? `Compuesto anual ${name} · píxeles de ${pixel} · ${viirs ? 'radiancia' : 'números digitales'}` : `${name} annual composite · ${pixel} pixels · ${viirs ? 'radiance' : 'digital numbers'}`}</span></span>
          </figcaption>
          <div class={panel} ref={p1}>
            {g && <RasterPanel g={g} man={man} ds={ds} year={year} sel={unit} onPick={setUnit}
              onHover={(id, x, y) => setHov(id ? { id, x, y, p: 1 } : null)}
              label={es ? `Imagen satelital de luces nocturnas de Bolivia, ${year}, ${name}` : `Satellite night-light image of Bolivia, ${year}, ${name}`} />}
            {chip(1)}
            {state === 'loading' && <div class="absolute inset-0 grid place-items-center text-[13px] text-ink-3">{es ? 'Cargando imágenes' : 'Loading images'} {man ? `${n}/${man.years.length}` : '…'}</div>}
            {state === 'none' && <div class="absolute inset-0 grid place-items-center text-[13px] text-ink-3 px-6 text-center">{es ? 'Las imágenes satelitales no están disponibles en esta vista.' : 'The satellite images are not available in this view.'}</div>}
            <div class="absolute right-4 top-4 flex flex-col items-end gap-2 pointer-events-none">
              <div class="text-[44px] sm:text-[56px] font-semibold num leading-none tracking-tight">{year}</div>
              <span class="chip bg-night/70 w-fit">{s.eraShort[era - 1]}{isPartial(ds, year) ? ` · ${s.badge.partial}` : ''}</span>
            </div>
          </div>
          {sch && (
            <div class={legendRow}>
              <div class="text-ink-2">{es ? 'Luz en cada píxel' : 'Light in each pixel'}<span class="block text-[10.5px] text-ink-3">{sch.units} · {es ? 'escala log' : 'log scale'}</span></div>
              <div>
                <div class="h-[8px] rounded-sm" style={{ background: `linear-gradient(90deg, ${sch.stops.map(([p, c]) => `${c} ${p * 100}%`).join(', ')})` }} />
                <div class="relative h-[14px] text-[10px] text-ink-3 mt-0.5 num">
                  {sch.ticks.map((v, i) => (
                    <span class={`absolute whitespace-nowrap ${v === sch.lit ? 'text-ink' : ''}`} style={{ left: `${tickPos(v)}%`, transform: i === 0 ? 'none' : i === sch.ticks.length - 1 ? 'translateX(-100%)' : 'translateX(-50%)' }}>
                      {i === sch.ticks.length - 1 ? '≥' : ''}{v}{v === sch.lit ? (es ? ' iluminado' : ' lit') : ''}</span>
                  ))}
                  {sch.lit != null && <span class="absolute -top-[11px] h-[10px] border-l border-ink" style={{ left: `${tickPos(sch.lit)}%` }} />}
                </div>
              </div>
            </div>
          )}
        </figure>
        <figure id="hero-p2" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">2</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Lo que registra el conjunto' : 'What the dataset records'}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? `343 municipios · ${what} · ${s.kind[isRH(ds) ? 'reharmonized' : 'original'].toLowerCase()}` : `343 municipalities · ${what} · ${s.kind[isRH(ds) ? 'reharmonized' : 'original'].toLowerCase()}`}</span></span>
          </figcaption>
          <div class={panel} ref={p2}>
            {g && topo ? <CanvasMap topo={topo} g={g} level="mun" colors={colors} selected={unit} onPick={setUnit}
              ariaLabel={es ? `Mapa de los 343 municipios de Bolivia coloreados por ${what}, ${year}` : `Map of Bolivia's 343 municipalities coloured by ${what}, ${year}`}
              onHover={(id, x, y) => setHov(id ? { id, x, y, p: 2 } : null)} /> : <div class="w-full h-full animate-pulse bg-surface-1/40" />}
            {chip(2)}
            <div class="absolute right-4 top-4 flex flex-col items-end gap-2 pointer-events-none"><span class="chip bg-night/70 num">{year}</span>
              <span class="chip bg-night/70 w-fit">{s.eraShort[era - 1]}</span></div>
          </div>
          <div class={legendRow}>
            <div class="text-ink-2">{meta ? statName(meta, V, lang) : ''}<span class="block text-[10.5px] text-ink-3">{scaleTxt}</span></div>
            {ramp}
          </div>
        </figure>
        <figure id="hero-p3" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">3</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Un municipio en el tiempo' : 'One municipality over time'}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? 'Con su departamento y Bolivia · haga clic en otro panel para cambiarlo' : 'With its department and Bolivia · click any other panel to change it'}</span></span>
          </figcaption>
          <UnitPanel lang={lang} ds={ds} stat={V} meta={meta} C={C} A={agg[ds]} unit={unit} year={year} onUnit={setUnit} />
        </figure>
        <figure id="hero-p4" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">4</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Municipios grandes y pequeños' : 'Big and small municipalities'}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? 'Área = habitantes (censo 2024) · agrupados por departamento' : 'Area = people (2024 census) · grouped by department'}</span></span>
          </figcaption>
          <div class={panel} ref={p4}>
            <PopTreemap lang={lang} meta={meta} colors={colors} sel={unit} onPick={setUnit}
              onHover={(id, x, y) => setHov(id ? { id, x, y, p: 4 } : null)}
              label={es ? `Mapa de árbol de los 343 municipios por departamento: el área es su población en el censo 2024 y el color, ${what} en ${year}`
                : `Treemap of the 343 municipalities by department: the area is their 2024 census population and the colour, ${what} in ${year}`} />
            {chip(4)}
          </div>
          <div>
            <div class={legendRow}>
              <div class="text-ink-2">{es ? 'Color como en el panel 2' : 'Colour as in panel 2'}<span class="block text-[10.5px] text-ink-3">{es ? 'área = habitantes' : 'area = people'}</span></div>
              {ramp}
            </div>
            {selU && (
              <p class="mt-1.5 text-[12px] text-ink-2 flex flex-wrap items-baseline gap-x-3 gap-y-0.5">
                <span class="min-w-0"><span class="text-ink-3">{es ? 'Seleccionado:' : 'Selected:'}</span> {selU.n} · <span class="num">{people(selU.popc24)}</span> · <span class="num">{valueAt(unit)}</span></span>
                {toP3}
              </p>
            )}
          </div>
        </figure>
        <figure id="hero-p5" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">5</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Cada municipio, por departamento' : 'Every municipality, by department'}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? 'Un punto por municipio · un diagrama de caja por departamento' : 'One dot per municipality · a box plot per department'}</span></span>
          </figcaption>
          <StripPanel lang={lang} ds={ds} stat={V} meta={meta} C={C} year={year} unit={unit} onUnit={setUnit} log={stripLog} onLog={setStripLog} />
          <StripLegend lang={lang} ds={ds} stat={V} meta={meta} C={C} year={year} unit={unit} onUnit={setUnit} log={stripLog} />
          {selU && <p class="xl:hidden mt-1.5 text-[12px]">{toP3}</p>}
        </figure>
        <figure id="hero-p6" class={fig}>
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">6</span>
            <span><span class="text-[15px] font-semibold">{isLight(meta, V) ? (es ? 'Los más y los menos iluminados' : 'Brightest and dimmest') : (es ? 'Los más altos y los más bajos' : 'Highest and lowest')}</span>
            <span class="block text-[12.5px] text-ink-3 text-pretty">{es ? 'Los 10 primeros y los 10 últimos de los 343 · haga clic en una barra' : 'The top 10 and bottom 10 of the 343 · click a bar to select'}</span></span>
          </figcaption>
          <TopBottomPanel lang={lang} ds={ds} stat={V} meta={meta} C={C} year={year} unit={unit} onUnit={setUnit} />
          <RankLine lang={lang} ds={ds} stat={V} meta={meta} C={C} year={year} unit={unit} onUnit={setUnit} />
          {selU && <p class="xl:hidden mt-1.5 text-[12px]">{toP3}</p>}
        </figure>
      </div>
      {meta && <StatNote meta={meta} ds={ds} stat={V} lang={lang} />}
      <p class="text-[13px] text-ink-3 max-w-[90ch] text-pretty">{es
        ? <>El panel 2 se calcula a partir del panel 1: {pw ? 'el estadístico de los píxeles de cada municipio, cada uno con el peso de la gente que vive en él (WorldPop 2024)' : 'el estadístico de los píxeles de tierra de cada municipio'}{isRH(ds) ? ', y en la era 1 cada municipio pasa a la escala de la era 2 con el factor de enlace de su familia, con un intervalo del 95 %' : ''}. El panel 3 muestra además el mismo estadístico de su departamento y de Bolivia, calculado sobre sus píxeles. El panel 4 da a cada municipio un área proporcional a su población en el censo 2024, dentro de su departamento: las cajas grandes son las ciudades donde vive la mayoría; las pequeñas, los municipios rurales. Los paneles 5 y 6 reparten y ordenan los valores del año; el eje del panel 5 y los colores quedan fijos para todo el periodo, así los puntos se mueven con los años. Las dos eras vienen de instrumentos distintos: compare el cambio dentro de una era. El panel 1 muestra los píxeles tal como los registra la serie; su escala de color va de la luz más tenue al 5 % más brillante de cada era. <a class="text-sand hover:underline" href={link('evaluation', lang)}>Qué conjunto y estadístico para qué →</a></>
        : <>Panel 2 is computed from panel 1: {pw ? 'the statistic of each municipality’s pixels, each weighted by the people who live in it (WorldPop 2024)' : 'the statistic of each municipality’s land pixels'}{isRH(ds) ? ', and in era 1 each municipality is put on era 2’s scale by its family’s link factor, with a 95 % interval' : ''}. Panel 3 adds the same statistic for its department and Bolivia, computed over their pixels. Panel 4 gives each municipality an area proportional to its people in the 2024 census, inside its department: the big boxes are the cities where most Bolivians live, the small ones the rural municipalities. Panels 5 and 6 spread and rank the year’s values; panel 5’s axis and the colours are fixed for the whole period, so the dots move with the years. The two eras come from different instruments: compare change within one era. Panel 1 shows the pixels as the series records them; its colour scale runs from the faintest light to the brightest 5 % of each era. <a class="text-sand hover:underline" href={link('evaluation', lang)}>Which dataset and statistic for what →</a></>}</p>
    </div>
  );
}

/** The four datasets, by series: their statistics, and what the evaluation recommends each evaluated statistic for. */
function DatasetGrid({ lang, meta, ev }: { lang: Lang; meta: Meta | null; ev: Evaluation | null }) {
  const es = lang === 'es', s = t(lang);
  return (
    <div class="grid gap-4 lg:grid-cols-2">
      {SERIES_KEYS.map((sk) => (
        <div class="card p-5 min-w-0">
          <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[sk] }} /><h3 class="text-[18px] font-semibold">{s.ds[sk]}</h3>
            {meta && <span class="text-[12.5px] text-ink-3">· {meta.series[sk].source} · {meta.series[sk].pixel}</span>}</div>
          <div class="mt-3 grid gap-2 sm:grid-cols-2">
            {DATASETS.filter((d) => seriesOf(d) === sk).map((d) => {
              const recs = ev ? recommendedFor(ev, d) : [];
              const n = meta ? statsOf(meta, d).length : 0;
              return (
                <div class="rounded-xl border border-white/[.08] bg-surface-1/40 p-3 flex flex-col min-w-0">
                  <a href={link('data', lang, d)} class="font-mono text-[12.5px] text-ink hover:underline break-all">{d}</a>
                  <div class="text-[12.5px] text-ink-2 mt-0.5">{s.kind[isRH(d) ? 'reharmonized' : 'original']}{n ? ` · ${n} ${es ? 'estadísticos' : 'statistics'}` : ''}</div>
                  <div class="mt-2 flex flex-wrap gap-1 flex-1 content-start">
                    {recs.length ? recs.map((r) => <span class="chip !text-[11px] !border-[#7fe3d6]/40 !text-[#bdf2ea]">★ {recLabel(r, lang, true)}</span>)
                      : ev && <span class="chip !text-[11px] text-ink-3">{es ? 'No recomendado para ningún propósito' : 'Not recommended for any purpose'}</span>}
                  </div>
                  <div class="mt-2 flex gap-3 text-[12.5px]">
                    <a class="text-sand hover:underline" href={linkQ('explore', lang, d === DEFAULT_SEL.ds ? '' : `ds=${d}`)}>{es ? 'Explorar' : 'Explore'}</a>
                    <a class="text-sand hover:underline" href={link('data', lang, d)}>{es ? 'Datos' : 'Data'}</a>
                    <a class="text-sand hover:underline" href={link('docs', lang, `${d}/readme`)}>README</a>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

function CopyBtn({ text, label, done }: { text: string; label: string; done: string }) {
  const [ok, setOk] = useState(false);
  return <button class="btn !py-1.5 text-[13px]" onClick={async () => { try { await navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1400); } catch {} }}>{ok ? done : label}</button>;
}

/** The project's citation (README "License and citation"), with the Zenodo DOI; each dataset's own is on the cite page. */
function CiteHome({ lang, cite }: { lang: Lang; cite: ProjectCite }) {
  const es = lang === 'es';
  const doiUrl = `https://doi.org/${cite.doi}`;
  return (
    <section id="cite" class="mt-20 scroll-mt-24">
      <div class="eyebrow">{es ? 'Citar' : 'Cite'}</div>
      <h2 class="mt-2 text-[24px] font-semibold tracking-tight">{es ? 'Cómo citar NTL4Bolivia' : 'How to cite NTL4Bolivia'}</h2>
      <div class="mt-5 card p-5 lg:p-6">
        <p class="text-[15.5px] text-ink leading-relaxed max-w-[95ch]">
          Mendez, C. (2026). <em>{PROJECT_TITLE}</em> [data set, version {cite.version}]. Nagoya University.{' '}
          <a class="text-sand underline decoration-sand/40 hover:decoration-sand break-all" href={doiUrl}>{doiUrl}</a>
        </p>
        <div class="mt-4 flex flex-wrap items-center gap-2">
          <CopyBtn text={projectApa(cite)} label={es ? 'Copiar APA' : 'Copy APA'} done={es ? 'Copiado ✓' : 'Copied ✓'} />
          <CopyBtn text={projectBibtex(cite)} label={es ? 'Copiar BibTeX' : 'Copy BibTeX'} done={es ? 'Copiado ✓' : 'Copied ✓'} />
          <a class="btn !py-1.5 text-[13px]" href={link('cite', lang)}>{es ? 'La cita de cada conjunto' : 'Each dataset’s citation'} →</a>
          <span class="ml-auto inline-flex items-center gap-2 text-[13px]">
            <span class="chip !py-0.5">DOI</span>
            <a class="font-mono text-sand underline decoration-sand/40 hover:decoration-sand" href={doiUrl}>{cite.doi}</a>
          </span>
        </div>
        <details class="mt-4 group">
          <summary class="cursor-pointer text-[13px] text-ink-2 hover:text-ink">BibTeX</summary>
          <pre class="mt-2 text-[12px] bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto">{projectBibtex(cite)}</pre>
        </details>
        <p class="mt-4 text-[13px] text-ink-3 max-w-[95ch]">{es
          ? 'Nombre también el conjunto de datos y el estadístico que usa (por ejemplo viirs-like-original, ntl_mean), y cite la fuente de luz de la que parte. El DOI reúne todas las versiones, archivadas en Zenodo, y siempre lleva a la última. Licencia CC BY 4.0.'
          : 'Also name the dataset and the statistic you use (for example viirs-like-original, ntl_mean), and cite the light source it is built from. The DOI covers every version, archived on Zenodo, and always resolves to the latest. Licence CC BY 4.0.'}</p>
      </div>
    </section>
  );
}

export default function HomeView({ lang, cite }: { lang: Lang; cite: ProjectCite }) {
  const es = lang === 'es';
  const [meta, setMeta] = useState<Meta | null>(null);
  const [ev, setEv] = useState<Evaluation | null>(null);
  useEffect(() => { loadMeta().then(setMeta).catch(() => {}); loadEvaluation().then(setEv).catch(() => {}); }, []);
  const doors = [
    { k: es ? 'Investigación' : 'Research', h: es ? 'Seis conjuntos listos para analizar' : 'Six analysis-ready datasets',
      p: es ? 'Muchos estadísticos zonales por municipio, departamento y país, por año (cuatro conjuntos) y por mes (dos), en CSV, Stata y mapas, con diccionario, registro de calidad, una evaluación común y un kit que replica todo con un comando.' : 'Many zonal statistics for every municipality, department and the country, by year (four datasets) and by month (two), in CSV, Stata and maps, with a dictionary, a quality register, a common evaluation and a kit that replicates everything with one command.',
      href: link('data', lang), cta: es ? 'Descargar los datos' : 'Download the data' },
    { k: es ? 'Políticas públicas' : 'Policy', h: es ? 'Una ficha por municipio' : 'A profile for every municipality',
      p: es ? 'Luz total y su puesto, crecimiento dentro de cada era, censos y el Atlas ODS, en una página.' : 'Total light and its rank, growth within each era, census and the SDG Atlas, on one page.',
      href: link('municipality', lang, '020101'), cta: es ? 'Ver La Paz' : 'See La Paz' },
    { k: es ? 'Docencia' : 'Teaching', h: es ? 'Del píxel al panel' : 'From pixel to panel',
      p: es ? 'Una historia guiada, una introducción a la teledetección y una guía de ejercicios.' : 'A guided story, a remote-sensing primer and a lab sheet of exercises.',
      href: link('story', lang), cta: es ? 'Empezar la historia' : 'Start the story' },
    { k: es ? 'Herramientas de IA' : 'AI tools', h: es ? 'Para asistentes y agentes' : 'For assistants and agents',
      p: es ? 'llms.txt, una API JSON estática y un servidor MCP local que consulta los datos y los hallazgos con sus advertencias (en inglés).' : 'llms.txt, a static JSON API and a local MCP server that queries the data and the findings with their caveats.',
      href: link('ai', lang), cta: es ? 'IA y LLM' : 'AI & LLMs' },
  ];
  // the atlas's three time scales: the yearly and monthly datasets, and the daily nights of the Earth Engine app (a viewer)
  const scales = [
    { k: es ? 'Anual' : 'Yearly', href: link('explore', lang), ext: false,
      p: es ? 'Cuatro conjuntos de datos, cada año de 1992 a 2024: dos series satelitales, cada una original o rearmonizada.' : 'Four datasets, every year from 1992 to 2024: two satellite series, each original or reharmonized.' },
    { k: es ? 'Mensual' : 'Monthly', href: link('monthly', lang), ext: false,
      p: es ? 'Dos conjuntos de datos, cada mes de abril de 1992 a diciembre de 2024, con banderas de nubes, incendios y meses repetidos.' : 'Two datasets, every month from April 1992 to December 2024, with flags for clouds, fires and repeated months.' },
    { k: es ? 'Diaria' : 'Daily', href: geeAppUrl(DAILY_APP, lang), ext: true,
      p: es ? 'Cada noche desde enero de 2012, en una app de Google Earth Engine (Black Marble de la NASA): haga clic en un lugar, vea su luz noche a noche y descargue la serie.' : 'Every night since January 2012, in a Google Earth Engine app (NASA’s Black Marble): click a place, see its light night by night and download the series.' },
  ];
  return (
    <div>
      <section class="pt-10 lg:pt-14">
        <div class="grid gap-6 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:items-center">
          <div>
            <div class="eyebrow">{es ? 'Datos abiertos · 1992–2024' : 'Open data · 1992–2024'}</div>
            {/* the project's name, as its citation gives it (src/lib/cite.ts, PROJECT_TITLE); the Spanish one translated */}
            <h1 class="mt-3 text-[38px] sm:text-[50px] font-semibold tracking-tight leading-[1.05]">
              <span class="text-sand">NTL4Bolivia</span>: {es ? 'Atlas Subnacional de Luces Nocturnas de Bolivia' : 'The Subnational Nighttime Lights Atlas of Bolivia'}
            </h1>
            <p class="mt-3 text-[19px] sm:text-[22px] text-ink-2 leading-snug">{es ? 'Dónde se enciende Bolivia, municipio por municipio.' : 'Where Bolivia lights up, municipality by municipality.'}</p>
            <dl class="mt-7 grid grid-cols-4 gap-4 max-w-[560px]">
              {[[343, es ? 'municipios y TIOC' : 'municipalities & TIOCs'], [33, es ? 'años, en dos eras' : 'years, in two eras'], [6, es ? 'conjuntos, anuales y mensuales' : 'datasets, yearly and monthly'],
                [meta?.stat_order.length ?? 99, es ? 'estadísticos zonales' : 'zonal statistics']].map(([n, l]) => (
                <div><dt class="text-[30px] font-semibold num leading-none">{n}</dt><dd class="text-[12.5px] text-ink-3 mt-1.5">{l}</dd></div>
              ))}
            </dl>
          </div>
          <div>
            <p class="text-[17px] text-ink-2 max-w-[56ch] leading-relaxed">{es
              ? 'Luces nocturnas satelitales para los 343 municipios y territorios indígenas de Bolivia, al alcance de investigadores y analistas en tres escalas de tiempo:'
              : 'Satellite night lights for Bolivia’s 343 municipalities and indigenous territories, within easy reach of researchers and analysts at three time scales:'}</p>
            <ul class="mt-3 grid gap-2 max-w-[56ch]">
              {scales.map((s) => (
                <li class="flex gap-3 items-baseline text-[15px] leading-snug">
                  <a class="shrink-0 w-[78px] font-semibold text-sand hover:underline" href={s.href} {...(s.ext ? { target: '_blank', rel: 'noopener' } : {})}>{s.k}{s.ext ? ' ↗' : ''}</a>
                  <span class="text-ink-2">{s.p}</span>
                </li>
              ))}
            </ul>
            <p class="mt-3 text-[14px] text-ink-3 max-w-[56ch] leading-relaxed">{es
              ? 'Cada conjunto trae muchos estadísticos zonales (la media simple, la media ponderada por población, el total, los percentiles, el píxel más brillante, la desigualdad dentro de cada municipio…). Una evaluación común, fijada antes de ejecutarla, dice cuál de los dos estadísticos principales usar para qué.'
              : 'Each dataset carries many zonal statistics (the plain mean, the population-weighted mean, the total, percentiles, the brightest pixel, the inequality inside each municipality…). One common evaluation, fixed before it was run, says which of the two headline statistics to use for what.'}</p>
            <div class="mt-5 max-w-[440px]"><Search lang={lang} placeholder={es ? 'Busque su municipio: “Sucre”, “Riberalta”, “020101”…' : 'Find your municipality: “Sucre”, “Riberalta”, “020101”…'} /></div>
            <div class="mt-5 flex flex-wrap gap-3">
              <a class="btn btn-primary" href={link('explore', lang)}>{es ? 'Explorar el mapa' : 'Explore the map'} →</a>
              <a class="btn" href={link('evaluation', lang)}>{es ? 'Qué usar para qué' : 'Which to use for what'}</a>
              <a class="btn" href={link('findings', lang)}>{es ? 'Hallazgos' : 'Findings'}</a>
              <a class="btn" href="#cite">{es ? 'Citar' : 'Cite'}</a>
            </div>
          </div>
        </div>
        <HeroStage lang={lang} />
      </section>

      <div class="mt-8 grid gap-4 md:grid-cols-2">
        <a href={link('monthly', lang)} class="card px-5 py-4 flex flex-col gap-1.5 hover:border-white/25 group">
          <span class="flex items-center gap-3"><span class="chip !text-sand !border-sand/40">{es ? 'Mensual' : 'Monthly'}</span>
            <span class="text-[15px] font-semibold">{es ? 'Cada mes, de abril de 1992 a diciembre de 2024' : 'Every month, April 1992 to December 2024'}</span></span>
          <span class="text-[13.5px] text-ink-2">{es ? 'Estaciones y choques breves para cada municipio, con banderas de nubes, incendios y meses repetidos.' : 'Seasons and short shocks for every municipality, with flags for clouds, fires and repeated months.'}
            <span class="text-sand group-hover:underline"> {es ? 'Series mensuales' : 'Monthly series'} →</span></span>
        </a>
        <a href={geeAppUrl(DAILY_APP, lang)} target="_blank" rel="noopener" class="card px-5 py-4 flex flex-col gap-1.5 hover:border-white/25 group">
          <span class="flex items-center gap-3"><span class="chip !text-sand !border-sand/40">{es ? 'Diaria' : 'Daily'}</span>
            <span class="text-[15px] font-semibold">{es ? 'Cada noche, desde enero de 2012' : 'Every night, since January 2012'}</span></span>
          <span class="text-[13.5px] text-ink-2">{es ? 'Las noches de Black Marble de la NASA en una app de Google Earth Engine: haga clic en cualquier lugar de Bolivia para ver su luz noche a noche, en anillos de 1, 5 y 10 km, y descargue la serie en CSV. Un visor, no uno de los conjuntos de datos.' : 'NASA’s Black Marble nights in a Google Earth Engine app: click any place in Bolivia to see its light night by night, in rings of 1, 5 and 10 km, and download the series as CSV. A viewer, not one of the datasets.'}
            <span class="text-sand group-hover:underline"> {es ? 'Abrir la app diaria' : 'Open the daily app'} ↗</span></span>
        </a>
      </div>
      {/* the six datasets in GDO-Bolivia and its package (src/lib/gdo.ts) */}
      <p class="mt-4 text-[13.5px] text-ink-3">{es
        ? <>Los seis conjuntos también forman parte de <a class="text-sand hover:underline" href={`${GDO_PROJECT}?lang=es`}>GDO-Bolivia</a>, el Observatorio de GeoDesarrollo de Bolivia, y se cargan en Python con <a class="text-sand hover:underline" href={GEO4BOLIVIA_DOCS} hreflang="en">geo4bolivia</a>: <code class="text-ink-2">geo.load("ntl_viirs")</code>.</>
        : <>The six datasets are also part of <a class="text-sand hover:underline" href={GDO_PROJECT}>GDO-Bolivia</a>, the GeoDevelopment Observatory of Bolivia, and load in Python with <a class="text-sand hover:underline" href={GEO4BOLIVIA_DOCS}>geo4bolivia</a>: <code class="text-ink-2">geo.load("ntl_viirs")</code>.</>}</p>

      <section class="mt-20">
        <div class="eyebrow">{es ? 'Cuatro conjuntos, una evaluación' : 'Four datasets, one evaluation'}</div>
        <h2 class="mt-2 text-[24px] font-semibold tracking-tight">{es ? 'Qué recomienda la evaluación' : 'What the evaluation recommends'}</h2>
        <p class="mt-3 text-[15px] text-ink-2 leading-relaxed max-w-[86ch]">{es
          ? <>La media simple y la media ponderada por población de los cuatro conjuntos, ocho series en total, se evaluaron con los mismos diez criterios, contra el censo, el Atlas ODS y las propias costuras, con reglas de decisión fijadas antes de ejecutar nada. Para niveles y para crecimiento dentro de una era gana la media simple de los conjuntos originales en ambas series. Para crecimiento a través de la costura no se recomienda ninguna serie: ninguna pasa la prueba de la costura con potencia suficiente. Los demás estadísticos no se evaluaron: son exactos y verificados, y cada uno lleva sus advertencias.</>
          : <>The plain mean and the population-weighted mean of the four datasets, eight series in all, were evaluated on the same ten criteria, against the census, the SDG Atlas and the seams themselves, with decision rules fixed before anything was run. For levels and for growth within an era the plain mean of the original datasets wins in both series. For growth across the seam no series is recommended: none passes the seam test with enough power. The other statistics were not evaluated: they are exact and checked, and each carries its caveats.</>}</p>
        <div class="mt-5"><DatasetGrid lang={lang} meta={meta} ev={ev} /></div>
        <div class="mt-4 flex flex-wrap gap-2">
          <a class="btn btn-primary !py-1.5 text-[13px]" href={link('evaluation', lang)}>{es ? 'La evaluación completa' : 'The full evaluation'} →</a>
          <a class="btn !py-1.5 text-[13px]" href={link('methods', lang)}>{es ? 'Métodos' : 'Methods'}</a>
          <a class="btn !py-1.5 text-[13px]" href={link('data', lang, 'replication')}>{es ? 'Replicación' : 'Replication'}</a>
        </div>
      </section>

      <section class="mt-20">
        <div class="grid gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] items-start">
          <div>
            <div class="eyebrow">{es ? 'El problema de la costura' : 'The seam problem'}</div>
            <h2 class="mt-2 text-[24px] font-semibold tracking-tight">{es ? 'Dos eras que no coinciden' : 'Two eras that do not match'}</h2>
            <p class="mt-3 text-[15px] text-ink-2 leading-relaxed">{es
              ? 'Las dos series son productos globales que unen dos eras satelitales. En los municipios de Bolivia la unión no se sostiene: en el cambio de sensor los municipios más tenues saltan mucho más que en cualquier año ordinario, mientras el total nacional parece ordinario, y enero de 2017 trae un segundo salto. Los conjuntos rearmonizados enlazan cada municipio a través de la costura con su propio factor, con un intervalo del 95 %, y quitan el salto de 2017.'
              : 'Both series are global products that join two satellite eras. In Bolivia\'s municipalities the join does not hold: at the change of sensor the dimmest municipalities jump far more than in any ordinary year, while the national total looks ordinary, and January 2017 brings a second step. The reharmonized datasets link each municipality across the seam by its own factor, with a 95 % interval, and remove the 2017 step.'}</p>
            <p class="mt-3 text-[14px] text-ink-3">{es
              ? 'El gráfico muestra el cambio en la costura de cada quinto de brillo, en unidades de los cambios ordinarios dentro de una era (z). Un punto lleno falla: la costura queda más allá del nivel del 5 % entre todas las ventanas.'
              : 'The chart shows the seam change of each brightness fifth, in units of the ordinary changes within an era (z). A filled dot fails: the seam ranks beyond the 5 % level among all windows.'}</p>
          </div>
          <div class="grid gap-4 sm:grid-cols-2">
            {SERIES_KEYS.map((sk) => (
              <div class="card p-4 min-w-0">
                <h3 class="text-[14px] font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[sk] }} />{t(lang).ds[sk]}
                  <span class="text-ink-3 font-normal">· {sk === 'viirs-like' ? '2011→2013' : '2013→2014'}</span></h3>
                {ev ? <PlotBox label={es ? 'La costura por quinto de brillo (C1)' : 'The seam by brightness fifth (C1)'} height={240} deps={[ev, lang]}
                  build={(w) => seamFifths({ ev, series: sk, lang, width: w, height: 240 })} /> : <div class="h-[240px] animate-pulse" />}
              </div>
            ))}
            <div class="sm:col-span-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2 -mt-1">
              <span class="inline-flex items-center gap-1.5"><span class="w-4 border-t-2 border-dashed" style={{ borderColor: INK[2] }} />{es ? 'Original' : 'Original'}</span>
              <span class="inline-flex items-center gap-1.5"><span class="w-4 h-[2px]" style={{ background: 'linear-gradient(90deg,#d98a26 50%,#27aa9c 50%)' }} />{es ? 'Rearmonizado' : 'Reharmonized'}</span>
              <span class="inline-flex items-center gap-1.5">{es ? 'línea fina: media simple · gruesa: ponderada por población' : 'thin line: plain mean · thick: population-weighted'}</span>
            </div>
          </div>
        </div>
      </section>

      <section class="mt-20">
        <h2 class="text-[24px] font-semibold tracking-tight">{es ? 'Cuatro puertas de entrada' : 'Four ways in'}</h2>
        <div class="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {doors.map((d) => (
            <a href={d.href} class="card p-5 group hover:border-white/25 transition-colors flex flex-col">
              <div class="eyebrow">{d.k}</div>
              <h3 class="mt-2 text-[18px] font-semibold">{d.h}</h3>
              <p class="mt-2 text-[14px] text-ink-2 leading-relaxed flex-1">{d.p}</p>
              <span class="mt-4 text-[14px] text-sand group-hover:underline">{d.cta} →</span>
            </a>
          ))}
        </div>
      </section>

      <section class="mt-20 grid gap-4 md:grid-cols-3">
        <div class="md:col-span-3"><h2 class="text-[24px] font-semibold tracking-tight">{es ? 'Lo que las luces pueden y no pueden decir' : 'What lights can and cannot tell you'}</h2></div>
        <div class="card p-5">
          <div class="eyebrow !text-[#7fe3d6]">{es ? 'Pueden' : 'They can'}</div>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-4">
            <li>{es ? 'Mostrar dónde hay luz eléctrica de noche y cómo se extiende.' : 'Show where there is electric light at night, and how it spreads.'}</li>
            <li>{es ? 'Ordenar municipios por su nivel en un año, y comparar su crecimiento dentro de una era.' : 'Rank municipalities by their level in one year, and compare their growth within an era.'}</li>
            <li>{es ? 'Medir la luz sobre todo el territorio o donde vive la gente, su nivel, su dispersión y su extensión.' : 'Measure light over the whole territory or where people live: its level, its spread and its extent.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow !text-[#f1dcae]">{es ? 'No pueden' : 'They cannot'}</div>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-4">
            <li>{es ? 'Sustituir al PIB, al ingreso o a la pobreza: son un indicador indirecto.' : 'Stand in for GDP, income or poverty: they are a proxy.'}</li>
            <li>{es ? 'Dar un crecimiento fiable de 1992 a 2024: ninguna serie pasa la prueba de la costura. Ni comparar niveles entre las dos series, que usan unidades distintas.' : 'Give a reliable 1992–2024 growth: no series passes the seam test. Nor compare levels between the two series, which use different units.'}</li>
            <li>{es ? 'Separar la luz de casas, minas, quemas de gas o carreteras.' : 'Tell apart light from homes, mines, gas flares or roads.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow">{es ? 'Cómo lo sabemos' : 'How we know'}</div>
          <p class="mt-3 text-[14px] text-ink-2">{es
            ? 'Diez criterios fijados de antemano: la costura por quinto de brillo y la potencia de esa prueba, el cambio censal a través de la costura y dentro de cada era, los niveles frente al censo y al Atlas ODS, el acuerdo entre las series, los ceros y, en los rearmonizados, la precisión en costuras placebo, la cobertura de los intervalos y el ruido del ancla.'
            : 'Ten criteria fixed in advance: the seam by brightness fifth and the power of that test, census change across the seam and within each era, levels against the census and the SDG Atlas, agreement between the series, zeros and, for the reharmonized datasets, accuracy at placebo seams, interval coverage and anchor noise.'}</p>
          <a class="mt-4 inline-block text-[14px] text-sand hover:underline" href={link('evaluation', lang)}>{es ? 'La evaluación' : 'The evaluation'} →</a>
        </div>
      </section>

      <CiteHome lang={lang} cite={cite} />
    </div>
  );
}
