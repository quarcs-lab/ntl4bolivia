// Home: a hero that plays 33 years of Bolivia at night, then four doors for four audiences.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { CanvasMap, geoms } from './MapView';
import Search from './Search';
import { loadCore, loadGeo, loadMeta, type Core, type Meta } from '../lib/data';
import { seqScale } from '../lib/scales';
import { NIGHT, SERIES, DARK0 } from '../lib/palette';
import { SEAM, eraOf, isPartial } from '../lib/eras';
import { link, linkQ } from '../lib/links';
import type { Lang } from '../lib/format';
import { t } from '../i18n/ui';

function HeroMap({ lang }: { lang: Lang }) {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [topo, setTopo] = useState<any>(null);
  const [core, setCore] = useState<Core | null>(null);
  const [year, setYear] = useState(1993);
  const [playing, setPlaying] = useState(true);
  const yr = useRef(year); yr.current = year;
  useEffect(() => { Promise.all([loadMeta(), loadGeo(), loadCore('viirs')]).then(([m, g, c]) => { setMeta(m); setTopo(g); setCore(c); }); }, []);
  useEffect(() => {
    if (!core || !playing) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) { setYear(2024); setPlaying(false); return; }
    let to: any;
    const tick = () => {
      const n = yr.current >= 2024 ? 1993 : yr.current + 1;
      setYear(n);
      to = setTimeout(tick, n === SEAM.viirs[1] ? 1600 : n === 2024 ? 2600 : 520);
    };
    to = setTimeout(tick, 900);
    return () => clearTimeout(to);
  }, [core, playing]);
  const g = useMemo(() => (topo ? geoms(topo) : null), [topo]);
  const colors = useMemo(() => {
    if (!meta || !core) return {};
    const v = meta.datasets.viirs.vars.ntl_pw_mean;
    const sc = seqScale('log', v.eps!, v.p995, v.p005);
    const o: Record<string, string> = {};
    meta.units.forEach((u, i) => (o[u.i] = sc.colorOf(core.data.ntl_pw_mean[i][year - 1992])));
    return o;
  }, [meta, core, year]);
  const s = t(lang);
  const era = eraOf('viirs', year);
  return (
    <div class="relative h-[420px] sm:h-[520px] lg:h-[580px]">
      <div class="absolute inset-0 rounded-3xl overflow-hidden" aria-hidden={!g}>
        {g && topo ? <CanvasMap topo={topo} g={g} level="mun" colors={colors} interactive={false} /> : <div class="w-full h-full animate-pulse bg-surface-1/40" />}
      </div>
      <div class="absolute left-4 top-4 flex flex-col gap-2">
        <div class="text-[44px] sm:text-[56px] font-semibold num leading-none tracking-tight">{year}</div>
        <span class="chip bg-night/70 w-fit">{era === 1 ? s.era.viirs[0] : s.era.viirs[1]}{isPartial('viirs', year) ? ` · ${s.badge.partial}` : ''}</span>
        {year === SEAM.viirs[1] && <span class="chip w-fit !border-rose/60 !text-ink bg-rose/20">{s.seamBanner}</span>}
      </div>
      <button class="btn absolute right-4 top-4 !py-1.5 text-[13px] bg-night/70" onClick={() => setPlaying(!playing)}>{playing ? s.pause : s.play}</button>
      <div class="absolute right-4 bottom-4 left-4 sm:left-auto sm:w-[300px] card !bg-night/80 backdrop-blur px-3 py-2.5">
        <div class="text-[12px] text-ink font-semibold">{lang === 'es' ? 'Brillo donde vive la gente' : 'Brightness where people live'} <span class="text-ink-3 font-normal">· VIIRS-like</span></div>
        <div class="mt-1.5 flex h-[8px] rounded-sm overflow-hidden">{NIGHT.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
        <div class="flex justify-between text-[10px] text-ink-3 mt-0.5"><span>{lang === 'es' ? 'tenue' : 'dim'}</span><span>{lang === 'es' ? 'brillante' : 'bright'}</span></div>
        <div class="flex items-center gap-1 text-[10.5px] text-ink-2 mt-1"><span class="w-2.5 h-2.5 rounded-[2px]" style={{ background: DARK0 }} />{s.legend.dark}</div>
      </div>
    </div>
  );
}

