// GEE Apps: the Google Earth Engine apps, one per dataset: the four annual ones embedded one at a time (a dataset
// switch picks the app; ?ds= keeps the choice in the URL), and the two monthly ones (2.1) listed; then the daily app,
// a viewer of NASA's Black Marble nights, embedded (loaded when scrolled near). The apps live in gee-apps/
// (lib/geeApps.ts).
import { useEffect, useState } from 'preact/hooks';
import type { Lang } from '../lib/format';
import { DATASETS, isRH, type DatasetId } from '../lib/eras';
import { link } from '../lib/links';
import { geeAppUrl, geeScriptUrl, GEE_FOLDER, DAILY_APP, DAILY_CATALOG } from '../lib/geeApps';
import { DatasetSwitch, DatasetChip, DEFAULT_SEL, PageHead, syncSel, tr, urlDS } from './analysis';
import { MONTHLY, type MonthlyId } from '../lib/periods';

/** The app the page opens on: the reharmonized VIIRS-like one (the owner's choice, 2026-12-08). The rest of the site
 *  keeps its own default (DEFAULT_DS, the original VIIRS-like dataset); here a bare /gee-apps/ means this one, and
 *  another dataset is named in the URL (?ds=). */
const PAGE_DS: DatasetId = 'viirs-like-reharmonized';

/** The page's dataset. The page is rendered on the server (unlike the analysis pages, which are client-only), and
 *  hydration keeps the server's attributes: so the dataset in the URL is read once mounted, not in the first
 *  render, and until then (null) the app's frame stays empty, so that no app loads twice. */
function usePageDS(): [DatasetId | null, (d: DatasetId) => void] {
  const [ds, setDs] = useState<DatasetId | null>(null);
  useEffect(() => { setDs(urlDS(PAGE_DS)); }, []);
  useEffect(() => { if (ds) syncSel({ ds }, { ...DEFAULT_SEL, ds: PAGE_DS }); }, [ds]);
  return [ds, setDs];
}

const btn = 'inline-flex items-center gap-1.5 rounded-lg border border-white/15 px-3 py-1.5 text-[13px] text-ink-2 hover:text-ink hover:border-white/30';

