// Smaller pages: which measure to use, citation, the learn and docs hubs, and the analysis pages
// that are designed (site/DESIGN.md) but not yet built in this mockup.
import { useState } from 'preact/hooks';
import type { Measure } from '../lib/data';
import { link, linkQ } from '../lib/links';
import { apa, bibtex, CITE } from '../lib/cite';
import { SERIES } from '../lib/palette';
import type { Lang } from '../lib/format';

const USE: Record<string, { en: string; es: string }> = {
  ntl_pw_mean: { en: 'Living conditions: how lit the places where people live are. The default.', es: 'Condiciones de vida: qué tan iluminados están los lugares donde vive la gente. La medida por defecto.' },
  ntl_sum: { en: 'Size of activity: totals that add up to departments and the country.', es: 'Tamaño de la actividad: totales que se suman a departamentos y al país.' },
  ntl_pc_census: { en: 'Light per resident, to compare places of different size.', es: 'Luz por residente, para comparar lugares de distinto tamaño.' },
  lit_share: { en: 'Extent: how much of the territory has electric light.', es: 'Extensión: cuánto del territorio tiene luz eléctrica.' },
  ntl_mean_lit: { en: 'Intensity of the lit areas, read together with the share of land lit.', es: 'Intensidad de las zonas iluminadas, junto con el territorio iluminado.' },
  nonres_share: { en: 'Where light comes from: homes, or flares, mines and roads.', es: 'De dónde viene la luz: hogares, o quemas, minas y carreteras.' },
  ntl_sum_res: { en: 'Residential totals for departments and the country.', es: 'Totales residenciales para departamentos y el país.' },
  pop_census: { en: 'Context for any per-person reading.', es: 'Contexto para cualquier lectura por persona.' },
  lit_share_t: { en: 'Brightly lit land, when almost every unit is lit at DN > 0.', es: 'Territorio con luz intensa, cuando casi todas las unidades están iluminadas con DN > 0.' },
  gt63_share: { en: 'How much of a city’s light is modelled above saturation.', es: 'Cuánta luz de una ciudad está modelada por encima de la saturación.' },
};

export function WhichMeasure({ lang, measures }: { lang: Lang; measures: Measure[] }) {
  const es = lang === 'es';
  return (
    <div class="pt-10">
      <div class="eyebrow">{es ? 'Aprender' : 'Learn'}</div>
      <h1 class="mt-2 text-[36px] font-semibold tracking-tight">{es ? '¿Qué medida debo usar?' : 'Which measure should I use?'}</h1>
      <p class="mt-3 text-ink-2 max-w-[75ch]">{es ? 'Cada medida responde a una pregunta distinta. Elija por la pregunta, no por el mapa más bonito.' : 'Each measure answers a different question. Choose by the question, not by the prettiest map.'}</p>
      <div class="mt-8 grid gap-4 md:grid-cols-2">
        {measures.map((m) => (
          <div class="card p-5">
            <div class="flex items-center gap-2 flex-wrap">
              <h2 class="text-[18px] font-semibold">{m[lang].name}</h2>
              {m.default && <span class="chip !text-sand !border-sand/40">{es ? 'por defecto' : 'default'}</span>}
              <span class="ml-auto flex flex-wrap gap-1">{(['viirs', 'dmsp'] as const).filter((d) => m.datasets.some((x) => x.startsWith(d))).map((d) => <span class="chip"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{d === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}</span>)}
                <span class={`chip ${m.datasets.some((x) => x.endsWith('_rh')) ? '' : '!text-ink-3'}`}>{m.datasets.some((x) => x.endsWith('_rh')) ? (es ? 'rearmonizada' : 'reharmonized') : (es ? 'solo paneles originales' : 'original panels only')}</span></span>
            </div>
            <p class="mt-1 text-[12px] text-ink-3 font-mono">{m.derived ?? m.id} · {m.scale === 'log' ? (es ? 'escala log' : 'log scale') : (es ? 'escala lineal' : 'linear scale')}</p>
            <p class="mt-3 text-[14.5px] text-ink">{USE[m.id]?.[lang]}</p>
            <p class="mt-2 text-[13.5px] text-ink-2">{m[lang].desc}</p>
            <p class="mt-2 text-[13px] text-ink-3"><span class="text-sand">{es ? 'Ojo' : 'Watch out'}:</span> {m[lang].caveat}</p>
            <a class="mt-3 inline-block text-[13.5px] text-sand hover:underline" href={linkQ('explore', lang, m.id === 'ntl_pw_mean' ? '' : `${m.datasets.some((x) => x.startsWith('viirs')) ? '' : 'ds=dmsp-like&'}${m.datasets.some((x) => x.endsWith('_rh')) ? '' : 'ed=orig&'}var=${m.id}`)}>{es ? 'Ver en el mapa' : 'See it on the map'} →</a>
          </div>
        ))}
      </div>
    </div>
  );
}

