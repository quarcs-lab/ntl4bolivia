// The year rules behind every caveat: eras, seams, partial years, the 2017 step, change windows.
// Run: npm test   (Node >= 23 strips the TypeScript types of src/lib/eras.ts on import)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  DATASETS, SERIES_KEYS, DEFAULT_DS, ERAS, SEAM, YEARS, eraOf, sameEra, isPartial, crossesStep, eraRange, defaultWindow, changeWindow,
  badges, seriesOf, kindOf, isRH, dsOf, twinOf, rhOf, originalOf, isDataset, isSeries, DEFAULT_STAT, EVALUATED, HEADLINE,
} from '../../src/lib/eras.ts';

const ALL = DATASETS;
const ORIG = DATASETS.filter((d) => !isRH(d)), RH = DATASETS.filter(isRH);
const reg = readFileSync(new URL('../../../pipelines/registry.py', import.meta.url), 'utf8');

test('four datasets in the registry order; the default is viirs-like-original and ntl_mean', () => {
  // pipelines/registry.py: original before reharmonized, dmsp-like before viirs-like
  assert.match(reg, /for kind in KINDS:\s+for s in \('dmsp-like', 'viirs-like'\):/);
  assert.match(reg, /KINDS = \('original', 'reharmonized'\)/);
  assert.deepEqual(DATASETS, ['dmsp-like-original', 'viirs-like-original', 'dmsp-like-reharmonized', 'viirs-like-reharmonized']);
  assert.equal(DEFAULT_DS, 'viirs-like-original');
  assert.equal(DEFAULT_STAT, 'ntl_mean');
  assert.match(reg, /DEFAULT_STAT = 'ntl_mean'/);
  assert.deepEqual(EVALUATED, ['ntl_mean', 'ntl_pw']);
  assert.deepEqual(HEADLINE, { mean: 'ntl_mean', pw: 'ntl_pw' });
  assert.ok(isDataset(DEFAULT_DS) && !isDataset('viirs-like') && isSeries('dmsp-like') && !isSeries(DEFAULT_DS));
  // the 1.0 ids are not datasets any more; neither are near misses (no prefix or substring parsing)
  for (const x of ['viirs-like-original-mean', 'dmsp-like-reharmonized-pw', 'viirs-like-reharmonized-x', 'reharmonized', '', undefined, null])
    assert.ok(!isDataset(x), String(x));
  assert.throws(() => seriesOf('viirs-like-original-mean'));
  assert.throws(() => kindOf('xviirs-like-reharmonized'));
});

test('the eras and seams match the registry (VIIRS-like 2011 | 2012, DMSP-like 2013 | 2014)', () => {
  for (const s of SERIES_KEYS) {
    const blk = reg.split(`key='${s}'`)[1].split('Series(')[0];
    const [, a, b, c, d] = blk.match(/era1=\((\d+), (\d+)\), era2=\((\d+), (\d+)\)/).map(Number);
    assert.deepEqual(ERAS[s], [[a, b], [c, d]]);
    const [, s0, s1] = blk.match(/seam=\((\d+), (\d+)\)/).map(Number);
    assert.deepEqual(SEAM[s], [s0, s1]);
  }
  assert.equal(YEARS.length, 33);
  assert.deepEqual([YEARS[0], YEARS.at(-1)], [1992, 2024]);
  for (const ds of ALL) {
    const [[, e1], [s2]] = ERAS[seriesOf(ds)];
    assert.equal(eraOf(ds, e1), 1);
    assert.equal(eraOf(ds, s2), 2);
    assert.ok(!sameEra(ds, e1, s2), `${ds}: ${e1}→${s2} must cross the seam`);
    assert.ok(!sameEra(ds, 1992, 2024), `${ds}: no window spans both eras, in any dataset`);
    assert.deepEqual([eraRange(ds, 1)[0], eraRange(ds, 1)[1] + 1, eraRange(ds, 2)[1]], [1992, s2, 2024]);
  }
});

test('names: series, kind, twins, counterparts', () => {
  assert.deepEqual([seriesOf('viirs-like-reharmonized'), kindOf('viirs-like-reharmonized')], ['viirs-like', 'reharmonized']);
  assert.deepEqual([seriesOf('dmsp-like-original'), kindOf('dmsp-like-original')], ['dmsp-like', 'original']);
  assert.equal(dsOf('dmsp-like', 'original'), 'dmsp-like-original');
  assert.equal(twinOf('viirs-like-original'), 'dmsp-like-original');
  assert.equal(rhOf('dmsp-like-original'), 'dmsp-like-reharmonized');
  assert.equal(originalOf('viirs-like-reharmonized'), 'viirs-like-original');
  for (const d of DATASETS) {
    assert.ok(DATASETS.includes(twinOf(d)) && twinOf(twinOf(d)) === d);
    assert.equal(rhOf(originalOf(d)), rhOf(d));
    assert.equal(isRH(d), kindOf(d) === 'reharmonized');
  }
});

