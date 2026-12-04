// The Methods page: how the two reharmonized panels were made, what passes and what does not, how to
// use them, and how to replicate them. Results come from rh.json, which the build reads from the
// packages' own outputs; the step descriptions quote each package's METHODS.md, which has every number.
import { useState } from 'preact/hooks';
import type { RHSummary } from '../lib/data';
import { PlotBox } from './charts';
import { nationalBoth, seamByFifth } from './rhCharts';
import { link } from '../lib/links';
import { ORIGINAL, SERIES } from '../lib/palette';
import { bytes, fmt, int, type Lang } from '../lib/format';
import { t } from '../i18n/ui';
import { STATUS_ES } from '../lib/rhStatusEs';

type K = 'viirs_rh' | 'dmsp_rh';
type Kit = { path: string; bytes: number; sha256: string } | null;
type Props = { lang: Lang; rh: Record<K, RHSummary>; kit: Kit; dataBase: string };
type Bi = [string, string];

const KS: K[] = ['viirs_rh', 'dmsp_rh'];
const GH = 'https://github.com/quarcs-lab/ntl4bolivia/blob/main/';
const PKG: Record<K, string> = { viirs_rh: 'ntl-reharmonized-bolivia-adm3-viirs-like', dmsp_rh: 'ntl-reharmonized-bolivia-adm3-dmsp-like' };
const SLUG: Record<K, string> = { viirs_rh: 'viirs-like-reharmonized', dmsp_rh: 'dmsp-like-reharmonized' };
const NAME: Record<K, string> = { viirs_rh: 'VIIRS-like', dmsp_rh: 'DMSP-like' };
const UNITS: Record<K, string> = { viirs_rh: 'nW/cm²/sr × px', dmsp_rh: 'DN × px' };

/** Inline Markdown of the README status rows: **bold** and `code`. */
function Md({ s }: { s: string }) {
  return <>{s.replace(/\\\*/g, '*').split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((p) =>
    p.startsWith('**') ? <strong class="text-ink font-semibold">{p.slice(2, -2)}</strong>
      : p.startsWith('`') ? <code class="text-[12.5px] text-ink">{p.slice(1, -1)}</code> : p)}</>;
}

/** The two breaks of each series, as published. */
const PROBLEM: Record<K, { from: Bi; to: Bi; breaks: Bi[] }> = {
  viirs_rh: {
    from: ['1992–2011: a reconstruction that a neural network makes from DMSP-OLS images (Cheng et al. 2026)', '1992–2011: una reconstrucción que una red neuronal hace a partir de imágenes DMSP-OLS (Cheng et al. 2026)'],
    to: ['2012–2024: VIIRS observations', '2012–2024: observaciones VIIRS'],
    breaks: [
      ['The 2011→2012 seam. The join is checked per pixel and per city and in large-area totals, but summed over municipalities the two parts disagree in a way that depends on brightness: from 2011 to 2013 the dimmest fifth gains a median +1.35 log points, the second +0.45, the three brightest −0.09 to +0.09. For the population-weighted mean the dimmest fifth jumps +5.90.',
        'La costura de 2011→2012. La unión se verifica por píxel, por ciudad y en totales de grandes áreas, pero sumadas por municipio las dos partes difieren según el brillo: de 2011 a 2013 el quinto más tenue gana una mediana de +1,35 puntos log, el segundo +0,45 y los tres más brillantes, de −0,09 a +0,09. En la media ponderada por población el quinto más tenue salta +5,90.'],
      ['The January 2017 step. The upstream VIIRS inputs change; the dimmest fifth rises +0.56 in one year, against at most +0.25 in its other one-year changes.',
        'El salto de enero de 2017. Cambian los insumos VIIRS de origen; el quinto más tenue sube +0,56 en un año, frente a un máximo de +0,25 en sus otros cambios de un año.'],
    ],
  },
  dmsp_rh: {
    from: ['1992–2013: DMSP-OLS observations, corrected for blooming and top coding (Chiovelli et al. 2026)', '1992–2013: observaciones DMSP-OLS, corregidas por desborde y saturación (Chiovelli et al. 2026)'],
    to: ['2014–2024: VIIRS composites mapped to DMSP-like digital numbers by a model ("derived")', '2014–2024: compuestos VIIRS convertidos por un modelo a números digitales DMSP-like («derivados»)'],
    breaks: [
      ['The 2013→2014 switch. Total light changes by a median +0.87 log points in the second-dimmest fifth, +0.41 in the third, and −0.07 and −0.10 in the two brightest. No municipality of the dimmest fifth is lit by DMSP in 2013. The national total barely moves (+0.003), which hides the gradient.',
        'El cambio de sensor de 2013→2014. La luz total cambia una mediana de +0,87 puntos log en el segundo quinto más tenue, +0,41 en el tercero y −0,07 y −0,10 en los dos más brillantes. Ningún municipio del quinto más tenue tiene luz DMSP en 2013. El total nacional apenas se mueve (+0,003), lo que oculta el gradiente.'],
      ['2009. No 2009 pixel exceeds DN 54: the top-coded light that other years carry is missing, for a reason the source does not document, and the national total dips 7 % before rising 40 %.',
        '2009. Ningún píxel de 2009 supera DN 54: falta la luz corregida por saturación que tienen los demás años, por una razón que la fuente no documenta, y el total nacional cae 7 % antes de subir 40 %.'],
      ['The January 2017 step. The derived era\'s VIIRS input changes, as in the VIIRS-like series.',
        'El salto de enero de 2017. Cambia el insumo VIIRS de la era derivada, como en la serie VIIRS-like.'],
    ],
  },
};

