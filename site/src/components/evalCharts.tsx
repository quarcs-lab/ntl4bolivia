// Charts of the common evaluation (Home, Evaluation, Methods).
import * as Plot from '@observablehq/plot';
import { INK, SERIES } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { isRH, seriesOf, type SeriesKey } from '../lib/eras';
import { evalIds, seamByFifth, splitEval, type EvalId, type Evaluation } from '../lib/evaluation';

const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

/** C1 for the four evaluated series of a series (two datasets x the plain and PW mean): the seam change of each
 *  brightness fifth, in units of the ordinary within-era changes (z). A filled dot fails (the seam ranks beyond the
 *  5 % level among all windows). */
export function seamFifths(o: { ev: Evaluation; series: SeriesKey; lang: Lang; width: number; height?: number }) {
  const es = o.lang === 'es';
  const ids = evalIds(o.ev).filter((id) => seriesOf(splitEval(id)!.ds) === o.series);
  const rh = (id: EvalId) => isRH(splitEval(id)!.ds), pw = (id: EvalId) => splitEval(id)!.stat === 'ntl_pw';
  const name = (id: EvalId) => `${rh(id) ? (es ? 'rearm.' : 'reharm.') : 'orig.'} ${pw(id) ? (es ? 'media PP' : 'PW mean') : (es ? 'media' : 'mean')}`;
  const rows = ids.flatMap((id) => seamByFifth(o.ev, id).map((r) => ({ ...r, ds: id, name: name(id), x: `Q${r.q}` })));
  if (!rows.length) return null;
  const color = (id: EvalId) => (rh(id) ? SERIES[o.series] : INK[2]);
  return Plot.plot({
    width: o.width, height: o.height ?? 240, marginLeft: 40, marginRight: 10, marginTop: 12, marginBottom: 30,
    style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
    x: { domain: ['Q1', 'Q2', 'Q3', 'Q4', 'Q5'], label: null, tickSize: 0, padding: 0.3 },
    y: { grid: true, label: es ? 'z (cambios ordinarios)' : 'z (ordinary changes)', labelAnchor: 'top', tickSize: 0, nice: true },
    marks: [
      Plot.ruleY([0], { stroke: 'rgba(242,247,246,.35)' }),
      ...ids.map((id) => Plot.line(rows.filter((r) => r.ds === id), { x: 'x', y: 'z', stroke: color(id), strokeWidth: pw(id) ? 2.2 : 1.3,
        ...(rh(id) ? {} : { strokeDasharray: '4,3' }) })),
      Plot.dot(rows, { x: 'x', y: 'z', r: (d) => (pw(d.ds) ? 4.2 : 3.2), stroke: (d) => color(d.ds), strokeWidth: 1.5, fill: (d) => (d.fails ? color(d.ds) : '#0b1e22') }),
      Plot.tip(rows, Plot.pointer({ x: 'x', y: 'z', ...tipStyle,
        title: (d) => `${d.ds}\n${d.x}: z = ${fmt(d.z, o.lang)} · ${es ? 'cambio mediano' : 'median change'} ${fmt(d.change, o.lang)} log\n${es ? 'rango' : 'rank'} p = ${fmt(d.p, o.lang)}${d.fails ? (es ? ' · falla' : ' · fails') : ''}` })),
    ],
  });
}
