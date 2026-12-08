// Draws one exported Plotly figure (geometrics' own, dark theme) on the site's surface: transparent background,
// the site's font. plotly.js is imported on demand, so only the pages that show a figure download it.
import { useEffect, useRef, useState } from 'preact/hooks';

export default function PlotlyFig({ src, height }: { src: string; height: number }) {
  const el = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  useEffect(() => {
    let gone = false;
    let P: any = null;
    (async () => {
      try {
        const [mod, fig] = await Promise.all([
          import('plotly.js-dist-min'),
          fetch(src).then((r) => { if (!r.ok) throw new Error(`${r.status} ${src}`); return r.json(); }),
        ]);
        if (gone || !el.current) return;
        P = (mod as any).default ?? mod;
        const lay = fig.layout ?? {};
        const layout = {
          ...lay, autosize: true, height: lay.height ?? height,
          paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
          font: { ...(lay.font ?? {}), family: '"Inter Variable", Inter, system-ui, sans-serif' },
        };
        for (const k of Object.keys(layout)) if (/^geo\d*$/.test(k)) (layout as any)[k] = { ...(layout as any)[k], bgcolor: 'rgba(0,0,0,0)' };
        await P.newPlot(el.current, fig.data, layout, {
          responsive: true, displaylogo: false, modeBarButtonsToRemove: ['select2d', 'lasso2d', 'toImage'],
        });
        if (!gone) setState('ready');
      } catch (e) {
        console.error('figure', src, e);
        if (!gone) setState('error');
      }
    })();
    return () => { gone = true; if (P && el.current) P.purge(el.current); };
  }, [src]);
  return (
    <div style={{ minHeight: `${height}px`, position: 'relative' }}>
      <div ref={el} style={{ width: '100%' }} />
      {state !== 'ready' && (
        <div class="absolute inset-0 grid place-items-center text-[13px] text-ink-3">
          {state === 'loading' ? 'Loading the interactive figure…' : 'The figure could not be loaded.'}
        </div>
      )}
    </div>
  );
}
