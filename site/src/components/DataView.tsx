// Downloads: one page per dataset, the shared files (with the source rasters and the evaluation), the replication
// kit, and the catalogue index. Every file comes from catalog.json (sizes and SHA-256 computed by the build); the
// code snippets read the files straight from this site.
import { useState } from 'preact/hooks';
import { bytes, int, type Lang } from '../lib/format';
import { asset, link, linkQ } from '../lib/links';
import { SERIES } from '../lib/palette';
import { DATASETS, DEFAULT_DS, KINDS, SERIES_KEYS, dsOf, isRH, seriesOf, type DatasetId } from '../lib/eras';
import type { DatasetMeta } from '../lib/data';
import { t } from '../i18n/ui';
import { REPO } from './Footer';
import { MONTHLY, isMRH, type MonthlyDatasetMeta, type MonthlyId } from '../lib/periods';
import { GDO, GEO4BOLIVIA_BREAKS, GEO4BOLIVIA_DOCS, gdoArticles, gdoSnippet } from '../lib/gdo';

export type Entry = { path: string; ds: string; group: string; format: string; bytes: number; sha256: string; rows: number | null; cols: number | null; title: { en: string; es: string } };
export type DataPageId = DatasetId | MonthlyId | 'shared' | 'replication' | 'index';
type Bi = { en: string; es: string };
type Props = { lang: Lang; page: DataPageId; files: Entry[]; siteUrl: string; meta?: DatasetMeta; recs?: string[]; titles: Record<DatasetId, string>;
  /** a monthly dataset's page: its metadata (monthly.json); the index and the menu: the monthly titles */
  mmeta?: MonthlyDatasetMeta; mtitles?: Record<MonthlyId, string>;
  /** the index page: files and bytes per catalogue group, and the number of files */
  counts?: Record<string, { n: number; bytes: number }>; total?: number };

const DS_GROUPS: [string, Bi, Bi][] = [
  ['data', { en: 'The panel', es: 'El panel' }, { en: 'One row per municipality and year (343 × 33 = 11,319 rows) with one column per statistic, as CSV and as a labelled Stata file; the same statistics for the nine departments and Bolivia (aggregates.csv); the variable dictionary and codebook.', es: 'Una fila por municipio y año (343 × 33 = 11.319 filas) con una columna por estadístico, en CSV y en un archivo de Stata con etiquetas; los mismos estadísticos para los nueve departamentos y Bolivia (aggregates.csv); el diccionario de variables y el libro de códigos.' }],
  ['maps', { en: 'Wide, ready to map', es: 'Ancho, listo para mapear' }, { en: 'One row per municipality, one column per year of the two evaluated statistics (the mean and the PW mean), joined to the boundaries. Open it in QGIS, ArcGIS or geopandas and colour by any year; the panel has every other statistic.', es: 'Una fila por municipio, una columna por año de los dos estadísticos evaluados (la media y la media ponderada), unida a los límites. Ábralo en QGIS, ArcGIS o geopandas y coloree por cualquier año; el panel tiene todos los demás estadísticos.' }],
  ['rasters', { en: 'Reharmonized rasters', es: 'Ráster rearmonizados' }, { en: 'The reharmonized pixel values of each year, on the source’s grid (float64 Cloud-Optimized GeoTIFF, NaN outside the units), as two images: era 1 linked by the plain mean’s link (the area statistics) and by the PW mean’s link (the people statistics). Reduced over the units they give the panel exactly.', es: 'Los valores rearmonizados por píxel de cada año, en la grilla de la fuente (GeoTIFF optimizado para la nube, float64, NaN fuera de las unidades), en dos imágenes: la era 1 enlazada con el enlace de la media simple (los estadísticos de área) y con el de la media ponderada (los de población). Agregados por unidad dan el panel exactamente.' }],
  ['notebooks', { en: 'Executed notebooks', es: 'Cuadernos ejecutados' }, { en: 'For each evaluated statistic, the validation (census, Atlas, GDP, the seam by fifth) and the space-time anomaly screen; and an overview of every statistic. As run for this release.', es: 'Para cada estadístico evaluado, la validación (censo, Atlas, PIB, la costura por quinto) y la búsqueda de anomalías espacio-temporales; y un panorama de todos los estadísticos. Tal como se ejecutaron para esta versión.' }],
  ['validation', { en: 'Validation files', es: 'Archivos de validación' }, { en: 'The anomaly flags, the notebook results as JSON, and every number of the documents, machine-readable.', es: 'Las señales de anomalía, los resultados de los cuadernos en JSON y cada cifra de los documentos, legible por máquina.' }],
  ['docs', { en: 'Documentation (Markdown)', es: 'Documentación (Markdown)' }, { en: 'The dataset’s documents as in the repository. They are also rendered under Docs.', es: 'Los documentos del conjunto tal como están en el repositorio. También se muestran en Documentación.' }],
  ['license', { en: 'Licence, citation and checksums', es: 'Licencia, cita y sumas de verificación' }, { en: 'CC BY 4.0. SHA256SUMS lists every file of the dataset.', es: 'CC BY 4.0. SHA256SUMS lista cada archivo del conjunto.' }],
];
const SHARED_GROUPS: [string, string, Bi, Bi][] = [
  ['shared', 'units', { en: 'Units and fifths', es: 'Unidades y quintos' }, { en: 'The 343 units with their keys, department, area and brightness fifth; the shared variable dictionary.', es: 'Las 343 unidades con sus claves, departamento, área y quinto de brillo; el diccionario de variables común.' }],
  ['shared', 'benchmarks', { en: 'Benchmarks', es: 'Referencias' }, { en: 'Census (population, electricity, assets), the SDSN municipal Atlas and department GDP, keyed by the same identifiers.', es: 'Censo (población, electricidad, bienes), el Atlas municipal de SDSN y el PIB departamental, con los mismos identificadores.' }],
  ['shared', 'maps', { en: 'Boundaries', es: 'Límites' }, { en: 'The 343 units (SDSN Bolivia 2025) as GeoPackage, GeoJSON and Shapefile.', es: 'Las 343 unidades (SDSN Bolivia 2025) en GeoPackage, GeoJSON y Shapefile.' }],
  ['shared', 'rasters', { en: 'Shared rasters', es: 'Ráster comunes' }, { en: 'On each series’ grid: the unit labels (Earth Engine’s assignment and the exact one), the water and salt shares, and the people per light pixel (WorldPop 2024).', es: 'En la grilla de cada serie: las etiquetas de unidad (la asignación de Earth Engine y la exacta), las proporciones de agua y salar, y las personas por píxel de luz (WorldPop 2024).' }],
  ['shared', 'membership', { en: 'Pixel membership', es: 'Pertenencia de píxeles' }, { en: 'Where Earth Engine’s assignment of edge pixels differs from an exact point-in-polygon test.', es: 'Dónde la asignación de píxeles de borde de Earth Engine difiere de una prueba exacta de punto en polígono.' }],
  ['sources', '', { en: 'Source rasters', es: 'Ráster de las fuentes' }, { en: 'The two light series cropped to Bolivia on their own grids, values unchanged: the inputs of every dataset.', es: 'Las dos series de luz recortadas a Bolivia en sus propias grillas, sin cambiar sus valores: los insumos de cada conjunto.' }],
  ['evaluation', '', { en: 'The evaluation', es: 'La evaluación' }, { en: 'The criteria (frozen before the run, with their lock), the code, the scorecard, the recommendation and every result.', es: 'Los criterios (congelados antes de ejecutar, con su candado), el código, la tabla de resultados, la recomendación y cada resultado.' }],
  ['shared', 'ee_exports', { en: 'Earth Engine cache', es: 'Caché de Earth Engine' }, { en: 'The result of every Earth Engine reduction, so that everything downstream rebuilds without credentials.', es: 'El resultado de cada reducción de Earth Engine, para que todo lo posterior se reconstruya sin credenciales.' }],
];
const COLAB = `${REPO.replace('https://github.com/', 'https://colab.research.google.com/github/')}/blob/main/notebooks/`;
const NOTEBOOKS: [string, string, string][] = [
  ['01_quickstart_python.ipynb', 'Python quick-start', 'Inicio rápido en Python'], ['02_maps_geopandas.ipynb', 'Maps with geopandas', 'Mapas con geopandas'],
  ['03_compare_series.ipynb', 'Compare the two series', 'Comparar las dos series'], ['04_quickstart_r.ipynb', 'R quick-start', 'Inicio rápido en R'],
  ['05_zonal_statistics.ipynb', 'Zonal statistics with rasterio', 'Estadísticas zonales con rasterio'],
  ['06_monthly_python.ipynb', 'Monthly data in Python', 'Datos mensuales en Python'],
];
const pre = 'mt-2 text-[12.5px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]';

