// The Original panels hub: the two published panels that the reharmonization starts from, why their
// two eras do not match, how to read them, and where every view, document and download of them is.
import type { RHSummary } from '../lib/data';
import { PlotBox } from './charts';
import { seamByFifth } from './rhCharts';
import { link, linkQ } from '../lib/links';
import { ORIGINAL, SERIES } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { t } from '../i18n/ui';

type K = 'viirs_rh' | 'dmsp_rh';
type Props = { lang: Lang; rh: Record<K, RHSummary> };
type Bi = [string, string];

const PANELS: { k: 'viirs' | 'dmsp'; rk: K; slug: string; name: string; version: string; vars: number; source: string; grid: Bi; doi: string }[] = [
  { k: 'viirs', rk: 'viirs_rh', slug: 'viirs-like', name: 'VIIRS-like', version: '3.1.1', vars: 60, source: 'Cheng et al. (2026)', doi: '10.5194/essd-18-3449-2026',
    grid: ['radiance, nW/cm²/sr · 15″ grid (~464 m)', 'radiancia, nW/cm²/sr · grilla de 15″ (~464 m)'] },
  { k: 'dmsp', rk: 'dmsp_rh', slug: 'dmsp-like', name: 'DMSP-like', version: '1.0', vars: 65, source: 'Chiovelli et al. (2026)', doi: '10.1093/ej/ueaf134',
    grid: ['digital numbers (DN) · 30″ grid (~928 m)', 'números digitales (DN) · grilla de 30″ (~928 m)'] },
];

