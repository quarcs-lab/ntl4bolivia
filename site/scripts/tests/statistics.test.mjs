// The statistics of a selection (src/lib/statistics.ts): the menu, a dataset switch, change, formats and intervals.
// Run: npm test. CI runs the tests before the data build, so the metadata here is a small fixture in the shape of
// meta.json (scripts/build_data.py), not the built file.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { register } from 'node:module';

// src/lib imports its siblings without an extension (as Vite resolves them); Node needs the .ts
register('data:text/javascript,' + encodeURIComponent(`
export async function resolve(spec, ctx, next) {
  try { return await next(spec, ctx); }
  catch (e) { if (spec.startsWith('.') && !/\\.[cm]?[jt]sx?$/.test(spec)) return next(spec + '.ts', ctx); throw e; }
}`));
const S = await import('../../src/lib/statistics.ts');

const txt = (n) => ({ name: n, short: n, desc: '', caveat: '' });
const stat = (id, o) => ({ id, family: 'mean', kind: 'level', unit: 'bright', scale: 'log', rh: true, menu: true, evaluated: false,
  series: ['viirs-like', 'dmsp-like'], years: [1992, 2024], source: '', threshold: '', q: 0, limit: '', en: txt(id), es: txt(`${id} (es)`), ...o });
const STATS = [
  stat('n_px', { kind: 'size', unit: 'count', menu: false }),
  stat('ntl_mean', { evaluated: true }),
  stat('ntl_sum', { unit: 'sum' }),
  stat('ntl_min', { menu: false }),
  stat('ntl_sd', { kind: 'spread' }),
  stat('ntl_gini', { kind: 'spread', unit: 'ratio', scale: 'linear', rh: false, shape: true, view: 'ntl' }),
  stat('share_lit', { kind: 'extent', unit: 'share', scale: 'linear', rh: false }),
  stat('share_gt63', { kind: 'extent', unit: 'share', scale: 'linear', rh: false, series: ['dmsp-like'] }),
  stat('ntl_pw', { family: 'pw', evaluated: true }),
  stat('pop_share_lit', { family: 'pw', kind: 'extent', unit: 'share', scale: 'linear', rh: false }),
  stat('ntl_pw_gini', { family: 'pw', kind: 'inequality', unit: 'ratio', scale: 'linear', rh: false, shape: true, view: 'ntl_pw' }),
  stat('n_clusters_lit', { kind: 'inequality', unit: 'clusters', scale: 'linear', rh: false, menu: false, shape: true, view: 'spatial' }),
];
const vm = (col, o = {}) => ({ col, label: col, units: '', definition: '', eps: null, eps_auto: 0.01, min: 0, max: 10, p005: 0, p995: 9, one2024: 0.1, zero2024: 0, missing: 0, ...o });
const ds = (id, series, kind, ids) => ({ id, series, kind, order: 0, version: '2.0', stem: id, title: { en: id, es: id }, stats: ids,
  vars: Object.fromEntries(ids.map((s) => { const st = STATS.find((x) => x.id === s);
    return [s, vm(kind === 'reharmonized' && (st.rh || st.shape) && s !== 'n_px' ? `${s}_rh` : s, s === 'ntl_min' ? { one2024: 0.98 } : {})]; })),
  limits: [], fitness: { bullets: [], rows: [] }, cite: '', anomalies: {} });
// a reharmonized dataset: the statistics a link rescales, and the inequality statistics recomputed on its images (2.2)
const ALL = STATS.map((s) => s.id), SCALED = STATS.filter((s) => s.rh || s.shape).map((s) => s.id);
const meta = {
  stat_order: ALL, stats: Object.fromEntries(STATS.map((s) => [s.id, s])), menu_rule: { year: 2024, max_share_one_value: 0.5 },
  units_text: { 'viirs-like': { bright: 'nW/cm²/sr', bright_short: 'nW', sum: 'nW/cm²/sr × px', sum_short: 'nW·px', pc: 'per person', pc_short: '/p' },
    'dmsp-like': { bright: 'DN', bright_short: 'DN', sum: 'DN × px', sum_short: 'DN·px', pc: 'per person', pc_short: '/p' } },
  datasets: {
    'viirs-like-original': ds('viirs-like-original', 'viirs-like', 'original', ALL.filter((s) => s !== 'share_gt63')),
    'dmsp-like-original': ds('dmsp-like-original', 'dmsp-like', 'original', ALL),
    'viirs-like-reharmonized': ds('viirs-like-reharmonized', 'viirs-like', 'reharmonized', SCALED),
    'dmsp-like-reharmonized': ds('dmsp-like-reharmonized', 'dmsp-like', 'reharmonized', SCALED),
  },
};