function Copy({ text, label, done }: { text: string; label: string; done: string }) {
  const [ok, setOk] = useState(false);
  return <button class="btn !py-1 !px-2 text-[12px]" onClick={async () => { try { await navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1400); } catch {} }}>{ok ? done : label}</button>;
}
const name = (f: Entry) => f.path.split('/').pop()!;
const dot = (d: DatasetId) => <span class="w-2.5 h-2.5 rounded-full shrink-0 inline-block" style={{ background: SERIES[seriesOf(d)], opacity: isRH(d) ? 1 : 0.55 }} />;

function FileRow({ f, lang }: { f: Entry; lang: Lang }) {
  return (
    <li class="flex items-center gap-3 py-1.5 border-t border-white/[.05] min-w-0">
      <a class="text-[13.5px] text-ink hover:text-sand truncate" href={asset(`data/${f.path}`)} title={f.title[lang]}>{name(f)}</a>
      <span class="hidden sm:inline text-[12px] text-ink-3 truncate">{f.title[lang] !== name(f) ? f.title[lang] : ''}</span>
      <span class="ml-auto text-[12px] text-ink-3 num whitespace-nowrap" title={`sha256 ${f.sha256}`}>{f.rows ? `${int(f.rows, lang)}${f.cols ? ` × ${f.cols}` : ` ${lang === 'es' ? 'filas' : 'rows'}`} · ` : ''}{bytes(f.bytes, lang)}</span>
    </li>
  );
}
function YearChips({ files, lang }: { files: Entry[]; lang: Lang }) {
  return (
    <div class="mt-2.5 grid grid-cols-[repeat(auto-fill,minmax(58px,1fr))] gap-1.5" role="list" aria-label={lang === 'es' ? 'Un archivo por año' : 'One file per year'}>
      {files.map((f) => <a role="listitem" class="chip num justify-center hover:border-white/30" href={asset(`data/${f.path}`)} title={`${name(f)} · ${bytes(f.bytes, lang)} · sha256 ${f.sha256.slice(0, 10)}…`}>{f.path.match(/(\d{4})\.tif$/)?.[1] ?? name(f)}</a>)}
    </div>
  );
}

/** The dataset in GDO-Bolivia (src/lib/gdo.ts): its id there, its page and its data folder; geo4bolivia loads it. */
function GdoCard({ lang, ds }: { lang: Lang; ds: DatasetId | MonthlyId }) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const g = GDO[ds];
  return (
    <div class="card p-5">
      <h2 class="text-[16px] font-semibold">{L('Also in GDO-Bolivia', 'También en GDO-Bolivia')}</h2>
      <p class="mt-2 text-[13.5px] text-ink-2">{L('This dataset is also in the GeoDevelopment Observatory of Bolivia (GDO-Bolivia) as ', 'Este conjunto también está en el Observatorio de GeoDesarrollo de Bolivia (GDO-Bolivia) como ')}<code class="text-ink">{g.id}</code>
        {L(', on the same 343 units, with every statistic and NTL4Bolivia’s own department and country values. Its Python package, geo4bolivia, loads it by that id (the geo4bolivia tab) and warns when a comparison crosses a break of the series: the tab’s two periods straddle the January 2017 step.',
          ', en las mismas 343 unidades, con todos los estadísticos y los valores propios de NTL4Bolivia para los departamentos y el país. Su paquete de Python, geo4bolivia, lo carga con ese identificador (la pestaña geo4bolivia) y advierte cuando una comparación cruza un quiebre de la serie: los dos periodos de la pestaña quedan a ambos lados del salto de enero de 2017.')}</p>
      <div class="mt-3 grid gap-1.5">
        <a class="btn !justify-between !text-[13px] w-full" href={`${g.page}${es ? '?lang=es' : ''}`}>{L('Its page in GDO-Bolivia', 'Su página en GDO-Bolivia')}<span class="text-ink-3">↗</span></a>
        <a class="btn !justify-between !text-[13px] w-full" href={g.data}>{L('Its data folder on GitHub', 'Su carpeta de datos en GitHub')}<span class="text-ink-3">↗</span></a>
      </div>
      <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[13px]">
        <a class="text-sand hover:underline" href={GEO4BOLIVIA_DOCS} hreflang={es ? 'en' : undefined}>{L('geo4bolivia documentation', 'Documentación de geo4bolivia')}</a>
        <a class="text-sand hover:underline" href={GEO4BOLIVIA_BREAKS} hreflang={es ? 'en' : undefined}>{L('Breaks and monthly data', 'Quiebres y datos mensuales')}</a>
      </div>
      <p class="mt-3 text-[13px] text-ink-3">{L('Articles on using and analysing it with geo4bolivia:', 'Artículos para usarlo y analizarlo con geo4bolivia:')}</p>
      <div class="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-[13px]">
        {gdoArticles(ds).map((a) => <a class="text-sand hover:underline" href={a.url} hreflang={es ? 'en' : undefined}>{L(a.en, a.es)}</a>)}
      </div>
    </div>
  );
}

