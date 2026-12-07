// The Methods page: how the four datasets and their zonal statistics are made, from satellite pixels to municipal
// values, and how the two reharmonized datasets link the two eras of each series (two links per unit: one for the
// area statistics, one for the people statistics). Rendered at build time, no client code. Numbers come from the
// generated data (evaluation.json, meta.json, link.json); each dataset's METHODS.md has the rest.
import { DATASETS, SERIES_KEYS, isRH, seriesOf, dsOf, type DatasetId, type Family, type SeriesKey } from '../lib/eras';
import type { SeriesMeta, Stat } from '../lib/data';
import { evalId, type Evaluation } from '../lib/evaluation';
import { SERIES } from '../lib/palette';
import { bytes, fmt, int, type Lang } from '../lib/format';
import { asset, link, linkQ } from '../lib/links';
import { t as ui } from '../i18n/ui';
import { GROUP_LABEL, groupOf } from '../lib/statistics';
import { REPO } from './Footer';

export type LinkStats = { identified: number; dark: number; sdMedian: number };
export type Kit = { path: string; bytes: number; sha256: string } | null;
type Props = { lang: Lang; ev: Evaluation; series: Record<SeriesKey, SeriesMeta>; titles: Record<DatasetId, string>; counts: Record<DatasetId, number>;
  catalogue: Stat[]; links: Partial<Record<DatasetId, Record<Family, LinkStats>>>; kit: Kit };
const UNIT_TEXT: Record<Lang, Record<string, string>> = {
  en: { bright: 'light (nW/cm²/sr or DN)', sum: 'light × pixels', pc: 'light per person', count: 'pixels', clusters: 'clusters', persons: 'people', share: 'share', ratio: 'unitless' },
  es: { bright: 'luz (nW/cm²/sr o DN)', sum: 'luz × píxeles', pc: 'luz por persona', count: 'píxeles', clusters: 'grupos', persons: 'personas', share: 'proporción', ratio: 'sin unidades' },
};

/** The three views of the inequality statistics (2.2): column prefix, name, pixels, weight, value. */
type T2 = [string, string];
const VIEWS: [string, string, string, T2, T2, T2][] = [
  ['ntl', 'Area', 'Área', ['land pixels (no water, no salt flats), dark ones as 0', 'píxeles de tierra (sin agua ni salares), los oscuros como 0'], ['1', '1'], ['light x', 'luz x']],
  ['ntl_pw', 'People', 'Población', ['pixels with people', 'píxeles con gente'], ['people p (WorldPop 2024)', 'personas p (WorldPop 2024)'], ['light x: the light people live under', 'luz x: la luz bajo la que vive la gente']],
  ['ntl_lpp', 'Light per person', 'Luz por persona', ['pixels with people', 'píxeles con gente'], ['people p', 'personas p'], ['x / p: the pixel’s light shared among its residents', 'x / p: la luz del píxel repartida entre sus residentes']],
];
/** The groups of the inequality statistics by their view (statistics.json), and the yearly-people ones. */
const VIEW_GROUP: [string, string, string][] = [['ntl', 'Area', 'Área'], ['ntl_pw', 'People', 'Población'], ['ntl_lpp', 'Light per person', 'Luz por persona'],
  ['nldi', 'People against light', 'Gente frente a luz'], ['spatial', 'Spatial structure', 'Estructura espacial'], ['lpp', 'Left out of light per person', 'Fuera de la luz por persona'],
  ['settle', 'Between settlements', 'Entre asentamientos'], ['tv', 'Yearly people (2015–2024)', 'Población de cada año (2015–2024)']];

