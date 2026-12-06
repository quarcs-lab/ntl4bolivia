/**
 * NTL4Bolivia 2.1: the Earth Engine app of the dataset viirs-like-monthly-original.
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

var DATASET = 'viirs-like-monthly-original';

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
  return null;
}
