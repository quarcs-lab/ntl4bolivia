/**
 * NTL4Bolivia 2.1: the Earth Engine app of the dataset viirs-like-monthly-reharmonized.
 * Written by gee-apps/build.mjs from gee-apps/ntl4bolivia_monthly_app.js: edit that file, not this one.
 *
 * The map shows the light of one month of the dataset over Bolivia's 343 units. Click a place: the app draws
 * three rings around it (1, 5 and 10 km) and charts, for the 12 months of the chosen year, the dataset's plain
 * mean or PW mean of the pixels in each ring, computed on the fly in Earth Engine from the same images, masks,
 * weights and reducers that made the dataset (pipelines/ee/originals.py --monthly). No reharmonized monthly image
 * is stored: the app builds it from the source, two constants and each unit's links, as check_monthly() in
 * pipelines/ee/reharmonized_ee.py does.
 *
 * The two published apps (gee-apps/viirs-like-monthly-original.js, gee-apps/viirs-like-monthly-reharmonized.js)
 * are this file with DATASET set and, in the reharmonized one, its constants written into reharmonization() at
 * the end; gee-apps/build.mjs writes them, and gee-apps/check/ runs build() under Node to check it against each
 * dataset's panel. The annual apps are gee-apps/ntl4bolivia_app.js.
 * Language: English, or Spanish with #lang=es at the end of the app's URL.
 *
 * After Jeff Howarth's (Middlebury College) "lights change time neighborhood" app, as adapted for the
 * VIIRS-like annual series by Carlos Mendez (Nagoya University). NTL4Bolivia: CC BY 4.0.
 */

var DATASET = 'viirs-like-monthly-reharmonized';