type Step = { file: string; sec: string; h: Bi; p: Bi[] };
const STEPS: Record<K, Step[]> = {
  viirs_rh: [
    { file: 's1_inputs_and_weights.py', sec: '3', h: ['Check the inputs and reproduce the published panel', 'Verificar los insumos y reproducir el panel publicado'], p: [
      ['Every input is checked against its SHA-256; a mismatch stops the run. The zonal statistics are then recomputed from the annual rasters with the published panel\'s weights. They reproduce it: the national total within 0.031 % in every year, unit-year totals with a median gap of 0.23 %. Any later difference therefore comes from the reharmonization.',
        'Cada insumo se verifica contra su SHA-256; una diferencia detiene la ejecución. Luego se recalcula la estadística zonal desde los rásteres anuales con los pesos del panel publicado, y lo reproduce: el total nacional con un error máximo de 0,031 % en cualquier año, y los totales por unidad y año con una diferencia mediana de 0,23 %. Así, toda diferencia posterior se debe a la rearmonización.'],
    ] },
    { file: 's0_diagnose.py', sec: '2', h: ['Diagnose the seam', 'Diagnosticar la costura'], p: [
      ['The two eras are compared pixel by pixel and municipality by municipality. They disagree about where the dim light is, and the municipal seam is graded by brightness (above). A single correction by brightness would leave most of the error: the per-unit jumps spread widely within each fifth.',
        'Las dos eras se comparan píxel a píxel y municipio a municipio. No coinciden en dónde está la luz tenue, y la costura municipal depende del brillo (arriba). Una sola corrección por brillo dejaría la mayor parte del error: los saltos por unidad varían mucho dentro de cada quinto.'],
    ] },
    { file: 's2_step2017.py', sec: '4', h: ['Remove the January 2017 step, on the pixels', 'Quitar el salto de enero de 2017, en los píxeles'], p: [
      ['Each pixel\'s VIIRS series is modelled as a trend plus a step from 2017: V[p,t] = a[p] + b[p](t − t̄) + c[p]·1[t ≥ 2017] + e[p,t]. Pixels are classed by brightness in 2013 and 2015 and the step is fitted on the even years, so regression to the mean does not bias it. In the dim bins, where placebo steps at 2015 and 2020 are near zero, the median step is c0 = +0.085 nW/cm²/sr (0.089 and 0.081 on two held-out halves of the units).',
        'La serie VIIRS de cada píxel se modela como una tendencia más un salto desde 2017: V[p,t] = a[p] + b[p](t − t̄) + c[p]·1[t ≥ 2017] + e[p,t]. Los píxeles se clasifican por su brillo en 2013 y 2015 y el salto se ajusta con los años pares, para que la regresión a la media no lo sesgue. En los intervalos tenues, donde los saltos placebo de 2015 y 2020 son casi nulos, el salto mediano es c0 = +0,085 nW/cm²/sr (0,089 y 0,081 en dos mitades reservadas de las unidades).'],
      ['c0 is subtracted from lit pixels from 2017, and one detection floor, F = 0.18 nW, is applied to every VIIRS year, because the source\'s smallest reported values rise through the era. The result is the corrected VIIRS images V* (2012–2024), published with the panel.',
        'c0 se resta a los píxeles iluminados desde 2017, y se aplica un único umbral de detección, F = 0,18 nW, a todos los años VIIRS, porque los valores mínimos de la fuente suben a lo largo de la era. El resultado son las imágenes VIIRS corregidas V* (2012–2024), publicadas con el panel.'],
    ] },
    { file: 's3_emulator.py', sec: '5', h: ['Emulate the reconstruction in 2013', 'Emular la reconstrucción en 2013'], p: [
      ['The released reconstruction stops in 2011 (its monthly files in March 2012) and VIIRS starts in April 2012, so in the released files the two never observe the same year. DMSP, which the reconstruction is made from, continues to 2013. An emulator learns on 1993–2011 how the reconstruction responds to a change in DMSP, then carries each pixel\'s 2011 reconstruction forward with the change DMSP actually observed. That gives an emulated 2013 reconstruction next to the real 2013 VIIRS image: the overlap year the series lacks.',
        'La reconstrucción publicada termina en 2011 (sus archivos mensuales, en marzo de 2012) y VIIRS empieza en abril de 2012, así que en los archivos publicados nunca observan el mismo año. DMSP, a partir del cual se hace la reconstrucción, continúa hasta 2013. Un emulador aprende en 1993–2011 cómo responde la reconstrucción a un cambio de DMSP y lleva la reconstrucción de 2011 de cada píxel hacia adelante con el cambio que DMSP realmente observó. Eso da una reconstrucción emulada de 2013 junto a la imagen VIIRS real de 2013: el año de solapamiento que le falta a la serie.'],
      ['The selected rule (an additive increment through an isotonic response function) beats persistence on the pre-registered test task, but its median municipal error is 0.17–0.20 log points. That error is measured out of sample and carried into the intervals.',
        'La regla elegida (un incremento aditivo a través de una función de respuesta isotónica) supera a la persistencia en la tarea de prueba prerregistrada, pero su error municipal mediano es de 0,17–0,20 puntos log. Ese error se mide fuera de muestra y se traslada a los intervalos.'],
    ] },
    { file: 's4_operator.py', sec: '6', h: ['The pre-registered route, and why it was not published', 'La ruta prerregistrada, y por qué no se publicó'], p: [
      ['The pre-registered plan fitted one forward operator H, a blur and a monotone map, that turns VIIRS into the reconstruction\'s scale. Product A continues the reconstruction with H(V*) from 2012; product B rescales the reconstruction to VIIRS through H over 2013–2016. H explains about 81 % of the variance of the reconstruction\'s municipal light, but none of its brightness-graded allocation, so A and B keep the seam (Q1 +1.13 and +1.02). They are built and reported, not published, and their failure led to the per-municipality link of the next step (Amendment 2 of the pre-registration).',
        'El plan prerregistrado ajustaba un operador directo H, un difuminado y una transformación monótona, que lleva VIIRS a la escala de la reconstrucción. El producto A continúa la reconstrucción con H(V*) desde 2012; el producto B lleva la reconstrucción a VIIRS a través de H en 2013–2016. H explica alrededor del 81 % de la varianza de la luz municipal de la reconstrucción, pero nada de su reparto según el brillo, así que A y B conservan la costura (Q1 +1,13 y +1,02). Se construyen y se informan, pero no se publican, y su fracaso llevó al enlace por municipio del paso siguiente (enmienda 2 del prerregistro).'],
    ] },
    { file: 's5_products.py', sec: '7', h: ['Link each municipality through 2013', 'Enlazar cada municipio a través de 2013'], p: [
      ['Each municipality\'s 1992–2011 values are multiplied by one factor: its VIIRS light in 2013 over its emulated reconstruction light in 2013. The factors are shrunk toward brightness-fifth and department means, each with a 95 % interval (below). The population-weighted mean gets its own link, by the same method (v1.1).',
        'Los valores de 1992–2011 de cada municipio se multiplican por un factor: su luz VIIRS de 2013 sobre su luz de la reconstrucción emulada de 2013. Los factores se contraen hacia las medias del quinto de brillo y del departamento, cada uno con un intervalo del 95 % (abajo). La media ponderada por población tiene su propio enlace, con el mismo método (v1.1).'],
    ] },
    { file: 's6_validate.py, s7_cheng_monthly.py', sec: '8', h: ['Run the pre-registered tests', 'Aplicar las pruebas prerregistradas'], p: [
      ['The tests and their bars were fixed in PREREGISTRATION.md before steps 3–6 ran; its SHA-256 is recorded in the test results. Amendments are dated and say what was known when they were made. One extra check (CM) compares the emulator with the only reconstruction months released after 2011, January–March 2012; the emulator passes it, but cannot be told apart from persistence.',
        'Las pruebas y sus umbrales se fijaron en PREREGISTRATION.md antes de ejecutar los pasos 3–6; su SHA-256 queda registrado en los resultados. Las enmiendas están fechadas y dicen qué se sabía al hacerlas. Un control adicional (CM) compara el emulador con los únicos meses de la reconstrucción difundidos después de 2011, enero–marzo de 2012; el emulador lo pasa, pero no se distingue de la persistencia.'],
    ] },
  ],
  dmsp_rh: [
    { file: 's1_inputs_and_weights.py', sec: '3', h: ['Check the inputs and reproduce the published panel', 'Verificar los insumos y reproducir el panel publicado'], p: [
      ['72 inputs are checked against their published SHA-256; a mismatch stops the run. The zonal and population weights of the published panel are rebuilt on the 30″ grid, which nests WorldPop\'s 3″ grid exactly. They reproduce it: total light with a median unit gap of 0.01 % (national ≤ 0.002 %), the population-weighted mean with 0.02 %.',
        'Se verifican 72 insumos contra su SHA-256 publicado; una diferencia detiene la ejecución. Los pesos zonales y de población del panel publicado se reconstruyen en la grilla de 30″, que contiene exactamente la grilla de 3″ de WorldPop, y lo reproducen: la luz total con una diferencia mediana por unidad de 0,01 % (nacional ≤ 0,002 %) y la media ponderada por población con 0,02 %.'],
    ] },
    { file: 's0_diagnose.py', sec: '2', h: ['Diagnose the switch, 2009 and 2017', 'Diagnosticar el cambio de sensor, 2009 y 2017'], p: [
      ['Across the switch the lit pixels overlap little (Jaccard 0.61, against 0.77 and 0.85 inside each era), so pixel values do not correspond, and the raw municipal jumps spread widely within each fifth. Both point to a link per municipality.',
        'A través del cambio de sensor los píxeles iluminados se solapan poco (Jaccard 0,61, frente a 0,77 y 0,85 dentro de cada era), así que los valores de píxel no se corresponden, y los saltos municipales varían mucho dentro de cada quinto. Ambas cosas apuntan a un enlace por municipio.'],
    ] },
    { file: 's2_repair2009.py', sec: '4.1', h: ['Repair 2009, on the pixels', 'Reparar 2009, en los píxeles'], p: [
      ['Pixels at the 2009 ceiling (DN ≥ 45) that are top-coded in 2008 or 2010 (DN ≥ 55) take the geometric mean of their 2008 and 2010 values, never less than their own: 359 pixels, national 2009 +9.4 %. The rule passes its pre-registered check on three years where the ceiling was mimicked (TC-1).',
        'Los píxeles en el techo de 2009 (DN ≥ 45) que están saturados en 2008 o 2010 (DN ≥ 55) toman la media geométrica de sus valores de 2008 y 2010, nunca menos que el propio: 359 píxeles, 2009 nacional +9,4 %. La regla pasa su control prerregistrado en tres años donde se simuló el techo (TC-1).'],
    ] },
    { file: 's3_emulator.py', sec: '4.2, 5', h: ['Emulate the derived era, and transfer the 2017 offset', 'Emular la era derivada y transferir el desfase de 2017'], p: [
      ['An emulator of the derived era\'s VIIRS→DN model (extremely randomized trees on 13 neighbourhood features of VIIRS) is trained on 2014 and emulates the derived 2013 from VIIRS 2013. That gives a derived-scale 2013 next to the real DMSP 2013. On held-out years its median municipal error is 0.066–0.076.',
        'Un emulador del modelo VIIRS→DN de la era derivada (árboles extremadamente aleatorizados con 13 variables de vecindad de VIIRS) se entrena con 2014 y emula el 2013 derivado a partir de VIIRS 2013. Eso da un 2013 en la escala derivada junto al DMSP real de 2013. En años reservados su error municipal mediano es de 0,066–0,076.'],
      ['The VIIRS-like package measures the January 2017 change of the VIIRS input as an offset of 0.085 nW/cm²/sr. Because the derived era is a non-linear map of VIIRS, the offset is carried through the emulator: years from 2017 are scaled by the ratio of the emulated values without and with the offset (national factor 0.977).',
        'El paquete VIIRS-like mide el cambio de enero de 2017 del insumo VIIRS como un desfase de 0,085 nW/cm²/sr. Como la era derivada es una transformación no lineal de VIIRS, el desfase se traslada a través del emulador: los años desde 2017 se escalan por el cociente de los valores emulados sin y con el desfase (factor nacional 0,977).'],
    ] },
    { file: 's4_link.py', sec: '6', h: ['Link each municipality through 2013', 'Enlazar cada municipio a través de 2013'], p: [
      ['Each municipality\'s DMSP years are multiplied by one factor: its emulated derived 2013 light over its DMSP 2013 light, separately for total light and the population-weighted mean. The factor\'s variance adds the emulator\'s out-of-sample error and DMSP\'s year-to-year noise, because one DMSP year anchors it. Factors are shrunk toward brightness-fifth and department means, each with a 95 % interval.',
        'Los años DMSP de cada municipio se multiplican por un factor: su luz derivada emulada de 2013 sobre su luz DMSP de 2013, por separado para la luz total y la media ponderada por población. La varianza del factor suma el error fuera de muestra del emulador y el ruido anual de DMSP, porque un solo año DMSP lo ancla. Los factores se contraen hacia las medias del quinto de brillo y del departamento, cada uno con un intervalo del 95 %.'],
    ] },
    { file: 's5_products.py', sec: '7', h: ['Build the panel', 'Construir el panel'], p: [
      ['1992–2013: DMSP (2009 repaired) times the link, with its interval. 2014–2016: the published values. 2017–2024: the offset transfer. A DMSP-scale twin (_ds) gives the same series anchored the other way.',
        '1992–2013: DMSP (con 2009 reparado) por el enlace, con su intervalo. 2014–2016: los valores publicados. 2017–2024: la transferencia del desfase. Un gemelo en la escala DMSP (_ds) da la misma serie anclada al revés.'],
    ] },
    { file: 's6_validate.py', sec: '8', h: ['Run the pre-registered tests', 'Aplicar las pruebas prerregistradas'], p: [
      ['The tests and bars were fixed in PREREGISTRATION.md before the values were computed, and its SHA-256 is recorded in the results. Decisions taken after looking at the data are marked as exploration in DECISIONS.md.',
        'Las pruebas y sus umbrales se fijaron en PREREGISTRATION.md antes de calcular los valores, y su SHA-256 queda registrado en los resultados. Las decisiones tomadas después de mirar los datos se marcan como exploración en DECISIONS.md.'],
    ] },
  ],
};

