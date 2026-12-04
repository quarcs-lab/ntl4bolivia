// Smaller pages: which dataset to use, citation, the learn and docs hubs, and About.
import { useState } from 'preact/hooks';
import type { DatasetMeta, Measure, SeriesMeta } from '../lib/data';
import { link, linkQ } from '../lib/links';
import { apa, bibtex, sourceOf } from '../lib/cite';
import { SERIES } from '../lib/palette';
import { DATASETS, DEFAULT_DS, SERIES_KEYS, dsOf, isDataset, isRH, seriesOf, type DatasetId, type SeriesKey } from '../lib/eras';
import { recommendedFor, recLabel, type Evaluation } from '../lib/evaluation';
import { t as ui } from '../i18n/ui';
import type { Lang } from '../lib/format';
import { REPO } from './Footer';

/** The documents every dataset has, in reading order (docs_sync.mjs writes them as <dataset>/<doc>.md). */
export const DOCS: [string, string, string][] = [
  ['readme', 'Read me first', 'Léame primero'], ['data-guide', 'Data guide', 'Guía de datos'], ['methods', 'Methods', 'Métodos'],
  ['quality', 'Quality and limitations', 'Calidad y limitaciones'], ['claims', 'Claims register', 'Registro de afirmaciones'], ['decisions', 'Decisions', 'Decisiones'],
  ['replication', 'Replication', 'Replicación'], ['primer', 'Primer for students', 'Introducción para estudiantes'], ['exercises', 'Exercises', 'Ejercicios'],
  ['audit', 'Audit', 'Auditoría'], ['changelog', 'Changelog', 'Registro de cambios'], ['license', 'Licence', 'Licencia'],
];

const dot = (sk: SeriesKey, rh = true) => <span class="w-2.5 h-2.5 rounded-full shrink-0 inline-block" style={{ background: SERIES[sk], opacity: rh ? 1 : 0.55 }} />;