export default function MethodsView({ lang, ev, series, titles, counts, catalogue, links, kit }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = ui(lang);
  const H2 = ({ id, n, children }: { id: string; n: number; children: any }) => (
    <div id={id} class="scroll-mt-24 mt-14"><div class="eyebrow">{n}</div><h2 class="mt-1 text-[26px] font-semibold tracking-tight">{children}</h2></div>);
  const P = ({ children }: { children: any }) => <p class="mt-3 text-[15px] text-ink-2 leading-relaxed max-w-[860px]">{children}</p>;
  const Code = ({ children }: { children: any }) => <code class="text-[13px] text-ink font-mono">{children}</code>;
  const toc: [string, string][] = [['datasets', L('The four datasets', 'Los cuatro conjuntos')], ['series', L('The two light series', 'Las dos series de luz')],
    ['aggregation', L('From pixels to a municipal value', 'Del píxel al valor municipal')], ['statistics', L('The statistics', 'Los estadísticos')], ['seam', L('The seam', 'La costura')],
    ['reharmonization', L('Reharmonization', 'Rearmonización')], ['monthly', L('The monthly datasets', 'Los conjuntos mensuales')], ['inequality', L('Inequality inside the units', 'Desigualdad dentro de las unidades')], ['evaluation', L('The evaluation', 'La evaluación')], ['replicate', L('Replication', 'Replicación')],
    ['documents', L('The full documents', 'Los documentos completos')]];
  const orig = (sk: SeriesKey) => dsOf(sk, 'original');
  const viewOf = (st: Stat) => (st.view ? (st.id.endsWith('_tv') ? 'tv' : st.view) : null);
  const byView = VIEW_GROUP.map(([v, en, sp]) => [en, sp, catalogue.filter((st) => viewOf(st) === v)] as [string, string, Stat[]]).filter((g) => g[2].length > 0);

  return (
    <div class="pb-10 grid lg:grid-cols-[200px_minmax(0,1fr)] gap-8">
      <nav class="hidden lg:block sticky top-[84px] self-start text-[13px]" aria-label={L('On this page', 'En esta página')}>
        <div class="eyebrow mb-2">{L('On this page', 'En esta página')}</div>
        <ol class="grid gap-1">{toc.map(([id, l], k) => <li><a class="text-ink-2 hover:text-ink" href={`#${id}`}><span class="text-ink-3 num mr-1.5">{k + 1}</span>{l}</a></li>)}</ol>
      </nav>
      <div class="min-w-0">
        <header class="pt-10 max-w-[860px]">
          <div class="eyebrow">{s.nav.methods}</div>
          <h1 class="mt-2 text-[34px] sm:text-[42px] font-semibold tracking-tight leading-[1.1]">{L('From satellite pixels to four datasets and many statistics', 'De los píxeles satelitales a cuatro conjuntos y muchos estadísticos')}</h1>
          <P>{L('All four datasets come from one pipeline. They share the units, the land and population layers, the brightness fifths and the benchmarks. Each carries many zonal statistics per municipality and year, computed over the same pixels: the plain and population-weighted means, totals, extremes, percentiles, spread and the extent of light, and, since 2.2, the inequality of light inside each unit. This page explains the method in plain words; each dataset’s METHODS document gives every step, formula and number.',
            'Los cuatro conjuntos salen de un mismo proceso. Comparten las unidades, las capas de tierra y de población, los quintos de brillo y los indicadores de referencia. Cada uno lleva muchos estadísticos zonales por municipio y año, calculados sobre los mismos píxeles: las medias simple y ponderada por población, totales, extremos, percentiles, dispersión y la extensión de la luz, y, desde 2.2, la desigualdad de la luz dentro de cada unidad. Esta página explica el método en palabras sencillas; el documento METHODS de cada conjunto da cada paso, fórmula y cifra.')}</P>
        </header>

        <H2 id="datasets" n={1}>{L('The four datasets', 'Los cuatro conjuntos de datos')}</H2>
        <P>{L('Two light series and two treatments of the seam between satellite eras: 2 × 2. A dataset is a panel of 343 units × 33 years with one column per statistic; any statistic is chosen on the site.',
          'Dos series de luz y dos tratamientos de la costura entre eras satelitales: 2 × 2. Un conjunto es un panel de 343 unidades × 33 años con una columna por estadístico; cualquier estadístico se elige en el sitio.')}</P>
        <div class="mt-4 card overflow-x-auto max-w-[860px]">
          <table class="w-full text-[13.5px] min-w-[560px]">
            <thead class="text-ink-3 text-left"><tr><th class="font-normal p-3">{s.series}</th>{(['original', 'reharmonized'] as const).map((k) => <th class="font-normal p-3">{s.kind[k]}</th>)}</tr></thead>
            <tbody>{SERIES_KEYS.map((sk) => (
              <tr class="border-t border-white/[.06]">
                <td class="p-3"><span class="inline-block w-2.5 h-2.5 rounded-full mr-2 align-middle" style={{ background: SERIES[sk] }} />{s.ds[sk]}</td>
                {(['original', 'reharmonized'] as const).map((k) => {
                  const d = dsOf(sk, k);
                  return <td class="p-3"><a class="font-mono text-[12.5px] hover:underline" href={link('data', lang, d)}>{d}</a><div class="text-[12px] text-ink-3">{counts[d]} {L('statistics', 'estadísticos')}</div></td>;
                })}
              </tr>
            ))}</tbody>
          </table>
        </div>
        <ul class="mt-4 grid gap-1.5 text-[14px] text-ink-2 list-disc pl-5 max-w-[860px]">
          <li><strong class="text-ink">{s.kind.original}</strong>: {L('the source’s values, as published. Its two eras come from different instruments, so change is read within one era.', 'los valores de la fuente, tal como se publicaron. Sus dos eras vienen de instrumentos distintos, así que el cambio se lee dentro de una era.')}</li>
          <li><strong class="text-ink">{s.kind.reharmonized}</strong>: {L('era 1 is put on era 2’s scale, unit by unit, with a 95 % interval, and the January 2017 step is removed. It carries the statistics a link can rescale, and the inequality statistics computed again on its own images (section 8).', 'la era 1 pasa a la escala de la era 2, unidad por unidad, con un intervalo del 95 %, y se quita el salto de enero de 2017. Lleva los estadísticos que un enlace puede reescalar, y los estadísticos de desigualdad calculados otra vez sobre sus propias imágenes (sección 8).')}</li>
          <li><strong class="text-ink">{s.familyLong.mean}</strong>: {L('computed over the unit’s land pixels, each counting once and a dark pixel as 0. They describe the territory; the plain mean is their headline.', 'calculados sobre los píxeles de tierra de la unidad, cada uno una vez y un píxel oscuro como 0. Describen el territorio; la media simple es su titular.')}</li>
          <li><strong class="text-ink">{s.familyLong.pw}</strong>: {L('each pixel weighted by the people who live in it (WorldPop 2024). They describe the light where people live; the PW mean is their headline.', 'cada píxel ponderado por las personas que viven en él (WorldPop 2024). Describen la luz donde vive la gente; la media ponderada es su titular.')}</li>
        </ul>

        <H2 id="series" n={2}>{L('The two light series', 'Las dos series de luz')}</H2>
        <div class="mt-4 grid gap-4 md:grid-cols-2">
          {SERIES_KEYS.map((sk) => {
            const m = series[sk];
            return (
              <div class="card p-5">
                <div class="flex items-center gap-2"><span class="w-3 h-3 rounded-full" style={{ background: SERIES[sk] }} /><h3 class="text-[17px] font-semibold">{m.label}</h3></div>
                <div class="mt-1 text-[13px] text-ink-3">{m.source} · <a class="hover:underline" href={`https://doi.org/${m.doi}`}>doi:{m.doi}</a></div>
                <dl class="mt-3 grid grid-cols-[110px_minmax(0,1fr)] gap-x-3 gap-y-1.5 text-[13.5px]">
                  <dt class="text-ink-3">{L('Pixel', 'Píxel')}</dt><dd>{m.pixel}</dd>
                  <dt class="text-ink-3">{L('Unit', 'Unidad')}</dt><dd>{m.unit}</dd>
                  {m.eras.map((e) => <><dt class="text-ink-3">{L('Era', 'Era')} {e.id}</dt><dd>{e.from}–{e.to}: {e[lang]}</dd></>)}
                  <dt class="text-ink-3">{L('Seam', 'Costura')}</dt><dd>{(m as any).seam?.join(' → ')}</dd>
                  {(m as any).partial?.length > 0 && <><dt class="text-ink-3">{L('Partial years', 'Años parciales')}</dt><dd>{(m as any).partial.join(', ')} {L('(April–December only)', '(solo abril–diciembre)')}</dd></>}
                </dl>
                <p class="mt-3 text-[13.5px] text-ink-2 leading-relaxed">{sk === 'viirs-like'
                  ? L('Era 1 is a reconstruction that a neural network makes from DMSP-OLS images; era 2 is VIIRS observations. The VIIRS input changes in January 2017, and dim pixels step up.',
                    'La era 1 es una reconstrucción que una red neuronal hace a partir de imágenes DMSP-OLS; la era 2 son observaciones VIIRS. El insumo VIIRS cambia en enero de 2017 y los píxeles tenues suben un escalón.')
                  : L('Era 1 is DMSP-OLS observations, corrected for blooming and top coding; era 2 maps VIIRS composites to DMSP-like digital numbers with a model. The 2009 composite lacks its top-coded light, and the derived era inherits the January 2017 VIIRS step.',
                    'La era 1 son observaciones DMSP-OLS, corregidas por desborde y saturación; la era 2 convierte compuestos VIIRS a números digitales DMSP-like con un modelo. Al compuesto de 2009 le falta la luz corregida por saturación, y la era derivada hereda el salto VIIRS de enero de 2017.')}</p>
              </div>
            );
          })}
        </div>

        <H2 id="aggregation" n={3}>{L('From pixels to a municipal value', 'Del píxel al valor municipal')}</H2>
        <ol class="mt-4 grid gap-3 max-w-[860px] text-[14.5px] text-ink-2 leading-relaxed list-decimal pl-5">
          <li><strong class="text-ink">{L('The grid and the units.', 'La grilla y las unidades.')}</strong> {L('Everything is computed on the light source’s own grid. A pixel belongs to the unit that contains its centre, so each pixel counts once and the 343 units add up to the country. Earth Engine’s assignment is reproduced locally from fingerprints, so every engine counts the same pixels.',
            'Todo se calcula en la propia grilla de la fuente de luz. Un píxel pertenece a la unidad que contiene su centro, así que cada píxel cuenta una vez y las 343 unidades suman el país. La asignación de Earth Engine se reproduce localmente a partir de huellas, así que todos los motores cuentan los mismos píxeles.')}</li>
          <li><strong class="text-ink">{L('The land mask (plain mean).', 'La máscara de tierra (media simple).')}</strong> {L('Permanent water of each year (JRC Global Surface Water, at least half of the pixel; 2022–2024 use 2021) and salt flats (a physical rule on MODIS albedo and NDVI, slope and elevation) are left out.',
            'Se excluyen el agua permanente de cada año (JRC Global Surface Water, al menos la mitad del píxel; 2022–2024 usan 2021) y los salares (una regla física sobre el albedo y el NDVI de MODIS, la pendiente y la altitud).')}</li>
          <li><strong class="text-ink">{L('Plain mean', 'Media simple')}.</strong> <Code>ntl_mean</Code> = Σ x / N {L('over the unit’s land pixels, with x = 0 where the source is dark.', 'sobre los píxeles de tierra de la unidad, con x = 0 donde la fuente está oscura.')}</li>
          <li><strong class="text-ink">{L('PW mean', 'Media ponderada por población')}.</strong> <Code>ntl_pw</Code> = Σ wᵢ xᵢ / Σ wᵢ{L(', w the people per light pixel: WorldPop R2025A 2024 (100 m, constrained to buildings) summed onto the light grid. The weight is the same in every year, so the measure moves only with light. No mask: unpopulated pixels have no weight.',
            ', w las personas por píxel de luz: WorldPop R2025A 2024 (100 m, restringido a edificios) sumado sobre la grilla de luz. El peso es el mismo cada año, así que la medida solo se mueve con la luz. Sin máscara: los píxeles sin población no pesan.')}</li>
          <li><strong class="text-ink">{L('Every other statistic.', 'Todos los demás estadísticos.')}</strong> {L('A local zonal engine computes them over the same pixel sets, one year at a time: sums and moments by counting, minimum and maximum exactly, percentiles and the Gini from one sort. Departments and Bolivia are unions of units, so their values are the same statistics over all their pixels, not averages of the units’.',
            'Un motor zonal local los calcula sobre los mismos conjuntos de píxeles, un año a la vez: sumas y momentos por conteo, mínimo y máximo exactos, percentiles y el Gini con un solo ordenamiento. Los departamentos y Bolivia son uniones de unidades, así que sus valores son los mismos estadísticos sobre todos sus píxeles, no promedios de los de las unidades.')}</li>
          <li><strong class="text-ink">{L('Engines that check each other.', 'Motores que se verifican entre sí.')}</strong> {L('The mean and the PW mean are computed in Earth Engine (Python) as in 1.0, recomputed locally and computed again by the same graph in JavaScript, and must agree within 1e-9 (relative) and every count exactly. The local engine is the source of record for the other statistics: Earth Engine re-computes those it can compute exactly (within 1e-9), and a second, independent local implementation re-computes the percentiles, the spread and the Gini. The Earth Engine results are cached, so everything downstream rebuilds without credentials.',
            'La media y la media ponderada se calculan en Earth Engine (Python) como en 1.0, se recalculan localmente y otra vez con el mismo grafo en JavaScript, y deben coincidir dentro de 1e-9 (relativo) y cada conteo exactamente. El motor local es la fuente de registro de los demás estadísticos: Earth Engine recalcula los que puede calcular exactamente (dentro de 1e-9), y una segunda implementación local independiente recalcula los percentiles, la dispersión y el Gini. Los resultados de Earth Engine quedan en caché, así que todo lo posterior se reconstruye sin credenciales.')}</li>
        </ol>

        <H2 id="statistics" n={4}>{L('The statistics', 'Los estadísticos')}</H2>
        <ul class="mt-4 grid gap-1.5 text-[14px] text-ink-2 list-disc pl-5 max-w-[860px]">
          <li>{L('Percentiles of land pixels are the inverted distribution function (type 1): an observed pixel value, x₍ₖ₎ with k = ⌈a·n/100⌉. Population-weighted percentiles are the smallest value whose cumulative population reaches a % of the unit’s people.',
            'Los percentiles de los píxeles de tierra son la función de distribución inversa (tipo 1): un valor observado de píxel, x₍ₖ₎ con k = ⌈a·n/100⌉. Los percentiles ponderados por población son el menor valor cuya población acumulada alcanza el a % de la gente de la unidad.')}</li>
          <li>{L('Standard deviations divide by n (by the population for the PW one); one pixel gives 0. CV = SD / mean; Gini = Σ(2i − n − 1)x₍ᵢ₎ / (n Σx), over land pixels including dark ones. Both are missing, never 0, where the unit has no light.',
            'Las desviaciones estándar dividen por n (por la población en la ponderada); un píxel da 0. CV = DE / media; Gini = Σ(2i − n − 1)x₍ᵢ₎ / (n Σx), sobre los píxeles de tierra, incluidos los oscuros. Ambos faltan, nunca son 0, donde la unidad no tiene luz.')}</li>
          <li>{L('A pixel is lit above 0.4 nW/cm²/sr (VIIRS-like) or above 0 DN (DMSP-like, which also counts pixels above 9 and above 63 DN).',
            'Un píxel está iluminado sobre 0,4 nW/cm²/sr (VIIRS-like) o sobre 0 DN (DMSP-like, que también cuenta los píxeles sobre 9 y sobre 63 DN).')}</li>
          <li>{L('The dashboards list the most useful statistics. A rule frozen before any chart was drawn admits a statistic only when fewer than half of the 343 units share one value in 2024: most units are mostly dark, so the minimum and the low percentiles are nearly constant. Among those admitted, the menu keeps one statistic for each question (decision D47), four of them about inequality inside the unit; the others, many of which order the units almost as a menu statistic does, are in “all statistics” in the Explorer, with a note.',
            'Los tableros listan los estadísticos más útiles. Una regla fijada antes de dibujar cualquier gráfico solo admite un estadístico cuando menos de la mitad de las 343 unidades comparten un valor en 2024: la mayoría de las unidades son casi todo oscuridad, así que el mínimo y los percentiles bajos son casi constantes. Entre los admitidos, el menú conserva un estadístico por pregunta (decisión D47), cuatro de ellos sobre la desigualdad dentro de la unidad; los demás, muchos de los cuales ordenan las unidades casi como un estadístico del menú, están en “todos los estadísticos” del Explorador, con una nota.')}</li>
          <li>{L('Only the plain mean and the PW mean were evaluated (section 9). Every other statistic is offered as computed, “not evaluated”. The inequality statistics of 2.2 are listed in section 8.', 'Solo la media simple y la media ponderada fueron evaluadas (sección 9). Todos los demás estadísticos se ofrecen tal como se calcularon, “no evaluados”. Los estadísticos de desigualdad de 2.2 se listan en la sección 8.')}</li>
        </ul>
        <div class="mt-4 card overflow-x-auto max-w-[960px]">
          <table class="w-full text-[13px] min-w-[720px]">
            <thead class="text-ink-3 text-left"><tr><th class="font-normal p-2.5">{L('Statistic', 'Estadístico')}</th><th class="font-normal p-2.5">{L('Group', 'Grupo')}</th><th class="font-normal p-2.5">{L('Unit', 'Unidad')}</th>
              <th class="font-normal p-2.5">{L('Series', 'Series')}</th><th class="font-normal p-2.5">{L('Reharmonized', 'Rearmonizado')}</th><th class="font-normal p-2.5">{L('Menu', 'Menú')}</th></tr></thead>
            <tbody>{catalogue.filter((st) => st.kind !== 'inequality').map((st) => (
              <tr class="border-t border-white/[.06] align-top">
                <td class="p-2.5"><span class="text-ink">{st[lang].name}</span>{st.evaluated && <span class="ml-1.5 text-turq" title={s.evaluatedTip}>★</span>}<div class="font-mono text-[11.5px] text-ink-3">{st.id}</div></td>
                <td class="p-2.5 text-ink-2">{GROUP_LABEL[lang][groupOf(st)]}</td>
                <td class="p-2.5 text-ink-2">{UNIT_TEXT[lang][st.unit] ?? st.unit}</td>
                <td class="p-2.5 text-ink-2">{st.series.length === 2 ? L('both', 'ambas') : st.series.map((k) => s.ds[k]).join(', ')}</td>
                <td class="p-2.5 text-ink-2">{st.kind === 'size' ? L('identical', 'idéntico') : st.shape ? L('recomputed', 'recalculado') : st.rh ? (st.family === 'pw' ? L('people link', 'enlace de población') : L('area link', 'enlace de área')) : '—'}</td>
                <td class="p-2.5 text-ink-2">{st.menu ? '✓' : ''}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
        <p class="mt-2 text-[12.5px] text-ink-3 max-w-[860px]">{L('★ evaluated. “—”: not in the reharmonized datasets (a link rescales light; it cannot fix counts or shares). “recomputed”: an inequality statistic, computed again on the reharmonized images, with no interval (section 8). Each statistic’s exact definition is in the dataset’s data/variables.csv and DATA_GUIDE.',
          '★ evaluado. “—”: no está en los conjuntos rearmonizados (un enlace reescala la luz; no puede corregir conteos ni proporciones). “recalculado”: un estadístico de desigualdad, calculado otra vez sobre las imágenes rearmonizadas, sin intervalo (sección 8). La definición exacta de cada estadístico está en data/variables.csv y en la DATA_GUIDE del conjunto.')}{' '}
          <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={link('dictionary', lang)}>{L('Every column, in plain words: the Data dictionary', 'Cada columna, en palabras sencillas: el Diccionario de datos')} →</a></p>

        <H2 id="seam" n={5}>{L('The seam: two eras that do not match in Bolivia', 'La costura: dos eras que no coinciden en Bolivia')}</H2>
        <P>{L('Each source checks the join of its two eras at a global scale: per pixel, for cities and in large-area totals. Summed over Bolivia’s municipalities, the eras disagree in a way that depends on brightness. The median change of each brightness fifth across the seam, in the plain mean of the original datasets (log points; evaluation C1):',
          'Cada fuente verifica la unión de sus dos eras a escala global: por píxel, por ciudad y en totales de grandes áreas. Sumadas por municipio en Bolivia, las eras difieren según el brillo. El cambio mediano de cada quinto de brillo a través de la costura, en la media simple de los conjuntos originales (puntos log; criterio C1 de la evaluación):')}</P>
        <div class="mt-4 card overflow-x-auto max-w-[860px]">
          <table class="w-full text-[13.5px] min-w-[560px]">
            <thead class="text-ink-3"><tr><th class="text-left font-normal p-3">{s.dataset}</th><th class="text-left font-normal p-3">{L('Seam', 'Costura')}</th>
              {[1, 2, 3, 4, 5].map((q) => <th class="text-right font-normal p-3">Q{q}</th>)}</tr></thead>
            <tbody>{SERIES_KEYS.map((sk) => {
              const d = orig(sk), c1 = ev.results[evalId(d, 'ntl_mean')].C1;
              return (
                <tr class="border-t border-white/[.06]"><td class="p-3 font-mono text-[12.5px]">{d}</td><td class="p-3 num">{c1.seam.join(' → ')}</td>
                  {[1, 2, 3, 4, 5].map((q) => { const b = c1.by_fifth[q]; return <td class={`p-3 text-right num ${b.fails ? 'text-sand font-semibold' : ''}`}>{b.seam_median_change === null ? '—' : fmt(b.seam_median_change, lang)}</td>; })}</tr>
              );
            })}</tbody>
          </table>
        </div>
        <p class="mt-2 text-[12.5px] text-ink-3 max-w-[860px]">{L('Q1 = the dimmest fifth (common fifths of 2009–2011). Highlighted: the seam ranks beyond the 5 % level among the ordinary within-era changes of the same length. —: no unit of the fifth is lit on both sides.',
          'Q1 = el quinto más tenue (quintos comunes de 2009–2011). Resaltado: la costura queda más allá del nivel del 5 % entre los cambios ordinarios de la misma longitud dentro de una era. —: ninguna unidad del quinto tiene luz a ambos lados.')}</p>
        <P>{L('A change read across the seam mixes the instrument change with real change, more so the dimmer the unit. That is why the site, the API and the MCP server read change within one era in the original datasets.',
          'Un cambio leído a través de la costura mezcla el cambio de instrumento con el cambio real, más cuanto más tenue es la unidad. Por eso el sitio, la API y el servidor MCP leen el cambio dentro de una era en los conjuntos originales.')}</P>

        <H2 id="reharmonization" n={6}>{L('Reharmonization: linking the eras unit by unit', 'Rearmonización: enlazar las eras unidad por unidad')}</H2>
        <ol class="mt-4 grid gap-3 max-w-[860px] text-[14.5px] text-ink-2 leading-relaxed list-decimal pl-5">
          <li><strong class="text-ink">{L('Pixel corrections.', 'Correcciones por píxel.')}</strong> {L('VIIRS-like: from 2017 a constant offset, estimated from split-year trend fits, is subtracted from lit pixels, and from 2012 a common floor treats the dimmest pixels alike. DMSP-like: the 2009 composite is repaired where neighbouring years are near the ceiling, and the January 2017 step of the derived era is removed by the ratio of two emulated images, with and without the VIIRS offset.',
            'VIIRS-like: desde 2017 se resta a los píxeles iluminados un desplazamiento constante, estimado con ajustes de tendencia con quiebre, y desde 2012 un piso común trata igual a los píxeles más tenues. DMSP-like: se repara el compuesto de 2009 donde los años vecinos están cerca del techo, y el salto de enero de 2017 de la era derivada se quita con la razón de dos imágenes emuladas, con y sin el desplazamiento VIIRS.')}</li>
          <li><strong class="text-ink">{L('An emulator for the anchor year.', 'Un emulador para el año ancla.')}</strong> {L('The link compares the two eras in one year, 2013, which only one side observes. VIIRS-like: the reconstruction is carried forward to 2013 with the change of the DMSP-like series (an isotonic regression). DMSP-like: a model trained on 2014 (extremely randomized trees on features of the VIIRS-like image) emulates what the derived series would have shown in 2013.',
            'El enlace compara las dos eras en un año, 2013, que solo un lado observa. VIIRS-like: la reconstrucción se lleva a 2013 con el cambio de la serie DMSP-like (una regresión isotónica). DMSP-like: un modelo entrenado con 2014 (árboles extremadamente aleatorizados sobre rasgos de la imagen VIIRS-like) emula lo que la serie derivada habría mostrado en 2013.')}</li>
          <li><strong class="text-ink">{L('The emulator’s errors.', 'Los errores del emulador.')}</strong> {L('Backtests at placebo seams, where the truth is known, give the error of the emulation by brightness fifth, split into a part common to the fifth and a part of each unit. Both enter the interval.',
            'Pruebas retrospectivas en costuras placebo, donde se conoce la verdad, dan el error de la emulación por quinto de brillo, dividido en una parte común al quinto y una parte propia de cada unidad. Ambas entran en el intervalo.')}</li>
          <li><strong class="text-ink">{L('The raw links, two per unit.', 'Los enlaces brutos, dos por unidad.')}</strong> {L('For each unit, the log of the era-2 value minus the log of the era-1 value in 2013 (one side observed, the other emulated), once for the plain mean and once for the PW mean. A unit is identified when both sides have enough light.',
            'Para cada unidad, el log del valor de la era 2 menos el log del valor de la era 1 en 2013 (un lado observado, el otro emulado), una vez para la media simple y otra para la media ponderada. Una unidad está identificada cuando ambos lados tienen luz suficiente.')}</li>
          <li><strong class="text-ink">{L('Shrinkage.', 'Contracción.')}</strong> {L('Raw links are noisy, most of all in dim units. Each is shrunk toward a prior that depends on the unit’s fifth group and department (a Student-t random effect), as much as its noise warrants. A unit that is not identified takes the prior and its wider variance.',
            'Los enlaces brutos son ruidosos, sobre todo en unidades tenues. Cada uno se contrae hacia un a priori que depende del grupo de quintos y del departamento de la unidad (un efecto aleatorio t de Student), tanto como su ruido lo justifica. Una unidad no identificada toma el a priori y su varianza mayor.')}</li>
          <li><strong class="text-ink">{L('The products, by family.', 'Los productos, por familia.')}</strong> {L('In era 1 each statistic is multiplied by its family’s factor for the unit, exp(link_ln): the area statistics by the link of the plain mean, the people statistics by the link of the PW mean, with the interval exp(link_ln ± 1.96 link_sd); era 2 keeps its corrected values. A unit-year at 0 stays 0 and is flagged dark. Counts, shares, the CV and the Gini do not scale with light, so they are only in the original datasets. The two factors painted on the pixels give two reharmonized images per dataset (Cloud-Optimized GeoTIFFs and public Earth Engine image collections), which aggregate back to the panel exactly.',
            'En la era 1 cada estadístico se multiplica por el factor de su familia para la unidad, exp(link_ln): los estadísticos de área por el enlace de la media simple, los de población por el enlace de la media ponderada, con el intervalo exp(link_ln ± 1,96 link_sd); la era 2 conserva sus valores corregidos. Un unidad-año en 0 sigue en 0 y se marca oscuro. Los conteos, las proporciones, el CV y el Gini no escalan con la luz, así que solo están en los conjuntos originales. Los dos factores pintados sobre los píxeles dan dos imágenes rearmonizadas por conjunto (GeoTIFF optimizados para la nube y colecciones públicas de Earth Engine), que vuelven a agregarse al panel exactamente.')}</li>
          <li><strong class="text-ink">{L('What was evaluated.', 'Qué se evaluó.')}</strong> {L('Each link was fitted and evaluated so that its own headline (the plain mean or the PW mean) is continuous across the seam. The other scaled statistics are linked by their family’s factor and are not evaluated; in VIIRS-like, percentiles near 0 can shift at the seam mechanically, because era 2 has a floor and the linked era 1 does not.',
            'Cada enlace se ajustó y evaluó para que su propio titular (la media simple o la ponderada) sea continuo en la costura. Los demás estadísticos escalados se enlazan con el factor de su familia y no se evalúan; en VIIRS-like, los percentiles cercanos a 0 pueden moverse mecánicamente en la costura, porque la era 2 tiene un piso y la era 1 enlazada no.')}</li>
        </ol>
        <div class="mt-4 card p-5 max-w-[860px] font-mono text-[13px] text-ink-2 leading-[1.9] overflow-x-auto">
          <div>ln L̂ᵢ = ln m(era 2, 2013)ᵢ − ln m(era 1, 2013)ᵢ</div>
          <div>ln Lᵢ = wᵢ ln L̂ᵢ + (1 − wᵢ) xᵢ′β̂,  wᵢ = τᵢ²/(τᵢ² + σᵢ²)</div>
          <div>yᵢₜ(rh) = yᵢₜ × exp(ln Lᵢ),  t {L('in era 1; L of the statistic’s family', 'en la era 1; L de la familia del estadístico')}</div>
          <div>95 %: yᵢₜ × exp(ln Lᵢ ± 1.96 sdᵢ)</div>
        </div>
        <div class="mt-4 card overflow-x-auto max-w-[860px]">
          <table class="w-full text-[13.5px] min-w-[560px]">
            <thead class="text-ink-3"><tr><th class="text-left font-normal p-3">{s.dataset}</th><th class="text-left font-normal p-3">{L('Link', 'Enlace')}</th><th class="text-right font-normal p-3">{L('Own link identified', 'Enlace propio identificado')}</th>
              <th class="text-right font-normal p-3">{L('Median link s.d.', 'Mediana de la d.e. del enlace')}</th><th class="text-right font-normal p-3">{L('Dark unit-years', 'Unidad-años oscuros')}</th></tr></thead>
            <tbody>{DATASETS.filter(isRH).flatMap((d) => (['mean', 'pw'] as const).map((f) => {
              const x = links[d]?.[f];
              return x ? <tr class="border-t border-white/[.06]"><td class="p-3 font-mono text-[12.5px]">{f === 'mean' ? <a class="hover:underline" href={link('data', lang, d)}>{d}</a> : ''}</td>
                <td class="p-3 text-ink-2">{f === 'pw' ? L('people (PW mean)', 'población (media ponderada)') : L('area (plain mean)', 'área (media simple)')}</td>
                <td class="p-3 text-right num">{x.identified} {L('of', 'de')} 343</td><td class="p-3 text-right num">{fmt(x.sdMedian, lang)}</td><td class="p-3 text-right num">{int(x.dark, lang)}</td></tr> : null;
            }))}</tbody>
          </table>
        </div>
        <p class="mt-2 text-[12.5px] text-ink-3 max-w-[860px]">{L('Read from each dataset’s links (data/links.csv, one row per unit and family). The s.d. is on the log scale: 0.3 is an interval of about ×/÷ 1.8.',
          'Leído de los enlaces de cada conjunto (data/links.csv, una fila por unidad y familia). La d.e. está en escala log: 0,3 es un intervalo de aproximadamente ×/÷ 1,8.')}</p>

        <H2 id="monthly" n={7}>{L('The monthly datasets (2.1)', 'Los conjuntos mensuales (2.1)')}</H2>
        <P>{L('NTL4Bolivia 2.1 adds two monthly datasets: the same pipeline applied to Cheng et al.’s monthly VIIRS-like images, every month from April 1992 to December 2024 (393 months). They keep the annual VIIRS-like dataset’s units, grid, land and population layers and statistics. The months to March 2012 are reconstructed from DMSP and those from April 2012 are VIIRS, so the monthly seam falls between March and April 2012.',
          'NTL4Bolivia 2.1 añade dos conjuntos mensuales: el mismo proceso aplicado a las imágenes mensuales VIIRS-like de Cheng et al., cada mes de abril de 1992 a diciembre de 2024 (393 meses). Conservan las unidades, la grilla, las capas de tierra y de población y los estadísticos del conjunto anual VIIRS-like. Los meses hasta marzo de 2012 se reconstruyen a partir de DMSP y los de abril de 2012 en adelante son VIIRS, así que la costura mensual cae entre marzo y abril de 2012.')}</P>
        <P>{L('Four flags mark months to read with care. ', 'Cuatro señales marcan los meses que hay que leer con cuidado. ')}<Code>flag_obs_gap</Code>{L(': more than a tenth of the unit’s usual light had no clear-sky VIIRS observation, which the source records as 0, so the month reads dark (mostly in the rains). ', ': más de una décima parte de la luz habitual de la unidad no tuvo observación VIIRS sin nubes, que la fuente registra como 0, así que el mes se lee oscuro (sobre todo en la época de lluvias). ')}
          <Code>flag_fire</Code>{L(': more than a tenth of the month’s light fell on pixels with an active fire (NASA FIRMS); the source does not remove fires. ', ': más de una décima parte de la luz del mes cayó en píxeles con un incendio activo (NASA FIRMS); la fuente no quita los incendios. ')}
          <Code>flag_repeat_months</Code>{L(': a reconstructed month that repeats another month of the same year exactly. ', ': un mes reconstruido que repite exactamente otro mes del mismo año. ')}
          <Code>flag_viirs_2012</Code>{L(': April to December 2012, the first VIIRS months, which sit low.', ': abril a diciembre de 2012, los primeros meses VIIRS, que quedan bajos.')}</P>
        <P>{L('Amendment 2 of the evaluation, frozen before it ran, checked the seam with same-month changes and with the one-month jump after the seasons are taken out. The original failed, so the reharmonized monthly dataset links era 1 to era 2 unit by unit, by links re-fitted on the months’ yearly means, with a 95 % interval in era 1 as in the annual datasets. A seam remains in the middle fifths of brightness, and the January 2017 step is reduced, not removed. The months do not average exactly to the annual datasets: use the annual datasets for yearly levels and growth, and the months for seasons and short shocks, within one era.',
          'La enmienda 2 de la evaluación, congelada antes de ejecutarse, examinó la costura con cambios del mismo mes y con el salto de un mes tras quitar las estaciones. El original falló, así que el conjunto mensual rearmonizado enlaza la era 1 con la era 2 unidad por unidad, con enlaces reajustados sobre las medias anuales de los meses y un intervalo del 95 % en la era 1, como los conjuntos anuales. Queda una costura en los quintos intermedios de brillo, y el escalón de enero de 2017 se reduce, no desaparece. Los meses no promedian exactamente los conjuntos anuales: use los anuales para niveles y crecimiento por año, y los meses para estaciones y choques breves, dentro de una era.')}</P>
        <div class="mt-4 flex flex-wrap gap-2">
          <a class="btn" href={link('monthly', lang)}>{L('Monthly series', 'Series mensuales')} →</a>
          <a class="btn" href={link('evaluation', lang) + '#monthly'}>{L('The seam check (amendment 2)', 'La prueba de la costura (enmienda 2)')}</a>
          <a class="btn" href={link('docs', lang, 'viirs-like-monthly-original/methods')}>{L('METHODS of the monthly original', 'METHODS del mensual original')}</a>
          <a class="btn" href={link('docs', lang, 'viirs-like-monthly-reharmonized/methods')}>{L('METHODS of the monthly reharmonized', 'METHODS del mensual rearmonizado')}</a>
        </div>

        <H2 id="inequality" n={8}>{L('Inequality inside the units (2.2)', 'Desigualdad dentro de las unidades (2.2)')}</H2>
        <P>{L('NTL4Bolivia 2.2 adds statistics of how light is spread inside each municipality and territory, for studies of regional inequality within units. They are columns of the same panels, in all six datasets, computed over the same pixels as every other statistic. Each view is one distribution: a value k over pixels with weights w.',
          'NTL4Bolivia 2.2 añade estadísticos de cómo se reparte la luz dentro de cada municipio y territorio, para estudios de desigualdad regional dentro de las unidades. Son columnas de los mismos paneles, en los seis conjuntos, calculadas sobre los mismos píxeles que todos los demás estadísticos. Cada vista es una distribución: un valor k sobre píxeles con pesos w.')}</P>
        <div class="mt-4 card overflow-x-auto max-w-[860px]">
          <table class="w-full text-[13px] min-w-[620px]">
            <thead class="text-ink-3 text-left"><tr><th class="font-normal p-2.5">{L('View', 'Vista')}</th><th class="font-normal p-2.5">{L('Pixels', 'Píxeles')}</th>
              <th class="font-normal p-2.5">{L('Weight w', 'Peso w')}</th><th class="font-normal p-2.5">{L('Value k', 'Valor k')}</th><th class="font-normal p-2.5">{L('Columns', 'Columnas')}</th></tr></thead>
            <tbody>{VIEWS.map(([key, en, sp, px, w, k]) => (
              <tr class="border-t border-white/[.06] align-top">
                <td class="p-2.5 text-ink">{L(en, sp)}</td><td class="p-2.5 text-ink-2">{L(...px)}</td><td class="p-2.5 text-ink-2">{L(...w)}</td><td class="p-2.5 text-ink-2">{L(...k)}</td>
                <td class="p-2.5 whitespace-nowrap"><Code>{key}_</Code></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
        <ul class="mt-4 grid gap-1.5 text-[14px] text-ink-2 list-disc pl-5 max-w-[860px]">
          <li><strong class="text-ink">{L('The indices of each view.', 'Los índices de cada vista.')}</strong> {L('The Gini (tied values merged into one step of the Lorenz curve, so nothing depends on how ties are ordered), the CV, the Theil T, the Atkinson index (ε = 0.5), the Hoover index, the shares of the top 10 % and 1 % of the weight (the Lorenz curve linear inside a step) and, among the lit pixels only, the Gini, the Theil T and the mean log deviation (MLD), the _lit columns. An index that is the same in almost every unit was left out, with the evidence (DECISIONS).',
            'El Gini (los valores empatados se funden en un escalón de la curva de Lorenz, así que nada depende del orden de los empates), el CV, el Theil T, el índice de Atkinson (ε = 0,5), el índice de Hoover, las proporciones del 10 % y del 1 % superiores del peso (la curva de Lorenz lineal dentro de un escalón) y, solo entre los píxeles iluminados, el Gini, el Theil T y la desviación logarítmica media (MLD), las columnas _lit. Un índice que es igual en casi todas las unidades quedó fuera, con la evidencia (DECISIONS).')}</li>
          <li><strong class="text-ink">NLDI.</strong> {L('The Night Light Development Index (Elvidge et al. 2012): over the pixels with people or light, from dimmest to brightest, the Lorenz curve of the people against the light; 0 when the light is where the people are.',
            'El índice de desarrollo de luces nocturnas (Elvidge et al. 2012): sobre los píxeles con gente o con luz, del más tenue al más brillante, la curva de Lorenz de la gente frente a la luz; 0 cuando la luz está donde está la gente.')}</li>
          <li><strong class="text-ink">{L('Spatial structure.', 'Estructura espacial.')}</strong> {L('The clusters of lit land (8-connected), the brightest cluster’s share of the light and of the people (primacy), Moran’s I of light over the land (queen contiguity), and the share of the light in pixels with no people, which the light-per-person view leaves out.',
            'Los grupos de tierra iluminada (conexión de 8), la proporción de la luz y de la gente del grupo más brillante (primacía), la I de Moran de la luz sobre la tierra (contigüidad de reina) y la proporción de la luz en píxeles sin gente, que la vista de luz por persona deja fuera.')}</li>
          <li><strong class="text-ink">{L('Between settlements.', 'Entre asentamientos.')}</strong> {L('The unit’s clusters of lit land taken as its settlements: their Gini and Theil T (each settlement once, by its light, or by its light per person weighted by its people) and the Zipf exponent of their light (5 settlements or more).',
            'Los grupos de tierra iluminada de la unidad tomados como sus asentamientos: su Gini y su Theil T (cada asentamiento una vez, por su luz, o por su luz por persona ponderada por su gente) y el exponente de Zipf de su luz (5 asentamientos o más).')}</li>
          <li><strong class="text-ink">{L('Yearly people.', 'Población de cada año.')}</strong> {L('For 2015–2024, every people statistic again with WorldPop of the same year instead of 2024’s (the _tv columns; equal to the fixed-weight ones in 2024).',
            'Para 2015–2024, cada estadístico de población otra vez con WorldPop del mismo año en lugar del de 2024 (las columnas _tv; iguales a las de peso fijo en 2024).')}</li>
          <li><strong class="text-ink">{L('Departments and Bolivia.', 'Departamentos y Bolivia.')}</strong> {L('Each index is computed over all the zone’s pixels, never averaged over its units. The Theil T and the MLD of the lit of each view are also split into the part within the units and the part between them (aggregates.csv, the _within and _between columns): within + between = the zone’s value.',
            'Cada índice se calcula sobre todos los píxeles de la zona, nunca como promedio de sus unidades. El Theil T y la MLD de los iluminados de cada vista también se dividen en la parte dentro de las unidades y la parte entre ellas (aggregates.csv, las columnas _within y _between): dentro + entre = el valor de la zona.')}</li>
        </ul>
        <P>{L('How to read them. Light is not income, and none of these statistics was evaluated. Where many people live in dark pixels, the full people and light-per-person indices mostly measure who has light at all: read them with the share of people in lit pixels (pop_share_lit), or use the _lit ones. Inequality inside a pixel is invisible, so every index depends on the pixel size, which differs between the two series.',
          'Cómo leerlos. La luz no es ingreso, y ninguno de estos estadísticos fue evaluado. Donde mucha gente vive en píxeles oscuros, los índices completos de población y de luz por persona miden sobre todo quién tiene luz: léalos junto con la proporción de gente en píxeles iluminados (pop_share_lit), o use los _lit. La desigualdad dentro de un píxel es invisible, así que cada índice depende del tamaño del píxel, que difiere entre las dos series.')}</P>
        <P>{L('Across the seam. An inequality statistic ignores the scale of light, so a link does not change it, but a change of satellite changes how light is spread among the pixels, which no link undoes: compare them within one era, in every dataset. The reharmonized datasets compute them again on their own images (area and spatial structure: the area-link image; people, light per person and the NLDI: the people-link image), with the lit pixels read from the source image. In era 1 they equal the original’s, and they carry no interval. The monthly datasets carry a core set, written to six significant digits.',
          'A través de la costura. Un estadístico de desigualdad no depende de la escala de la luz, así que un enlace no lo cambia, pero un cambio de satélite cambia cómo se reparte la luz entre los píxeles, y ningún enlace lo deshace: compárelos dentro de una era, en todos los conjuntos. Los conjuntos rearmonizados los calculan otra vez sobre sus propias imágenes (área y estructura espacial: la imagen del enlace de área; población, luz por persona y el NLDI: la imagen del enlace de población), con los píxeles iluminados leídos de la imagen fuente. En la era 1 son iguales a los del original, y no llevan intervalo. Los conjuntos mensuales llevan un conjunto básico, escrito con seis cifras significativas.')}</P>
        <div class="mt-4 card p-4 max-w-[960px] grid gap-3">
          {byView.map(([en, sp, ids]) => (
            <div class="grid sm:grid-cols-[180px_minmax(0,1fr)] gap-1.5 sm:gap-3">
              <div class="text-[13px] text-ink">{L(en, sp)} <span class="text-ink-3 num">{ids.length}</span></div>
              <div class="flex flex-wrap gap-1.5">{ids.map((st) => <span class="font-mono text-[11.5px] text-ink-2 px-1.5 py-0.5 rounded bg-white/[.04]" title={st[lang].name}>{st.id}</span>)}</div>
            </div>
          ))}
        </div>
        <p class="mt-2 text-[12.5px] text-ink-3 max-w-[860px]">{L('Each column’s name, definition and formula are in the dataset’s data/variables.csv and its INEQUALITY document; the Explorer’s list of all statistics includes them.',
          'El nombre, la definición y la fórmula de cada columna están en data/variables.csv y en el documento INEQUALITY del conjunto; la lista de todos los estadísticos del Explorador los incluye.')}{' '}
          <a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={linkQ('dictionary', lang, 'v=ntl_pw_gini')}>{L('In the Data dictionary', 'En el Diccionario de datos')} →</a></p>
        <div class="mt-4 flex flex-wrap gap-2">
          <a class="btn" href={link('docs', lang, 'viirs-like-original/inequality')}>{L('INEQUALITY of the VIIRS-like original', 'INEQUALITY del VIIRS-like original')} →</a>
          <a class="btn" href={link('docs', lang, 'dmsp-like-original/inequality')}>{L('INEQUALITY of the DMSP-like original', 'INEQUALITY del DMSP-like original')}</a>
          <a class="btn" href={link('docs', lang, 'viirs-like-monthly-original/inequality')}>{L('INEQUALITY of the monthly original', 'INEQUALITY del mensual original')}</a>
        </div>

        <H2 id="evaluation" n={9}>{L('The common evaluation', 'La evaluación común')}</H2>
        <P>{L('The plain mean and the PW mean of the four datasets, eight series in all, are compared on ten criteria frozen before the run: continuity at the seam by fifth and the power of that test; rank correlations with census changes across the seam and within an era and with levels; agreement between the series; zeros; and, for the reharmonized series, placebo-seam accuracy, interval coverage and anchor noise. A dated amendment relabelled the series as dataset/statistic pairs for 2.0; no number changed. The other statistics are not evaluated.',
          'La media simple y la media ponderada de los cuatro conjuntos, ocho series en total, se comparan con diez criterios congelados antes de ejecutar: continuidad en la costura por quinto y la potencia de esa prueba; correlaciones de rangos con cambios censales a través de la costura y dentro de una era, y con niveles; acuerdo entre las series; ceros; y, para las series rearmonizadas, precisión en costuras placebo, cobertura de los intervalos y ruido del ancla. Una enmienda fechada reetiquetó las series como pares conjunto/estadístico para 2.0; ninguna cifra cambió. Los demás estadísticos no se evalúan.')}{' '}
          <a class="text-sand hover:underline" href={link('evaluation', lang)}>{L('The evaluation and its recommendation', 'La evaluación y su recomendación')} →</a></P>

        <H2 id="replicate" n={10}>{L('Replicate it', 'Replicarlo')}</H2>
        <P>{L('The Earth Engine results are cached in the repository, so the whole chain after Earth Engine (assembly, reharmonization, evaluation, documents) rebuilds from the public data without credentials:',
          'Los resultados de Earth Engine están en caché en el repositorio, así que toda la cadena posterior (ensamblaje, rearmonización, evaluación, documentos) se reconstruye desde los datos públicos sin credenciales:')}</P>
        <pre class="mt-3 card p-4 text-[13px] overflow-x-auto max-w-[860px]"><code>git clone {REPO}.git{'\n'}cd ntl4bolivia/pipelines && ./run_all.sh --downstream</code></pre>
        <P>{kit
          ? <>{L('Or download the replication kit, which runs the same chain and compares every output with the published checksums: ', 'O descargue el kit de replicación, que ejecuta la misma cadena y compara cada salida con las sumas de verificación publicadas: ')}
            <a class="text-sand hover:underline" href={asset(`data/${kit.path}`)}>{kit.path.split('/').pop()}</a> ({bytes(kit.bytes, lang)}, SHA-256 <span class="font-mono text-[12px]">{kit.sha256.slice(0, 16)}…</span>).</>
          : L('The replication guide of each dataset lists the steps and what each one checks.', 'La guía de replicación de cada conjunto enumera los pasos y lo que verifica cada uno.')}
          {' '}<a class="text-sand hover:underline" href={link('docs', lang, `${orig('viirs-like')}/replication`)}>{L('Replication guide', 'Guía de replicación (en inglés)')}</a></P>

        <H2 id="documents" n={11}>{L('The full documents', 'Los documentos completos')}</H2>
        <P>{L('Each dataset has its own METHODS, INEQUALITY, QUALITY (fitness for use and every limitation), DECISIONS and AUDIT documents, in English.', 'Cada conjunto tiene sus propios documentos METHODS, INEQUALITY, QUALITY (aptitud de uso y cada limitación), DECISIONS y AUDIT, en inglés.')}</P>
        <div class="mt-4 grid gap-2 sm:grid-cols-2 max-w-[860px]">
          {DATASETS.map((d) => (
            <div class="card p-3 flex items-center gap-3">
              <span class="w-2.5 h-2.5 rounded-full shrink-0" style={{ background: SERIES[seriesOf(d)], opacity: isRH(d) ? 1 : 0.55 }} />
              <div class="min-w-0"><div class="text-[13.5px] truncate">{titles[d]}</div>
                <div class="text-[12.5px] flex flex-wrap gap-x-3 gap-y-0.5"><a class="text-sand hover:underline" href={link('docs', lang, `${d}/methods`)}>METHODS</a><a class="text-sand hover:underline" href={link('docs', lang, `${d}/inequality`)}>INEQUALITY</a><a class="text-sand hover:underline" href={link('docs', lang, `${d}/quality`)}>QUALITY</a>
                  <a class="text-sand hover:underline" href={link('docs', lang, `${d}/decisions`)}>DECISIONS</a></div></div>
              <span class="ml-auto text-[11.5px] text-ink-3 num">{counts[d]}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