/** What each pre-registered test asks (METHODS §8.1 of each package). */
const TESTS: Record<K, Record<string, Bi>> = {
  viirs_rh: {
    "B'-1": ['every fifth\'s 2011→2013 change inside its range of ordinary two-year changes', 'el cambio 2011→2013 de cada quinto dentro de su rango de cambios ordinarios de dos años'],
    "B'-2": ['the seam gradient, Q1 − Q4, inside its range', 'el gradiente de la costura, Q1 − Q4, dentro de su rango'],
    'B-1pw': ['the same as B′-1, for the population-weighted mean', 'lo mismo que B′-1, para la media ponderada por población'],
    'B-2pw': ['the same as B′-2, for the population-weighted mean', 'lo mismo que B′-2, para la media ponderada por población'],
    'V-1 (reported)': ['every fifth\'s 2016→2017 change inside its range, after the correction', 'el cambio 2016→2017 de cada quinto dentro de su rango, tras la corrección'],
    'V-1pw (reported)': ['the same as V-1, for the population-weighted mean', 'lo mismo que V-1, para la media ponderada por población'],
    'LC-1': ['95 % link intervals cover at least 85 % of held-out emulator errors', 'los intervalos del 95 % del enlace cubren al menos el 85 % de los errores reservados del emulador'],
    'LC-1pw': ['the same as LC-1, for the population-weighted mean', 'lo mismo que LC-1, para la media ponderada por población'],
    'SB-1': ['on a synthetic back-cast, the method\'s error stays ≤ 0.15 at horizons of 1–8 years', 'en una retroproyección sintética, el error del método no supera 0,15 a horizontes de 1–8 años'],
    'SB-2': ['on that back-cast, 95 % intervals cover at least 85 %', 'en esa retroproyección, los intervalos del 95 % cubren al menos el 85 %'],
    'A-1': ['product A: every fifth\'s 2011→2013 change inside its range', 'producto A: el cambio 2011→2013 de cada quinto dentro de su rango'],
    'A-2': ['product A: the seam gradient inside its range', 'producto A: el gradiente de la costura dentro de su rango'],
    'A-3': ['product A: the national change inside its range', 'producto A: el cambio nacional dentro de su rango'],
    'A-4': ['product A: every fifth\'s 2016→2017 change inside its range', 'producto A: el cambio 2016→2017 de cada quinto dentro de su rango'],
    'B-1': ['product B: as A-1', 'producto B: como A-1'],
    'B-2': ['product B: as A-2', 'producto B: como A-2'],
  },
  dmsp_rh: {
    'B-1': ['every fifth\'s 2013→2014 change inside its range of one-year changes within either era', 'el cambio 2013→2014 de cada quinto dentro de su rango de cambios de un año en cualquiera de las eras'],
    'B-1s': ['the same against the derived era\'s one-year changes only (strict)', 'lo mismo frente a los cambios de un año de la era derivada solamente (estricta)'],
    'B-2': ['the switch gradient, Q2 − Q5, inside its range', 'el gradiente del cambio de sensor, Q2 − Q5, dentro de su rango'],
    'B-3': ['the national change at the switch inside its range', 'el cambio nacional en el cambio de sensor dentro de su rango'],
    'V-1d (reported)': ['every fifth\'s 2016→2017 change inside its other derived-era changes', 'el cambio 2016→2017 de cada quinto dentro de sus otros cambios de la era derivada'],
    'B-1pw': ['B-1 for the population-weighted mean', 'B-1 para la media ponderada por población'],
    'B-1spw': ['B-1s for the population-weighted mean', 'B-1s para la media ponderada por población'],
    'B-2pw': ['B-2 for the population-weighted mean', 'B-2 para la media ponderada por población'],
    'V-1dpw (reported)': ['V-1d for the population-weighted mean', 'V-1d para la media ponderada por población'],
    'LC-1': ['95 % intervals of the emulator part cover at least 85 % of held-out errors', 'los intervalos del 95 % de la parte del emulador cubren al menos el 85 % de los errores reservados'],
    'NC-1': ['95 % intervals of the DMSP-noise part cover at least 85 % of held-out years', 'los intervalos del 95 % de la parte del ruido de DMSP cubren al menos el 85 % de los años reservados'],
    'LC-1pw': ['LC-1 for the population-weighted mean', 'LC-1 para la media ponderada por población'],
    'NC-1pw': ['NC-1 for the population-weighted mean', 'NC-1 para la media ponderada por población'],
  },
};
const GROUP: Record<'published' | 'method' | 'alternative', Bi> = {
  published: ['The published series', 'La serie publicada'],
  method: ['The method, on a synthetic back-cast', 'El método, en una retroproyección sintética'],
  alternative: ['The pre-registered alternatives A and B (not published)', 'Las alternativas prerregistradas A y B (no publicadas)'],
};

