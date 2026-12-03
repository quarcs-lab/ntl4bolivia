// NTL4Bolivia — boundary geometry for the web and for the "wide, ready to map" downloads.
//
// Input: the 343-unit boundary GeoJSON delivered by the VIIRS-like pipeline (byte-identical to the
// DMSP-like copy; build_data.py asserts it). Output:
//   public/app-data/v1/geo.topojson   objects mun (343), dept (9), nation (1); simplified for the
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
const SRC = resolve(ROOT, 'ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_boundaries.geojson');
const APP = resolve(SITE, 'public/app-data/v1');
const CACHE = resolve(SITE, '.cache/geo');
const BIN = resolve(SITE, 'node_modules/.bin/mapshaper');
mkdirSync(APP, { recursive: true });
mkdirSync(CACHE, { recursive: true });

const ms = (args) => execFileSync(BIN, args, { stdio: ['ignore', 'pipe', 'pipe'] }).toString();
const FIELDS = 'geo_id,ine_mun_id,name,dept';

// 1. Web topology: ~7% of the vertices, with department and national outlines dissolved from it.
const topo = resolve(APP, 'geo.topojson');
ms(['-i', SRC, 'name=mun', 'string-fields=ine_mun_id,geo_id',
    '-filter-fields', FIELDS,
    '-simplify', '7%', 'weighted', 'keep-shapes',
    '-dissolve', 'dept', '+', 'name=dept', 'target=mun',
    '-dissolve', '+', 'name=nation', 'target=mun',
    '-o', topo, 'format=topojson', 'quantization=100000', 'target=*']);

// 2. Medium geometry for the wide downloads: ~25% of the vertices.
const medium = resolve(CACHE, 'mun_medium.geojson');
ms(['-i', SRC, 'name=mun', 'string-fields=ine_mun_id,geo_id',
    '-filter-fields', FIELDS,
    '-simplify', '25%', 'weighted', 'keep-shapes',
    '-o', medium, 'format=geojson', 'precision=0.00001']);

// Checks: 343 units, ine_mun_id kept as 6-digit text, 9 departments, 1 nation.
const t = JSON.parse(readFileSync(topo, 'utf8'));
const mun = t.objects.mun.geometries;
const bad = mun.filter((g) => !/^\d{6}$/.test(String(g.properties.ine_mun_id)) || typeof g.properties.ine_mun_id !== 'string');
if (mun.length !== 343) throw new Error(`geo.topojson: ${mun.length} units, expected 343`);
if (bad.length) throw new Error(`geo.topojson: ${bad.length} ine_mun_id values lost their text form`);
if (t.objects.dept.geometries.length !== 9) throw new Error('geo.topojson: expected 9 departments');
if (t.objects.nation.geometries.length !== 1) throw new Error('geo.topojson: expected 1 nation');
const m = JSON.parse(readFileSync(medium, 'utf8'));
if (m.features.length !== 343) throw new Error('mun_medium.geojson: expected 343 features');

const verts = (gj) => {
  let n = 0;
  const walk = (c) => (typeof c[0] === 'number' ? n++ : c.forEach(walk));
  gj.features.forEach((f) => walk(f.geometry.coordinates));
  return n;
};
const kb = (p) => (statSync(p).size / 1024).toFixed(0) + ' KB';
console.log(`geo.topojson ${kb(topo)} (arcs ${t.arcs.length}); mun_medium.geojson ${kb(medium)}, ${verts(m).toLocaleString()} vertices`);
writeFileSync(resolve(CACHE, 'geo.ok'), new Date().toISOString());
