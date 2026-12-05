// The map. MapLibre GL (WebGL) with no third-party tiles: the basemap is our own outlines on the
// night background. Colours travel as feature-state, so changing year never re-uploads geometry.
// If WebGL is unavailable (or the map fails to load), a d3-geo canvas map with the same props
// takes over; it draws the same colours but does not zoom.
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
import { ACCENT, COMPARE, UNDEF } from '../lib/palette';
import 'maplibre-gl/dist/maplibre-gl.css';

export type Level = 'mun' | 'dept' | 'nat';
export type MapProps = {
  topo: any;
  level: Level;
  colors: Record<string, string>;      // mun: ine id → colour; dept: dept name → colour; nat: 'nat' → colour
  undef?: Set<string>;                 // ids drawn with the "not defined" hatch
  selected?: string | null;
  compare?: string[];
  swipe?: { colors: Record<string, string>; undef?: Set<string>; labelA: string; labelB: string } | null;
  imagery?: { url: string; coordinates: [number, number][]; opacity?: number } | null;
  onPick?: (id: string) => void;
  onHover?: (id: string | null, x: number, y: number) => void;
  height?: string;
  fallbackLabel?: string;
  interactive?: boolean;
  /** the canvas's accessible name (default: English) */
  ariaLabel?: string;
};

const BBOX: [[number, number], [number, number]] = [[-69.7, -22.95], [-57.4, -9.62]];
const SRC = { mun: 'mun', dept: 'dept', nat: 'nation' } as const;
const keyOf = (level: Level, f: any) => (level === 'mun' ? f.properties.ine_mun_id : level === 'dept' ? f.properties.dept : 'nat');

function webglOK() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; }
}

function hatchImage(): ImageData {
  const n = 8, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d')!;
  g.fillStyle = UNDEF; g.fillRect(0, 0, n, n);
  g.strokeStyle = 'rgba(169,190,187,.55)'; g.lineWidth = 1.2;
  g.beginPath(); g.moveTo(0, n); g.lineTo(n, 0); g.moveTo(-2, 2); g.lineTo(2, -2); g.moveTo(n - 2, n + 2); g.lineTo(n + 2, n - 2); g.stroke();
  return g.getImageData(0, 0, n, n);
}

function geoms(topo: any) {
  return {
    mun: feature(topo, topo.objects.mun) as any,
    dept: feature(topo, topo.objects.dept) as any,
    nation: feature(topo, topo.objects.nation) as any,
  };
}

/* ------------------------------------------------------------------ MapLibre implementation */
function buildStyle(g: ReturnType<typeof geoms>) {
  g.nation.features.forEach((f: any, i: number) => (f.id = i));
  const fill = (id: string, src: string) => ({ id, type: 'fill', source: src,
    paint: { 'fill-color': ['to-color', ['coalesce', ['feature-state', 'c'], '#0e2125']], 'fill-antialias': true } });
  const hatch = (id: string, src: string) => ({ id, type: 'fill', source: src,
    paint: { 'fill-pattern': 'hatch', 'fill-opacity': ['case', ['boolean', ['feature-state', 'u'], false], 1, 0] } });
  return {
    version: 8,
    sources: {
      mun: { type: 'geojson', data: g.mun, promoteId: 'ine_mun_id' },
      dept: { type: 'geojson', data: g.dept, promoteId: 'dept' },
      nation: { type: 'geojson', data: g.nation },
    },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#071417' } },
      fill('mun-fill', 'mun'), hatch('mun-hatch', 'mun'),
      fill('dept-fill', 'dept'), hatch('dept-hatch', 'dept'),
      fill('nation-fill', 'nation'),
      { id: 'mun-line', type: 'line', source: 'mun', paint: { 'line-color': '#071417', 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.35, 8, 1.2] } },
      { id: 'dept-line', type: 'line', source: 'dept', paint: { 'line-color': 'rgba(242,247,246,.42)', 'line-width': ['interpolate', ['linear'], ['zoom'], 4, 0.7, 8, 1.6] } },
      { id: 'nation-line', type: 'line', source: 'nation', paint: { 'line-color': 'rgba(242,247,246,.6)', 'line-width': 1.2 } },
      { id: 'hover-line', type: 'line', source: 'mun', paint: { 'line-color': '#f2f7f6', 'line-width': 1.6, 'line-opacity': ['case', ['boolean', ['feature-state', 'h'], false], 1, 0] } },
      { id: 'dept-hover-line', type: 'line', source: 'dept', paint: { 'line-color': '#f2f7f6', 'line-width': 1.8, 'line-opacity': ['case', ['boolean', ['feature-state', 'h'], false], 1, 0] } },
      { id: 'cmp-line', type: 'line', source: 'mun', paint: { 'line-color': ['to-color', ['coalesce', ['feature-state', 'k'], '#000']], 'line-width': 2.4, 'line-opacity': ['case', ['boolean', ['feature-state', 'kOn'], false], 1, 0] } },
      { id: 'sel-halo', type: 'line', source: 'mun', paint: { 'line-color': '#071417', 'line-width': 5, 'line-opacity': ['case', ['boolean', ['feature-state', 's'], false], 0.9, 0] } },
      { id: 'sel-line', type: 'line', source: 'mun', paint: { 'line-color': ACCENT, 'line-width': 2.6, 'line-opacity': ['case', ['boolean', ['feature-state', 's'], false], 1, 0] } },
      { id: 'dept-sel-line', type: 'line', source: 'dept', paint: { 'line-color': ACCENT, 'line-width': 2.6, 'line-opacity': ['case', ['boolean', ['feature-state', 's'], false], 1, 0] } },
    ],
  };
}

