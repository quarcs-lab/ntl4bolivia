// The month rules of the monthly datasets (2.1): the 393 months, the eras by month, the seam and step months, the
// typical month of each era and the era-1 interval. Run: npm test (Node >= 23 strips the types of src/lib/periods.ts).
// periods.ts imports its web-data loader from ./data, which needs a browser: a resolve hook stands in for it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { register } from 'node:module';

const hook = `export async function resolve(s, c, next) {
  if (s === './data' && c.parentURL && c.parentURL.endsWith('/periods.ts')) return { url: 'data:text/javascript,export const getJSON = () => null;', shortCircuit: true };
  return next(s, c);
}`;
register(`data:text/javascript,${encodeURIComponent(hook)}`);
const P = await import('../../src/lib/periods.ts');
const reg = readFileSync(new URL('../../../pipelines/registry.py', import.meta.url), 'utf8');

test('393 months, April 1992 to December 2024, as in the registry', () => {
  assert.match(reg, /MONTHS = \[f'\{y\}-\{m:02d\}' for y in YEARS for m in range\(1, 13\) if \(y, m\) >= \(1992, 4\)\]/);
  assert.equal(P.PERIODS.length, 393);
  assert.equal(P.PERIODS[0], '1992-04');
  assert.equal(P.PERIODS.at(-1), '2024-12');
  assert.deepEqual([...P.PERIODS].sort(), P.PERIODS);
  assert.equal(new Set(P.PERIODS).size, 393);
  for (const p of P.PERIODS) assert.equal(P.periodIndex(p), P.PERIODS.indexOf(p));
  assert.equal(P.PERIODS.filter((p) => P.yearOf(p) === 1992).length, 9);
});

test('the eras, seam, step and the first VIIRS months match the registry', () => {
  assert.match(reg, /era1=\('1992-04', '2012-03'\), era2=\('2012-04', '2024-12'\)/);
  assert.match(reg, /seam=\('2012-03', '2012-04'\)/);
  assert.match(reg, /2: \('2017-01', '2024-12'\)/);
  assert.match(reg, /VIIRS_2012 = \('2012-04', '2012-12'\)/);
  assert.deepEqual(P.SEAM_M, ['2012-03', '2012-04']);
  assert.equal(P.STEP_M, '2017-01');
  assert.deepEqual(P.VIIRS_2012, ['2012-04', '2012-12']);
  assert.equal(P.eraOfP('1992-04'), 1);
  assert.equal(P.eraOfP('2012-03'), 1);
  assert.equal(P.eraOfP('2012-04'), 2);
  assert.equal(P.eraOfP('2024-12'), 2);
  assert.equal(P.PERIODS.filter((p) => P.eraOfP(p) === 1).length, 240);
  // the chart's seam and step rules fall between the months they separate
  assert.ok(P.tOf('2012-03') < P.T_SEAM && P.T_SEAM < P.tOf('2012-04'));
  assert.ok(P.tOf('2016-12') < P.T_STEP && P.T_STEP < P.tOf('2017-01'));
  // the full years of each era: no seam month and no 1992
  for (const e of [1, 2]) for (let y = P.FULL_YEARS[e][0]; y <= P.FULL_YEARS[e][1]; y++) {
    for (let m = 1; m <= 12; m++) assert.equal(P.eraOfP(`${y}-${String(m).padStart(2, '0')}`), e, `${y}-${m}`);
  }
  assert.deepEqual(P.FULL_YEARS, { 1: [1993, 2011], 2: [2013, 2024] });
});

test('each monthly dataset has its annual counterpart', () => {
  assert.deepEqual(P.MONTHLY, ['viirs-like-monthly-original', 'viirs-like-monthly-reharmonized']);
  for (const d of P.MONTHLY) assert.equal(P.monthlyOf(P.annualOf(d)), d);
  assert.equal(P.monthlyOf('dmsp-like-original'), null);
  assert.ok(P.isMRH('viirs-like-monthly-reharmonized') && !P.isMRH('viirs-like-monthly-original'));
  assert.ok(P.isMonthly('viirs-like-monthly-original') && !P.isMonthly('viirs-like-original'));
});

test('the typical month: a known seasonal pattern comes back, era by era', () => {
  const s1 = [0.1, 0.05, 0, -0.05, -0.1, -0.1, -0.05, 0, 0.05, 0.1, 0.05, -0.05];     // mean 0
  const s2 = [-0.12, -0.1, -0.05, 0, 0.05, 0.08, 0.1, 0.1, 0.05, 0, -0.05, -0.06];   // mean 0
  const level = (p) => (P.eraOfP(p) === 1 ? 3 : 8) * (1 + 0.02 * (P.yearOf(p) - 1992));
  const ratio = P.PERIODS.map((p) => level(p) * (1 + (P.eraOfP(p) === 1 ? s1 : s2)[P.monthOf(p) - 1]));
  const R = P.seasonal(ratio, true);
  R[1].forEach((x, k) => { assert.equal(x.n, 19); assert.ok(Math.abs(x.v - s1[k]) < 1e-12, `era 1 month ${k + 1}`); });
  R[2].forEach((x, k) => { assert.equal(x.n, 12); assert.ok(Math.abs(x.v - s2[k]) < 1e-12, `era 2 month ${k + 1}`); });
  // a difference for shares: the same pattern added
  const diff = P.PERIODS.map((p) => 0.3 + (P.eraOfP(p) === 1 ? s1 : s2)[P.monthOf(p) - 1]);
  P.seasonal(diff, false)[2].forEach((x, k) => assert.ok(Math.abs(x.v - s2[k]) < 1e-12));
  // a year with a missing month or a zero mean is left out of a ratio profile
  const gap = ratio.slice(); gap[P.periodIndex('2020-06')] = null;
  assert.equal(P.seasonal(gap, true)[2][0].n, 11);
  const zero = ratio.map((v, j) => (P.yearOf(P.PERIODS[j]) === 2015 ? 0 : v));
  assert.equal(P.seasonal(zero, true)[2][0].n, 11);
  assert.equal(P.seasonal(zero, false)[2][0].n, 12);
});

test('the era-1 interval: value × exp(∓1.96 sd) in era 1, the value itself in era 2', () => {
  const v = P.PERIODS.map((p, j) => (j === 5 ? null : 2));
  const [lo, hi] = P.mBounds(v, 0.1);
  const j1 = P.periodIndex('2012-03'), j2 = P.periodIndex('2012-04');
  assert.ok(Math.abs(lo[j1] - 2 * Math.exp(-0.196)) < 1e-12 && Math.abs(hi[j1] - 2 * Math.exp(0.196)) < 1e-12);
  assert.equal(lo[j2], 2); assert.equal(hi[j2], 2);
  assert.equal(lo[5], null);
});

test('month labels in English and Spanish', () => {
  assert.equal(P.monthName(1, 'en'), 'January');
  assert.equal(P.monthName(1, 'es').toLowerCase(), 'enero');
  assert.match(P.periodLabel('2012-04', 'en'), /April 2012/);
  assert.match(P.periodLabel('2012-04', 'es').toLowerCase(), /abril.*2012/);
});