function Nav({ lang, page, titles, mtitles }: { lang: Lang; page: DataPageId; titles: Record<DatasetId, string>; mtitles?: Record<MonthlyId, string> }) {
  const s = t(lang), es = lang === 'es';
  const pill = (href: string, label: any, on: boolean, title?: string) => (
    <a href={href} aria-current={on ? 'page' : undefined} title={title} class="px-2.5 py-1.5 rounded-lg text-[12.5px] whitespace-nowrap inline-flex items-center gap-1.5" style={on ? { background: '#1b3c42', color: '#f2f7f6' } : { color: '#a9bebb' }}>{label}</a>);
  return (
    <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
      <a class="eyebrow hover:text-ink" href={link('data', lang, 'index')}>{s.nav.data}</a>
      {SERIES_KEYS.map((sk) => (
        <div class="seg flex-wrap" role="group" aria-label={s.ds[sk]}>
          <span class="px-2 text-[12px] text-ink-3 inline-flex items-center gap-1.5">{dot(dsOf(sk, 'original'))}{s.ds[sk]}</span>
          {DATASETS.filter((d) => seriesOf(d) === sk).map((d) => pill(link('data', lang, d), s.kind[isRH(d) ? 'reharmonized' : 'original'], page === d, titles[d]))}
        </div>
      ))}
      <div class="seg flex-wrap" role="group" aria-label={es ? 'VIIRS-like mensual' : 'VIIRS-like monthly'}>
        <span class="px-2 text-[12px] text-ink-3 inline-flex items-center gap-1.5">{dot('viirs-like-original')}{es ? 'VIIRS-like mensual' : 'VIIRS-like monthly'}</span>
        {MONTHLY.map((d) => pill(link('data', lang, d), s.kind[isMRH(d) ? 'reharmonized' : 'original'], page === d, mtitles?.[d]))}
      </div>
      <div class="seg">{pill(link('data', lang, 'shared'), es ? 'Archivos comunes' : 'Shared files', page === 'shared')}{pill(link('data', lang, 'replication'), es ? 'Replicación' : 'Replication', page === 'replication')}</div>
    </div>
  );
}

export default function DataView(props: Props) {
  const { lang, page, titles } = props;
  return (
    <div class="pt-8">
      <Nav lang={lang} page={page} titles={titles} mtitles={props.mtitles} />
      {page === 'index' ? <IndexView {...props} /> : page === 'shared' ? <SharedView {...props} /> : page === 'replication' ? <KitView {...props} />
        : props.mmeta ? <MonthlyDatasetView {...props} /> : <DatasetView {...props} />}
    </div>
  );
}

function IndexView({ lang, counts = {}, total = 0, titles, mtitles }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = t(lang);
  const size = (ds: string) => counts[ds]?.bytes ?? 0;
  return (
    <>
      <h1 class="mt-4 text-[34px] font-semibold tracking-tight">{L('Download the data', 'Descargar los datos')}</h1>
      <p class="mt-2 text-ink-2 max-w-[80ch]">{L(`Six datasets of Bolivia’s 343 municipalities, 1992–2024 (four annual, two monthly), each with many zonal statistics, their shared files and the evaluation: ${int(total, lang)} files, each with its SHA-256 checksum, all CC BY 4.0. Not sure which dataset? `, `Seis conjuntos de datos de los 343 municipios de Bolivia, 1992–2024 (cuatro anuales, dos mensuales), cada uno con muchos estadísticos zonales, sus archivos comunes y la evaluación: ${int(total, lang)} archivos, cada uno con su suma SHA-256, todos CC BY 4.0. ¿No sabe qué conjunto? `)}
        <a class="text-sand hover:underline" href={link('which', lang)}>{s.which}</a></p>
      <div class="mt-6 grid grid-cols-1 gap-4 md:grid-cols-2">
        {SERIES_KEYS.map((sk) => (
          <div class="card p-5">
            <h2 class="text-[18px] font-semibold flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[sk] }} />{s.dsLong[sk]}</h2>
            <ul class="mt-3 grid gap-2">
              {KINDS.map((k) => {
                const d = dsOf(sk, k);
                return (
                  <li><a href={link('data', lang, d)} class="flex items-center gap-3 rounded-lg px-3 py-2 hover:bg-surface-2">
                    {dot(d)}<span class="min-w-0"><span class="block text-[14.5px]">{titles[d]}</span><span class="block font-mono text-[11.5px] text-ink-3">{d}</span></span>
                    <span class="ml-auto text-[12px] text-ink-3 num whitespace-nowrap">{counts[d]?.n ?? 0} {L('files', 'archivos')} · {bytes(size(d), lang)}</span></a></li>
                );
              })}
            </ul>
          </div>
        ))}
        <div class="card p-5 md:col-span-2">
          <h2 class="text-[18px] font-semibold flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES['viirs-like'] }} />{L('VIIRS-like monthly (new in 2.1): every month, April 1992 – December 2024', 'VIIRS-like mensual (nuevo en 2.1): cada mes, abril de 1992 – diciembre de 2024')}</h2>
          <ul class="mt-3 grid gap-2 md:grid-cols-2">
            {MONTHLY.map((d) => (
              <li><a href={link('data', lang, d)} class="flex items-center gap-3 rounded-lg px-3 py-2 hover:bg-surface-2">
                {dot(isMRH(d) ? 'viirs-like-reharmonized' : 'viirs-like-original')}<span class="min-w-0"><span class="block text-[14.5px]">{mtitles?.[d] ?? d}</span><span class="block font-mono text-[11.5px] text-ink-3">{d}</span></span>
                <span class="ml-auto text-[12px] text-ink-3 num whitespace-nowrap">{counts[d]?.n ?? 0} {L('files', 'archivos')} · {bytes(size(d), lang)}</span></a></li>
            ))}
          </ul>
          <p class="mt-2 text-[13px] text-ink-3">{L('Seasons and short shocks, with flags for clouds, fires and repeated months; not evaluated against benchmarks.', 'Estaciones y choques breves, con banderas de nubes, incendios y meses repetidos; no evaluados contra referencias.')}{' '}
            <a class="text-sand hover:underline" href={link('monthly', lang)}>{s.nav.monthly} →</a></p>
        </div>
      </div>
      <div class="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
        <a class="card p-5 hover:border-white/25" href={link('data', lang, 'shared')}><h2 class="text-[16px] font-semibold">{L('Shared files', 'Archivos comunes')}</h2>
          <p class="mt-1 text-[13.5px] text-ink-2">{L('Units, fifths, boundaries, benchmarks, the source rasters and the evaluation.', 'Unidades, quintos, límites, referencias, los ráster de las fuentes y la evaluación.')}</p></a>
        <a class="card p-5 hover:border-white/25" href={link('data', lang, 'replication')}><h2 class="text-[16px] font-semibold">{L('Replication', 'Replicación')}</h2>
          <p class="mt-1 text-[13.5px] text-ink-2">{L('Rebuild all six datasets and compare every output with the published checksums.', 'Reconstruya los seis conjuntos y compare cada salida con las sumas publicadas.')}</p></a>
        <a class="card p-5 hover:border-white/25" href={link('ai', lang)} hreflang={es ? 'en' : undefined}><h2 class="text-[16px] font-semibold">{L('JSON API and MCP server', 'API JSON y servidor MCP')}</h2>
          <p class="mt-1 text-[13.5px] text-ink-2">{L('The same data for programs and AI tools.', 'Los mismos datos para programas y herramientas de IA.')}</p></a>
      </div>
    </>
  );
}

