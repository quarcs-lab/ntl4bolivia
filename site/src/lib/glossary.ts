// The glossary: the PRIMER table "The words, in one table" of both series (the original datasets' PRIMER; the
// two datasets of a series share it), merged, plus the words this site uses. The PRIMER is the source: its rows are parsed at build time, never copied by hand.
// Spanish: ES_TERM / ES_MEANING translate PRIMER cells, keyed by the English cell as it reads now,
// so an edited PRIMER row falls back to English (and the build warns) instead of showing a stale
// translation.
export type Series = 'viirs-like' | 'dmsp-like';
export type GMeaning = { md: string; series: Series[] };
export type GEntry = { key: string; term: string; meanings: GMeaning[] };

/** The table under "## n. The words, in one table" of a PRIMER, as [term cell, meaning cell] pairs (raw Markdown). */
export function primerRows(md: string): [string, string][] {
  const sec = md.split(/^## /m).find((s) => /^\d+\.\s+The words/.test(s)) ?? '';
  return sec.split('\n').filter((l) => /^\|/.test(l) && !/^\|\s*-/.test(l)).slice(1)
    .map((l) => l.split(/(?<!\\)\|/).slice(1, -1).map((c) => c.trim()) as [string, string]);
}

const plainTerm = (cell: string) => cell.replace(/\*\*|\*|`/g, '').trim();
const same = (a: string, b: string) => {
  const n = (s: string) => s.replace(/^(a|an|the)\s+/i, '').replace(/[.\s]+$/, '').trim();
  return n(a) === n(b);
};

/** Merge the two PRIMER tables, keeping each table's order; one meaning when both say the same. */
export function mergeGlossary(tables: Record<Series, [string, string][]>): GEntry[] {
  const out: GEntry[] = [];
  for (const ds of ['viirs-like', 'dmsp-like'] as Series[]) {
    let at = -1;
    for (const [termCell, md] of tables[ds]) {
      const key = plainTerm(termCell);
      let i = out.findIndex((e) => e.key === key);
      if (i < 0) { out.splice(at + 1, 0, { key, term: termCell, meanings: [] }); i = at + 1; }
      at = i;
      const m = out[i].meanings.find((x) => same(x.md, md));
      m ? m.series.push(ds) : out[i].meanings.push({ md, series: [ds] });
    }
  }
  return out;
}

export const ES_TERM: Record<string, string> = {
  'pixel': 'píxel', 'composite': 'compuesto', 'DN': 'DN', 'radiance': 'radiancia', 'blooming': 'desborde (*blooming*)',
  'top coding': 'saturación (*top coding*)', 'era': 'era', 'seam': 'costura', 'zonal statistic': 'estadística zonal',
  'link': 'enlace', 'fifth': 'quinto', 'Earth Engine': 'Earth Engine',
};

export const ES_MEANING: Record<string, string> = {
  "a square of the source's grid (15″ (about 464 m))": 'un cuadrado de la grilla de la fuente (15″, unos 464 m)',
  "a square of the source's grid (30″ (about 928 m))": 'un cuadrado de la grilla de la fuente (30″, unos 928 m)',
  'the annual image: many nights combined into one value per pixel': 'la imagen anual: muchas noches combinadas en un valor por píxel',
  'digital number, the DMSP-OLS scale (0–63 for the raw sensor)': 'número digital, la escala de DMSP-OLS (0–63 en el sensor sin procesar)',
  'the VIIRS scale, nW cm⁻² sr⁻¹': 'la escala de VIIRS, nW cm⁻² sr⁻¹',
  'light spilling into neighbouring dark pixels (DMSP-OLS)': 'luz que se derrama sobre píxeles oscuros vecinos (DMSP-OLS)',
  "saturation at the sensor's maximum (DMSP-OLS, 63)": 'saturación en el máximo del sensor (DMSP-OLS, 63)',
  'the years covered by one instrument within a series': 'los años que cubre un instrumento dentro de una serie',
  'where two eras meet': 'donde se juntan dos eras',
  'a statistic of the pixels in a zone (here, a municipality)': 'un estadístico de los píxeles de una zona (aquí, un municipio)',
  "the ratio that puts one era on the other's scale, unit by unit": 'la razón que lleva una era a la escala de la otra, unidad por unidad',
  'one of five groups of 68–69 units ranked by brightness in 2009–2011': 'uno de cinco grupos de 68–69 unidades ordenadas por brillo en 2009–2011',
  "Google's platform where the statistics are computed": 'la plataforma de Google donde se calculan los estadísticos',
};

type L = [string, string];
/** A reference into a dataset's documents: [dataset id, document, anchor]. */
export type Ref = [string, string, string];
export type SiteTerm = { term: L; md: L; refs?: Ref[] };
const VO = 'viirs-like-original', DO = 'dmsp-like-original', VR = 'viirs-like-reharmonized';
/** Words the site uses; each points at the documentation that defines it. */
export const SITE_TERMS: SiteTerm[] = [
  { term: ['dataset', 'conjunto de datos'],
    md: ['One of the four panels: a series (VIIRS-like or DMSP-like), original or reharmonized. Its id names both, as in `viirs-like-original`. Each dataset carries many statistics per unit and year; a number is named by its dataset and statistic.',
      'Uno de los cuatro paneles: una serie (VIIRS-like o DMSP-like), original o rearmonizada. Su identificador nombra las dos cosas, como en `viirs-like-original`. Cada conjunto lleva muchos estadísticos por unidad y año; una cifra se nombra por su conjunto y su estadístico.'] },
  { term: ['statistic (zonal statistic)', 'estadístico (estadístico zonal)'],
    md: ['A number computed from the pixels of a unit in one year: the plain mean, the PW mean, the total, the minimum and maximum, percentiles, the SD, the Gini, the lit share, … The same statistic over all the pixels of a department or of Bolivia gives the aggregate lines. Its id is the column of the panel, as `ntl_mean` or `share_lit`.',
      'Un número calculado con los píxeles de una unidad en un año: la media simple, la media ponderada, el total, el mínimo y el máximo, percentiles, la desviación estándar, el Gini, la proporción iluminada, … El mismo estadístico sobre todos los píxeles de un departamento o de Bolivia da las líneas agregadas. Su identificador es la columna del panel, como `ntl_mean` o `share_lit`.'],
    refs: [[VO, 'data-guide', '7-the-statistics']] },
  { term: ['area and people statistics', 'estadísticos de área y de población'],
    md: ['The two families of statistics. An area statistic is taken over the unit’s land pixels, each counting once and a dark pixel as 0: it describes the territory. A people statistic weights each pixel by its WorldPop 2024 population: it describes the light people live under. In a reharmonized dataset each family has its own link.',
      'Las dos familias de estadísticos. Uno de área se calcula sobre los píxeles de tierra de la unidad, cada uno cuenta una vez y uno oscuro cuenta 0: describe el territorio. Uno de población pondera cada píxel por su población de WorldPop 2024: describe la luz bajo la que vive la gente. En un conjunto rearmonizado cada familia tiene su propio enlace.'],
    refs: [[VO, 'data-guide', '71-the-catalogue']] },
  { term: ['evaluated, not evaluated', 'evaluado, no evaluado'],
    md: ['The common evaluation judged two statistics of each dataset, the plain mean and the PW mean: eight series in all. Every other statistic is described and checked, but no criterion says what it is fit for; the site marks it "not evaluated".',
      'La evaluación común juzgó dos estadísticos de cada conjunto, la media simple y la ponderada: ocho series en total. Cada otro estadístico está descrito y verificado, pero ningún criterio dice para qué sirve; el sitio lo marca como «no evaluado».'],
    refs: [[VO, 'quality', 'L02'], [DO, 'quality', 'L02']] },
  { term: ['era', 'era'],
    md: ['A stretch of years measured the same way. VIIRS-like: 1992–2011 reconstructed from DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derived from VIIRS. Change is read within one era.',
      'Un tramo de años medido de la misma forma. VIIRS-like: 1992–2011 reconstruido a partir de DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derivado de VIIRS. El cambio se lee dentro de una era.'],
    refs: [[VO, 'quality', 'L01'], [DO, 'quality', 'L01']] },
  { term: ['seam (change of instrument)', 'costura (cambio de instrumento)'],
    md: ['Where the two eras meet: 2011 → 2013 in VIIRS-like (2012 is a partial year), 2013 → 2014 in DMSP-like. In an original dataset, lines break there and no change is computed across it; the evaluation recommends no series for change across it.',
      'Donde se juntan las dos eras: 2011 → 2013 en VIIRS-like (2012 es un año parcial), 2013 → 2014 en DMSP-like. En un conjunto original las líneas se cortan ahí y ningún cambio se calcula a través de ella; la evaluación no recomienda ninguna serie para el cambio a través de ella.'],
    refs: [[VO, 'quality', 'L01'], [DO, 'quality', 'L01']] },
  { term: ['reharmonized, link, 95 % interval', 'rearmonizado, enlace, intervalo del 95 %'],
    md: ['A reharmonized dataset multiplies era 1 by a factor per unit (the link) that puts it on era 2’s scale, and removes the January 2017 step. Each unit has two links: the plain mean’s rescales the area statistics, the PW mean’s the people statistics. Counts, lit shares, the CV and the Gini cannot be rescaled, so they are only in the originals. The link is uncertain, most in dim units, so every era-1 value carries a 95 % interval.',
      'Un conjunto rearmonizado multiplica la era 1 por un factor por unidad (el enlace) que la lleva a la escala de la era 2, y quita el escalón de enero de 2017. Cada unidad tiene dos enlaces: el de la media simple reescala los estadísticos de área, el de la media ponderada los de población. Los conteos, las proporciones iluminadas, el CV y el Gini no se pueden reescalar, así que solo están en los originales. El enlace es incierto, sobre todo en unidades tenues, así que cada valor de la era 1 lleva un intervalo del 95 %.'],
    refs: [[VR, 'methods', '44-the-links-audit-r3-r4']] },
  { term: ['partial year', 'año parcial'],
    md: ['VIIRS-like 1992 and 2012 are April–December means. Charts draw them with hollow markers, and no change window starts on them.',
      'En VIIRS-like, 1992 y 2012 son medias de abril a diciembre. Los gráficos los dibujan con marcadores huecos y ninguna ventana de cambio empieza en ellos.'],
    refs: [[VO, 'quality', 'L05']] },
  { term: ['the January 2017 step', 'el escalón de enero de 2017'],
    md: ['A step inside the VIIRS-based era of both series, in January 2017: dim pixels step up. Charts of the original datasets mark it with a dotted line, and a change that crosses 2016 → 2017 includes it. The reharmonized datasets remove it.',
      'Un escalón dentro de la era basada en VIIRS de ambas series, en enero de 2017: los píxeles tenues suben. Los gráficos de los conjuntos originales lo marcan con una línea punteada, y un cambio que cruza 2016 → 2017 lo incluye. Los conjuntos rearmonizados lo quitan.'],
    refs: [[VO, 'quality', 'L03'], [DO, 'quality', 'L03']] },
  { term: ['plain mean', 'media simple'],
    md: ['The average light over a unit’s land (`ntl_mean`): every pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water and salt flats are left out. It describes the territory.',
      'La luz media sobre la tierra de una unidad (`ntl_mean`): cada píxel cuyo centro está en la unidad cuenta una vez, un píxel oscuro cuenta 0; se excluyen el agua permanente y los salares. Describe el territorio.'],
    refs: [[VO, 'data-guide', 'var-ntl_mean']] },
  { term: ['brightness where people live', 'brillo donde vive la gente'],
    md: ['The population-weighted mean of a unit’s light (`ntl_pw`): each pixel counts by the number of people living in it in 2024, so it measures the light people live under. The weight is fixed, so it does not follow migration.',
      'La media de la luz de una unidad ponderada por población (`ntl_pw`): cada píxel cuenta según cuántas personas vivían en él en 2024, así mide la luz bajo la que vive la gente. La ponderación es fija: no sigue la migración.'],
    refs: [[VO, 'quality', 'L07'], [VO, 'data-guide', 'var-ntl_pw']] },
  { term: ['lit, share of land lit', 'iluminado, territorio iluminado'],
    md: ['A pixel is lit above 0.4 nW/cm²/sr in VIIRS-like and above DN 0 in DMSP-like (brightly lit: DN > 9). The share of land lit (`share_lit`) and the share of people in lit pixels (`pop_share_lit`) are statistics of the original datasets.',
      'Un píxel está iluminado por encima de 0,4 nW/cm²/sr en VIIRS-like y por encima de DN 0 en DMSP-like (con luz intensa: DN > 9). El territorio iluminado (`share_lit`) y la población en píxeles iluminados (`pop_share_lit`) son estadísticos de los conjuntos originales.'],
    refs: [[VO, 'data-guide', 'var-share_lit']] },
  { term: ['brightness fifth', 'quinto de brillo'],
    md: ['The 343 units in five groups by the population-weighted VIIRS-like level of 2009–2011, the same for all four datasets. The seam is diagnosed and the link’s errors are modelled by fifth: the dimmest fifth is where the eras disagree most.',
      'Las 343 unidades en cinco grupos según el nivel VIIRS-like ponderado por población de 2009–2011, los mismos para los cuatro conjuntos. La costura se diagnostica y los errores del enlace se modelan por quinto: el quinto más tenue es donde más difieren las eras.'] },
  { term: ['ε (epsilon) and log scales', 'ε (épsilon) y escalas logarítmicas'],
    md: ['Log maps and charts use ln(1 + x/ε), so that a dark unit sits at 0. ε is a tenth of the statistic’s median positive value. Shares and the Gini use a linear scale. A log scale compresses growth in dim units.',
      'Los mapas y gráficos logarítmicos usan ln(1 + x/ε), para que una unidad oscura quede en 0. ε es la décima parte del valor positivo mediano del estadístico. Las proporciones y el Gini usan una escala lineal. Una escala logarítmica comprime el crecimiento de las unidades tenues.'] },
  { term: ['rank agreement (Spearman ρ)', 'concordancia de puestos (ρ de Spearman)'],
    md: ['How similarly two statistics or series order the same units: 1 means the same order, 0 no relation. The site compares the two series, and light with ground data, this way rather than by levels.',
      'Qué tan parecido ordenan dos estadísticos o series a las mismas unidades: 1 es el mismo orden, 0 ninguna relación. Así compara el sitio las dos series, y la luz con los datos de terreno, en lugar de comparar niveles.'] },
  { term: ['flag, candidate, corroboration', 'señal, candidata, corroboración'],
    md: ['A flag is a unit and year that the screening of an evaluated statistic (the plain mean or the PW mean) of a dataset marks as a spike, dip, level shift, trend change or spatial outlier. A candidate is a flag no context tag explains away. Corroboration counts how many evaluated series of the same satellite series flag the same unit within one year. Flags are leads to check, not events.',
      'Una señal es una unidad y año que el cribado de un estadístico evaluado (la media simple o la ponderada) de un conjunto marca como pico, caída, cambio de nivel, cambio de tendencia o valor atípico espacial. Una candidata es una señal que ninguna etiqueta de contexto explica. La corroboración cuenta cuántas series evaluadas del mismo satélite señalan la misma unidad en un plazo de un año. Las señales son pistas que verificar, no eventos.'] },
];