export default function HomeView({ lang }: { lang: Lang }) {
  const es = lang === 'es';
  const doors = [
    { k: es ? 'Investigación' : 'Research', h: es ? 'Paneles listos para analizar' : 'Analysis-ready panels',
      p: es ? 'CSV y Stata, diccionario, libro de códigos, código de Earth Engine y de replicación.' : 'CSV and Stata, dictionary, codebook, Earth Engine and replication code.',
      href: link('data', lang, 'viirs-like'), cta: es ? 'Descargar los datos' : 'Download the data' },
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
    { ds: 'viirs' as const, name: 'VIIRS-like', v: 'v3.1.1', src: 'Cheng et al. (2026)', unit: es ? 'radiancia, nW/cm²/sr' : 'radiance, nW/cm²/sr', grid: '~464 m', vars: 60,
      seam: '2011 → 2012', best: es ? 'Niveles y crecimiento recientes con la resolución de VIIRS; 1992–2011 reconstruido desde DMSP.' : 'Recent levels and growth at VIIRS resolution; 1992–2011 reconstructed from DMSP.' },
    { ds: 'dmsp' as const, name: 'DMSP-like', v: 'v1.0', src: 'Chiovelli et al. (2026)', unit: es ? 'números digitales (DN)' : 'digital numbers (DN)', grid: '~928 m', vars: 65,
      seam: '2013 → 2014', best: es ? 'Crecimiento de largo plazo en la escala DMSP; 2014–2024 convertido desde VIIRS.' : 'Long-run growth on the DMSP scale; 2014–2024 converted from VIIRS.' },
  ];
  return (
    <div>
      <section class="pt-10 lg:pt-14 grid gap-8 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] items-center">
        <div>
          <div class="eyebrow">{es ? 'Bolivia de noche · 1992–2024' : 'Bolivia at night · 1992–2024'}</div>
          <h1 class="mt-3 text-[38px] sm:text-[50px] font-semibold tracking-tight leading-[1.05]">
            {es ? <>Dónde se enciende Bolivia, <span class="text-sand">municipio por municipio</span></> : <>Where Bolivia lights up, <span class="text-sand">municipality by municipality</span></>}
          </h1>
          <p class="mt-5 text-[17px] text-ink-2 max-w-[54ch] leading-relaxed">{es
            ? 'Dos paneles auditados de luces nocturnas satelitales para 343 municipios y territorios indígenas, 33 años, ponderados por dónde vive la gente.'
            : 'Two audited panels of satellite nighttime lights for 343 municipalities and indigenous territories, 33 years, weighted by where people live.'}</p>
          <div class="mt-6 max-w-[440px]"><Search lang={lang} placeholder={es ? 'Busque su municipio: “Sucre”, “Riberalta”, “020101”…' : 'Find your municipality: “Sucre”, “Riberalta”, “020101”…'} /></div>
          <div class="mt-5 flex flex-wrap gap-3">
            <a class="btn btn-primary" href={link('explore', lang)}>{es ? 'Explorar el mapa' : 'Explore the map'} →</a>
            <a class="btn" href={link('story', lang)}>{es ? 'Cómo se construye' : 'How it is built'}</a>
          </div>
          <dl class="mt-9 grid grid-cols-3 gap-4 max-w-[460px]">
            {[[343, es ? 'municipios y TIOC' : 'municipalities & TIOCs'], [33, es ? 'años, 1992–2024' : 'years, 1992–2024'], [2, es ? 'series auditadas' : 'audited series']].map(([n, l]) => (
              <div><dt class="text-[30px] font-semibold num leading-none">{n}</dt><dd class="text-[12.5px] text-ink-3 mt-1.5">{l}</dd></div>
            ))}
          </dl>
        </div>
        <HeroMap lang={lang} />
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
          ? 'Ambas cubren 1992–2024 con las mismas 343 unidades y la misma ponderación por población. Difieren en el sensor de base y en la escala: compare su crecimiento y su orden, nunca sus niveles.'
          : 'Both cover 1992–2024 with the same 343 units and the same population weighting. They differ in their base sensor and scale: compare their growth and ranks, never their levels.'}</p>
        <div class="mt-5 grid gap-4 md:grid-cols-2">
          {series.map((x) => (
            <div class="card p-6">
              <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[x.ds] }} /><h3 class="text-[20px] font-semibold">{x.name}</h3><span class="chip">{x.v}</span></div>
              <p class="mt-1 text-[13px] text-ink-3">{es ? 'Fuente' : 'Source'}: {x.src}</p>
              <dl class="mt-4 grid grid-cols-2 gap-y-2 text-[13.5px]">
                <dt class="text-ink-3">{es ? 'Unidad' : 'Unit'}</dt><dd>{x.unit}</dd>
                <dt class="text-ink-3">{es ? 'Píxel' : 'Pixel'}</dt><dd>{x.grid}</dd>
                <dt class="text-ink-3">{es ? 'Variables' : 'Variables'}</dt><dd class="num">{x.vars}</dd>
                <dt class="text-ink-3">{es ? 'Cambio de fuente' : 'Source change'}</dt><dd class="num">{x.seam}</dd>
              </dl>
              <p class="mt-4 text-[14px] text-ink-2">{x.best}</p>
              <div class="mt-5 flex flex-wrap gap-2">
                <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, x.ds === 'dmsp' ? 'ds=dmsp-like' : '')}>{es ? 'Explorar' : 'Explore'}</a>
                <a class="btn !py-1.5 text-[13px]" href={link('data', lang, x.ds === 'viirs' ? 'viirs-like' : 'dmsp-like')}>{es ? 'Descargar' : 'Download'}</a>
                <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, `${x.ds === 'viirs' ? 'viirs-like' : 'dmsp-like'}/methods`)}>{es ? 'Métodos' : 'Methods'}</a>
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
            <li>{es ? 'Comparar el crecimiento entre municipios dentro de una misma era.' : 'Compare growth across municipalities within one era.'}</li>
            <li>{es ? 'Medir el brillo donde vive la gente, no solo donde hay luz.' : 'Measure brightness where people live, not only where light is.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow !text-[#f1dcae]">{es ? 'No pueden' : 'They cannot'}</div>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-4">
            <li>{es ? 'Sustituir al PIB, al ingreso o a la pobreza: son un indicador indirecto.' : 'Stand in for GDP, income or poverty: they are a proxy.'}</li>
            <li>{es ? 'Comparar niveles entre eras: el sensor cambia.' : 'Compare levels across eras: the sensor changes.'}</li>
            <li>{es ? 'Separar la luz de casas, minas, quemas de gas o carreteras.' : 'Tell apart light from homes, mines, gas flares or roads.'}</li>
          </ul>
        </div>
        <div class="card p-5">
          <div class="eyebrow">{es ? 'Cómo lo sabemos' : 'How we know'}</div>
          <p class="mt-3 text-[14px] text-ink-2">{es
            ? 'Cada serie se contrasta con la electricidad y los bienes de los hogares en los censos, con el Atlas ODS de SDSN Bolivia y con el PIB departamental. Cada cifra publicada está registrada y verificada.'
            : 'Each series is checked against census household electricity and assets, the SDSN Bolivia SDG Atlas and department GDP. Every published number is registered and verified.'}</p>
          <a class="mt-4 inline-block text-[14px] text-sand hover:underline" href={link('docs', lang, 'viirs-like/quality')}>{es ? 'Calidad y limitaciones' : 'Quality and limitations'} →</a>
        </div>
      </section>
    </div>
  );
}
