// The data dictionary's helpers (src/lib/dictionary.ts) on small stubs; the build's own checks (build_dictionary.py)
// cover the real files.
import { test } from 'node:test';
import assert from 'node:assert/strict';

const D = await import('../../src/lib/dictionary.ts');

const txt = (name, plain = '', caveat = '') => ({ name, plain, caveat });
const facts = (o = {}) => ({ family: 'area', kind: 'level', view: '', scale: 'log', unit: 'bright', evaluated: false, menu: false, why: '',
  rh: 'scaled', years: [1992, 2024], source: 'local', threshold: '', limit: 'x', ...o });
const E = (v, o = {}) => ({ v, pos: 1, type: 'float', fmt: '%9.0g', units: '', vl: [], label: '', def: '', g: 'level', key: v, since: '1.0',
  en: txt(v), es: txt(v), ...o });
const PARTS = { ntl: { en: 'night-time light', es: 'luz nocturna' }, pw: { en: 'population-weighted', es: 'ponderado por población' },
  gini: { en: 'Gini coefficient', es: 'coeficiente de Gini' }, lit: { en: 'lit pixels only', es: 'solo píxeles iluminados' } };

test('a name decodes part by part; an unknown part is null', () => {
  assert.deepEqual(D.decode('ntl_pw_gini_lit', PARTS, 'en').map((p) => p.means),
    ['night-time light', 'population-weighted', 'Gini coefficient', 'lit pixels only']);
  assert.equal(D.decode('ntl_pw', PARTS, 'es')[1].means, 'ponderado por población');
  assert.equal(D.decode('ntl_zzz', PARTS, 'en')[1].means, null);
});

test('search ignores accents and case, and needs every word', () => {
  const e = E('ntl_pw_gini', { en: txt('Gini of light among people', 'The Gini coefficient'), es: txt('Gini de la luz entre la gente', 'Índice'), g: 'ineq_people' });
  assert.ok(D.matches(e, 'GINI people', 'en'));
  assert.ok(D.matches(e, 'indice', 'es'));
  assert.ok(D.matches(e, 'pw gini', 'en'));        // the name's parts, as words
  assert.ok(!D.matches(e, 'gini theil', 'en'));
  assert.ok(D.matches(e, '  ', 'en'));
  assert.ok(!D.matches(e, 'poblacion gini', 'es'));
  assert.ok(D.matches(e, 'poblacion gini', 'es', PARTS));  // the meaning of the part pw
});

test('the filters: start here, the menu, evaluated, inequality, new in the release', () => {
  const mean = E('ntl_mean_rh', { stat: 'ntl_mean', role: 'value', x: facts({ evaluated: true, menu: true }) });
  const lo = E('ntl_mean_rh_lo', { stat: 'ntl_mean', role: 'lo', x: facts({ evaluated: true, menu: true }), g: 'rh' });
  const gini = E('ntl_pw_gini_rh', { stat: 'ntl_pw_gini', role: 'value', x: facts({ menu: true }), g: 'ineq_people', since: '2.2' });
  const flag = E('flag_fire', { g: 'flags', since: '2.1' });
  const all = [mean, lo, gini, flag];
  const sel = (f) => D.select(all, '', f, 'en', ['ntl_mean', 'ntl_pw'], '2.2').map((e) => e.v);
  assert.deepEqual(sel(['start']), ['ntl_mean_rh']);                 // the statistic's own column, not its interval
  assert.deepEqual(sel(['menu']), ['ntl_mean_rh', 'ntl_pw_gini_rh']);
  assert.deepEqual(sel(['evaluated']), ['ntl_mean_rh']);
  assert.deepEqual(sel(['inequality']), ['ntl_pw_gini_rh']);
  assert.deepEqual(sel(['new']), ['ntl_pw_gini_rh']);
  assert.deepEqual(sel(['menu', 'inequality']), ['ntl_pw_gini_rh']);  // filters combine with AND
});