function DatasetView({ lang, page, files, siteUrl, meta, recs }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = t(lang);
  const ds = page as DatasetId, m = meta!;
  const rh = isRH(ds);
  const mine = files.filter((f) => f.ds === ds);
  const total = mine.reduce((a, f) => a + f.bytes, 0);
  const U = `${siteUrl.replace(/\/?$/, '/')}data/${ds}`;
  // the two evaluated statistics' columns (reharmonized ones carry _rh), for the code snippets
  const v = m.vars.ntl_mean?.col ?? 'ntl_mean', vp = m.vars.ntl_pw?.col ?? 'ntl_pw';
  const quick = ['data/panel.csv', 'data/panel.dta', 'data/aggregates.csv', 'data/variables.csv', ...(rh ? ['data/links.csv'] : [])].map((p) => mine.find((f) => f.path === `${ds}/${p}`)).filter(Boolean) as Entry[];
  const [tab, setTab] = useState<'py' | 'r' | 'stata' | 'geo' | 'rio' | 'g4b'>('py');
  const code: Record<string, string> = {
    py: `import pandas as pd\n\nurl = "${U}/data/panel.csv"\ndf = pd.read_csv(url, dtype={"geo_id": str, "ine_mun_id": str})\n# 343 units x 33 years = 11,319 rows, one column per statistic;\n# ine_mun_id keeps its leading zero (data/variables.csv lists every column)\nla_paz = df[df.ine_mun_id == "020101"][["year", "era", "${v}", "${vp}"${rh ? `, "${v}_lo", "${v}_hi"` : ''}]]`,
    r: `library(readr)\n\ndf <- read_csv("${U}/data/panel.csv",\n  col_types = cols(geo_id = col_character(), ine_mun_id = col_character()))\nsubset(df, ine_mun_id == "020101", select = c(year, era, ${v}, ${vp}))`,
    stata: `use "${U}/data/panel.dta", clear\nsummarize ${v} ${vp} if year == 2024\n* change is read within one era: era == 1 or era == 2`,
    geo: `import geopandas as gpd\n\ng = gpd.read_file("${U}/maps/${m.stem}_wide.gpkg")\ng.plot(column="${v}_2024", scheme="quantiles", k=7, legend=True)`,
    rio: `import rasterio\n\n# two images: mean/ (area statistics) and pw/ (people statistics)\nurl = "${U}/rasters/mean/${m.stem}_mean_2024.tif"\nwith rasterio.open(url) as src:  # Cloud-Optimized GeoTIFF, read over HTTP\n    x = src.read(1)               # NaN outside the 343 units\nprint(src.crs, src.res)`,
    // the same dataset in GDO-Bolivia, through its package (src/lib/gdo.ts)
    g4b: gdoSnippet(ds),
  };
  const tabs = (rh ? ['py', 'r', 'stata', 'geo', 'rio', 'g4b'] : ['py', 'r', 'stata', 'geo', 'g4b']) as ('py' | 'r' | 'stata' | 'geo' | 'rio' | 'g4b')[];
  const tabName: Record<string, string> = { py: 'Python', r: 'R', stata: 'Stata', geo: 'geopandas', rio: 'rasterio', g4b: 'geo4bolivia' };
  // one GeoLibre project per evaluated statistic (scripts/geolibre.mjs): era 2's first full year and 2024, side by side
  const geolibre = (fam: 'mean' | 'pw') => `https://web.geolibre.app/?url=${encodeURIComponent(`${siteUrl.replace(/\/?$/, '/')}geolibre/${ds}.${fam}${es ? '.es' : ''}.geolibre.json`)}&welcome=0`;
  const y0 = seriesOf(ds) === 'viirs-like' ? 2013 : 2014;
  return (
    <>
      <div class="mt-5 flex items-center gap-2">{dot(ds)}<span class="font-mono text-[13px] text-ink-3">{ds}</span></div>
      <h1 class="mt-1 text-[34px] font-semibold tracking-tight">{m.title[lang]}</h1>
      <p class="mt-2 text-ink-2 max-w-[85ch]">{L('Version', 'Versión')} {m.version} · CC BY 4.0 · {m.stats.length} {L('statistics', 'estadísticos')} ({L('evaluated', 'evaluados')}: <code class="text-ink">ntl_mean</code>, <code class="text-ink">ntl_pw</code>) · {mine.length} {L('files', 'archivos')}, {bytes(total, lang)}. {L('Every file carries its SHA-256 checksum.', 'Cada archivo lleva su suma SHA-256.')}</p>
      <div class="mt-3 flex flex-wrap gap-1.5">{recs && recs.length ? recs.map((r) => <span class="chip !text-sand !border-sand/40">★ {r}</span>)
        : <span class="chip !text-ink-3">{L('Not recommended for any purpose by the evaluation', 'La evaluación no lo recomienda para ningún propósito')}</span>}</div>
      <ul class="mt-3 grid gap-1 text-[14px] text-ink-2 max-w-[85ch] list-disc pl-5" lang="en">{m.fitness.bullets.map((b) => <li>{b.replace(/`/g, '')}</li>)}</ul>

      <section class="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_400px] items-start">
        <div class="grid grid-cols-1 gap-4 min-w-0">
          <div class="card p-5">
            <h2 class="text-[17px] font-semibold">{L('Quick download', 'Descarga rápida')}</h2>
            <div class="mt-3 flex flex-wrap gap-2">{quick.map((f) => <a class="btn" href={asset(`data/${f.path}`)}>{name(f)} <span class="text-ink-3 text-[12px]">{bytes(f.bytes, lang)}</span></a>)}</div>
            <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[13.5px]">
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/data-guide`)}>{L('Data guide', 'Guía de datos')}</a>
              <a class="text-sand hover:underline" href={linkQ('dictionary', lang, `ds=${ds}`)}>{L('Data dictionary', 'Diccionario de datos')}</a>
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/quality`)}>{L('Quality and limitations', 'Calidad y limitaciones')}</a>
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/readme`)}>README</a>
              <a class="text-sand hover:underline" href={`${link('explore', lang)}${ds === DEFAULT_DS ? '' : `?ds=${ds}`}`}>{L('See it on the map', 'Verlo en el mapa')}</a>
              <a class="text-sand hover:underline" href={`${link('methods', lang)}#statistics`}>{L('The statistics', 'Los estadísticos')}</a>
            </div>
          </div>
          {DS_GROUPS.map(([g, title, desc]) => {
            const rows = mine.filter((f) => f.group === g);
            if (!rows.length) return null;
            return (
              <div class="card p-5">
                <h2 class="text-[17px] font-semibold">{title[lang]}</h2>
                <p class="text-[13.5px] text-ink-2 mt-1">{desc[lang]}</p>
                {g === 'rasters' ? <>
                  {(['mean', 'pw'] as const).map((fam) => {
                    const r = rows.filter((f) => f.path.includes(`/rasters/${fam}/`) && f.path.endsWith('.tif'));
                    return r.length ? <div class="mt-3"><div class="text-[13px] font-semibold">{fam === 'pw' ? L('PW-link image: the people statistics', 'Imagen del enlace ponderado: los estadísticos de población') : L('Mean-link image: the area statistics', 'Imagen del enlace de la media: los estadísticos de área')}</div><YearChips files={r} lang={lang} /></div> : null;
                  })}
                  <ul class="mt-2">{rows.filter((f) => !f.path.endsWith('.tif')).map((f) => <FileRow f={f} lang={lang} />)}</ul>
                </> : <ul class="mt-2">{rows.map((f) => <FileRow f={f} lang={lang} />)}</ul>}
              </div>
            );
          })}
          {!rh && <p class="text-[13px] text-ink-3">{L('The source rasters this dataset is built from are on the shared page.', 'Los ráster de la fuente con los que se construye este conjunto están en la página de archivos comunes.')}{' '}
            <a class="text-sand hover:underline" href={`${link('data', lang, 'shared')}#sources`}>{L('Source rasters', 'Ráster de las fuentes')}</a></p>}
        </div>
        <aside class="grid grid-cols-1 gap-4 min-w-0">
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Read it from this site', 'Leerlo desde este sitio')}</h2>
            <div class="mt-3 seg flex-wrap" role="tablist">{tabs.map((k) => <button role="tab" aria-pressed={tab === k} onClick={() => setTab(k)}>{tabName[k]}</button>)}</div>
            <pre class={pre}><code>{code[tab]}</code></pre>
            <div class="mt-2 flex justify-end"><Copy text={code[tab]} label={L('Copy', 'Copiar')} done={L('Copied', 'Copiado')} /></div>
            <div class="eyebrow mt-3 mb-1.5">Google Colab</div>
            <div class="grid gap-1.5">{NOTEBOOKS.map(([f, en, esl]) => <a class="btn !justify-between !text-[13px]" href={`${COLAB}${f}`}>{es ? esl : en}<span class="text-ink-3">↗</span></a>)}
              <a class="btn !justify-between !text-[13px]" href={`${link('learn', lang)}#geometrics`}>{L('Spatial analysis with geometrics: 9 notebooks', 'Análisis espacial con geometrics: 9 cuadernos (EN)')}<span class="text-ink-3">→</span></a></div>
            <div class="eyebrow mt-3 mb-1.5">GeoLibre</div>
            <div class="grid gap-1.5">{(['mean', 'pw'] as const).map((fam) => (
              <a class="btn !justify-between !text-[13px] w-full" href={geolibre(fam)}>{fam === 'pw' ? L('The PW mean', 'La media ponderada') : L('The plain mean', 'La media simple')}, {y0} | 2024<span class="text-ink-3">↗</span></a>))}</div>
            <div class="eyebrow mt-3 mb-1.5">{L('For programs and AI tools', 'Para programas y herramientas de IA')}</div>
            <div class="flex flex-wrap gap-x-4 gap-y-1 text-[13px]">
              <a class="text-sand hover:underline" href={asset(`api/v2/datasets/${ds}.json`)}>JSON</a>
              <a class="text-sand hover:underline" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{s.nav.ai}</a>
            </div>
          </div>
          <GdoCard lang={lang} ds={ds} />
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Limitations', 'Limitaciones')}</h2>
            <ul class="mt-2 grid gap-1 text-[13.5px]">{m.limits.map((x) => <li><a class="text-ink-2 hover:text-ink" href={`${link('docs', lang, `${ds}/quality`)}#${x.code}`}><span class="font-mono text-sand mr-2">{x.code}</span><span lang="en">{x.title}</span></a></li>)}</ul>
          </div>
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Cite', 'Citar')}</h2>
            <p class="mt-2 text-[13.5px] text-ink-2">{m.cite} License CC BY 4.0.</p>
            <a class="mt-2 inline-block text-[13px] text-sand hover:underline" href={link('cite', lang)}>BibTeX →</a>
          </div>
        </aside>
      </section>
    </>
  );
}

