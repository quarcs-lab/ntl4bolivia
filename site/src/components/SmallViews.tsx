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
              <span class="ml-auto flex gap-1">{m.datasets.map((d) => <span class="chip"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{d === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}</span>)}</span>
            </div>
            <p class="mt-1 text-[12px] text-ink-3 font-mono">{m.derived ?? m.id} · {m.scale === 'log' ? (es ? 'escala log' : 'log scale') : (es ? 'escala lineal' : 'linear scale')}</p>
            <p class="mt-3 text-[14.5px] text-ink">{USE[m.id]?.[lang]}</p>
            <p class="mt-2 text-[13.5px] text-ink-2">{m[lang].desc}</p>
            <p class="mt-2 text-[13px] text-ink-3"><span class="text-sand">{es ? 'Ojo' : 'Watch out'}:</span> {m[lang].caveat}</p>
            <a class="mt-3 inline-block text-[13.5px] text-sand hover:underline" href={linkQ('explore', lang, m.id === 'ntl_pw_mean' ? '' : `${m.datasets[0] === 'dmsp' ? 'ds=dmsp-like&' : ''}var=${m.id}`)}>{es ? 'Ver en el mapa' : 'See it on the map'} →</a>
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
      <p class="mt-3 text-ink-2">{es ? 'Cite la serie que usó y también su fuente. Ambas series tienen licencia CC BY 4.0.' : 'Cite the series you used, and its source too. Both series are licensed CC BY 4.0.'}</p>
      {(['viirs', 'dmsp'] as const).map((k) => (
        <div class="card p-6 mt-6">
          <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[k] }} /><h2 class="text-[19px] font-semibold">{k === 'viirs' ? 'VIIRS-like' : 'DMSP-like'} · v{CITE[k].version}</h2></div>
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
        : (es ? 'La documentación completa de ambas series, generada desde los pipelines. Cambie de serie en el menú lateral.' : 'The full documentation of both series, rendered from the pipelines. Switch series in the side menu.')}</p>
      <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map(([h, title, p, tag]) => (
          <a href={h} class="card p-5 hover:border-white/25 group">
            <div class="flex items-center gap-2"><h2 class="text-[17px] font-semibold">{title}</h2>{tag && es && <span class="chip !py-0.5">{tag}</span>}</div>
            <p class="mt-2 text-[14px] text-ink-2">{p}</p>
            <span class="mt-3 inline-block text-sand text-[14px] group-hover:underline">→</span>
          </a>
        ))}
      </div>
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
        'NTL4Bolivia presents two audited panels of nighttime light for Bolivia’s 343 municipalities, 1992–2024, with their full documentation and every file needed to reuse them.',
        'NTL4Bolivia presenta dos paneles auditados de luces nocturnas para los 343 municipios de Bolivia, 1992–2024, con su documentación completa y todos los archivos necesarios para reutilizarlos.')}</p>

      <div class="mt-8 grid gap-4">
        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What is here', 'Qué hay aquí')}</h2>
          <ul class="mt-3 grid gap-2 text-[15px] text-ink-2 list-disc pl-5">
            <li><strong class="text-ink">VIIRS-like</strong> {L('version', 'versión')} {CITE.viirs.version}: {L('radiance from the annual VIIRS-like composites of Cheng et al. (2026), about 464 m; reconstructed from DMSP for 1992–2011, VIIRS from 2012.', 'radiancia de los compuestos anuales VIIRS-like de Cheng et al. (2026), de unos 464 m; reconstruida a partir de DMSP para 1992–2011, VIIRS desde 2012.')}</li>
            <li><strong class="text-ink">DMSP-like</strong> {L('version', 'versión')} {CITE.dmsp.version}: {L('digital numbers from the harmonized series of Chiovelli et al. (2026), about 928 m; DMSP for 1992–2013, derived from VIIRS from 2014.', 'números digitales de la serie armonizada de Chiovelli et al. (2026), de unos 928 m; DMSP para 1992–2013, derivada de VIIRS desde 2014.')}</li>
            <li>{L('Both are weighted by where people live (WorldPop R2025A) and come with census, SDG Atlas and GDP benchmarks, an audit, a claims register and replication code.', 'Ambas se ponderan por dónde vive la gente (WorldPop R2025A) e incluyen referencias del censo, del Atlas ODS y del PIB, una auditoría, un registro de afirmaciones y código de replicación.')}</li>
          </ul>
          <div class="mt-4 flex flex-wrap gap-2">
            <a class="btn" href={link('explore', lang)}>{L('Explore the map', 'Explorar el mapa')}</a>
            <a class="btn" href={link('data', lang)}>{L('Download the data', 'Descargar los datos')}</a>
            <a class="btn" href={link('docs', lang)}>{L('Read the documentation', 'Leer la documentación')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What night lights can and cannot tell', 'Qué pueden y qué no pueden decir las luces')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'Light at night tracks where people live, electrification and activity. It is not income or GDP. Levels compare places within one era of a series; across eras, use growth or ranks. The validation page shows how far each use holds.',
            'La luz nocturna sigue dónde vive la gente, la electrificación y la actividad. No es ingreso ni PIB. Los niveles comparan lugares dentro de una era de una serie; entre eras, use crecimiento o puestos. La página de validación muestra hasta dónde llega cada uso.')}</p>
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
            'Both data sets and their documentation are released under CC BY 4.0: share and adapt them for any purpose, with attribution. The sources keep their own terms; the quality register lists them.',
            'Ambos conjuntos de datos y su documentación se publican con licencia CC BY 4.0: puede compartirlos y adaptarlos con cualquier fin, citando la autoría. Las fuentes conservan sus propios términos; el registro de calidad los detalla.')}</p>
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