test('partial years: VIIRS-like 1992 and 2012 only; DMSP-like none', () => {
  for (const ds of ALL) assert.deepEqual(YEARS.filter((y) => isPartial(ds, y)), seriesOf(ds) === 'viirs-like' ? [1992, 2012] : []);
});

test('the January 2017 step: crossed by windows that straddle it, removed in the reharmonized datasets', () => {
  assert.ok(crossesStep(2016, 2017));
  assert.ok(crossesStep(2024, 2013));
  assert.ok(!crossesStep(2017, 2024));
  assert.ok(!crossesStep(2013, 2016));
  for (const ds of RH) assert.ok(!crossesStep(2016, 2017, ds));
  for (const ds of ORIG) assert.ok(crossesStep(2016, 2017, ds));
});

test('defaultWindow: every year gives y0 < y1 in one era, never starting on a partial year', () => {
  for (const ds of ALL) for (const y of YEARS) {
    const [y0, y1] = defaultWindow(ds, y);
    assert.ok(y0 < y1, `${ds} ${y}: ${y0}→${y1}`);
    assert.ok(sameEra(ds, y0, y1), `${ds} ${y}: ${y0}→${y1} crosses the seam`);
    assert.ok(!isPartial(ds, y0), `${ds} ${y}: starts on partial ${y0}`);
  }
  assert.deepEqual(defaultWindow('viirs-like-original', 2024), [2013, 2024]);
  assert.deepEqual(defaultWindow('viirs-like-reharmonized', 2012), [2013, 2024]);
  assert.deepEqual(defaultWindow('dmsp-like-original', 2014), [2014, 2024]);
  assert.deepEqual(defaultWindow('dmsp-like-reharmonized', 2013), [1992, 2013]);
  assert.deepEqual(defaultWindow('viirs-like-original', 2005), [1993, 2005]);
});

test('changeWindow: every pair of years becomes a valid window within one era', () => {
  for (const ds of ALL) for (const a of YEARS) for (const b of YEARS) {
    const [y0, y1] = changeWindow(ds, a, b);
    assert.ok(y0 < y1, `${ds} ${a},${b}: ${y0}→${y1}`);
    assert.ok(sameEra(ds, y0, y1), `${ds} ${a},${b}: ${y0}→${y1} crosses the seam`);
    const first = eraRange(ds, eraOf(ds, b))[0];
    if (b !== first) assert.equal(y1, b, `${ds} ${a},${b}: end year changed`);
    if (b !== first && sameEra(ds, a, b) && a < b) assert.equal(y0, a, `${ds} ${a},${b}: valid start changed`);
  }
});

test('changeWindow: the cases the Explorer meets', () => {
  const V = 'viirs-like-original', D = 'dmsp-like-original';
  assert.deepEqual(changeWindow(V, 2013, 2024), [2013, 2024]);  // default view
  assert.deepEqual(changeWindow(D, 2013, 2024), [2014, 2024]);  // switching series
  assert.deepEqual(changeWindow(D, 2010, 2014), [2014, 2024]);  // first year of an era becomes the start
  assert.deepEqual(changeWindow(V, 2005, 2012), [2012, 2024]);  // partial first year, clicked explicitly
  assert.deepEqual(changeWindow(V, 2001, 2013), [2012, 2013]);  // only option inside the era
  assert.deepEqual(changeWindow(V, 2020, 2000), [1993, 2000]);  // start after end: era's first full year
  assert.deepEqual(changeWindow('viirs-like-reharmonized', 2001, 2013), [2012, 2013]); // reharmonized too: one era
});

test('badges name the era (linked in a reharmonized era 1) and flag partial years', () => {
  assert.deepEqual(badges('viirs-like-original', 2011), ['reconstructed']);
  assert.deepEqual(badges('viirs-like-original', 2012), ['viirs', 'partial']);
  assert.deepEqual(badges('dmsp-like-original', 2013), ['dmsp']);
  assert.deepEqual(badges('dmsp-like-original', 2014), ['viirs-derived']);
  assert.deepEqual(badges('viirs-like-reharmonized', 2011), ['linked']);
  assert.deepEqual(badges('viirs-like-reharmonized', 1992), ['linked', 'partial']);
  assert.deepEqual(badges('dmsp-like-reharmonized', 2013), ['linked']);
  assert.deepEqual(badges('dmsp-like-reharmonized', 2014), ['viirs-derived']);
});