test('a dataset has only its own statistics, in the registry order, under its own column', () => {
  assert.deepEqual(S.statsOf(meta, 'viirs-like-reharmonized'), ['n_px', 'ntl_mean', 'ntl_sum', 'ntl_min', 'ntl_sd', 'ntl_gini', 'ntl_pw', 'ntl_pw_gini', 'n_clusters_lit']);
  assert.equal(S.colOf(meta, 'viirs-like-reharmonized', 'ntl_gini'), 'ntl_gini_rh');
  assert.equal(S.hasStat(meta, 'viirs-like-original', 'share_gt63'), false);
  assert.equal(S.colOf(meta, 'viirs-like-reharmonized', 'ntl_mean'), 'ntl_mean_rh');
  assert.equal(S.colOf(meta, 'viirs-like-original', 'ntl_mean'), 'ntl_mean');
  assert.deepEqual(S.commonStats(meta, 'viirs-like-original', 'dmsp-like-original'), ALL.filter((s) => s !== 'share_gt63'));
});

test('the menu: grouped, menu statistics only unless all; a reharmonized dataset shows the others disabled with the reason', () => {
  const ids = (m) => m.flatMap((g) => g.items.map((x) => x.stat.id));
  const m = S.menuOf(meta, 'viirs-like-original', 'en');
  assert.deepEqual(m.map((g) => g.group), ['level', 'spread', 'extent', 'people', 'inequality']);
  assert.deepEqual(ids(m), ['ntl_mean', 'ntl_sum', 'ntl_sd', 'ntl_gini', 'share_lit', 'ntl_pw', 'pop_share_lit', 'ntl_pw_gini']);
  assert.ok(m.every((g) => g.items.every((x) => x.enabled)));
  const all = S.menuOf(meta, 'viirs-like-original', 'en', true);
  assert.ok(ids(all).includes('ntl_min') && ids(all).includes('n_px'));
  assert.equal(all.at(-1).group, 'size');
  assert.deepEqual(all.find((g) => g.group === 'inequality').items.map((x) => x.stat.id), ['ntl_pw_gini', 'n_clusters_lit'],
    'the inequality statistics: their own group (a people one too)');
  assert.deepEqual(m.find((g) => g.group === 'inequality').items.map((x) => x.stat.id), ['ntl_pw_gini'],
    'an inequality statistic in the menu (D47) is in the inequality group; the others in the full list only');
  assert.ok(!ids(all).includes('share_gt63'), 'a statistic of the other series only is not offered');
  assert.ok(ids(S.menuOf(meta, 'dmsp-like-original', 'en')).includes('share_gt63'));
  const rh = S.menuOf(meta, 'viirs-like-reharmonized', 'es').flatMap((g) => g.items);
  const share = rh.find((x) => x.stat.id === 'share_lit');
  assert.equal(share.enabled, false);
  assert.equal(share.reason, S.NOT_SCALED.es);
  assert.equal(rh.find((x) => x.stat.id === 'ntl_gini').enabled, true, 'the Gini: recomputed in a reharmonized dataset (2.2)');
  assert.equal(rh.find((x) => x.stat.id === 'ntl_pw_gini').enabled, true, 'an inequality statistic of the menu: enabled in a reharmonized dataset');
  assert.equal(rh.find((x) => x.stat.id === 'ntl_mean').enabled, true);
});

test('a dataset switch keeps the statistic if the dataset has it, else the headline of its family', () => {
  assert.equal(S.keepStat(meta, 'viirs-like-reharmonized', 'ntl_sd'), 'ntl_sd');
  assert.equal(S.keepStat(meta, 'viirs-like-reharmonized', 'share_lit'), 'ntl_mean');
  assert.equal(S.keepStat(meta, 'viirs-like-reharmonized', 'pop_share_lit'), 'ntl_pw');
  assert.equal(S.keepStat(meta, 'viirs-like-original', 'share_gt63'), 'ntl_mean');
});