function SharedView({ lang, files }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const mine = files.filter((f) => ['shared', 'sources', 'evaluation'].includes(f.ds));
  return (
    <>
      <h1 class="mt-4 text-[34px] font-semibold tracking-tight">{L('Files shared by the datasets', 'Archivos comunes a los conjuntos')}</h1>
      <p class="mt-2 text-ink-2 max-w-[80ch]">{L(`The units, the masks and weights, the benchmarks, the source rasters and the evaluation are the same for every dataset, so they are published once. ${int(mine.length, lang)} files, ${bytes(mine.reduce((a, f) => a + f.bytes, 0), lang)}; each carries its SHA-256 checksum.`,
        `Las unidades, las máscaras y los pesos, las referencias, los ráster de las fuentes y la evaluación son los mismos para cada conjunto, así que se publican una sola vez. ${int(mine.length, lang)} archivos, ${bytes(mine.reduce((a, f) => a + f.bytes, 0), lang)}; cada uno lleva su suma SHA-256.`)}{' '}
        <a class="text-sand hover:underline" href={link('docs', lang, 'shared/readme')}>README</a></p>
      <div class="mt-6 grid grid-cols-1 gap-4">
        {SHARED_GROUPS.map(([ds, g, title, desc]) => {
          const rows = mine.filter((f) => f.ds === ds && (!g || f.group === g || (ds === 'sources' && f.path.endsWith('.tif'))));
          const tifs = rows.filter((f) => f.path.endsWith('.tif'));
          if (!rows.length) return null;
          const id = ds === 'shared' ? g : ds;
          return (
            <div id={id} class="card p-5 scroll-mt-24">
              <h2 class="text-[17px] font-semibold">{title[lang]}</h2>
              <p class="text-[13.5px] text-ink-2 mt-1">{desc[lang]}</p>
              {ds === 'sources' ? SERIES_KEYS.map((sk) => {
                const r = tifs.filter((f) => f.group === sk);
                return <div class="mt-3"><div class="text-[13px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[sk] }} />{t(lang).dsLong[sk]}</div><YearChips files={r} lang={lang} /></div>;
              }) : g === 'ee_exports' ? (
                <details class="mt-2"><summary class="cursor-pointer text-[13.5px] text-sand">{int(rows.length, lang)} {L('files', 'archivos')}, {bytes(rows.reduce((a, f) => a + f.bytes, 0), lang)}</summary>
                  <ul class="mt-2 max-h-[360px] overflow-auto">{rows.map((f) => <FileRow f={f} lang={lang} />)}</ul></details>
              ) : <ul class="mt-2">{rows.map((f) => <FileRow f={f} lang={lang} />)}</ul>}
            </div>
          );
        })}
        <div class="card p-5"><h2 class="text-[17px] font-semibold">{L('Documentation and checksums', 'Documentación y sumas')}</h2>
          <ul class="mt-2">{mine.filter((f) => ['docs', 'license'].includes(f.group) && f.ds !== 'evaluation').map((f) => <FileRow f={f} lang={lang} />)}</ul></div>
      </div>
    </>
  );
}