export default function OriginalView({ lang, rh }: Props) {
  const es = lang === 'es';
  const i = es ? 1 : 0;
  const L = (en: string, x: string) => (es ? x : en);
  const ui = t(lang);
  const card = 'card p-5 sm:p-6 min-w-0';
  const rules: Bi[] = [
    ['Compare levels only within one era. Between eras, read ranks, or use the reharmonized panels.', 'Compare niveles solo dentro de una era. Entre eras, lea puestos o use los paneles rearmonizados.'],
    ['Growth is computed within one era: a change window that crosses the seam (VIIRS-like 2011→2012, DMSP-like 2013→2014) is greyed out.', 'El crecimiento se calcula dentro de una era: una ventana de cambio que cruza la costura (VIIRS-like 2011→2012, DMSP-like 2013→2014) aparece en gris.'],
    ['The January 2017 input step (dotted line) raises dim units; a window that crosses it carries a warning.', 'El salto de insumos de enero de 2017 (línea punteada) eleva a las unidades tenues; una ventana que lo cruza lleva una advertencia.'],
    ['1992 and 2012 are partial years in the VIIRS-like panel (hollow markers). In the DMSP-like panel 2009 has no top-coding correction.', '1992 y 2012 son años parciales en el panel VIIRS-like (marcadores huecos). En el panel DMSP-like, 2009 no tiene corrección de saturación.'],
  ];
  const views: [string, Bi, Bi][] = [
    [linkQ('explore', lang, 'ed=orig'), ['Explorer', 'Explorador'], ['The map, timeline and trajectories, with every measure of the original panels.', 'El mapa, la línea de tiempo y las trayectorias, con todas las medidas de los paneles originales.']],
    [linkQ('rankings', lang, 'ed=orig'), ['Rankings', 'Clasificaciones'], ['Municipalities ranked by year; growth within one era.', 'Municipios clasificados por año; crecimiento dentro de una era.']],
    [linkQ('compare', lang, 'ed=orig'), ['Compare the two series', 'Comparar las dos series'], ['Rank agreement and growth in the common within-era windows.', 'Concordancia de puestos y crecimiento en las ventanas comunes dentro de una era.']],
    [linkQ('municipality', lang, 'ed=orig', '020101'), ['A municipality profile', 'Un perfil municipal'], ['Nuestra Señora de La Paz on the original panels; every profile has the same tab.', 'Nuestra Señora de La Paz en los paneles originales; cada perfil tiene la misma pestaña.']],
    [link('validation', lang), ['Validation', 'Validación'], ['Fitness for use, and the panels against the census, the SDG Atlas and department GDP.', 'Aptitud de uso, y los paneles frente al censo, el Atlas ODS y el PIB departamental.']],
    [link('anomalies', lang), ['Anomalies', 'Anomalías'], ['Space-time anomaly flags: statistical leads, not events.', 'Señales de anomalía espacio-temporales: pistas estadísticas, no eventos.']],
    [link('story', lang), ['From pixel to panel', 'Del píxel al panel'], ['How a satellite image becomes a municipal number, step by step.', 'Cómo una imagen satelital se vuelve una cifra municipal, paso a paso.']],
    [link('which', lang), ['Which measure should I use?', '¿Qué medida debo usar?'], ['Every measure, and which ones are reharmonized.', 'Cada medida, y cuáles están rearmonizadas.']],
  ];
  return (
    <div class="pt-10">
      <div class="eyebrow">{ui.nav.original}</div>
      <h1 class="mt-2 text-[36px] sm:text-[40px] font-semibold tracking-tight leading-tight max-w-[24ch]">{L('The original harmonization', 'La armonización original')}</h1>
      <p class="mt-4 text-[17px] text-ink-2 max-w-[75ch] leading-relaxed">{L(
        'These are the two audited municipal panels as published, built from each source series as its authors harmonized it. Each source makes its two eras agree at the global and pixel level, but summed over Bolivia\'s municipalities they do not match: dim municipalities jump at the change of sensor. The site now features the reharmonized panels, which link the two eras; the original panels remain here, complete, because they hold every measure, the validation and anomaly analyses were done on them, and the reharmonization starts from them.',
        'Estos son los dos paneles municipales auditados tal como se publicaron, construidos a partir de cada serie de origen tal como sus autores la armonizaron. Cada fuente hace coincidir sus dos eras a escala global y de píxel, pero sumadas por municipio de Bolivia no coinciden: los municipios tenues saltan en el cambio de sensor. El sitio presenta ahora los paneles rearmonizados, que enlazan las dos eras; los paneles originales siguen aquí, completos, porque contienen todas las medidas, los análisis de validación y anomalías se hicieron con ellos y la rearmonización parte de ellos.')}</p>
      <div class="mt-5 flex flex-wrap gap-2">
        <a class="btn btn-primary !py-1.5 text-[13px]" href={linkQ('explore', lang, 'ed=orig')}>{L('Open the original panels in the Explorer', 'Abrir los paneles originales en el Explorador')} →</a>
        <a class="btn !py-1.5 text-[13px]" href={link('methods', lang)}>{L('How the reharmonization works', 'Cómo funciona la rearmonización')}</a>
      </div>

      <section class="mt-12 grid gap-4 lg:grid-cols-2">
        {PANELS.map((p) => (
          <div class={card}>
            <h2 class="text-[19px] font-semibold flex items-center gap-2"><span class="w-3 h-3 rounded-full border-2" style={{ borderColor: SERIES[p.k] }} />{p.name} v{p.version}
              <span class="chip !py-0.5">{L('original', 'original')}</span></h2>
            <p class="mt-1 text-[13px] text-ink-3">{p.source} · <a class="hover:text-ink underline decoration-white/20" href={`https://doi.org/${p.doi}`}>doi:{p.doi}</a> · {p.grid[i]}</p>
            <dl class="mt-4 grid gap-2 text-[14px]">
              {(ui.era[p.k] as unknown as [string, string]).map((e, n) => (
                <div class="flex gap-3"><dt class="w-[92px] shrink-0 text-ink-3 num">{p.k === 'viirs' ? (n ? '2012–2024' : '1992–2011') : (n ? '2014–2024' : '1992–2013')}</dt><dd class="text-ink">{e}</dd></div>
              ))}
            </dl>
            <p class="mt-3 text-[13.5px] text-ink-2">{L(`343 municipalities × 33 years, ${p.vars} variables: light, lit area, residential and non-residential light, census and WorldPop benchmarks, diagnostics and flags.`,
              `343 municipios × 33 años, ${p.vars} variables: luz, área iluminada, luz residencial y no residencial, referencias censales y de WorldPop, diagnósticos y señales.`)}</p>
            <div class="mt-4 flex flex-wrap gap-2">
              <a class="btn !py-1.5 text-[13px]" href={link('data', lang, p.slug)}>{L('Download', 'Descargar')}</a>
              <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, `${p.slug}/data-guide`)}>{L('Data guide', 'Guía de datos')}</a>
              <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, `${p.slug}/methods`)}>{L('Methods', 'Métodos')}</a>
              <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, `${p.slug}/quality`)}>{L('Quality register', 'Registro de calidad')}</a>
              <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, `${p.k === 'dmsp' ? 'ds=dmsp-like&' : ''}ed=orig`)}>{L('Explore', 'Explorar')}</a>
            </div>
          </div>
        ))}
      </section>

      <section class="mt-16">
        <div class="eyebrow">{L('Why', 'Por qué')}</div>
        <h2 class="mt-1.5 text-[26px] font-semibold tracking-tight">{L('Why the two eras do not match', 'Por qué las dos eras no coinciden')}</h2>
        <p class="mt-3 text-[14.5px] text-ink-2 max-w-[78ch] leading-relaxed">{L(
          'Each source joins two instruments. In the VIIRS-like series a neural network reconstructs 1992–2011 from DMSP and VIIRS observes 2012–2024; in the DMSP-like series DMSP observes 1992–2013 and a model converts VIIRS to DMSP-like numbers from 2014. Both joins are trained on data from around the world and checked with global, continental and selected-country data, per pixel, per city or in large totals. Neither is checked within one country\'s municipalities over time. In Bolivia, summed over municipalities, the change across the join depends on how bright a municipality is: the dimmest gain far more than in any ordinary year, the brightest barely move, and the national total looks ordinary.',
          'Cada fuente une dos instrumentos. En la serie VIIRS-like una red neuronal reconstruye 1992–2011 a partir de DMSP y VIIRS observa 2012–2024; en la serie DMSP-like DMSP observa 1992–2013 y un modelo convierte VIIRS a números DMSP-like desde 2014. Ambas uniones se entrenan con datos de todo el mundo y se verifican con datos globales, continentales y de países seleccionados, por píxel, por ciudad o en grandes totales. Ninguna se verifica dentro de los municipios de un país a lo largo del tiempo. En Bolivia, sumado por municipio, el cambio en la unión depende de cuán brillante es el municipio: los más tenues ganan mucho más que en cualquier año ordinario, los más brillantes casi no se mueven, y el total nacional parece ordinario.')}</p>
        <p class="mt-2 text-[14px]"><a class="text-sand hover:underline" href={`${link('methods', lang)}#why`}>{L('What each source calibrates and checks, and what Bolivia shows', 'Qué calibra y verifica cada fuente, y qué muestra Bolivia')} →</a></p>
        <div class="mt-5 grid gap-4 md:grid-cols-2">
          {PANELS.map((p) => {
            const raw = rh[p.rk].seam_tests.sum.raw.filter((r) => r.change !== null);
            const top = raw[0];
            return (
              <div class="card p-4 min-w-0">
                <h3 class="text-[14px] font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[p.k] }} />{p.name}
                  <span class="text-ink-3 font-normal">· {rh[p.rk].window.join('→')} · {L('total light, log change', 'luz total, cambio log')}</span></h3>
                <PlotBox label={L(`The seam by brightness fifth, ${p.name}`, `La costura por quinto de brillo, ${p.name}`)} height={230} deps={[lang]}
                  build={(w) => seamByFifth({ s: rh[p.rk], m: 'sum', ds: p.rk, lang, width: w, height: 230 })} />
                {top && <p class="mt-1 text-[12.5px] text-ink-2">{L(`Original panel: Q${top.q} ${fmt(top.change, lang)} against an ordinary range of ${fmt(top.lo, lang)} … ${fmt(top.hi, lang)}.`,
                  `Panel original: Q${top.q} ${fmt(top.change, lang)} frente a un rango ordinario de ${fmt(top.lo, lang)} … ${fmt(top.hi, lang)}.`)}</p>}
              </div>
            );
          })}
        </div>
        <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
          <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ORIGINAL }} />{L('Original panel', 'Panel original')}</span>
          <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style={{ background: `linear-gradient(90deg,${SERIES.viirs} 50%,${SERIES.dmsp} 50%)` }} />{L('Reharmonized', 'Rearmonizado')}</span>
          <span class="inline-flex items-center gap-1.5"><span class="w-3 h-2.5 rounded-sm bg-white/10" />{L('Range of ordinary changes within an era', 'Rango de cambios ordinarios dentro de una era')}</span>
        </div>
      </section>

      <section class="mt-16 grid gap-4 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] items-start">
        <div class={card}>
          <h2 class="text-[19px] font-semibold">{L('How to read the original panels', 'Cómo leer los paneles originales')}</h2>
          <ol class="mt-3 grid gap-2 text-[14px] text-ink-2 list-decimal pl-5">{rules.map((r) => <li>{r[i]}</li>)}</ol>
          <p class="mt-4 text-[13px] text-ink-3">{L('Every view of the site marks the seam, the 2017 step and the partial years in the same way. The quality register lists each limitation with its evidence.',
            'Todas las vistas del sitio marcan la costura, el salto de 2017 y los años parciales del mismo modo. El registro de calidad enumera cada limitación con su evidencia.')}</p>
        </div>
        <div>
          <h2 class="text-[19px] font-semibold">{L('Open them', 'Abrirlos')}</h2>
          <div class="mt-3 grid gap-3 sm:grid-cols-2">
            {views.map(([h, title, p]) => (
              <a href={h} class="card p-4 hover:border-white/25 group">
                <h3 class="text-[15px] font-semibold">{title[i]} <span class="text-sand group-hover:translate-x-0.5 inline-block transition-transform">→</span></h3>
                <p class="mt-1 text-[13px] text-ink-2">{p[i]}</p>
              </a>
            ))}
          </div>
          <p class="mt-3 text-[13px] text-ink-3">{L('Validation and Anomalies were computed on the original panels. Shared files (boundaries, census, WorldPop, SDG Atlas, GDP) are on ', 'Validación y Anomalías se calcularon con los paneles originales. Los archivos comunes (límites, censo, WorldPop, Atlas ODS, PIB) están en ')}
            <a class="text-sand hover:underline" href={link('data', lang, 'shared')}>{L('their own page', 'su propia página')}</a>.</p>
        </div>
      </section>
    </div>
  );
}