function Copy({ text, label }: { text: string; label: string }) {
  const [ok, setOk] = useState(false);
  return <button class="btn !py-1 !px-2.5 text-[12.5px]" onClick={async () => { try { await navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1400); } catch {} }}>{ok ? '✓' : label}</button>;
}

export function CiteView({ lang }: { lang: Lang }) {
  const es = lang === 'es';
  return (
    <div class="pt-10 max-w-[900px]">
      <h1 class="text-[36px] font-semibold tracking-tight">{es ? 'Cómo citar' : 'How to cite'}</h1>
      <p class="mt-3 text-ink-2">{es ? 'Cite el panel rearmonizado que usó, el panel original del que parte y su fuente. Todos tienen licencia CC BY 4.0.' : 'Cite the reharmonized panel you used, the original panel it starts from, and its source. All are licensed CC BY 4.0.'}</p>
      {(['viirs_rh', 'dmsp_rh', 'viirs', 'dmsp'] as const).map((k) => (
        <div class="card p-6 mt-6">
          {k === 'viirs' && <p class="eyebrow -mt-1 mb-3">{es ? 'Los paneles originales' : 'The original panels'}</p>}
          <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[k] }} /><h2 class="text-[19px] font-semibold">{k.startsWith('viirs') ? 'VIIRS-like' : 'DMSP-like'}{k.endsWith('_rh') ? (es ? ', rearmonizado' : ', reharmonized') : (es ? ', original' : ', original')} · v{CITE[k].version}</h2></div>
          <p class="mt-3 text-[14px] text-ink leading-relaxed">{apa(k)}</p>
          <pre class="mt-3 text-[12px] bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto">{bibtex(k)}</pre>
          <div class="mt-3 flex gap-2"><Copy text={apa(k)} label="APA" /><Copy text={bibtex(k)} label="BibTeX" /></div>
          <p class="mt-4 text-[13.5px] text-ink-2">{es ? 'Fuente' : 'Source'}: {CITE[k].source} <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={`https://doi.org/${CITE[k].sourceDoi}`}>doi:{CITE[k].sourceDoi}</a></p>
        </div>
      ))}
    </div>
  );
}

