// Home, panel 4: the 343 units as a treemap nested in their nine departments. A box's area is its people (the 2024
// census) and its colour is the dataset's value in the timeline's year, on panel 2's scale (the hero passes panel 2's
// colours), so the two panels always agree. Departments and municipalities are sorted by population; the layout
// depends only on the panel's size, so the boxes stay put while the years play and the dataset changes.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { hierarchy, treemap, treemapSquarify } from 'd3-hierarchy';
import { ACCENT, INK, UNDEF } from '../lib/palette';
import { pct, type Lang } from '../lib/format';
import type { Meta } from '../lib/data';

const INSET = 10; // inside the panel's rounded corners
const HEAD = 17;  // a department's label strip
const LINE = '#071417'; // the maps' background, used between boxes as the municipal map uses it between shapes

type Rect = { x0: number; y0: number; x1: number; y1: number };
type DeptBox = Rect & { code: number; name: string; share: number; head: boolean };
type UnitBox = Rect & { id: string; name: string; pop: number };

/** Dark text on light fills, light text on dark ones: the switch at a relative luminance of 0.18 is where both inks
 *  give the same contrast (on #e05533, dark text 4.9:1 against light 3.5:1). */
function inkOn(hex: string) {
  const c = hex.replace('#', '');
  if (c.length !== 6) return INK[1];
  const [r, g, b] = [0, 2, 4].map((k) => { const v = parseInt(c.slice(k, k + 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.18 ? LINE : INK[1];
}
/** A label cut to the width it has (about 0.6 em a character): whole, or cut with "…" when at least `min` characters
 *  stay before it (a stub like "San I…" names nothing; the hover label does), else nothing. */
function fit(s: string, w: number, px: number, min = 3) {
  const n = Math.floor(w / (px * 0.6));
  return n >= s.length ? s : n - 1 < min ? '' : `${s.slice(0, n - 1).trimEnd()}…`;
}
const compact = (v: number, lang: Lang) => new Intl.NumberFormat(lang === 'es' ? 'es-BO' : 'en-US', { notation: 'compact', maximumFractionDigits: v >= 1e6 ? 1 : 0 }).format(v);
/** An outline inside a box, inset by k, and at least 6 px a side, so a unit of a pixel or two still shows it. */
function outline(u: Rect, k: number) {
  const w = Math.max(6, u.x1 - u.x0 - 2 * k), h = Math.max(6, u.y1 - u.y0 - 2 * k);
  return { x: (u.x0 + u.x1 - w) / 2, y: (u.y0 + u.y1 - h) / 2, width: w, height: h };
}
/** A department's label: its name and share of the people, or just the name when both do not fit. */
function deptLabel(name: string, share: string, w: number) { const full = `${name} · ${share}`; return fit(full, w, 11) === full ? full : fit(name, w, 11); }

export default function PopTreemap({ lang, meta, colors, sel, onPick, onHover, label }: {
  lang: Lang; meta: Meta | null; colors: Record<string, string>; sel: string; label: string;
  onPick: (id: string) => void; onHover: (id: string | null, x: number, y: number) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ w: 0, h: 0 });
  const [hv, setHv] = useState<string | null>(null); // the box under the pointer, outlined
  useEffect(() => {
    const el = box.current!; const ro = new ResizeObserver(() => setSize({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el); return () => ro.disconnect();
  }, []);

  const lay = useMemo(() => {
    if (!meta || size.w < 60 || size.h < 60) return null;
    const total = meta.units.reduce((a, u) => a + u.popc24, 0);
    const heads = new Set<number>(); // the departments tall enough for a label strip (on a phone Pando is not: a strip
    // there would leave its 15 units no height at all)
    const root = hierarchy<any>({ children: meta.depts.map((d) => ({ code: d.code, name: d.name, children: meta.units.filter((u) => u.d === d.code) })) })
      .sum((n: any) => n.popc24 ?? 0)
      .sort((a: any, b: any) => b.value - a.value);
    treemap<any>().tile(treemapSquarify).size([size.w - 2 * INSET, size.h - 2 * INSET]).round(true)
      .paddingInner((n: any) => (n.depth === 0 ? 3 : 0))
      .paddingOuter((n: any) => (n.depth === 1 ? 1 : 0))
      .paddingTop((n: any) => { // d3 reads it once the department's own box is placed
        if (n.depth !== 1) return 0;
        if (n.y1 - n.y0 < HEAD + 12) return 1;
        heads.add(n.data.code); return HEAD;
      })(root);
    const depts: DeptBox[] = (root.children ?? []).map((d: any) => ({ x0: d.x0, y0: d.y0, x1: d.x1, y1: d.y1, code: d.data.code, name: d.data.name, share: d.value / total, head: heads.has(d.data.code) }));
    const units: UnitBox[] = root.leaves().map((l: any) => ({ x0: l.x0, y0: l.y0, x1: l.x1, y1: l.y1, id: l.data.i, name: l.data.n, pop: l.data.popc24 }));
    return { depts, units };
  }, [meta, size.w, size.h]);

  const at = (e: MouseEvent) => {
    const r = box.current!.getBoundingClientRect();
    return { id: (e.target as Element).getAttribute?.('data-id'), x: e.clientX - r.left, y: e.clientY - r.top };
  };
  const s = lay?.units.find((u) => u.id === sel);
  return (
    <div ref={box} class="absolute inset-0">
      {lay && (
        <svg width={size.w} height={size.h} class="block cursor-pointer" role="img" aria-label={label}
          onMouseMove={(e) => { const h = at(e); setHv(h.id ?? null); onHover(h.id, h.x, h.y); }} onMouseLeave={() => { setHv(null); onHover(null, 0, 0); }}
          onClick={(e) => { const h = at(e); if (h.id) onPick(h.id); }}>
          <g transform={`translate(${INSET},${INSET})`}>
            {lay.depts.map((d) => (
              <g key={d.code}>
                <rect x={d.x0} y={d.y0} width={d.x1 - d.x0} height={d.y1 - d.y0} rx={3} fill="rgba(242,247,246,.04)" stroke="rgba(242,247,246,.42)" stroke-width={0.9} />
                {d.head && <text x={d.x0 + 5} y={d.y0 + 12} fill={INK[2]} font-size="11" font-weight="600" pointer-events="none">
                  {deptLabel(d.name, pct(d.share, lang, 0), d.x1 - d.x0 - 8)}</text>}
              </g>
            ))}
            {lay.units.map((u) => (
              <rect key={u.id} data-id={u.id} x={u.x0} y={u.y0} width={Math.max(0, u.x1 - u.x0)} height={Math.max(0, u.y1 - u.y0)}
                fill={colors[u.id] ?? UNDEF} stroke={LINE} stroke-width={0.5} />
            ))}
            {lay.units.filter((u) => u.x1 - u.x0 >= 30 && u.y1 - u.y0 >= 20).map((u) => {
              const w = u.x1 - u.x0, h = u.y1 - u.y0, ink = inkOn(colors[u.id] ?? UNDEF), name = fit(u.name, w - 7, 11, 7);
              return name && (
                <g key={`l${u.id}`} pointer-events="none" fill={ink}>
                  <text x={u.x0 + 4} y={u.y0 + 13} font-size="11" font-weight="600">{name}</text>
                  {h >= 34 && <text x={u.x0 + 4} y={u.y0 + 26} font-size="10" opacity={0.8}>{compact(u.pop, lang)}</text>}
                </g>
              );
            })}
            {(() => { const u = hv && hv !== sel ? lay.units.find((q) => q.id === hv) : null; return u && (
              <rect {...outline(u, 0.75)} fill="none" stroke={INK[1]} stroke-width={1.5} pointer-events="none" />); })()}
            {s && <rect {...outline(s, 1.2)} fill="none" stroke={ACCENT} stroke-width={2.4} pointer-events="none" />}
          </g>
        </svg>
      )}
      {!lay && <div class="w-full h-full animate-pulse bg-surface-1/40" />}
    </div>
  );
}
