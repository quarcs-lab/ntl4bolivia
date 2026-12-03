// Home: a two-panel hero that plays 33 years of Bolivia at night (left, the satellite pixels;
// right, the reharmonized municipal values built from them), how the seams were closed, then four
// doors for four audiences.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { geoMercator, geoPath } from 'd3-geo';
import { CanvasMap, geoms } from './MapView';
import Search from './Search';
import Timeline from './Timeline';
import { dataUrl, loadCore, loadGeo, loadMeta, loadRH, type Core, type Meta, type RHSummary } from '../lib/data';
import { PlotBox } from './charts';
import { seamByFifth } from './rhCharts';
import { seqScale } from '../lib/scales';
import { NIGHT, SERIES, DARK0, ORIGINAL } from '../lib/palette';
import { eraOf, isPartial, seriesOf, editionDS, type DS } from '../lib/eras';
import { stretchAt, stretchPos, type Stretch } from '../lib/imagery';
import { link, linkQ } from '../lib/links';
import type { Lang } from '../lib/format';
import { t } from '../i18n/ui';

type Manifest = { years: number[]; coordinates: [number, number][]; stretch: Stretch };
// The nine department capitals, to make the lights readable (lon, lat; label side)
const CITIES: [string, number, number, 'start' | 'end'][] = [
  ['La Paz', -68.13, -16.50, 'end'], ['Santa Cruz', -63.18, -17.78, 'start'], ['Cochabamba', -66.16, -17.39, 'start'],
  ['Sucre', -65.26, -19.03, 'start'], ['Oruro', -67.11, -17.97, 'end'], ['Potosí', -65.75, -19.58, 'end'],
  ['Tarija', -64.73, -21.53, 'start'], ['Trinidad', -64.90, -14.83, 'start'], ['Cobija', -68.77, -11.03, 'start'],
];
const imgUrl = (ds: DS, f: string) => dataUrl('').replace(/app-data\/v1\/$/, `imagery/${seriesOf(ds) === 'viirs' ? 'viirslike' : 'dmsplike'}/${f}`);
const PAD = 12; // the same inset as CanvasMap, so both panels frame Bolivia identically
const reducedMotion = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** The series' manifest and its 33 playback frames, decoded ahead of time. */
function useFrames(ds: DS) {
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
  }, [ds]);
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
function RasterPanel({ g, man, ds, year, label }: { g: ReturnType<typeof geoms>; man: Manifest | null; ds: DS; year: number; label: string }) {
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
    <div ref={box} class="absolute inset-0" role="img" aria-label={label}>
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

function HeroStage({ lang }: { lang: Lang }) {
  const es = lang === 'es', s = t(lang);
  const [ds, setDs] = useState<DS>('viirs_rh');
  const [meta, setMeta] = useState<Meta | null>(null);
  const [topo, setTopo] = useState<any>(null);
  const [core, setCore] = useState<Partial<Record<DS, Core>>>({});
  const [year, setYear] = useState(() => (reducedMotion() ? 2024 : 1992));
  const [want, setWant] = useState(() => !reducedMotion()); // the reader's choice: play or pause
  const [vis, setVis] = useState(true);
  const stage = useRef<HTMLDivElement>(null);
  const { man, state, n } = useFrames(ds);

  useEffect(() => { Promise.all([loadMeta(), loadGeo()]).then(([m, g]) => { setMeta(m); setTopo(g); }); }, []);
  useEffect(() => { if (!core[ds]) loadCore(ds).then((c) => setCore((o) => ({ ...o, [ds]: c }))); }, [ds]);
  useEffect(() => { // pause while the hero is off screen
    const io = new IntersectionObserver(([e]) => setVis(e.isIntersecting), { threshold: 0.15 });
    io.observe(stage.current!); return () => io.disconnect();
  }, []);
  const C = core[ds];
  const ready = !!C && state !== 'loading';
  const playing = want && vis && ready;

  const g = useMemo(() => (topo ? geoms(topo) : null), [topo]);
  const colors = useMemo(() => {
    if (!meta || !C) return {};
    const v = meta.datasets[ds].vars.ntl_pw_mean;
    const sc = seqScale('log', v.eps!, v.p995, v.p005);
    const o: Record<string, string> = {};
    meta.units.forEach((u, i) => (o[u.i] = sc.colorOf(C.data.ntl_pw_mean[i][year - 1992])));
    return o;
  }, [meta, C, ds, year]);

  const era = eraOf(ds, year);
  const viirs = seriesOf(ds) === 'viirs';
  const name = viirs ? 'VIIRS-like' : 'DMSP-like';
  const st = man?.stretch ? stretchAt(man.stretch, year) : undefined;
  const tickPos = (v: number) => st ? stretchPos(st, v) : 0;
  const pixel = viirs ? '~464 m' : '~928 m';
  const panel = 'relative h-[380px] sm:h-[460px] lg:h-[500px] rounded-3xl overflow-hidden border border-white/[.08] bg-night';
  const legendRow = 'mt-2 grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 items-center text-[12px]';
  return (
    <div ref={stage} class="mt-10 grid gap-3">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="seg" role="group" aria-label={es ? 'Serie' : 'Series'}>
          {editionDS('rh').map((d) => (
            <button aria-pressed={ds === d} onClick={() => setDs(d)}>
              <span class="inline-block w-2 h-2 rounded-full mr-1.5 align-middle" style={{ background: SERIES[d] }} />{s.ds[d]}
            </button>
          ))}
        </div>
        <p class="text-[13px] text-ink-3">{es ? 'Misma serie, mismo año: el panel 1 muestra los píxeles; el panel 2, los valores municipales calculados a partir de ellos.' : 'Same series, same year: panel 1 shows the pixels; panel 2, the municipal values computed from them.'}</p>
      </div>
      <div class="grid gap-4 md:grid-cols-2">
        <figure class="m-0 min-w-0">
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">1</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Lo que ve el satélite' : 'What the satellite sees'}</span>
            <span class="block text-[12.5px] text-ink-3">{es ? `Compuesto anual ${name} · píxeles de ${pixel} · ${viirs ? 'radiancia' : 'números digitales'}` : `${name} annual composite · ${pixel} pixels · ${viirs ? 'radiance' : 'digital numbers'}`}</span></span>
          </figcaption>
          <div class={panel}>
            {g && <RasterPanel g={g} man={man} ds={ds} year={year}
              label={es ? `Imagen satelital de luces nocturnas de Bolivia, ${year}, ${name}` : `Satellite night-light image of Bolivia, ${year}, ${name}`} />}
            {state === 'loading' && <div class="absolute inset-0 grid place-items-center text-[13px] text-ink-3">{es ? 'Cargando imágenes' : 'Loading images'} {man ? `${n}/${man.years.length}` : '…'}</div>}
            {state === 'none' && <div class="absolute inset-0 grid place-items-center text-[13px] text-ink-3 px-6 text-center">{es ? 'Las imágenes satelitales no están disponibles en esta vista.' : 'The satellite images are not available in this view.'}</div>}
            <div class="absolute right-4 top-4 flex flex-col items-end gap-2 pointer-events-none">
              <div class="text-[44px] sm:text-[56px] font-semibold num leading-none tracking-tight">{year}</div>
              <span class="chip bg-night/70 w-fit">{s.era[seriesOf(ds)][era - 1]}{isPartial(ds, year) ? ` · ${s.badge.partial}` : ''}</span>
            </div>
          </div>
          {st && (
            <div class={legendRow}>
              <div class="text-ink-2">{es ? 'Luz en cada píxel' : 'Light in each pixel'}<span class="block text-[10.5px] text-ink-3">{st.units} · {es ? 'escala log' : 'log scale'}</span></div>
              <div>
                <div class="h-[8px] rounded-sm" style={{ background: `linear-gradient(90deg, ${st.stops.map(([p, c]) => `${c} ${p * 100}%`).join(', ')})` }} />
                <div class="relative h-[14px] text-[10px] text-ink-3 mt-0.5 num">
                  {st.ticks.map((v, i) => (
                    <span class={`absolute whitespace-nowrap ${v === st.lit ? 'text-ink' : ''}`} style={{ left: `${tickPos(v)}%`, transform: i === 0 ? 'none' : i === st.ticks.length - 1 ? 'translateX(-100%)' : 'translateX(-50%)' }}>
                      {i === st.ticks.length - 1 ? '≥' : ''}{v}{v === st.lit ? (es ? ' iluminado' : ' lit') : ''}</span>
                  ))}
                  {st.lit != null && <span class="absolute -top-[11px] h-[10px] border-l border-ink" style={{ left: `${tickPos(st.lit)}%` }} />}
                </div>
              </div>
            </div>
          )}
        </figure>
        <figure class="m-0 min-w-0">
          <figcaption class="mb-2 flex items-baseline gap-2"><span class="num text-[12px] text-ink-3">2</span>
            <span><span class="text-[15px] font-semibold">{es ? 'Lo que registra el panel' : 'What the panel records'}</span>
            <span class="block text-[12.5px] text-ink-3">{es ? '343 municipios · brillo donde vive la gente · rearmonizado, una sola escala' : '343 municipalities · brightness where people live · reharmonized, one scale'}</span></span>
          </figcaption>
          <div class={panel}>
            {g && topo ? <CanvasMap topo={topo} g={g} level="mun" colors={colors} interactive={false} /> : <div class="w-full h-full animate-pulse bg-surface-1/40" />}
            <div class="absolute right-4 top-4 flex flex-col items-end gap-2 pointer-events-none"><span class="chip bg-night/70 num">{year}</span>
              <span class="chip bg-night/70 w-fit">{s.era[ds][era - 1]}</span></div>
          </div>
          <div class={legendRow}>
            <div class="text-ink-2">{es ? 'Brillo donde vive la gente' : 'Brightness where people live'}<span class="block text-[10.5px] text-ink-3">{es ? 'escala log' : 'log scale'}</span></div>
            <div>
              <div class="flex h-[8px] rounded-sm overflow-hidden">{NIGHT.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
              <div class="flex justify-between items-center text-[10px] text-ink-3 mt-0.5"><span>{es ? 'tenue' : 'dim'}</span>
                <span class="flex items-center gap-1 text-ink-2"><span class="w-2.5 h-2.5 rounded-[2px]" style={{ background: DARK0 }} />{s.legend.dark}</span>
                <span class="flex items-center gap-1 text-ink-2"><span class="w-2.5 h-2.5 rounded-[2px] border border-white/10" style={{ background: 'repeating-linear-gradient(135deg, rgba(169,190,187,.55) 0 1px, #0e2125 1px 4px)' }} />{es ? 'sin valor' : 'no value'}</span>
                <span>{es ? 'brillante' : 'bright'}</span></div>
            </div>
          </div>
        </figure>
      </div>
      <Timeline ds={ds} lang={lang} year={year} onYear={setYear} mode="level" keyboard={false} loop playing={playing} onPlaying={setWant} />
      <p class="text-[13px] text-ink-3 max-w-[90ch]">{es
        ? <>El panel 2 se calcula a partir del panel 1: la luz de cada píxel se promedia donde vive la gente de cada municipio, y antes de la costura cada municipio pasa a la escala de la era posterior con su propio factor de enlace. Por eso sus colores se comparan de 1992 a 2024.{st ? ` El panel 1 muestra los píxeles tal como los registra la serie: su escala de color va de la luz más tenue al 5 % más brillante de cada era, así que ahí compare el brillo dentro de una era.` : ''} <a class="text-sand hover:underline" href={link('methods', lang)}>Cómo se rearmoniza →</a></>
        : <>Panel 2 is computed from panel 1: each pixel's light is averaged over where people live in each municipality, and before the seam each municipality is put on the later era's scale by its own link factor. Its colours therefore compare from 1992 to 2024.{st ? ` Panel 1 shows the pixels as the series records them: its colour scale runs from the faintest light to the brightest 5 % of each era, so there compare brightness within an era.` : ''} <a class="text-sand hover:underline" href={link('methods', lang)}>How the reharmonization works →</a></>}</p>
    </div>
  );
}

export default function HomeView({ lang }: { lang: Lang }) {
  const es = lang === 'es';
  const doors = [
    { k: es ? 'Investigación' : 'Research', h: es ? 'Paneles listos para analizar' : 'Analysis-ready panels',
      p: es ? 'CSV y Stata con intervalos del 95 %, diccionario, pruebas prerregistradas y un kit que replica todo con un comando.' : 'CSV and Stata with 95 % intervals, dictionary, pre-registered tests, and a kit that replicates everything with one command.',
      href: link('data', lang, 'viirs-like-reharmonized'), cta: es ? 'Descargar los datos' : 'Download the data' },
    { k: es ? 'Políticas públicas' : 'Policy', h: es ? 'Una ficha por municipio' : 'A profile for every municipality',
      p: es ? 'Trayectorias, posición en su departamento, censos y el Atlas ODS, en una página.' : 'Trajectories, rank in the department, census and the SDG Atlas, on one page.',
      href: link('municipality', lang, '020101'), cta: es ? 'Ver La Paz' : 'See La Paz' },
    { k: es ? 'Docencia' : 'Teaching', h: es ? 'Del píxel al panel' : 'From pixel to panel',
      p: es ? 'Una historia guiada, una introducción a la teledetección y una guía de ejercicios.' : 'A guided story, a remote-sensing primer and a lab sheet of exercises.',
      href: link('story', lang), cta: es ? 'Empezar la historia' : 'Start the story' },
    { k: es ? 'Prensa' : 'Press', h: es ? 'Buscar, ver, citar' : 'Search, see, cite',
      p: es ? 'Encuentre un lugar, vea cómo cambió y cite la fuente en una línea.' : 'Find a place, see how it changed, and cite the source in one line.',
      href: link('explore', lang), cta: es ? 'Abrir el mapa' : 'Open the map' },
  ];
  const series = [
    { ds: 'viirs_rh' as const, name: 'VIIRS-like', v: 'v1.1', orig: 'v3.1.1', src: 'Cheng et al. (2026)', unit: es ? 'radiancia, nW/cm²/sr (escala VIIRS)' : 'radiance, nW/cm²/sr (VIIRS scale)', grid: '~464 m', vars: 40,
      seam: es ? '2011 → 2012, enlazada' : '2011 → 2012, linked', slug: 'viirs-like-reharmonized',
      best: es ? 'Niveles y crecimiento en la escala VIIRS, de 1992 a 2024. Antes de 2012 cada municipio lleva un intervalo del 95 %.' : 'Levels and growth on the VIIRS scale, 1992 to 2024. Before 2012 each municipality carries a 95 % interval.' },
    { ds: 'dmsp_rh' as const, name: 'DMSP-like', v: 'v1.0', orig: 'v1.0', src: 'Chiovelli et al. (2026)', unit: es ? 'números digitales (escala derivada de VIIRS)' : 'digital numbers (VIIRS-derived scale)', grid: '~928 m', vars: 39,
      seam: es ? '2013 → 2014, enlazada' : '2013 → 2014, linked', slug: 'dmsp-like-reharmonized',
      best: es ? 'Crecimiento de largo plazo en la escala derivada de VIIRS, con 2009 reparado. Sin valor donde DMSP no vio luz.' : 'Long-run growth on the VIIRS-derived scale, with 2009 repaired. No value where DMSP saw no light.' },
  ];
  const [rh, setRh] = useState<Record<string, RHSummary> | null>(null);
  useEffect(() => { loadRH().then(setRh).catch(() => {}); }, []);
  return (
    <div>
      <section class="pt-10 lg:pt-14">
        <div class="grid gap-6 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:items-end">
          <div>
            <div class="eyebrow">{es ? 'Bolivia de noche · 1992–2024' : 'Bolivia at night · 1992–2024'}</div>
            <h1 class="mt-3 text-[38px] sm:text-[50px] font-semibold tracking-tight leading-[1.05]">
              {es ? <>Dónde se enciende Bolivia, <span class="text-sand">municipio por municipio</span></> : <>Where Bolivia lights up, <span class="text-sand">municipality by municipality</span></>}
            </h1>
            <dl class="mt-7 grid grid-cols-3 gap-4 max-w-[460px]">
              {[[343, es ? 'municipios y TIOC' : 'municipalities & TIOCs'], [33, es ? 'años en una escala' : 'years on one scale'], [2, es ? 'series rearmonizadas' : 'reharmonized series']].map(([n, l]) => (
                <div><dt class="text-[30px] font-semibold num leading-none">{n}</dt><dd class="text-[12.5px] text-ink-3 mt-1.5">{l}</dd></div>
              ))}
            </dl>
          </div>
          <div>
            <p class="text-[17px] text-ink-2 max-w-[54ch] leading-relaxed">{es
              ? 'Dos paneles rearmonizados de luces nocturnas satelitales para 343 municipios y territorios indígenas: cada uno pone sus dos eras de sensor en una sola escala, de 1992 a 2024, ponderado por dónde vive la gente.'
              : 'Two reharmonized panels of satellite nighttime lights for 343 municipalities and indigenous territories: each puts its two sensor eras on one scale, 1992 to 2024, weighted by where people live.'}</p>
            <div class="mt-5 max-w-[440px]"><Search lang={lang} placeholder={es ? 'Busque su municipio: “Sucre”, “Riberalta”, “020101”…' : 'Find your municipality: “Sucre”, “Riberalta”, “020101”…'} /></div>
            <div class="mt-5 flex flex-wrap gap-3">
              <a class="btn btn-primary" href={link('explore', lang)}>{es ? 'Explorar el mapa' : 'Explore the map'} →</a>
              <a class="btn" href={link('methods', lang)}>{es ? 'Cómo se rearmoniza' : 'How it is reharmonized'}</a>
            </div>
          </div>
        </div>
        <HeroStage lang={lang} />
      </section>

      <section class="mt-20">
        <div class="grid gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] items-start">
          <div>
            <div class="eyebrow">{es ? 'Lo nuevo' : 'What is new'}</div>
            <h2 class="mt-2 text-[24px] font-semibold tracking-tight">{es ? 'Una sola escala de 1992 a 2024' : 'One scale from 1992 to 2024'}</h2>
            <p class="mt-3 text-[15px] text-ink-2 leading-relaxed">{es
              ? 'Las dos series son productos globales que unen dos eras satelitales, calibradas y verificadas con datos de todo el mundo. En los municipios de Bolivia la unión no se sostiene: en el cambio de sensor los municipios más tenues saltan mucho más que en cualquier año ordinario, mientras el total nacional parece ordinario, y enero de 2017 trae un segundo salto. Los paneles rearmonizados lo corrigen para Bolivia: cada municipio se enlaza a través de la costura con su propio factor, con un intervalo del 95 %, y se quita el salto de 2017.'
              : 'Both series are global products that join two satellite eras, calibrated and checked with data from around the world. In Bolivia\'s municipalities the join does not hold: at the change of sensor the dimmest municipalities jump far more than in any ordinary year, while the national total looks ordinary, and January 2017 brings a second step. The reharmonized panels correct this for Bolivia: each municipality is linked across the seam by its own factor, with a 95 % interval, and the 2017 step is removed.'}</p>
            <p class="mt-3 text-[14px] text-ink-3">{es
              ? 'Las pruebas y sus umbrales se fijaron antes de calcular cualquier valor rearmonizado. Lo que no pasa se informa igual.'
              : 'The tests and their bars were fixed before any reharmonized value was computed. What fails is reported too.'}</p>
            <div class="mt-5 flex flex-wrap gap-2">
              <a class="btn btn-primary !py-1.5 text-[13px]" href={link('methods', lang)}>{es ? 'Métodos y pruebas' : 'Methods and tests'} →</a>
              <a class="btn !py-1.5 text-[13px]" href={link('data', lang, 'replication')}>{es ? 'Kit de replicación' : 'Replication kit'}</a>
              <a class="btn !py-1.5 text-[13px]" href={link('original', lang)}>{es ? 'Los paneles originales' : 'The original panels'}</a>
            </div>
          </div>
          <div class="grid gap-4 sm:grid-cols-2">
            {(['viirs_rh', 'dmsp_rh'] as const).map((d) => (
              <div class="card p-4 min-w-0">
                <h3 class="text-[14px] font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{d === 'viirs_rh' ? 'VIIRS-like' : 'DMSP-like'}
                  <span class="text-ink-3 font-normal">· {d === 'viirs_rh' ? '2011→2013' : '2013→2014'}</span></h3>
                <p class="text-[12px] text-ink-3 mt-0.5">{es ? 'Cambio de la luz total en la costura, log' : 'Change in total light across the seam, log'}</p>
                {rh ? <PlotBox label={es ? 'La costura por quinto de brillo' : 'The seam by brightness fifth'} height={230} deps={[rh, lang]}
                  build={(w) => seamByFifth({ s: rh[d], m: 'sum', ds: d, lang, width: w, height: 230 })} /> : <div class="h-[230px] animate-pulse" />}
              </div>
            ))}
            <div class="sm:col-span-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2 -mt-1">
              <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ORIGINAL }} />{es ? 'Publicado' : 'Published'}</span>
              <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style={{ background: 'linear-gradient(90deg,#d98a26 50%,#27aa9c 50%)' }} />{es ? 'Rearmonizado' : 'Reharmonized'}</span>
              <span class="inline-flex items-center gap-1.5"><span class="w-3 h-2.5 rounded-sm bg-white/10" />{es ? 'Rango de cambios ordinarios dentro de una era' : 'Range of ordinary changes within an era'}</span>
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

      <section class="mt-20">
        <h2 class="text-[24px] font-semibold tracking-tight">{es ? 'Dos series, una pregunta' : 'Two series, one question'}</h2>
        <p class="mt-2 text-ink-2 max-w-[75ch]">{es
          ? 'Ambas cubren 1992–2024 con las mismas 343 unidades y la misma ponderación por población, y cada una está en una sola escala. Difieren en el sensor de base y en la unidad de medida: compare su crecimiento y su orden, nunca sus niveles.'
          : 'Both cover 1992–2024 with the same 343 units and the same population weighting, each on one scale. They differ in their base sensor and unit of measurement: compare their growth and ranks, never their levels.'}</p>
        <div class="mt-5 grid gap-4 md:grid-cols-2">
          {series.map((x) => (
            <div class="card p-6">
              <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[x.ds] }} /><h3 class="text-[20px] font-semibold">{x.name}</h3><span class="chip">{es ? 'rearmonizada' : 'reharmonized'} {x.v}</span></div>
              <p class="mt-1 text-[13px] text-ink-3">{es ? 'Fuente' : 'Source'}: {x.src}</p>
              <dl class="mt-4 grid grid-cols-2 gap-y-2 text-[13.5px]">
                <dt class="text-ink-3">{es ? 'Unidad' : 'Unit'}</dt><dd>{x.unit}</dd>
                <dt class="text-ink-3">{es ? 'Píxel' : 'Pixel'}</dt><dd>{x.grid}</dd>
                <dt class="text-ink-3">{es ? 'Variables' : 'Variables'}</dt><dd class="num">{x.vars}</dd>
                <dt class="text-ink-3">{es ? 'Cambio de fuente' : 'Source change'}</dt><dd class="num">{x.seam}</dd>
                <dt class="text-ink-3">{es ? 'Parte de' : 'Built from'}</dt><dd><a class="underline decoration-white/20 hover:decoration-white" href={link('original', lang)}>{es ? 'panel original' : 'original panel'} {x.orig}</a></dd>
              </dl>
              <p class="mt-4 text-[14px] text-ink-2">{x.best}</p>
              <div class="mt-5 flex flex-wrap gap-2">
                <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, x.ds === 'dmsp_rh' ? 'ds=dmsp-like' : '')}>{es ? 'Explorar' : 'Explore'}</a>
                <a class="btn !py-1.5 text-[13px]" href={link('data', lang, x.slug)}>{es ? 'Descargar' : 'Download'}</a>
                <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, `${x.slug}/methods`)}>{es ? 'Métodos' : 'Methods'}</a>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section class="mt-20 grid gap-4 md:grid-cols-3">
        <div class="md:col-span-3"><h2 class="text-[24px] font-semibold tracking-tight">{es ? 'Lo que las luces pueden y no pueden decir' : 'What lights can and cannot tell you'}</h2></div>
        <div class="card p-5">
          <div class="eyebrow !text-[#7fe3d6]">{es ? 'Pueden' : 'They can'}</div>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-4">
            <li>{es ? 'Mostrar dónde hay luz eléctrica de noche y cómo se extiende.' : 'Show where there is electric light at night, and how it spreads.'}</li>
            <li>{es ? 'Comparar niveles y crecimiento de 1992 a 2024 dentro de cada serie rearmonizada, con su incertidumbre.' : 'Compare levels and growth from 1992 to 2024 within each reharmonized series, with their uncertainty.'}</li>
            <li>{es ? 'Medir el brillo donde vive la gente, no solo donde hay luz.' : 'Measure brightness where people live, not only where light is.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow !text-[#f1dcae]">{es ? 'No pueden' : 'They cannot'}</div>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-4">
            <li>{es ? 'Sustituir al PIB, al ingreso o a la pobreza: son un indicador indirecto.' : 'Stand in for GDP, income or poverty: they are a proxy.'}</li>
            <li>{es ? 'Comparar niveles entre las dos series: miden en unidades distintas. Ni dar nivel a un municipio que la fuente ve oscuro.' : 'Compare levels between the two series: they use different units. Nor give a level to a municipality the source sees as dark.'}</li>
            <li>{es ? 'Separar la luz de casas, minas, quemas de gas o carreteras.' : 'Tell apart light from homes, mines, gas flares or roads.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow">{es ? 'Cómo lo sabemos' : 'How we know'}</div>
          <p class="mt-3 text-[14px] text-ink-2">{es
            ? 'La rearmonización se prueba contra rangos fijados de antemano: la costura por quinto de brillo, el salto de 2017, la calibración de sus intervalos y el cambio de los censos. Los paneles originales se contrastan además con la electricidad y los bienes de los hogares, el Atlas ODS y el PIB departamental.'
            : 'The reharmonization is tested against ranges fixed in advance: the seam by brightness fifth, the 2017 step, the calibration of its intervals and census change. The original panels are also checked against household electricity and assets, the SDG Atlas and department GDP.'}</p>
          <a class="mt-4 inline-block text-[14px] text-sand hover:underline" href={link('methods', lang)}>{es ? 'Métodos y pruebas' : 'Methods and tests'} →</a>
        </div>
      </section>
    </div>
  );
}
