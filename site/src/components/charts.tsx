// Observable Plot charts, drawn the NTL4Bolivia way: era bands on every time axis, lines broken
// at the seam (z includes the era), hollow markers for partial years, a dotted rule at the
// January 2017 input step, hairline grid, text in text inks, a pointer tooltip on every chart.
// Lines break at the seam in every dataset: change is read within one era. In a reharmonized dataset
// the seam rule is dashed (era 1 is linked to era 2's scale), the 2017 rule goes (the step is removed),
// and a series can carry its 95 % interval.
import { useEffect, useRef, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { eraBreak, eraOf, isPartial, isRH, STEP_2017, type DS } from '../lib/eras';
import { ACCENT, INK } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';

export function PlotBox({ build, deps, height = 280, label }: { build: (w: number) => Element | null; deps: any[]; height?: number; label: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(0);
  useEffect(() => {
    const el = ref.current!;
    const ro = new ResizeObserver(() => setW(Math.round(el.clientWidth)));
    ro.observe(el); return () => ro.disconnect();
  }, []);
  useEffect(() => {
    if (!w) return;
    const el = build(w);
    // the wrapper is the accessible image (role="img" + label); Plot's per-mark aria-labels on <g>
    // are not allowed there, so they go
    el?.querySelectorAll('[aria-label], [aria-description]').forEach((n) => { n.removeAttribute('aria-label'); n.removeAttribute('aria-description'); });
    if (el) ref.current!.replaceChildren(el); else ref.current!.replaceChildren();
    return () => el?.remove();
  }, [w, ...deps]);
  return <div ref={ref} class="plot-wrap w-full" style={{ minHeight: height }} role="img" aria-label={label} />;
}

const base = (w: number, h: number) => ({ width: w, height: h, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' } });
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

export type Series = { id: string; label: string; color: string; values: (number | null)[]; width?: number; dash?: string; dots?: boolean; label2?: string;
  /** 95 % bounds (reharmonized panels); drawn as a band where they differ from the value. */
  lo?: (number | null)[]; hi?: (number | null)[];
};
export type Band = { year: number; p10: number | null; p25: number | null; p50: number | null; p75: number | null; p90: number | null };

/** Trajectories over 1992–2024 with the era system. */
export function trajectory(o: { ds: DS; lang: Lang; years: number[]; series: Series[]; bands?: Band[] | null; bandColor?: string; log: boolean;
  width: number; height?: number; unit?: string; eraLabels: [string, string]; stepLabel: string; yLabel?: string; showMedian?: boolean;
  /** a year to mark (the home hero's shared timeline): a rule and a dot on each series */
  mark?: number;
  /** names at the line ends (default on wide charts); off where a legend below the chart names the lines */
  endLabels?: boolean }) {
  const { ds, years, log } = o;
  const br = isRH(ds);
  const zOf = (y: number, _s?: Series) => eraOf(ds, y);
  const ok = (v: number | null | undefined): v is number => v !== null && v !== undefined && Number.isFinite(v) && (!log || v > 0);
  const rows = o.series.flatMap((s) => s.values.map((v, j) => ({ id: s.id, label: s.label, color: s.color, year: years[j], v, era: zOf(years[j], s), partial: isPartial(ds, years[j]),
    lo: s.lo?.[j] ?? null, hi: s.hi?.[j] ?? null })))
    .filter((r) => ok(r.v));
  if (!rows.length) return null;
  let lo = Math.min(...rows.map((r) => r.v as number)), hi = Math.max(...rows.map((r) => r.v as number));
  const ivl = rows.filter((r) => ok(r.lo) && ok(r.hi) && (r.lo !== r.v || r.hi !== r.v));
  for (const r of ivl) { hi = Math.max(hi, r.hi as number); lo = Math.min(lo, r.lo as number); }
  const bandRows = (o.bands || []).map((b) => ({ ...b, era: zOf(b.year) }));
  if (bandRows.length) { for (const b of bandRows) { if (b.p90 !== null) hi = Math.max(hi, b.p90); if (b.p10 !== null && (!log || b.p10 > 0)) lo = Math.min(lo, b.p10); } }
  if (log) lo = Math.max(lo, hi / 2000); // keep three to four decades: the bands' dark tail is clipped, not the series
  const narrow = o.width < 560;
  const ends = o.endLabels !== false && !narrow;
  const mR = ends ? 110 : 14;
  const clampLo = (v: number | null) => (v === null ? null : log ? Math.max(v, lo) : v);
  const [s0, s1] = eraBreak(ds);
  const fmtV = (v: number) => fmt(v, o.lang, o.unit);
  const last = o.series.map((s) => { const r = rows.filter((q) => q.id === s.id); return r[r.length - 1]; }).filter(Boolean);
  // On a narrow chart each era label wraps to its era's width (about 5.8 px a character at 10.5 px), and the top margin grows to fit.
  const plotW = o.width - 46 - mR;
  const eraPx = [(s0 + 0.5 - 1991.5) / 33 * plotW, (2024.5 - (s1 - 0.5)) / 33 * plotW];
  const eraLines = narrow ? Math.max(...o.eraLabels.map((t, k) => Math.ceil((t.length * 5.8) / Math.max(eraPx[k] - 6, 40)))) : 1;
  return Plot.plot({
    ...base(o.width, o.height ?? 280),
    marginLeft: 46, marginRight: mR, marginTop: 22 + (eraLines - 1) * 12, marginBottom: 28,
    x: { domain: [1991.5, 2024.5], ticks: narrow ? [1992, 2000, 2008, 2016, 2024] : [1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024], tickFormat: 'd', label: null, tickSize: 0 },
    y: { type: log ? 'log' : 'linear', domain: log ? [lo * 0.9, hi * 1.1] : [Math.min(0, lo), hi * 1.05], grid: true, nice: !log, label: o.yLabel ?? null,
      tickFormat: (v: number) => fmt(v, o.lang), ticks: log ? 5 : 5, tickSize: 0 },
    marks: [
      Plot.rect([{ x1: 1991.5, x2: s0 + 0.5 }], { x1: 'x1', x2: 'x2', fill: 'rgba(255,255,255,0.035)' }),
      ...[0, 1].map((k) => Plot.text([{ x: k === 0 ? (1991.5 + s0 + 0.5) / 2 : (s1 - 0.5 + 2024.5) / 2, t: o.eraLabels[k] }],
        { x: 'x', text: 't', frameAnchor: 'top', lineAnchor: 'bottom', dy: -4, fill: INK[3], fontSize: 10.5,
          ...(narrow ? { lineWidth: Math.max(eraPx[k] - 6, 40) / 10.5 } : {}) })),
      Plot.ruleX([s0 + 0.5], { stroke: 'rgba(242,247,246,.32)', ...(br ? { strokeDasharray: '5,3' } : {}) }),
      ...(br ? [] : [
        Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' }),
        Plot.text([{ x: STEP_2017 - 0.5 }], { x: 'x', text: () => '2017', frameAnchor: 'bottom', dy: -4, dx: 3, textAnchor: 'start', fill: INK[3], fontSize: 9.5 })]),
      // the 95 % interval of each series that has one (reharmonized: before the seam)
      ...o.series.filter((s) => s.lo && s.hi).map((s) => Plot.areaY(ivl.filter((r) => r.id === s.id), { x: 'year', y1: (d) => clampLo(d.lo), y2: 'hi', z: 'era',
        fill: s.color, fillOpacity: 0.2, curve: 'linear' })),
      ...(bandRows.length ? [
        Plot.areaY(bandRows, { x: 'year', y1: (d) => clampLo(d.p10), y2: (d) => clampLo(d.p90), z: 'era', fill: o.bandColor ?? INK[3], fillOpacity: 0.11, curve: 'linear' }),
        Plot.areaY(bandRows, { x: 'year', y1: (d) => clampLo(d.p25), y2: (d) => clampLo(d.p75), z: 'era', fill: o.bandColor ?? INK[3], fillOpacity: 0.17, curve: 'linear' }),
        ...(o.showMedian !== false ? [Plot.lineY(bandRows.filter((b) => !log || (b.p50 ?? 0) >= lo), { x: 'year', y: 'p50', z: 'era', stroke: INK[3], strokeWidth: 1, strokeDasharray: '4,3' })] : []),
      ] : []),
      // one mark per series: Plot's strokeDasharray is a constant, never a channel
      ...o.series.map((s) => Plot.lineY(rows.filter((r) => r.id === s.id), { x: 'year', y: 'v', z: 'era', stroke: 'color',
        strokeWidth: s.width ?? 2, ...(s.dash ? { strokeDasharray: s.dash } : {}) })),
      Plot.dot(rows.filter((r) => o.series.find((s) => s.id === r.id)?.dots), { x: 'year', y: 'v', r: 3.2, stroke: 'color', strokeWidth: 1.6,
        fill: (d) => (d.partial ? '#0b1e22' : d.color) }),
      ...(o.mark !== undefined ? [
        Plot.ruleX([o.mark], { stroke: 'rgba(242,247,246,.55)', strokeWidth: 1 }),
        Plot.dot(rows.filter((r) => r.year === o.mark), { x: 'year', y: 'v', r: 4.6, fill: 'color', stroke: '#071417', strokeWidth: 1.6 }),
      ] : []),
      ...(ends ? labelMarks(last, log, log ? [lo * 0.9, hi * 1.1] : [Math.min(0, lo), hi * 1.05], (o.height ?? 280) - 50) : []),
      Plot.ruleX(rows, Plot.pointerX({ x: 'year', stroke: 'rgba(242,247,246,.28)' })),
      Plot.tip(rows, Plot.pointerX({ x: 'year', y: 'v', ...tipStyle,
        title: (d) => `${d.label}\n${d.year}${d.partial ? ' (partial)' : ''} · ${fmtV(d.v)}${d.lo !== null && d.hi !== null && (d.lo !== d.v || d.hi !== d.v) ? `\n95 %: ${fmt(d.lo, o.lang)} – ${fmt(d.hi, o.lang)}` : ''}` })),
    ],
  });
}

/** Direct labels at the line ends, nudged apart so they never overlap. A label wraps at 10 em (about 18
 *  characters), so each takes its own number of 11 px lines; the stack is kept inside the plot. */
function labelMarks(last: any[], log: boolean, dom: number[], h: number) {
  const f = (v: number) => (log ? Math.log(v) : v);
  const px = (v: number) => (h * (f(dom[1]) - f(v))) / (f(dom[1]) - f(dom[0]));
  const lines = (t: string) => Math.max(1, Math.ceil((String(t).length * 0.55) / 10));
  const items = last.map((r) => ({ r, y: px(r.v as number), n: lines(r.label) })).sort((a, b) => a.y - b.y);
  const need = (a: { n: number }, b: { n: number }) => (a.n + b.n) * 5.5 + 3; // half of each label's height, plus 3 px
  for (let k = 1; k < items.length; k++) items[k].y = Math.max(items[k].y, items[k - 1].y + need(items[k - 1], items[k]));
  const last1 = items[items.length - 1], over = last1 ? last1.y + last1.n * 5.5 - h : 0;
  if (over > 0) { // ran past the bottom: move the stack up, keeping the gaps
    last1.y -= over;
    for (let k = items.length - 2; k >= 0; k--) items[k].y = Math.min(items[k].y, items[k + 1].y - need(items[k], items[k + 1]));
  }
  return items.map(({ r, y }) => Plot.text([r], { x: 'year', y: 'v', text: 'label', dx: 7, dy: y - px(r.v as number), textAnchor: 'start', fill: INK[1], fontSize: 11, lineWidth: 10 }));
}

/** The height `rankBars` draws for n rows of height rowH (for the box that holds it). */
export const rowsHeight = (n: number, rowH = 24) => n * rowH + 16;

/** Ranked horizontal bars (one series → one colour). Click selects. `rowH` and `fontSize` make a compact list
 *  (Home's panel 6: ten rows a list); the defaults are the Explorer's. */
export function rankBars(o: { rows: { id: string; name: string; sub?: string; v: number | null }[]; color: string; width: number; lang: Lang; unit?: string;
  format?: (v: number) => string; onPick?: (id: string) => void; selected?: string | null; diverging?: boolean; rowH?: number; fontSize?: number }) {
  const rows = o.rows.filter((r) => r.v !== null && Number.isFinite(r.v));
  if (!rows.length) return null;
  const f = o.format ?? ((v: number) => fmt(v, o.lang, o.unit));
  const rh = o.rowH ?? 24, fs = o.fontSize ?? 11, inset = Math.round(rh / 6);
  const h = rowsHeight(rows.length, rh);
  const b = base(o.width, h);
  const p = Plot.plot({
    ...b, style: { ...b.style, fontSize: `${fs}px` }, marginLeft: Math.min(190, o.width * 0.46), marginRight: 64, marginTop: 4, marginBottom: 8, insetLeft: o.diverging ? 52 : 0,
    x: { axis: null, domain: o.diverging ? undefined : [0, (Math.max(...rows.map((r) => r.v as number)) || 1) * 1.02] }, // all zero: bars of no length, not half
    y: { domain: rows.map((r) => r.id), tickFormat: (id: string) => { const r = rows.find((q) => q.id === id)!; return r.name.length > 26 ? r.name.slice(0, 25) + '…' : r.name; }, label: null, tickSize: 0 },
    marks: [
      Plot.barX(rows, { y: 'id', x: 'v', fill: (d) => (d.id === o.selected ? ACCENT : o.color), insetTop: inset, insetBottom: inset, rx: 3 }),
      Plot.text(rows.filter((d) => (d.v as number) >= 0), { y: 'id', x: 'v', text: (d) => f(d.v as number), dx: 5, textAnchor: 'start', fill: INK[2], fontSize: fs - 0.5 }),
      Plot.text(rows.filter((d) => (d.v as number) < 0), { y: 'id', x: 'v', text: (d) => f(d.v as number), dx: -5, textAnchor: 'end', fill: INK[2], fontSize: fs - 0.5 }),
      Plot.tip(rows, Plot.pointerY({ y: 'id', x: 'v', ...tipStyle, title: (d) => `${d.name}${d.sub ? ` · ${d.sub}` : ''}\n${f(d.v as number)}` })),
    ],
  });
  if (o.onPick) { p.addEventListener('click', () => { const v = (p as any).value; if (v) o.onPick!(v.id); }); (p as any).style.cursor = 'pointer'; }
  return p;
}

/** One dot per municipality, by department, for one year; the department median as a tick. A fixed `domain` keeps the
 *  axis still while the years change (Home); `height` fills a panel. With `box`, a semi-transparent box plot lies over
 *  each department's dots: the box from the 25th to the 75th percentile, the median, and whiskers to the furthest
 *  values within 1.5 × the interquartile range (Tukey). Quantiles interpolate linearly, on log values when the scale
 *  is log, so the box is the one the axis shows. */
export function deptStrip(o: { rows: { id: string; name: string; dept: string; v: number | null }[]; depts: string[]; color: string; log: boolean; width: number;
  lang: Lang; unit?: string; selected?: string | null; onPick?: (id: string) => void; height?: number; domain?: [number, number]; box?: boolean }) {
  const rows = o.rows.filter((r) => r.v !== null && Number.isFinite(r.v) && (!o.log || (r.v as number) > 0));
  if (!rows.length) return null;
  const H = o.height ?? o.depts.length * 30 + 40;
  const byDept = (d: string) => rows.filter((r) => r.dept === d).map((r) => r.v as number).sort((a, b) => a - b);
  const tr = o.log ? Math.log : (v: number) => v, un = o.log ? Math.exp : (v: number) => v;
  const q = (s: number[], p: number) => { const h = (s.length - 1) * p, i = Math.floor(h); return s[i] + (s[Math.min(i + 1, s.length - 1)] - s[i]) * (h - i); };
  const boxes = !o.box ? [] : o.depts.map((d) => {
    const v = byDept(d).map(tr);
    if (v.length < 4) return null;
    const q1 = q(v, 0.25), q2 = q(v, 0.5), q3 = q(v, 0.75), k = 1.5 * (q3 - q1);
    const lo = v.find((x) => x >= q1 - k)!, hi = [...v].reverse().find((x) => x <= q3 + k)!;
    return { dept: d, n: v.length, q1: un(q1), q2: un(q2), q3: un(q3), lo: un(lo), hi: un(hi) };
  }).filter((b): b is NonNullable<typeof b> => b !== null);
  const med = o.box ? boxes.map((b) => ({ dept: b.dept, v: b.q2 }))
    : o.depts.map((d) => { const v = byDept(d); return { dept: d, v: v.length ? v[Math.floor((v.length - 1) / 2)] : null }; });
  const bw = ((H - 20 - 26) / o.depts.length) * 0.9; // the band's height, for the box's insets
  const sel = rows.filter((r) => r.id === o.selected);
  const whisker = { stroke: INK[1], strokeOpacity: 0.55, strokeWidth: 1.2 };
  const p = Plot.plot({
    ...base(o.width, H), marginLeft: 92, marginRight: 16, marginBottom: 26,
    x: { type: o.log ? 'log' : 'linear', grid: true, label: null, tickFormat: (v: number) => fmt(v, o.lang), ticks: 5, tickSize: 0, ...(o.domain ? { domain: o.domain } : {}) },
    y: { domain: o.depts, label: null, tickSize: 0 },
    marks: [
      Plot.dot(rows, { x: 'v', y: 'dept', r: 3.2, fill: o.color, fillOpacity: 0.5 }),
      ...(o.box ? [
        Plot.ruleY(boxes, { y: 'dept', x1: 'lo', x2: 'q1', ...whisker }),
        Plot.ruleY(boxes, { y: 'dept', x1: 'q3', x2: 'hi', ...whisker }),
        Plot.tickX(boxes, { x: 'lo', y: 'dept', ...whisker, insetTop: bw * 0.32, insetBottom: bw * 0.32 }),
        Plot.tickX(boxes, { x: 'hi', y: 'dept', ...whisker, insetTop: bw * 0.32, insetBottom: bw * 0.32 }),
        Plot.barX(boxes, { y: 'dept', x1: 'q1', x2: 'q3', fill: INK[1], fillOpacity: 0.1, stroke: INK[1], strokeOpacity: 0.6, strokeWidth: 1.2,
          insetTop: bw * 0.2, insetBottom: bw * 0.2, rx: 2 }),
      ] : []),
      Plot.tickX(med.filter((m) => m.v !== null), { x: 'v', y: 'dept', stroke: INK[1], strokeWidth: 2, ...(o.box ? { insetTop: bw * 0.12, insetBottom: bw * 0.12 } : {}) }),
      Plot.dot(sel, { x: 'v', y: 'dept', r: 6.5, stroke: ACCENT, strokeWidth: 2.2, fill: 'none' }),
      Plot.tip(rows, Plot.pointer({ x: 'v', y: 'dept', ...tipStyle, title: (d) => `${d.name}\n${fmt(d.v as number, o.lang, o.unit)}` })),
    ],
  });
  if (o.onPick) p.addEventListener('click', () => { const v = (p as any).value; if (v) o.onPick!(v.id); });
  return p;
}
