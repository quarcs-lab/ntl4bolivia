// "Open in GeoLibre": a GeoLibre project (https://geolibre.app, the open-source GIS in the browser) per dataset and
// evaluated statistic (the plain mean, ntl_mean, and the PW mean, ntl_pw: the two the wide maps carry), written to
// public/geolibre/<dataset id>.<mean|pw>.geolibre.json (and .es.geolibre.json).
// The site opens one with https://web.geolibre.app/?url=<encoded project URL>&welcome=0.
//
// Each project loads the dataset's wide GeoJSON download (maps/<stem>_wide.geojson: one feature per municipality,
// a property per statistic and year), fetched by GeoLibre from the website, as two layers of the statistic inside era 2
// (VIIRS-like 2013 | 2024, DMSP-like 2014 | 2024) opened side by side with GeoLibre's swipe. Never across a
// seam: in the original datasets that would compare two instruments.
//
// The classes are the Explorer's (src/lib/scales.ts, seqScale at the municipal level): 9 classes equal in
// t = ln(1 + x/ε) between p0.5 and p99.5 of all 33 years, the NIGHT palette, and 0 ("observed dark") in its
// own colour. GeoLibre draws a graduated layer from the stops stored in the project, which are class lower
// bounds; restyling in GeoLibre's Style panel replaces them with its own schemes.
// The project format follows geo4bolivia/site/geolibre.mjs (GeoLibre project version 0.2.0).
//
// Run after `npm run data`:  node scripts/geolibre.mjs
// Base URL: GEOLIBRE_SITE, or SITE_URL + SITE_BASE, default https://quarcs-lab.github.io/ntl4bolivia/

import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE_DIR = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const PUB = resolve(SITE_DIR, 'public');
const OUT = resolve(PUB, 'geolibre');
const read = (p) => JSON.parse(readFileSync(p, 'utf8'));
const fail = (msg) => { console.error(`geolibre: FAIL ${msg}`); process.exit(1); };

const slash = (s) => (s.endsWith('/') ? s : `${s}/`);
const SITE = slash(process.env.GEOLIBRE_SITE
  || `${(process.env.SITE_URL || 'https://quarcs-lab.github.io').replace(/\/$/, '')}${slash(process.env.SITE_BASE || '/ntl4bolivia/')}`);

export const GEOLIBRE_APP = 'https://web.geolibre.app/';
/** The two statistics with a project: one per family. */
export const STATS = { mean: 'ntl_mean', pw: 'ntl_pw' };
export const projectPath = (ds, fam, lang = 'en') => `geolibre/${ds}.${fam}${lang === 'en' ? '' : `.${lang}`}.geolibre.json`;
export const openUrl = (site, ds, fam, lang = 'en') => `${GEOLIBRE_APP}?url=${encodeURIComponent(slash(site) + projectPath(ds, fam, lang))}&welcome=0`;

const PROJECT_VERSION = '0.2.0';
const YEARS = { 'viirs-like': [2013, 2024], 'dmsp-like': [2014, 2024] };   // inside era 2
const TEXT = {
  en: { dept: 'Department', id: 'INE code', abstract: (u, y0, y1) => `One feature per municipality and a property per variable and year (<variable>_<year>), units ${u}. Shown: ${y0} and ${y1}, one era, so the two years are comparable. Classes as on NTL4Bolivia: 9 classes equal in ln(1 + x/ε) between the 0.5th and 99.5th percentiles of all 33 years; 0 = observed dark. Restyle any column in the Style panel.` },
  es: { dept: 'Departamento', id: 'Código INE', abstract: (u, y0, y1) => `Una entidad por municipio y una propiedad por variable y año (<variable>_<año>), unidades ${u}. Se muestran ${y0} y ${y1}, de una misma era, comparables entre sí. Clases como en NTL4Bolivia: 9 clases iguales en ln(1 + x/ε) entre los percentiles 0,5 y 99,5 de los 33 años; 0 = oscuridad observada. Cambie el estilo de cualquier columna en el panel Estilo.` },
};

