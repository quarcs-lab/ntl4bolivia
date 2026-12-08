/**
 * NTL4Bolivia: an Earth Engine app for NASA's Black Marble daily night lights over Bolivia.
 *
 * Pick a window of dates in the panel (a start month and a length of 1 to 24 months) and click a place: the app
 * draws three rings around it (1, 5 and 10 km) and charts, night by night, the mean light of the pixels in each ring,
 * computed on the fly in Earth Engine. The map shows one month of the window (the median of its nights) or one
 * night: click a night on the chart, or step from night to night.
 *
 * The source is VNP46A2, Collection 2 (NASA/VIIRS/002/VNP46A2 in the Earth Engine catalog): one image per night
 * from 19 January 2012, 15" pixels (about 464 m), radiance in nW/cm²/sr, corrected for moonlight (BRDF) and other
 * effects. This app is a viewer: the Black Marble images are not one of the NTL4Bolivia datasets.
 * Language: English, or Spanish with #lang=es at the end of the app's URL.
 *
 * After Jeff Howarth's (Middlebury College) "lights change time neighborhood" app, as adapted for the
 * VIIRS-like annual series by Carlos Mendez (Nagoya University). NTL4Bolivia: CC BY 4.0.
 */

// ------------------------------------------------------------------------------------------------
// Earth Engine: the nights and the statistic of a ring (no ui; also run under Node)
// ------------------------------------------------------------------------------------------------
function build(ee) {
  var SOURCE = 'NASA/VIIRS/002/VNP46A2';
  var BOUNDARIES = 'projects/ee-carlosmendez777/assets/bolivia/bolivia343';
  var TRANSFORM = [0.00416666666, 0, -180, 0, -0.00416666666, 80];   // the source's own 15" grid
  var FIRST = '2012-01-19';
  var RADII = [1000, 5000, 10000];
  var MONTHS = [1, 3, 6, 12, 24];      // the window lengths offered (a click: 6 months in about 2 s, 24 in about 7 s)
  var MIN_COVER = 0.5;                 // a ring's night counts if at least half of its pixels have a value

  var units = ee.FeatureCollection(BOUNDARIES);
  // 1 on the pixels of the 343 units, masked elsewhere: only the part of a ring inside Bolivia counts.
  var inside = ee.Image().byte().paint(units, 1);
  var nights = ee.ImageCollection(SOURCE);

  // A night's light, band 'ntl', for one of two kinds of pixels:
  //   good    DNB_BRDF_Corrected_NTL where Mandatory_Quality_Flag is 0 (high quality, persistent lights) or 1 (high
  //           quality, ephemeral lights); 2 (poor quality: cloud, outlier) masked; 255 (no retrieval) masked at
  //           ingestion
  //   filled  Gap_Filled_DNB_BRDF_Corrected_NTL: where the night has no good retrieval, the pixel's latest good one
  function light(img, kind) {
    var x = kind === 'filled'
      ? img.select('Gap_Filled_DNB_BRDF_Corrected_NTL')
      : img.select('DNB_BRDF_Corrected_NTL').updateMask(img.select('Mandatory_Quality_Flag').lte(1));
    return ee.Image(x.toDouble().rename('ntl').copyProperties(img, ['system:time_start']));
  }

  // 'YYYY-MM-DD' strings, in UTC (the images' dates are UTC days).
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(ms) { var d = new Date(ms); return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate()); }

  // A window: from the first day of a month, for a number of months, cut at the day after the latest night.
  // start and end are 'YYYY-MM-DD' (end excluded); days is the number of days in it.
  function window(year, month, months, latest) {
    var t0 = Date.UTC(year, month - 1, 1);
    var t1 = Date.UTC(year, month - 1 + months, 1);
    var last = Date.parse(latest + 'T00:00:00Z') + 864e5;
    var first = Date.parse(FIRST + 'T00:00:00Z');
    t0 = Math.max(t0, first);
    t1 = Math.min(t1, last);
    return {start: iso(t0), end: iso(t1), t0: t0, days: Math.max(0, Math.round((t1 - t0) / 864e5))};
  }

  function collection(w, kind) {
    return nights.filterDate(w.start, w.end).map(function (img) { return light(img, kind); });
  }

  function rings(point) {
    return RADII.map(function (r) { return point.buffer(r); });
  }

  // The mean and the count of the pixels with a value, and the count of all pixels inside Bolivia, on the source's
  // own grid: a pixel counts if its centre is in the geometry.
  var REDUCER = ee.Reducer.mean().combine({reducer2: ee.Reducer.count(), sharedInputs: true}).unweighted();

  // One feature per night of the window: per ring, the mean light ('ring_<km>km', null when less than half of the
  // ring's pixels have a value) and the share of its pixels with a value ('cover_<km>km').
  function series(w, kind, geometries, names, covers) {
    return ee.FeatureCollection(collection(w, kind).map(function (img) {
      var x = ee.Image.cat([img.select('ntl').updateMask(inside), inside.rename('all')]);
      var props = {date: ee.Date(img.get('system:time_start')).format('YYYY-MM-dd')};
      geometries.forEach(function (g, i) {
        var r = x.reduceRegion({reducer: REDUCER, geometry: g, crs: 'EPSG:4326', crsTransform: TRANSFORM,
                                maxPixels: 1e8, tileScale: 2});
        var all = ee.Number(r.get('all_count'));
        var cover = ee.Number(r.get('ntl_count')).divide(all.max(1));
        props[names[i]] = ee.Algorithms.If(cover.gte(MIN_COVER), r.get('ntl_mean'), null);
        props[covers[i]] = cover;
      });
      return ee.Feature(null, props);
    }));
  }

  // The map: the median of one month's nights, or one night (a fully masked image if the night has none), on the
  // 343 units (masked once, after the composite). One month draws in a few seconds; the median of six months takes
  // about 30 s to draw, and of 24 months fails, so the map shows one month at a time.
  var EMPTY = ee.Image.constant(0).toDouble().rename('ntl').updateMask(0);
  function monthImage(year, month, kind, latestNight) {
    return collection(window(year, month, 1, latestNight), kind).median().updateMask(inside);
  }
  function nightImage(date, kind) {
    var d = ee.Date(date);
    var col = collection({start: d, end: d.advance(1, 'day')}, kind);
    return ee.Image(ee.Algorithms.If(col.size().gt(0), col.max(), EMPTY)).updateMask(inside);
  }

  // The latest night in the catalog ('YYYY-MM-DD').
  function latest() {
    return ee.Date(nights.aggregate_max('system:time_start')).format('YYYY-MM-dd');
  }

  // The unit that contains a point (null outside Bolivia).
  function unitAt(point) {
    return units.filterBounds(point).first();
  }

  return {
    source: SOURCE, first: FIRST, unit: 'nW/cm²/sr', min: 0.5, max: 60, radii: RADII, lengths: MONTHS, minCover: MIN_COVER,
    units: units, light: light, window: window, rings: rings, series: series, monthImage: monthImage,
    nightImage: nightImage, latest: latest, unitAt: unitAt
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = build;                    // Node, for a check outside the Code Editor
} else {
  app(build(ee));
}

