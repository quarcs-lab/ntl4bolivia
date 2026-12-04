// Charts of the common evaluation (Home, Evaluation, Methods).
import * as Plot from '@observablehq/plot';
import { INK, SERIES } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { DATASETS, isRH, seriesOf, weightOf, type DatasetId, type SeriesKey } from '../lib/eras';
import { seamByFifth, type Evaluation } from '../lib/evaluation';

const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

/** C1 for the four datasets of a series: the seam change of each brightness fifth, in units of the ordinary
 *  within-era changes (z). A filled dot fails (the seam ranks beyond the 5 % level among all windows). */
export function seamFifths(o: { ev: Evaluation; series: SeriesKey; lang: Lang; width: number; height?: number }) {
  const es = o.lang === 'es';
  const ds = DATASETS.filter((d) => seriesOf(d) === o.series);
  const name = (d: DatasetId) => `${isRH(d) ? (es ? 'rearm.' : 'reharm.') : 'orig.'} ${weightOf(d) === 'pw' ? 'PW' : (es ? 'media' : 'mean')}`;
  const rows = ds.flatMap((d) => seamByFifth(o.ev, d).map((r) => ({ ...r, ds: d, name: name(d), x: `Q${r.q}` })));
  if (!rows.length) return null;
  const color = (d: DatasetId) => (isRH(d) ? SERIES[o.series] : INK[2]);
  return Plot.plot({
    width: o.width, height: o.height ?? 240, marginLeft: 40, marginRight: 10, marginTop: 12, marginBottom: 30,
    style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
    x: { domain: ['Q1', 'Q2', 'Q3', 'Q4', 'Q5'], label: null, tickSize: 0, padding: 0.3 },
    y: { grid: true, label: es ? 'z (cambios ordinarios)' : 'z (ordinary changes)', labelAnchor: 'top', tickSize: 0, nice: true },
    marks: [
      Plot.ruleY([0], { stroke: 'rgba(242,247,246,.35)' }),
      ...ds.map((d) => Plot.line(rows.filter((r) => r.ds === d), { x: 'x', y: 'z', stroke: color(d), strokeWidth: weightOf(d) === 'pw' ? 2.2 : 1.3,
        ...(isRH(d) ? {} : { strokeDasharray: '4,3' }) })),
      Plot.dot(rows, { x: 'x', y: 'z', r: (d) => (weightOf(d.ds) === 'pw' ? 4.2 : 3.2), stroke: (d) => color(d.ds), strokeWidth: 1.5, fill: (d) => (d.fails ? color(d.ds) : '#0b1e22') }),
      Plot.tip(rows, Plot.pointer({ x: 'x', y: 'z', ...tipStyle,
        title: (d) => `${d.ds}\n${d.x}: z = ${fmt(d.z, o.lang)} · ${es ? 'cambio mediano' : 'median change'} ${fmt(d.change, o.lang)} log\n${es ? 'rango' : 'rank'} p = ${fmt(d.p, o.lang)}${d.fails ? (es ? ' · falla' : ' · fails') : ''}` })),
    ],
  });
}