// ---------------------------------------------------------------- inputs
const meta = read(resolve(PUB, 'app-data/v3/meta.json'));
const catalog = read(resolve(PUB, 'data/catalog.json'));
const paletteTs = readFileSync(resolve(SITE_DIR, 'src/lib/palette.ts'), 'utf8');
const NIGHT = JSON.parse(paletteTs.match(/export const NIGHT = (\[[^\]]+\])/)[1].replace(/'/g, '"'));
const DARK0 = paletteTs.match(/export const DARK0 = '(#[0-9a-f]{6})'/)[1];
if (NIGHT.length !== 9) fail(`NIGHT has ${NIGHT.length} colours, expected 9`);

// ---------------------------------------------------------------- the Explorer's classes (src/lib/scales.ts)
function classBreaks(eps, max, min) {
  const t = (x) => Math.log1p(x / eps), inv = (u) => eps * Math.expm1(u);
  const tmin = t(Math.max(0, min)), tmax = t(max), n = NIGHT.length;
  return Array.from({ length: n - 1 }, (_, i) => inv(tmin + ((tmax - tmin) * (i + 1)) / n));
}
const sig = (x) => Number(x.toPrecision(4));

// GeoLibre stops are class lower bounds: [0 → observed dark], [smallest positive value → NIGHT[0]], [break i → NIGHT[i+1]]
function stopsFor(values, breaks) {
  const stops = [];
  if (values.some((v) => v === 0)) stops.push({ value: 0, color: DARK0 });
  const minPos = Math.min(...values.filter((v) => v > 0));
  if (Number.isFinite(minPos) && minPos < breaks[0]) stops.push({ value: sig(minPos * 0.999), color: NIGHT[0] });
  breaks.forEach((b, i) => stops.push({ value: sig(b), color: NIGHT[i + 1] }));
  return stops.filter((s, i) => i === 0 || s.value > stops[i - 1].value);   // strictly ascending, as MapLibre needs
}

const bboxOf = (features) => {
  const b = [Infinity, Infinity, -Infinity, -Infinity];
  const walk = (c) => {
    if (typeof c[0] === 'number') { b[0] = Math.min(b[0], c[0]); b[1] = Math.min(b[1], c[1]); b[2] = Math.max(b[2], c[0]); b[3] = Math.max(b[3], c[1]); return; }
    c.forEach(walk);
  };
  features.forEach((f) => f.geometry && walk(f.geometry.coordinates));
  return b.map((x) => Number(x.toFixed(4)));
};
const decimalsFor = (p995) => (p995 >= 1000 ? 0 : p995 >= 10 ? 1 : p995 >= 1 ? 2 : 4);

// ---------------------------------------------------------------- one project
function project({ ds, fam, lang, geojson, dataUrl }) {
  const D = meta.datasets[ds], st = STATS[fam], ser = meta.series[D.series], vm = D.vars[st], m = meta.stats[st];
  if (!vm || !m) fail(`${ds}: ${st} is not in meta.json`);
  const v = vm.col;   // the column in the dataset's files (reharmonized: ntl_mean_rh, ntl_pw_rh)
  const S = { years: YEARS[D.series], name: `${ser.label}, ${D.kind}`, source: ser.source };
  if (m.scale !== 'log') fail(`${st}: only log statistics are written (scale ${m.scale})`);
  const eps = vm.eps ?? vm.eps_auto;
  if (!(eps > 0) || !(vm.p995 > 0)) fail(`${ds} ${v}: eps ${eps}, p995 ${vm.p995}`);
  const [y0, y1] = S.years;
  const cols = S.years.map((y) => `${v}_${y}`);
  for (const c of cols) if (!geojson.features.some((f) => typeof f.properties[c] === 'number')) fail(`${ds}: no values of ${c} in the wide GeoJSON`);
  const values = cols.flatMap((c) => geojson.features.map((f) => f.properties[c]).filter((x) => typeof x === 'number'));
  const stops = stopsFor(values, classBreaks(eps, vm.p995, vm.p005 ?? 0));
  const T = TEXT[lang], name = m[lang].name, units = vm.units.replace(/\s*\(.*\)$/, '');
  const bbox = bboxOf(geojson.features);
  const pageUrl = `${SITE}${lang === 'en' ? '' : `${lang}/`}data/${ds}/`;
  const layer = (year) => {
    const column = `${v}_${year}`;
    return {
      id: `${ds}-${st}-${year}`,
      name: `${S.name} · ${name}, ${year}`,
      type: 'geojson',
      source: { type: 'geojson', data: dataUrl },
      visible: true,
      opacity: 1,
      metadata: {},
      style: {
        fillColor: NIGHT[4], fillOpacity: 0.9, strokeColor: '#071417', strokeWidth: 0.3, strokeOpacity: 0.7,
        vectorStyleMode: 'graduated', vectorStyleProperty: column, vectorStyleClassCount: stops.length,
        vectorStyleColorRamp: 'inferno', vectorStyleClassificationScheme: 'geometric-interval',
        vectorStyleStops: stops, vectorStyleExpression: '',
      },
      popup: {
        click: true, hover: true, titleField: 'mun_name', showFeatureId: false,
        fields: [
          { field: 'dept', label: T.dept },
          { field: column, label: `${name}, ${year}`, kind: 'number', format: { decimals: decimalsFor(vm.p995) }, hover: true },
          { field: 'ine_mun_id', label: T.id },
        ],
      },
      descriptiveMetadata: {
        title: `NTL4Bolivia · ${S.name} · ${name}`,
        abstract: T.abstract(units, y0, y1),
        license: 'CC BY 4.0',
        attribution: `NTL4Bolivia (QuaRCS-lab); light data: ${S.source}`,
        links: [{ href: pageUrl }],
      },
    };
  };
  const layers = S.years.map(layer);
  return {
    version: PROJECT_VERSION,
    name: `${S.name} · ${name} · NTL4Bolivia`,
    mapView: { center: [Number(((bbox[0] + bbox[2]) / 2).toFixed(4)), Number(((bbox[1] + bbox[3]) / 2).toFixed(4))], zoom: 5, bearing: 0, pitch: 0, bbox },
    layers,
    selectedLayerId: layers.at(-1).id,
    legend: { title: `${name} (${units}), ${y0} | ${y1}`, groupByLayer: false, order: [], overrides: {}, panelVisible: true, panelPosition: 'bottom-right' },
    // GeoLibre's swipe: the earlier year on the left. A project's plugin block replaces the active plugins,
    // so it lists the ones GeoLibre activates by default (layer control, deck.gl, effects) as well
    plugins: {
      manifestUrls: [],
      activePluginIds: ['maplibre-layer-control', 'maplibre-deckgl-viz', 'maplibre-atmosphere-effects', 'maplibre-gl-swipe'],
      mapControlPositions: { 'maplibre-gl-swipe': 'top-left' },
      settings: { 'maplibre-gl-swipe': { orientation: 'vertical', position: 50, collapsed: false, active: true,
        leftLayers: [layers[0].id], rightLayers: [layers[1].id], isDragging: false } },
    },
  };
}

// ---------------------------------------------------------------- write
rmSync(OUT, { recursive: true, force: true });   // no 1.0 project lingers
mkdirSync(OUT, { recursive: true });
let n = 0;
for (const ds of meta.order) {
  const entry = catalog.files.find((f) => f.path === `${ds}/maps/${meta.datasets[ds].stem}_wide.geojson`);
  if (!entry) fail(`${ds}: no wide GeoJSON in catalog.json`);
  const geojson = read(resolve(PUB, 'data', entry.path));
  if (geojson.features.length !== 343) fail(`${entry.path}: ${geojson.features.length} features, expected 343`);
  if (!geojson.features.every((f) => typeof f.properties.ine_mun_id === 'string' && f.properties.ine_mun_id.length === 6)) fail(`${entry.path}: ine_mun_id is not 6-digit text`);
  const dataUrl = `${SITE}data/${entry.path}`;
  for (const fam of Object.keys(STATS)) for (const lang of ['en', 'es']) {
    writeFileSync(resolve(PUB, projectPath(ds, fam, lang)), `${JSON.stringify(project({ ds, fam, lang, geojson, dataUrl }), null, 1)}\n`);
    n += 1;
  }
}
console.log(`geolibre: ${n} projects in public/geolibre/ (data from ${SITE}data/)`);