// ------------------------------------------------------------------------------------------------
// The app (Code Editor and published app only)
// ------------------------------------------------------------------------------------------------
function app(api) {
  var LANG = ui.url.get('lang', 'en') === 'es' ? 'es' : 'en';
  var ES = LANG === 'es';
  var SITE = 'https://quarcs-lab.github.io/ntl4bolivia/' + (ES ? 'es/' : '');
  var START = {lon: -68.15, lat: -16.5, zoom: 8};      // La Paz

  // The site's colours (site/src/styles/theme.css, site/src/lib/palette.ts), as in the other apps.
  var BG = '#0b1e22', BG2 = '#122b30', INK = '#f2f7f6', INK2 = '#a9bebb', INK3 = '#87a09d';
  var SAND = '#e7c27d', LINE = '#28403f';
  var RING = ['#faf6af', '#eca004', '#e05533'];        // 1, 5, 10 km
  var RAMP = ['#000000', '#6e2e87', '#c83852', '#ea7a09', '#ecc13d', '#faf6af'];
  var FONT = 'Helvetica, Arial, sans-serif';

  // ---------------------------------------------------------------------------------------- text
  var L = function (en, es) { return ES ? es : en; };
  var MONTHS = ES
    ? ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    : ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var MON = ES
    ? ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    : ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  // '2026-08-14' -> '14 Aug 2026' / '14 ago 2026'
  var day = function (s) { return Number(s.slice(8, 10)) + ' ' + MON[Number(s.slice(5, 7)) - 1] + ' ' + s.slice(0, 4); };
  var num = function (v) { var s = String(v); return ES ? s.replace('.', ',') : s; };
  var T = {
    kicker: L('NTL4Bolivia · Earth Engine app', 'NTL4Bolivia · app de Earth Engine'),
    title: L('Black Marble, night by night', 'Black Marble, noche a noche'),
    lead: L('NASA’s Black Marble daily night lights (VNP46A2, Collection 2): one image per night since 19 January 2012, 15″ pixels (about 464 m), radiance in nW/cm²/sr, corrected for moonlight and other effects. The satellite passes over Bolivia around 1–2 a.m. local time: the image of 14 August is the night of 13 to 14 August.',
            'Las luces nocturnas diarias Black Marble de la NASA (VNP46A2, Colección 2): una imagen por noche desde el 19 de enero de 2012, píxeles de 15″ (unos 464 m), radiancia en nW/cm²/sr, corregida por la luz de la luna y otros efectos. El satélite pasa sobre Bolivia hacia la 1–2 de la madrugada, hora local: la imagen del 14 de agosto es la noche del 13 al 14 de agosto.'),
    click: L('Pick a window of dates below, then click anywhere in Bolivia. The chart shows, night by night, the mean light of the pixels in three rings around the point: 1 km, 5 km and 10 km. Earth Engine computes it now. Click a night on the chart to map it.',
             'Elija abajo un periodo de fechas y haga clic en cualquier lugar de Bolivia. El gráfico muestra, noche a noche, la luz media de los píxeles en tres anillos alrededor del punto: 1 km, 5 km y 10 km. Earth Engine lo calcula ahora. Haga clic en una noche del gráfico para verla en el mapa.'),
    startLabel: L('From', 'Desde'),
    lengthLabel: L('For', 'Durante'),
    kindLabel: L('Pixels', 'Píxeles'),
    mapLabel: L('Map', 'Mapa'),
    months: function (n) { return n === 1 ? L('1 month', '1 mes') : n + L(' months', ' meses'); },
    kind: {
      good: L('Good-quality nights only', 'Solo noches de buena calidad'),
      filled: L('Gap-filled', 'Con huecos rellenados')
    },
    kindNote: {
      good: L('A pixel counts on a night only if its retrieval is of good quality (the product’s quality flag 0, persistent lights, or 1, ephemeral lights such as fires); clouds and other poor retrievals are left out. A ring’s night is shown only when at least half of its pixels have a good retrieval, so cloudy nights leave gaps.',
              'Un píxel cuenta en una noche solo si su medición es de buena calidad (la marca de calidad del producto 0, luces persistentes, o 1, luces efímeras como incendios); las nubes y otras mediciones malas quedan fuera. La noche de un anillo se muestra solo si al menos la mitad de sus píxeles tienen una medición buena, así que las noches nubladas dejan huecos.'),
      filled: L('Gap-filled: where a night has no good retrieval, the product repeats the pixel’s latest good one. The lines have few gaps, but a flat stretch may be one old night repeated, not a steady light.',
                'Con huecos rellenados: donde una noche no tiene una medición buena, el producto repite la última medición buena del píxel. Las líneas tienen pocos huecos, pero un tramo plano puede ser una noche antigua repetida, no una luz estable.')
    },
    lengthNote: L('A window cannot run past the latest night: there it starts earlier instead. A longer window takes longer: six months compute in a few seconds, 24 months in about ten.',
                  'Un periodo no puede pasar de la última noche: en ese caso empieza antes. Un periodo más largo tarda más: seis meses se calculan en unos segundos, 24 meses en unos diez.'),
    read: L('A single night is noisy. Clouds (most in the rainy season, December–March), fires (August–October), snow, haze and the angle of view all change it. Read the shape over weeks, compare a night with the nights around it, and trust the 5 and 10 km rings more than the 1 km one.',
            'Una sola noche es ruidosa. Las nubes (sobre todo en la temporada de lluvias, de diciembre a marzo), los incendios (de agosto a octubre), la nieve, la bruma y el ángulo de visión la cambian. Lea la forma a lo largo de semanas, compare una noche con las noches cercanas y confíe más en los anillos de 5 y 10 km que en el de 1 km.'),
    notDataset: L('These images are not one of the NTL4Bolivia datasets: Black Marble is NASA’s own processing of VIIRS, and its values do not match the annual or monthly VIIRS-like values. Only the part of a ring inside Bolivia’s 343 units counts (the large lakes and salt flats outside every unit are left out); nothing else is masked.',
                  'Estas imágenes no son uno de los conjuntos de NTL4Bolivia: Black Marble es el procesamiento propio de VIIRS de la NASA, y sus valores no coinciden con los valores VIIRS-like anuales o mensuales. Solo cuenta la parte de un anillo dentro de las 343 unidades de Bolivia (quedan fuera los grandes lagos y salares que no están en ninguna unidad); nada más se enmascara.'),
    median: function (m) { return L('the median of the nights of ' + m, 'la mediana de las noches de ' + m); },
    mapWhy: L('The map shows one month of the window at a time, the median of its nights, or one night: the median of a longer window would take too long to draw.',
              'El mapa muestra un mes del periodo a la vez, la mediana de sus noches, o una noche: la mediana de un periodo más largo tardaría demasiado en dibujarse.'),
    night: L('the night of', 'la noche del'),
    prev: L('◀ Night', '◀ Noche'),
    next: L('Night ▶', 'Noche ▶'),
    back: L('Month median', 'Mediana del mes'),
    mapNow: L('Map: ', 'Mapa: '),
    noNight: L('No image that night: the map is empty.', 'No hay imagen esa noche: el mapa queda vacío.'),
    legend: L('Night light', 'Luz nocturna'),
    bounds: L('Municipal limits (343 units)', 'Límites municipales (343 unidades)'),
    point: L('Point', 'Punto'),
    ring: function (km) { return km + ' km'; },
    loading: L('Reading the catalog…', 'Leyendo el catálogo…'),
    computing: function (n) { return L('Computing ' + n + ' nights in Earth Engine…', 'Calculando ' + n + ' noches en Earth Engine…'); },
    failed: L('Earth Engine could not compute this window. Try a shorter window, or click again.',
              'Earth Engine no pudo calcular este periodo. Pruebe un periodo más corto o haga clic de nuevo.'),
    outside: L('This point is in none of Bolivia’s 343 units: it is outside Bolivia, or on a lake or salt flat that the municipal limits leave out. Click elsewhere.',
               'Este punto no está en ninguna de las 343 unidades de Bolivia: está fuera de Bolivia, o en un lago o salar que los límites municipales dejan fuera. Haga clic en otro lugar.'),
    inUnit: L('In', 'En'),
    profile: L('its profile on the site', 'su ficha en el sitio'),
    csv: L('Download these nights (CSV)', 'Descargar estas noches (CSV)'),
    chartTitle: L('Mean light in each ring', 'Luz media en cada anillo'),
    counted: function (n, k, km) {
      return L(n + ' nights in the window; ' + k + ' with a value in the ' + km + ' km ring.',
               n + ' noches en el periodo; ' + k + ' con un valor en el anillo de ' + km + ' km.');
    },
    latest: function (d) { return L('Latest night in the catalog: ' + day(d) + '.', 'Última noche en el catálogo: ' + day(d) + '.'); },
    dayLabel: L('Night', 'Noche'),
    howTo: L('Zoom with the + and − buttons or the mouse wheel, drag to pan, and use the search box to find a place.',
             'Acerque con los botones + y − o la rueda del ratón, arrastre para moverse y use el buscador para encontrar un lugar.'),
    sources: L('Sources', 'Fuentes'),
    cite: 'Román, M.O., et al. (2018). NASA’s Black Marble nighttime lights product suite. Remote Sensing of Environment 210, 113–143. doi:10.1016/j.rse.2018.03.017.'
      + L(' Data: VNP46A2 Collection 2, NASA LAADS DAAC, doi:10.5067/VIIRS/VNP46A2.002, in the Earth Engine catalog as NASA/VIIRS/002/VNP46A2. Limits: SDSN Bolivia (2025).',
          ' Datos: VNP46A2 Colección 2, NASA LAADS DAAC, doi:10.5067/VIIRS/VNP46A2.002, en el catálogo de Earth Engine como NASA/VIIRS/002/VNP46A2. Límites: SDSN Bolivia (2025).'),
    apps: L('The NTL4Bolivia apps on the site', 'Las apps de NTL4Bolivia en el sitio'),
    credit: L('App: Carlos Mendez (Nagoya University), after Jeff Howarth’s (Middlebury College) “lights change time neighborhood” app.',
              'App: Carlos Mendez (Universidad de Nagoya), a partir de la app “lights change time neighborhood” de Jeff Howarth (Middlebury College).')
  };

  // ---------------------------------------------------------------------------------------- state
  var COLS = ['ring_1km', 'ring_5km', 'ring_10km'];
  var COVERS = ['cover_1km', 'cover_5km', 'cover_10km'];
  // The window opens on the six months that end with the latest night (set once the catalog has answered).
  var state = {year: null, month: null, months: 6, kind: 'filled', mapMonth: null, night: null, latest: null, dates: [],
               lon: START.lon, lat: START.lat, request: 0};
  var win = function () { return api.window(state.year, state.month, state.months, state.latest); };

  // ---------------------------------------------------------------------------------------- map
  var map = ui.Map();
  map.setOptions('HYBRID');
  map.setControlVisibility({layerList: true, zoomControl: true, mapTypeControl: true, scaleControl: true,
                            fullscreenControl: false, drawingToolsControl: false});
  map.style().set('cursor', 'crosshair');
  map.setCenter(START.lon, START.lat, START.zoom);

  // A square-root stretch, so that dim towns show next to bright cities, up to the other apps' 60 nW/cm²/sr. It
  // starts at 0.5 nW/cm²/sr, about the noise of a night's pixel, which would otherwise tint the whole country; a
  // pixel with no value that night (a cloud) is transparent.
  var vis = {min: Math.sqrt(api.min), max: Math.sqrt(api.max), palette: RAMP};
  var bounds = ee.Image().byte().paint({featureCollection: api.units, color: 1, width: 1});
  // layer 0 is the light (set once the catalog has answered), 1 the limits, 2-4 the rings, 5 the point
  map.layers().set(0, ui.Map.Layer(ee.Image(), {}, T.legend, false));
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

  // Legend: the colour ramp with its square-root ticks (max, the middle of the ramp, min).
  var legend = ui.Panel({style: {position: 'bottom-left', padding: '8px 10px', backgroundColor: BG}});
  legend.add(ui.Label(T.legend + ' (' + api.unit + ')', {color: INK, fontWeight: 'bold', fontSize: '12px',
    fontFamily: FONT, backgroundColor: BG, margin: '0 0 6px 0'}));
  var ramp = ee.Image.pixelLonLat().select('latitude').multiply((vis.max - vis.min) / 100).add(vis.min).visualize(vis);
  var legendRow = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '0'}});
  legendRow.add(ui.Thumbnail({image: ramp, params: {bbox: '0,0,10,100', dimensions: '12x120'},
    style: {padding: '0', margin: '0 6px 0 0', backgroundColor: BG}}));
  var ticks = ui.Panel({style: {backgroundColor: BG, margin: '0'}});
  var tick = function (v, m) { return ui.Label(String(v), {color: INK2, fontSize: '11px', fontFamily: FONT, backgroundColor: BG, margin: m}); };
  ticks.add(tick(api.max, '0 0 37px 0'));
  ticks.add(tick(Math.round(Math.pow((vis.max + vis.min) / 2, 2)), '0 0 37px 0'));
  ticks.add(tick('≤ ' + num(api.min), '0'));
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
  side.add(text(T.title, {color: SAND, size: 24, bold: true, margin: '2px 10px 4px 10px'}));
  side.add(text(T.lead, {color: INK2, size: 12}));
  var latestNote = text(T.loading, {color: INK3, size: 12});
  side.add(latestNote);
  side.add(text(T.click, {size: 13, bg: BG2, padding: '8px 10px', margin: '8px 10px', border: '1px solid ' + LINE}));

  var selStyle = {margin: '0 6px 0 0'};
  var controlRow = function (label, widgets) {
    var p = ui.Panel({layout: ui.Panel.Layout.flow('horizontal'), style: {backgroundColor: BG, margin: '2px 10px'}});
    p.add(text(label, {color: INK3, size: 12, margin: '8px 8px 0 0'}));
    widgets.forEach(function (w) { p.add(w); });
    return p;
  };
  var controls = ui.Panel({style: {backgroundColor: BG, margin: '0', shown: false}});
  side.add(controls);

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
  var countNote = text('', {size: 12, color: INK2, margin: '0 10px 4px 10px'});
  countNote.style().set('shown', false);
  side.add(countNote);
  var csvLink = link(T.csv, SITE, {size: 12, margin: '0 10px 6px 10px'});
  csvLink.style().set('shown', false);
  side.add(csvLink);

  // The map's rows: what the map shows; the month; the previous and next nights, and back to the month's median.
  var mapNote = text('', {size: 12, color: SAND, margin: '8px 10px 2px 10px'});
  side.add(mapNote);
  var mapControls = ui.Panel({style: {backgroundColor: BG, margin: '0', shown: false}});
  side.add(mapControls);
  var btnStyle = {margin: '0 6px 0 0', padding: '0'};
  var prevBtn = ui.Button({label: T.prev, style: btnStyle, onClick: function () { step(-1); }});
  var nextBtn = ui.Button({label: T.next, style: btnStyle, onClick: function () { step(1); }});
  var backBtn = ui.Button({label: T.back, style: btnStyle, onClick: function () { setNight(null); }});

  var kindNote = text(T.kindNote[state.kind], {size: 12, color: INK2});
  side.add(kindNote);
  side.add(text(T.read, {size: 12, color: INK2}));
  side.add(text(T.notDataset, {size: 12, color: INK2}));
  side.add(text(T.howTo, {size: 12, color: INK3}));
  side.add(text(T.sources, {size: 12, color: INK, bold: true, margin: '10px 10px 2px 10px'}));
  side.add(text(T.cite, {size: 11, color: INK3}));
  side.add(link(T.apps, SITE + 'gee-apps/', {size: 11}));
  side.add(text(T.credit, {size: 11, color: INK3, margin: '4px 10px 12px 10px'}));

  ui.root.clear();
  ui.root.add(ui.SplitPanel({firstPanel: side, secondPanel: map}));

  // ---------------------------------------------------------------------------------------- controls
  var yearSelect, monthSelect, lengthSelect, kindSelect;
  function years() {
    var out = [];
    for (var y = Number(state.latest.slice(0, 4)); y >= 2012; y--) { out.push(y); }
    return out;
  }
  // The months of a year that hold nights: the latest year ends at the latest night's month.
  function monthsOf(year) {
    var last = year === Number(state.latest.slice(0, 4)) ? Number(state.latest.slice(5, 7)) : 12;
    var out = [];
    for (var m = 1; m <= last; m++) { out.push({label: MONTHS[m - 1], value: String(m)}); }
    return out;
  }

  // The months of the window, 'YYYY-MM', and a month's name.
  function windowMonths(w) {
    var out = [], last = dayOf(w, w.days - 1).slice(0, 7);
    for (var k = 0; ; k++) {
      var d = new Date(Date.UTC(Number(w.start.slice(0, 4)), Number(w.start.slice(5, 7)) - 1 + k, 1));
      var ym = d.toISOString().slice(0, 7);
      out.push(ym);
      if (ym >= last) { return out; }
    }
  }
  function monthName(ym) {
    var m = MONTHS[Number(ym.slice(5, 7)) - 1], y = ym.slice(0, 4);
    return ES ? m + ' de ' + y : m + ' ' + y;
  }
  // The map's month menu follows the window. The map opens on the window's last month, or the one before if the
  // last is the catalog's latest month, which holds only a few nights yet.
  function resetMapMonths() {
    var ms = windowMonths(win());
    var k = ms.length - 1;
    if (k > 0 && ms[k] === state.latest.slice(0, 7)) { k -= 1; }
    state.mapMonth = ms[k];
    mapMonthSelect.items().reset(ms.slice().reverse().map(function (ym) { return {label: monthName(ym), value: ym}; }));
    mapMonthSelect.setValue(null, false);
    mapMonthSelect.setValue(state.mapMonth, false);
  }

  var mapMonthSelect;
  function makeControls() {
    mapMonthSelect = ui.Select({
      items: [], style: selStyle,
      onChange: function (v) {
        if (!v) { return; }
        state.mapMonth = v;
        state.night = null;
        refreshMap();
      }
    });
    resetMapMonths();
    mapControls.add(controlRow(T.mapLabel, [mapMonthSelect]));
    mapControls.add(controlRow('', [prevBtn, nextBtn, backBtn]));
    mapControls.add(text(T.mapWhy, {size: 11, color: INK3, margin: '2px 10px 4px 10px'}));
    mapControls.style().set('shown', true);

    yearSelect = ui.Select({
      items: years().map(function (y) { return {label: String(y), value: String(y)}; }),
      value: String(state.year), style: selStyle,
      onChange: function (v) {
        if (!v || Number(v) === state.year) { return; }
        state.year = Number(v);
        var items = monthsOf(state.year);
        if (state.month > items.length) { state.month = items.length; }
        monthSelect.items().reset(items);
        // the reset blanks the menu but keeps its old value, so setting the same month again would be ignored
        monthSelect.setValue(null, false);
        monthSelect.setValue(String(state.month), false);
        changed();
      }
    });
    monthSelect = ui.Select({
      items: monthsOf(state.year), value: String(state.month), style: selStyle,
      onChange: function (v) {
        if (!v || Number(v) === state.month) { return; }
        state.month = Number(v);
        changed();
      }
    });
    lengthSelect = ui.Select({
      items: api.lengths.map(function (n) { return {label: T.months(n), value: String(n)}; }),
      value: String(state.months), style: selStyle,
      onChange: function (v) {
        if (!v || Number(v) === state.months) { return; }
        state.months = Number(v);
        changed();
      }
    });
    kindSelect = ui.Select({
      items: [{label: T.kind.good, value: 'good'}, {label: T.kind.filled, value: 'filled'}],
      value: state.kind, style: selStyle,
      onChange: function (v) {
        if (!v || v === state.kind) { return; }
        state.kind = v;
        kindNote.setValue(T.kindNote[v]);
        refreshMap();
        refreshChart();
      }
    });
    controls.add(controlRow(T.startLabel, [monthSelect, yearSelect]));
    controls.add(controlRow(T.lengthLabel, [lengthSelect]));
    controls.add(controlRow(T.kindLabel, [kindSelect]));
    controls.add(text(T.lengthNote, {size: 11, color: INK3, margin: '2px 10px 4px 10px'}));
    controls.style().set('shown', true);
  }

  // A window keeps its length: if it would run past the latest night's month, it starts earlier (and the From
  // menus follow); it starts no earlier than January 2012.
  function fit() {
    var last = Number(state.latest.slice(0, 4)) * 12 + Number(state.latest.slice(5, 7)) - 1;
    var k = state.year * 12 + state.month - 1;
    k = Math.max(Math.min(k, last - (state.months - 1)), 2012 * 12);
    var y = Math.floor(k / 12), m = k % 12 + 1;
    if (y === state.year && m === state.month) { return; }
    state.year = y;
    state.month = m;
    yearSelect.setValue(String(y), false);
    monthSelect.items().reset(monthsOf(y));
    monthSelect.setValue(null, false);
    monthSelect.setValue(String(m), false);
  }

  // A new window: the map goes to its last month's median.
  function changed() {
    fit();
    state.night = null;
    resetMapMonths();
    refreshMap();
    refreshChart();
  }

  // ---------------------------------------------------------------------------------------- behaviour
  function refreshMap() {
    var img, what;
    if (state.night) {
      img = api.nightImage(state.night, state.kind);
      what = T.night + ' ' + day(state.night);
    } else {
      img = api.monthImage(Number(state.mapMonth.slice(0, 4)), Number(state.mapMonth.slice(5, 7)), state.kind, state.latest);
      what = T.median(monthName(state.mapMonth));
    }
    var name = T.legend + ' · ' + what + ' · ' + T.kind[state.kind];
    map.layers().set(0, ui.Map.Layer(img.sqrt(), vis, name, true, 0.75));
    mapNote.setValue(T.mapNow + what + (state.night && state.dates.length && state.dates.indexOf(state.night) < 0 ? '. ' + T.noNight : ''));
  }

  function setNight(date) {
    state.night = date;
    refreshMap();
  }

  // The previous or next night with an image in the window. From a month's median: its last or its first night
  // ('YYYY-MM-32' and 'YYYY-MM-00' sort just after and just before the month's days).
  function step(dir) {
    var ds = state.dates, k;
    var ref = state.night || state.mapMonth + (dir < 0 ? '-32' : '-00');
    if (dir > 0) {
      for (k = 0; k < ds.length; k++) { if (ds[k] > ref) { setNight(ds[k]); return; } }
    } else {
      for (k = ds.length - 1; k >= 0; k--) { if (ds[k] < ref) { setNight(ds[k]); return; } }
    }
  }

  function message(s) {
    chartPanel.clear();
    chartPanel.add(text(s, {size: 12, color: INK3, margin: '24px 10px'}));
  }

  // The chart's rows: one per day of the window (null where the night has no value), x = days from the start.
  function dayOf(w, k) { return new Date(w.t0 + k * 864e5).toISOString().slice(0, 10); }
  function dataTable(w, features) {
    var byDate = {};
    features.forEach(function (f) { byDate[f.properties.date] = f.properties; });
    var rows = [];
    var cell = function (v) { return {v: (v === null || v === undefined) ? null : v}; };
    for (var k = 0; k < w.days; k++) {
      var d = dayOf(w, k), p = byDate[d] || {};
      rows.push({c: [{v: k, f: day(d)}, cell(p[COLS[0]]), cell(p[COLS[1]]), cell(p[COLS[2]])]});
    }
    return {
      cols: [{id: 'day', label: T.dayLabel, type: 'number'},
             {id: 'k1', label: T.ring(1), type: 'number'},
             {id: 'k5', label: T.ring(5), type: 'number'},
             {id: 'k10', label: T.ring(10), type: 'number'}],
      rows: rows
    };
  }

  // Ticks: the first of a month, at most seven (every second, third... month in a long window), with the year on
  // the first tick and wherever it changes; in a one-month window, weekly.
  function axisTicks(w) {
    var out = [];
    if (w.days <= 31) {
      for (var j = 0; j < w.days; j += 7) { var e = dayOf(w, j); out.push({v: j, f: Number(e.slice(8, 10)) + ' ' + MON[Number(e.slice(5, 7)) - 1]}); }
      return out;
    }
    for (var k = 0; k < w.days; k++) { if (dayOf(w, k).slice(8, 10) === '01') { out.push(k); } }
    var every = Math.ceil(out.length / 7), year = null;
    return out.filter(function (k, i) { return i % every === 0; }).map(function (k) {
      var d = dayOf(w, k), y = d.slice(0, 4), f = MON[Number(d.slice(5, 7)) - 1] + (y !== year ? ' ' + y : '');
      year = y;
      return {v: k, f: f};
    });
  }

  function chartOptions(w) {
    var lastDay = dayOf(w, w.days - 1);
    return {
      title: T.chartTitle + ', ' + day(w.start) + ' – ' + day(lastDay) + ' (' + api.unit + ')',
      titleTextStyle: {color: SAND, fontSize: 13, bold: true},
      backgroundColor: {fill: BG},
      chartArea: {left: 46, right: 12, top: 36, bottom: 30, backgroundColor: {fill: BG}},
      colors: RING, lineWidth: 1, pointSize: w.days > 200 ? 2 : 3, interpolateNulls: false,
      legend: {position: 'none'},
      hAxis: {viewWindow: {min: -0.5, max: w.days - 0.5}, ticks: axisTicks(w),
              gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 10}},
      vAxis: {viewWindow: {min: 0}, gridlines: {color: LINE}, baselineColor: LINE, textStyle: {color: INK3, fontSize: 11}},
      height: 260
    };
  }

  function refreshChart() {
    var my = ++state.request;
    var w = win(), kind = state.kind;
    var point = ee.Geometry.Point([state.lon, state.lat]);
    message(T.computing(w.days));
    csvLink.style().set('shown', false);
    countNote.style().set('shown', false);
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
      var t = api.series(w, kind, api.rings(point), COLS, COVERS);
      t.evaluate(function (fc, err2) {
        if (my !== state.request) { return; }
        if (err2 || !fc || !fc.features) { message(T.failed); return; }
        state.dates = fc.features.map(function (f) { return f.properties.date; }).sort();
        chartPanel.clear();
        var chart = ui.Chart(dataTable(w, fc.features), 'LineChart', chartOptions(w));
        // A click on a night maps it.
        chart.onClick(function (x) {
          if (x === null || x === undefined) { return; }
          setNight(dayOf(w, Math.round(Number(x))));
        });
        chartPanel.add(chart);
        var withValue = fc.features.filter(function (f) { var v = f.properties[COLS[2]]; return v !== null && v !== undefined; }).length;
        countNote.setValue(T.counted(w.days, withValue, 10));
        countNote.style().set('shown', true);
        if (state.night) { refreshMap(); }   // the note on a night without an image needs the dates
        var name = 'ntl4bolivia_black_marble_daily_' + kind + '_' + w.start + '_' + w.end + '_rings';
        t.getDownloadURL('CSV', ['date'].concat(COLS).concat(COVERS), name, function (url) {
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

  // Start: ask the catalog for its latest night, then open on the six months that end with it.
  message(T.loading);
  showPoint(ee.Geometry.Point([START.lon, START.lat]));
  api.latest().evaluate(function (latest, err) {
    if (err || !latest) { message(T.failed); return; }
    state.latest = latest;
    var y = Number(latest.slice(0, 4)), m = Number(latest.slice(5, 7)) - (state.months - 1);
    while (m < 1) { m += 12; y -= 1; }
    state.year = y;
    state.month = m;
    latestNote.setValue(T.latest(latest));
    makeControls();
    refreshMap();
    map.onClick(function (coords) { choose(coords.lon, coords.lat); });
    choose(START.lon, START.lat);
  });
}
