// The glossary: PRIMER §8 of both pipelines ("The words, in one table"), merged, plus the words this
// site uses. The PRIMER is the source: its rows are parsed at build time, never copied by hand.
// Spanish: ES_TERM / ES_MEANING translate PRIMER cells, keyed by the English cell as it reads now,
// so an edited PRIMER row falls back to English (and the build warns) instead of showing a stale
// translation.
export type Series = 'viirs-like' | 'dmsp-like';
export type GMeaning = { md: string; series: Series[] };
export type GEntry = { key: string; term: string; meanings: GMeaning[] };

/** The table under "## 8." of a PRIMER, as [term cell, meaning cell] pairs (raw Markdown). */
export function primerRows(md: string): [string, string][] {
  const sec = md.split(/^## /m).find((s) => /^8\.\s/.test(s)) ?? '';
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
  'raster': '**ráster**',
  'vector / polygon': '**vector / polígono**',
  'band': '**banda**',
  'pixel': '**píxel**',
  'composite': '**compuesto**',
  'radiance': '**radiancia**',
  'DN (digital number)': '**DN** (número digital)',
  'saturation / top-coding': '**saturación / tope**',
  'top-coding fix': '**corrección del tope**',
  'blooming': '**desborde** (*blooming*)',
  'inter-calibration': '**intercalibración**',
  'the switch': '**el cambio**',
  'lit': '**iluminado**',
  'mask': '**máscara**',
  'reducer': '**reductor** (*reducer*)',
  'projection / grid': '**proyección / cuadrícula**',
  'scale': '**escala** (*scale*)',
  'constrained population': '**población restringida** (*constrained*)',
  'zonal statistic': '**estadística zonal**',
  'panel': '**panel**',
};

export const ES_MEANING: Record<string, string> = {
  'a grid of measured values plus a rule placing each cell on Earth': 'una cuadrícula de valores medidos más una regla que ubica cada celda sobre la Tierra',
  'a boundary described by coordinates — here, the 343 municipal units': 'un límite descrito por coordenadas; aquí, las 343 unidades municipales',
  'one variable within a raster (`b1` = radiance; an image can carry several)': 'una variable dentro de un ráster (`b1` = radiancia; una imagen puede tener varias)',
  "one variable within a raster (`b1` = the DN of this lab's lights; an image can carry several)": 'una variable dentro de un ráster (`b1` = el DN de las luces de este laboratorio; una imagen puede tener varias)',
  'one cell of the grid; its footprint is the finest resolvable unit': 'una celda de la cuadrícula; su huella es la unidad más fina que se puede distinguir',
  'one image summarising many overpasses (here: a year), after quality screening': 'una imagen que resume muchos pasos del satélite (aquí: un año), tras un filtro de calidad',
  'physical light measurement (nW/cm²/sr) — comparable across time and sensors': 'medición física de la luz (nW/cm²/sr); comparable entre años y sensores',
  'a physical light measurement (nW/cm²/sr) — what VIIRS records': 'una medición física de la luz (nW/cm²/sr); lo que registra VIIRS',
  'an uncalibrated instrument integer (DMSP: 0–63, top-coded) — comparable to nothing': 'un entero del instrumento sin calibrar (DMSP: 0–63, con tope); no es comparable con nada',
  "an instrument integer; DMSP's runs from 0 to 63. Comparable only within one processing chain": 'un entero del instrumento; el de DMSP va de 0 a 63. Solo es comparable dentro de una misma cadena de procesamiento',
  "the sensor's ceiling: every pixel brighter than the ceiling reads 63": 'el techo del sensor: todo píxel más brillante que el techo marca 63',
  "this source's replacement of saturated pixels (DN ≥ 55) by ranked draws from a fitted distribution — hence values above 63": 'el reemplazo, en esta fuente, de los píxeles saturados (DN ≥ 55) por valores sorteados en orden de una distribución ajustada; de ahí los valores por encima de 63',
  "light spilling from a bright pixel onto its neighbours; this source removes most of it": 'luz que se derrama de un píxel brillante sobre sus vecinos; esta fuente elimina la mayor parte',
  'mapping several satellites onto one scale': 'llevar varios satélites a una misma escala',
  '2013 → 2014, where the source changes from DMSP to VIIRS-derived values': '2013 → 2014, donde la fuente pasa de DMSP a valores derivados de VIIRS',
  'DN > 0 (the main definition); **strictly lit**: DN > 9': 'DN > 0 (la definición principal); **estrictamente iluminado**: DN > 9',
  'the marking of a pixel as *unmeasured*; a masked pixel is not a zero': 'la marca de un píxel como *no medido*; un píxel enmascarado no es un cero',
  'the aggregation handed to the server as a value: sum, mean, count (README §2.2)': 'la agregación que se entrega al servidor como un valor: suma, media, conteo (README §2.2)',
  "the rule mapping cells to the curved Earth; this pipeline reduces *on* the lights' own grid": 'la regla que lleva las celdas a la Tierra curva; este pipeline agrega *sobre* la propia cuadrícula de las luces',
  "the rule mapping cells to the curved Earth; this pipeline reduces *on* each raster's own grid": 'la regla que lleva las celdas a la Tierra curva; este pipeline agrega *sobre* la propia cuadrícula de cada ráster',
  'a cell size in metres — a size without an origin, which is why the pipeline does not use one': 'un tamaño de celda en metros: un tamaño sin origen, por eso el pipeline no lo usa',
  'people placed only where buildings were detected; zero elsewhere': 'personas ubicadas solo donde se detectaron edificaciones; cero en el resto',
  "per-polygon summary of the raster cells inside it — this pipeline's one operation": 'resumen, por polígono, de las celdas del ráster que contiene; la única operación de este pipeline',
  "a per-polygon summary of the raster cells inside it — this pipeline's one operation": 'un resumen, por polígono, de las celdas del ráster que contiene; la única operación de este pipeline',
  'a unit × period table, balanced, joinable on a key (`geo_id`) — the deliverable': 'una tabla unidad × período, balanceada, que se une por una clave (`geo_id`); el producto final',
};

type L = [string, string];
export type SiteTerm = { term: L; md: L; refs?: [Series, string, string][] };
/** Words the dashboard uses; each points at the documentation that defines it. */
export const SITE_TERMS: SiteTerm[] = [
  { term: ['era', 'era'],
    md: ['A stretch of years measured the same way. VIIRS-like: 1992–2011 reconstructed from DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derived from VIIRS. Growth is only computed within one era.',
      'Un tramo de años medido de la misma forma. VIIRS-like: 1992–2011 reconstruido a partir de DMSP, 2012–2024 VIIRS. DMSP-like: 1992–2013 DMSP, 2014–2024 derivado de VIIRS. El crecimiento solo se calcula dentro de una era.'],
    refs: [['viirs-like', 'quality', 'L01'], ['dmsp-like', 'quality', 'L02']] },
  { term: ['seam (change of instrument)', 'costura (cambio de instrumento)'],
    md: ['The boundary between the two eras: 2011 | 2012 in VIIRS-like, 2013 | 2014 in DMSP-like. Lines break there and no change is computed across it.',
      'El límite entre las dos eras: 2011 | 2012 en VIIRS-like, 2013 | 2014 en DMSP-like. Las líneas se cortan ahí y ningún cambio se calcula a través de ella.'],
    refs: [['viirs-like', 'quality', 'L01'], ['dmsp-like', 'quality', 'L02']] },
  { term: ['partial year', 'año parcial'],
    md: ['VIIRS-like 1992 and 2012 are April–December means. Charts draw them with hollow markers, and no growth window starts on them.',
      'En VIIRS-like, 1992 y 2012 son medias de abril a diciembre. Los gráficos los dibujan con marcadores huecos y ninguna ventana de crecimiento empieza en ellos.'],
    refs: [['viirs-like', 'quality', 'L03']] },
  { term: ['the January 2017 step', 'el escalón de enero de 2017'],
    md: ['A step inside the VIIRS-based era of both series, in January 2017. Charts mark it with a dotted line, and a change that crosses 2016 → 2017 includes it.',
      'Un escalón dentro de la era basada en VIIRS de ambas series, en enero de 2017. Los gráficos lo marcan con una línea punteada, y un cambio que cruza 2016 → 2017 lo incluye.'],
    refs: [['viirs-like', 'quality', 'L25'], ['dmsp-like', 'quality', 'L06']] },
  { term: ['brightness where people live', 'brillo donde vive la gente'],
    md: ['The population-weighted mean of a unit\'s light (`ntl_pw_mean`): each pixel counts by the number of people living on it in 2024, so it measures the light people live under. The weight is fixed, so it does not follow migration.',
      'La media de la luz de una unidad ponderada por población (`ntl_pw_mean`): cada píxel cuenta según cuántas personas vivían en él en 2024, así mide la luz bajo la que vive la gente. La ponderación es fija: no sigue la migración.'],
    refs: [['viirs-like', 'quality', 'L04']] },
  { term: ['lit, lit share', 'iluminado, territorio iluminado'],
    md: ['A pixel is lit above 0.4 nW/cm²/sr in VIIRS-like and above DN 0 in DMSP-like (strictly lit: DN > 9). The lit share (`lit_share`) is the share of a unit\'s land that is lit.',
      'Un píxel está iluminado por encima de 0,4 nW/cm²/sr en VIIRS-like y por encima de DN 0 en DMSP-like (estrictamente iluminado: DN > 9). El territorio iluminado (`lit_share`) es la fracción del suelo de la unidad que está iluminada.'],
    refs: [['viirs-like', 'decisions', 'D29'], ['dmsp-like', 'data-guide', 'var-lit_share']] },
  { term: ['ε (epsilon) and log scales', 'ε (épsilon) y escalas logarítmicas'],
    md: ['Log maps and charts use ln(1 + x/ε), the panel\'s ln(x + ε) shifted so that a dark unit sits at 0. ε is a tenth of the measure\'s median positive value. A log scale compresses growth in dim units.',
      'Los mapas y gráficos logarítmicos usan ln(1 + x/ε), el ln(x + ε) del panel desplazado para que una unidad oscura quede en 0. ε es la décima parte del valor positivo mediano de la medida. Una escala logarítmica comprime el crecimiento de las unidades tenues.'],
    refs: [['viirs-like', 'quality', 'L11']] },
  { term: ['rank agreement (Spearman ρ)', 'concordancia de puestos (ρ de Spearman)'],
    md: ['How similarly two measures order the same units: 1 means the same order, 0 no relation. The site compares the two series, and light with ground data, this way rather than by levels.',
      'Qué tan parecido ordenan dos medidas a las mismas unidades: 1 es el mismo orden, 0 ninguna relación. Así compara el sitio las dos series, y la luz con los datos de terreno, en lugar de comparar niveles.'] },
  { term: ['flag, candidate, corroboration', 'señal, candidata, corroboración'],
    md: ['A flag is a unit, year and measure that the screening marks as a spike, dip, level shift, trend change or spatial outlier. A candidate is a flag no context tag explains away. Corroboration counts how many of the four measures flag the same unit and year. Flags are leads to check, not events.',
      'Una señal es una unidad, año y medida que el cribado marca como pico, caída, cambio de nivel, cambio de tendencia o valor atípico espacial. Una candidata es una señal que ninguna etiqueta de contexto explica. La corroboración cuenta cuántas de las cuatro medidas señalan la misma unidad y año. Las señales son pistas que verificar, no eventos.'],
    refs: [['viirs-like', 'quality', 'L19'], ['dmsp-like', 'quality', 'L22']] },
];
