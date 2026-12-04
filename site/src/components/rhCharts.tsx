// Charts of the reharmonization itself (Home, Methods, Original): what the seam did to each
// brightness fifth before and after, and Bolivia's total light in both editions.
import * as Plot from '@observablehq/plot';
import { trajectory } from './charts';
import { INK, ORIGINAL, SERIES } from '../lib/palette';
import { fmt, signedPct, type Lang } from '../lib/format';
import { YEARS, seriesOf, type DS } from '../lib/eras';
import type { RHSummary } from '../lib/data';

const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

/** Change across the seam window by brightness fifth: the published panel (hollow), the reharmonized
 *  one (filled), against each fifth's range of ordinary within-era changes (grey bar). */
export function seamByFifth(o: { s: RHSummary; m: 'sum' | 'pw'; ds: DS; lang: Lang; width: number; height?: number }) {
  const es = o.lang === 'es';
  const T = o.s.seam_tests[o.m];
  const h = o.height ?? 260;
  const top = 1.6, bottom = -0.5;
  const rows = T.rh.map((r, k) => ({ q: `Q${r.q}`, lo: r.lo, hi: r.hi, rh: r.change, raw: T.raw[k].change, n: r.n }))
    .filter((r) => r.rh !== null && r.raw !== null);
  if (!rows.length) return null;
  const clip = (v: number) => Math.max(bottom, Math.min(top, v));
  const col = SERIES[seriesOf(o.ds)];
  const pct = (v: number) => `${v > 0 ? '+' : ''}${fmt(v, o.lang)} (${signedPct(Math.expm1(v), o.lang)})`;
  return Plot.plot({
    width: o.width, height: h, marginLeft: 44, marginRight: 12, marginTop: 16, marginBottom: 34,
    style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
    x: { domain: ['Q1', 'Q2', 'Q3', 'Q4', 'Q5'], label: es ? 'quinto de brillo (Q1 = el más tenue)' : 'brightness fifth (Q1 = dimmest)', labelAnchor: 'center', labelOffset: 30, tickSize: 0, padding: 0.3 },
    y: { domain: [bottom, top], grid: true, label: null, tickSize: 0, tickFormat: (v: number) => `${v > 0 ? '+' : ''}${fmt(v, o.lang)}` },
    marks: [
      Plot.ruleY([0], { stroke: 'rgba(242,247,246,.3)' }),
      Plot.barY(rows, { x: 'q', y1: (d) => clip(d.lo ?? 0), y2: (d) => clip(d.hi ?? 0), fill: 'rgba(242,247,246,.10)', insetLeft: 10, insetRight: 10, rx: 3 }),
      Plot.link(rows, { x1: 'q', x2: 'q', y1: (d) => clip(d.raw), y2: (d) => clip(d.rh), stroke: INK[3], strokeWidth: 1, markerEnd: 'arrow' }),
      Plot.dot(rows, { x: 'q', y: (d) => clip(d.raw), r: 5.5, stroke: ORIGINAL, strokeWidth: 2, fill: '#0b1e22' }),
      Plot.dot(rows, { x: 'q', y: (d) => clip(d.rh), r: 5.5, fill: col, stroke: '#0b1e22', strokeWidth: 1.5 }),
      Plot.text(rows.filter((d) => d.raw > top), { x: 'q', y: top, text: (d) => `↑ ${pct(d.raw)}`, dy: -9, fill: INK[2], fontSize: 10 }),
      Plot.tip(rows, Plot.pointerX({ x: 'q', y: (d) => clip(d.rh), ...tipStyle,
        title: (d) => `${d.q}${d.n ? ` · n = ${d.n}` : ''}\n${es ? 'publicado' : 'published'}: ${pct(d.raw)}\n${es ? 'rearmonizado' : 'reharmonized'}: ${pct(d.rh)}\n${es ? 'rango ordinario' : 'ordinary range'}: ${fmt(d.lo, o.lang)} … ${fmt(d.hi, o.lang)}` })),
    ],
  });
}

/** Bolivia's total light: the published panel (dashed, broken at the seam) and the reharmonized one with the sum of its units' 95 % bounds (an envelope). */
export function nationalBoth(o: { s: RHSummary; ds: DS; lang: Lang; width: number; height?: number; eraLabels: [string, string]; units: string }) {
  const es = o.lang === 'es';
  return trajectory({ ds: o.ds, lang: o.lang, years: YEARS, log: false, width: o.width, height: o.height ?? 260, unit: o.units, eraLabels: o.eraLabels, stepLabel: '',
    series: [
      { id: 'rh', label: es ? 'Rearmonizado' : 'Reharmonized', color: SERIES[seriesOf(o.ds)], values: o.s.national.rh, lo: o.s.national.lo, hi: o.s.national.hi, width: 2.4, dots: true },
      { id: 'pub', label: es ? 'Publicado' : 'Published', color: ORIGINAL, values: o.s.national.published, width: 1.6, dash: '4,3', breakAtSeam: true },
    ] });
}