export default function GeeAppsView({ lang, titles, mtitles }: { lang: Lang; titles: Record<DatasetId, string>; mtitles: Record<MonthlyId, string> }) {
  const t = tr(lang);
  const [picked, setDs] = usePageDS();
  const ds = picked ?? PAGE_DS;
  const cards: [string, string][] = [
    [t('The map', 'El mapa'),
      t('The dataset’s light images over the 343 units: any one year (2024 when the app opens) or the maximum over 1992–2024. An original dataset has the source’s image; a reharmonized dataset has two, the mean-link image (area statistics) and the PW-link image (people statistics).',
        'Las imágenes de luz del conjunto sobre las 343 unidades: cualquier año (2024 al abrir la app) o el máximo de 1992–2024. Un conjunto original tiene la imagen de la fuente; uno rearmonizado tiene dos, la imagen del enlace de la media (estadísticos de área) y la del enlace PW (estadísticos de población).')],
    [t('The rings', 'Los anillos'),
      t('Click a place: three rings of 1, 5 and 10 km around it. The chart gives, every year, the plain mean of the land pixels in each ring (permanent water and salt flats left out) or the PW mean, which weights each pixel by its WorldPop 2024 people. Only the part of a ring inside Bolivia counts.',
        'Haga clic en un lugar: tres anillos de 1, 5 y 10 km a su alrededor. El gráfico da, para cada año, la media simple de los píxeles de tierra de cada anillo (sin agua permanente ni salares) o la media ponderada, que pondera cada píxel por su población de WorldPop 2024. Solo cuenta la parte de un anillo dentro de Bolivia.')],
    [t('The dataset’s own numbers', 'Los números del propio conjunto'),
      t('The apps use the dataset’s images, masks, population weights, grid and reducers. Run over a municipality instead of a ring, they give the panel’s value: checked for eight units (three cities, a salt-flat unit, two on the lake shore, a border town and a large dim unit), every year, in all four datasets.',
        'Las apps usan las imágenes, máscaras, pesos de población, grilla y reductores del conjunto. Aplicadas a un municipio en vez de un anillo, dan el valor del panel: verificado en ocho unidades (tres ciudades, una de salar, dos a orillas del lago, una ciudad fronteriza y una unidad grande y tenue), todos los años, en los cuatro conjuntos.')],
    [t('Change within an era', 'Cambio dentro de una era'),
      t('In an original dataset the lines break at the seam (VIIRS-like 2011 → 2013, DMSP-like 2013 → 2014): read change within an era. A reharmonized dataset runs through the seam on one scale, with the link’s uncertainty; the common evaluation recommends no series for growth across it.',
        'En un conjunto original las líneas se cortan en la costura (VIIRS-like 2011 → 2013, DMSP-like 2013 → 2014): lea el cambio dentro de una era. Un conjunto rearmonizado cruza la costura en una sola escala, con la incertidumbre del enlace; la evaluación común no recomienda ninguna serie para el crecimiento a través de ella.')],
  ];
  return (
    <>
      <PageHead eyebrow="Google Earth Engine" title={t('GEE Apps', 'Apps GEE')}
        lead={t('Four Google Earth Engine apps, one per dataset. Each maps the dataset’s pixel images over Bolivia. Click a place and Earth Engine computes, on the fly, the dataset’s plain mean or PW mean in rings of 1, 5 and 10 km around it, every year 1992–2024.',
          'Cuatro apps de Google Earth Engine, una por conjunto de datos. Cada una muestra en el mapa las imágenes de píxeles del conjunto sobre Bolivia. Haga clic en un lugar y Earth Engine calcula al instante la media simple o la media ponderada del conjunto en anillos de 1, 5 y 10 km a su alrededor, para cada año 1992–2024.')}>
        <DatasetSwitch ds={ds} set={setDs} lang={lang} />
        <DatasetChip ds={ds} lang={lang} />
      </PageHead>

      <div class="card overflow-hidden">
        {picked
          ? <iframe key={picked} src={geeAppUrl(picked, lang)} title={`${t('Earth Engine app', 'App de Earth Engine')}: ${titles[picked]}`}
              class="block w-full border-0 h-[78vh] min-h-[560px] max-h-[900px] bg-[#0b1e22]" allow="fullscreen" />
          : <div class="h-[78vh] min-h-[560px] max-h-[900px] bg-[#0b1e22]" />}
      </div>
      <div class="mt-3 flex flex-wrap items-center gap-2">
        <a class={btn} href={geeAppUrl(ds, lang)} target="_blank" rel="noopener">{t('Open the app in its own tab', 'Abrir la app en su propia pestaña')} ↗</a>
        <a class={btn} href={geeScriptUrl(ds)}>{t('The app’s script', 'El script de la app')}</a>
        <a class={btn} href={link('data', lang, ds)}>{t('The dataset', 'El conjunto de datos')}: {titles[ds]}</a>
        <a class={btn} href={link(isRH(ds) ? 'methods' : 'evaluation', lang)}>{isRH(ds) ? t('How the links work', 'Cómo funcionan los enlaces') : t('Which dataset for what', 'Qué conjunto para qué')}</a>
      </div>
      <p class="mt-2 text-[12.5px] text-ink-3 max-w-[110ch]">
        {t('The app runs in Google Earth Engine: the map and the first chart take a few seconds, and each click a few more. The apps are made for a computer screen; on a phone, open one in its own tab. Below the chart, the app offers the series as a CSV file.',
          'La app corre en Google Earth Engine: el mapa y el primer gráfico tardan unos segundos, y cada clic unos más. Las apps están hechas para una pantalla de computadora; en un teléfono, abra una en su propia pestaña. Bajo el gráfico, la app ofrece la serie como archivo CSV.')}
      </p>

      <section class="mt-10">
        <h2 class="text-[22px] font-semibold tracking-tight">{t('How the apps work', 'Cómo funcionan las apps')}</h2>
        <div class="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
          {cards.map(([h, p]) => (
            <div class="card p-5">
              <h3 class="text-[15px] font-semibold">{h}</h3>
              <p class="mt-2 text-[13.5px] text-ink-2 leading-relaxed">{p}</p>
            </div>
          ))}
        </div>
      </section>

      <section class="mt-10">
        <h2 class="text-[22px] font-semibold tracking-tight">{t('The four annual apps', 'Las cuatro apps anuales')}</h2>
        <ul class="mt-4 grid grid-cols-1 gap-2 md:grid-cols-2">
          {DATASETS.map((d) => (
            <li class={`card px-4 py-3 flex flex-wrap items-center gap-x-3 gap-y-1.5 ${d === ds ? 'border-white/25' : ''}`}>
              <button type="button" class="text-[14.5px] font-medium text-ink hover:text-sand text-left" aria-pressed={d === ds}
                onClick={() => { setDs(d); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>{titles[d]}</button>
              <span class="font-mono text-[12px] text-ink-3">{d}</span>
              <span class="ml-auto flex gap-3 text-[13px]">
                <a class="text-sand hover:underline" href={geeAppUrl(d, lang)} target="_blank" rel="noopener">{t('App', 'App')} ↗</a>
                <a class="text-sand hover:underline" href={geeScriptUrl(d)}>{t('Script', 'Script')}</a>
              </span>
            </li>
          ))}
        </ul>
        <p class="mt-3 text-[12.5px] text-ink-3 max-w-[110ch]">
          {t('The four apps are one script with the dataset set at its top; the folder ', 'Las cuatro apps son un solo script con el conjunto fijado al inicio; la carpeta ')}
          <a class="text-sand hover:underline" href={GEE_FOLDER}>gee-apps/</a>
          {t(' holds it, the check against the panels, and how to run or publish an app in the Earth Engine Code Editor. Adapted from Jeff Howarth’s (Middlebury College) “lights change time neighborhood” app.',
            ' lo contiene, junto con la verificación frente a los paneles y cómo ejecutar o publicar una app en el Code Editor de Earth Engine. Adaptado de la app “lights change time neighborhood” de Jeff Howarth (Middlebury College).')}
        </p>
        <h2 class="mt-10 text-[22px] font-semibold tracking-tight">{t('The two monthly apps (2.1)', 'Las dos apps mensuales (2.1)')}</h2>
        <p class="mt-2 text-[13.5px] text-ink-2 max-w-[110ch]">{t('The monthly datasets’ apps map any month (April 1992 – December 2024) and, on a click, give the 12 months of the chosen year in the same three rings. The reharmonized app builds its era-1 images from the units’ links, as the panel does. Checked against the panels for eight units and nine months, both headline statistics.',
          'Las apps de los conjuntos mensuales muestran cualquier mes (abril de 1992 – diciembre de 2024) y, con un clic, dan los 12 meses del año elegido en los mismos tres anillos. La app rearmonizada construye sus imágenes de la era 1 con los enlaces de las unidades, como el panel. Verificadas frente a los paneles para ocho unidades y nueve meses, en los dos estadísticos principales.')}{' '}
          <a class="text-sand hover:underline" href={link('monthly', lang)}>{t('Monthly series', 'Series mensuales')} →</a></p>
        <ul class="mt-4 grid grid-cols-1 gap-2 md:grid-cols-2">
          {MONTHLY.map((d) => (
            <li class="card px-4 py-3 flex flex-wrap items-center gap-x-3 gap-y-1.5">
              <span class="text-[14.5px] font-medium text-ink">{mtitles[d]}</span>
              <span class="font-mono text-[12px] text-ink-3">{d}</span>
              <span class="ml-auto flex gap-3 text-[13px]">
                <a class="text-sand hover:underline" href={geeAppUrl(d, lang)} target="_blank" rel="noopener">{t('App', 'App')} ↗</a>
                <a class="text-sand hover:underline" href={geeScriptUrl(d)}>{t('Script', 'Script')}</a>
              </span>
            </li>
          ))}
        </ul>
      </section>

      <section class="mt-10 mb-12" id="daily">
        <h2 class="text-[22px] font-semibold tracking-tight">{t('The daily app: Black Marble, night by night', 'La app diaria: Black Marble, noche a noche')}</h2>
        <p class="mt-2 text-[13.5px] text-ink-2 max-w-[110ch]">
          {t('NASA’s Black Marble daily night lights (VNP46A2, Collection 2, in the Earth Engine catalog): one image per night since 19 January 2012, 15″ pixels (about 464 m), corrected for moonlight. Pick a window of dates, 1 to 24 months, and click a place: the chart gives, night by night, the mean light in the same three rings (six months compute in a few seconds, 24 months in about ten). The map shows the median of one month of the window, or one night: click a night on the chart, or step from night to night.',
            'Las luces nocturnas diarias Black Marble de la NASA (VNP46A2, Colección 2, en el catálogo de Earth Engine): una imagen por noche desde el 19 de enero de 2012, píxeles de 15″ (unos 464 m), corregida por la luz de la luna. Elija un periodo de fechas, de 1 a 24 meses, y haga clic en un lugar: el gráfico da, noche a noche, la luz media en los mismos tres anillos (seis meses se calculan en unos segundos, 24 meses en unos diez). El mapa muestra la mediana de un mes del periodo, o una noche: haga clic en una noche del gráfico o avance de noche en noche.')}
        </p>
        <div class="mt-4 card overflow-hidden">
          <iframe src={geeAppUrl(DAILY_APP, lang)} loading="lazy" title={`${t('Earth Engine app', 'App de Earth Engine')}: Black Marble`}
            class="block w-full border-0 h-[78vh] min-h-[560px] max-h-[900px] bg-[#0b1e22]" allow="fullscreen" />
        </div>
        <div class="mt-3 flex flex-wrap items-center gap-2">
          <a class={btn} href={geeAppUrl(DAILY_APP, lang)} target="_blank" rel="noopener">{t('Open the app in its own tab', 'Abrir la app en su propia pestaña')} ↗</a>
          <a class={btn} href={geeScriptUrl(DAILY_APP)}>{t('The app’s script', 'El script de la app')}</a>
          <a class={btn} href={DAILY_CATALOG} target="_blank" rel="noopener">{t('The source in the Earth Engine catalog', 'La fuente en el catálogo de Earth Engine')} ↗</a>
        </div>
        <p class="mt-2 text-[12.5px] text-ink-3 max-w-[110ch]">
          {t('A viewer, not a dataset: Black Marble is NASA’s own processing of VIIRS, and its values do not match the VIIRS-like datasets. A single night is noisy. Clouds leave gaps, most in December–March: the app opens on the gap-filled nights, where a pixel without a good retrieval repeats its latest good night; the good-quality option shows a ring’s night only when at least half of its pixels have a good-quality retrieval, so cloudy nights leave gaps. Fires add light in August–October.',
            'Un visor, no un conjunto de datos: Black Marble es el procesamiento propio de VIIRS de la NASA, y sus valores no coinciden con los conjuntos VIIRS-like. Una sola noche es ruidosa. Las nubes dejan huecos, sobre todo de diciembre a marzo: la app abre con los huecos rellenados, donde un píxel sin una medición buena repite su última noche buena; la opción de buena calidad muestra la noche de un anillo solo si al menos la mitad de sus píxeles tienen una medición de buena calidad, así que las noches nubladas dejan huecos. Los incendios añaden luz de agosto a octubre.')}
        </p>
      </section>
    </>
  );
}
