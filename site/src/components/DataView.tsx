// Downloads for one dataset: every file from catalog.json (sizes and SHA-256 computed by the build),
// grouped, with code snippets that read the files straight from this site. The reharmonized panels
// lead; the original panels and the shared files are the second row; the replication kit has its own page.
import { useState } from 'preact/hooks';
import { bytes, int, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { apa, bibtex, CITE } from '../lib/cite';
import { SERIES } from '../lib/palette';
import { t } from '../i18n/ui';

type Entry = { path: string; ds: string; group: string; format: string; bytes: number; sha256: string; rows: number | null; cols: number | null; title: { en: string; es: string } };
type DS = 'viirs-like' | 'dmsp-like' | 'shared' | 'viirs-like-reharmonized' | 'dmsp-like-reharmonized' | 'replication';
type Props = { lang: Lang; ds: DS; files: Entry[]; siteUrl: string; dataBase: string; preview?: boolean };
const LABEL: Record<DS, [string, string]> = { 'viirs-like': ['VIIRS-like', 'VIIRS-like'], 'dmsp-like': ['DMSP-like', 'DMSP-like'], shared: ['Shared files', 'Archivos comunes'],
  'viirs-like-reharmonized': ['VIIRS-like', 'VIIRS-like'], 'dmsp-like-reharmonized': ['DMSP-like', 'DMSP-like'], replication: ['Replication kit', 'Kit de replicación'] };
const ROWS: [string, string, DS[]][] = [
  ['Reharmonized', 'Rearmonizados', ['viirs-like-reharmonized', 'dmsp-like-reharmonized', 'replication']],
  ['Original panels', 'Paneles originales', ['viirs-like', 'dmsp-like', 'shared']],
];
/** The reharmonized groups: what each holds. */
const RH_GROUPS: [string, { en: string; es: string }, { en: string; es: string }][] = [
  ['panel', { en: 'The reharmonized panel', es: 'El panel rearmonizado' }, { en: 'One row per municipality and year (343 × 33 = 11,319 rows): the reharmonized values with their 95 % bounds, the same series on the other scale, each unit\'s link, and the published values they start from, for comparison.', es: 'Una fila por municipio y año (343 × 33 = 11.319 filas): los valores rearmonizados con sus cotas del 95 %, la misma serie en la otra escala, el enlace de cada unidad y los valores publicados de los que parten, para comparar.' }],
  ['maps', { en: 'Wide, ready to map', es: 'Ancho, listo para mapear' }, { en: 'One row per municipality, one column per measure and year, with the 95 % bounds, joined to the boundaries.', es: 'Una fila por municipio, una columna por medida y año, con las cotas del 95 %, unida a los límites.' }],
  ['validation', { en: 'Tests, links and provenance', es: 'Pruebas, enlaces y procedencia' }, { en: 'Each step\'s results as JSON (the pre-registered tests are in s6_validate.json), every unit\'s links, and the checksums of every output. Each JSON records the versions and the SHA-256 of every input it read.', es: 'Los resultados de cada paso en JSON (las pruebas prerregistradas están en s6_validate.json), los enlaces de cada unidad y las sumas de todas las salidas. Cada JSON registra las versiones y el SHA-256 de cada insumo que leyó.' }],
  ['figures', { en: 'Figures', es: 'Figuras' }, { en: 'The figures of METHODS §9.', es: 'Las figuras de METHODS §9.' }],
  ['rasters', { en: 'Corrected VIIRS images V*', es: 'Imágenes VIIRS corregidas V*' }, { en: 'The VIIRS-era images after removing the January 2017 offset and applying one detection floor: the inputs of the reharmonized 2012–2024.', es: 'Las imágenes de la era VIIRS tras quitar el desfase de enero de 2017 y aplicar un único umbral de detección: los insumos de 2012–2024 rearmonizados.' }],
  ['docs', { en: 'Documentation', es: 'Documentación' }, { en: 'The package\'s documents as Markdown, exactly as in the repository. They are also rendered under Docs.', es: 'Los documentos del paquete en Markdown, tal como están en el repositorio. También se muestran en Documentación.' }],
  ['code', { en: 'Code', es: 'Código' }, { en: 'The Python pipeline, its locked environment and run_all.sh. To run it with its inputs, use the replication kit.', es: 'El pipeline en Python, su entorno fijado y run_all.sh. Para ejecutarlo con sus insumos, use el kit de replicación.' }],
  ['benchmarks', { en: 'Supporting tables (shared by all panels)', es: 'Tablas de apoyo (comunes a todos los paneles)' }, { en: 'Boundaries, census, WorldPop, SDG Atlas and GDP benchmarks, keyed by the same identifiers.', es: 'Límites, censos, WorldPop, Atlas ODS y PIB, con los mismos identificadores.' }],
];
const RH_PREFIX: Record<string, string> = { 'viirs-like-reharmonized': 'ntl_reharmonized_bolivia343', 'dmsp-like-reharmonized': 'ntl_reharmonized_dmsplike_bolivia343' };

const GROUPS: [string, { en: string; es: string }, { en: string; es: string }][] = [
  ['panel', { en: 'The panel', es: 'El panel' }, { en: 'One row per municipality and year (343 × 33 = 11,319 rows). The analysis panel adds the derived variables, flags and benchmarks to the Earth Engine columns.', es: 'Una fila por municipio y año (343 × 33 = 11.319 filas). El panel de análisis añade a las columnas de Earth Engine las variables derivadas, indicadores y referencias.' }],
  ['maps', { en: 'Wide, ready to map', es: 'Ancho, listo para mapear' }, { en: 'One row per municipality, one column per measure and year, joined to the boundaries. Open in QGIS, ArcGIS or geopandas and colour by any year.', es: 'Una fila por municipio, una columna por medida y año, unidas a los límites. Ábralo en QGIS, ArcGIS o geopandas y coloree por cualquier año.' }],
  ['rasters', { en: 'Annual rasters (the satellite images)', es: 'Rásteres anuales (las imágenes satelitales)' }, { en: 'The images the panel is built from, one GeoTIFF per year, cropped to Bolivia on the source\'s own grid, values unchanged. Inputs for your own zonal statistics: the Colab notebook "Zonal statistics with rasterio" shows how, and checks the result against the panel.', es: 'Las imágenes de las que se construye el panel, un GeoTIFF por año, recortadas a Bolivia en la grilla de la fuente, sin cambiar los valores. Insumos para sus propias estadísticas zonales: el cuaderno de Colab «Estadísticas zonales con rasterio» muestra cómo y compara el resultado con el panel.' }],
  ['benchmarks', { en: 'Supporting tables (shared by both series)', es: 'Tablas de apoyo (comunes a ambas series)' }, { en: 'Census, WorldPop, SDG Atlas and GDP benchmarks, keyed by the same identifiers.', es: 'Censos, WorldPop, Atlas ODS y PIB, con los mismos identificadores.' }],
  ['diagnostics', { en: 'Diagnostics and tests', es: 'Diagnósticos y pruebas' }, { en: 'Anomaly flags, light diagnostics and the results of the pre-registered tests.', es: 'Señales de anomalía, diagnósticos de luz y resultados de las pruebas prerregistradas.' }],
  ['notebooks', { en: 'Executed notebooks', es: 'Cuadernos ejecutados' }, { en: 'Validation and space-time anomaly analyses, as run for this release.', es: 'Análisis de validación y de anomalías espacio-temporales, tal como se ejecutaron para esta versión.' }],
  ['code', { en: 'Code', es: 'Código' }, { en: 'The Earth Engine build script and the Stata and Python steps that turn its output into the panel.', es: 'El script de Earth Engine y los pasos en Stata y Python que convierten su salida en el panel.' }],
  ['license', { en: 'Licence and citation files', es: 'Licencia y cita' }, { en: 'CC BY 4.0. Cite the data set and its sources.', es: 'CC BY 4.0. Cite el conjunto de datos y sus fuentes.' }],
];

function Copy({ text, label, done }: { text: string; label: string; done: string }) {
  const [ok, setOk] = useState(false);
  return <button class="btn !py-1 !px-2 text-[12px]" onClick={async () => { try { await navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1400); } catch {} }}>{ok ? done : label}</button>;
}