export function WhichDataset({ lang, measures, ev, titles }: { lang: Lang; measures: Measure[]; ev: Evaluation; titles: Record<DatasetId, string> }) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = ui(lang);
  const DS = ({ d }: { d: DatasetId }) => <a class="font-mono text-[13px] text-ink hover:underline" href={link('data', lang, d)}>{d}</a>;
  const Q = ({ q, children }: { q: string; children: any }) => (
    <div class="card p-5"><h2 class="text-[17px] font-semibold">{q}</h2><div class="mt-2 text-[14px] text-ink-2 leading-relaxed grid gap-2">{children}</div></div>);
  const mapHref = (m: Measure) => {
    const ds = isDataset(m.panels[0]) ? (m.panels[0] as DatasetId) : DEFAULT_DS;
    const series = isDataset(m.panels[0]) ? null : (m.panels[0] as SeriesKey);
    const d = series ? dsOf(series, 'original', 'mean') : ds;
    const q = [d !== DEFAULT_DS ? `ds=${d}` : '', series ? `var=${m.id}` : ''].filter(Boolean).join('&');
    return linkQ('explore', lang, q);
  };
  return (
    <div class="pt-10">
      <div class="eyebrow">{s.nav.learn}</div>
      <h1 class="mt-2 text-[36px] font-semibold tracking-tight">{s.which}</h1>
      <p class="mt-3 text-ink-2 max-w-[75ch]">{L('Pick by your question. The answers follow the common evaluation, whose criteria were fixed before it was run.', 'Elija por su pregunta. Las respuestas siguen la evaluación común, cuyos criterios se fijaron antes de ejecutarla.')}{' '}
        <a class="text-sand hover:underline" href={link('evaluation', lang)}>{s.nav.evaluation} →</a></p>

      <div class="mt-8 grid gap-4 md:grid-cols-2">
        <Q q={L('Compare places in one year', 'Comparar lugares en un año')}>
          <p>{L('Ranking municipalities, mapping a year, or a regression on a level: use ', 'Ordenar municipios, mapear un año o una regresión sobre un nivel: use ')}<DS d="viirs-like-original-mean" />.</p>
          <p class="text-[13px] text-ink-3">{L('All eight are tied on the levels criterion; it has the fewest zeros. If your question is about residents (the light where people live), the population-weighted datasets answer it directly.', 'Los ocho empatan en el criterio de niveles; este tiene menos ceros. Si su pregunta es sobre los residentes (la luz donde vive la gente), los conjuntos ponderados por población la responden directamente.')}</p>
        </Q>
        <Q q={L('Change between two years of the same era', 'Cambio entre dos años de la misma era')}>
          <p>{L('Use the original plain mean of the series that covers your years: ', 'Use la media simple original de la serie que cubre sus años: ')}<DS d="viirs-like-original-mean" /> (1992–2011, 2012–2024) {L('or', 'o')} <DS d="dmsp-like-original-mean" /> (1992–2013, 2014–2024).</p>
          <p class="text-[13px] text-ink-3">{L('In the original datasets a window that crosses January 2017 includes the VIIRS input step; 1992 and 2012 are partial years in the VIIRS-like series.', 'En los conjuntos originales una ventana que cruza enero de 2017 incluye el salto del insumo VIIRS; 1992 y 2012 son años parciales en la serie VIIRS-like.')}</p>
        </Q>
        <Q q={L('Change across the seam (for example 2001 → 2024)', 'Cambio a través de la costura (por ejemplo 2001 → 2024)')}>
          <p class="text-sand">{L('No dataset is recommended in version 1.0.', 'La versión 1.0 no recomienda ningún conjunto.')}</p>
          <p>{L('If you need such a change, take it from a reharmonized dataset, report its 95 % interval, and say that the evaluation did not validate it. Never subtract levels of an original dataset across its seam.', 'Si necesita ese cambio, tómelo de un conjunto rearmonizado, informe su intervalo del 95 % y diga que la evaluación no lo validó. Nunca reste niveles de un conjunto original a través de su costura.')}</p>
        </Q>
        <Q q={L('Totals for departments or the country', 'Totales para departamentos o el país')}>
          <p>{L('Use the series’ total light (ntl_sum), which adds up across municipalities, within one era. It is a column of every dataset of the series.', 'Use la luz total de la serie (ntl_sum), que se suma entre municipios, dentro de una era. Es una columna de cada conjunto de la serie.')}</p>
          <p class="text-[13px] text-ink-3">{L('Light is a proxy for activity, not GDP: gas flares, mines and roads are lit too.', 'La luz aproxima la actividad, no el PIB: las quemas de gas, las minas y las carreteras también se iluminan.')}</p>
        </Q>
      </div>

      <h2 class="mt-12 text-[22px] font-semibold">{L('The eight datasets', 'Los ocho conjuntos de datos')}</h2>
      <div class="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {DATASETS.map((d) => {
          const recs = recommendedFor(ev, d);
          return (
            <a href={link('data', lang, d)} class="card p-4 hover:border-white/25">
              <div class="flex items-center gap-2">{dot(seriesOf(d), isRH(d))}<span class="text-[14px] font-semibold">{titles[d]}</span></div>
              <div class="mt-1 font-mono text-[11.5px] text-ink-3">{d}</div>
              <div class="mt-2 flex flex-wrap gap-1">{recs.length ? recs.map((r) => <span class="chip !py-0.5 !text-sand !border-sand/40">★ {recLabel(r, lang)}</span>)
                : <span class="text-[12px] text-ink-3">{L('Not recommended for any purpose', 'No recomendado para ningún propósito')}</span>}</div>
            </a>
          );
        })}
      </div>

      <h2 class="mt-12 text-[22px] font-semibold">{L('The measures', 'Las medidas')}</h2>
      <p class="mt-2 text-ink-2 max-w-[75ch] text-[14.5px]">{L('Each dataset has one measure. The series auxiliaries are on the source’s own scale and shared by the four datasets of a series.', 'Cada conjunto tiene una medida. Los auxiliares de la serie están en la escala propia de la fuente y los comparten los cuatro conjuntos de una serie.')}</p>
      <div class="mt-4 grid gap-4 md:grid-cols-2">
        {measures.map((m) => {
          const isDs = isDataset(m.panels[0]);
          return (
            <div class="card p-5">
              <div class="flex items-center gap-2 flex-wrap">
                <h3 class="text-[17px] font-semibold">{m[lang].name}</h3>
                <span class="chip !py-0.5">{isDs ? L('dataset measure', 'medida del conjunto') : s.aux}</span>
                <span class="ml-auto flex gap-1">{SERIES_KEYS.filter((sk) => m.panels.some((p) => p.startsWith(sk))).map((sk) => <span class="chip !py-0.5">{dot(sk)}{s.ds[sk]}</span>)}</span>
              </div>
              <p class="mt-1 text-[12px] text-ink-3 font-mono">{m.id} · {m.scale === 'log' ? L('log scale', 'escala log') : L('linear scale', 'escala lineal')}</p>
              <p class="mt-2 text-[13.5px] text-ink-2">{m[lang].desc}</p>
              <p class="mt-2 text-[13px] text-ink-3"><span class="text-sand">{L('Watch out', 'Ojo')}:</span> {m[lang].caveat}</p>
              <a class="mt-3 inline-block text-[13.5px] text-sand hover:underline" href={mapHref(m)}>{L('See it on the map', 'Ver en el mapa')} →</a>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function Copy({ text, label }: { text: string; label: string }) {
  const [ok, setOk] = useState(false);
  return <button class="btn !py-1 !px-2.5 text-[12.5px]" onClick={async () => { try { await navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1400); } catch {} }}>{ok ? '✓' : label}</button>;
}

export function CiteView({ lang, datasets, series }: { lang: Lang; datasets: Record<DatasetId, DatasetMeta>; series: Record<SeriesKey, SeriesMeta> }) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  return (
    <div class="pt-10 max-w-[900px]">
      <h1 class="text-[36px] font-semibold tracking-tight">{L('How to cite', 'Cómo citar')}</h1>
      <p class="mt-3 text-ink-2">{L('Cite the dataset you used, with its id and version, and the light source it is built from. All eight datasets are licensed CC BY 4.0.', 'Cite el conjunto de datos que usó, con su identificador y versión, y la fuente de luz de la que parte. Los ocho conjuntos tienen licencia CC BY 4.0.')}</p>
      {SERIES_KEYS.map((sk) => {
        const src = sourceOf(series[sk]);
        return (
          <section class="mt-10">
            <h2 class="text-[22px] font-semibold flex items-center gap-2">{dot(sk)}{series[sk].label}</h2>
            <p class="mt-2 text-[14px] text-ink-2">{L('Source', 'Fuente')}: {src.text} <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={src.url}>doi:{src.doi}</a></p>
            {DATASETS.filter((d) => seriesOf(d) === sk).map((id) => {
              const d = datasets[id];
              return (
                <div class="card p-5 mt-4">
                  <div class="flex items-center gap-2 flex-wrap"><h3 class="text-[16px] font-semibold">{d.title[lang]}</h3><span class="font-mono text-[12px] text-ink-3">{id} · v{d.version}</span></div>
                  <p class="mt-2 text-[14px] text-ink leading-relaxed">{apa(d)}</p>
                  <pre class="mt-3 text-[12px] bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto">{bibtex(d)}</pre>
                  <div class="mt-3 flex gap-2"><Copy text={apa(d)} label="APA" /><Copy text={bibtex(d)} label="BibTeX" /><a class="btn !py-1 !px-2.5 text-[12.5px]" href={link('data', lang, id)}>{L('Files', 'Archivos')}</a></div>
                </div>
              );
            })}
          </section>
        );
      })}
    </div>
  );
}

export function Hub({ lang, kind, titles }: { lang: Lang; kind: 'learn' | 'docs'; titles: Record<DatasetId, string> }) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = ui(lang);
  const Card = ({ h, title, p, en }: { h: string; title: string; p: string; en?: boolean }) => (
    <a href={h} class="card p-5 hover:border-white/25 group">
      <div class="flex items-center gap-2"><h2 class="text-[17px] font-semibold">{title}</h2>{en && es && <span class="chip !py-0.5">EN</span>}</div>
      <p class="mt-2 text-[14px] text-ink-2">{p}</p>
      <span class="mt-3 inline-block text-sand text-[14px] group-hover:underline">→</span>
    </a>);
  if (kind === 'learn') return (
    <div class="pt-10">
      <h1 class="text-[36px] font-semibold tracking-tight">{s.nav.learn}</h1>
      <p class="mt-3 text-ink-2 max-w-[75ch]">{L('For students, teachers and anyone who wants to understand what night lights measure.', 'Para estudiantes, docentes y cualquiera que quiera entender qué miden las luces nocturnas.')}</p>
      <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card h={link('story', lang)} title={L('From pixel to panel', 'Del píxel al panel')} p={L('The guided story of how one number is built, with La Paz 2013.', 'La historia guiada de cómo se construye una cifra, con La Paz 2013.')} />
        <Card h={link('which', lang)} title={s.which} p={L('Pick by your question: levels, change within an era, change across the seam.', 'Elija por su pregunta: niveles, cambio dentro de una era, cambio a través de la costura.')} />
        <Card h={link('findings', lang)} title={L('Main findings', 'Hallazgos principales')} p={L('What the evaluation found, what the light shows, and the data problems.', 'Lo que encontró la evaluación, lo que muestra la luz y los problemas de los datos.')} en />
        <Card h={link('glossary', lang)} title={L('Glossary', 'Glosario')} p={L('The words of remote sensing and of this site, on one page.', 'Las palabras de la teledetección y de este sitio, en una página.')} />
        <Card h={link('docs', lang, `${DEFAULT_DS}/primer`)} title={L('Remote-sensing primer', 'Introducción a la teledetección')} p={L('From zero: pixels, radiance, saturation, the seam.', 'Desde cero: píxeles, radiancia, saturación, la costura.')} en />
        <Card h={link('docs', lang, `${DEFAULT_DS}/exercises`)} title={L('Exercises', 'Ejercicios')} p={L('A lab sheet with questions and checkable answers.', 'Una guía de laboratorio con preguntas y respuestas verificables.')} en />
        <Card h={link('ai', lang)} title={s.nav.ai} p={L('Ask questions of the data with an AI assistant: prompts for students and teachers.', 'Haga preguntas a los datos con un asistente de IA: indicaciones para estudiantes y docentes.')} en />
      </div>
    </div>
  );
  return (
    <div class="pt-10">
      <h1 class="text-[36px] font-semibold tracking-tight">{s.nav.docs}</h1>
      <p class="mt-3 text-ink-2 max-w-[75ch]">{L('Every document of the eight datasets and of the project, rendered from the repository’s Markdown at each build. The documents are in English.', 'Todos los documentos de los ocho conjuntos y del proyecto, generados desde el Markdown del repositorio en cada compilación. Los documentos están en inglés.')}</p>
      <h2 class="mt-8 text-[20px] font-semibold">{L('The project', 'El proyecto')}</h2>
      <div class="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card h={link('findings', lang)} title={L('Main findings', 'Hallazgos principales')} p={L('Every finding with its numbers, verified against the data.', 'Cada hallazgo con sus cifras, verificadas contra los datos.')} en />
        <Card h={link('docs', lang, 'evaluation/criteria')} title={L('Evaluation criteria', 'Criterios de evaluación')} p={L('The ten criteria and the decision rules, frozen before the run.', 'Los diez criterios y las reglas de decisión, congelados antes de ejecutar.')} en />
        <Card h={link('docs', lang, 'evaluation/recommendation')} title={L('Recommendation', 'Recomendación')} p={L('Which dataset for which purpose, and why.', 'Qué conjunto para qué propósito, y por qué.')} en />
        <Card h={link('docs', lang, 'evaluation/scorecard')} title={L('Scorecard', 'Tabla de resultados')} p={L('Every criterion for every dataset.', 'Cada criterio para cada conjunto.')} en />
        <Card h={link('docs', lang, 'shared/readme')} title={L('Shared files', 'Archivos compartidos')} p={L('Units, fifths, benchmarks, rasters and the Earth Engine cache.', 'Unidades, quintos, referencias, ráster y la caché de Earth Engine.')} en />
        <Card h={link('methods', lang)} title={s.nav.methods} p={L('The method in plain words, in English and Spanish.', 'El método en palabras sencillas, en inglés y español.')} />
      </div>
      <h2 class="mt-12 text-[20px] font-semibold">{L('The eight datasets', 'Los ocho conjuntos de datos')}</h2>
      <div class="mt-4 grid gap-4 md:grid-cols-2">
        {DATASETS.map((d) => (
          <div class="card p-5">
            <div class="flex items-center gap-2">{dot(seriesOf(d), isRH(d))}<h3 class="text-[16px] font-semibold">{titles[d]}</h3></div>
            <div class="mt-0.5 font-mono text-[11.5px] text-ink-3">{d}</div>
            <div class="mt-3 flex flex-wrap gap-x-3 gap-y-1 text-[13.5px]">
              {DOCS.map(([doc, en, sp]) => <a class="text-sand hover:underline" href={link('docs', lang, `${d}/${doc}`)}>{es ? sp : en}</a>)}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/** About: what the site holds, who made it, licences, how it is built. */
export function AboutView({ lang, built, version }: { lang: Lang; built?: string; version: string }) {
  const es = lang === 'es';
  const L = (en: string, esx: string) => (es ? esx : en);
  const a = 'text-sand underline decoration-sand/30 hover:decoration-sand';
  return (
    <div class="pt-10 max-w-[860px]">
      <h1 class="text-[36px] font-semibold tracking-tight">{L('About', 'Acerca de')}</h1>
      <p class="mt-3 text-[17px] text-ink-2">{L(
        `NTL4Bolivia ${version} presents nighttime light for Bolivia’s 343 municipalities and indigenous territories, 1992–2024, in eight datasets: two light series, each original or reharmonized, each as a plain or a population-weighted mean. All eight come from one pipeline, are evaluated on the same criteria, frozen before the run, and come with their full documentation and every file needed to reuse or rebuild them.`,
        `NTL4Bolivia ${version} presenta las luces nocturnas de los 343 municipios y territorios indígenas de Bolivia, 1992–2024, en ocho conjuntos de datos: dos series de luz, cada una original o rearmonizada, cada una como media simple o ponderada por población. Los ocho salen de un mismo proceso, se evalúan con los mismos criterios, congelados antes de ejecutar, e incluyen su documentación completa y todos los archivos necesarios para reutilizarlos o reconstruirlos.`)}</p>

      <div class="mt-8 grid gap-4">
        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What is here', 'Qué hay aquí')}</h2>
          <ul class="mt-3 grid gap-2 text-[15px] text-ink-2 list-disc pl-5">
            <li><strong class="text-ink">VIIRS-like</strong>: {L('radiance from the annual VIIRS-like composites of Cheng et al. (2026), about 464 m; reconstructed from DMSP for 1992–2011, VIIRS from 2012.', 'radiancia de los compuestos anuales VIIRS-like de Cheng et al. (2026), de unos 464 m; reconstruida a partir de DMSP para 1992–2011, VIIRS desde 2012.')}</li>
            <li><strong class="text-ink">DMSP-like</strong>: {L('digital numbers from the harmonized series of Chiovelli et al. (2026), about 928 m; DMSP for 1992–2013, derived from VIIRS from 2014.', 'números digitales de la serie armonizada de Chiovelli et al. (2026), de unos 928 m; DMSP para 1992–2013, derivada de VIIRS desde 2014.')}</li>
            <li>{L('Each series as published (original) and linked across its change of instrument, unit by unit, with a 95 % interval (reharmonized); each as a plain mean over land or weighted by where people live (WorldPop 2024).', 'Cada serie tal como se publicó (original) y enlazada a través de su cambio de instrumento, unidad por unidad, con un intervalo del 95 % (rearmonizada); cada una como media simple sobre la tierra o ponderada por dónde vive la gente (WorldPop 2024).')}</li>
            <li>{L('Census, SDG Atlas and GDP benchmarks, a common evaluation, executed validation and anomaly notebooks, a claims register that re-derives every number, and replication code.', 'Referencias del censo, del Atlas ODS y del PIB, una evaluación común, cuadernos ejecutados de validación y anomalías, un registro que re-deriva cada cifra y código de replicación.')}</li>
            <li>{L('A layer for AI tools: llms.txt, Markdown copies of the pages, a JSON API and a local MCP server.', 'Una capa para herramientas de IA: llms.txt, copias en Markdown de las páginas, una API JSON y un servidor MCP local.')}{' '}<a class={a} href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{L('AI & LLMs', 'IA y LLM')}</a></li>
          </ul>
          <div class="mt-4 flex flex-wrap gap-2">
            <a class="btn" href={link('explore', lang)}>{L('Explore the map', 'Explorar el mapa')}</a>
            <a class="btn" href={link('data', lang)}>{L('Download the data', 'Descargar los datos')}</a>
            <a class="btn" href={link('evaluation', lang)}>{L('The evaluation', 'La evaluación')}</a>
            <a class="btn" href={link('docs', lang)}>{L('Read the documentation', 'Leer la documentación')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('What night lights can and cannot tell', 'Qué pueden y qué no pueden decir las luces')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'Light at night tracks where people live, electrification and activity. It is not income or GDP. Levels compare places in one year; change is read within one era, because each series joins two instruments that do not match in Bolivia. Across that seam the evaluation recommends no dataset in this version.',
            'La luz nocturna sigue dónde vive la gente, la electrificación y la actividad. No es ingreso ni PIB. Los niveles comparan lugares en un año; el cambio se lee dentro de una era, porque cada serie une dos instrumentos que no coinciden en Bolivia. A través de esa costura la evaluación no recomienda ningún conjunto en esta versión.')}</p>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href={link('validation', lang)}>{L('Validation', 'Validación')}</a>
            <a class={a} href={link('docs', lang, `${DEFAULT_DS}/quality`)}>{L('Quality and limitations', 'Calidad y limitaciones')}</a>
            <a class={a} href={link('glossary', lang)}>{L('Glossary', 'Glosario')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('Who made it, and how to cite', 'Autoría y cómo citar')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'The datasets and this site are by Carlos Mendez (Nagoya University, QuaRCS-lab). Cite the dataset you use and its source.',
            'Los conjuntos de datos y este sitio son de Carlos Mendez (Universidad de Nagoya, QuaRCS-lab). Cite el conjunto de datos que use y su fuente.')}</p>
          <a class={`mt-2 inline-block text-[14px] ${a}`} href={link('cite', lang)}>{L('How to cite', 'Cómo citar')} →</a>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('Licences', 'Licencias')}</h2>
          <p class="mt-3 text-[15px] text-ink-2">{L(
            'Everything here is released under CC BY 4.0: the eight datasets, their documentation and the code (the data processing, this website and the MCP server). Share and adapt it for any purpose, with attribution. The sources keep their own terms; each dataset’s LICENSE document lists them.',
            'Todo se publica con licencia CC BY 4.0: los ocho conjuntos de datos, su documentación y el código (el procesamiento de los datos, este sitio web y el servidor MCP). Puede compartirlo y adaptarlo con cualquier fin, citando la autoría. Las fuentes conservan sus propios términos; el documento LICENSE de cada conjunto los detalla.')}</p>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
            <a class={a} href="https://github.com/quarcs-lab/ntl4bolivia/blob/main/LICENSE">{L('Legal code (LICENSE)', 'Texto legal (LICENSE)')}</a>
            <a class={a} href={link('docs', lang, `${DEFAULT_DS}/license`)}>{L('Licences of the sources', 'Licencias de las fuentes')}</a>
          </div>
        </section>

        <section class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('How the site is built', 'Cómo está hecho el sitio')}</h2>
          <ul class="mt-3 grid gap-2 text-[15px] text-ink-2 list-disc pl-5">
            <li>{L('The documentation pages are rendered from the datasets’ own Markdown at every build; nothing is rewritten by hand.', 'Las páginas de documentación se generan desde el Markdown de los conjuntos en cada compilación; nada se reescribe a mano.')}</li>
            <li>{L('Every published file is checked against its dataset’s SHA-256 sums, and the panels against each other (totals, links, intervals), before the site is built.', 'Cada archivo publicado se verifica contra las sumas SHA-256 de su conjunto, y los paneles entre sí (totales, enlaces, intervalos), antes de compilar el sitio.')}</li>
            <li>{L('Astro, Preact, MapLibre GL, Observable Plot, Pagefind and KaTeX. Fonts, maps and search are served from this site: no tracking, no third-party map tiles.', 'Astro, Preact, MapLibre GL, Observable Plot, Pagefind y KaTeX. Las fuentes, los mapas y la búsqueda se sirven desde este sitio: sin rastreo ni mapas de terceros.')}</li>
          </ul>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
            <a class={a} href={REPO}>{L('Source code and data on GitHub', 'Código y datos en GitHub')}</a>
            <a class={a} href={`${REPO}/issues`}>{L('Report a problem', 'Informar un problema')}</a>
            <a class={a} href={`${REPO}/tree/main/legacy`}>{L('Legacy packages (archive)', 'Paquetes anteriores (archivo)')}</a>
          </div>
          {built && <p class="mt-3 text-[12.5px] text-ink-3">{L('Data build', 'Compilación de datos')}: {built.slice(0, 10)}</p>}
        </section>
      </div>
    </div>
  );
}
