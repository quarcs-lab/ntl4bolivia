// The citations (src/lib/cite.ts): the home page's project citation is the repository README's, word for word, and the
// DOI is read off the end of each dataset's citation (as build_data.py writes it into meta.json).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const C = await import('../../src/lib/cite.ts');
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

test('the home page citation is the README citation (the quoted block of "License and citation")', () => {
  const readme = readFileSync(join(ROOT, 'README.md'), 'utf8');
  const block = readme.split('## License and citation')[1].split('\n').filter((l) => l.startsWith('> ')).map((l) => l.slice(2)).join(' ');
  const quoted = block.replace(/\*/g, '');
  const m = quoted.match(/\[data set, version ([\d.]+)\]\. Nagoya University\. https:\/\/doi\.org\/(\S+)$/);
  assert.ok(m, `the README citation has a version and a DOI: ${quoted}`);
  assert.equal(C.projectApa({ version: m[1], doi: m[2] }), quoted);
});

test('the DOI is the end of a dataset citation; the BibTeX entry carries the version and the DOI', () => {
  const d = { id: 'viirs-like-original', version: '2.2', cite: 'Mendez, C. (2026). Title [data set `viirs-like-original`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719' };
  assert.equal(C.doiOf(d), '10.5281/zenodo.24919719');
  assert.equal(C.doiOf({ ...d, cite: 'no DOI here' }), '');
  const bib = C.projectBibtex({ version: '2.2', doi: '10.5281/zenodo.24919719' });
  assert.match(bib, /^@misc\{mendez2026_ntl4bolivia,/);
  assert.match(bib, /note\s+= \{Data set, version 2\.2\. License CC BY 4\.0\}/);
  assert.match(bib, /doi\s+= \{10\.5281\/zenodo\.24919719\}\n\}$/);
});
