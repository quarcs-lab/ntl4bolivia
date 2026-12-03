// "From satellite pixel to municipal panel": a scrollytelling explainer, La Paz 2013.
// The pixels and dots are a schematic of the method; every number is La Paz's real value, read
// from the panels by build_data.py (story.json).
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
import { PlotBox, trajectory } from './charts';
import { loadCore, loadGeo, loadMeta, type Core, type Meta } from '../lib/data';
import { seqScale } from '../lib/scales';
import { ACCENT, NIGHT, DARK0, SERIES, INK } from '../lib/palette';
import { fmt, int, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { t } from '../i18n/ui';

export type StoryNumbers = { year: number; unit: string; name: string;
  viirs: { area_km2: number; n_px_valid: number; n_px_lit: number; lit_share: number; ntl_sum: number; ntl_mean_lit: number; pop_2024: number; ntl_pw_mean: number; ratio: number; threshold: number };
  dmsp: { ntl_mean_lit: number; ntl_pw_mean: number; gt63_share: number; lit_share: number };
  contrasts: { id: string; name: string; pw: number; lit: number; ratio: number }[];
  median_ratio: number; share_ratio_gt1: number; weight_swap: { constrained: number; unconstrained: number; source: string } };

function rng(seed: number) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }

/** A schematic 14×14 grid of light pixels over a city in a valley, and a jagged unit boundary. */
function useGrid() {
  return useMemo(() => {
    const N = 14, r = rng(7), cells: { i: number; j: number; v: number; inside: boolean }[] = [];
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const d1 = Math.hypot(i - 5.2, j - 6.3), d2 = Math.hypot(i - 3, j - 2.8);
      const v = 70 * Math.exp(-d1 * d1 / 5.5) + 26 * Math.exp(-d2 * d2 / 3.2) + 0.5 * r() * Math.exp(-d1 / 6) + (r() < 0.06 ? 0.8 : 0);
      const inside = j > 1 + Math.sin(i * 0.9) * 0.8 && j < 12 - Math.cos(i * 0.7) && i > 0 && i < 13 - (j > 9 ? 2 : 0);
      cells.push({ i, j, v: Math.round(v * 100) / 100, inside });
    }
    const dots: { x: number; y: number; cell: number }[] = [];
    cells.forEach((c, k) => {
      if (!c.inside) return;
      const n = Math.round((c.v > 8 ? 9 : c.v > 0.4 ? 4 : r() < 0.25 ? 1 : 0) * (0.6 + r() * 0.8));
      for (let q = 0; q < n; q++) dots.push({ x: c.j + 0.12 + r() * 0.76, y: c.i + 0.12 + r() * 0.76, cell: k });
    });
    return { N, cells, dots };
  }, []);
}

const stretch = (v: number) => { // fixed log stretch, the same idea as the imagery: 0.25 → 100 nW
  if (v <= 0.25) return '#0d1f23';
  const u = Math.min(1, Math.log(v / 0.25) / Math.log(400));
  return NIGHT[Math.min(NIGHT.length - 1, Math.floor(u * NIGHT.length))];
};