function KitView({ lang, files }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const kit = files.filter((f) => f.ds === 'replication');
  const zips = kit.filter((f) => f.format === 'zip');
  const readme = kit.find((f) => f.format === 'md');
  const repo = `git clone ${REPO}.git\ncd ntl4bolivia/pipelines\n./run_all.sh --downstream`;
  const zipName = zips[0]?.path.split('/').pop() ?? 'ntl4bolivia-2.2-replication-kit.zip';
  const run = `unzip ${zipName}\ncd ${zipName.replace(/(-part\d+)?\.zip$/, '')}\nbash replicate.sh`;
  return (
    <>
      <h1 class="mt-4 text-[34px] font-semibold tracking-tight">{L('Replicate the six datasets', 'Replicar los seis conjuntos')}</h1>
      <p class="mt-2 text-ink-2 max-w-[80ch]">{L('The Earth Engine results are cached with the data, so the whole chain after Earth Engine (assembly, reharmonization, evaluation, documents) rebuilds without credentials, and every output can be compared with its published checksum.',
        'Los resultados de Earth Engine están en caché con los datos, así que toda la cadena posterior (ensamblaje, rearmonización, evaluación, documentos) se reconstruye sin credenciales, y cada salida se puede comparar con su suma publicada.')}</p>
      <section class="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2 items-start">
        {zips.length > 0 && (
          <div class="card p-6">
            <h2 class="text-[18px] font-semibold">{L('The replication kit', 'El kit de replicación')}</h2>
            <ul class="mt-2">{zips.map((f) => <FileRow f={f} lang={lang} />)}</ul>
            {readme && <a class="mt-2 inline-block text-[13.5px] text-sand hover:underline" href={asset(`data/${readme.path}`)}>README</a>}
            <h3 class="mt-4 text-[15px] font-semibold">{L('Run it', 'Ejecutarlo')}</h3>
            <pre class={pre}><code>{run}</code></pre>
            <p class="mt-2 text-[13.5px] text-ink-2">{L('It runs the pipeline downstream of Earth Engine and compares every output with the published SHA256SUMS; it ends with REPRODUCED or NOT REPRODUCED. The monthly datasets’ large files (393 source rasters, the monthly Earth Engine cache and the monthly panels, about 400 MB) are not in the zips: the kit fetches them and checks each against its checksum.', 'Ejecuta el pipeline posterior a Earth Engine y compara cada salida con los SHA256SUMS publicados; termina con REPRODUCED o NOT REPRODUCED. Los archivos grandes de los conjuntos mensuales (393 ráster de la fuente, la caché mensual de Earth Engine y los paneles mensuales, unos 400 MB) no están en los zip: el kit los descarga y verifica cada uno contra su suma.')}</p>
          </div>
        )}
        <div class="card p-6">
          <h2 class="text-[18px] font-semibold">{L('From the repository', 'Desde el repositorio')}</h2>
          <pre class={pre}><code>{repo}</code></pre>
          <div class="mt-2 flex justify-end"><Copy text={repo} label={L('Copy', 'Copiar')} done={L('Copied', 'Copiado')} /></div>
          <p class="mt-2 text-[13.5px] text-ink-2">{L('Each dataset’s REPLICATION document gives the levels of replication (from the checksums to Earth Engine), the commands and what to expect. Rerunning Earth Engine itself (--ee) needs an Earth Engine account: the project’s assets are readable by every Earth Engine user, not anonymously.',
            'El documento REPLICATION de cada conjunto da los niveles de replicación (de las sumas de verificación a Earth Engine), los comandos y qué esperar. Volver a ejecutar Earth Engine (--ee) requiere una cuenta de Earth Engine: los recursos del proyecto los puede leer cualquier usuario de Earth Engine, no de forma anónima.')}</p>
          <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[13.5px]">
            <a class="text-sand hover:underline" href={link('docs', lang, `${DEFAULT_DS}/replication`)}>{L('Replication guide', 'Guía de replicación')}</a>
            <a class="text-sand hover:underline" href={`${REPO}/tree/main/pipelines`}>pipelines/</a>
            <a class="text-sand hover:underline" href={link('methods', lang)}>{t(lang).nav.methods}</a>
          </div>
        </div>
      </section>
    </>
  );
}

