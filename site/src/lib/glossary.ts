// The glossary: the PRIMER table "The words, in one table" of both series (the original population-weighted
// datasets' PRIMER; the four datasets of a series share it), merged, plus the words this site uses. The PRIMER is the source: its rows are parsed at build time, never copied by hand.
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
const VO = 'viirs-like-original-mean', DO = 'dmsp-like-original-mean';
/** Words the site uses; each points at the documentation that defines it. */
export const SITE_TERMS: SiteTerm[] = [
  { term: ['dataset', 'conjunto de datos'],
    md: ['One of the eight panels: a series (VIIRS-like or DMSP-like), original or reharmonized, a plain or a population-weighted mean. Its id names all three, as in `viirs-like-original-mean`.',
      'Uno de los ocho paneles: una serie (VIIRS-like o DMSP-like), original o rearmonizada, en media simple o ponderada por población. Su identificador nombra las tres cosas, como en `viirs-like-original-mean`.'] },
  { term: ['era', 'era'],
    md: ['A stretch of years measured the same way. VIIRS-like: 1992–2011 reconstructed from DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derived from VIIRS. Change is read within one era.',
      'Un tramo de años medido de la misma forma. VIIRS-like: 1992–2011 reconstruido a partir de DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derivado de VIIRS. El cambio se lee dentro de una era.'],
    refs: [[VO, 'quality', 'L01'], [DO, 'quality', 'L01']] },
  { term: ['seam (change of instrument)', 'costura (cambio de instrumento)'],
    md: ['Where the two eras meet: 2011 → 2013 in VIIRS-like (2012 is a partial year), 2013 → 2014 in DMSP-like. In an original dataset, lines break there and no change is computed across it; the evaluation recommends no dataset for change across it in version 1.0.',
      'Donde se juntan las dos eras: 2011 → 2013 en VIIRS-like (2012 es un año parcial), 2013 → 2014 en DMSP-like. En un conjunto original las líneas se cortan ahí y ningún cambio se calcula a través de ella; la evaluación no recomienda ningún conjunto para el cambio a través de ella en la versión 1.0.'],
    refs: [[VO, 'quality', 'L01'], [DO, 'quality', 'L01']] },
  { term: ['reharmonized, link, 95 % interval', 'rearmonizado, enlace, intervalo del 95 %'],
    md: ['A reharmonized dataset multiplies era 1 by a factor per unit (the link) that puts it on era 2’s scale, and removes the January 2017 step. The link is uncertain, most in dim units, so every era-1 value carries a 95 % interval.',
      'Un conjunto rearmonizado multiplica la era 1 por un factor por unidad (el enlace) que la lleva a la escala de la era 2, y quita el escalón de enero de 2017. El enlace es incierto, sobre todo en unidades tenues, así que cada valor de la era 1 lleva un intervalo del 95 %.'],
    refs: [['viirs-like-reharmonized-mean', 'methods', '44-the-link-audit-r3-r4']] },
  { term: ['partial year', 'año parcial'],
    md: ['VIIRS-like 1992 and 2012 are April–December means. Charts draw them with hollow markers, and no change window starts on them.',
      'En VIIRS-like, 1992 y 2012 son medias de abril a diciembre. Los gráficos los dibujan con marcadores huecos y ninguna ventana de cambio empieza en ellos.'],
    refs: [[VO, 'quality', 'L04']] },
  { term: ['the January 2017 step', 'el escalón de enero de 2017'],
    md: ['A step inside the VIIRS-based era of both series, in January 2017: dim pixels step up. Charts of the original datasets mark it with a dotted line, and a change that crosses 2016 → 2017 includes it. The reharmonized datasets remove it.',
      'Un escalón dentro de la era basada en VIIRS de ambas series, en enero de 2017: los píxeles tenues suben. Los gráficos de los conjuntos originales lo marcan con una línea punteada, y un cambio que cruza 2016 → 2017 lo incluye. Los conjuntos rearmonizados lo quitan.'],
    refs: [[VO, 'quality', 'L02'], [DO, 'quality', 'L02']] },
  { term: ['plain mean', 'media simple'],
    md: ['The average light over a unit’s land (`ntl_mean`): every pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water and salt flats are left out. It describes the territory.',
      'La luz media sobre la tierra de una unidad (`ntl_mean`): cada píxel cuyo centro está en la unidad cuenta una vez, un píxel oscuro cuenta 0; se excluyen el agua permanente y los salares. Describe el territorio.'],
    refs: [[VO, 'data-guide', 'var-ntl_mean']] },
  { term: ['brightness where people live', 'brillo donde vive la gente'],
    md: ['The population-weighted mean of a unit’s light (`ntl_pw`): each pixel counts by the number of people living in it in 2024, so it measures the light people live under. The weight is fixed, so it does not follow migration.',
      'La media de la luz de una unidad ponderada por población (`ntl_pw`): cada píxel cuenta según cuántas personas vivían en él en 2024, así mide la luz bajo la que vive la gente. La ponderación es fija: no sigue la migración.'],
    refs: [['viirs-like-original-pw', 'quality', 'L06']] },
  { term: ['lit, share of land lit', 'iluminado, territorio iluminado'],
    md: ['A pixel is lit above 0.4 nW/cm²/sr in VIIRS-like and above DN 0 in DMSP-like (brightly lit: DN > 9). The share of land lit (`share_lit`) is a series auxiliary.',
      'Un píxel está iluminado por encima de 0,4 nW/cm²/sr en VIIRS-like y por encima de DN 0 en DMSP-like (con luz intensa: DN > 9). El territorio iluminado (`share_lit`) es un auxiliar de la serie.'] },
  { term: ['brightness fifth', 'quinto de brillo'],
    md: ['The 343 units in five groups by the population-weighted VIIRS-like level of 2009–2011, the same for all eight datasets. The seam is diagnosed and the link’s errors are modelled by fifth: the dimmest fifth is where the eras disagree most.',
      'Las 343 unidades en cinco grupos según el nivel VIIRS-like ponderado por población de 2009–2011, los mismos para los ocho conjuntos. La costura se diagnostica y los errores del enlace se modelan por quinto: el quinto más tenue es donde más difieren las eras.'] },
  { term: ['ε (epsilon) and log scales', 'ε (épsilon) y escalas logarítmicas'],
    md: ['Log maps and charts use ln(1 + x/ε), so that a dark unit sits at 0. ε is a tenth of the measure’s median positive value. A log scale compresses growth in dim units.',
      'Los mapas y gráficos logarítmicos usan ln(1 + x/ε), para que una unidad oscura quede en 0. ε es la décima parte del valor positivo mediano de la medida. Una escala logarítmica comprime el crecimiento de las unidades tenues.'] },
  { term: ['rank agreement (Spearman ρ)', 'concordancia de puestos (ρ de Spearman)'],
    md: ['How similarly two measures order the same units: 1 means the same order, 0 no relation. The site compares the two series, and light with ground data, this way rather than by levels.',
      'Qué tan parecido ordenan dos medidas a las mismas unidades: 1 es el mismo orden, 0 ninguna relación. Así compara el sitio las dos series, y la luz con los datos de terreno, en lugar de comparar niveles.'] },
  { term: ['flag, candidate, corroboration', 'señal, candidata, corroboración'],
    md: ['A flag is a unit and year that the screening of a dataset’s measure marks as a spike, dip, level shift, trend change or spatial outlier. A candidate is a flag no context tag explains away. Corroboration counts how many measures of the series flag the same unit within one year. Flags are leads to check, not events.',
      'Una señal es una unidad y año que el cribado de la medida de un conjunto marca como pico, caída, cambio de nivel, cambio de tendencia o valor atípico espacial. Una candidata es una señal que ninguna etiqueta de contexto explica. La corroboración cuenta cuántas medidas de la serie señalan la misma unidad en un plazo de un año. Las señales son pistas que verificar, no eventos.'] },
];