const COLAB = 'https://colab.research.google.com/github/quarcs-lab/ntl4bolivia/blob/main/notebooks/';
const NOTEBOOKS: [string, string, string][] = [
  ['01_quickstart_python.ipynb', 'Python quick-start', 'Inicio rápido en Python'],
  ['02_maps_geopandas.ipynb', 'Maps with geopandas', 'Mapas con geopandas'],
  ['03_compare_series.ipynb', 'Compare the two series', 'Comparar las dos series'],
  ['04_quickstart_r.ipynb', 'R quick-start', 'Inicio rápido en R'],
  ['05_zonal_statistics.ipynb', 'Zonal statistics with rasterio', 'Estadísticas zonales con rasterio'],
];
const GEOLIBRE: [string, string, string][] = [
  ['ntl_pw_mean', 'Brightness where people live', 'Brillo donde vive la gente'], ['ntl_sum', 'Total light', 'Luz total'],
  ['ntl_pc_census', 'Light per person', 'Luz por habitante'], ['lit_share', 'Share of land lit', 'Territorio iluminado'],
];

export default function DataView(props: Props) {
  const { lang, ds } = props;
  const es = lang === 'es';
  const head = (
    <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
      <div class="eyebrow">{t(lang).nav.data}</div>
      {ROWS.map(([en, esl, list]) => (
        <div class="flex items-center gap-2">
          <span class="text-[12px] text-ink-3">{es ? esl : en}</span>
          <div class="seg">
            {list.map((d) => <a href={link('data', lang, d)} aria-current={d === ds ? 'page' : undefined} class="px-3 py-1.5 rounded-lg text-[13px] whitespace-nowrap" style={d === ds ? { background: '#1b3c42', color: '#f2f7f6' } : { color: '#a9bebb' }}>{LABEL[d][es ? 1 : 0]}</a>)}
          </div>
        </div>
      ))}
    </div>
  );
  if (ds === 'replication') return <KitView {...props} head={head} />;
  if (ds.endsWith('-reharmonized')) return <RHView {...props} head={head} />;
  return <OriginalView {...props} head={head} />;
}

