/**
 * NTL4Bolivia 2.0: the Earth Engine app of the dataset viirs-like-reharmonized.
 * Written by gee-apps/build.mjs from gee-apps/ntl4bolivia_app.js: edit that file, not this one.
 *
 * The map shows the light rasters of the dataset over Bolivia's 343 units. Click a place: the app draws
 * three rings around it (1, 5 and 10 km) and charts, for every year 1992-2024, the dataset's plain mean or
 * PW mean of the pixels in each ring, computed on the fly in Earth Engine from the same images, masks,
 * weights and reducers that made the dataset (pipelines/ee/ntl_bolivia343.js, pipelines/ee/reharmonized_ee.py).
 *
 * The four published apps (gee-apps/<dataset>.js) are this file with DATASET set; gee-apps/build.mjs
 * writes them, and gee-apps/check/ runs build() under Node to check it against each dataset's panel.
 * Language: English, or Spanish with #lang=es at the end of the app's URL.
 *
 * After Jeff Howarth's (Middlebury College) "lights change time neighborhood" app, as adapted for the
 * VIIRS-like annual series by Carlos Mendez (Nagoya University). NTL4Bolivia: CC BY 4.0.
 */

var DATASET = 'viirs-like-reharmonized';

// ------------------------------------------------------------------------------------------------
// Earth Engine: the dataset's images and the statistics of a ring (no ui; also run under Node)
// ------------------------------------------------------------------------------------------------
function build(ee, datasetId) {
  var ASSETS = 'projects/ee-carlosmendez777/assets';
  var AUX = ASSETS + '/ntl4bolivia/aux';
  var BOUNDARIES = ASSETS + '/bolivia/bolivia343';
  var SERIES = {
    'viirs-like': {
      source: ASSETS + '/viirs_like_annual', grid: '15s',
      transform: [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335],
      eras: [[1992, 2011], [2012, 2024]], unit: 'nW/cm²/sr', max: 60
    },
    'dmsp-like': {
      source: ASSETS + '/dmsp_like_econ', grid: '30s',
      transform: [0.0083333333, 0, -180.0, 0, -0.0083333333, 75.0],
      eras: [[1992, 2013], [2014, 2024]], unit: 'DN', max: 63
    }
  };
  var DATASETS = {
    'viirs-like-original': {series: 'viirs-like', kind: 'original'},
    'viirs-like-reharmonized': {series: 'viirs-like', kind: 'reharmonized'},
    'dmsp-like-original': {series: 'dmsp-like', kind: 'original'},
    'dmsp-like-reharmonized': {series: 'dmsp-like', kind: 'reharmonized'}
  };
  var d = DATASETS[datasetId];
  if (!d) { throw new Error('not a dataset: ' + datasetId); }
  var S = SERIES[d.series];
  var YEARS = [];
  for (var y = 1992; y <= 2024; y++) { YEARS.push(y); }
  var RADII = [1000, 5000, 10000];
  var SALT_SHARE = 0.5;

  var units = ee.FeatureCollection(BOUNDARIES);
  // 1 on the pixels of the 343 units, masked elsewhere: only the part of a ring inside Bolivia counts.
  var inside = ee.Image().byte().paint(units, 1);
  var pop = ee.Image(AUX + '/pop2024_' + S.grid).select('pop');

  // The light of one year. Family 'mean' or 'pw': a reharmonized dataset has one image per link
  // family (the mean link rescales the area statistics, the PW link the people statistics); an
  // original dataset has the source's image for both.
  function light(family, year) {
    var c = d.kind === 'original' ? S.source : ASSETS + '/ntl4bolivia/rh/' + datasetId + '-' + family;
    return ee.Image(ee.ImageCollection(c).filter(ee.Filter.eq('year', year)).first())
      .select([0]).toDouble().rename('ntl');
  }

  // The year's land: no permanent water that year, and not a salt flat (as the dataset's masks).
  function land(year) {
    var band = ee.String('w').cat(ee.Number(year).toInt().format('%d'));
    var water = ee.Image(AUX + '/water_' + S.grid).select(band);
    var salt = ee.Image(AUX + '/saltB_' + S.grid).select('B').gte(SALT_SHARE);
    return water.eq(0).and(salt.eq(0));
  }

  // The statistic over one geometry, on the dataset's own grid: a pixel counts if its centre is inside.
  //   mean  the plain mean of the land pixels (dark pixels count as 0): ntl_mean / ntl_mean_rh
  //   pw    the mean of all pixels weighted by WorldPop 2024 people: ntl_pw / ntl_pw_rh
  function statistic(stat, year, geometry) {
    var img, reducer, key;
    if (stat === 'mean') {
      img = light('mean', year).updateMask(land(year));
      reducer = ee.Reducer.mean().unweighted();
      key = 'ntl';
    } else {
      img = ee.Image.cat([light('pw', year), pop.rename('w')]);
      reducer = ee.Reducer.mean().splitWeights();
      key = 'mean';
    }
    return img.updateMask(inside).reduceRegion({
      reducer: reducer, geometry: geometry, crs: 'EPSG:4326', crsTransform: S.transform,
      maxPixels: 1e9, tileScale: 4
    }).get(key);
  }

  function rings(point) {
    return RADII.map(function (r) { return point.buffer(r); });
  }

  // One feature per year: the statistic in each geometry, named by names (null where no pixel counts).
  function table(stat, geometries, names) {
    return ee.FeatureCollection(YEARS.map(function (yr) {
      var props = {year: yr};
      geometries.forEach(function (g, i) { props[names[i]] = statistic(stat, yr, g); });
      return ee.Feature(null, props);
    }));
  }

  // The map: one year's image, or the per-pixel maximum over 1992-2024, on the 343 units.
  function mapImage(family, which) {
    var img = which === 'max'
      ? ee.ImageCollection(YEARS.map(function (yr) { return light(family, yr); })).max()
      : light(family, Number(which));
    return img.updateMask(inside);
  }

  // The unit that contains a point (null outside Bolivia).
  function unitAt(point) {
    return units.filterBounds(point).first();
  }

  return {
    id: datasetId, series: d.series, kind: d.kind, unit: S.unit, max: S.max, eras: S.eras,
    years: YEARS, radii: RADII, units: units, light: light, land: land, statistic: statistic,
    rings: rings, table: table, mapImage: mapImage, unitAt: unitAt
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = build;                    // Node: gee-apps/check/check.js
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
  var VIIRS = api.series === 'viirs-like';
  var E1 = api.eras[0], E2 = api.eras[1];
  var START = {lon: -68.15, lat: -16.5, zoom: 8};      // La Paz

  // The site's colours (site/src/styles/theme.css, site/src/lib/palette.ts).
  var BG = '#0b1e22', BG2 = '#122b30', INK = '#f2f7f6', INK2 = '#a9bebb', INK3 = '#87a09d';
  var SAND = '#e7c27d', LINE = '#28403f';
  var RING = ['#faf6af', '#eca004', '#e05533'];        // 1, 5, 10 km
  var RAMP = ['#000000', '#6e2e87', '#c83852', '#ea7a09', '#ecc13d', '#faf6af'];
  var FONT = 'Helvetica, Arial, sans-serif';

  // ---------------------------------------------------------------------------------------- text
  var TITLE = {
    'viirs-like-original': ['VIIRS-like, original', 'VIIRS-like, original'],
    'viirs-like-reharmonized': ['VIIRS-like, reharmonized', 'VIIRS-like, rearmonizado'],
    'dmsp-like-original': ['DMSP-like, original', 'DMSP-like, original'],
    'dmsp-like-reharmonized': ['DMSP-like, reharmonized', 'DMSP-like, rearmonizado']
  }[api.id][ES ? 1 : 0];
  var L = function (en, es) { return ES ? es : en; };
  var SRC = VIIRS
    ? L('the annual VIIRS-like light of Cheng et al. (2026): 15″ pixels (about 464 m), radiance in nW/cm²/sr',
        'la luz anual VIIRS-like de Cheng et al. (2026): píxeles de 15″ (unos 464 m), radiancia en nW/cm²/sr')
    : L('the annual DMSP-like light of Chiovelli et al. (2026): 30″ pixels (about 928 m), digital numbers (DN)',
        'la luz anual DMSP-like de Chiovelli et al. (2026): píxeles de 30″ (unos 928 m), números digitales (DN)');
  var ERA_NAMES = VIIRS
    ? L('era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS)',
        'la era 1, 1992–2011 (reconstruida a partir de DMSP), y la era 2, 2012–2024 (VIIRS)')
    : L('era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS)',
        'la era 1, 1992–2013 (DMSP-OLS), y la era 2, 2014–2024 (derivada de VIIRS)');
  var SEAM = VIIRS ? '2011 → 2013' : '2013 → 2014';
  var T = {
    kicker: L('NTL4Bolivia 2.0 · Earth Engine app', 'NTL4Bolivia 2.0 · app de Earth Engine'),
    lead: RH
      ? L('The pixel images of the reharmonized dataset: ' + SRC + ', with era 1 put on era 2’s scale unit by unit and the January 2017 step removed.',
          'Las imágenes de píxeles del conjunto rearmonizado: ' + SRC + ', con la era 1 llevada a la escala de la era 2 unidad por unidad y sin el escalón de enero de 2017.')
      : L('The pixel images of the original dataset: ' + SRC + ', as the source gives them.',
          'Las imágenes de píxeles del conjunto original: ' + SRC + ', tal como las da la fuente.'),
    click: L('Click anywhere in Bolivia. The chart shows, for every year 1992–2024, the statistic of the pixels in three rings around the point: 1 km, 5 km and 10 km. Earth Engine computes it now, from the dataset’s images.',
             'Haga clic en cualquier lugar de Bolivia. El gráfico muestra, para cada año 1992–2024, el estadístico de los píxeles en tres anillos alrededor del punto: 1 km, 5 km y 10 km. Earth Engine lo calcula ahora, a partir de las imágenes del conjunto.'),
    statLabel: L('Statistic', 'Estadístico'),
    mapLabel: L('Map', 'Mapa'),
    stat: {
      mean: L('Plain mean (area)', 'Media simple (área)'),
      pw: L('PW mean (people)', 'Media ponderada (población)')
    },
    statNote: {
      mean: RH
        ? L('Plain mean of the mean-link image: the average light of the land pixels whose centre lies in the ring (permanent water and salt flats left out; a dark pixel counts as 0). It is the dataset’s ntl_mean_rh, for a ring instead of a municipality.',
            'Media simple de la imagen del enlace de la media: la luz promedio de los píxeles de tierra cuyo centro cae en el anillo (sin agua permanente ni salares; un píxel oscuro cuenta 0). Es el ntl_mean_rh del conjunto, para un anillo en vez de un municipio.')
        : L('Plain mean: the average light of the land pixels whose centre lies in the ring (permanent water and salt flats left out; a dark pixel counts as 0). It is the dataset’s ntl_mean, for a ring instead of a municipality.',
            'Media simple: la luz promedio de los píxeles de tierra cuyo centro cae en el anillo (sin agua permanente ni salares; un píxel oscuro cuenta 0). Es el ntl_mean del conjunto, para un anillo en vez de un municipio.'),
      pw: RH
        ? L('PW mean of the PW-link image: the light of every pixel in the ring weighted by its people (WorldPop 2024), the light the average resident sees. It is the dataset’s ntl_pw_rh, for a ring instead of a municipality.',
            'Media ponderada de la imagen del enlace PW: la luz de cada píxel del anillo ponderada por su población (WorldPop 2024), la luz que ve el residente promedio. Es el ntl_pw_rh del conjunto, para un anillo en vez de un municipio.')
        : L('PW mean: the light of every pixel in the ring weighted by its people (WorldPop 2024), the light the average resident sees. It is the dataset’s ntl_pw, for a ring instead of a municipality.',
            'Media ponderada: la luz de cada píxel del anillo ponderada por su población (WorldPop 2024), la luz que ve el residente promedio. Es el ntl_pw del conjunto, para un anillo en vez de un municipio.')
    },
    eras: RH
      ? L('Two satellite eras: ' + ERA_NAMES + '. Here era 1 is rescaled by a link estimated where the eras meet, unit by unit, so the line runs through the seam (' + SEAM + ') on one scale. The link is uncertain, most in dim places (the dataset gives every era-1 value a 95 % interval), and the common evaluation recommends no series for growth across the seam. A ring that crosses municipal limits mixes their links.',
          'Dos eras satelitales: ' + ERA_NAMES + '. Aquí la era 1 se reescala con un enlace estimado donde se juntan las eras, unidad por unidad, así que la línea cruza la costura (' + SEAM + ') en una sola escala. El enlace es incierto, sobre todo en lugares tenues (el conjunto da a cada valor de la era 1 un intervalo del 95 %), y la evaluación común no recomienda ninguna serie para el crecimiento a través de la costura. Un anillo que cruza límites municipales mezcla sus enlaces.')
      : L('Two satellite eras: ' + ERA_NAMES + '. The lines break at the seam (' + SEAM + '): read change within an era, because a jump across the seam mixes growth with a change of satellite.' + (VIIRS ? ' 1992 and 2012 cover April–December only.' : ''),
          'Dos eras satelitales: ' + ERA_NAMES + '. Las líneas se cortan en la costura (' + SEAM + '): lea el cambio dentro de una era, porque un salto a través de la costura mezcla crecimiento con un cambio de satélite.' + (VIIRS ? ' 1992 y 2012 cubren solo de abril a diciembre.' : '')),
    maxItem: L('Maximum, 1992–2024', 'Máximo, 1992–2024'),
    imageName: RH ? {mean: L('mean-link image', 'imagen del enlace de la media'), pw: L('PW-link image', 'imagen del enlace PW')} : null,
    legend: L('Night light', 'Luz nocturna'),
    bounds: L('Municipal limits (343 units)', 'Límites municipales (343 unidades)'),
    point: L('Point', 'Punto'),
    ring: function (km) { return km + ' km'; },
    computing: L('Computing the series in Earth Engine…', 'Calculando la serie en Earth Engine…'),
    failed: L('Earth Engine could not compute this point. Click again, or try another place.',
              'Earth Engine no pudo calcular este punto. Haga clic de nuevo o pruebe otro lugar.'),
    outside: L('This point is in none of Bolivia’s 343 units: it is outside Bolivia, or on a lake or salt flat that the municipal limits leave out. Click elsewhere.',
               'Este punto no está en ninguna de las 343 unidades de Bolivia: está fuera de Bolivia, o en un lago o salar que los límites municipales dejan fuera. Haga clic en otro lugar.'),
    inUnit: L('In', 'En'),
    profile: L('its profile on the site', 'su ficha en el sitio'),
    csv: L('Download this series (CSV)', 'Descargar esta serie (CSV)'),
    chartTitle: {mean: L('Plain mean in each ring', 'Media simple en cada anillo'),
                 pw: L('PW mean in each ring', 'Media ponderada en cada anillo')},
    year: L('Year', 'Año'),
    howTo: L('Zoom with the + and − buttons or the mouse wheel, drag to pan, and use the search box to find a place. Only the part of a ring inside Bolivia counts.',
             'Acerque con los botones + y − o la rueda del ratón, arrastre para moverse y use el buscador para encontrar un lugar. Solo cuenta la parte de un anillo dentro de Bolivia.'),
    sources: L('Sources', 'Fuentes'),
    cite: (VIIRS
      ? 'Cheng, H., et al. (2026). A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset (1992–2024). Earth System Science Data 18, 3449–3479. doi:10.5194/essd-18-3449-2026.'
      : 'Chiovelli, G., S. Michalopoulos, E. Papaioannou and T. Regan (2026). Illuminating the Global South. The Economic Journal. doi:10.1093/ej/ueaf134.')
      + L(' People: WorldPop R2025A, 2024. Limits: SDSN Bolivia (2025). Water: JRC Global Surface Water. Salt flats: a physical rule on MODIS and SRTM.',
          ' Población: WorldPop R2025A, 2024. Límites: SDSN Bolivia (2025). Agua: JRC Global Surface Water. Salares: una regla física con MODIS y SRTM.'),
    dataset: L('The dataset: NTL4Bolivia 2.0, ' + api.id + ' (CC BY 4.0)', 'El conjunto: NTL4Bolivia 2.0, ' + api.id + ' (CC BY 4.0)'),
    credit: L('App: Carlos Mendez (Nagoya University), after Jeff Howarth’s (Middlebury College) “lights change time neighborhood” app.',
              'App: Carlos Mendez (Universidad de Nagoya), a partir de la app “lights change time neighborhood” de Jeff Howarth (Middlebury College).')
  };

  // ---------------------------------------------------------------------------------------- state
  // The map opens on the latest year: one image draws in seconds, the maximum over 33 years takes longer.
  var state = {stat: 'mean', which: String(api.years[api.years.length - 1]), lon: START.lon, lat: START.lat, request: 0};
  var COLS = ['ring_1km', 'ring_5km', 'ring_10km'];
  var family = function () { return state.stat; };   // the link image of the statistic (originals: one image)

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
    var name = T.legend + ' · ' + (state.which === 'max' ? T.maxItem : state.which)
      + (T.imageName ? ' · ' + T.imageName[family()] : '');
    return ui.Map.Layer(api.mapImage(family(), state.which).sqrt(), vis, name, true, 0.6);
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
  var mapItems = [{label: T.maxItem, value: 'max'}].concat(api.years.slice().reverse().map(function (y) {
    return {label: String(y), value: String(y)};
  }));
  var mapSelect = ui.Select({
    items: mapItems, value: state.which, style: selStyle,
    onChange: function (v) { state.which = v; refreshMap(); }
  });
  var controlRow = function (label, widget) {
    var p = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '2px 10px'}});
    p.add(text(label, {color: INK3, size: 12, margin: '8px 8px 0 0'}));
    p.add(widget);
    return p;
  };
  side.add(controlRow(T.statLabel, statSelect));
  side.add(controlRow(T.mapLabel, mapSelect));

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
  var csvLink = link(T.csv, SITE, {size: 12, margin: '0 10px 6px 10px'});
  csvLink.style().set('shown', false);
  side.add(csvLink);

  var statNote = text(T.statNote[state.stat], {size: 12, color: INK2});
  side.add(statNote);
  side.add(text(T.eras, {size: 12, color: INK2}));
  side.add(text(T.howTo, {size: 12, color: INK3}));
  side.add(text(T.sources, {size: 12, color: INK, bold: true, margin: '10px 10px 2px 10px'}));
  side.add(text(T.cite, {size: 11, color: INK3}));
  side.add(link(T.dataset, SITE + 'data/' + api.id + '/', {size: 11}));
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

  // The chart's rows: one per year, and in an original dataset an empty row between the eras, so the
  // lines break at the seam.
  function dataTable(features) {
    var rows = [];
    var cell = function (v) { return {v: (v === null || v === undefined) ? null : v}; };
    features.sort(function (a, b) { return a.properties.year - b.properties.year; }).forEach(function (f) {
      var p = f.properties;
      rows.push({c: [{v: p.year}, cell(p[COLS[0]]), cell(p[COLS[1]]), cell(p[COLS[2]])]});
      if (!RH && p.year === E1[1]) { rows.push({c: [{v: E1[1] + 0.5}, {v: null}, {v: null}, {v: null}]}); }
    });
    return {
      cols: [{id: 'year', label: T.year, type: 'number'},
             {id: 'k1', label: T.ring(1), type: 'number'},
             {id: 'k5', label: T.ring(5), type: 'number'},
             {id: 'k10', label: T.ring(10), type: 'number'}],
      rows: rows
    };
  }

  function chartOptions() {
    return {
      title: T.chartTitle[state.stat] + ' (' + api.unit + ')',
      titleTextStyle: {color: SAND, fontSize: 13, bold: true},
      backgroundColor: {fill: BG},
      chartArea: {left: 46, right: 12, top: 36, bottom: 30, backgroundColor: {fill: BG}},
      colors: RING, lineWidth: 2, pointSize: 3, interpolateNulls: false,
      legend: {position: 'none'},
      hAxis: {format: '####', viewWindow: {min: 1991.5, max: 2024.5}, ticks: [1992, 2000, 2008, 2016, 2024],
              gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 11}},
      vAxis: {viewWindow: {min: 0}, gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 11}},
      height: 250
    };
  }

  function refreshChart() {
    var my = ++state.request;
    var point = ee.Geometry.Point([state.lon, state.lat]);
    message(T.computing);
    csvLink.style().set('shown', false);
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
      var t = api.table(state.stat, api.rings(point), COLS);
      t.evaluate(function (fc, err2) {
        if (my !== state.request) { return; }
        if (err2 || !fc || !fc.features) { message(T.failed); return; }
        chartPanel.clear();
        chartPanel.add(ui.Chart(dataTable(fc.features), 'LineChart', chartOptions()));
        var name = 'ntl4bolivia_' + api.id + '_' + state.stat + '_rings';
        t.getDownloadURL('CSV', ['year'].concat(COLS), name, function (url) {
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