// ------------------------------------------------------------------------------------------------
// Earth Engine: the dataset's images and the statistics of a ring (no ui; also run under Node)
// ------------------------------------------------------------------------------------------------
function build(ee, datasetId) {
  var ASSETS = 'projects/ee-carlosmendez777/assets';
  var AUX = ASSETS + '/ntl4bolivia/aux';
  var BOUNDARIES = ASSETS + '/bolivia/bolivia343';
  var SOURCE = ASSETS + '/viirs_like_monthly';            // properties year and month; 1992-04 to 2024-12
  var LABELS = ASSETS + '/ntl4bolivia/units/units_15s';    // each light pixel's unit: label k = the k-th unit
  var TRANSFORM = [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335];   // 15″, as the annual
  var KINDS = {'viirs-like-monthly-original': 'original', 'viirs-like-monthly-reharmonized': 'reharmonized'};
  var kind = KINDS[datasetId];
  if (!kind) { throw new Error('not a monthly dataset: ' + datasetId); }
  var RH = kind === 'reharmonized' ? reharmonization() : null;
  if (kind === 'reharmonized' && !RH) {
    throw new Error('the reharmonized app needs its constants: run node gee-apps/build.mjs and use its output');
  }
  var SEAM = '2012-04';       // the first month of era 2 (VIIRS); era 1 (reconstructed from DMSP) ends in 2012-03
  var STEP = '2017-01';       // the source changed its VIIRS input
  var YEARS = [];
  for (var y = 1992; y <= 2024; y++) { YEARS.push(y); }
  var RADII = [1000, 5000, 10000];
  var SALT_SHARE = 0.5;

  var units = ee.FeatureCollection(BOUNDARIES);
  // 1 on the pixels of the 343 units, masked elsewhere: only the part of a ring inside Bolivia counts.
  var inside = ee.Image().byte().paint(units, 1);
  var pop = ee.Image(AUX + '/pop2024_15s').select('pop');
  var labels = RH ? ee.Image(LABELS).select('unit') : null;

  function pad(m) { return (m < 10 ? '0' : '') + m; }
  // 'YYYY-MM', the panels' key: such strings sort as the months do.
  function period(year, month) { return year + '-' + pad(month); }
  // The months of a year: the series starts in April 1992.
  function months(year) {
    var out = [];
    for (var m = (year === 1992 ? 4 : 1); m <= 12; m++) { out.push(m); }
    return out;
  }

  // exp(link) of each pixel's unit, one image per family (masked outside every unit). The values are kept in
  // double through an array image, as in reharmonized_ee.py.
  var factors = {};
  function factor(family) {
    if (!factors[family]) {
      var col = family === 'mean' ? 1 : 2;
      var values = RH.links.map(function (row) { return Math.exp(row[col]); });
      factors[family] = ee.Image(ee.Array(values)).arrayGet(labels.subtract(1).max(0)).toDouble()
        .updateMask(labels.gt(0));
    }
    return factors[family];
  }

  // The light of one month, band 'ntl'. Family 'mean' or 'pw': the original dataset has the source's image for
  // both. The reharmonized one has one image per link family (the mean link rescales the area statistics, the PW
  // link the people statistics), built from the source V, c0, F and the links (masked outside every unit):
  //   era 1, to 2012-03     V x exp(link_ln_<family>) of the pixel's unit
  //   2012-04 to 2016-12    V, then 0 below F
  //   from 2017-01          max(V - c0, 0) (0 where V <= 0), then 0 below F
  function light(family, year, month) {
    var x = ee.Image(ee.ImageCollection(SOURCE).filter(ee.Filter.eq('year', year))
      .filter(ee.Filter.eq('month', month)).first()).select([0]).toDouble();
    if (!RH) { return x.rename('ntl'); }
    var t = period(year, month);
    if (t < SEAM) { return x.multiply(factor(family)).rename('ntl'); }
    if (t >= STEP) { x = x.subtract(RH.c0).max(0).where(x.lte(0), 0); }
    return x.where(x.lt(RH.floor), 0).updateMask(labels.gt(0)).rename('ntl');
  }

  // The year's land: no permanent water that year, and not a salt flat (the annual dataset's masks).
  function land(year) {
    var water = ee.Image(AUX + '/water_15s').select('w' + year);
    var salt = ee.Image(AUX + '/saltB_15s').select('B').gte(SALT_SHARE);
    return water.eq(0).and(salt.eq(0));
  }

  // The statistic over one geometry, on the dataset's own grid: a pixel counts if its centre is inside.
  //   mean  the plain mean of the land pixels (dark pixels count as 0): ntl_mean / ntl_mean_rh
  //   pw    the mean of all pixels weighted by WorldPop 2024 people: ntl_pw / ntl_pw_rh
  function statistic(stat, year, month, geometry) {
    var img, reducer, key;
    if (stat === 'mean') {
      img = light('mean', year, month).updateMask(land(year));
      reducer = ee.Reducer.mean().unweighted();
      key = 'ntl';
    } else {
      img = ee.Image.cat([light('pw', year, month), pop.rename('w')]);
      reducer = ee.Reducer.mean().splitWeights();
      key = 'mean';
    }
    return img.updateMask(inside).reduceRegion({
      reducer: reducer, geometry: geometry, crs: 'EPSG:4326', crsTransform: TRANSFORM,
      maxPixels: 1e9, tileScale: 4
    }).get(key);
  }

  function rings(point) {
    return RADII.map(function (r) { return point.buffer(r); });
  }

  // One feature per month [year, month]: the statistic in each geometry, named by names (null where no pixel counts).
  function periodTable(stat, periods, geometries, names) {
    return ee.FeatureCollection(periods.map(function (p) {
      var props = {period: period(p[0], p[1]), year: p[0], month: p[1]};
      geometries.forEach(function (g, i) { props[names[i]] = statistic(stat, p[0], p[1], g); });
      return ee.Feature(null, props);
    }));
  }

  // The months of one year (a click's chart: 12 months x 3 rings; the 393 months at once would time out).
  function table(stat, year, geometries, names) {
    return periodTable(stat, months(year).map(function (m) { return [year, m]; }), geometries, names);
  }

  // The map: one month's image, on the 343 units.
  function mapImage(family, year, month) {
    return light(family, year, month).updateMask(inside);
  }

  // The unit that contains a point (null outside Bolivia).
  function unitAt(point) {
    return units.filterBounds(point).first();
  }

  return {
    id: datasetId, kind: kind, unit: 'nW/cm²/sr', max: 60, years: YEARS, months: months, period: period,
    seam: SEAM, step: STEP, radii: RADII, rh: RH, units: units, light: light, land: land, statistic: statistic,
    rings: rings, periodTable: periodTable, table: table, mapImage: mapImage, unitAt: unitAt
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = build;                    // Node: gee-apps/check/check_monthly.js
} else {
  app(build(ee, DATASET));
}

// ------------------------------------------------------------------------------------------------
// The app (Code Editor and published app only)
// ------------------------------------------------------------------------------------------------
function app(api) {
  var LANG = ui.url.get('lang', 'en') === 'es' ? 'es' : 'en';
  var ES = LANG === 'es';
  var SITE = 'https://quarcs-lab.github.io/ntl4bolivia/' + (ES ? 'es/' : '');
  var RH = api.kind === 'reharmonized';
  var START = {lon: -68.15, lat: -16.5, zoom: 8};      // La Paz

  // The site's colours (site/src/styles/theme.css, site/src/lib/palette.ts).
  var BG = '#0b1e22', BG2 = '#122b30', INK = '#f2f7f6', INK2 = '#a9bebb', INK3 = '#87a09d';
  var SAND = '#e7c27d', LINE = '#28403f';
  var RING = ['#faf6af', '#eca004', '#e05533'];        // 1, 5, 10 km
  var RAMP = ['#000000', '#6e2e87', '#c83852', '#ea7a09', '#ecc13d', '#faf6af'];
  var FONT = 'Helvetica, Arial, sans-serif';

  // ---------------------------------------------------------------------------------------- text
  var L = function (en, es) { return ES ? es : en; };
  var TITLE = RH ? L('VIIRS-like monthly, reharmonized', 'VIIRS-like mensual, rearmonizado')
                 : L('VIIRS-like monthly, original', 'VIIRS-like mensual, original');
  var MONTHS = ES
    ? ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    : ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var MON = ES
    ? ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    : ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var monthName = function (year, m) { return ES ? MONTHS[m - 1] + ' de ' + year : MONTHS[m - 1] + ' ' + year; };
  // The reharmonization's two constants, as the text quotes them.
  var num = function (v, digits) { var s = v.toFixed(digits); return ES ? s.replace('.', ',') : s; };
  var C0 = RH ? num(api.rh.c0, 3) : '';
  var F = RH ? num(api.rh.floor, 2) : '';
  var SRC = L('the monthly VIIRS-like light of Cheng et al. (2026): 15″ pixels (about 464 m), radiance in nW/cm²/sr, one image per month from April 1992 to December 2024',
              'la luz mensual VIIRS-like de Cheng et al. (2026): píxeles de 15″ (unos 464 m), radiancia en nW/cm²/sr, una imagen por mes de abril de 1992 a diciembre de 2024');
  var ERA_NAMES = L('era 1, April 1992 – March 2012 (reconstructed from DMSP), and era 2, April 2012 – December 2024 (VIIRS)',
                    'la era 1, abril de 1992 – marzo de 2012 (reconstruida a partir de DMSP), y la era 2, abril de 2012 – diciembre de 2024 (VIIRS)');
  var SEAM = '2012-03 → 2012-04';
  var T = {
    kicker: L('NTL4Bolivia 2.1 · Earth Engine app', 'NTL4Bolivia 2.1 · app de Earth Engine'),
    lead: RH
      ? L('The pixel images of the reharmonized monthly dataset: ' + SRC + ', with era 1 rescaled unit by unit and an offset subtracted from January 2017.',
          'Las imágenes de píxeles del conjunto mensual rearmonizado: ' + SRC + ', con la era 1 reescalada unidad por unidad y un desplazamiento restado desde enero de 2017.')
      : L('The pixel images of the original monthly dataset: ' + SRC + ', as the source gives them.',
          'Las imágenes de píxeles del conjunto mensual original: ' + SRC + ', tal como las da la fuente.'),
    click: L('Click anywhere in Bolivia. The chart shows, for the 12 months of the chosen year, the statistic of the pixels in three rings around the point: 1 km, 5 km and 10 km. Earth Engine computes it now, from the dataset’s images. The map shows the chosen month.',
             'Haga clic en cualquier lugar de Bolivia. El gráfico muestra, para los 12 meses del año elegido, el estadístico de los píxeles en tres anillos alrededor del punto: 1 km, 5 km y 10 km. Earth Engine lo calcula ahora, a partir de las imágenes del conjunto. El mapa muestra el mes elegido.'),
    statLabel: L('Statistic', 'Estadístico'),
    yearLabel: L('Year', 'Año'),
    mapLabel: L('Map', 'Mapa'),
    stat: {
      mean: L('Plain mean (area)', 'Media simple (área)'),
      pw: L('PW mean (people)', 'Media ponderada (población)')
    },
    statNote: {
      mean: RH
        ? L('Plain mean of the mean-link image: the average light of the land pixels whose centre lies in the ring (permanent water of the month’s year and salt flats left out; a dark pixel counts as 0). It is the dataset’s ntl_mean_rh, for a ring instead of a municipality.',
            'Media simple de la imagen del enlace de la media: la luz promedio de los píxeles de tierra cuyo centro cae en el anillo (sin el agua permanente del año del mes ni salares; un píxel oscuro cuenta 0). Es el ntl_mean_rh del conjunto, para un anillo en vez de un municipio.')
        : L('Plain mean: the average light of the land pixels whose centre lies in the ring (permanent water of the month’s year and salt flats left out; a dark pixel counts as 0). It is the dataset’s ntl_mean, for a ring instead of a municipality.',
            'Media simple: la luz promedio de los píxeles de tierra cuyo centro cae en el anillo (sin el agua permanente del año del mes ni salares; un píxel oscuro cuenta 0). Es el ntl_mean del conjunto, para un anillo en vez de un municipio.'),
      pw: RH
        ? L('PW mean of the PW-link image: the light of every pixel in the ring weighted by its people (WorldPop 2024), the light the average resident sees. It is the dataset’s ntl_pw_rh, for a ring instead of a municipality.',
            'Media ponderada de la imagen del enlace PW: la luz de cada píxel del anillo ponderada por su población (WorldPop 2024), la luz que ve el residente promedio. Es el ntl_pw_rh del conjunto, para un anillo en vez de un municipio.')
        : L('PW mean: the light of every pixel in the ring weighted by its people (WorldPop 2024), the light the average resident sees. It is the dataset’s ntl_pw, for a ring instead of a municipality.',
            'Media ponderada: la luz de cada píxel del anillo ponderada por su población (WorldPop 2024), la luz que ve el residente promedio. Es el ntl_pw del conjunto, para un anillo en vez de un municipio.')
    },
    months: L('What a month adds is what a year averages away: the seasons, and changes that last a few weeks. Compare a month with the same month of another year. In the VIIRS era, where VIIRS saw a pixel through no cloud-free night of the month, the source reads 0 there: mostly December–March, the rainy season. The source screens no fires, which add light in the dry season, mostly August–October. The months do not average to the annual dataset exactly (the source recalibrated its annual composites): do not mix the two in one series.',
              'Lo que añade un mes es lo que un año promedia: las estaciones y los cambios que duran unas semanas. Compare un mes con el mismo mes de otro año. En la era VIIRS, donde VIIRS no vio un píxel en ninguna noche sin nubes del mes, la fuente lee 0 ahí: sobre todo de diciembre a marzo, la temporada de lluvias. La fuente no filtra incendios, que añaden luz en la época seca, sobre todo de agosto a octubre. El promedio de los meses no es exactamente el conjunto anual (la fuente recalibró sus compuestos anuales): no mezcle los dos en una serie.'),
    eras: RH
      ? L('Two satellite eras: ' + ERA_NAMES + '. Here every era-1 month is rescaled, unit by unit, by a link re-fit on the yearly means of the months (the mean link for the plain mean, the PW link for the PW mean), so the line runs through the seam (' + SEAM + ') on one scale. The links remove most of the darkest units’ seam, but leave a downward seam in the middle fifths of brightness: there the months after the seam sit lower, against those before, than ordinary growth would put them. In January 2017 the source changed its VIIRS input and dim places step up; from then an offset c0 = ' + C0 + ' nW/cm²/sr is subtracted from every pixel, which reduces the step but does not remove it in dim units. From April 2012 a value below F = ' + F + ' nW/cm²/sr reads 0. The links are uncertain, most in dim places (the dataset gives every era-1 value a 95 % interval). A ring that crosses municipal limits mixes their links.',
          'Dos eras satelitales: ' + ERA_NAMES + '. Aquí cada mes de la era 1 se reescala, unidad por unidad, con un enlace reestimado sobre las medias anuales de los meses (el enlace de la media para la media simple, el enlace PW para la media ponderada), así que la línea cruza la costura (' + SEAM + ') en una sola escala. Los enlaces quitan la mayor parte de la costura de las unidades más oscuras, pero dejan una costura hacia abajo en los quintos medios de brillo: ahí los meses posteriores a la costura quedan más bajos, frente a los anteriores, de lo que los pondría el crecimiento ordinario. En enero de 2017 la fuente cambió su insumo VIIRS y los lugares tenues suben un escalón; desde entonces se resta a cada píxel un desplazamiento c0 = ' + C0 + ' nW/cm²/sr, que reduce el escalón pero no lo elimina en las unidades tenues. Desde abril de 2012 un valor por debajo de F = ' + F + ' nW/cm²/sr se lee como 0. Los enlaces son inciertos, sobre todo en lugares tenues (el conjunto da a cada valor de la era 1 un intervalo del 95 %). Un anillo que cruza límites municipales mezcla sus enlaces.')
      : L('Two satellite eras: ' + ERA_NAMES + '. The seam falls between March and April 2012 (' + SEAM + '), and in 2012 the lines break there: read change within an era, because a jump across the seam mixes growth with a change of satellite. The first VIIRS months, April–December 2012, sit low in the source itself. In January 2017 the source changed its VIIRS input: dim places step up then, so a change across December 2016 → January 2017 is not all growth.',
          'Dos eras satelitales: ' + ERA_NAMES + '. La costura cae entre marzo y abril de 2012 (' + SEAM + '), y en 2012 las líneas se cortan ahí: lea el cambio dentro de una era, porque un salto a través de la costura mezcla crecimiento con un cambio de satélite. Los primeros meses de VIIRS, abril–diciembre de 2012, quedan bajos en la propia fuente. En enero de 2017 la fuente cambió su insumo VIIRS: los lugares tenues suben entonces un escalón, así que un cambio de diciembre de 2016 a enero de 2017 no es todo crecimiento.'),
    // A note under the chart for the years that need one.
    yearNote: {
      1992: L('The series starts in April 1992.', 'La serie empieza en abril de 1992.'),
      2012: RH
        ? L('January–March 2012 are era 1, rescaled by the links; April–December are era 2 (VIIRS), the first VIIRS months, which sit low in the source itself.',
            'Enero–marzo de 2012 son la era 1, reescalada con los enlaces; abril–diciembre son la era 2 (VIIRS), los primeros meses de VIIRS, que quedan bajos en la propia fuente.')
        : L('January–March 2012 are era 1 (reconstructed from DMSP); April–December are era 2 (VIIRS), the first VIIRS months, which sit low in the source itself. The lines break at the seam.',
            'Enero–marzo de 2012 son la era 1 (reconstruida a partir de DMSP); abril–diciembre son la era 2 (VIIRS), los primeros meses de VIIRS, que quedan bajos en la propia fuente. Las líneas se cortan en la costura.'),
      2017: RH
        ? L('From January 2017 the offset c0 is subtracted from every pixel: it reduces the source’s step in dim places but does not remove it.',
            'Desde enero de 2017 se resta a cada píxel el desplazamiento c0: reduce el escalón de la fuente en los lugares tenues, pero no lo elimina.')
        : L('In January 2017 the source changed its VIIRS input: dim places step up against December 2016.',
            'En enero de 2017 la fuente cambió su insumo VIIRS: los lugares tenues suben un escalón frente a diciembre de 2016.')
    },
    imageName: RH ? {mean: L('mean-link image', 'imagen del enlace de la media'), pw: L('PW-link image', 'imagen del enlace PW')} : null,
    legend: L('Night light', 'Luz nocturna'),
    bounds: L('Municipal limits (343 units)', 'Límites municipales (343 unidades)'),
    point: L('Point', 'Punto'),
    ring: function (km) { return km + ' km'; },
    computing: L('Computing the months in Earth Engine…', 'Calculando los meses en Earth Engine…'),
    failed: L('Earth Engine could not compute this point. Click again, or try another place.',
              'Earth Engine no pudo calcular este punto. Haga clic de nuevo o pruebe otro lugar.'),
    outside: L('This point is in none of Bolivia’s 343 units: it is outside Bolivia, or on a lake or salt flat that the municipal limits leave out. Click elsewhere.',
               'Este punto no está en ninguna de las 343 unidades de Bolivia: está fuera de Bolivia, o en un lago o salar que los límites municipales dejan fuera. Haga clic en otro lugar.'),
    inUnit: L('In', 'En'),
    profile: L('its profile on the site', 'su ficha en el sitio'),
    csv: L('Download these months (CSV)', 'Descargar estos meses (CSV)'),
    chartTitle: {mean: L('Plain mean in each ring', 'Media simple en cada anillo'),
                 pw: L('PW mean in each ring', 'Media ponderada en cada anillo')},
    month: L('Month', 'Mes'),
    howTo: L('Zoom with the + and − buttons or the mouse wheel, drag to pan, and use the search box to find a place. Only the part of a ring inside Bolivia counts.',
             'Acerque con los botones + y − o la rueda del ratón, arrastre para moverse y use el buscador para encontrar un lugar. Solo cuenta la parte de un anillo dentro de Bolivia.'),
    sources: L('Sources', 'Fuentes'),
    cite: 'Cheng, H., et al. (2026). A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset (1992–2024). Earth System Science Data 18, 3449–3479. doi:10.5194/essd-18-3449-2026.'
      + L(' People: WorldPop R2025A, 2024. Limits: SDSN Bolivia (2025). Water: JRC Global Surface Water. Salt flats: a physical rule on MODIS and SRTM.',
          ' Población: WorldPop R2025A, 2024. Límites: SDSN Bolivia (2025). Agua: JRC Global Surface Water. Salares: una regla física con MODIS y SRTM.'),
    dataset: L('The dataset: NTL4Bolivia 2.1, ' + api.id + ' (CC BY 4.0)', 'El conjunto: NTL4Bolivia 2.1, ' + api.id + ' (CC BY 4.0)'),
    monthly: L('The monthly datasets on the site', 'Los conjuntos mensuales en el sitio'),
    credit: L('App: Carlos Mendez (Nagoya University), after Jeff Howarth’s (Middlebury College) “lights change time neighborhood” app.',
              'App: Carlos Mendez (Universidad de Nagoya), a partir de la app “lights change time neighborhood” de Jeff Howarth (Middlebury College).')
  };

  // ---------------------------------------------------------------------------------------- state
  // The map opens on the latest month, the chart on its year.
  var LAST = api.years[api.years.length - 1];
  var state = {stat: 'mean', year: LAST, month: 12, lon: START.lon, lat: START.lat, request: 0};
  var COLS = ['ring_1km', 'ring_5km', 'ring_10km'];
  var family = function () { return state.stat; };   // the link image of the statistic (original: one image)

  // ---------------------------------------------------------------------------------------- map
  var map = ui.Map();
  map.setOptions('HYBRID');
  map.setControlVisibility({layerList: true, zoomControl: true, mapTypeControl: true, scaleControl: true,
                            fullscreenControl: false, drawingToolsControl: false});
  map.style().set('cursor', 'crosshair');
  map.setCenter(START.lon, START.lat, START.zoom);

  // A square-root stretch, so that dim towns show next to bright cities.
  var vis = {min: 0, max: Math.sqrt(api.max), palette: RAMP};
  function lightLayer() {
    var name = T.legend + ' · ' + monthName(state.year, state.month) + (T.imageName ? ' · ' + T.imageName[family()] : '');
    return ui.Map.Layer(api.mapImage(family(), state.year, state.month).sqrt(), vis, name, true, 0.6);
  }
  var bounds = ee.Image().byte().paint({featureCollection: api.units, color: 1, width: 1});
  map.layers().set(0, lightLayer());
  map.layers().set(1, ui.Map.Layer(bounds, {palette: ['#ffffff']}, T.bounds, true, 0.35));

  function showPoint(point) {
    var r = api.rings(point);
    var outline = function (g, color, name) {
      return ui.Map.Layer(ee.Image().byte().paint({featureCollection: ee.FeatureCollection([ee.Feature(g)]), color: 1, width: 2}),
                          {palette: [color]}, name);
    };
    map.layers().set(2, outline(r[2], RING[2], T.ring(10)));
    map.layers().set(3, outline(r[1], RING[1], T.ring(5)));
    map.layers().set(4, outline(r[0], RING[0], T.ring(1)));
    map.layers().set(5, ui.Map.Layer(point, {color: 'ffffff'}, T.point));
  }

  // Legend: the colour ramp with its square-root ticks (max, a quarter of max, 0).
  var legend = ui.Panel({style: {position: 'bottom-left', padding: '8px 10px', backgroundColor: BG}});
  legend.add(ui.Label(T.legend + ' (' + api.unit + ')', {color: INK, fontWeight: 'bold', fontSize: '12px',
    fontFamily: FONT, backgroundColor: BG, margin: '0 0 6px 0'}));
  var ramp = ee.Image.pixelLonLat().select('latitude').multiply(vis.max / 100).visualize(vis);
  var legendRow = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '0'}});
  legendRow.add(ui.Thumbnail({image: ramp, params: {bbox: '0,0,10,100', dimensions: '12x120'},
    style: {padding: '0', margin: '0 6px 0 0', backgroundColor: BG}}));
  var ticks = ui.Panel({style: {backgroundColor: BG, margin: '0'}});
  var tick = function (v, m) { return ui.Label(String(v), {color: INK2, fontSize: '11px', fontFamily: FONT, backgroundColor: BG, margin: m}); };
  ticks.add(tick(api.max, '0 0 37px 0'));
  ticks.add(tick(Math.round(api.max / 4 * 10) / 10, '0 0 37px 0'));
  ticks.add(tick(0, '0'));
  legendRow.add(ticks);
  legend.add(legendRow);
  map.add(legend);

  // ---------------------------------------------------------------------------------------- side panel
  var side = ui.Panel({style: {width: '32%', padding: '6px 4px', backgroundColor: BG}});
  var text = function (s, o) {
    o = o || {};
    return ui.Label(s, {color: o.color || INK, fontSize: (o.size || 13) + 'px', fontWeight: o.bold ? 'bold' : 'normal',
      fontFamily: FONT, whiteSpace: 'normal', backgroundColor: o.bg || BG, padding: o.padding || '0',
      margin: o.margin || '4px 10px', border: o.border || '0'});
  };
  var link = function (s, url, o) {
    var l = text(s, o);
    l.setUrl(url);
    l.style().set('color', SAND);
    return l;
  };

  side.add(text(T.kicker, {color: INK3, size: 11, margin: '8px 10px 0 10px'}));
  side.add(text(TITLE, {color: SAND, size: 24, bold: true, margin: '2px 10px 4px 10px'}));
  side.add(text(T.lead, {color: INK2, size: 12}));
  side.add(text(T.click, {size: 13, bg: BG2, padding: '8px 10px', margin: '8px 10px', border: '1px solid ' + LINE}));

  var selStyle = {margin: '0 10px 0 0', stretch: 'horizontal'};
  var statSelect = ui.Select({
    items: [{label: T.stat.mean, value: 'mean'}, {label: T.stat.pw, value: 'pw'}],
    value: state.stat, style: selStyle,
    onChange: function (v) { state.stat = v; statNote.setValue(T.statNote[v]); if (RH) { refreshMap(); } refreshChart(); }
  });
  var yearSelect = ui.Select({
    items: api.years.slice().reverse().map(function (y) { return {label: String(y), value: String(y)}; }),
    value: String(state.year), style: selStyle,
    onChange: function (v) {
      if (!v || Number(v) === state.year) { return; }
      state.year = Number(v);
      // 1992 has April-December only: the month menu follows the year.
      var ms = api.months(state.year);
      if (ms.indexOf(state.month) < 0) { state.month = ms[0]; }
      monthSelect.items().reset(monthItems(state.year));
      // the reset blanks the menu but keeps its old value, so setting the same month again would be ignored
      monthSelect.setValue(null, false);
      monthSelect.setValue(String(state.month), false);
      refreshMap();
      refreshChart();
    }
  });
  function monthItems(year) {
    return api.months(year).map(function (m) { return {label: MONTHS[m - 1], value: String(m)}; });
  }
  var monthSelect = ui.Select({
    items: monthItems(state.year), value: String(state.month), style: selStyle,
    onChange: function (v) {
      if (!v || Number(v) === state.month) { return; }
      state.month = Number(v);
      refreshMap();
    }
  });
  var controlRow = function (label, widget) {
    var p = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '2px 10px'}});
    p.add(text(label, {color: INK3, size: 12, margin: '8px 8px 0 0'}));
    p.add(widget);
    return p;
  };
  side.add(controlRow(T.statLabel, statSelect));
  side.add(controlRow(T.yearLabel, yearSelect));
  side.add(controlRow(T.mapLabel, monthSelect));

  var place = text('', {size: 12, color: INK2, margin: '8px 10px 0 10px'});
  var placeLink = link('', SITE, {size: 12, margin: '0 10px 2px 10px'});
  placeLink.style().set('shown', false);
  side.add(place);
  side.add(placeLink);

  var keyRow = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '6px 10px 0 10px'}});
  [1, 5, 10].forEach(function (km, i) {
    keyRow.add(ui.Label('', {backgroundColor: RING[i], padding: '5px 9px', margin: '3px 5px 0 0'}));
    keyRow.add(ui.Label(T.ring(km), {color: INK2, fontSize: '12px', fontFamily: FONT, backgroundColor: BG, margin: '0 12px 0 0'}));
  });
  side.add(keyRow);

  var chartPanel = ui.Panel({style: {backgroundColor: BG, margin: '0 4px'}});
  side.add(chartPanel);
  var yearNote = text('', {size: 12, color: INK2, margin: '0 10px 4px 10px'});
  yearNote.style().set('shown', false);
  side.add(yearNote);
  var csvLink = link(T.csv, SITE, {size: 12, margin: '0 10px 6px 10px'});
  csvLink.style().set('shown', false);
  side.add(csvLink);

  var statNote = text(T.statNote[state.stat], {size: 12, color: INK2});
  side.add(statNote);
  side.add(text(T.months, {size: 12, color: INK2}));
  side.add(text(T.eras, {size: 12, color: INK2}));
  side.add(text(T.howTo, {size: 12, color: INK3}));
  side.add(text(T.sources, {size: 12, color: INK, bold: true, margin: '10px 10px 2px 10px'}));
  side.add(text(T.cite, {size: 11, color: INK3}));
  side.add(link(T.dataset, SITE + 'data/' + api.id + '/', {size: 11}));
  side.add(link(T.monthly, SITE + 'monthly/', {size: 11}));
  side.add(text(T.credit, {size: 11, color: INK3, margin: '4px 10px 12px 10px'}));

  ui.root.clear();
  ui.root.add(ui.SplitPanel({firstPanel: side, secondPanel: map}));

  // ---------------------------------------------------------------------------------------- behaviour
  function refreshMap() {
    map.layers().set(0, lightLayer());
  }

  function message(s) {
    chartPanel.clear();
    chartPanel.add(text(s, {size: 12, color: INK3, margin: '24px 10px'}));
  }

  // The chart's rows: one per month, and in the original dataset an empty row before April 2012, so the lines
  // break at the seam.
  function dataTable(features) {
    var rows = [];
    var cell = function (v) { return {v: (v === null || v === undefined) ? null : v}; };
    features.sort(function (a, b) { return a.properties.month - b.properties.month; }).forEach(function (f) {
      var p = f.properties;
      if (!RH && p.period === api.seam) { rows.push({c: [{v: p.month - 0.5}, {v: null}, {v: null}, {v: null}]}); }
      rows.push({c: [{v: p.month, f: monthName(p.year, p.month)}, cell(p[COLS[0]]), cell(p[COLS[1]]), cell(p[COLS[2]])]});
    });
    return {
      cols: [{id: 'month', label: T.month, type: 'number'},
             {id: 'k1', label: T.ring(1), type: 'number'},
             {id: 'k5', label: T.ring(5), type: 'number'},
             {id: 'k10', label: T.ring(10), type: 'number'}],
      rows: rows
    };
  }

  function chartOptions() {
    return {
      title: T.chartTitle[state.stat] + ', ' + state.year + ' (' + api.unit + ')',
      titleTextStyle: {color: SAND, fontSize: 13, bold: true},
      backgroundColor: {fill: BG},
      chartArea: {left: 46, right: 12, top: 36, bottom: 30, backgroundColor: {fill: BG}},
      colors: RING, lineWidth: 2, pointSize: 3, interpolateNulls: false,
      legend: {position: 'none'},
      hAxis: {viewWindow: {min: 0.5, max: 12.5}, ticks: MON.map(function (s, i) { return {v: i + 1, f: s}; }),
              gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 10}},
      vAxis: {viewWindow: {min: 0}, gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 11}},
      height: 250
    };
  }

  function refreshChart() {
    var my = ++state.request;
    var year = state.year, stat = state.stat;
    var point = ee.Geometry.Point([state.lon, state.lat]);
    message(T.computing);
    csvLink.style().set('shown', false);
    var note = T.yearNote[year];
    yearNote.setValue(note || '');
    yearNote.style().set('shown', !!note);
    api.unitAt(point).evaluate(function (unit, err) {
      if (my !== state.request) { return; }
      if (err) { message(T.failed); return; }
      if (!unit) {
        place.setValue(T.outside);
        placeLink.style().set('shown', false);
        chartPanel.clear();
        return;
      }
      var u = unit.properties;
      place.setValue(T.inUnit + ' ' + u.name + ' (' + u.dept + ') · ' + T.point + ' ' + state.lat.toFixed(3) + ', ' + state.lon.toFixed(3));
      placeLink.setValue('→ ' + T.profile);
      placeLink.setUrl(SITE + 'municipality/' + u.ine_mun_id + '/');
      placeLink.style().set('shown', true);
      var t = api.table(stat, year, api.rings(point), COLS);
      t.evaluate(function (fc, err2) {
        if (my !== state.request) { return; }
        if (err2 || !fc || !fc.features) { message(T.failed); return; }
        chartPanel.clear();
        chartPanel.add(ui.Chart(dataTable(fc.features), 'LineChart', chartOptions()));
        var name = 'ntl4bolivia_' + api.id + '_' + stat + '_' + year + '_rings';
        t.getDownloadURL('CSV', ['period'].concat(COLS), name, function (url) {
          if (my !== state.request || !url) { return; }
          csvLink.setUrl(url);
          csvLink.style().set('shown', true);
        });
      });
    });
  }

  function choose(lon, lat) {
    state.lon = lon;
    state.lat = lat;
    showPoint(ee.Geometry.Point([lon, lat]));
    refreshChart();
  }

  map.onClick(function (coords) { choose(coords.lon, coords.lat); });
  choose(START.lon, START.lat);
}