function paintMap(map: any, g: any, level: Level, colors: Record<string, string>, undef: Set<string> | undefined) {
  const vis = (id: string, on: boolean) => map.getLayer(id) && map.setLayoutProperty(id, 'visibility', on ? 'visible' : 'none');
  vis('mun-fill', level === 'mun'); vis('mun-hatch', level === 'mun');
  vis('dept-fill', level === 'dept'); vis('dept-hatch', level === 'dept');
  vis('nation-fill', level === 'nat'); vis('mun-line', level === 'mun');
  if (level === 'mun') for (const f of g.mun.features) { const k = f.properties.ine_mun_id; map.setFeatureState({ source: 'mun', id: k }, { c: colors[k] ?? UNDEF, u: !!undef?.has(k) }); }
  if (level === 'dept') for (const f of g.dept.features) { const k = f.properties.dept; map.setFeatureState({ source: 'dept', id: k }, { c: colors[k] ?? UNDEF, u: !!undef?.has(k) }); }
  if (level === 'nat') map.setFeatureState({ source: 'nation', id: 0 }, { c: colors.nat ?? UNDEF });
}

/* ------------------------------------------------------------------ canvas fallback */
function CanvasMap(p: MapProps & { g: ReturnType<typeof geoms> }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const paths = useRef<{ key: string; path: Path2D; level: Level }[]>([]);
  const [size, setSize] = useState({ w: 600, h: 600 });
  useEffect(() => {
    const el = ref.current!.parentElement!;
    const ro = new ResizeObserver(() => setSize({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el); return () => ro.disconnect();
  }, []);
  // the projected outlines depend on the size and level only: computed once, not on every redraw (the home hero
  // redraws the map every year while it plays)
  const shapes = useMemo(() => {
    const path = geoPath(geoMercator().fitExtent([[12, 12], [size.w - 12, size.h - 12]], p.g.nation));
    const coll = p.level === 'mun' ? p.g.mun : p.level === 'dept' ? p.g.dept : p.g.nation;
    return {
      fills: coll.features.map((f: any) => ({ key: keyOf(p.level, f), path: new Path2D(path(f) || ''), level: p.level })),
      depts: p.g.dept.features.map((f: any) => new Path2D(path(f) || '')),
    };
  }, [size.w, size.h, p.level, p.g]);
  useEffect(() => {
    const cv = ref.current!, dpr = window.devicePixelRatio || 1;
    cv.width = size.w * dpr; cv.height = size.h * dpr;
    const ctx = cv.getContext('2d')!; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#071417'; ctx.fillRect(0, 0, size.w, size.h);
    paths.current = shapes.fills;
    for (const { key, path: pth } of shapes.fills) {
      ctx.fillStyle = p.colors[key] ?? UNDEF; ctx.fill(pth);
      if (p.undef?.has(key)) { ctx.save(); ctx.clip(pth); ctx.strokeStyle = 'rgba(169,190,187,.5)'; ctx.lineWidth = 1;
        for (let x = -size.h; x < size.w; x += 7) { ctx.beginPath(); ctx.moveTo(x, size.h); ctx.lineTo(x + size.h, 0); ctx.stroke(); } ctx.restore(); }
    }
    ctx.lineWidth = 0.5; ctx.strokeStyle = '#071417';
    if (p.level === 'mun') for (const f of shapes.fills) ctx.stroke(f.path);
    ctx.lineWidth = 0.9; ctx.strokeStyle = 'rgba(242,247,246,.42)';
    for (const d of shapes.depts) ctx.stroke(d);
    const sel = paths.current.find((x) => x.key === p.selected);
    if (sel) { ctx.lineWidth = 2.4; ctx.strokeStyle = ACCENT; ctx.stroke(sel.path); }
    (p.compare || []).forEach((k, i) => { const c = paths.current.find((x) => x.key === k); if (c) { ctx.lineWidth = 2; ctx.strokeStyle = COMPARE[(i + 1) % COMPARE.length]; ctx.stroke(c.path); } });
  }, [shapes, p.colors, p.level, p.selected, p.undef, p.compare]);
  const hit = (e: MouseEvent) => {
    const r = ref.current!.getBoundingClientRect(), ctx = ref.current!.getContext('2d')!;
    const x = e.clientX - r.left, y = e.clientY - r.top, dpr = window.devicePixelRatio || 1;
    ctx.save(); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const f = paths.current.find((q) => ctx.isPointInPath(q.path, x * dpr, y * dpr) || ctx.isPointInPath(q.path, x, y));
    ctx.restore();
    return { f, x, y };
  };
  return (
    <canvas ref={ref} style={{ width: '100%', height: '100%', display: 'block', cursor: p.interactive === false ? 'default' : 'pointer' }}
      role="img" aria-label={p.ariaLabel ?? "Map of Bolivia's municipalities"}
      onMouseMove={(e) => { if (p.interactive === false) return; const { f, x, y } = hit(e); p.onHover?.(f ? f.key : null, x, y); }}
      onMouseLeave={() => p.onHover?.(null, 0, 0)}
      onClick={(e) => { if (p.interactive === false) return; const { f } = hit(e); if (f) p.onPick?.(f.key); }} />
  );
}

/* ------------------------------------------------------------------ public component */
export default function MapView(p: MapProps) {
  const box = useRef<HTMLDivElement>(null), boxB = useRef<HTMLDivElement>(null);
  const mapA = useRef<any>(null), mapB = useRef<any>(null);
  const g = useRef<ReturnType<typeof geoms> | null>(null);
  const [mode, setMode] = useState<'pending' | 'gl' | 'canvas'>('pending');
  const [ready, setReady] = useState(false);
  const [split, setSplit] = useState(0.5);
  const hoverRef = useRef<{ src: string; id: string } | null>(null);
  const props = useRef(p); props.current = p;
  if (!g.current) g.current = geoms(p.topo);

  // create the GL map once
  useEffect(() => {
    if (p.interactive === false || !webglOK()) { setMode('canvas'); return; }
    let dead = false;
    import('maplibre-gl').then((mod) => {
      if (dead) return;
      const maplibregl: any = (mod as any).default ?? mod;
      try {
        const map = new maplibregl.Map({ container: box.current!, style: buildStyle(g.current!), bounds: BBOX as any,
          fitBoundsOptions: { padding: 24 }, attributionControl: false, dragRotate: false, pitchWithRotate: false, touchPitch: false,
          maxBounds: [[-80, -30], [-48, -2]], minZoom: 3.5, maxZoom: 11, cooperativeGestures: true });
        map.touchZoomRotate.disableRotation();
        map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
        const timer = setTimeout(() => { if (!map.loaded()) { map.remove(); setMode('canvas'); } }, 8000);
        map.on('error', (e: any) => { console.warn('[NTL4Bolivia map]', e?.error?.message ?? e); if (!map.loaded()) { clearTimeout(timer); try { map.remove(); } catch {} setMode('canvas'); } else console.warn(e?.error); });
        map.on('load', () => {
          clearTimeout(timer);
          map.addImage('hatch', hatchImage());
          mapA.current = map; setMode('gl'); setReady(true);
        });
        const move = (src: string, e: any) => {
          const f = e.features?.[0]; const id = f ? (src === 'mun' ? f.properties.ine_mun_id : f.properties.dept) : null;
          if (hoverRef.current && (hoverRef.current.id !== id)) map.setFeatureState({ source: hoverRef.current.src, id: hoverRef.current.id }, { h: false });
          if (id) { map.setFeatureState({ source: src, id }, { h: true }); hoverRef.current = { src, id }; }
          map.getCanvas().style.cursor = id ? 'pointer' : '';
          props.current.onHover?.(id, e.point.x, e.point.y);
        };
        const leave = () => { if (hoverRef.current) map.setFeatureState({ source: hoverRef.current.src, id: hoverRef.current.id }, { h: false }); hoverRef.current = null; map.getCanvas().style.cursor = ''; props.current.onHover?.(null, 0, 0); };
        map.on('mousemove', 'mun-fill', (e: any) => move('mun', e)); map.on('mouseleave', 'mun-fill', leave);
        map.on('mousemove', 'dept-fill', (e: any) => move('dept', e)); map.on('mouseleave', 'dept-fill', leave);
        map.on('click', 'mun-fill', (e: any) => props.current.onPick?.(e.features[0].properties.ine_mun_id));
        map.on('click', 'dept-fill', (e: any) => props.current.onPick?.(e.features[0].properties.dept));
      } catch (err) { console.warn('MapLibre failed, using the canvas map', err); setMode('canvas'); }
    }).catch(() => setMode('canvas'));
    return () => { dead = true; mapA.current?.remove(); mapB.current?.remove(); mapA.current = mapB.current = null; };
  }, []);

  // colours, selection, compare outlines
  useEffect(() => {
    const map = mapA.current; if (!ready || !map) return;
    // start clean (selection and compare outlines included), then paint
    map.removeFeatureState({ source: 'mun' });
    map.removeFeatureState({ source: 'dept' });
    paintMap(map, g.current, p.level, p.colors, p.undef);
    if (p.level === 'mun') {
      if (p.selected) map.setFeatureState({ source: 'mun', id: p.selected }, { s: true });
      (p.compare || []).forEach((k, i) => map.setFeatureState({ source: 'mun', id: k }, { k: COMPARE[(i + 1) % COMPARE.length], kOn: true }));
    }
    if (p.level === 'dept' && p.selected) map.setFeatureState({ source: 'dept', id: p.selected }, { s: true });
  }, [ready, p.colors, p.level, p.selected, p.undef, p.compare]);

  // imagery layer (one image per year, EPSG:3857)
  useEffect(() => {
    const map = mapA.current; if (!ready || !map) return;
    if (map.getLayer('img')) map.removeLayer('img');
    if (map.getSource('img')) map.removeSource('img');
    if (p.imagery) {
      map.addSource('img', { type: 'image', url: p.imagery.url, coordinates: p.imagery.coordinates });
      map.addLayer({ id: 'img', type: 'raster', source: 'img', paint: { 'raster-opacity': p.imagery.opacity ?? 1, 'raster-resampling': 'nearest', 'raster-fade-duration': 0 } }, 'mun-line');
    }
    for (const id of ['mun-fill', 'dept-fill', 'nation-fill']) map.setPaintProperty(id, 'fill-opacity', p.imagery ? 0 : 1);
  }, [ready, p.imagery?.url]);

  // swipe: a second map, clipped, following the first
  useEffect(() => {
    if (!ready || !p.swipe) { mapB.current?.remove(); mapB.current = null; return; }
    let dead = false;
    import('maplibre-gl').then((mod) => {
      if (dead || mapB.current) return;
      const maplibregl: any = (mod as any).default ?? mod;
      const a = mapA.current;
      const b = new maplibregl.Map({ container: boxB.current!, style: buildStyle(g.current!), center: a.getCenter(), zoom: a.getZoom(), attributionControl: false, interactive: false });
      b.on('load', () => { b.addImage('hatch', hatchImage()); mapB.current = b; paintMap(b, g.current, props.current.level, props.current.swipe!.colors, props.current.swipe!.undef); });
      const sync = () => b.jumpTo({ center: a.getCenter(), zoom: a.getZoom() });
      a.on('move', sync);
    });
    return () => { dead = true; };
  }, [ready, !!p.swipe]);
  useEffect(() => { if (mapB.current && p.swipe) paintMap(mapB.current, g.current, p.level, p.swipe.colors, p.swipe.undef); }, [p.swipe?.colors, p.level]);

  return (
    <div class="relative w-full overflow-hidden rounded-2xl bg-night" style={{ height: p.height ?? '100%' }}>
      {mode !== 'canvas' && <div ref={box} style={{ position: 'absolute', inset: 0 }} />}
      {mode === 'gl' && p.swipe && (
        <>
          <div ref={boxB} style={{ position: 'absolute', inset: 0, pointerEvents: 'none', clipPath: `inset(0 0 0 ${split * 100}%)` }} />
          <div class="absolute top-0 bottom-0 w-[2px] bg-ink/80 pointer-events-none" style={{ left: `${split * 100}%` }} />
          <input type="range" min={0.05} max={0.95} step={0.005} value={split} aria-label="Swipe position"
            onInput={(e) => setSplit(+(e.target as HTMLInputElement).value)}
            class="absolute inset-x-0 bottom-3 mx-auto w-[60%] accent-[#dc4a63]" />
          <span class="chip absolute top-3 left-3 bg-night/80">{p.swipe.labelA}</span>
          <span class="chip absolute top-3 right-14 bg-night/80">{p.swipe.labelB}</span>
        </>
      )}
      {mode === 'canvas' && (
        <div class="absolute inset-0">
          <CanvasMap {...p} g={g.current!} />
          {p.interactive !== false && p.fallbackLabel && <span class="chip absolute top-3 right-3 bg-night/80">{p.fallbackLabel}</span>}
        </div>
      )}
    </div>
  );
}

export { CanvasMap, geoms };