test('groups keep their order and each group its file order', () => {
  const groups = [{ id: 'id' }, { id: 'level' }, { id: 'ineq_people', parent: 'inequality' }];
  const g = D.grouped([E('b', { g: 'level', pos: 5 }), E('a', { g: 'id', pos: 9 }), E('c', { g: 'level', pos: 2 })], groups);
  assert.deepEqual(g.map((x) => [x.group.id, x.entries.map((e) => e.v)]), [['id', ['a']], ['level', ['c', 'b']]]);
});

test('a unit\'s column: one value if constant, else a value per period', () => {
  assert.equal(D.at('El Alto', 7), 'El Alto');
  assert.equal(D.at([1, 2, 3], 2), 3);
  assert.equal(D.at([1, 2], 5), null);
  assert.equal(D.at(undefined, 0), null);
  assert.equal(D.codeLabel(E('era', { type: 'integer', vl: [[1, 'era 1'], [2, 'era 2']] }), 2), 'era 2');
});

test('histogram: bars scaled to the tallest, a log grid, the example\'s bin', () => {
  const d = { q: {}, c: { 2024: [0, 4, 2, 1] }, h: { lo: -2, hi: 2, log: true } };
  const h = D.histogram(d, '2024', 400, 100, 1, 0);
  assert.equal(h.bars.length, 4);
  assert.equal(h.bars[1].h, 100);
  assert.equal(h.bars[2].h, 50);
  assert.equal(h.bars[0].h, 0);
  assert.equal(h.bars[1].from, 0.1);                 // 10^-1
  assert.equal(h.bars[2].from, 1);
  assert.equal(h.mark, 2);                            // log10(1) = 0: the third bin
  assert.equal(D.histogram(d, '2024', 400, 100, 0).mark, -1);  // a zero is off a log grid
  assert.equal(D.histogram(d, '2024', 400, 100, 1e6).mark, 3); // past the top: the last bin
  const c = { q: {}, c: { 2024: [300, 43] }, codes: [0, 1] };
  assert.equal(D.histogram(c, '2024', 100, 10, 1).mark, 1);
});

test('the view as CSV quotes what it must', () => {
  const e = E('mun_name', { type: 'string', en: txt('Name', 'The unit’s name, "in Spanish"'), def: 'a, b' });
  const csv = D.toCsv('viirs-like-original', 'panel', [e], 'en');
  const [head, row] = csv.trim().split('\r\n');
  assert.ok(head.startsWith('dataset,file,position,variable'));
  assert.ok(row.includes('"The unit’s name, ""in Spanish"""'));
  assert.ok(row.includes('"a, b"'));
});

test('the address: defaults left out, unknown values ignored', () => {
  assert.equal(D.stateQuery({ ds: 'viirs-like-original', file: 'panel', v: null }, 'viirs-like-original'), '');
  assert.equal(D.stateQuery({ ds: 'dmsp-like-original', file: 'aggregates', v: 'ntl_sum' }, 'viirs-like-original'),
    '?ds=dmsp-like-original&file=aggregates&v=ntl_sum');
  const ids = ['viirs-like-original', 'dmsp-like-original'];
  assert.deepEqual(D.parseQuery('?ds=nope&file=x&v=era', ids, ids[0]), { ds: ids[0], file: 'panel', v: 'era' });
  assert.deepEqual(D.parseQuery('?ds=dmsp-like-original&file=across', ids, ids[0]), { ds: ids[1], file: 'across', v: null });
});

test('the server renders what a closed row shows, in one language', () => {
  const e = E('ntl_mean', { def: 'long', label: 'Label', en: txt('Mean', 'plain'), es: txt('Media', 'simple'), x: facts({ why: 'reason', menu: true }), rel: ['x'] });
  const s = D.slim(e, 'es');
  assert.equal(s.def, '');
  assert.equal(s.en.name, '');
  assert.equal(s.es.name, 'Media');
  assert.equal(s.es.plain, '');
  assert.deepEqual(s.x, { evaluated: false, menu: true });
  assert.equal(s.rel, undefined);
});