export function Hub({ lang, kind }: { lang: Lang; kind: 'learn' | 'docs' }) {
  const es = lang === 'es';
  const cards: [string, string, string, string?][] = kind === 'learn' ? [
    [link('story', lang), es ? 'Del píxel al panel' : 'From pixel to panel', es ? 'La historia guiada de cómo se construye una cifra, con La Paz 2013.' : 'The guided story of how one number is built, with La Paz 2013.'],
    [link('which', lang), es ? '¿Qué medida debo usar?' : 'Which measure should I use?', es ? 'Una tarjeta por medida: para qué sirve y qué cuidar.' : 'One card per measure: what it is for and what to watch.'],
    [link('glossary', lang), es ? 'Glosario' : 'Glossary', es ? 'Las palabras de la teledetección y de este sitio, en una página.' : 'The words of remote sensing and of this site, on one page.'],
    [link('docs', lang, 'viirs-like/primer'), es ? 'Introducción a la teledetección' : 'Remote-sensing primer', es ? 'Desde cero: píxeles, radiancia, saturación, proyecciones.' : 'From zero: pixels, radiance, saturation, projections.', 'EN'],
    [link('docs', lang, 'viirs-like/exercises'), es ? 'Ejercicios' : 'Exercises', es ? 'Una guía de laboratorio con preguntas y respuestas verificables.' : 'A lab sheet with questions and checkable answers.', 'EN'],
  ] : [
    [link('docs', lang, 'viirs-like-reharmonized/overview'), es ? 'Resumen: qué pasa y qué no' : 'Overview: what passes and what does not', es ? 'Cada prueba prerregistrada y su resultado, en una tabla.' : 'Every pre-registered test and its result, in one table.', 'EN'],
    [link('docs', lang, 'viirs-like-reharmonized/methods'), es ? 'Métodos' : 'Methods', es ? 'El diagnóstico de la costura, el enlace por municipio, su incertidumbre y las pruebas, paso a paso.' : 'The seam diagnosis, the link per municipality, its uncertainty and the tests, step by step.', 'EN'],
    [link('docs', lang, 'viirs-like-reharmonized/preregistration'), es ? 'Prerregistro' : 'Pre-registration', es ? 'Las pruebas y sus umbrales, fijados antes de calcular los valores.' : 'The tests and their bars, fixed before the values were computed.', 'EN'],
    [link('docs', lang, 'viirs-like-reharmonized/replication'), es ? 'Replicación' : 'Replication', es ? 'Entorno fijado, un comando, tiempos, y de dónde sale cada cifra.' : 'Locked environment, one command, run times, and where each number comes from.', 'EN'],
    [link('docs', lang, 'viirs-like-reharmonized/decisions'), es ? 'Registro de decisiones' : 'Decision log', es ? 'Cada elección, por qué y qué se descartó.' : 'Every judgement call, why, and what was rejected.', 'EN'],
    [link('data', lang, 'replication'), es ? 'Kit de replicación' : 'Replication kit', es ? 'Ambos paquetes y todos sus insumos en un zip que se ejecuta con un comando.' : 'Both packages and all their inputs in one zip that runs with one command.'],
  ];
  const original: [string, string, string, string?][] = kind === 'learn' ? [] : [
    [link('docs', lang, 'viirs-like/data-guide'), es ? 'Guía de datos' : 'Data guide', es ? 'Qué contiene cada archivo y cómo leerlo.' : 'What each file holds and how to read it.', 'EN'],
    [link('docs', lang, 'viirs-like/methods'), es ? 'Datos y métodos' : 'Data and methods', es ? 'Imágenes, ponderación por población y estadística zonal, con fórmulas.' : 'Imagery, population weighting and zonal statistics, with formulas.', 'EN'],
    [link('docs', lang, 'viirs-like/quality'), es ? 'Calidad y limitaciones' : 'Quality and limitations', es ? 'El registro de limitaciones y los veredictos de uso.' : 'The register of limitations and the fitness-for-use verdicts.', 'EN'],
    [link('docs', lang, 'viirs-like/replication'), es ? 'Replicación' : 'Replication', es ? 'Niveles R0–R5: de las sumas de verificación a Earth Engine.' : 'Levels R0–R5: from checksums to Earth Engine.', 'EN'],
    [link('docs', lang, 'viirs-like/pipeline'), es ? 'Referencia del pipeline' : 'Pipeline reference', es ? 'El script de Earth Engine, paso a paso.' : 'The Earth Engine script, step by step.', 'EN'],
    [link('docs', lang, 'viirs-like/audit'), es ? 'Auditoría, afirmaciones y decisiones' : 'Audit, claims and decisions', es ? 'Cómo se verificó cada cifra publicada.' : 'How every published number was checked.', 'EN'],
  ];
  return (
    <div class="pt-10">
      <h1 class="text-[36px] font-semibold tracking-tight">{kind === 'learn' ? (es ? 'Aprender' : 'Learn') : (es ? 'Documentación' : 'Documentation')}</h1>
      <p class="mt-3 text-ink-2 max-w-[75ch]">{kind === 'learn'
        ? (es ? 'Para estudiantes, docentes y cualquiera que quiera entender qué miden las luces nocturnas.' : 'For students, teachers and anyone who wants to understand what night lights measure.')
        : (es ? 'La documentación completa de ambas series, generada desde los paquetes. Las tarjetas abren la serie VIIRS-like; cambie de serie y de edición en el menú lateral.' : 'The full documentation of both series, rendered from the packages. The cards open the VIIRS-like series; switch series and edition in the side menu.')}</p>
      {kind === 'docs' && <h2 class="mt-8 text-[20px] font-semibold">{es ? 'Los paneles rearmonizados' : 'The reharmonized panels'} <span class="text-ink-3 font-normal text-[14px]">· VIIRS-like v1.1.1 · DMSP-like v1.0.1</span></h2>}
      <div class={`${kind === 'docs' ? 'mt-4' : 'mt-8'} grid gap-4 sm:grid-cols-2 lg:grid-cols-3`}>
        {cards.map(([h, title, p, tag]) => (
          <a href={h} class="card p-5 hover:border-white/25 group">
            <div class="flex items-center gap-2"><h2 class="text-[17px] font-semibold">{title}</h2>{tag && es && <span class="chip !py-0.5">{tag}</span>}</div>
            <p class="mt-2 text-[14px] text-ink-2">{p}</p>
            <span class="mt-3 inline-block text-sand text-[14px] group-hover:underline">→</span>
          </a>
        ))}
      </div>
      {original.length > 0 && <>
        <h2 class="mt-12 text-[20px] font-semibold">{es ? 'Los paneles originales' : 'The original panels'} <span class="text-ink-3 font-normal text-[14px]">· VIIRS-like v3.1.1 · DMSP-like v1.0</span></h2>
        <p class="mt-1 text-[14px] text-ink-2 max-w-[75ch]">{es ? 'Los paneles de los que parten los rearmonizados: cómo se hicieron las imágenes, la ponderación por población y la estadística zonal. Sus dos eras no coinciden.' : 'The panels the reharmonized ones start from: how the images, the population weighting and the zonal statistics were made. Their two eras do not match.'}{' '}
          <a class="text-sand hover:underline" href={link('original', lang)}>{es ? 'Por qué' : 'Why'}</a></p>
        <div class="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {original.map(([h, title, p, tag]) => (
            <a href={h} class="card p-5 hover:border-white/25 group">
              <div class="flex items-center gap-2"><h3 class="text-[16px] font-semibold">{title}</h3>{tag && es && <span class="chip !py-0.5">{tag}</span>}</div>
              <p class="mt-2 text-[14px] text-ink-2">{p}</p>
            </a>
          ))}
        </div>
      </>}
    </div>
  );
}

