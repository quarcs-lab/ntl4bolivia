// NTL4Bolivia: boundary geometry for the web and for the "wide, ready to map" downloads.
//
// Input: datasets/_shared/boundaries/bolivia343.geojson (geo_id, name; SDSN Bolivia 2025), joined on
// geo_id with datasets/_shared/units.csv for ine_mun_id (6-digit text) and dept. Output:
//   public/app-data/v3/geo.topojson   objects mun (343), dept (9), nation (1); simplified for the
//                                     map, topology kept, so neighbouring units still share edges
//   .cache/geo/mun_medium.geojson     a lighter, still faithful geometry for the wide GeoJSON and
//                                     Shapefile downloads (the full-resolution geometry ships in
//                                     the GeoPackage and the boundary files)
// mapshaper simplifies arcs, not polygons, so shared borders stay shared (no slivers or gaps).
import { execFileSync } from 'node:child_process';
import { mkdirSync, statSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = resolve(SITE, '..');
const SRC = resolve(ROOT, 'datasets/_shared/boundaries/bolivia343.geojson');
const UNITS = resolve(ROOT, 'datasets/_shared/units.csv');
const APP = resolve(SITE, 'public/app-data/v3');
const CACHE = resolve(SITE, '.cache/geo');
const BIN = resolve(SITE, 'node_modules/.bin/mapshaper');
mkdirSync(APP, { recursive: true });
mkdirSync(CACHE, { recursive: true });

const ms = (args) => execFileSync(BIN, args, { stdio: ['ignore', 'pipe', 'pipe'] }).toString();
const FIELDS = 'geo_id,ine_mun_id,name,dept';
const JOIN = ['-join', UNITS, 'keys=geo_id,geo_id', 'fields=ine_mun_id,dept', 'string-fields=geo_id,ine_mun_id', 'unmatched', 'unjoined'];

// The join must match all 343 units, both ways.
const units = readFileSync(UNITS, 'utf8').trim().split('\n').slice(1).map((l) => l.split(',')[0]);
const src = JSON.parse(readFileSync(SRC, 'utf8'));
const ids = src.features.map((f) => f.properties.geo_id);
const missing = units.filter((g) => !ids.includes(g)), extra = ids.filter((g) => !units.includes(g));
if (units.length !== 343 || ids.length !== 343 || missing.length || extra.length)
  throw new Error(`boundaries and units.csv do not join: ${units.length} units, ${ids.length} features, missing ${missing.slice(0, 3)}, extra ${extra.slice(0, 3)}`);

// 1. Web topology: ~7% of the vertices, with department and national outlines dissolved from it.
const topo = resolve(APP, 'geo.topojson');
ms(['-i', SRC, 'name=mun', 'string-fields=geo_id', ...JOIN,
    '-filter-fields', FIELDS,
    '-simplify', '7%', 'weighted', 'keep-shapes',
    '-dissolve', 'dept', '+', 'name=dept', 'target=mun',
    '-dissolve', '+', 'name=nation', 'target=mun',
    '-o', topo, 'format=topojson', 'quantization=100000', 'target=mun,dept,nation']);

// 2. Medium geometry for the wide downloads: ~25% of the vertices.
const medium = resolve(CACHE, 'mun_medium.geojson');
ms(['-i', SRC, 'name=mun', 'string-fields=geo_id', ...JOIN,
    '-filter-fields', FIELDS,
    '-simplify', '25%', 'weighted', 'keep-shapes',
    '-o', medium, 'format=geojson', 'precision=0.00001']);

// Checks: 343 units, every one joined, ine_mun_id kept as 6-digit text, 9 departments, 1 nation.
const t = JSON.parse(readFileSync(topo, 'utf8'));
const mun = t.objects.mun.geometries;
const bad = mun.filter((g) => typeof g.properties.ine_mun_id !== 'string' || !/^\d{6}$/.test(g.properties.ine_mun_id) || !g.properties.dept);
if (mun.length !== 343) throw new Error(`geo.topojson: ${mun.length} units, expected 343`);
if (bad.length) throw new Error(`geo.topojson: ${bad.length} units without a 6-digit text ine_mun_id or a department`);
if (t.objects.dept.geometries.length !== 9) throw new Error('geo.topojson: expected 9 departments');
if (t.objects.nation.geometries.length !== 1) throw new Error('geo.topojson: expected 1 nation');
const m = JSON.parse(readFileSync(medium, 'utf8'));
if (m.features.length !== 343 || m.features.some((f) => !/^\d{6}$/.test(String(f.properties.ine_mun_id))))
  throw new Error('mun_medium.geojson: expected 343 joined features');

const verts = (gj) => {
  let n = 0;
  const walk = (c) => (typeof c[0] === 'number' ? n++ : c.forEach(walk));
  gj.features.forEach((f) => walk(f.geometry.coordinates));
  return n;
};
const kb = (p) => (statSync(p).size / 1024).toFixed(0) + ' KB';
console.log(`geo.topojson ${kb(topo)} (arcs ${t.arcs.length}); mun_medium.geojson ${kb(medium)}, ${verts(m).toLocaleString()} vertices`);
writeFileSync(resolve(CACHE, 'geo.ok'), new Date().toISOString());
