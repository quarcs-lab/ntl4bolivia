// The year rules behind every caveat: eras, seams, partial years, the 2017 step, change windows.
// Run: npm test   (Node >= 23 strips the TypeScript types of src/lib/eras.ts on import)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SEAM, YEARS, eraOf, sameEra, isPartial, crossesStep, eraRange, defaultWindow, changeWindow, badges, bridged, seriesOf, dsOf, editionDS } from '../../src/lib/eras.ts';

const DS = ['viirs', 'dmsp'];      // the original panels: change within one era
const RH = ['viirs_rh', 'dmsp_rh']; // the reharmonized panels: one scale, 1992-2024

test('seams match the pipelines (VIIRS-like 2011→2012, DMSP-like 2013→2014)', () => {
  assert.deepEqual(SEAM.viirs, [2011, 2012]);
  assert.deepEqual(SEAM.dmsp, [2013, 2014]);
  assert.equal(YEARS.length, 33);
  assert.deepEqual([YEARS[0], YEARS.at(-1)], [1992, 2024]);
  for (const ds of DS) {
    assert.equal(eraOf(ds, SEAM[ds][0]), 1);
    assert.equal(eraOf(ds, SEAM[ds][1]), 2);
    assert.ok(!sameEra(ds, SEAM[ds][0], SEAM[ds][1]));
    const [a1, b1] = eraRange(ds, 1), [a2, b2] = eraRange(ds, 2);
    assert.deepEqual([a1, b1 + 1, a2, b2], [1992, a2, SEAM[ds][1], 2024]);
  }
});

test('partial years: VIIRS-like 1992 and 2012 only; DMSP-like none', () => {
  assert.deepEqual(YEARS.filter((y) => isPartial('viirs', y)), [1992, 2012]);
  assert.deepEqual(YEARS.filter((y) => isPartial('dmsp', y)), []);
});

test('the January 2017 input step is crossed only by windows that straddle it', () => {
  assert.ok(crossesStep(2016, 2017));
  assert.ok(crossesStep(2024, 2013));
  assert.ok(!crossesStep(2017, 2024));
  assert.ok(!crossesStep(2013, 2016));
});

test('defaultWindow: every year gives y0 < y1 in one era, never starting on a partial year', () => {
  for (const ds of DS) for (const y of YEARS) {
    const [y0, y1] = defaultWindow(ds, y);
    assert.ok(y0 < y1, `${ds} ${y}: ${y0}→${y1}`);
    assert.ok(sameEra(ds, y0, y1), `${ds} ${y}: ${y0}→${y1} crosses the seam`);
    assert.ok(!isPartial(ds, y0), `${ds} ${y}: starts on partial ${y0}`);
  }
  assert.deepEqual(defaultWindow('viirs', 2024), [2013, 2024]);
  assert.deepEqual(defaultWindow('viirs', 2012), [2013, 2024]);
  assert.deepEqual(defaultWindow('dmsp', 2014), [2014, 2024]);
  assert.deepEqual(defaultWindow('dmsp', 2013), [1992, 2013]);
});

test('changeWindow: every pair of years becomes a valid window within one era', () => {
  for (const ds of DS) for (const a of YEARS) for (const b of YEARS) {
    const [y0, y1] = changeWindow(ds, a, b);
    assert.ok(y0 < y1, `${ds} ${a},${b}: ${y0}→${y1}`);
    assert.ok(sameEra(ds, y0, y1), `${ds} ${a},${b}: ${y0}→${y1} crosses the seam`);
    const first = eraRange(ds, eraOf(ds, b))[0];
    if (b !== first) assert.equal(y1, b, `${ds} ${a},${b}: end year changed`);
    if (b !== first && sameEra(ds, a, b) && a < b) assert.equal(y0, a, `${ds} ${a},${b}: valid start changed`);
  }
});

