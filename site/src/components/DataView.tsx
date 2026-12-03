// Downloads for one dataset: every file from catalog.json (sizes and SHA-256 computed by the build),
// grouped, with code snippets that read the files straight from this site.
import { useState } from 'preact/hooks';
import { bytes, int, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { apa, bibtex, CITE } from '../lib/cite';
import { SERIES } from '../lib/palette';
import { t } from '../i18n/ui';

type Entry = { path: string; ds: string; group: string; format: string; bytes: number; sha256: string; rows: number | null; cols: number | null; title: { en: string; es: string } };
type DS = 'viirs-like' | 'dmsp-like' | 'shared';
type Props = { lang: Lang; ds: DS; files: Entry[]; siteUrl: string; dataBase: string; preview?: boolean };
const LABEL: Record<DS, [string, string]> = { 'viirs-like': ['VIIRS-like', 'VIIRS-like'], 'dmsp-like': ['DMSP-like', 'DMSP-like'], shared: ['Shared files', 'Archivos comunes'] };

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

export default function DataView({ lang, ds, files, siteUrl, dataBase, preview }: Props) {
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
      <div class="flex flex-wrap items-center gap-2">
        <span class="w-3 h-3 rounded-full" style={{ background: shared ? '#a9bebb' : SERIES[k] }} />
        <div class="eyebrow">{s.nav.data}</div>
        <div class="seg ml-3">
          {(['viirs-like', 'dmsp-like', 'shared'] as const).map((d) => <a href={link('data', lang, d)} aria-current={d === ds ? 'page' : undefined} class="px-3 py-1.5 rounded-lg text-[13px] whitespace-nowrap" style={d === ds ? { background: '#1b3c42', color: '#f2f7f6' } : { color: '#a9bebb' }}>{LABEL[d][es ? 1 : 0]}</a>)}
        </div>
      </div>
      <h1 class="mt-3 text-[34px] font-semibold tracking-tight">{shared ? (es ? 'Archivos comunes a ambas series' : 'Files shared by both series') : es ? `Descargar la serie ${name}` : `Download the ${name} series`}</h1>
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