// ------------------------------------------------------------------------------------------------
// The reharmonization's constants (the reharmonized app only; the original app has none). gee-apps/build.mjs
// writes them into the reharmonized app from pipelines/reharmonize/results/viirs_like_monthly.json (c0, F) and
// datasets/viirs-like-monthly-reharmonized/data/links.csv (the links), in the order of the unit labels.
// ------------------------------------------------------------------------------------------------
function reharmonization() {
  return {
    c0: 0.10598484826076676,  // nW/cm²/sr: from 2017-01, subtracted from every pixel (max(V - c0, 0))
    floor: 0.17,              // F, nW/cm²/sr: from 2012-04, a value below it reads 0
    // Each unit's links, one row per unit label (label k = row k): [geo_id, link_ln_mean, link_ln_pw];
    // an era-1 pixel is multiplied by exp(link) of its unit (the mean link for the plain mean, the PW link
    // for the PW mean).
    links: [
      ['BO-01-01-01', -0.467945803775939, 0.973788943205385],
      ['BO-01-01-02', 0.137552441277632, 1.54831336406816],
      ['BO-01-02-01', -0.280731262694947, 0.321653149453312],
      ['BO-01-03-01', -0.296342064365455, 0.885322000138758],
      ['BO-01-03-02', -0.224151525306833, 0.336609188135275],
      ['BO-01-04-01', -0.00147270758418003, 1.32545130312403],
      ['BO-01-04-02', -0.225797584616523, 0.354331804382784],
      ['BO-01-04-03', -0.221688173169598, 0.335624371459259],
      ['BO-01-05-01', -0.252129079656778, 0.350311856302753],
      ['BO-01-05-02', -0.190322705730882, 1.55370587803263],
      ['BO-01-05-03', 0.143667527876306, 1.45432193823089],
      ['BO-01-05-04', -0.147330170863218, 1.34019800509515],
      ['BO-01-06-01', -0.541449586578373, 3.32376467691782],
      ['BO-01-06-02', -0.131943607798239, 0.178017774828928],
      ['BO-01-06-03', -0.211212363616822, 0.344730773256326],
      ['BO-01-07-01', -0.579696886325437, 0.397471972042101],
      ['BO-01-07-02', 0.053753860838951, 1.19671419858789],
      ['BO-01-07-03', 0.251971807361231, 3.95245175738002],
      ['BO-01-08-01', -0.247474201504059, 0.468468952704248],
      ['BO-01-08-02', 1.02932904079534, 4.46574729454816],
      ['BO-01-08-03', -0.250980380118721, 0.337792163500966],
      ['BO-01-08-04', -0.361967799248036, 0.406281850856998],
      ['BO-01-08-05', -0.400424257284268, 0.422315651805779],
      ['BO-01-09-01', -0.0105967636640065, 0.45843244000199],
      ['BO-01-09-02', -0.0395912135097329, 0.447326977202084],
      ['BO-01-10-01', -0.0671456422230441, 0.440316598227674],
      ['BO-01-10-02', 0.158045565839934, 1.26958555074087],
      ['BO-01-10-03', 0.779570157788928, 3.97497606242303],
      ['BO-01-10-04', -0.247166370839023, 0.441420031830581],
      ['BO-02-01-01', -0.146359003172977, 0.285092665373443],
      ['BO-02-01-02', 0.0489811002176256, 0.394824448809214],
      ['BO-02-02-01', 0.379062252555034, 1.28468968626459],
      ['BO-02-02-02', -0.102999570734158, 0.947809713596471],
      ['BO-02-03-01', -0.397639252909289, 0.38236926476571],
      ['BO-02-03-02', 0.266088338591782, 1.32577103601318],
      ['BO-02-03-03', 0.642198012731838, 1.3826250336282],
      ['BO-02-04-01', -0.241717466356205, 1.13025564049805],
      ['BO-02-05-01', -0.155284150172681, 0.117892722520445],
      ['BO-02-05-02', 0.302454008644437, 1.14597039502546],
      ['BO-02-05-03', -0.076810239215421, 1.02947909651283],
      ['BO-02-06-01', -0.107199652240248, 0.161297251354835],
      ['BO-02-06-02', -0.158434500495484, 0.283821897998279],
      ['BO-02-06-03', 0.659636646368102, 1.47752695988121],
      ['BO-02-07-01', -0.168589270572347, 0.29906468413604],
      ['BO-02-07-02', -0.166292946957327, 0.289188820957576],
      ['BO-02-07-03', 0.106551025426434, 0.432083398151371],
      ['BO-02-07-04', 0.479767751657506, 1.28446503205297],
      ['BO-02-07-05', -0.181366972396045, 0.271722355953471],
      ['BO-02-07-06', 0.00850986483763921, 0.422841113395036],
      ['BO-02-08-01', -0.0774815134618641, 0.102555737480639],
      ['BO-02-09-01', -0.139750780849722, 0.293358304547235],
      ['BO-02-09-02', -0.0892101234094397, 0.115111373360335],
      ['BO-02-09-03', -0.00341399128117618, 0.404455012780909],
      ['BO-02-10-01', -0.410932871723402, 0.350587065983842],
      ['BO-02-10-02', -0.130197501598355, 0.290975583436151],
      ['BO-02-10-03', 1.37154647299326e-05, 1.13434917947791],
      ['BO-02-10-04', -0.119705956766983, 0.318040425314147],
      ['BO-02-11-01', -0.114282137651933, 0.0865663555706716],
      ['BO-02-11-02', -0.151803662420202, -0.0319996349858953],
      ['BO-02-11-03', -0.0619018163879175, 0.231091896932325],
      ['BO-02-12-01', 0.561312898214839, 3.8988753673395],
      ['BO-02-12-02', -0.0885513482249762, 0.420038763939702],
      ['BO-02-12-03', 1.04579577911423, 4.70331038011942],
      ['BO-02-12-04', 0.610871472029824, 2.63437219415082],
      ['BO-02-13-01', -0.0629700750070904, 0.104251950953675],
      ['BO-02-13-02', -0.105261695315784, 0.143120589557887],
      ['BO-02-13-03', -0.028320605136335, 0.406264486798403],
      ['BO-02-13-04', -0.142879949272066, 0.375255782872907],
      ['BO-02-13-05', 0.203926923752937, 0.417292325264431],
      ['BO-02-14-01', -0.0908917854246303, 0.0907251185206549],
      ['BO-02-14-02', -0.0789539523705953, 0.13548964857029],
      ['BO-02-14-03', -0.0905202847502418, 0.102643502679923],
      ['BO-02-14-04', -0.149815630727113, 0.0546271503497001],
      ['BO-02-14-05', -0.105278373276596, 0.119539719152804],
      ['BO-02-15-01', 0.267909595422123, 1.18951831577328],
      ['BO-02-16-01', -0.189952872201636, 0.268027543844518],
      ['BO-02-16-02', -0.139602471949931, 0.302835694008709],
      ['BO-03-01-01', -1.08591509803297, 3.33114426485948],
      ['BO-03-01-02', -0.549949709613669, 0.0228319424245817],
      ['BO-03-02-01', -0.700692694119438, 0.194661118996408],
      ['BO-03-02-02', -0.68108884997605, 0.23644685137528],
      ['BO-03-02-03', -0.660574890162667, 0.222312010335566],
      ['BO-03-02-04', -0.700740625330998, 0.230313354741999],
      ['BO-03-03-01', -1.70289172121148, 0.256463781304796],
      ['BO-03-03-02', 0.0550231900751337, 3.83480174243051],
      ['BO-03-03-03', -0.720403572777923, 0.220200198872496],
      ['BO-03-04-01', 0.0550231900751337, 3.83480174243051],
      ['BO-03-04-02', -0.695366622747725, 0.236624905438518],
      ['BO-03-04-03', -0.687166757576581, 0.235111332857009],
      ['BO-03-05-01', -0.885747110581901, 3.83480174243051],
      ['BO-03-05-02', -0.356496031319845, 1.34077107014576],
      ['BO-03-06-01', -0.651203824651259, 0.254191253312171],
      ['BO-03-07-01', -0.553344644094672, 0.0208896358458108],
      ['BO-03-07-02', -0.563414540989131, -0.011782651529388],
      ['BO-03-08-01', 0.0550231900751337, 3.83480174243051],
      ['BO-03-08-02', -0.615046304148571, 0.117308602254353],
      ['BO-03-09-01', 0.0550231900751337, 3.83480174243051],
      ['BO-04-02-01', -1.21321745101174, 0.563961990421276],
      ['BO-04-02-02', -0.308234078054498, 0.544459870847483],
      ['BO-04-03-01', 0.0403958036540626, 0.555227747213186],
      ['BO-04-03-02', -0.115044464644096, 0.538631927029687],
      ['BO-04-03-03', -0.208722606825971, 0.548238468560447],
      ['BO-04-03-04', 0.102573244826847, 0.580659452208625],
      ['BO-04-03-05', -0.0193565988496862, 0.350755388349228],
      ['BO-04-03-06', -0.0975009254871447, 0.478432249723516],
      ['BO-04-03-07', 1.32455286184328, 5.15022044953053],
      ['BO-04-04-01', 0.575324848340576, 2.377202249996],
      ['BO-04-04-02', -1.00132525266186, 2.92355105052391],
      ['BO-04-05-01', -0.127814478277085, 0.458396527961899],
      ['BO-04-05-02', 0.269721985873434, 1.48350034746973],
      ['BO-04-05-04', 0.922826325408154, 2.27137270908578],
      ['BO-04-05-05', -0.251172489695185, 0.54016252946954],
      ['BO-04-05-06', -0.00386438898753354, 0.589977585779822],
      ['BO-04-06-01', -0.999945221919316, 0.999985617671414],
      ['BO-04-06-02', -0.421258269699406, 0.187789053548476],
      ['BO-04-07-01', -0.559088570056047, 0.553032925852394],
      ['BO-04-07-02', -0.266651509717709, 1.68108672379608],
      ['BO-04-08-01', 0.607916113373904, 4.06451585526787],
      ['BO-04-08-02', 0.262312581825967, 1.55007745578401],
      ['BO-04-09-01', 0.607916113373904, 4.06451585526787],
      ['BO-04-09-02', 0.285211932390344, 4.06451585526787],
      ['BO-04-09-03', 0.661271068981638, 3.41885463637222],
      ['BO-04-10-01', -0.0584368547948946, 0.274868693860742],
      ['BO-04-10-02', 0.00179088336897876, 1.22505097737184],
      ['BO-04-10-03', 1.25502499319743, 4.06451585526787],
      ['BO-04-10-05', 0.0179974448340037, 0.585159586318329],
      ['BO-04-10-06', 1.50452444897092, 2.09663948589978],
      ['BO-04-10-07', -0.302584774765962, 0.548684437754993],
      ['BO-04-10-08', 0.0167055065121759, 0.339839876163794],
      ['BO-04-11-01', -0.0458149308175158, 1.56871235958827],
      ['BO-04-11-02', -0.126114151861019, 0.461228428342794],
      ['BO-04-11-03', 1.04866574756433, 4.06451585526787],
      ['BO-04-11-04', -0.0994770791019611, 1.27925451465474],
      ['BO-04-11-05', 0.000359721415556499, 0.603339864387438],
      ['BO-04-11-06', 0.607916113373904, 4.06451585526787],
      ['BO-04-12-01', 1.02716936196773, 2.43095986916313],
      ['BO-04-12-02', -1.06903138271798, 0.507526281042809],
      ['BO-04-12-03', -0.914312015887091, 0.533782489463289],
      ['BO-04-12-04', 0.607916113373904, 4.06451585526787],
      ['BO-04-12-05', -0.0902594541535116, 1.38042134227568],
      ['BO-04-12-06', 0.700904665291287, 4.06451585526787],
      ['BO-04-12-07', -0.049330240351827, 0.914117931454194],
      ['BO-04-12-08', -0.842803262658883, 0.596956695426876],
      ['BO-04-13-01', 1.53192523599811, 4.06451585526787],
      ['BO-04-13-02', 0.607916113373904, 4.06451585526787],
      ['BO-04-13-03', 1.14491465208702, 4.06451585526787],
      ['BO-04-13-04', 0.607916113373904, 4.06451585526787],
      ['BO-04-13-05', 0.607916113373904, 4.06451585526787],
      ['BO-04-14-01', -0.107416746964877, 0.572504819572703],
      ['BO-04-14-03', -0.129717411873436, 0.431046893420887],
      ['BO-04-14-04', -0.358698786948674, 0.527580942747432],
      ['BO-04-14-05', 1.08335933908013, 1.63455693463381],
      ['BO-04-15-01', -0.0220316934752148, 0.358395817565282],
      ['BO-04-15-03', -0.0428444736672585, 0.558760411297008],
      ['BO-04-15-04', 0.652769045991967, 1.72360150350548],
      ['BO-04-16-01', 0.607916113373904, 4.06451585526787],
      ['BO-04-16-02', 0.607916113373904, 4.06451585526787],
      ['BO-04-16-03', -0.137136178082261, 1.28030976457793],
      ['BO-04-17-01', -0.0364713283782063, 0.224719225249425],
      ['BO-04-17-02', -0.00101882170645902, 0.283168996389728],
      ['BO-04-17-03', -0.117646619897204, 0.433768685381275],
      ['BO-04-17-04', -0.0357041312483027, 0.266639310698231],
      ['BO-04-17-05', -0.0100547810834553, 0.559244432997354],
      ['BO-04-18-01', -0.975737790506289, 0.482636868829016],
      ['BO-04-18-02', -0.503577943238578, 0.507479192701009],
      ['BO-04-19-01', -0.151438807452299, 0.435834113522439],
      ['BO-04-19-02', 0.010962006132525, 0.539413902526314],
      ['BO-04-19-03', -0.138516932506841, 0.557040863066203],
      ['BO-04-19-04', -0.125807128726952, 0.423804036499606],
      ['BO-04-19-06', 0.258993773059641, 0.611502036287093],
      ['BO-04-19-07', -0.255819726553408, 0.53685049169773],
      ['BO-04-20-01', 0.740636008816179, 1.97785512035407],
      ['BO-04-20-02', 0.273510351789657, 1.53893613691367],
      ['BO-04-20-03', 1.08690919704165, 4.06451585526787],
      ['BO-04-20-04', 0.883877251703396, 2.02366054045263],
      ['BO-04-20-05', -0.0307759005933445, 0.571990360123693],
      ['BO-04-20-06', 0.607916113373904, 4.06451585526787],
      ['BO-04-20-07', 1.26079432982792, 4.48345100760905],
      ['BO-04-20-08', 0.607916113373904, 4.06451585526787],
      ['BO-04-21-01', -0.441797458551868, 0.521200307071695],
      ['BO-04-21-02', -0.158535978445966, 1.16990833174159],
      ['BO-04-21-03', 0.358511920041071, 1.45257932272835],
      ['BO-04-21-04', -0.24151997904205, 0.538422542398328],
      ['BO-04-21-05', 0.0300896550217301, 1.47129110382145],
      ['BO-05-01-01', -0.0778150859280024, 0.558264467576446],
      ['BO-05-01-02', 0.57762588474292, 6.84720338903891],
      ['BO-05-02-01', 0.293646120792742, 2.17299984614722],
      ['BO-05-02-02', 0.318908667079645, 1.73472016560079],
      ['BO-05-03-01', -0.109291265765113, 0.531695746687653],
      ['BO-05-03-02', -0.0848343307376601, 2.5355015535837],
      ['BO-05-03-03', -0.0498207533540468, 0.500230722280118],
      ['BO-05-03-04', 0.16409011833893, 1.50719695527374],
      ['BO-05-04-01', 0.0259402806571454, 1.8677683615376],
      ['BO-05-04-02', -0.418284477489841, 1.97816546580097],
      ['BO-05-05-01', 0.57762588474292, 4.3344314508069],
      ['BO-05-05-02', 0.304320626994251, 0.945487235460759],
      ['BO-05-05-03', 0.57762588474292, 4.3344314508069],
      ['BO-05-05-04', -0.121126917163, 0.719399582590466],
      ['BO-05-05-05', 0.57762588474292, 4.3344314508069],
      ['BO-05-06-01', 0.57762588474292, 4.3344314508069],
      ['BO-05-06-02', 0.57762588474292, 4.3344314508069],
      ['BO-05-06-03', 0.57762588474292, 4.3344314508069],
      ['BO-05-07-01', 1.88387344428957, 4.3344314508069],
      ['BO-05-08-01', -0.0720217599224627, 0.579847999040126],
      ['BO-05-08-02', -0.136279402154224, 0.728986359828427],
      ['BO-05-09-01', -0.0850629746993196, 0.550893500751295],
      ['BO-05-09-02', -0.0816245398513016, 0.828265307819691],
      ['BO-05-09-03', -0.0677698934568798, 0.545351097161908],
      ['BO-05-10-01', 0.57762588474292, 4.3344314508069],
      ['BO-05-10-02', -1.00618304196216, 0.872104835590489],
      ['BO-05-10-03', -0.121538428161362, 0.863146334093235],
      ['BO-05-11-01', -0.122946552031836, 0.809573985794972],
      ['BO-05-11-02', 0.216260744931775, 1.69066056194718],
      ['BO-05-12-01', 0.57762588474292, 4.3344314508069],
      ['BO-05-13-01', -0.136285219313403, 0.71141841310777],
      ['BO-05-14-01', -0.149469608327043, 0.70280326740791],
      ['BO-05-15-01', -0.49048184516257, 7.7971122422061],
      ['BO-05-15-02', -0.184099265582152, 1.62619831387941],
      ['BO-05-16-01', -0.157652095387157, 0.702388199749583],
      ['BO-06-01-01', 0.365000286692019, 3.66289014714416],
      ['BO-06-01-02', -1.10644742535368, 0.0701093289980489],
      ['BO-06-02-01', -0.319937681980373, 0.168703390407459],
      ['BO-06-02-02', 0.365000286692019, 3.66289014714416],
      ['BO-06-02-03', 0.154845448079848, 1.11953286162772],
      ['BO-06-03-01', -0.0934279796823055, 1.26742403667872],
      ['BO-06-03-02', 0.202393372564499, 3.66289014714416],
      ['BO-06-03-03', -0.412324371040058, 0.858896172371246],
      ['BO-06-04-01', -0.0926627412159012, 1.4508759037745],
      ['BO-06-04-02', -0.491415732610594, 0.183820448899081],
      ['BO-06-04-03', -3.54380454421831, -0.710589662882515],
      ['BO-06-05-01', -0.365609141801571, 0.0189227962197779],
      ['BO-06-05-02', -1.99369583513554, -0.0445330659050576],
      ['BO-06-05-03', -0.217061467795366, -0.0433242557165671],
      ['BO-06-05-04', -0.366160319883525, 0.0640011739683292],
      ['BO-07-01-01', 0.588924535443079, 4.252318024385],
      ['BO-07-01-02', -0.068107427009203, 0.733232561957247],
      ['BO-07-02-01', -0.064677569105147, 0.455288766535763],
      ['BO-07-02-02', 0.541448902986796, 2.00800241901943],
      ['BO-07-02-03', -0.0791287956042066, 0.472234338324475],
      ['BO-07-02-04', 0.126227514399859, 0.735077238435389],
      ['BO-07-03-01', 0.728033687573903, 2.22441262162693],
      ['BO-07-03-02', 0.560598121594198, 4.01000888231964],
      ['BO-07-04-01', -0.136033625805302, 0.740374821211715],
      ['BO-07-04-02', 0.738795164934168, 4.86502522630417],
      ['BO-07-04-03', 0.790362600149308, 1.83427372626995],
      ['BO-07-04-04', 0.198975980694161, 1.77028292571827],
      ['BO-07-04-05', 0.250360787029814, 1.33998642375353],
      ['BO-07-05-01', -0.130079819402348, 0.626334162547239],
      ['BO-07-05-02', -0.10155096246223, 0.735224822338201],
      ['BO-07-05-03', 0.588924535443079, 4.252318024385],
      ['BO-07-06-01', -0.272668287353505, 0.612737793330651],
      ['BO-07-06-02', -3.35021365034965, 3.79033842121065],
      ['BO-07-07-01', -0.134056015082279, 5.52502267814494],
      ['BO-07-08-01', 0.596040264575695, 1.68555860059716],
      ['BO-07-08-02', 0.588924535443079, 4.252318024385],
      ['BO-07-09-01', 0.670267840745195, 1.82266551443595],
      ['BO-07-09-02', -0.0830675047136905, 1.40470712842585],
      ['BO-07-09-03', -0.226200488323716, 0.734450666951973],
      ['BO-07-10-01', -0.09796843782714, 0.430394815942878],
      ['BO-07-11-01', 0.184540427653103, 0.773755041226092],
      ['BO-07-11-02', 0.277710354083726, 1.32952147392629],
      ['BO-07-12-01', -0.0432347314325925, 0.564403388570362],
      ['BO-07-12-02', -0.109467988106442, 6.14148394977506],
      ['BO-07-13-01', -0.131596189900108, 0.638253364764331],
      ['BO-07-13-02', 0.588924535443079, 4.252318024385],
      ['BO-07-13-03', -0.065523844117207, 0.486308682658911],
      ['BO-07-13-04', -0.0585634618701379, 0.45268344994631],
      ['BO-07-14-01', -0.14490485849436, 0.631571959662074],
      ['BO-07-14-02', -0.079087682802904, 0.447071414958516],
      ['BO-07-15-01', 0.588924535443079, 4.252318024385],
      ['BO-07-15-02', 0.588924535443079, 4.252318024385],
      ['BO-07-15-03', -1.2830830960389, 5.93190680064148],
      ['BO-07-16-01', -0.025232753640267, 0.473067904962948],
      ['BO-07-16-02', 2.14856622840316, 4.80410819281871],
      ['BO-07-16-03', 0.588924535443079, 4.252318024385],
      ['BO-07-16-04', -0.0689809155225711, 0.734151717477313],
      ['BO-08-01-01', -0.15417466914239, 0.206174798690469],
      ['BO-08-01-02', -0.171169172035605, 0.210837283830891],
      ['BO-08-01-03', -0.115752513681877, 0.208317647811532],
      ['BO-08-01-04', -0.267235230811818, 0.354747961076392],
      ['BO-08-01-05', -0.131623229528431, 0.194351406167696],
      ['BO-08-02-01', -0.263495755780549, 0.379551254082745],
      ['BO-08-03-01', -0.233980695438321, 0.379879466434641],
      ['BO-08-03-02', -0.185165936968472, 0.244644111025442],
      ['BO-08-03-03', -0.207428031484657, 0.249416347456145],
      ['BO-08-04-01', -0.239484581722911, 0.374498718433338],
      ['BO-08-04-02', -0.23913581369719, 0.395091474537918],
      ['BO-08-04-03', -0.169574627994276, 0.18764125339781],
      ['BO-08-04-04', -0.24684572308983, 0.479226390041172],
      ['BO-08-04-05', -0.261534229048463, 0.372976763998328],
      ['BO-08-04-06', -0.199142908864334, 1.20856978301949],
      ['BO-08-04-07', 0.895431411872205, 2.35784017899725],
      ['BO-08-05-01', -0.19134007488408, 0.197214043034662],
      ['BO-08-05-02', -0.248881424679519, 0.364026031057098],
      ['BO-08-05-03', 0.169868429220227, 1.14990155033036],
      ['BO-08-05-04', -0.224447493003647, 0.381641140380335],
      ['BO-08-06-01', -0.259339673544272, 0.392054894494197],
      ['BO-08-06-02', -0.167946963566948, 0.169156711338999],
      ['BO-08-06-03', -0.196331325991399, 0.224501999714752],
      ['BO-08-07-01', -0.229608049195391, 0.140779357203841],
      ['BO-08-07-02', 0.0900884512695706, 0.511538099158349],
      ['BO-08-07-03', -0.23123603098193, 0.379681957214783],
      ['BO-08-08-01', -0.230171166617741, 0.372532762278198],
      ['BO-08-08-02', -0.242845154301051, 0.378341850513779],
      ['BO-08-08-03', -0.250292422875361, 0.376646122967421],
      ['BO-08-08-04', -0.184045214123938, 0.202352660807184],
      ['BO-08-09-01', -0.257139633376547, 0.35823967533742],
      ['BO-08-09-02', -0.255354056830407, 0.357998994392343],
      ['BO-08-10-01', -0.261061599005325, 0.353556565983647],
      ['BO-08-10-02', -0.21042790292879, 0.379054675542646],
      ['BO-08-10-03', 0.481509073738785, 3.99055814819125],
      ['BO-08-10-04', -0.259019671065466, 0.370250982987186],
      ['BO-08-10-05', -0.155987005540091, 0.199572086756633],
      ['BO-08-10-06', -0.173509191169673, 0.270577697614824],
      ['BO-08-11-01', -0.16861864708175, 0.317267773891435],
      ['BO-08-11-02', -0.272154207479945, 0.370097508824935],
      ['BO-08-11-03', -0.200511868627769, 0.178488764813972],
      ['BO-08-11-04', -0.174828020698371, 0.152399930907684],
      ['BO-08-11-05', -0.226141377725135, 0.384274571085163],
      ['BO-08-12-01', -0.159674540513222, 0.250898107508097],
      ['BO-08-12-02', -0.162666107453293, 0.236601779301836],
      ['BO-08-12-03', -0.239950223296464, 0.383352793664247],
      ['BO-08-13-01', 0.0179969012149886, 1.16710668153061],
      ['BO-08-13-02', 0.481509073738785, 3.99055814819125],
      ['BO-08-13-03', 1.21482030413677, 3.99055814819125],
      ['BO-08-13-04', 0.405863449548784, 1.16405496702825],
      ['BO-08-13-05', -0.188215858363353, 0.208172760888871],
      ['BO-08-14-01', -0.157006668972321, 0.163092758929345],
      ['BO-08-14-02', -0.279359331549934, 0.350382893897485],
      ['BO-08-14-03', -0.262791328679678, 0.383689486887781],
      ['BO-08-15-01', -0.218228006979846, 0.386252776888682],
      ['BO-08-15-02', -0.145248312764734, 0.211121956129063],
      ['BO-09-01-01', 0.0133076475155142, 0.360411248745789],
      ['BO-09-01-02', 0.210640934786167, 0.626531024892661],
      ['BO-09-02-01', -0.0922852495648325, 0.596651321567713],
      ['BO-09-02-02', 0.470260012406125, 3.8419333159166],
      ['BO-09-03-01', 0.0482022802461352, 0.312164938649233],
      ['BO-09-04-01', -0.00844153310279407, 0.515629798503285],
      ['BO-09-04-02', 0.0665208572895799, 0.368139973332219],
      ['BO-09-04-03', 0.0611720847851, 0.329731283107335],
      ['BO-09-05-01', -0.014005326735538, 0.59135977037585],
      ['BO-09-05-02', -0.0249001051879795, 0.497549551599513],
      ['BO-09-06-01', 0.71031375761038, 0.668988814008459]
    ]
  };
}