/** What to keep in mind (each package's README, "Read before use"). */
const CAUTIONS: Record<K, Bi[]> = {
  viirs_rh: [
    ['The seam tests are weak by construction: each unit\'s 2011→2013 change is the emulator\'s DMSP-driven prediction, accurate to about 0.2 log points, plus, in the dim fifths, part of the unit\'s own raw jump that shrinkage returns. A link that sets every change to zero passes them too.', 'Las pruebas de la costura son débiles por construcción: el cambio 2011→2013 de cada unidad es la predicción del emulador a partir de DMSP, con una precisión de unos 0,2 puntos log, más, en los quintos tenues, parte del salto original de la unidad que la contracción devuelve. Un enlace que pone en cero todos los cambios también las pasa.'],
    ['The intervals are too narrow, and their errors are shared: covering 95 % of held-out errors needs about 2.1 times their half-width in the two dimmest fifths. Errors are partly common to a fifth, so sums of unit bounds, not independent redraws, bound an aggregate.', 'Los intervalos son demasiado estrechos y sus errores son compartidos: cubrir el 95 % de los errores reservados requiere unas 2,1 veces su semiancho en los dos quintos más tenues. Los errores son en parte comunes a un quinto, así que la suma de los límites por unidad, y no remuestreos independientes, acota un agregado.'],
    ['Growth within 1992–2011 is the reconstruction\'s own. For the dimmest fifth it contradicts the census: its light grows the least of any fifth (it falls when fifths are formed on 2011) while its electrification rises 42 points, the most.', 'El crecimiento dentro de 1992–2011 es el de la propia reconstrucción. En el quinto más tenue contradice al censo: su luz es la que menos crece (baja si los quintos se forman en 2011) mientras su electrificación sube 42 puntos, la que más.'],
    ['The dimmest two fifths still jump in January 2017 (Q1 +0.42 against an ordinary range up to +0.30).', 'Los dos quintos más tenues todavía saltan en enero de 2017 (Q1 +0,42 frente a un rango ordinario de hasta +0,30).'],
    ['The population-weighted mean of dim units before 2012 rests almost entirely on the link (in the dimmest fifth it multiplies the reconstruction by a median of about 250), and its intervals are too narrow (LC-1pw).', 'La media ponderada por población de las unidades tenues antes de 2012 descansa casi por completo en el enlace (en el quinto más tenue multiplica la reconstrucción por una mediana de unos 250), y sus intervalos son demasiado estrechos (LC-1pw).'],
  ],
  dmsp_rh: [
    ['The switch tests are weak by construction: without shrinkage, a unit\'s 2013→2014 change would be the emulator\'s prediction of one year of derived-era growth; shrinkage brings part of the switch back, and causes the B-1s failure. The census benchmark shows no improvement.', 'Las pruebas del cambio de sensor son débiles por construcción: sin contracción, el cambio 2013→2014 de una unidad sería la predicción del emulador de un año de crecimiento de la era derivada; la contracción devuelve parte del salto y causa la falla de B-1s. La comparación con el censo no muestra mejora.'],
    ['Links of dim municipalities are very uncertain: the median 95 % interval spans a factor of about 8 in the second and third fifths, against about 1.9 in the brightest. The dimmest fifth rests entirely on a prior link.', 'Los enlaces de los municipios tenues son muy inciertos: el intervalo mediano del 95 % abarca un factor de unos 8 en el segundo y tercer quintos, frente a unos 1,9 en el más brillante. El quinto más tenue descansa por completo en un enlace a priori.'],
    ['Half of the DMSP years have no value on the derived scale (3,833 of 7,546 unit-years), because DMSP reads zero there.', 'La mitad de los años DMSP no tiene valor en la escala derivada (3.833 de 7.546 unidades-año), porque DMSP marca cero.'],
    ['The national level of the DMSP years is a convention, about 10 % below DMSP. Each unit\'s growth is the same under either anchor; the growth of sums is not (national 2014→2024: +0.49 against +0.59).', 'El nivel nacional de los años DMSP es una convención, unos 10 % por debajo de DMSP. El crecimiento de cada unidad es el mismo con cualquiera de los dos anclajes; el de las sumas no (nacional 2014→2024: +0,49 frente a +0,59).'],
    ['The intervals cover the link only: not DMSP\'s noise in the year they bound. They are too narrow in the dimmest fifth, and their errors are partly shared within a fifth.', 'Los intervalos cubren solo el enlace, no el ruido de DMSP en el año que acotan. Son demasiado estrechos en el quinto más tenue, y sus errores son en parte comunes dentro de un quinto.'],
  ],
};

/** How each source joins its two eras, at what scale it is checked, and what is left unchecked (its paper; METHODS §1.5). */
const GLOBAL: Record<K, { src: string; doi: string; venue: string; rows: [Bi, Bi][] }> = {
  viirs_rh: { src: 'Cheng et al. (2026)', doi: '10.5194/essd-18-3449-2026', venue: 'Earth System Science Data', rows: [
    [['How the join is made', 'Cómo se hace la unión'], ['A neural network (NightNet), trained on tiles of the global 2013 DMSP and VIIRS images, turns each DMSP month of 1992–2012 into a VIIRS-like month. The reconstructed months are aligned with the observed VIIRS months of April 2012 to April 2013, and the annual values are calibrated to the 2013 VIIRS composite.',
      'Una red neuronal (NightNet), entrenada con recortes de las imágenes globales DMSP y VIIRS de 2013, convierte cada mes DMSP de 1992–2012 en un mes VIIRS-like. Los meses reconstruidos se alinean con los meses VIIRS observados de abril de 2012 a abril de 2013, y los valores anuales se calibran con el compuesto VIIRS de 2013.']],
    [['How it is evaluated', 'Cómo se evalúa'], ['Agreement in levels in 2012, per pixel and per city, for the globe, by continent and in ten countries (Canada, the United States, Germany, Australia, Japan, China, South Africa, Mexico, Brazil and India). Continuity over time is shown with global and continental monthly totals. Also: city-level agreement with radiance-calibrated DMSP in six years of 1996–2010, relations with GDP and population by country, and monthly checks against economic data in Mexico and the United Kingdom.',
      'Concordancia en niveles en 2012, por píxel y por ciudad, para el mundo, por continente y en diez países (Canadá, Estados Unidos, Alemania, Australia, Japón, China, Sudáfrica, México, Brasil e India). La continuidad en el tiempo se muestra con totales mensuales globales y continentales. Además: concordancia por ciudad con DMSP calibrado en radiancia en seis años de 1996–2010, relaciones con el PIB y la población por país, y controles mensuales frente a datos económicos de México y el Reino Unido.']],
    [['What is not checked', 'Lo que no se verifica'], ['Whether the municipalities of one country change across the 2011→2012 join as they change in ordinary years. Bolivia is in the global and South American samples, but not among the ten countries evaluated individually.',
      'Si los municipios de un país cambian en la unión de 2011→2012 como cambian en años ordinarios. Bolivia está en las muestras global y sudamericana, pero no entre los diez países evaluados individualmente.']],
  ] },
  dmsp_rh: { src: 'Chiovelli et al. (2026)', doi: '10.1093/ej/ueaf134', venue: 'The Economic Journal', rows: [
    [['How the join is made', 'Cómo se hace la unión'], ['Extremely randomized trees, trained on 30″ pixels of 2013 worldwide with indicators for broad world regions, convert VIIRS from 2014 on into DMSP-like digital numbers. DMSP before 2014 is corrected for blooming and top coding.',
      'Árboles extremadamente aleatorizados, entrenados con píxeles de 30″ de 2013 de todo el mundo e indicadores de grandes regiones, convierten VIIRS desde 2014 en números digitales tipo DMSP. DMSP antes de 2014 se corrige por desborde y saturación.']],
    [['How it is evaluated', 'Cómo se evalúa'], ['Out of sample (trained on 2012, tested on 2013) on the global set of pixels and on Africa: RMSE 1.50 DN; 95 % of lit pixels predicted lit, but only 53 % of the pixels predicted lit are lit. Validated against local development in 34 African countries, Mozambique, Indonesia and India, including within-unit panels that span the 2013→2014 switch, and against GDP across countries and within countries over time.',
      'Fuera de muestra (entrenado con 2012, probado con 2013) en el conjunto global de píxeles y en África: RMSE de 1,50 DN; el 95 % de los píxeles iluminados se predicen iluminados, pero solo el 53 % de los predichos iluminados lo están. Validado frente al desarrollo local en 34 países africanos, Mozambique, Indonesia e India, incluidos paneles por unidad que cruzan el cambio de sensor de 2013→2014, y frente al PIB entre países y dentro de cada país en el tiempo.']],
    [['What is not checked', 'Lo que no se verifica'], ['Whether the dim and bright municipalities of one country cross the 2013→2014 switch alike. The within-unit panels show that changes across the switch track development on average; they are in Africa and Asia.',
      'Si los municipios tenues y brillantes de un país cruzan igual el cambio de sensor de 2013→2014. Los paneles por unidad muestran que los cambios a través del cambio de sensor siguen al desarrollo en promedio; son de África y Asia.']],
  ] },
};
const CONTRIBUTION: [Bi, Bi][] = [
  [['Diagnose', 'Diagnosticar'], ['Show, municipality by municipality, that both global joins fail in Bolivia: the change across the join depends on how bright a municipality is, and the national total hides it. A second break, the January 2017 input step, sits inside the VIIRS era of both series.',
    'Mostrar, municipio por municipio, que ambas uniones globales fallan en Bolivia: el cambio en la unión depende de cuán brillante es el municipio, y el total nacional lo oculta. Una segunda ruptura, el salto de insumos de enero de 2017, está dentro de la era VIIRS de ambas series.']],
  [['Correct', 'Corregir'], ['Put each series on one scale from 1992 to 2024 with Bolivia\'s own data: one link per municipality through an emulated overlap year, with a 95 % interval; the 2017 step removed, and 2009 repaired in the DMSP-like series. The tests were fixed in advance, and every result is reported, failures included.',
    'Poner cada serie en una sola escala de 1992 a 2024 con datos de la propia Bolivia: un enlace por municipio a través de un año de solapamiento emulado, con un intervalo del 95 %; el salto de 2017 eliminado y 2009 reparado en la serie DMSP-like. Las pruebas se fijaron de antemano y se informa cada resultado, incluidos los fracasos.']],
  [['Open', 'Abrir'], ['Publish both corrected panels, both original panels, the code, the documents, and a kit that rebuilds the correction from the original data with one command.',
    'Publicar ambos paneles corregidos, ambos paneles originales, el código, los documentos y un kit que reconstruye la corrección desde los datos originales con un solo comando.']],
];

