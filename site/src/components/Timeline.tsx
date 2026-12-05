// Year timeline with the era rail. The same marks as the charts: the seam is a gap between the two
// era segments, partial years are hollow, the January 2017 input step is a dotted tick. In a
// reharmonized dataset a dashed joint marks the link across the gap and the 2017 tick goes: the step
// is removed there.
import { useEffect, useRef, useState } from 'preact/hooks';
import { YEARS, isPartial, STEP_2017, eraOf, eraBreak, isRH, seriesOf, type DS } from '../lib/eras';
import { t } from '../i18n/ui';
import type { Lang } from '../lib/format';

type Props = { ds: DS; lang: Lang; year: number; onYear: (y: number) => void; from?: number | null; onFrom?: (y: number) => void; mode: 'level' | 'change' | 'swipe';
  /** Controlled play state (the Home hero): when given, the parent owns it. `want` is the reader's choice, which the
   *  button shows and toggles; `playing` (whether the years run) can be off meanwhile, e.g. while the frames load. */
  playing?: boolean; want?: boolean; onPlaying?: (p: boolean) => void;
  /** Space and the arrow keys anywhere on the page (default true; off on Home, where Space scrolls). */
  keyboard?: boolean;
  /** Start again at 1992 after a hold on 2024, instead of stopping. */
  loop?: boolean };

