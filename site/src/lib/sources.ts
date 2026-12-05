// Summaries of the two source papers, written for this site. The site never republishes the papers:
// each page summarises the method in a few points, gives the DOI and says how the panel uses it.
type L = [string, string];
export type Ref = [string, string, string]; // series, doc, anchor
export type Source = {
  slug: 'cheng2026' | 'chiovelli2026';
  series: 'viirs-like' | 'dmsp-like';
  short: string;
  title: string;
  authors: string;
  venue: string;
  doi: string;
  data: [string, string][]; // [label, doi]
  lead: L;
  built: L[];
  checked: L[];
  limits: L[];
  here: L[];
  refs: Ref[];
};

export const SOURCES: Source[] = [
  {
    slug: 'cheng2026', series: 'viirs-like', short: 'Cheng et al. (2026)',
    title: 'A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset (1992–2024)',
    authors: 'Hongquan Cheng, Mengqing Geng, Xuecao Li, Shijie Li, Min Zhao, Chen Lin, Jie Wang, Peng Gong and Yuyu Zhou',
    venue: 'Earth System Science Data, 18, 3449 (2026)', doi: '10.5194/essd-18-3449-2026',
    data: [['Data set (monthly and annual GeoTIFFs)', '10.25442/hku.31321315.v2'], ['NightNet code', '10.5281/zenodo.20134096']],
    lead: ['One global series of night light at about 500 m, monthly and annual, from 1992 to 2024. Before VIIRS existed, its values are predicted from DMSP by a neural network, so the whole series reads in VIIRS radiance.',
      'Una serie global de luz nocturna de unos 500 m, mensual y anual, de 1992 a 2024. Antes de que existiera VIIRS, sus valores se predicen a partir de DMSP con una red neuronal, de modo que toda la serie se lee en radiancia de VIIRS.'],
    built: [
      ['Monthly DMSP images are gap-filled and calibrated to a stepwise-calibrated annual DMSP series.', 'Las imágenes mensuales de DMSP se completan y se calibran con una serie anual de DMSP calibrada por pasos.'],
      ['A super-resolution network, NightNet, learns the mapping from DMSP to VIIRS in 2013, with Landsat reflectance and impervious-surface fractions as extra inputs.', 'Una red de superresolución, NightNet, aprende en 2013 la relación entre DMSP y VIIRS, con la reflectancia de Landsat y la fracción de superficie impermeable como entradas adicionales.'],
      ['The trained network turns every DMSP month from 1992 to 2012 into a VIIRS-like month.', 'La red entrenada convierte cada mes de DMSP de 1992 a 2012 en un mes VIIRS-like.'],
      ['Monthly VIIRS from 2012 to 2024 is gap-filled where it is missing poleward of 33° and screened for extreme values by a global maximum threshold.', 'El VIIRS mensual de 2012 a 2024 se completa donde falta, solo en latitudes mayores de 33°, y los valores extremos se filtran con un umbral máximo global.'],
      ['The reconstructed months are adjusted over time to join the observed VIIRS months of 2012–2013; annual values are means of the months, and the reconstructed years are calibrated to the 2013 annual VIIRS composite.', 'Los meses reconstruidos se ajustan en el tiempo para empalmar con los meses observados de VIIRS de 2012–2013; los valores anuales son medias de los meses, y los años reconstruidos se calibran con el compuesto anual de VIIRS de 2013.'],
    ],
    checked: [
      ['Against observed VIIRS in the overlapping months of 2012: mean R² 0.65 per pixel and 0.96 per city.', 'Frente a VIIRS observado en los meses comunes de 2012: R² medio de 0,65 por píxel y 0,96 por ciudad.'],
      ['The 2012 annual composite: R² 0.72 per pixel and 0.98 per city.', 'El compuesto anual de 2012: R² de 0,72 por píxel y 0,98 por ciudad.'],
      ['Against radiance-calibrated DMSP at city level: R² above 0.94.', 'Frente a DMSP calibrado en radiancia, por ciudad: R² superior a 0,94.'],
    ],
    limits: [
      ['Land only: lights at sea are not reconstructed.', 'Solo tierra firme: las luces en el mar no se reconstruyen.'],
      ['Because the mapping is anchored to annual products, very bright cores and very uneven urban areas can be smoothed.', 'Como la relación se ancla en productos anuales, los núcleos muy brillantes y las zonas urbanas muy heterogéneas pueden suavizarse.'],
      ['Viewing geometry and stray light are not modelled.', 'No se modelan la geometría de observación ni la luz parásita.'],
    ],
    here: [
      ['The two VIIRS-like datasets summarize the annual composites, 1992–2024, over each municipality with many zonal statistics: over its land pixels (the plain mean, total, percentiles, …) or weighted by where people live (the PW mean, …).', 'Los dos conjuntos VIIRS-like resumen los compuestos anuales, 1992–2024, en cada municipio con muchos estadísticos zonales: sobre sus píxeles de tierra (la media simple, el total, percentiles, …) o ponderados por dónde vive la gente (la media ponderada, …).'],
      ['1992–2011 is model output reconstructed from DMSP; 2012–2024 is observed VIIRS. The original datasets keep them as two eras; the reharmonized ones link era 1 to era 2, unit by unit, with a 95 % interval.', '1992–2011 es salida de un modelo reconstruida a partir de DMSP; 2012–2024 es VIIRS observado. Los conjuntos originales los mantienen como dos eras; los rearmonizados enlazan la era 1 con la era 2, unidad por unidad, con un intervalo del 95 %.'],
      ['The join is trained on global data and checked globally, by continent and in ten countries evaluated individually, Bolivia not among them. Across Bolivia’s municipalities it does not hold: from 2011 to 2013 the dimmest fifth jumps far outside its ordinary range of change, while the national change is ordinary. That is why the project also publishes reharmonized datasets built from this one.', 'La unión se entrena con datos globales y se verifica a escala global, por continente y en diez países evaluados individualmente, sin Bolivia. En los municipios de Bolivia no se sostiene: de 2011 a 2013 el quinto más tenue salta muy fuera de su rango ordinario de cambio, mientras el cambio nacional es ordinario. Por eso el proyecto publica también conjuntos rearmonizados construidos a partir de este.'],
      ['1992 and 2012 cover April–December only, because the monthly series starts in April 1992 and the VIIRS months in April 2012.', '1992 y 2012 cubren solo de abril a diciembre, porque la serie mensual empieza en abril de 1992 y los meses de VIIRS en abril de 2012.'],
    ],
    refs: [['viirs-like-original', 'quality', 'L01'], ['viirs-like-original', 'quality', 'L03'], ['viirs-like-original', 'quality', 'L05'], ['viirs-like-original', 'quality', 'L06'], ['viirs-like-original', 'data-guide', '51-light-viirs-like-cheng-et-al-2026']],
  },
  {
    slug: 'chiovelli2026', series: 'dmsp-like', short: 'Chiovelli et al. (2026)',
    title: 'Illuminating the Global South',
    authors: 'Giorgio Chiovelli, Stelios Michalopoulos, Elias Papaioannou and Tanner Regan',
    venue: 'The Economic Journal, 136, 2822 (2026)', doi: '10.1093/ej/ueaf134',
    data: [['Harmonized Nighttime Lights, 1992–2025 (Zenodo, CC BY 4.0)', '10.5281/zenodo.20558766']],
    lead: ['A comparable annual series of night light at 30 arc-seconds (about 1 km at the equator), built to measure local development in low-income places. DMSP is corrected first; VIIRS is then converted into DMSP-like values so that the series continues after 2013.',
      'Una serie anual comparable de luz nocturna a 30 segundos de arco (alrededor de 1 km en el ecuador), construida para medir el desarrollo local en lugares de bajos ingresos. Primero se corrige DMSP; luego VIIRS se convierte en valores tipo DMSP para que la serie continúe después de 2013.'],
    built: [
      ['DMSP, 1992–2013: an inter-calibrated series across the six satellites is the starting point.', 'DMSP, 1992–2013: el punto de partida es una serie intercalibrada entre los seis satélites.'],
      ['Top coding: pixels at DN 55 and above are ranked with the radiance-calibrated DMSP of the nearest year and replaced, in that order, by values drawn from a truncated Pareto distribution with Bluhm and Krause\'s (2022) parameters. Hence values above 63.', 'Tope: los píxeles con DN de 55 o más se ordenan con el DMSP calibrado en radiancia del año más cercano y se reemplazan, en ese orden, por valores de una distribución de Pareto truncada con los parámetros de Bluhm y Krause (2022). De ahí los valores por encima de 63.'],
      ['Blooming: the light that spills from bright pixels onto their neighbours is estimated with a regression on nearby light and subtracted. This makes more pixels dark.', 'Desborde: la luz que se derrama de los píxeles brillantes sobre sus vecinos se estima con una regresión sobre la luz cercana y se resta. Esto deja más píxeles oscuros.'],
      ['VIIRS, from 2014: a machine-learning model (extremely randomised trees), trained on 2013 when both sensors overlap, predicts DMSP-like values from VIIRS pixel and neighbourhood statistics.', 'VIIRS, desde 2014: un modelo de aprendizaje automático (árboles extremadamente aleatorizados), entrenado en 2013, cuando ambos sensores coinciden, predice valores tipo DMSP a partir de estadísticas de los píxeles de VIIRS y de su entorno.'],
    ],
    checked: [
      ['Trained on 2012 and tested on 2013, the conversion errs less than two earlier methods (RMSE 1.50, against 3.27 and 1.57), above all for dim light.', 'Entrenada en 2012 y probada en 2013, la conversión se equivoca menos que dos métodos anteriores (RMSE de 1,50, frente a 3,27 y 1,57), sobre todo con luz tenue.'],
      ['Lit or dark: 95 % of lit pixels are predicted lit, but only 53 % of the pixels predicted lit are lit (F1 score 0.68).', 'Iluminado u oscuro: el 95 % de los píxeles iluminados se predicen iluminados, pero solo el 53 % de los predichos iluminados lo están (puntuación F1 de 0,68).'],
      ['The corrected series tracks local development (household surveys in 34 African countries; censuses and village data in Mozambique, Indonesia and India) better than the uncorrected one, above all over time and at fine scales.', 'La serie corregida sigue el desarrollo local (encuestas de hogares en 34 países africanos; censos y datos de aldeas en Mozambique, Indonesia e India) mejor que la no corregida, sobre todo en el tiempo y a escalas finas.'],
    ],
    limits: [
      ['The correlations with development are clear but far from perfect.', 'Las correlaciones con el desarrollo son claras pero lejos de ser perfectas.'],
      ['The values are digital numbers, not radiance: they compare only within this processing chain.', 'Los valores son números digitales, no radiancia: solo se comparan dentro de esta cadena de procesamiento.'],
      ['The paper covers 1992–2023; later years come from the authors’ data release.', 'El artículo cubre 1992–2023; los años posteriores provienen de la publicación de datos de los autores.'],
    ],
    here: [
      ['The two DMSP-like datasets use the release’s blooming- and top-coding-corrected file, 1992–2024; its 2025 image is left out.', 'Los dos conjuntos DMSP-like usan el archivo de la publicación corregido por desborde y tope, 1992–2024; su imagen de 2025 queda fuera.'],
      ['1992–2013 is DMSP and 2014–2024 is VIIRS converted to DMSP-like values. The original datasets keep them as two eras; the reharmonized ones link era 1 to era 2, unit by unit, with a 95 % interval.', '1992–2013 es DMSP y 2014–2024 es VIIRS convertido a valores tipo DMSP. Los conjuntos originales los mantienen como dos eras; los rearmonizados enlazan la era 1 con la era 2, unidad por unidad, con un intervalo del 95 %.'],
      ['The VIIRS-to-DMSP model is trained on pixels worldwide, tested out of sample globally and in Africa, and validated against local development in Africa and Asia (including within-unit panels across the switch) and against GDP in 173 countries. Across Bolivia’s municipalities the 2013→2014 switch does not hold evenly: total light changes most in the dimmer fifths and least in the brightest, while the national total barely moves. That is why the project also publishes reharmonized datasets built from this one.', 'El modelo de VIIRS a DMSP se entrena con píxeles de todo el mundo, se prueba fuera de muestra a escala global y en África, y se valida frente al desarrollo local en África y Asia (incluidos paneles por unidad que cruzan el cambio de sensor) y frente al PIB en 173 países. En los municipios de Bolivia el cambio de sensor de 2013→2014 no se sostiene de forma pareja: la luz total cambia más en los quintos más tenues y menos en el más brillante, mientras el total nacional apenas se mueve. Por eso el proyecto publica también conjuntos rearmonizados construidos a partir de este.'],
      ['In Bolivia, 2009 carries no top-coding correction, and values above 63 are model-based.', 'En Bolivia, 2009 no tiene corrección del tope, y los valores por encima de 63 provienen de un modelo.'],
    ],
    refs: [['dmsp-like-original', 'quality', 'L01'], ['dmsp-like-original', 'quality', 'L03'], ['dmsp-like-original', 'quality', 'L05'], ['dmsp-like-original', 'data-guide', '51-light-dmsp-like-chiovelli-et-al-2026']],
  },
];