function Visual({ step, lang, n, meta, topo, core }: { step: number; lang: Lang; n: StoryNumbers; meta: Meta | null; topo: any; core: Core | null }) {
  const es = lang === 'es', s = t(lang);
  const { N, cells, dots } = useGrid();
  const W = 500, cs = W / N;
  const map = useMemo(() => {
    if (!topo || !meta || !core) return null;
    const muns = feature(topo, topo.objects.mun) as any, nation = feature(topo, topo.objects.nation) as any;
    const proj = geoMercator().fitExtent([[20, 20], [W - 20, W - 20]], nation);
    const path = geoPath(proj).digits(1);
    const v = meta.datasets.viirs.vars.ntl_pw_mean, sc = seqScale('log', v.eps!, v.p995, v.p005);
    const idx = Object.fromEntries(meta.units.map((u, i) => [u.i, i]));
    const lp = muns.features.find((f: any) => f.properties.ine_mun_id === n.unit);
    const [[x0, y0], [x1, y1]] = path.bounds(lp);
    const k = Math.min(W / (x1 - x0), W / (y1 - y0)) * 0.32, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    return { paths: muns.features.map((f: any) => ({ id: f.properties.ine_mun_id, d: path(f), c: sc.colorOf(core.data.ntl_pw_mean[idx[f.properties.ine_mun_id]][n.year - 1992]) })),
      zoom: `translate(${W / 2} ${W / 2}) scale(${k}) translate(${-cx} ${-cy})`, k };
  }, [topo, meta, core]);

  const showMap = step <= 1, showGrid = step >= 2 && step <= 8, gridOn = step >= 2 && step <= 8;
  const thr = step >= 3;
  const zoomPx = step === 4;
  const people = step >= 7, colored = step >= 8;
  const borderCell = cells.find((c) => c.i === 9 && c.j === 10) ?? cells[0];
  const big = (val: string, label: string, sub?: string) => (
    <div class="absolute left-4 top-4 card !bg-night/85 backdrop-blur px-4 py-3">
      <div class="text-[12px] text-ink-3">{label}</div>
      <div class="text-[34px] font-semibold num leading-tight">{val}</div>
      {sub && <div class="text-[12px] text-ink-2">{sub}</div>}
    </div>
  );
  return (
    <div class="relative w-full h-full card overflow-hidden !bg-night">
      <svg viewBox={`0 0 ${W} ${W}`} class="absolute inset-0 w-full h-full" role="img" aria-label={es ? 'Ilustración del método' : 'Illustration of the method'}>
        <g style={{ opacity: showMap ? 1 : 0, transition: 'opacity .6s' }}>
          <g style={{ transition: 'transform 1.2s cubic-bezier(.3,.7,.2,1)', transform: step === 1 && map ? map.zoom.replace(/translate\(([-\d.]+) ([-\d.]+)\)/g, 'translate($1px,$2px)') : 'none' }}>
            {map?.paths.map((p) => <path d={p.d} fill={p.c} stroke={p.id === n.unit ? ACCENT : '#071417'} stroke-width={p.id === n.unit ? (step === 1 ? 0.4 : 1.6) : step === 1 ? 0.08 : 0.4} vector-effect="non-scaling-stroke" />)}
          </g>
        </g>
        <g style={{ opacity: gridOn ? 1 : 0, transition: 'opacity .6s' }}>
          <g style={{ transition: 'transform 1s cubic-bezier(.3,.7,.2,1)', transformOrigin: `${(borderCell.j + 0.5) * cs}px ${(borderCell.i + 0.5) * cs}px`, transform: zoomPx ? 'scale(4.2)' : 'scale(1)' }}>
            {cells.map((c) => {
              const lit = c.v > n.viirs.threshold;
              const fill = colored ? '#08171a' : thr ? (lit ? stretch(c.v) : '#0d1f23') : stretch(c.v);
              return <rect x={c.j * cs + 0.5} y={c.i * cs + 0.5} width={cs - 1} height={cs - 1} rx="2" fill={fill} opacity={thr && !lit && !colored ? 0.55 : 1} style={{ transition: 'fill .6s, opacity .6s' }} />;
            })}
            {cells.filter((c) => !c.inside).map((c) => <rect x={c.j * cs} y={c.i * cs} width={cs} height={cs} fill="#071417" opacity={0.55} />)}
            {zoomPx && Array.from({ length: 25 }, (_, q) => {
              const a = q % 5, b = Math.floor(q / 5), inside = a + b < 6;
              return <rect x={borderCell.j * cs + (a * cs) / 5 + 0.1} y={borderCell.i * cs + (b * cs) / 5 + 0.1} width={cs / 5 - 0.2} height={cs / 5 - 0.2} fill={inside ? 'rgba(220,74,99,.55)' : 'rgba(255,255,255,.05)'} stroke="rgba(242,247,246,.5)" stroke-width="0.12" />;
            })}
            {people && dots.map((d) => <circle cx={d.x * cs} cy={d.y * cs} r={colored ? 3.4 : 2.2} fill={colored ? stretch(cells[d.cell].v) : '#f2f7f6'} stroke="#071417" stroke-width="0.6" style={{ transition: 'all .6s' }} />)}
            <path d={`M ${cs * 1.4} ${cs * 0.6} L ${cs * 12.5} ${cs * 0.8} L ${cs * 12.2} ${cs * 9.6} L ${cs * 11.2} ${cs * 11.4} L ${cs * 9.8} ${cs * 13.3} L ${cs * 2.1} ${cs * 13.1} L ${cs * 1.2} ${cs * 7} Z`}
              fill="none" stroke={ACCENT} stroke-width={zoomPx ? 0.6 : 2} stroke-dasharray={zoomPx ? '1.5 1' : '6 4'} />
          </g>
        </g>
      </svg>

      {step === 0 && big(`${n.year}`, es ? 'Bolivia, brillo donde vive la gente' : 'Bolivia, brightness where people live', es ? '343 unidades · serie VIIRS-like' : '343 units · VIIRS-like series')}
      {step === 1 && big(n.name, es ? 'Departamento de La Paz' : 'La Paz department', `${int(n.viirs.area_km2, lang)} km²`)}
      {step === 2 && big(int(n.viirs.n_px_valid, lang), es ? 'píxeles de ~464 m en la unidad' : '~464 m pixels in the unit', es ? 'cada uno con su radiancia anual' : 'each with its annual radiance')}
      {step === 3 && big(`${fmt(n.viirs.lit_share * 100, lang)}%`, es ? `del territorio supera ${n.viirs.threshold} nW` : `of the land is above ${n.viirs.threshold} nW`, `${int(n.viirs.n_px_lit, lang)} ${es ? 'píxeles iluminados' : 'lit pixels'}`)}
      {step === 4 && big('25 × 93 m', es ? 'celdas por píxel de luz' : 'cells per light pixel', es ? 'la luz va al lado donde están sus celdas' : 'light goes where its cells lie')}
      {step === 5 && big(fmt(n.viirs.ntl_sum, lang), es ? 'luz total' : 'total light', 'nW/cm²/sr × ' + (es ? 'píxeles' : 'pixels'))}
      {step === 6 && big(`${n.viirs.ntl_mean_lit.toFixed(2)} nW`, es ? 'brillo medio de las zonas iluminadas' : 'mean brightness of lit areas')}
      {step === 7 && big(int(n.viirs.pop_2024, lang), es ? 'personas (WorldPop 2024)' : 'people (WorldPop 2024)', es ? 'en celdas de 93 m sobre edificios' : 'in 93 m cells on buildings')}
      {step === 8 && big(`${n.viirs.ntl_pw_mean.toFixed(2)} nW`, es ? 'brillo donde vive la gente' : 'brightness where people live', `= ${fmt(n.viirs.ratio, lang)} × ${es ? 'el brillo de las zonas iluminadas' : 'the lit-area brightness'}`)}

      {step === 9 && (
        <div class="absolute inset-0 p-6 flex flex-col justify-center gap-4">
          <div class="text-[13px] text-ink-3">{es ? 'Brillo donde vive la gente ÷ brillo de zonas iluminadas, 2013' : 'Brightness where people live ÷ lit-area brightness, 2013'}</div>
          {n.contrasts.map((c) => (
            <div>
              <div class="flex justify-between text-[14px]"><span>{c.name}</span><span class="num font-semibold">{fmt(c.ratio, lang)}×</span></div>
              <div class="relative h-3 mt-1 rounded bg-surface-2"><div class="absolute inset-y-0 left-0 rounded" style={{ width: `${Math.min(100, (c.ratio / 3) * 100)}%`, background: c.id === n.unit ? ACCENT : SERIES.viirs }} />
                <div class="absolute inset-y-[-4px] border-l border-ink/70" style={{ left: `${100 / 3}%` }} /></div>
            </div>
          ))}
          <div class="text-[12px] text-ink-3">{es ? 'La línea marca 1×: a la derecha, la gente vive donde más brilla.' : 'The line marks 1×: to its right, people live where it is brightest.'}</div>
        </div>
      )}
      {step === 10 && (
        <div class="absolute inset-0 p-6 flex flex-col justify-center gap-5">
          <div class="text-[13px] text-ink-3">{n.name}, {n.year} · {es ? 'brillo donde vive la gente' : 'brightness where people live'}</div>
          {[[es ? 'Población sobre edificios (R2025A)' : 'People on buildings (R2025A)', n.weight_swap.constrained, ACCENT], [es ? 'Población repartida en el terreno (GP)' : 'People spread over land (GP)', n.weight_swap.unconstrained, INK[3]]].map(([l, v, c]) => (
            <div><div class="flex justify-between text-[14px]"><span>{l}</span><span class="num font-semibold">{fmt(v as number, lang)} nW</span></div>
              <div class="h-4 mt-1 rounded" style={{ width: `${((v as number) / 45) * 100}%`, background: c as string }} /></div>
          ))}
          <div class="text-[22px] font-semibold num">{fmt((n.weight_swap.unconstrained / n.weight_swap.constrained - 1) * 100, lang)}%</div>
          <div class="text-[12px] text-ink-3">{es ? 'Medido en el pipeline' : 'Measured in the pipeline'} ({n.weight_swap.source}).</div>
        </div>
      )}
      {step === 11 && core && meta && (
        <div class="absolute inset-0 p-4 flex flex-col justify-center">
          <div class="text-[13px] text-ink-3 mb-2">{n.name} · {es ? 'brillo donde vive la gente, 1992–2024' : 'brightness where people live, 1992–2024'}</div>
          <PlotBox label="La Paz" height={300} deps={[lang]} build={(w) => trajectory({ ds: 'viirs', lang, years: meta.years,
            series: [{ id: 'lp', label: n.name, color: ACCENT, values: core.data.ntl_pw_mean[meta.units.findIndex((u) => u.i === n.unit)], width: 2.4, dots: true }],
            log: false, width: w, height: 300, unit: 'nW', eraLabels: s.era.viirs as any, stepLabel: s.step2017 })} />
          <div class="text-[12px] text-ink-3 mt-2">{es ? 'La línea se corta en 2011→2012: cambia el sensor. Círculos vacíos: años parciales.' : 'The line breaks at 2011→2012: the sensor changes. Hollow circles: partial years.'}</div>
        </div>
      )}
      {step === 12 && (
        <div class="absolute inset-0 p-6 flex flex-col justify-center gap-4">
          <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES.dmsp }} /><span class="text-[15px] font-semibold">DMSP-like · {n.year}</span><span class="chip">~928 m</span></div>
          <svg viewBox="0 0 280 140" class="w-full max-w-[420px]">
            {Array.from({ length: 49 }, (_, q) => { const a = q % 7, b = Math.floor(q / 7), v = 90 * Math.exp(-((a - 3) ** 2 + (b - 3) ** 2) / 3);
              return <g><rect x={a * 20 + 1} y={b * 20 + 1} width="18" height="18" rx="2" fill={v > 63 ? '#faf6af' : v > 9 ? '#eca004' : v > 1 ? '#a02c78' : '#0d1f23'} />
                {v > 63 && <path d={`M${a * 20 + 3} ${b * 20 + 17} l12 -12`} stroke="#071417" stroke-width="1.5" />}</g>; })}
            <text x="150" y="30" fill={INK[2]} font-size="10">{es ? 'píxel saturado (> 63 DN):' : 'saturated pixel (> 63 DN):'}</text>
            <text x="150" y="44" fill={INK[2]} font-size="10">{es ? 'valor modelado' : 'value modelled'}</text>
          </svg>
          <dl class="grid grid-cols-3 gap-3">
            <div><dt class="text-[12px] text-ink-3">{es ? 'Brillo de zonas iluminadas' : 'Lit-area brightness'}</dt><dd class="text-[22px] font-semibold num">{fmt(n.dmsp.ntl_mean_lit, lang)} DN</dd></div>
            <div><dt class="text-[12px] text-ink-3">{es ? 'Donde vive la gente' : 'Where people live'}</dt><dd class="text-[22px] font-semibold num">{n.dmsp.ntl_pw_mean.toFixed(2)} DN</dd></div>
            <div><dt class="text-[12px] text-ink-3">{es ? 'Luz modelada sobre 63 DN' : 'Light modelled above DN 63'}</dt><dd class="text-[22px] font-semibold num">{fmt(n.dmsp.gt63_share * 100, lang)}%</dd></div>
          </dl>
        </div>
      )}
      {step === 13 && (
        <div class="absolute inset-0 p-6 flex flex-col justify-center gap-3">
          {[[link('municipality', lang, n.unit), es ? `Ficha de ${n.name}` : `${n.name} profile`], [link('explore', lang), es ? 'Explorar los 343 municipios' : 'Explore all 343 municipalities'],
            [link('docs', lang, 'viirs-like/exercises'), es ? 'Ejercicios (en inglés)' : 'Exercises (lab sheet)'], [link('docs', lang, 'viirs-like/methods'), es ? 'Métodos completos (en inglés)' : 'Full methods']].map(([h, l]) => (
            <a href={h} class="card p-4 hover:border-white/25 flex justify-between items-center"><span class="text-[15px]">{l}</span><span class="text-sand">→</span></a>
          ))}
        </div>
      )}
      {step >= 2 && step <= 8 && <div class="absolute right-3 bottom-3 chip bg-night/80">{es ? 'Esquema · cifras reales de La Paz 2013' : 'Schematic · real La Paz 2013 numbers'}</div>}
      {step <= 1 && <div class="absolute right-3 bottom-3 flex h-2 w-40 rounded-sm overflow-hidden">{NIGHT.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>}
      {step <= 1 && <div class="absolute right-3 bottom-6 text-[10px] text-ink-3 flex items-center gap-1"><span class="w-2 h-2 inline-block" style={{ background: DARK0 }} />0</div>}
    </div>
  );
}