function OriginalView({ lang, ds, files, siteUrl, dataBase, preview, head }: Props & { head: any }) {
  const s = t(lang), es = lang === 'es';
  const shared = ds === 'shared';
  const k = ds === 'dmsp-like' ? 'dmsp' : 'viirs';
  const prefix = ds === 'dmsp-like' ? 'ntl_popw_bolivia343_dmsplike_annual' : 'ntl_popw_bolivia343_annual';
  const U = `${siteUrl.replace(/\/$/, '')}/data/${ds}`;
  const V = `${siteUrl.replace(/\/$/, '')}/data/viirs-like/ntl_popw_bolivia343_annual_panel_full.csv`;
  const [tab, setTab] = useState<'py' | 'geo' | 'rio' | 'r' | 'stata'>('py');
  const vi = ds === 'viirs-like';
  const rio = `import rasterio\n\nurl = "${U}/rasters/ntl_${vi ? 'viirslike' : 'dmsplike'}_bolivia_2024.tif"\nwith rasterio.open(url) as src:  # Cloud-Optimized GeoTIFF, read over HTTP\n    x = src.read(1)               # ${vi ? 'radiance, nW/cm²/sr (float32)' : 'digital numbers, DN (uint16)'}\nprint(src.crs, src.res, (x > ${vi ? '0.4' : '0'}).mean())  # share of the box lit\n# zonal statistics: Colab notebook 05`;
  const code: Record<string, string> = shared ? {
    py: `import pandas as pd\n\nb = pd.read_csv("${U}/bolivia343_census_benchmarks.csv", dtype={"ine_mun_id": str})\n# one row per unit and census year (1992, 2001, 2012, 2024)\nb[b.ine_mun_id == "020101"][["census_year", "pop_census", "elec_rate"]]`,
    geo: `import geopandas as gpd, pandas as pd\n\ng = gpd.read_file("${U}/ntl_popw_bolivia343_annual_boundaries.gpkg")\np = pd.read_csv("${V}", dtype={"ine_mun_id": str, "geo_id": str}, low_memory=False)\n# join on geo_id, the key the boundary files carry\nm = g.merge(p[p.year == 2024], on="geo_id", suffixes=("", "_panel"))`,
    r: `library(sf)\n\ng <- st_read("${U}/ntl_popw_bolivia343_annual_boundaries.gpkg")\nplot(g["Area_km2"])`,
    stata: `import delimited "${U}/bolivia343_population_annual_census.csv", stringcols(1 2) clear\n* geo_id and ine_mun_id stay text\nlist if ine_mun_id == "020101" & year == 2024`,
  } : {
    py: `import pandas as pd\n\nurl = "${U}/${prefix}_panel_full.csv"\ndf = pd.read_csv(url, dtype={"ine_mun_id": str, "geo_id": str}, low_memory=False)\n# 343 units x 33 years = 11,319 rows; ine_mun_id keeps its leading zero\nla_paz = df[df.ine_mun_id == "020101"]`,
    geo: `import geopandas as gpd\n\ng = gpd.read_file("${U}/${prefix}_mun_wide.gpkg", layer="mun_wide")\ng.plot(column="ntl_pw_mean_2024", scheme="quantiles", k=7, legend=True)`,
    r: `library(readr)\n\ndf <- read_csv("${U}/${prefix}_panel_full.csv",\n  col_types = cols(ine_mun_id = col_character(), geo_id = col_character()),\n  guess_max = 20000)  # some columns are empty in the early years\nsubset(df, ine_mun_id == "020101")`,
    rio,
    stata: `use "${U}/${prefix}_panel.dta", clear\nxtset mun_id year\nsummarize ntl_pw_mean if year == 2024`,
  };
  const tabs = (shared ? ['py', 'geo', 'r', 'stata'] : ['py', 'geo', 'rio', 'r', 'stata']) as ('py' | 'geo' | 'rio' | 'r' | 'stata')[];
  const mine = files.filter((f) => f.ds === ds || f.ds === 'shared');
  const name = LABEL[ds][es ? 1 : 0];
  const total = mine.reduce((a, f) => a + f.bytes, 0);
  const href = (p: string) => `${dataBase}${p}`;
  return (
    <div class="pt-8">
      {head}
      <p class="mt-3 text-[13px] text-sand">{es ? 'Paneles originales: los valores publicados. Sus dos eras no coinciden; el sitio presenta ahora los paneles rearmonizados.' : 'Original panels: the published values. Their two eras do not match; the site now features the reharmonized panels.'}{' '}
        <a class="underline" href={link('original', lang)}>{es ? 'Por qué' : 'Why'}</a></p>
      <h1 class="mt-3 text-[34px] font-semibold tracking-tight">{shared ? (es ? 'Archivos comunes a ambas series' : 'Files shared by both series') : es ? `Descargar el panel original ${name}` : `Download the original ${name} panel`}</h1>
      {shared
        ? <p class="mt-2 text-ink-2 max-w-[80ch]">{es ? `Los límites municipales y las tablas de referencia son idénticos, byte a byte, en los dos paquetes, así que se publican una sola vez. También aparecen en la página de cada serie. ${mine.length} archivos, ${bytes(total, lang)}; cada uno lleva su suma SHA-256.` : `The municipal boundaries and the benchmark tables are byte-identical in the two packages, so they are published once. They also appear on each series' page. ${mine.length} files, ${bytes(total, lang)}; each carries its SHA-256 checksum.`}</p>
        : <p class="mt-2 text-ink-2 max-w-[80ch]">{CITE[k].title} · {es ? 'versión' : 'version'} {CITE[k].version} · CC BY 4.0 · {mine.length} {es ? 'archivos' : 'files'}, {bytes(total, lang)}. {es ? 'Cada archivo lleva su suma SHA-256.' : 'Every file carries its SHA-256 checksum.'}</p>}
      {preview && <p class="mt-3 chip !text-sand !border-sand/40">{es ? 'Vista previa: las descargas funcionan en el sitio publicado.' : 'Preview: downloads work on the live site.'}</p>}

      <section class="mt-8 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_400px] items-start">
        <div class="grid grid-cols-1 gap-6 min-w-0">
          {GROUPS.map(([g, title, desc]) => {
            const rows = mine.filter((f) => f.group === g);
            if (!rows.length) return null;
            return (
              <div class="card p-5">
                <h2 class="text-[17px] font-semibold">{title[lang]}</h2>
                <p class="text-[13.5px] text-ink-2 mt-1">{desc[lang]}</p>
                {g === 'rasters' && (() => {
                  const tifs = rows.filter((f) => f.format === 'tif');
                  const sum = tifs.reduce((a, f) => a + f.bytes, 0);
                  return (
                    <div class="mt-3">
                      <p class="text-[12.5px] text-ink-3">{vi
                        ? (es ? 'float32, radiancia en nW/cm²/sr · grilla de 15″ (~464 m), 2.927 × 3.178 px · EPSG:4326' : 'float32, radiance in nW/cm²/sr · 15″ grid (~464 m), 2,927 × 3,178 px · EPSG:4326')
                        : (es ? 'uint16, números digitales (DN) · grilla de 30″ (~928 m), 1.464 × 1.589 px · EPSG:4326' : 'uint16, digital numbers (DN) · 30″ grid (~928 m), 1,464 × 1,589 px · EPSG:4326')}
                        {' · '}{es ? 'GeoTIFF optimizado para la nube' : 'Cloud-Optimized GeoTIFF'} · {tifs.length} {es ? 'archivos' : 'files'}, {bytes(sum, lang)}</p>
                      <div class="mt-2.5 grid grid-cols-[repeat(auto-fill,minmax(58px,1fr))] gap-1.5" role="list" aria-label={es ? 'Un archivo por año' : 'One file per year'}>
                        {tifs.map((f) => {
                          const y = f.path.match(/(\d{4})\.tif$/)?.[1] ?? '';
                          const tip = `${f.path.split('/').pop()} · ${bytes(f.bytes, lang)} · sha256 ${f.sha256.slice(0, 10)}…`;
                          return preview
                            ? <span role="listitem" class="chip num justify-center opacity-60" title={tip}>{y}</span>
                            : <a role="listitem" class="chip num justify-center hover:!border-sand/60 hover:text-ink" href={href(f.path)} download="" title={tip} aria-label={`${es ? 'Descargar ráster' : 'Download raster'} ${y}`}>{y}</a>;
                        })}
                      </div>
                    </div>
                  );
                })()}
                <ul class="mt-3 divide-y divide-white/[.06]">
                  {rows.filter((f) => g !== 'rasters' || f.format !== 'tif').map((f) => (
                    <li class="py-2.5 flex flex-wrap items-center gap-x-3 gap-y-1">
                      <span class="chip !py-0.5 uppercase w-[64px] justify-center">{f.format}</span>
                      <div class="min-w-0 flex-1">
                        <div class="text-[14px] text-ink">{f.title[lang]}</div>
                        <div class="text-[11.5px] text-ink-3 num truncate" title={f.sha256}>{f.path.split('/').pop()} · {bytes(f.bytes, lang)}{f.rows ? ` · ${int(f.rows, lang)}${f.cols ? ` × ${f.cols}` : ` ${es ? 'filas' : 'rows'}`}` : ''} · sha256 {f.sha256.slice(0, 10)}…</div>
                      </div>
                      {preview
                        ? <span class="btn !py-1 text-[12.5px] opacity-50" title={es ? 'Disponible en el sitio publicado' : 'Available on the live site'}>{es ? 'Descargar' : 'Download'}</span>
                        : <a class="btn !py-1 text-[12.5px]" href={href(f.path)} download={f.format !== 'html' ? '' : undefined} target={f.format === 'html' ? '_blank' : undefined}>{f.format === 'html' ? (es ? 'Abrir' : 'Open') : (es ? 'Descargar' : 'Download')}</a>}
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </div>

        <aside class="grid grid-cols-1 gap-4 lg:sticky lg:top-[76px] min-w-0">
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{es ? 'Leer los datos con código' : 'Read the data with code'}</h2>
            <div class="seg mt-3">{tabs.map((x) => <button aria-pressed={tab === x} onClick={() => setTab(x)}>{{ py: 'Python', geo: 'geopandas', rio: 'rasterio', r: 'R', stata: 'Stata' }[x]}</button>)}</div>
            <pre class="mt-3 text-[12px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]" tabIndex={0}><code>{code[tab]}</code></pre>
            <div class="mt-2 flex justify-end"><Copy text={code[tab]} label={es ? 'Copiar' : 'Copy'} done={es ? 'Copiado' : 'Copied'} /></div>
            <p class="mt-2 text-[12px] text-ink-3">{es ? 'Lea siempre ine_mun_id como texto: el código del INE empieza con cero.' : 'Always read ine_mun_id as text: the INE code starts with a zero.'}</p>
          </div>
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{es ? 'Cuadernos y herramientas' : 'Notebooks and tools'}</h2>
            <div class="eyebrow mt-3 mb-1.5">Google Colab</div>
            <div class="grid gap-1.5">
              {NOTEBOOKS.map(([f, en, esl]) => (
                <a class="btn !justify-between" href={`${COLAB}${f}`}>{es ? esl : en}<span class="text-ink-3">↗</span></a>
              ))}
            </div>
            {!shared && <><div class="eyebrow mt-4 mb-1.5">{es ? 'GeoLibre (mapa en el navegador)' : 'GeoLibre (map in the browser)'}</div>
            <div class="grid grid-cols-2 gap-1.5">
              {GEOLIBRE.map(([v, en, esl]) => (
                <a class="btn !justify-between !text-[13px]" href={`https://web.geolibre.app/?url=${encodeURIComponent(`${siteUrl.replace(/\/?$/, '/')}geolibre/${ds}_${v}${es ? '.es' : ''}.geolibre.json`)}&welcome=0`}>{es ? esl : en}<span class="text-ink-3">↗</span></a>
              ))}
            </div></>}
            <p class="mt-2 text-[12px] text-ink-3">{es ? 'Los cuadernos leen los datos de este sitio. Colab y GeoLibre funcionarán cuando el repositorio y el sitio sean públicos.' : 'The notebooks read the data from this site. Colab and GeoLibre work once the repository and the site are public.'}</p>
          </div>
          {shared ? <div class="card p-5 text-[13px] text-ink-2" id="references">
            <h2 class="text-[16px] font-semibold text-ink">{es ? 'Fuentes' : 'Sources'}</h2>
            <ul class="mt-2 list-disc pl-4 grid gap-1.5">
              <li>{es ? 'Límites: SDSN Bolivia 2025, las 343 unidades del censo 2024 del INE.' : 'Boundaries: SDSN Bolivia 2025, the 343 units of INE’s 2024 census.'}</li>
              <li>{es ? 'Población y electricidad: censos del INE de 1992, 2001, 2012 y 2024; bienes de los hogares: censos de 2001 a 2024.' : 'Population and electricity: INE censuses of 1992, 2001, 2012 and 2024; household assets: the censuses of 2001 to 2024.'}</li>
              <li>{es ? 'Población por año: WorldPop R2025A, 2015–2024.' : 'Population by year: WorldPop R2025A, 2015–2024.'}</li>
              <li>{es ? 'Indicadores municipales: Atlas ODS de SDSN Bolivia.' : 'Municipal indicators: the SDSN Bolivia SDG Atlas.'}</li>
              <li>{es ? 'PIB departamental: INE.' : 'Department GDP: INE.'}</li>
            </ul>
            <a class="mt-3 inline-block text-sand hover:underline" href={link('docs', lang, 'viirs-like/data-guide') + '#5-the-sources'}>{es ? 'Fuentes y licencias, en la guía de datos (en inglés)' : 'Sources and licences, in the data guide'} →</a>
          </div> : <div class="card p-5" id="references">
            <h2 class="text-[16px] font-semibold">{es ? 'Cómo citar' : 'How to cite'}</h2>
            <p class="mt-2 text-[13px] text-ink-2 leading-relaxed">{apa(k)}</p>
            <div class="mt-2 flex gap-2"><Copy text={apa(k)} label="APA" done={es ? 'Copiado' : 'Copied'} /><Copy text={bibtex(k)} label="BibTeX" done={es ? 'Copiado' : 'Copied'} /></div>
            <p class="mt-3 text-[13px] text-ink-2">{es ? 'Y su fuente:' : 'And its source:'} {CITE[k].source} <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={`https://doi.org/${CITE[k].sourceDoi}`}>doi:{CITE[k].sourceDoi}</a></p>
          </div>}
          <div class="card p-5 text-[13px] text-ink-2">
            <h2 class="text-[16px] font-semibold text-ink">{es ? 'Antes de usar' : 'Before you use it'}</h2>
            <ul class="mt-2 list-disc pl-4 grid gap-1.5">
              <li>{es ? 'Compare niveles solo dentro de una era; use crecimiento o puestos entre eras.' : 'Compare levels within one era only; use growth or ranks across eras.'}</li>
              <li>{es ? '1992 y 2012 son años parciales en la serie VIIRS-like.' : '1992 and 2012 are partial years in the VIIRS-like series.'}</li>
              <li>{es ? 'Las luces aproximan la actividad; no son el PIB.' : 'Lights are a proxy for activity; they are not GDP.'}</li>
            </ul>
            <a class="mt-3 inline-block text-sand hover:underline" href={link('docs', lang, `${shared ? 'viirs-like' : ds}/data-guide`)}>{es ? 'Guía de datos (en inglés)' : 'Data guide'} →</a>
          </div>
        </aside>
      </section>
    </div>
  );
}

/** A list of files, grouped; annual GeoTIFFs as year chips. */
function Groups({ lang, rows, groups, dataBase, preview }: { lang: Lang; rows: Entry[]; groups: typeof RH_GROUPS; dataBase: string; preview?: boolean }) {
  const es = lang === 'es';
  const href = (p: string) => `${dataBase}${p}`;
  return (
    <div class="grid grid-cols-1 gap-6 min-w-0">
      {groups.map(([g, title, desc]) => {
        const list = rows.filter((f) => f.group === g);
        if (!list.length) return null;
        const tifs = list.filter((f) => f.format === 'tif');
        return (
          <div class="card p-5">
            <h2 class="text-[17px] font-semibold">{title[lang]}</h2>
            <p class="text-[13.5px] text-ink-2 mt-1">{desc[lang]}</p>
            {tifs.length > 0 && (
              <div class="mt-2.5 grid grid-cols-[repeat(auto-fill,minmax(58px,1fr))] gap-1.5" role="list" aria-label={es ? 'Un archivo por año' : 'One file per year'}>
                {tifs.map((f) => {
                  const y = f.path.match(/(\d{4})\.tif$/)?.[1] ?? '';
                  const tip = `${f.path.split('/').pop()} · ${bytes(f.bytes, lang)} · sha256 ${f.sha256.slice(0, 10)}…`;
                  return preview ? <span role="listitem" class="chip num justify-center opacity-60" title={tip}>{y}</span>
                    : <a role="listitem" class="chip num justify-center hover:!border-sand/60 hover:text-ink" href={href(f.path)} download="" title={tip}>{y}</a>;
                })}
              </div>
            )}
            <ul class="mt-3 divide-y divide-white/[.06]">
              {list.filter((f) => f.format !== 'tif').map((f) => (
                <li class="py-2.5 flex flex-wrap items-center gap-x-3 gap-y-1">
                  <span class="chip !py-0.5 uppercase w-[64px] justify-center">{f.format}</span>
                  <div class="min-w-0 flex-1">
                    <div class="text-[14px] text-ink">{f.title[lang]}</div>
                    <div class="text-[11.5px] text-ink-3 num truncate" title={f.sha256}>{f.path.split('/').slice(1).join('/')} · {bytes(f.bytes, lang)}{f.rows ? ` · ${int(f.rows, lang)}${f.cols ? ` × ${f.cols}` : ''}` : ''} · sha256 {f.sha256.slice(0, 12)}…</div>
                  </div>
                  {preview ? <span class="btn !py-1 text-[12.5px] opacity-50">{es ? 'Descargar' : 'Download'}</span>
                    : <a class="btn !py-1 text-[12.5px]" href={href(f.path)} download="">{es ? 'Descargar' : 'Download'}</a>}
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}

function RHView({ lang, ds, files, siteUrl, dataBase, preview, head }: Props & { head: any }) {
  const es = lang === 'es';
  const k = ds === 'dmsp-like-reharmonized' ? 'dmsp_rh' : 'viirs_rh';
  const orig = k === 'viirs_rh' ? 'viirs' : 'dmsp';
  const vi = k === 'viirs_rh';
  const prefix = RH_PREFIX[ds];
  const U = `${siteUrl.replace(/\/$/, '')}/data/${ds}`;
  const y0 = vi ? 1993 : 1992;
  type Tab = 'py' | 'geo' | 'r' | 'stata' | 'rio';
  const [tab, setTab] = useState<Tab>('py');
  const code: Record<Tab, string> = {
    py: `import pandas as pd\n\nurl = "${U}/${prefix}_panel.csv"\ndf = pd.read_csv(url, dtype={"ine_mun_id": str, "geo_id": str})\n# 343 units x 33 years, one scale from 1992 to 2024; 95 % bounds before the seam\nla_paz = df[df.ine_mun_id == "020101"]\nla_paz[["year", "ntl_pw_rh", "ntl_pw_rh_lo", "ntl_pw_rh_hi"]]`,
    geo: `import geopandas as gpd\n\ng = gpd.read_file("${U}/${prefix}_mun_wide.gpkg", layer="mun_wide")\n# growth across the seam, on one scale\ng["growth"] = g.ntl_pw_rh_2024 / g.ntl_pw_rh_${y0} - 1\ng.plot(column="ntl_pw_rh_2024", scheme="quantiles", k=7, legend=True)`,
    r: `library(readr)\n\ndf <- read_csv("${U}/${prefix}_panel.csv",\n  col_types = cols(ine_mun_id = col_character(), geo_id = col_character()))\nsubset(df, ine_mun_id == "020101", c(year, ntl_pw_rh, ntl_pw_rh_lo, ntl_pw_rh_hi))`,
    stata: `use "${U}/${prefix}_panel.dta", clear\n* ine_mun_id is text; every variable carries its label\nlist year ntl_pw_rh ntl_pw_rh_lo ntl_pw_rh_hi if ine_mun_id == "020101"`,
    rio: `import rasterio\n\nurl = "${U}/rasters/ntl_viirslike_vstar_bolivia_2024.tif"\nwith rasterio.open(url) as src:  # corrected VIIRS image V*, 15″ grid\n    x = src.read(1)`,
  };
  const tabs: Tab[] = vi ? ['py', 'geo', 'rio', 'r', 'stata'] : ['py', 'geo', 'r', 'stata'];
  const mine = files.filter((f) => f.ds === ds).concat(files.filter((f) => f.ds === 'shared').map((f) => ({ ...f, group: 'benchmarks' })));
  const own = files.filter((f) => f.ds === ds);
  const total = own.reduce((a, f) => a + f.bytes, 0);
  return (
    <div class="pt-8">
      {head}
      <h1 class="mt-4 text-[34px] font-semibold tracking-tight">{es ? `Descargar el panel ${vi ? 'VIIRS-like' : 'DMSP-like'} rearmonizado` : `Download the reharmonized ${vi ? 'VIIRS-like' : 'DMSP-like'} panel`}</h1>
      <p class="mt-2 text-ink-2 max-w-[80ch]">{CITE[k].title} · {es ? 'versión' : 'version'} {CITE[k].version} · CC BY 4.0 · {own.length} {es ? 'archivos' : 'files'}, {bytes(total, lang)}. {es ? 'Cada archivo lleva su suma SHA-256.' : 'Every file carries its SHA-256.'}{' '}
        <a class="text-sand hover:underline" href={link('methods', lang)}>{es ? 'Cómo se rearmonizó' : 'How it was reharmonized'}</a> · <a class="text-sand hover:underline" href={link('data', lang, 'replication')}>{es ? 'Replicarlo' : 'Replicate it'}</a></p>
      {preview && <p class="mt-3 chip !text-sand !border-sand/40">{es ? 'Vista previa: las descargas funcionan en el sitio publicado.' : 'Preview: downloads work on the live site.'}</p>}
      <section class="mt-8 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_400px] items-start">
        <Groups lang={lang} rows={mine} groups={RH_GROUPS} dataBase={dataBase} preview={preview} />
        <aside class="grid grid-cols-1 gap-4 lg:sticky lg:top-[76px] min-w-0">
          <div class="card p-5">
            <h2 class="text-[16px] font-semibold">{es ? 'Leer los datos con código' : 'Read the data with code'}</h2>
            <div class="seg mt-3">{tabs.map((x) => <button aria-pressed={tab === x} onClick={() => setTab(x)}>{{ py: 'Python', geo: 'geopandas', rio: 'rasterio', r: 'R', stata: 'Stata' }[x]}</button>)}</div>
            <pre class="mt-3 text-[12px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]" tabIndex={0}><code>{code[tab]}</code></pre>
            <div class="mt-2 flex justify-end"><Copy text={code[tab]} label={es ? 'Copiar' : 'Copy'} done={es ? 'Copiado' : 'Copied'} /></div>
          </div>
          <div class="card p-5 text-[13px] text-ink-2">
            <h2 class="text-[16px] font-semibold text-ink">{es ? 'Antes de usar' : 'Before you use it'}</h2>
            <ul class="mt-2 list-disc pl-4 grid gap-1.5">
              <li>{es ? `Antes de la costura (${vi ? '1992–2011' : '1992–2013'}) cada valor lleva un intervalo del 95 % en las columnas *_lo y *_hi; después, las cotas son iguales al valor.` : `Before the seam (${vi ? '1992–2011' : '1992–2013'}) each value carries a 95 % interval in the *_lo and *_hi columns; after it, the bounds equal the value.`}</li>
              <li>{es ? 'Un valor vacío significa que la fuente no registra luz: no hay nivel que enlazar. No lo reemplace por cero en logaritmos.' : 'An empty value means the source records no light: there is no level to link. Do not replace it with zero in logs.'}</li>
              <li>{vi ? (es ? '1992 y 2012 son años parciales.' : '1992 and 2012 are partial years.') : (es ? '2009 se reparó a nivel de píxel (tope de saturación).' : '2009 is repaired at the pixel level (top-coding).')}</li>
              <li>{es ? 'Compare el crecimiento entre las dos series, nunca sus niveles.' : 'Compare growth between the two series, never their levels.'}</li>
            </ul>
            <a class="mt-3 inline-block text-sand hover:underline" href={link('docs', lang, `${ds}/overview`)}>{es ? 'Qué pasa y qué no (en inglés)' : 'What passes and what does not'} →</a>
          </div>
          <div class="card p-5" id="references">
            <h2 class="text-[16px] font-semibold">{es ? 'Cómo citar' : 'How to cite'}</h2>
            <p class="mt-2 text-[13px] text-ink-2 leading-relaxed">{apa(k)}</p>
            <div class="mt-2 flex gap-2"><Copy text={apa(k)} label="APA" done={es ? 'Copiado' : 'Copied'} /><Copy text={bibtex(k)} label="BibTeX" done={es ? 'Copiado' : 'Copied'} /></div>
            <p class="mt-3 text-[13px] text-ink-2">{es ? 'Con el panel original del que parte:' : 'With the original panel it starts from:'} {apa(orig)}</p>
            <p class="mt-2 text-[13px] text-ink-2">{es ? 'Y su fuente:' : 'And its source:'} {CITE[k].source} <a class="text-sand underline decoration-sand/40 hover:decoration-sand" href={`https://doi.org/${CITE[k].sourceDoi}`}>doi:{CITE[k].sourceDoi}</a></p>
          </div>
        </aside>
      </section>
    </div>
  );
}

function KitView({ lang, files, dataBase, preview, head }: Props & { head: any }) {
  const es = lang === 'es';
  const zip = files.find((f) => f.ds === 'replication' && f.format === 'zip');
  const readme = files.find((f) => f.ds === 'replication' && f.format === 'md');
  const run = `unzip ntl4bolivia_reharmonization_kit.zip\ncd ntl4bolivia_reharmonization_kit\n./replicate.sh`;
  const repo = `git clone https://github.com/quarcs-lab/ntl4bolivia.git\ncd ntl4bolivia/ntl-reharmonized-bolivia-adm3-viirs-like && ./run_all.sh\ncd ../ntl-reharmonized-bolivia-adm3-dmsp-like && ./run_all.sh`;
  const L = (en: string, esx: string) => (es ? esx : en);
  const inside: [string, string, string][] = [
    ['rasters/', L('The original data: 66 annual night-light GeoTIFFs of Bolivia, 1992–2024, on each source\'s own grid, values unchanged, with their checksums.', 'Los datos originales: 66 GeoTIFF anuales de luces nocturnas de Bolivia, 1992–2024, en la grilla de cada fuente, sin cambiar sus valores, con sus sumas.'), ''],
    ['ntl-popweighted-…/', L('The files the pipelines read from the two published (original) panels: the panel, the boundaries, the census tables, and each folder\'s SHA256SUMS.', 'Los archivos que los pipelines leen de los dos paneles publicados (originales): el panel, los límites, las tablas censales y el SHA256SUMS de cada carpeta.'), ''],
    ['ntl-reharmonized-bolivia-adm3-viirs-like/', L('The VIIRS-like package: code, locked environment, documentation, its downloaded inputs (WorldPop 2024, monthly crops) and its published outputs.', 'El paquete VIIRS-like: código, entorno fijado, documentación, sus insumos descargados (WorldPop 2024, recortes mensuales) y sus salidas publicadas.'), ''],
    ['ntl-reharmonized-bolivia-adm3-dmsp-like/', L('The DMSP-like package: code, locked environment, documentation and published outputs.', 'El paquete DMSP-like: código, entorno fijado, documentación y salidas publicadas.'), ''],
    ['replicate.sh, compare_outputs.py', L('Run both packages, then compare every new output with the published one.', 'Ejecutan ambos paquetes y comparan cada salida nueva con la publicada.'), ''],
  ];
  return (
    <div class="pt-8">
      {head}
      <h1 class="mt-4 text-[34px] font-semibold tracking-tight">{L('Replicate the reharmonization', 'Replicar la rearmonización')}</h1>
      <p class="mt-2 text-ink-2 max-w-[80ch]">{L('One zip holds both reharmonized packages, the original data they start from, and a script that rebuilds both panels and compares them with the published ones. Nothing is downloaded during the run apart from the locked Python packages.',
        'Un zip contiene ambos paquetes rearmonizados, los datos originales de los que parten y un script que reconstruye ambos paneles y los compara con los publicados. Durante la ejecución no se descarga nada salvo los paquetes de Python fijados.')}</p>
      <section class="mt-8 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1fr)_400px] items-start">
        <div class="grid gap-4 min-w-0">
          <div class="card p-6">
            <div class="flex flex-wrap items-center gap-3">
              <div class="min-w-0 flex-1">
                <h2 class="text-[18px] font-semibold">ntl4bolivia_reharmonization_kit.zip</h2>
                {zip && <p class="text-[12px] text-ink-3 num mt-0.5 break-all">{bytes(zip.bytes, lang)} · sha256 {zip.sha256}</p>}
              </div>
              {zip && (preview ? <span class="btn btn-primary opacity-60">{L('Download', 'Descargar')}</span>
                : <a class="btn btn-primary" href={`${dataBase}${zip.path}`} download="">{L('Download the kit', 'Descargar el kit')}</a>)}
              {readme && !preview && <a class="btn" href={`${dataBase}${readme.path}`} target="_blank">README</a>}
            </div>
            <h3 class="mt-6 text-[15px] font-semibold">{L('Run it', 'Ejecutarlo')}</h3>
            <pre class="mt-2 text-[12.5px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]"><code>{run}</code></pre>
            <div class="mt-2 flex justify-end"><Copy text={run} label={L('Copy', 'Copiar')} done={L('Copied', 'Copiado')} /></div>
            <ol class="mt-2 list-decimal pl-5 grid gap-1.5 text-[14px] text-ink-2">
              <li>{L('It keeps a copy of the published outputs in published/.', 'Guarda una copia de las salidas publicadas en published/.')}</li>
              <li>{L('It rebuilds the VIIRS-like package (about 6 minutes, 7 GB of memory). Its first step checks every input against its SHA-256 and stops on any mismatch.', 'Reconstruye el paquete VIIRS-like (unos 6 minutos, 7 GB de memoria). Su primer paso verifica cada insumo contra su SHA-256 y se detiene ante cualquier diferencia.')}</li>
              <li>{L('It rebuilds the DMSP-like package (about 4 minutes). It reads two results of the VIIRS-like package: the January 2017 offset and the corrected images.', 'Reconstruye el paquete DMSP-like (unos 4 minutos). Lee dos resultados del paquete VIIRS-like: el desfase de enero de 2017 y las imágenes corregidas.')}</li>
              <li>{L('It compares every new output with the published one and ends with REPRODUCED or NOT REPRODUCED.', 'Compara cada salida nueva con la publicada y termina con REPRODUCED o NOT REPRODUCED.')}</li>
            </ol>
            <div class="mt-5 rounded-xl border border-[#7fe3d6]/30 bg-[#7fe3d6]/[.06] p-4 text-[13.5px] text-ink-2">
              <span class="text-ink font-semibold">{L('Tested on 2026-12-03.', 'Probado el 2026-12-03.')}</span>{' '}
              {L('Unzipped into an empty folder on macOS (Apple silicon): 12.8 minutes, peak memory 7.3 GB, REPRODUCED. All 31 outputs that are not JSON (panels, dictionaries, link tables, figures, the 13 corrected images) were byte-identical; the results of the JSON files matched to 2e-16.',
                'Descomprimido en una carpeta vacía en macOS (Apple silicon): 12,8 minutos, memoria máxima 7,3 GB, REPRODUCED. Las 31 salidas que no son JSON (paneles, diccionarios, tablas de enlaces, figuras, las 13 imágenes corregidas) fueron idénticas byte a byte; los resultados de los JSON coincidieron hasta 2e-16.')}
            </div>
          </div>
          <div class="card p-6">
            <h2 class="text-[17px] font-semibold">{L('What is inside', 'Qué contiene')}</h2>
            <p class="mt-1 text-[13.5px] text-ink-2">{L('The folders mirror the repository, so every script finds its inputs where it expects them.', 'Las carpetas reproducen el repositorio, así que cada script encuentra sus insumos donde los espera.')}</p>
            <dl class="mt-3 grid gap-3 text-[13.5px]">
              {inside.map(([f, d]) => <div><dt class="font-mono text-[12.5px] text-ink">{f}</dt><dd class="text-ink-2 mt-0.5">{d}</dd></div>)}
            </dl>
            <p class="mt-4 text-[13px] text-ink-3">{L('The corrected images V* are left out to keep the zip under 95 MB: the run rebuilds them and checks each one against the published checksum.', 'Las imágenes corregidas V* quedan fuera para mantener el zip bajo 95 MB: la ejecución las reconstruye y verifica cada una contra la suma publicada.')}</p>
          </div>
          <div class="card p-6">
            <h2 class="text-[17px] font-semibold">{L('Or from the repository', 'O desde el repositorio')}</h2>
            <p class="mt-1 text-[13.5px] text-ink-2">{L('The repository holds the same files. Each package\'s REPLICATION.md lists its steps, what each reads and writes, and which output each number in METHODS.md comes from.', 'El repositorio contiene los mismos archivos. El REPLICATION.md de cada paquete enumera sus pasos, qué lee y escribe cada uno, y de qué salida sale cada cifra de METHODS.md.')}</p>
            <pre class="mt-3 text-[12.5px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]"><code>{repo}</code></pre>
            <div class="mt-3 flex flex-wrap gap-2">
              <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, 'viirs-like-reharmonized/replication')}>REPLICATION · VIIRS-like</a>
              <a class="btn !py-1.5 text-[13px]" href={link('docs', lang, 'dmsp-like-reharmonized/replication')}>REPLICATION · DMSP-like</a>
            </div>
          </div>
        </div>
        <aside class="grid grid-cols-1 gap-4 lg:sticky lg:top-[76px] min-w-0">
          <div class="card p-5 text-[13.5px] text-ink-2">
            <h2 class="text-[16px] font-semibold text-ink">{L('Requirements', 'Requisitos')}</h2>
            <ul class="mt-2 list-disc pl-4 grid gap-1.5">
              <li>{L('macOS or Linux (on Windows, WSL), with bash and shasum.', 'macOS o Linux (en Windows, WSL), con bash y shasum.')}</li>
              <li><a class="text-sand hover:underline" href="https://docs.astral.sh/uv/">uv</a>{L(': it installs Python 3.14 and the exact package versions in each uv.lock (network needed once).', ': instala Python 3.14 y las versiones exactas de cada uv.lock (necesita red una vez).')}</li>
              <li>{L('About 8 GB of memory and 3 GB of free disk.', 'Unos 8 GB de memoria y 3 GB de disco libre.')}</li>
              <li>{L('About 13 minutes.', 'Unos 13 minutos.')}</li>
            </ul>
          </div>
          <div class="card p-5 text-[13.5px] text-ink-2">
            <h2 class="text-[16px] font-semibold text-ink">{L('On another machine', 'En otra máquina')}</h2>
            <p class="mt-2">{L('Floating-point sums and the DMSP-like emulator\'s trees can change the last digits on another platform. The comparison accepts relative differences up to 1e-6, reports figures that differ without failing, and prints the largest difference it finds in each file.',
              'Las sumas en coma flotante y los árboles del emulador DMSP-like pueden cambiar los últimos dígitos en otra plataforma. La comparación acepta diferencias relativas de hasta 1e-6, informa sin fallar las figuras que difieren e imprime la mayor diferencia de cada archivo.')}</p>
          </div>
          <div class="card p-5 text-[13.5px] text-ink-2">
            <h2 class="text-[16px] font-semibold text-ink">{L('Further back', 'Más atrás')}</h2>
            <p class="mt-2">{L('The kit starts from the annual rasters and the published panels. How those were built is documented with the original panels: the Earth Engine scripts, the zonal statistics and their own replication levels.',
              'El kit parte de los rásteres anuales y los paneles publicados. Cómo se construyeron se documenta con los paneles originales: los scripts de Earth Engine, la estadística zonal y sus propios niveles de replicación.')}</p>
            <a class="mt-2 inline-block text-sand hover:underline" href={link('docs', lang, 'viirs-like/replication')}>{L('Replication of the original panels', 'Replicación de los paneles originales')} →</a>
          </div>
        </aside>
      </section>
    </div>
  );
}