test('changeWindow: the cases the Explorer meets', () => {
  assert.deepEqual(changeWindow('viirs', 2013, 2024), [2013, 2024]);  // default view
  assert.deepEqual(changeWindow('dmsp', 2013, 2024), [2014, 2024]);   // switching series
  assert.deepEqual(changeWindow('dmsp', 2010, 2014), [2014, 2024]);   // first year of an era becomes the start
  assert.deepEqual(changeWindow('viirs', 2005, 2012), [2012, 2024]);  // partial first year, clicked explicitly
  assert.deepEqual(changeWindow('viirs', 2001, 2013), [2012, 2013]);  // only option inside the era
  assert.deepEqual(changeWindow('viirs', 2020, 2000), [1993, 2000]);  // start after end: era's first full year
});

test('badges name the era and flag partial years', () => {
  assert.deepEqual(badges('viirs', 2011), ['reconstructed']);
  assert.deepEqual(badges('viirs', 2012), ['viirs', 'partial']);
  assert.deepEqual(badges('dmsp', 2013), ['dmsp']);
  assert.deepEqual(badges('dmsp', 2014), ['viirs-derived']);
});

test('reharmonized panels: same seams and partial years as their series, but bridged', () => {
  assert.deepEqual(SEAM.viirs_rh, SEAM.viirs);
  assert.deepEqual(SEAM.dmsp_rh, SEAM.dmsp);
  assert.deepEqual(YEARS.filter((y) => isPartial('viirs_rh', y)), [1992, 2012]);
  assert.deepEqual(YEARS.filter((y) => isPartial('dmsp_rh', y)), []);
  for (const ds of RH) {
    assert.ok(bridged(ds));
    assert.ok(sameEra(ds, 1992, 2024));
    assert.equal(eraOf(ds, SEAM[ds][0]), 1);  // eras still name where the link applies
    assert.ok(!crossesStep(2016, 2017, ds)); // the 2017 step is removed
  }
  for (const ds of DS) assert.ok(!bridged(ds) && crossesStep(2016, 2017, ds));
  assert.deepEqual([seriesOf('viirs_rh'), seriesOf('dmsp'), dsOf('dmsp', 'rh'), dsOf('viirs', 'orig')], ['viirs', 'dmsp', 'dmsp_rh', 'viirs']);
  assert.deepEqual(editionDS('rh'), ['viirs_rh', 'dmsp_rh']);
});

test('reharmonized windows may cross the seam, never start on a partial year by default', () => {
  for (const ds of RH) for (const y of YEARS) {
    const [y0, y1] = defaultWindow(ds, y);
    assert.ok(y0 < y1 && !isPartial(ds, y0), `${ds} ${y}: ${y0}→${y1}`);
  }
  assert.deepEqual(defaultWindow('viirs_rh', 2024), [1993, 2024]);
  assert.deepEqual(defaultWindow('dmsp_rh', 2024), [1992, 2024]);
  assert.deepEqual(defaultWindow('dmsp_rh', 1992), [1992, 2024]);
  for (const ds of RH) for (const a of YEARS) for (const b of YEARS) {
    const [y0, y1] = changeWindow(ds, a, b);
    assert.ok(y0 < y1, `${ds} ${a},${b}: ${y0}→${y1}`);
    if (b !== 1992) assert.equal(y1, b);
    if (a < b) assert.deepEqual([y0, y1], [a, b]);
  }
  assert.deepEqual(changeWindow('viirs_rh', 2001, 2013), [2001, 2013]); // across the seam
  assert.deepEqual(changeWindow('viirs_rh', 2020, 2000), [1993, 2000]);
});

test('reharmonized badges: linked before the seam', () => {
  assert.deepEqual(badges('viirs_rh', 2011), ['linked']);
  assert.deepEqual(badges('viirs_rh', 2012), ['viirs', 'partial']);
  assert.deepEqual(badges('dmsp_rh', 2013), ['linked']);
  assert.deepEqual(badges('dmsp_rh', 2014), ['viirs-derived']);
});
