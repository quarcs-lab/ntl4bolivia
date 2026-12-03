// Copy the web data the preview needs next to the built page (relative paths, no external fetch).
import { cpSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const APP = resolve(SITE, 'public/app-data/v1'), OUT = resolve(SITE, 'artifact/dist/app-data/v1');
mkdirSync(OUT, { recursive: true });
for (const f of ['meta.json', 'geo.topojson', 'story.json', 'bench.json']) cpSync(resolve(APP, f), resolve(OUT, f));
for (const ds of ['viirs', 'dmsp']) { mkdirSync(resolve(OUT, ds), { recursive: true }); for (const f of ['core.json', 'agg.json', 'bands.json', 'anomalies.json', 'fitness.json']) cpSync(resolve(APP, ds, f), resolve(OUT, ds, f)); cpSync(resolve(APP, ds, 'var'), resolve(OUT, ds, 'var'), { recursive: true }); }
const units = Object.fromEntries(readdirSync(resolve(APP, 'unit')).map((f) => [f.replace('.json', ''), JSON.parse(readFileSync(resolve(APP, 'unit', f), 'utf8'))]));
writeFileSync(resolve(OUT, 'units.json'), JSON.stringify(units));
cpSync(resolve(SITE, 'public/data/catalog.json'), resolve(OUT, 'catalog.json'));
// the satellite frames (hero time-lapse and the Explorer's image layer), at ./imagery/ next to the page
cpSync(resolve(SITE, 'public/imagery'), resolve(SITE, 'artifact/dist/imagery'), { recursive: true });
// the glossary, parsed from both PRIMERs the same way the site does it
const { mergeGlossary, primerRows } = await import('../src/lib/glossary.ts');
const primer = (ds) => readFileSync(resolve(SITE, '..', `ntl-popweighted-bolivia-adm3-${ds}`, 'PRIMER.md'), 'utf8');
writeFileSync(resolve(OUT, 'glossary.json'), JSON.stringify(mergeGlossary({ 'viirs-like': primerRows(primer('viirs-like')), 'dmsp-like': primerRows(primer('dmsp-like')) })));
console.log('packed', Object.keys(units).length, 'units');