export default function StoryView({ lang, n }: { lang: Lang; n: StoryNumbers }) {
  const es = lang === 'es';
  const [step, setStep] = useState(0);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [topo, setTopo] = useState<any>(null);
  const [core, setCore] = useState<Core | null>(null);
  const refs = useRef<(HTMLElement | null)[]>([]);
  useEffect(() => { Promise.all([loadMeta(), loadGeo(), loadCore('viirs')]).then(([m, g, c]) => { setMeta(m); setTopo(g); setCore(c); }); }, []);
  useEffect(() => {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) setStep(+(e.target as HTMLElement).dataset.step!); }), { rootMargin: '-45% 0px -45% 0px' });
    refs.current.forEach((r) => r && io.observe(r));
    return () => io.disconnect();
  }, []);
  const V = n.viirs, f = (v: number) => fmt(v, lang);
  const steps: [string, string][] = es ? [
    ['Bolivia de noche', `Este es Bolivia en ${n.year}, coloreado por el brillo donde vive la gente en cada una de sus 343 unidades. ¿Cómo se pasa de una imagen satelital a un número por municipio? Sigamos a uno.`],
    ['Una unidad', `${n.name} ocupa ${int(V.area_km2, lang)} km² del departamento de La Paz: la ciudad en su valle, y mucho territorio rural y montañoso alrededor.`],
    ['Píxeles de luz', `El satélite no ve calles: ve píxeles de unos 464 m. La unidad contiene ${int(V.n_px_valid, lang)} de ellos, cada uno con su radiancia media del año.`],
    ['¿Qué está iluminado?', `Un píxel cuenta como iluminado si supera ${V.threshold} nW/cm²/sr. En ${n.year}, solo el ${f(V.lit_share * 100)}% del territorio lo estaba: la ciudad es pequeña frente al municipio.`],
    ['Los bordes', 'Un píxel en el borde se divide en 25 celdas de 93 m. Cada celda sigue a la unidad en la que cae, así que la luz va al lado donde están sus celdas.'],
    ['Sumar la luz', `Sumando todos los píxeles se obtiene la luz total: ${f(V.ntl_sum)}. Esta medida se suma entre municipios para obtener departamentos y el país.`],
    ['El brillo de lo iluminado', `Promediando solo los píxeles iluminados: ${V.ntl_mean_lit.toFixed(2)} nW. Describe la luz, pero no dice dónde está la gente.`],
    ['Dónde vive la gente', `WorldPop ubica a ${int(V.pop_2024, lang)} personas en celdas de 93 m sobre los edificios detectados en 2024.`],
    ['El brillo que ve un residente', `Cada persona toma el brillo de su píxel. El promedio es ${V.ntl_pw_mean.toFixed(2)} nW: ${f(V.ratio)} veces el brillo de las zonas iluminadas, porque la gente vive donde más brilla.`],
    ['No en todas partes', `La razón varía. En la unidad mediana es ${f(n.median_ratio)}: en la mayoría de los municipios la gente vive en zonas más oscuras que el píxel iluminado promedio.`],
    ['El peso importa', `Si la población se reparte sobre el terreno en lugar de sobre los edificios, el brillo donde vive la gente de La Paz cae a la mitad. Por eso el método del peso está documentado.`],
    ['De un año a 33', 'Repitiendo esto cada año se obtiene el panel 1992–2024. La línea se corta donde cambia la fuente: los años 1992–2011 se reconstruyen desde DMSP.'],
    ['La serie gemela', `La serie DMSP-like hace lo mismo con píxeles de ~928 m y números digitales. En La Paz ${n.year}, el ${f(n.dmsp.gt63_share * 100)}% de la luz viene de píxeles saturados cuyo valor se modela.`],
    ['Siga explorando', 'Vea la ficha completa, compare municipios en el mapa o pruebe los ejercicios.'],
  ] : [
    ['Bolivia at night', `This is Bolivia in ${n.year}, coloured by the brightness where people live in each of its 343 units. How does a satellite image become one number per municipality? Let’s follow one.`],
    ['One unit', `${n.name} covers ${int(V.area_km2, lang)} km² of La Paz department: the city in its valley, and a lot of rural, mountainous land around it.`],
    ['Pixels of light', `The satellite does not see streets: it sees pixels of about 464 m. The unit holds ${int(V.n_px_valid, lang)} of them, each with its mean radiance for the year.`],
    ['What counts as lit?', `A pixel counts as lit above ${V.threshold} nW/cm²/sr. In ${n.year} only ${f(V.lit_share * 100)}% of the land was lit: the city is small next to the municipality.`],
    ['The edges', 'A pixel on the border splits into 25 cells of 93 m. Each cell follows the unit it falls in, so the light goes to the side where its cells lie.'],
    ['Adding up the light', `Summing every pixel gives the total light: ${f(V.ntl_sum)}. Totals add up across municipalities to departments and the country.`],
    ['The brightness of lit land', `Averaging only the lit pixels gives ${V.ntl_mean_lit.toFixed(2)} nW. It describes the light, but not where people are.`],
    ['Where people live', `WorldPop places ${int(V.pop_2024, lang)} people in 93 m cells on the buildings detected in 2024.`],
    ['What a resident sees', `Each person takes the brightness of their pixel. The average is ${V.ntl_pw_mean.toFixed(2)} nW: ${f(V.ratio)} times the lit-area brightness, because people live where it is brightest.`],
    ['Not everywhere', `The ratio varies. In the median unit it is ${f(n.median_ratio)}: in most municipalities people live in darker places than the average lit pixel.`],
    ['The weight matters', 'Spread the same people over land instead of over buildings, and La Paz’s brightness where people live halves. That is why the weight’s method is documented.'],
    ['From one year to 33', 'Repeat this every year and you get the 1992–2024 panel. The line breaks where the source changes: 1992–2011 is reconstructed from DMSP.'],
    ['The twin series', `The DMSP-like series does the same with ~928 m pixels and digital numbers. In La Paz ${n.year}, ${f(n.dmsp.gt63_share * 100)}% of the light comes from saturated pixels whose value is modelled.`],
    ['Keep exploring', 'Open the full profile, compare municipalities on the map, or try the exercises.'],
  ];
  return (
    <div>
      <header class="pt-12 pb-6 max-w-[760px]">
        <div class="eyebrow">{es ? 'Aprender · 6 minutos' : 'Learn · 6 minutes'}</div>
        <h1 class="mt-3 text-[38px] sm:text-[48px] font-semibold tracking-tight leading-[1.08]">{es ? 'Del píxel satelital al panel municipal' : 'From satellite pixel to municipal panel'}</h1>
        <p class="mt-4 text-[17px] text-ink-2">{es ? `Cómo se construye una cifra: ${n.name}, ${n.year}. Desplácese hacia abajo.` : `How one number is built: ${n.name}, ${n.year}. Scroll down.`}</p>
        <p class="mt-3 text-[14px] text-ink-3">{es ? 'Así se construye el panel VIIRS-like original. El panel rearmonizado parte de él: corrige la era VIIRS y enlaza los años anteriores a 2012 con un factor por municipio.' : 'This is how the original VIIRS-like panel is built. The reharmonized panel starts from it: it corrects the VIIRS era and links the years before 2012 by one factor per municipality.'}{' '}
          <a class="text-sand hover:underline" href={link('methods', lang)}>{es ? 'Métodos' : 'Methods'}</a></p>
      </header>
      <div class="grid gap-6 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
        <div class="order-2 lg:order-1">
          {steps.map(([h, p], k) => (
            <section ref={(el) => { refs.current[k] = el; }} data-step={k} class="min-h-[70vh] flex items-center">
              <div class={`card p-6 transition-opacity ${step === k ? 'opacity-100 !border-white/20' : 'opacity-40'}`}>
                <div class="eyebrow num">{String(k + 1).padStart(2, '0')} / {steps.length}</div>
                <h2 class="mt-2 text-[21px] font-semibold">{h}</h2>
                <p class="mt-2 text-[15.5px] text-ink-2 leading-relaxed">{p}</p>
              </div>
            </section>
          ))}
          <div class="h-[30vh]" />
        </div>
        <div class="order-1 lg:order-2 sticky top-[70px] z-10 h-[46vh] lg:h-[calc(100vh-100px)] lg:max-h-[680px]">
          <Visual step={step} lang={lang} n={n} meta={meta} topo={topo} core={core} />
        </div>
      </div>
    </div>
  );
}