const M_GROUPS: [string, Bi, Bi][] = [
  ['data', { en: 'The panel', es: 'El panel' }, { en: 'One row per municipality and month (343 × 393 = 134,799 rows) with one column per statistic and the flags, compressed: panel.csv.gz (gzip CSV, read directly by pandas, R and DuckDB) and panel.dta.zip (Stata, with ym as a monthly date and xtset mun_id ym). Uncompressed they are the repository’s data/panel.csv and data/panel.dta: the SHA256SUMS list those, and each compressed file decompresses to them. The departments and Bolivia per month (aggregates.csv), the variable dictionary and the codebook.', es: 'Una fila por municipio y mes (343 × 393 = 134.799 filas) con una columna por estadístico y las banderas, comprimido: panel.csv.gz (CSV con gzip, que pandas, R y DuckDB leen directamente) y panel.dta.zip (Stata, con ym como fecha mensual y xtset mun_id ym). Sin comprimir son data/panel.csv y data/panel.dta del repositorio: los SHA256SUMS listan esos, y cada archivo comprimido se descomprime en ellos. Los departamentos y Bolivia por mes (aggregates.csv), el diccionario de variables y el libro de códigos.' }],
  ['maps', { en: 'Wide, ready to map', es: 'Ancho, listo para mapear' }, { en: 'One row per municipality, one column per month of the plain mean (ntl_mean_YYYYMM), and the same joined to the municipal and department boundaries (GeoPackage).', es: 'Una fila por municipio, una columna por mes de la media simple (ntl_mean_AAAAMM), y lo mismo unido a los límites municipales y departamentales (GeoPackage).' }],
  ['notebooks', { en: 'Executed notebook', es: 'Cuaderno ejecutado' }, { en: 'The monthly series of Bolivia, its seasons by era, the flags, the seam by fifth and the months against the annual dataset, as run for this release.', es: 'La serie mensual de Bolivia, sus estaciones por era, las banderas, la costura por quinto y los meses frente al conjunto anual, tal como se ejecutó para esta versión.' }],
  ['validation', { en: 'Validation files', es: 'Archivos de validación' }, { en: 'The notebook’s results and every number of the documents, machine-readable.', es: 'Los resultados del cuaderno y cada cifra de los documentos, legible por máquina.' }],
  ['docs', { en: 'Documentation (Markdown)', es: 'Documentación (Markdown)' }, { en: 'The dataset’s documents as in the repository. They are also rendered under Docs.', es: 'Los documentos del conjunto tal como están en el repositorio. También se muestran en Documentación.' }],
  ['license', { en: 'Licence, citation and checksums', es: 'Licencia, cita y sumas de verificación' }, { en: 'CC BY 4.0. SHA256SUMS lists every file of the dataset as in the repository.', es: 'CC BY 4.0. SHA256SUMS lista cada archivo del conjunto tal como está en el repositorio.' }],
];