const REPO = 'https://github.com/quarcs-lab/ntl4bolivia';

/** About: what the site holds, who made it, licences, how it is built. */
export function AboutView({ lang, built }: { lang: Lang; built?: string }) {
  const es = lang === 'es';
  const L = (en: string, esx: string) => (es ? esx : en);
  const a = 'text-sand underline decoration-sand/30 hover:decoration-sand';
  return (
    <div class="pt-10 max-w-[860px]">
      <h1 class="text-[36px] font-semibold tracking-tight">{L('About', 'Acerca de')}</h1>
      <p class="mt-3 text-[17px] text-ink-2">{L(
        'NTL4Bolivia presents nighttime light for Bolivia’s 343 municipalities, 1992–2024: two reharmonized panels, which put each series on one scale across its change of sensor, and the two audited original panels they start from, with their full documentation and every file needed to reuse or rebuild them.',
        'NTL4Bolivia presenta las luces nocturnas de los 343 municipios de Bolivia, 1992–2024: dos paneles rearmonizados, que ponen cada serie en una sola escala a través de su cambio de sensor, y los dos paneles originales auditados de los que parten, con su documentación completa y todos los archivos necesarios para reutilizarlos o reconstruirlos.')}</p>
      <p class="mt-3 text-[15px] text-ink-2">{L(
        'Both light sources join two satellite eras with a harmonization trained and checked on data from around the world. Across Bolivia’s municipalities that harmonization does not hold, and the reharmonized panels correct it. The site documents both: the original harmonization and the new one.',
        'Ambas fuentes de luz unen dos eras satelitales con una armonización entrenada y verificada con datos de todo el mundo. En los municipios de Bolivia esa armonización no se sostiene, y los paneles rearmonizados la corrigen. El sitio documenta ambas: la armonización original y la nueva.')}{' '}
        <a class={a} href={`${link('methods', lang)}#why`}>{L('Why', 'Por qué')}</a></p>

      <div class="mt-8 grid gap-4">
        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What is here', 'Qué hay aquí')}</h2>
          <ul class="mt-3 grid gap-2 text-[15px] text-ink-2 list-disc pl-5">
            <li><strong class="text-ink">{L('The reharmonized panels', 'Los paneles rearmonizados')}</strong>, VIIRS-like {L('version', 'versión')} {CITE.viirs_rh.version} {L('and', 'y')} DMSP-like {L('version', 'versión')} {CITE.dmsp_rh.version}: {L('each municipality is linked across the change of sensor by its own factor, with a 95 % interval, and the January 2017 step is removed. Tests were fixed in advance; one command rebuilds both from the original data.', 'cada municipio se enlaza a través del cambio de sensor con su propio factor, con un intervalo del 95 %, y se quita el salto de enero de 2017. Las pruebas se fijaron de antemano; un comando reconstruye ambos desde los datos originales.')}{' '}
              <a class={a} href={link('methods', lang)}>{L('Methods', 'Métodos')}</a></li>
            <li><strong class="text-ink">{L('The original panels', 'Los paneles originales')}:</strong>
              <ul class="mt-1.5 grid gap-1.5 list-[circle] pl-5">
            <li><strong class="text-ink">VIIRS-like</strong> {L('version', 'versión')} {CITE.viirs.version}: {L('radiance from the annual VIIRS-like composites of Cheng et al. (2026), about 464 m; reconstructed from DMSP for 1992–2011, VIIRS from 2012.', 'radiancia de los compuestos anuales VIIRS-like de Cheng et al. (2026), de unos 464 m; reconstruida a partir de DMSP para 1992–2011, VIIRS desde 2012.')}</li>
            <li><strong class="text-ink">DMSP-like</strong> {L('version', 'versión')} {CITE.dmsp.version}: {L('digital numbers from the harmonized series of Chiovelli et al. (2026), about 928 m; DMSP for 1992–2013, derived from VIIRS from 2014.', 'números digitales de la serie armonizada de Chiovelli et al. (2026), de unos 928 m; DMSP para 1992–2013, derivada de VIIRS desde 2014.')}</li></ul></li>
            <li>{L('Both are weighted by where people live (WorldPop R2025A) and come with census, SDG Atlas and GDP benchmarks, an audit, a claims register and replication code.', 'Ambas se ponderan por dónde vive la gente (WorldPop R2025A) e incluyen referencias del censo, del Atlas ODS y del PIB, una auditoría, un registro de afirmaciones y código de replicación.')}</li>
          </ul>
          <div class="mt-4 flex flex-wrap gap-2">
            <a class="btn" href={link('explore', lang)}>{L('Explore the map', 'Explorar el mapa')}</a>
            <a class="btn" href={link('data', lang)}>{L('Download the data', 'Descargar los datos')}</a>
            <a class="btn" href={link('docs', lang)}>{L('Read the documentation', 'Leer la documentación')}</a>
            <a class="btn" href={link('original', lang)}>{L('The original panels', 'Los paneles originales')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What night lights can and cannot tell', 'Qué pueden y qué no pueden decir las luces')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'Light at night tracks where people live, electrification and activity. It is not income or GDP. In the reharmonized panels change can be read across 1992–2024, with the 95 % interval of the link before the seam; in the original panels, levels compare places within one era only. The validation page shows how far each use holds.',
            'La luz nocturna sigue dónde vive la gente, la electrificación y la actividad. No es ingreso ni PIB. En los paneles rearmonizados el cambio se puede leer en todo 1992–2024, con el intervalo del 95 % del enlace antes de la costura; en los paneles originales, los niveles comparan lugares solo dentro de una era. La página de validación muestra hasta dónde llega cada uso.')}</p>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href={link('validation', lang)}>{L('Validation', 'Validación')}</a>
            <a class={a} href={link('docs', lang, 'viirs-like/quality')}>{L('Quality and limitations', 'Calidad y limitaciones')}</a>
            <a class={a} href={link('glossary', lang)}>{L('Glossary', 'Glosario')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('Who made it, and how to cite', 'Autoría y cómo citar')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'The data sets and this site are by Carlos Mendez (Nagoya University, QuaRCS-lab). Cite the data set you use and its source.',
            'Los conjuntos de datos y este sitio son de Carlos Mendez (Universidad de Nagoya, QuaRCS-lab). Cite el conjunto de datos que use y su fuente.')}</p>
          <a class={`mt-2 inline-block text-[14px] ${a}`} href={link('cite', lang)}>{L('How to cite', 'Cómo citar')} →</a>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('Licences', 'Licencias')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'All four data sets and their documentation are released under CC BY 4.0: share and adapt them for any purpose, with attribution. The sources keep their own terms; the quality register lists them.',
            'Los cuatro conjuntos de datos y su documentación se publican con licencia CC BY 4.0: puede compartirlos y adaptarlos con cualquier fin, citando la autoría. Las fuentes conservan sus propios términos; el registro de calidad los detalla.')}</p>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
            <a class={a} href={`${link('docs', lang, 'viirs-like/quality')}#L17`}>{L('Licences of the sources', 'Licencias de las fuentes')} (L17)</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('How the site is built', 'Cómo está hecho el sitio')}</h2>
          <ul class="mt-3 grid gap-2 text-[15px] text-ink-2 list-disc pl-5">
            <li>{L('The documentation pages are rendered from the pipelines’ own Markdown at every build; nothing is rewritten by hand.', 'Las páginas de documentación se generan desde el Markdown de los pipelines en cada compilación; nada se reescribe a mano.')}</li>
            <li>{L('Every published file is checked against its pipeline’s SHA-256 sums, and the national figures against the documented values, before the site is built.', 'Cada archivo publicado se verifica contra las sumas SHA-256 de su pipeline, y las cifras nacionales contra los valores documentados, antes de compilar el sitio.')}</li>
            <li>{L('The reharmonized panels are read as the packages wrote them: the build checks that their published columns equal the original panels and that every 95 % interval brackets its value.', 'Los paneles rearmonizados se leen tal como los escribieron los paquetes: la compilación verifica que sus columnas publicadas coinciden con los paneles originales y que cada intervalo del 95 % contiene su valor.')}</li>
            <li>{L('Astro, Preact, MapLibre GL, Observable Plot, Pagefind and KaTeX. Fonts, maps and search are served from this site: no tracking, no third-party map tiles.', 'Astro, Preact, MapLibre GL, Observable Plot, Pagefind y KaTeX. Las fuentes, los mapas y la búsqueda se sirven desde este sitio: sin rastreo ni mapas de terceros.')}</li>
          </ul>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href={REPO}>{L('Source code and data on GitHub', 'Código y datos en GitHub')}</a>
            <a class={a} href={`${REPO}/issues`}>{L('Report a problem', 'Informar un problema')}</a>
          </div>
          {built && <p class="mt-3 text-[12.5px] text-ink-3">{L('Data build', 'Compilación de datos')}: {built.slice(0, 10)}</p>}
        </section>
      </div>
    </div>
  );
}