export default function Timeline({ ds, lang, year, onYear, from, onFrom, mode, keyboard = true, loop = false, ...p }: Props) {
  const s = t(lang);
  const [own, setOwn] = useState(false);
  const playing = p.playing ?? own;
  const on = p.want ?? playing; // what the button shows: Pause while the reader wants playback
  const setPlaying = (v: boolean) => (p.onPlaying ? p.onPlaying(v) : setOwn(v));
  const [banner, setBanner] = useState(false);
  const yr = useRef(year); yr.current = year;
  const [s0, s1] = eraBreak(ds);
  const br = isRH(ds);
  const viirs = seriesOf(ds) === 'viirs-like';

  useEffect(() => {
    if (!playing) return;
    let to: any;
    const step = () => {
      const y = yr.current;
      if (y >= 2024) {
        if (!loop) { setPlaying(false); return; }
        onYear(1992); to = setTimeout(step, 480); return;
      }
      const next = y + 1;
      onYear(next);
      if (next === s1) { setBanner(true); to = setTimeout(() => { setBanner(false); step(); }, 1500); }
      else to = setTimeout(step, next === 2024 && loop ? 2600 : 480);
    };
    to = setTimeout(step, 300);
    return () => { clearTimeout(to); setBanner(false); };
  }, [playing, ds]);

  useEffect(() => {
    if (!keyboard) return;
    const k = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (['INPUT', 'SELECT', 'TEXTAREA', 'BUTTON'].includes(tag) && e.key === ' ') return;
      if (['INPUT', 'SELECT', 'TEXTAREA'].includes(tag)) return;
      if (e.key === 'ArrowRight') { onYear(Math.min(2024, yr.current + 1)); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { onYear(Math.max(1992, yr.current - 1)); e.preventDefault(); }
      if (e.key === ' ') { e.preventDefault(); if (yr.current >= 2024 && !playing) onYear(1992); setPlaying(!playing); }
    };
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k);
  }, [playing, keyboard]);

  const toggle = () => { if (!on && year >= 2024) onYear(1992); setPlaying(!on); };
  const eraNames = (br ? s.eraRH : s.era)[seriesOf(ds)];
  const pos = (y: number) => ((y - 1992) + (y > s0 ? 0.6 : 0)) / (32.6) * 100; // a small gap at the seam
  const banner_ = br ? s.rh.linkBanner : s.seamBanner;
  return (
    <div class="card relative px-4 pt-3 pb-3 select-none">
      <div class="flex items-center gap-3">
        <button class="btn !p-0 w-9 h-9 justify-center shrink-0" onClick={toggle} aria-label={on ? s.pause : s.play} title={keyboard ? `${on ? s.pause : s.play} (Space)` : on ? s.pause : s.play}>
          {on
            ? <svg width="14" height="14" viewBox="0 0 14 14"><rect x="2" y="1" width="3.5" height="12" rx="1" fill="currentColor" /><rect x="8.5" y="1" width="3.5" height="12" rx="1" fill="currentColor" /></svg>
            : <svg width="14" height="14" viewBox="0 0 14 14"><path d="M3 1.5v11l9-5.5z" fill="currentColor" /></svg>}
        </button>
        <div class="text-[26px] font-semibold num w-[64px] tabular-nums" aria-live={playing ? 'off' : 'polite'}>{year}</div>
        {mode !== 'level' && from !== null && from !== undefined && (
          <div class="text-[12px] text-ink-2 hidden sm:block">{s.from} <span class="text-ink font-semibold num">{from}</span> → {s.to} <span class="text-ink font-semibold num">{year}</span></div>
        )}
        {/* above the card, so it never widens the row on a phone nor moves the layout */}
        {banner && <div class="absolute right-3 top-0 -translate-y-[calc(100%+8px)] max-w-[calc(100%-1.5rem)] chip !rounded-xl !whitespace-normal !leading-snug !text-[12px] !border-rose/70 !text-ink shadow-xl pointer-events-none" style={{ background: 'color-mix(in srgb, var(--color-rose) 22%, var(--color-surface-1))' }} role="status">{banner_}</div>}
      </div>
      <div class="relative mt-2 h-[46px]" role="group" aria-label={s.year}>
        {/* ticks */}
        {YEARS.map((y) => {
          const sel = y === year, isFrom = mode !== 'level' && y === from;
          const partial = isPartial(ds, y);
          return (
            <button key={y} class="absolute top-0 -translate-x-1/2 h-[26px] w-[14px] flex items-end justify-center group"
              style={{ left: `${pos(y)}%` }} aria-label={`${y}`} aria-pressed={sel}
              onClick={(e) => { if (mode !== 'level' && (e.shiftKey || e.altKey) && onFrom) onFrom(y); else onYear(y); }}
              title={`${y}${partial ? ` · ${s.badge.partial}` : ''}${y === STEP_2017 && !br ? ` · ${s.step2017}` : ''}`}>
              <span class={`block rounded-full transition-all ${sel ? 'w-[10px] h-[10px] bg-rose' : isFrom ? 'w-[9px] h-[9px] bg-ink' : partial ? 'w-[7px] h-[7px] border border-ink-2' : 'w-[5px] h-[5px] bg-ink-3 group-hover:bg-ink'}`} />
            </button>
          );
        })}
        {/* 2017 step */}
        {!br && <span class="absolute top-[6px] h-[22px] border-l border-dotted border-ink-3/70" style={{ left: `${(pos(2016) + pos(2017)) / 2}%` }} title={s.step2017} />}
        {/* era rail: two segments with a gap; joined by a dashed link where the eras are linked */}
        <div class="absolute left-0 right-0 top-[30px] h-[4px]">
          <div class="absolute h-full rounded-full" style={{ left: `${pos(1992) - 0.8}%`, width: `${pos(s0) - pos(1992) + 1.6}%`, background: viirs ? 'rgba(217,138,38,.35)' : 'rgba(39,170,156,.55)' }} />
          <div class="absolute h-full rounded-full" style={{ left: `${pos(s1) - 0.8}%`, width: `${pos(2024) - pos(s1) + 1.6}%`, background: viirs ? 'rgba(217,138,38,.9)' : 'rgba(39,170,156,.25)' }} />
          {br && <span class="absolute top-[-3px] h-[10px] border-l-2 border-dashed border-ink-2" style={{ left: `${(pos(s0) + pos(s1)) / 2}%` }} title={s.rh.linkBanner} />}
        </div>
        {/* each label within its era's width (the reharmonized names are long; on a phone they would overlap) */}
        <div class="absolute top-[36px] text-[10.5px] text-ink-3 truncate" style={{ left: `${pos(1992) - 0.8}%`, maxWidth: `${pos(s0) - pos(1992) + 1.6}%` }} title={`1992 · ${eraNames[0]}`}>1992 · {eraNames[0]}</div>
        <div class="absolute top-[36px] text-[10.5px] text-ink-3 text-right truncate" style={{ right: `${100 - pos(2024) - 0.8}%`, maxWidth: `${pos(2024) - pos(s1) + 1.6}%` }} title={`${eraNames[1]} · 2024`}>{eraNames[1]} · 2024</div>
      </div>
      {mode !== 'level' && <p class="text-[11px] text-ink-3 mt-1">{lang === 'es' ? 'Clic = año final · Mayús+clic = año inicial (dentro de la misma era)' : 'Click = end year · Shift+click = start year (within one era)'}</p>}
      <span class="sr-only">{eraOf(ds, year) === 1 ? eraNames[0] : eraNames[1]}</span>
    </div>
  );
}