/** A monthly dataset (2.1): its files, how to read the compressed panel, its flags and limitations. */
function MonthlyDatasetView({ lang, page, files, siteUrl, mmeta }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = t(lang);
  const ds = page as MonthlyId, m = mmeta!;
  const rh = isMRH(ds);
  const mine = files.filter((f) => f.ds === ds);
  const total = mine.reduce((a, f) => a + f.bytes, 0);
  const U = `${siteUrl.replace(/\/?$/, '/')}data/${ds}`;
  const v = m.vars.ntl_mean?.col ?? 'ntl_mean', vp = m.vars.ntl_pw?.col ?? 'ntl_pw';
  const quick = ['data/panel.csv.gz', 'data/panel.dta.zip', 'data/aggregates.csv', 'data/variables.csv'].map((p) => mine.find((f) => f.path === `${ds}/${p}`)).filter(Boolean) as Entry[];
  const [tab, setTab] = useState<'py' | 'r' | 'stata' | 'duck' | 'g4b'>('py');
  const code: Record<string, string> = {
    py: `import pandas as pd\n\nurl = "${U}/data/panel.csv.gz"\ndf = pd.read_csv(url, dtype={"geo_id": str, "ine_mun_id": str})\n# 343 units x 393 months (1992-04 to 2024-12) = 134,799 rows;\n# period = "YYYY-MM"; era 1 to 2012-03, era 2 from 2012-04\nla_paz = df[df.ine_mun_id == "020101"][["period", "era", "${v}", "${vp}"${rh ? `, "${v}_lo", "${v}_hi"` : ''}, "flag_obs_gap", "flag_fire"]]`,
    r: `library(readr)\n\ndf <- read_csv("${U}/data/panel.csv.gz",\n  col_types = cols(geo_id = col_character(), ine_mun_id = col_character()))\nsubset(df, ine_mun_id == "020101", select = c(period, era, ${v}, ${vp}))`,
    stata: `copy "${U}/data/panel.dta.zip" panel.dta.zip, replace\nunzipfile panel.dta.zip, replace\nuse panel.dta, clear\nxtset mun_id ym\n* change is read within one era: era == 1 or era == 2`,
    duck: `-- DuckDB reads the gzip CSV over HTTP (INSTALL httpfs once)\nSELECT period, ${v}, ${vp}\nFROM read_csv('${U}/data/panel.csv.gz')\nWHERE ine_mun_id = '020101' AND era = 2\nORDER BY period;`,
    // the same dataset in GDO-Bolivia, through its package (src/lib/gdo.ts): integer year and month columns
    g4b: gdoSnippet(ds),
  };
  const tabName: Record<string, string> = { py: 'Python', r: 'R', stata: 'Stata', duck: 'DuckDB', g4b: 'geo4bolivia' };
  const FLAGS: Record<string, string> = {
    flag_obs_gap: L('more than a tenth of the unit’s usual light had no clear-sky VIIRS observation that month (the source records 0: the month reads dark); from April 2012', 'más de una décima parte de la luz habitual de la unidad no tuvo observación VIIRS despejada ese mes (la fuente registra 0: el mes se lee oscuro); desde abril de 2012'),
    flag_fire: L('more than a tenth of the month’s light fell on pixels with an active fire (NASA FIRMS); from November 2000', 'más de una décima parte de la luz del mes cayó en píxeles con un incendio activo (NASA FIRMS); desde noviembre de 2000'),
    flag_repeat_months: L('a reconstructed month whose image of the unit repeats another month of the same year exactly', 'un mes reconstruido cuya imagen de la unidad repite exactamente otro mes del mismo año'),
    flag_viirs_2012: L('April–December 2012, the first VIIRS months, which sit low', 'abril–diciembre de 2012, los primeros meses VIIRS, que están bajos'),
  };
  return (
    <>
      <div class="mt-5 flex items-center gap-2">{dot(rh ? 'viirs-like-reharmonized' : 'viirs-like-original')}<span class="font-mono text-[13px] text-ink-3">{ds}</span></div>
      <h1 class="mt-1 text-[34px] font-semibold tracking-tight">{m.title[lang]}</h1>
      <p class="mt-2 text-ink-2 max-w-[85ch]">{L('Version', 'Versión')} {m.version} · CC BY 4.0 · {L('every month, April 1992 – December 2024', 'cada mes, abril de 1992 – diciembre de 2024')} · {m.stats.length} {L('statistics on the site’s menu, every column in the panel', 'estadísticos en el menú del sitio, todas las columnas en el panel')} · {mine.length} {L('files', 'archivos')}, {bytes(total, lang)}. {L('Every file carries its SHA-256 checksum.', 'Cada archivo lleva su suma SHA-256.')}</p>
      <div class="mt-3 flex flex-wrap gap-1.5"><span class="chip !text-ink-3">{L('Not evaluated against benchmarks: only the frozen seam check of amendment 2 ran on it', 'No evaluado contra referencias: solo corrió la prueba de costura congelada de la enmienda 2')}</span></div>
      <ul class="mt-3 grid gap-1 text-[14px] text-ink-2 max-w-[85ch] list-disc pl-5">
        <li>{L('The monthly VIIRS-like series of Cheng et al. (2026): the months to March 2012 are reconstructed from DMSP, the months from April 2012 are VIIRS.', 'La serie mensual VIIRS-like de Cheng et al. (2026): los meses hasta marzo de 2012 se reconstruyen desde DMSP; los meses desde abril de 2012 son VIIRS.')}</li>
        <li>{rh ? L('Reharmonized: era 1 is linked to era 2 unit by unit, with links re-fitted on the monthly images and a 95 % interval. The January 2017 step is reduced, not removed, and the seam check still fails in the middle fifths: read change within one era.', 'Rearmonizado: la era 1 se enlaza a la era 2 unidad por unidad, con enlaces reajustados sobre las imágenes mensuales y un intervalo de 95 %. El cambio de enero de 2017 se reduce, no se elimina, y la prueba de costura aún falla en los quintos intermedios: lea el cambio dentro de una era.')
          : L('Original: the source’s values. Its two eras do not match (the seam check fails), so change is read within one era.', 'Original: los valores de la fuente. Sus dos eras no coinciden (la prueba de costura falla), así que el cambio se lee dentro de una era.')}</li>
        <li>{L(`Flagged unit-months, of ${int(m.rows, lang)}: `, `Unidades-mes con bandera, de ${int(m.rows, lang)}: `)}{Object.entries(m.flag_counts).map(([k, n], i) => <>{i ? ' · ' : ''}<code class="text-ink">{k}</code> {int(n, lang)}</>)}.</li>
      </ul>

      <section class="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_400px] items-start">
        <div class="grid grid-cols-1 gap-4 min-w-0">
          <div class="card p-5">
            <h2 class="text-[17px] font-semibold">{L('Quick download', 'Descarga rápida')}</h2>
            <div class="mt-3 flex flex-wrap gap-2">{quick.map((f) => <a class="btn" href={asset(`data/${f.path}`)}>{name(f)} <span class="text-ink-3 text-[12px]">{bytes(f.bytes, lang)}</span></a>)}</div>
            <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[13.5px]">
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/data-guide`)}>{L('Data guide', 'Guía de datos')}</a>
              <a class="text-sand hover:underline" href={linkQ('dictionary', lang, `ds=${ds}`)}>{L('Data dictionary', 'Diccionario de datos')}</a>
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/quality`)}>{L('Quality and limitations', 'Calidad y limitaciones')}</a>
              <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/readme`)}>README</a>
              <a class="text-sand hover:underline" href={`${link('monthly', lang)}${rh ? `?ds=${ds}` : ''}`}>{L('See it month by month', 'Verlo mes a mes')}</a>
              <a class="text-sand hover:underline" href={link('data', lang, m.annual)}>{L('The annual dataset', 'El conjunto anual')}: <span class="font-mono">{m.annual}</span></a>
            </div>
          </div>
          {M_GROUPS.map(([g, title, desc]) => {
            const rows = mine.filter((f) => f.group === g);
            if (!rows.length) return null;
            return (
              <div class="card p-5">
                <h2 class="text-[17px] font-semibold">{title[lang]}</h2>
                <p class="text-[13.5px] text-ink-2 mt-1">{desc[lang]}</p>
                <ul class="mt-2">{rows.map((f) => <FileRow f={f} lang={lang} />)}</ul>
              </div>
            );
          })}
          <p class="text-[13px] text-ink-3">{L('The 393 monthly source rasters (about 280 MB) are in the repository, with their checksums, and in Earth Engine; the monthly Earth Engine cache is one zip on the shared page.', 'Los 393 ráster mensuales de la fuente (unos 280 MB) están en el repositorio, con sus sumas, y en Earth Engine; la caché mensual de Earth Engine es un zip en la página de archivos comunes.')}{' '}
            <a class="text-sand hover:underline" href={`${REPO}/tree/main/rasters/viirs-like-monthly`}>{L('Monthly rasters', 'Ráster mensuales')}</a> · <a class="text-sand hover:underline" href={`${link('data', lang, 'shared')}#ee_exports`}>{L('Earth Engine cache', 'Caché de Earth Engine')}</a></p>
        </div>
        <aside class="grid grid-cols-1 gap-4 min-w-0">
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Read it from this site', 'Leerlo desde este sitio')}</h2>
            <div class="mt-3 seg flex-wrap" role="tablist">{(['py', 'r', 'stata', 'duck', 'g4b'] as const).map((k) => <button role="tab" aria-pressed={tab === k} onClick={() => setTab(k)}>{tabName[k]}</button>)}</div>
            <pre class={pre}><code>{code[tab]}</code></pre>
            <div class="mt-2 flex justify-end"><Copy text={code[tab]} label={L('Copy', 'Copiar')} done={L('Copied', 'Copiado')} /></div>
            <div class="eyebrow mt-3 mb-1.5">Google Colab</div>
            <a class="btn !justify-between !text-[13px] w-full" href={`${COLAB}06_monthly_python.ipynb`}>{L('Monthly data in Python', 'Datos mensuales en Python')}<span class="text-ink-3">↗</span></a>
            <div class="eyebrow mt-3 mb-1.5">{L('For programs and AI tools', 'Para programas y herramientas de IA')}</div>
            <div class="flex flex-wrap gap-x-4 gap-y-1 text-[13px]">
              <a class="text-sand hover:underline" href={asset(`api/v2/datasets/${ds}.json`)}>JSON</a>
              <a class="text-sand hover:underline" href={link('apps', lang)}>{s.nav.apps}</a>
              <a class="text-sand hover:underline" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{s.nav.ai}</a>
            </div>
          </div>
          <GdoCard lang={lang} ds={ds} />
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Flags', 'Banderas')}</h2>
            <ul class="mt-2 grid gap-1.5 text-[13.5px] text-ink-2">{Object.keys(m.flag_counts).map((k) => <li><code class="text-ink">{k}</code>: {FLAGS[k] ?? ''}</li>)}</ul>
          </div>
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Limitations', 'Limitaciones')}</h2>
            <ul class="mt-2 grid gap-1 text-[13.5px]">{m.limits.map((x) => <li><a class="text-ink-2 hover:text-ink" href={`${link('docs', lang, `${ds}/quality`)}#${x.code}`}><span class="font-mono text-sand mr-2">{x.code}</span><span lang="en">{x.title}</span></a></li>)}</ul>
          </div>
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{L('Cite', 'Citar')}</h2>
            <p class="mt-2 text-[13.5px] text-ink-2">{m.cite} License CC BY 4.0.</p>
            <a class="mt-2 inline-block text-[13px] text-sand hover:underline" href={link('cite', lang)}>BibTeX →</a>
          </div>
        </aside>
      </section>
    </>
  );
}