const DOCS: [string, Bi][] = [
  ['overview', ['Overview: what passes and what does not', 'Resumen: qué pasa y qué no']],
  ['methods', ['Methods, step by step', 'Métodos, paso a paso']],
  ['preregistration', ['Pre-registration', 'Prerregistro']],
  ['decisions', ['Decision log', 'Registro de decisiones']],
  ['replication', ['Replication', 'Replicación']],
  ['changelog', ['Changelog', 'Historial de cambios']],
];

function Seg<T extends string>({ value, set, opts, label }: { value: T; set: (v: T) => void; opts: [T, string][]; label: string }) {
  return <div class="seg" role="group" aria-label={label}>{opts.map(([v, l]) => <button aria-pressed={value === v} onClick={() => set(v)}>{l}</button>)}</div>;
}

export default function MethodsView({ lang, rh, kit, dataBase }: Props) {
  const es = lang === 'es';
  const i = es ? 1 : 0;
  const L = (en: string, x: string) => (es ? x : en);
  const ui = t(lang);
  const [m, setM] = useState<'sum' | 'pw'>('sum');
  const [k, setK] = useState<K>('viirs_rh');
  const status = (a: string, b: string): [string, string] => (es ? STATUS_ES[`${a} | ${b}`] : null) ?? [a, b];
  const untranslated = es && KS.some((d) => rh[d].status.some(([a, b]) => !STATUS_ES[`${a} | ${b}`]));
  const toc: [string, string][] = [['why', L('Why', 'Por qué')], ['problem', L('The evidence', 'La evidencia')], ['method', L('The method', 'El método')], ['link', L('The link', 'El enlace')],
    ['results', L('What passes', 'Qué pasa')], ['use', L('Using the panels', 'Usar los paneles')], ['replicate', L('Replicate it', 'Replicarlo')], ['documents', L('Full documents', 'Documentos completos')]];
  const card = 'card p-5 sm:p-6 min-w-0';
  const H2 = ({ id, eyebrow, children }: { id: string; eyebrow: string; children: any }) => (
    <div id={id} class="scroll-mt-24"><div class="eyebrow">{eyebrow}</div><h2 class="mt-1.5 text-[26px] font-semibold tracking-tight">{children}</h2></div>);

  return (
    <div class="pt-10">
      <div class="eyebrow">{L('Methods', 'Métodos')}</div>
      <h1 class="mt-2 text-[36px] sm:text-[40px] font-semibold tracking-tight leading-tight max-w-[22ch]">{L('How the two panels were reharmonized', 'Cómo se rearmonizaron los dos paneles')}</h1>
      <p class="mt-4 text-[17px] text-ink-2 max-w-[78ch] leading-relaxed">{L(
        'Both night-light series are global products that join two satellite eras, and their makers calibrate and evaluate the join with data from around the world. A harmonization that holds for the world need not hold for one country, and in Bolivia it does not: across the change of sensor, dim municipalities jump far more than in any ordinary year, while the national total looks ordinary.',
        'Las dos series de luces nocturnas son productos globales que unen dos eras satelitales, y sus autores calibran y evalúan la unión con datos de todo el mundo. Una armonización que funciona para el mundo no tiene por qué funcionar para un país, y en Bolivia no funciona: en el cambio de sensor, los municipios tenues saltan mucho más que en cualquier año ordinario, mientras el total nacional parece ordinario.')}</p>
      <p class="mt-3 text-[16px] text-ink-2 max-w-[78ch] leading-relaxed">{L(
        'The reharmonized panels correct the join for Bolivia\'s 343 municipalities and put each series on one scale from 1992 to 2024. Each municipality is linked across the seam by its own factor, estimated through an overlap year that the data lack and an emulator supplies, with a 95 % interval. The tests were fixed in advance, with dated amendments, and what fails is reported too.',
        'Los paneles rearmonizados corrigen la unión para los 343 municipios de Bolivia y ponen cada serie en una sola escala de 1992 a 2024. Cada municipio se enlaza a través de la costura con su propio factor, estimado mediante un año de solapamiento que los datos no tienen y que aporta un emulador, con un intervalo del 95 %. Las pruebas se fijaron de antemano, con enmiendas fechadas, y lo que falla también se informa.')}</p>
      <div class="mt-6 grid gap-3 grid-cols-2 lg:grid-cols-4 max-w-[1100px]">
        {([
          [`343 × 33`, L('municipalities × years, 1992–2024, on one scale', 'municipios × años, 1992–2024, en una escala')],
          [L('1 factor', '1 factor'), L('per municipality and measure, with a 95 % interval', 'por municipio y medida, con un intervalo del 95 %')],
          [L('fixed first', 'fijadas antes'), L('tests and bars, in a pre-registration with a recorded SHA-256', 'pruebas y umbrales, en un prerregistro con SHA-256 registrado')],
          [L('13 min', '13 min'), L('to rebuild both panels from the original data, with one command', 'para reconstruir ambos paneles desde los datos originales, con un comando')],
        ] as [string, string][]).map(([v, d]) => (
          <div class="card p-4"><div class="text-[22px] font-semibold text-ink num">{v}</div><p class="mt-1 text-[13px] text-ink-2 leading-snug">{d}</p></div>
        ))}
      </div>
      <nav class="mt-6 flex flex-wrap gap-1.5" aria-label={L('On this page', 'En esta página')}>
        {toc.map(([id, l]) => <a class="chip hover:!border-sand/60 hover:text-ink" href={`#${id}`}>{l}</a>)}
      </nav>

      {/* 1. Why */}
      <section class="mt-16">
        <H2 id="why" eyebrow="1">{L('Why reharmonize: harmonized for the world is not harmonized for a country', 'Por qué rearmonizar: armonizado para el mundo no es armonizado para un país')}</H2>
        <p class="mt-3 text-[15px] text-ink-2 max-w-[80ch] leading-relaxed">{L(
          'Each source joins two satellite eras with a model trained on data from around the world, and shows that the join works with global, continental and selected-country checks. Those checks compare levels within one year or totals over large areas, and, for the DMSP-like series, relate changes to development in within-unit panels. None asks whether the dim and bright municipalities of one country cross the join alike. That is the question for anyone who compares places within a country over time, and for Bolivia the answer is no.',
          'Cada fuente une dos eras satelitales con un modelo entrenado con datos de todo el mundo, y muestra que la unión funciona con verificaciones globales, continentales y de países seleccionados. Esas verificaciones comparan niveles dentro de un año o totales sobre grandes áreas y, para la serie DMSP-like, relacionan los cambios con el desarrollo en paneles por unidad. Ninguna pregunta si los municipios tenues y brillantes de un país cruzan igual la unión. Esa es la pregunta para quien compara lugares dentro de un país a lo largo del tiempo, y para Bolivia la respuesta es no.')}</p>
        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          {KS.map((d) => (
            <div class={card}>
              <h3 class="text-[17px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]}</h3>
              <p class="mt-0.5 text-[13px] text-ink-3">{GLOBAL[d].src}, <em>{GLOBAL[d].venue}</em> · <a class="hover:text-ink underline decoration-white/20" href={`https://doi.org/${GLOBAL[d].doi}`}>doi:{GLOBAL[d].doi}</a></p>
              <dl class="mt-4 grid gap-3 text-[14px]">
                {GLOBAL[d].rows.map(([h, p], n) => (
                  <div><dt class={`eyebrow ${n === 2 ? '!text-sand' : ''}`}>{h[i]}</dt><dd class="mt-1 text-ink-2 leading-relaxed">{p[i]}</dd></div>
                ))}
              </dl>
            </div>
          ))}
        </div>
        <div class="mt-4 card p-5 sm:p-6">
          <h3 class="text-[16px] font-semibold">{L('What Bolivia shows: an ordinary national change hides abnormal municipal ones', 'Lo que muestra Bolivia: un cambio nacional ordinario oculta cambios municipales anormales')}</h3>
          <div class="mt-3 overflow-x-auto">
            <table class="w-full text-[13.5px] num">
              <thead class="text-ink-3 text-left"><tr>
                <th class="py-1.5 pr-4 font-normal">{L('Published panel', 'Panel publicado')}</th><th class="py-1.5 pr-4 font-normal">{L('Window', 'Ventana')}</th>
                <th class="py-1.5 pr-4 font-normal">{L('Bolivia (national total)', 'Bolivia (total nacional)')}</th><th class="py-1.5 font-normal">{L('Dimmest fifth with light', 'Quinto más tenue con luz')}</th>
              </tr></thead>
              <tbody class="divide-y divide-white/[.06] align-top">
                {KS.map((d) => {
                  const T = rh[d].seam_tests.sum, nat = T.national?.[0], f = T.raw.find((r) => r.change !== null);
                  const lg = (v: number) => { const d = Math.abs(v) < 0.01 && v !== 0 ? 3 : 2;  // +0.003, not +0.00
                    return `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toLocaleString(es ? 'es' : 'en', { minimumFractionDigits: d, maximumFractionDigits: d })}`; };
                  const cell = (v: number, lo: number, hi: number) => {
                    const ok = v >= lo && v <= hi;
                    return <><span class="text-ink">{lg(v)}</span> <span class="text-ink-3">[{lg(lo)}, {lg(hi)}]</span> <span class={ok ? 'text-[#7fe3d6]' : 'text-[#f08a8a]'}>{ok ? L('✓ ordinary', '✓ ordinario') : L('✕ abnormal', '✕ anormal')}</span></>;
                  };
                  return (
                    <tr>
                      <td class="py-2 pr-4 text-ink whitespace-nowrap">{NAME[d]}</td>
                      <td class="py-2 pr-4 text-ink-2 whitespace-nowrap">{rh[d].window.join('→')}</td>
                      <td class="py-2 pr-4">{nat ? cell(nat.value, nat.lo, nat.hi) : '—'}</td>
                      <td class="py-2">{f ? <>Q{f.q}: {cell(f.change!, f.lo!, f.hi!)}</> : '—'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p class="mt-2 text-[12.5px] text-ink-3">{L('Change in total light, log points. In brackets, the range of ordinary changes over windows of the same length inside one era. In the DMSP-like series no municipality of the dimmest fifth has DMSP light in 2013, so Q2 is the dimmest with a change.',
            'Cambio de la luz total, en puntos log. Entre corchetes, el rango de cambios ordinarios en ventanas de la misma duración dentro de una era. En la serie DMSP-like ningún municipio del quinto más tenue tiene luz DMSP en 2013, así que Q2 es el más tenue con un cambio.')}</p>
        </div>
        <div class="mt-4 card p-5 sm:p-6 !border-sand/30">
          <h3 class="text-[16px] font-semibold">{L('The contribution of this project', 'La contribución de este proyecto')}</h3>
          <ol class="mt-3 grid gap-3 sm:grid-cols-3">
            {CONTRIBUTION.map(([h, p], n) => (
              <li class="min-w-0"><div class="flex items-center gap-2"><span class="w-6 h-6 rounded-full border border-sand/50 text-sand grid place-items-center text-[12px] num">{n + 1}</span><span class="text-[15px] font-semibold text-ink">{h[i]}</span></div>
                <p class="mt-1.5 text-[14px] text-ink-2 leading-relaxed">{p[i]}</p></li>
            ))}
          </ol>
        </div>
      </section>

      {/* 2. The evidence */}
      <section class="mt-16">
        <H2 id="problem" eyebrow="2">{L('The evidence: two eras that do not match in Bolivia', 'La evidencia: dos eras que no coinciden en Bolivia')}</H2>
        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          {KS.map((d) => (
            <div class={card}>
              <h3 class="text-[17px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]}</h3>
              <ul class="mt-3 grid gap-1 text-[14px] text-ink-2">
                <li>{PROBLEM[d].from[i]}</li><li>{PROBLEM[d].to[i]}</li>
              </ul>
              <ol class="mt-3 grid gap-2 text-[14px] text-ink list-decimal pl-5">
                {PROBLEM[d].breaks.map((b) => <li>{b[i]}</li>)}
              </ol>
            </div>
          ))}
        </div>
        <div class="mt-6 flex flex-wrap items-center justify-between gap-3">
          <p class="text-[14.5px] text-ink-2 max-w-[70ch]">{L(
            'The change across the seam by brightness fifth (fifths of the VIIRS-like 2011 population-weighted mean), in log points. Grey bars are each fifth\'s range of ordinary changes inside one era; a dot outside its bar is an abnormal jump.',
            'El cambio a través de la costura por quinto de brillo (quintos de la media ponderada por población VIIRS-like de 2011), en puntos log. Las barras grises son el rango de cambios ordinarios de cada quinto dentro de una era; un punto fuera de su barra es un salto anormal.')}</p>
          <Seg value={m} set={setM} label={L('Measure', 'Medida')} opts={[['sum', L('Total light', 'Luz total')], ['pw', L('Population-weighted mean', 'Media ponderada por población')]]} />
        </div>
        <div class="mt-3 grid gap-4 md:grid-cols-2">
          {KS.map((d) => {
            const g = rh[d].seam_tests[m].gradient;
            return (
              <div class="card p-4 min-w-0">
                <h3 class="text-[14px] font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]}
                  <span class="text-ink-3 font-normal">· {rh[d].window.join('→')}</span></h3>
                <PlotBox label={L(`The seam by brightness fifth, ${NAME[d]}`, `La costura por quinto de brillo, ${NAME[d]}`)} height={250} deps={[m, lang]}
                  build={(w) => seamByFifth({ s: rh[d], m, ds: d, lang, width: w, height: 250 })} />
                <p class="mt-1 text-[12.5px] text-ink-2">{L('Gradient', 'Gradiente')} {d === 'viirs_rh' ? 'Q1 − Q4' : 'Q2 − Q5'}: {L('published', 'publicado')} <span class="num text-ink">{fmt(g[0], lang)}</span> → {L('reharmonized', 'rearmonizado')} <span class="num text-ink">{fmt(g[1], lang)}</span>
                  {d === 'dmsp_rh' && <span class="text-ink-3"> · {L('Q1 has no DMSP light in 2013, so no change', 'Q1 no tiene luz DMSP en 2013, así que no hay cambio')}</span>}</p>
              </div>
            );
          })}
        </div>
        <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
          <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ORIGINAL }} />{L('Published', 'Publicado')}</span>
          <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style={{ background: `linear-gradient(90deg,${SERIES.viirs} 50%,${SERIES.dmsp} 50%)` }} />{L('Reharmonized', 'Rearmonizado')}</span>
          <span class="inline-flex items-center gap-1.5"><span class="w-3 h-2.5 rounded-sm bg-white/10" />{L('Range of ordinary changes within an era', 'Rango de cambios ordinarios dentro de una era')}</span>
        </div>
      </section>

      {/* 3. The method */}
      <section class="mt-16">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <H2 id="method" eyebrow="3">{L('The method, step by step', 'El método, paso a paso')}</H2>
          <Seg value={k} set={setK} label={L('Series', 'Serie')} opts={[['viirs_rh', 'VIIRS-like v1.1.1'], ['dmsp_rh', 'DMSP-like v1.0.1']]} />
        </div>
        <p class="mt-3 text-[14.5px] text-ink-2 max-w-[75ch]">{L(
          'Each step is one Python script in the package, run in order by run_all.sh. Each writes its results, the versions it ran with and the SHA-256 of every input it read to a JSON file, so every number on this page can be traced.',
          'Cada paso es un script de Python del paquete, ejecutados en orden por run_all.sh. Cada uno escribe sus resultados, las versiones con que se ejecutó y el SHA-256 de cada insumo que leyó en un archivo JSON, así que cada cifra de esta página se puede rastrear.')}</p>
        <ol class="mt-6 grid gap-3">
          {STEPS[k].map((s, n) => (
            <li class="card p-5 grid gap-3 sm:grid-cols-[44px_minmax(0,1fr)] min-w-0">
              <div class="w-9 h-9 rounded-full border border-white/15 grid place-items-center text-[15px] font-semibold num" style={{ color: SERIES[k] }}>{n + 1}</div>
              <div class="min-w-0">
                <div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                  <h3 class="text-[17px] font-semibold">{s.h[i]}</h3>
                  <span class="text-[12px] text-ink-3 font-mono">{s.file.split(', ').map((f, j) => <>{j > 0 && ', '}<a class="hover:text-sand" href={`${GH}${PKG[k]}/harmonize/${f}`}>{f}</a></>)}</span>
                  <a class="text-[12px] text-sand hover:underline" href={`${link('docs', lang, `${SLUG[k]}/methods`)}`}>METHODS §{s.sec}</a>
                </div>
                {s.p.map((p) => <p class="mt-2 text-[14.5px] text-ink-2 leading-relaxed max-w-[90ch]">{p[i]}</p>)}
              </div>
            </li>
          ))}
        </ol>
      </section>

      {/* 4. The link */}
      <section class="mt-16">
        <H2 id="link" eyebrow="4">{L('The link, in four formulas', 'El enlace, en cuatro fórmulas')}</H2>
        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          {([
            [L('The raw link', 'El enlace en bruto'), 'ln L̂ᵢ = ln Xᵢ,new(2013) − ln Xᵢ,old(2013)',
              L('One municipality, one overlap year (2013): its light on the later era\'s scale over its light on the earlier era\'s scale. One side is observed, the other emulated: VIIRS-like observes VIIRS and emulates the reconstruction; DMSP-like observes DMSP and emulates the derived scale.',
                'Un municipio, un año de solapamiento (2013): su luz en la escala de la era posterior sobre su luz en la escala de la era anterior. Un lado se observa y el otro se emula: VIIRS-like observa VIIRS y emula la reconstrucción; DMSP-like observa DMSP y emula la escala derivada.')],
            [L('Its error', 'Su error'), 'σᵢ² = σ²emu,Q (+ σ²ε,Q for DMSP-like)',
              L('The emulator\'s out-of-sample error in the unit\'s brightness fifth, measured on held-out years. In the DMSP-like panel, DMSP\'s own year-to-year noise is added, because one DMSP year anchors the link.',
                'El error fuera de muestra del emulador en el quinto de brillo de la unidad, medido en años reservados. En el panel DMSP-like se suma el ruido anual propio de DMSP, porque un solo año DMSP ancla el enlace.')],
            [L('Shrinkage (empirical Bayes)', 'Contracción (Bayes empírico)'), 'ln Lᵢ = wᵢ ln L̂ᵢ + (1 − wᵢ) xᵢ′β,   wᵢ = τ² / (τ² + σᵢ²)',
              L('Each raw link is pulled toward the mean of its brightness fifth and department (xᵢ′β, by weighted least squares; τ² by the method of moments). Noisy links, mostly in dim units, are pulled most. Units without a raw link, because one side is dark, take the prior xᵢ′β with its wider variance.',
                'Cada enlace en bruto se acerca a la media de su quinto de brillo y departamento (xᵢ′β, por mínimos cuadrados ponderados; τ² por el método de momentos). Los enlaces ruidosos, sobre todo en unidades tenues, se acercan más. Las unidades sin enlace en bruto, porque un lado está oscuro, toman el a priori xᵢ′β con su varianza mayor.')],
            [L('The series and its interval', 'La serie y su intervalo'), 'Xᵢ,t^rh = Xᵢ,t · Lᵢ,   95 %: Xᵢ,t · exp(ln Lᵢ ± 1.96 sdᵢ)',
              L('Every earlier-era value of a unit is multiplied by the same factor, so its bounds move together; later-era values are the corrected published ones and carry no interval. Where the earlier era reads zero, no level can be linked and the value is left missing.',
                'Cada valor de la era anterior de una unidad se multiplica por el mismo factor, así que sus cotas se mueven juntas; los valores de la era posterior son los publicados corregidos y no llevan intervalo. Donde la era anterior marca cero, no hay nivel que enlazar y el valor queda vacío.')],
          ] as [string, string, string][]).map(([h, f, p]) => (
            <div class={card}>
              <h3 class="text-[16px] font-semibold">{h}</h3>
              <div class="mt-3 rounded-xl bg-[#0a191c] border border-white/[.08] px-4 py-3 font-mono text-[14px] text-ink overflow-x-auto whitespace-nowrap">{f}</div>
              <p class="mt-3 text-[14px] text-ink-2 leading-relaxed">{p}</p>
            </div>
          ))}
        </div>
        <div class="mt-4 card p-5 sm:p-6">
          <h3 class="text-[16px] font-semibold">{L('What the link changes, and what it does not', 'Qué cambia el enlace y qué no')}</h3>
          <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-5 max-w-[95ch]">
            <li>{L('It changes each municipality\'s level before the seam, by one factor for all those years.', 'Cambia el nivel de cada municipio antes de la costura, con un factor para todos esos años.')}</li>
            <li>{L('It does not change a municipality\'s growth inside the earlier era: that stays the source\'s own (apart from the DMSP-like 2009 repair). National growth does change, because municipalities are re-weighted.', 'No cambia el crecimiento de un municipio dentro de la era anterior: sigue siendo el de la fuente (salvo la reparación de 2009 en DMSP-like). El crecimiento nacional sí cambia, porque los municipios se reponderan.')}</li>
            <li>{L('Across the seam, a municipality\'s change is carried by DMSP, through the emulator: that is what makes growth across 1992–2024 readable.', 'A través de la costura, el cambio de un municipio lo lleva DMSP, mediante el emulador: eso es lo que hace legible el crecimiento a lo largo de 1992–2024.')}</li>
          </ul>
          <div class="mt-5 overflow-x-auto">
            <table class="w-full text-[13.5px] num">
              <thead class="text-ink-3 text-left"><tr>
                <th class="py-1.5 pr-4 font-normal">{L('Panel', 'Panel')}</th><th class="py-1.5 pr-4 font-normal">{L('Measure', 'Medida')}</th>
                <th class="py-1.5 pr-4 font-normal">{L('Own link', 'Enlace propio')}</th><th class="py-1.5 pr-4 font-normal">{L('Prior link', 'Enlace a priori')}</th>
                <th class="py-1.5 font-normal">{L('Unit-years with no value', 'Unidades-año sin valor')}</th>
              </tr></thead>
              <tbody class="divide-y divide-white/[.06]">
                {KS.flatMap((d) => (['sum', 'pw'] as const).map((x) => (
                  <tr>
                    <td class="py-1.5 pr-4 text-ink">{NAME[d]}</td>
                    <td class="py-1.5 pr-4 text-ink-2">{x === 'sum' ? L('Total light (and per person)', 'Luz total (y por persona)') : L('Population-weighted mean', 'Media ponderada por población')}</td>
                    <td class="py-1.5 pr-4">{int(rh[d].links[x].shrunk ?? 0, lang)}</td>
                    <td class="py-1.5 pr-4">{int(rh[d].links[x].prior ?? 0, lang)}</td>
                    <td class="py-1.5">{int(rh[d].missing[x], lang)} {L('of', 'de')} {int(343 * (d === 'viirs_rh' ? 20 : 22), lang)}</td>
                  </tr>
                )))}
              </tbody>
            </table>
            <p class="mt-2 text-[12px] text-ink-3">{L('Municipalities out of 343; unit-years out of the earlier era\'s (VIIRS-like 1992–2011, DMSP-like 1992–2013).', 'Municipios de 343; unidades-año de la era anterior (VIIRS-like 1992–2011, DMSP-like 1992–2013).')}</p>
          </div>
        </div>
      </section>

      {/* 5. Results */}
      <section class="mt-16">
        <H2 id="results" eyebrow="5">{L('What passes and what does not', 'Qué pasa y qué no')}</H2>
        <p class="mt-3 text-[14.5px] text-ink-2 max-w-[75ch]">{L('Each package\'s own summary, as in its README. Failures are kept in the record and in the documentation.', 'El resumen de cada paquete, tal como está en su README. Los fracasos quedan en el registro y en la documentación.')}
          {untranslated && <span class="chip ml-2 !py-0.5">{L('', 'algunas filas en inglés')}</span>}</p>
        <div class="mt-5 grid gap-4 xl:grid-cols-2 items-start">
          {KS.map((d) => (
            <div class={card}>
              <h3 class="text-[17px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]} v{rh[d].version}</h3>
              <table class="mt-3 w-full text-[13.5px] leading-snug">
                <tbody class="divide-y divide-white/[.06] align-top">
                  {rh[d].status.map(([a, b]) => { const [x, y] = status(a, b); return (
                    <tr><td class="py-2 pr-3 w-[42%] text-ink-2"><Md s={x} /></td><td class="py-2 text-ink-2"><Md s={y} /></td></tr>
                  ); })}
                </tbody>
              </table>
              <details class="mt-4 group">
                <summary class="cursor-pointer text-[13.5px] text-sand hover:underline">{L('Every pre-registered test, as recorded', 'Cada prueba prerregistrada, tal como se registró')}</summary>
                {(['published', 'method', 'alternative'] as const).map((g) => {
                  const ids = Object.keys(rh[d].tests).filter((x) => rh[d].test_group?.[x] === g);
                  if (!ids.length) return null;
                  return (
                    <div class="mt-3">
                      <div class="eyebrow">{GROUP[g][i]}</div>
                      <ul class="mt-1.5 grid gap-1">
                        {ids.map((x) => { const ok = rh[d].tests[x]; return (
                          <li class="grid grid-cols-[64px_120px_minmax(0,1fr)] gap-2 text-[13px] items-baseline">
                            <span class={ok ? 'text-[#7fe3d6]' : ok === false ? 'text-[#f08a8a]' : 'text-ink-3'}>{ok ? `✓ ${L('pass', 'pasa')}` : ok === false ? `✕ ${L('fail', 'falla')}` : '—'}</span>
                            <span class="font-mono text-ink text-[12.5px]">{x.replace("'", '′')}</span>
                            <span class="text-ink-2">{TESTS[d][x]?.[i] ?? ''}</span>
                          </li>
                        ); })}
                      </ul>
                    </div>
                  );
                })}
              </details>
            </div>
          ))}
        </div>
        <h3 class="mt-10 text-[18px] font-semibold">{L('Bolivia\'s total light in both editions', 'La luz total de Bolivia en ambas ediciones')}</h3>
        <p class="mt-1 text-[14px] text-ink-2 max-w-[75ch]">{L('The published panel (dashed, broken at the seam) and the reharmonized one, with the sum of its units\' 95 % link bounds: an envelope, not a 95 % interval of the total. Units with no value count as zero, as in the packages: the source records no light there. On the linked scale their light is unknown; they hold at most 0.06 % of the anchor year\'s light in VIIRS-like, but in DMSP-like the units missing in 1992 hold 4.5 %, so its early totals are a little low.', 'El panel publicado (discontinuo, cortado en la costura) y el rearmonizado, con la suma de los límites del 95 % de los enlaces de sus unidades: una envolvente, no un intervalo del 95 % del total. Las unidades sin valor cuentan como cero, como en los paquetes: la fuente no registra luz allí. En la escala enlazada su luz es desconocida; en VIIRS-like tienen como mucho el 0,06 % de la luz del año de anclaje, pero en DMSP-like las unidades sin valor en 1992 tienen el 4,5 %, así que sus primeros totales quedan algo bajos.')}</p>
        <div class="mt-3 grid gap-4 md:grid-cols-2">
          {KS.map((d) => (
            <div class="card p-4 min-w-0">
              <h4 class="text-[14px] font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]} <span class="text-ink-3 font-normal">· {UNITS[d]}</span></h4>
              <PlotBox label={L(`Bolivia's total light, ${NAME[d]}, published and reharmonized`, `Luz total de Bolivia, ${NAME[d]}, publicada y rearmonizada`)} height={260} deps={[lang]}
                build={(w) => nationalBoth({ s: rh[d], ds: d, lang, width: w, height: 260, eraLabels: ui.era[d] as [string, string], units: UNITS[d] })} />
            </div>
          ))}
        </div>
      </section>

      {/* 6. Using the panels */}
      <section class="mt-16">
        <H2 id="use" eyebrow="6">{L('Using the reharmonized panels', 'Usar los paneles rearmonizados')}</H2>
        <div class="mt-5 grid gap-4 lg:grid-cols-3">
          <div class={card}>
            <h3 class="text-[16px] font-semibold">{L('What you can do now', 'Lo que ahora se puede hacer')}</h3>
            <ul class="mt-3 grid gap-2 text-[14px] text-ink-2 list-disc pl-5">
              <li>{L('Read a municipality\'s growth across the whole of 1992–2024, including across the seam.', 'Leer el crecimiento de un municipio en todo 1992–2024, también a través de la costura.')}</li>
              <li>{L('Compare levels between any two years of one series, with the 95 % interval before the seam.', 'Comparar niveles entre dos años cualesquiera de una serie, con el intervalo del 95 % antes de la costura.')}</li>
              <li>{L('Compare growth (never levels) between the two series.', 'Comparar el crecimiento (nunca los niveles) entre las dos series.')}</li>
            </ul>
            <p class="mt-3 text-[13px] text-ink-3">{L('Reharmonized: total light, light per person and the population-weighted mean. Other measures (lit share, lit mean, non-residential share…) remain on the original panels.', 'Rearmonizadas: luz total, luz por persona y media ponderada por población. Las demás medidas (territorio iluminado, brillo de zonas iluminadas, luz no residencial…) siguen en los paneles originales.')}</p>
          </div>
          {KS.map((d) => (
            <div class={card}>
              <h3 class="text-[16px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[d] }} />{L(`Keep in mind: ${NAME[d]}`, `Tenga en cuenta: ${NAME[d]}`)}</h3>
              <ol class="mt-3 grid gap-2 text-[14px] text-ink-2 list-decimal pl-5">{CAUTIONS[d].map((c) => <li>{c[i]}</li>)}</ol>
            </div>
          ))}
        </div>
        <div class="mt-4 flex flex-wrap gap-2">
          <a class="btn btn-primary !py-1.5 text-[13px]" href={link('explore', lang)}>{L('Explore the reharmonized map', 'Explorar el mapa rearmonizado')} →</a>
          <a class="btn !py-1.5 text-[13px]" href={link('original', lang)}>{L('The original panels', 'Los paneles originales')}</a>
        </div>
      </section>

      {/* 7. Replicate */}
      <section class="mt-16">
        <H2 id="replicate" eyebrow="7">{L('Replicate it from the original data', 'Replicarlo desde los datos originales')}</H2>
        <div class="mt-5 grid gap-4 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] items-start">
          <div class={card}>
            <p class="text-[14.5px] text-ink-2 leading-relaxed">{L(
              'One zip holds both packages (code, locked environment, documentation), the original data they start from (the 66 annual rasters and the published panels\' files, with their checksums), and a script that rebuilds both panels and compares every output with the published one.',
              'Un zip contiene ambos paquetes (código, entorno fijado, documentación), los datos originales de los que parten (los 66 rásteres anuales y los archivos de los paneles publicados, con sus sumas) y un script que reconstruye ambos paneles y compara cada salida con la publicada.')}</p>
            <pre class="mt-4 text-[12.5px] leading-relaxed bg-[#0a191c] border border-white/[.08] rounded-xl p-3 overflow-x-auto text-[#e7efe9]"><code>{'unzip ntl4bolivia_reharmonization_kit.zip\ncd ntl4bolivia_reharmonization_kit\n./replicate.sh        # about 13 minutes; ends with REPRODUCED'}</code></pre>
            <div class="mt-4 flex flex-wrap items-center gap-2">
              {kit && <a class="btn btn-primary" href={`${dataBase}${kit.path}`} download="">{L('Download the kit', 'Descargar el kit')} · {bytes(kit.bytes, lang)}</a>}
              <a class="btn" href={link('data', lang, 'replication')}>{L('What is inside, and requirements', 'Contenido y requisitos')}</a>
            </div>
            {kit && <p class="mt-2 text-[11.5px] text-ink-3 num break-all">sha256 {kit.sha256}</p>}
          </div>
          <div class="card p-5 sm:p-6 border-[#7fe3d6]/30 bg-[#7fe3d6]/[.05]">
            <h3 class="text-[16px] font-semibold">{L('Tested on 2026-12-03', 'Probado el 2026-12-03')}</h3>
            <p class="mt-2 text-[14px] text-ink-2 leading-relaxed">{L(
              'Unzipped into an empty folder on macOS (Apple silicon): 12.8 minutes, peak memory 7.3 GB, REPRODUCED. All 31 outputs that are not JSON (panels, dictionaries, link tables, figures, the 13 corrected images) were byte-identical to the published ones; the results of the JSON files matched to 2e-16.',
              'Descomprimido en una carpeta vacía en macOS (Apple silicon): 12,8 minutos, memoria máxima 7,3 GB, REPRODUCED. Las 31 salidas que no son JSON (paneles, diccionarios, tablas de enlaces, figuras, las 13 imágenes corregidas) fueron idénticas byte a byte a las publicadas; los resultados de los JSON coincidieron hasta 2e-16.')}</p>
            <p class="mt-3 text-[13px] text-ink-3">{L('Each package\'s REPLICATION.md lists its steps, what each reads and writes, and which output each number in METHODS.md comes from.', 'El REPLICATION.md de cada paquete enumera sus pasos, qué lee y escribe cada uno, y de qué salida sale cada cifra de METHODS.md.')}</p>
          </div>
        </div>
      </section>

      {/* 8. Documents */}
      <section class="mt-16">
        <H2 id="documents" eyebrow="8">{L('The full documents', 'Los documentos completos')}</H2>
        <p class="mt-3 text-[14.5px] text-ink-2 max-w-[75ch]">{L('Rendered from each package, exactly as in the repository. METHODS is written to be used in a paper; DECISIONS gives every judgement call with the alternatives that were rejected.', 'Generados desde cada paquete, tal como están en el repositorio (en inglés). METHODS está escrito para usarse en un artículo; DECISIONS da cada decisión con las alternativas descartadas.')}</p>
        <div class="mt-5 grid gap-4 md:grid-cols-2">
          {KS.map((d) => (
            <div class={card}>
              <h3 class="text-[16px] font-semibold flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[d] }} />{NAME[d]} v{rh[d].version}</h3>
              <ul class="mt-3 grid gap-1.5 text-[14px]">
                {DOCS.map(([slug, l]) => <li><a class="text-sand hover:underline" href={link('docs', lang, `${SLUG[d]}/${slug}`)}>{l[i]}</a></li>)}
                <li><a class="text-sand hover:underline" href={link('data', lang, SLUG[d])}>{L('Download the panel, tests and code', 'Descargar el panel, las pruebas y el código')}</a></li>
                <li><a class="text-sand hover:underline" href={`https://github.com/quarcs-lab/ntl4bolivia/tree/main/${PKG[d]}`}>{L('The package on GitHub', 'El paquete en GitHub')} ↗</a></li>
              </ul>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