test('only the plain mean and the PW mean are evaluated; near-constant statistics are flagged by the menu rule', () => {
  assert.deepEqual(ALL.filter(S.isEvaluated), ['ntl_mean', 'ntl_pw']);
  assert.equal(S.nearConstant(meta, 'viirs-like-original', 'ntl_min'), true);
  assert.equal(S.nearConstant(meta, 'viirs-like-original', 'ntl_mean'), false);
});

test('change: growth for log statistics (none from 0), a difference for shares and the Gini', () => {
  assert.equal(S.changeKind(meta, 'ntl_mean'), 'ratio');
  assert.equal(S.changeKind(meta, 'share_lit'), 'diff');
  assert.equal(S.changeKind(meta, 'ntl_gini'), 'diff');
  assert.equal(S.changeExact(meta, 'ntl_mean', 2, 3), 0.5);
  assert.equal(S.changeExact(meta, 'ntl_mean', 0, 3), null);
  assert.equal(S.changeExact(meta, 'ntl_mean', null, 3), null);
  assert.ok(Math.abs(S.changeExact(meta, 'share_lit', 0.2, 0.35) - 0.15) < 1e-12);
  assert.equal(S.changeExact(meta, 'share_lit', 0, 0.1), 0.1);
  assert.match(S.fmtChange(meta, 'share_lit', 0.15, 'en'), /^\+15(\.0)? pp$/);
  assert.match(S.fmtChange(meta, 'ntl_gini', -0.05, 'en'), /^−0\.05/);
  assert.match(S.fmtChange(meta, 'ntl_mean', 0.5, 'en'), /^\+50/);
  assert.equal(S.fmtChange(meta, 'ntl_mean', null, 'en'), '—');
});

test('units and formats follow the statistic and the series', () => {
  assert.equal(S.unitOf(meta, 'viirs-like-original', 'ntl_mean', 'en'), 'nW');
  assert.equal(S.unitOf(meta, 'dmsp-like-original', 'ntl_mean', 'en', true), 'DN');
  assert.equal(S.unitOf(meta, 'dmsp-like-original', 'n_px', 'es', true), 'píxeles');
  assert.equal(S.unitOf(meta, 'viirs-like-original', 'ntl_gini', 'en'), '');
  assert.equal(S.unitOf(meta, 'viirs-like-original', 'n_clusters_lit', 'es'), 'grupos');
  assert.match(S.fmtStat(meta, 'viirs-like-original', 'share_lit', 0.25, 'en'), /^25(\.0)?\s?%$/);
  assert.match(S.fmtStat(meta, 'viirs-like-original', 'ntl_mean', 1.5, 'en'), / nW$/);
  assert.doesNotMatch(S.fmtStat(meta, 'viirs-like-original', 'ntl_mean', 1.5, 'en', false), /nW/);
  assert.equal(S.statName(meta, 'ntl_pw', 'es'), 'ntl_pw (es)');
  assert.equal(S.statName(meta, 'not_a_stat', 'en'), 'not_a_stat');
});

test('a 95 % interval only for a scaled, non-size statistic of a reharmonized dataset; log offsets fall back', () => {
  assert.equal(S.hasInterval(meta, 'viirs-like-reharmonized', 'ntl_sd'), true);
  assert.equal(S.hasInterval(meta, 'viirs-like-reharmonized', 'n_px'), false);
  assert.equal(S.hasInterval(meta, 'viirs-like-original', 'ntl_mean'), false);
  assert.equal(S.hasInterval(meta, 'viirs-like-reharmonized', 'ntl_gini'), false, 'recomputed, not linked: no interval');
  assert.equal(S.epsOf({ eps: 0.5, eps_auto: 0.1 }), 0.5);
  assert.equal(S.epsOf({ eps: null, eps_auto: 0.1 }), 0.1);
  assert.equal(S.epsOf(undefined), 1e-3);
});
