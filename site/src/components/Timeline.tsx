// Year timeline with the era rail, in one slim row: play, the year, and the track of the 33 years with a hairline era
// rail and a small caption naming the two eras (on a phone the track takes a line of its own). The same marks as the
// charts: the seam is a gap between the two era segments, partial years are hollow, the January 2017 input step is a
// dotted tick. In a reharmonized dataset a dashed joint marks the link across the gap and the 2017 tick goes: the step
// is removed there. When playback crosses the seam, the second era's caption and rail light up for the pause.
import { useEffect, useId, useRef, useState } from 'preact/hooks';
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
  // The latest callbacks, for the timers and the key listener, which outlive a render: the Explorer's onYear reads its
  // current start year, and a stale one put the change window back to the start year the page opened with.
  const cb = useRef({ onYear, setPlaying }); cb.current = { onYear, setPlaying };
  const [s0, s1] = eraBreak(ds);
  const br = isRH(ds);
  const viirs = seriesOf(ds) === 'viirs-like';

  useEffect(() => {
    if (!playing) return;
    let to: any;
    const step = () => {
      const y = yr.current;
      if (y >= 2024) {
        if (!loop) { cb.current.setPlaying(false); return; }
        cb.current.onYear(1992); to = setTimeout(step, 480); return;
      }
      const next = y + 1;
      cb.current.onYear(next);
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
      if (e.key === 'ArrowRight') { cb.current.onYear(Math.min(2024, yr.current + 1)); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { cb.current.onYear(Math.max(1992, yr.current - 1)); e.preventDefault(); }
      if (e.key === ' ') { e.preventDefault(); if (yr.current >= 2024 && !playing) cb.current.onYear(1992); cb.current.setPlaying(!playing); }
    };
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k);
  }, [playing, keyboard]);

  const toggle = () => { if (!on && year >= 2024) onYear(1992); setPlaying(!on); };
  const eraNames = s.eraShort;
  const pos = (y: number) => ((y - 1992) + (y > s0 ? 0.6 : 0)) / (32.6) * 100; // a small gap at the seam
  const banner_ = br ? s.rh.linkBanner : s.seamBanner;
  const range = mode !== 'level';
  const hint = range ? (lang === 'es' ? 'Clic = año final · Mayús+clic = año inicial (dentro de la misma era)' : 'Click = end year · Shift+click = start year (within one era)') : '';
  const hintId = useId();
  const playTitle = `${on ? s.pause : s.play}${keyboard ? ' (Space)' : ''}${hint ? ` · ${hint}` : ''}`;
  const era2 = banner ? 'var(--color-rose)' : viirs ? 'rgba(217,138,38,.9)' : 'rgba(39,170,156,.25)';
  return (
    <div class="card px-3 py-2 select-none">
      <div class="flex flex-wrap sm:flex-nowrap items-center gap-x-3 gap-y-1.5">
        <button class="btn !p-0 w-8 h-8 justify-center shrink-0" onClick={toggle} aria-label={on ? s.pause : s.play} title={playTitle}>
          {on
            ? <svg width="12" height="12" viewBox="0 0 14 14"><rect x="2" y="1" width="3.5" height="12" rx="1" fill="currentColor" /><rect x="8.5" y="1" width="3.5" height="12" rx="1" fill="currentColor" /></svg>
            : <svg width="12" height="12" viewBox="0 0 14 14"><path d="M3 1.5v11l9-5.5z" fill="currentColor" /></svg>}
        </button>
        <div class="text-[16px] font-semibold num tabular-nums w-[40px] shrink-0" aria-live={playing ? 'off' : 'polite'}>{year}</div>
        {range && from !== null && from !== undefined && (
          <div class="text-[12px] text-ink-2 shrink-0 whitespace-nowrap" title={hint}>{s.from} <span class="text-ink font-semibold num">{from}</span> → {s.to} <span class="text-ink font-semibold num">{year}</span></div>
        )}
        {/* the padding keeps the end dots and the era captions clear of the year and of the card's edge */}
        <div class="min-w-0 basis-full sm:basis-auto sm:flex-1 h-[38px] px-2" role="group" aria-label={s.year} aria-describedby={range ? hintId : undefined}>
          <div class="relative h-full">
            {/* ticks */}
            {YEARS.map((y) => {
              const sel = y === year, isFrom = range && y === from;
              const partial = isPartial(ds, y);
              return (
                <button key={y} class="absolute top-0 -translate-x-1/2 h-[20px] w-[14px] flex items-center justify-center group"
                  style={{ left: `${pos(y)}%` }} aria-label={`${y}`} aria-pressed={sel}
                  onClick={(e) => { if (range && (e.shiftKey || e.altKey) && onFrom) onFrom(y); else onYear(y); }}
                  title={`${y}${partial ? ` · ${s.badge.partial}` : ''}${y === STEP_2017 && !br ? ` · ${s.step2017}` : ''}${hint ? ` · ${hint}` : ''}`}>
                  <span class={`block rounded-full transition-all ${sel ? 'w-[9px] h-[9px] bg-rose' : isFrom ? 'w-[8px] h-[8px] bg-ink' : partial ? 'w-[6px] h-[6px] border border-ink-3 group-hover:border-ink' : 'w-[4px] h-[4px] bg-ink-3 group-hover:bg-ink'}`} />
                </button>
              );
            })}
            {/* 2017 step */}
            {!br && <span class="absolute top-[4px] h-[14px] border-l border-dotted border-ink-3/50 pointer-events-none" style={{ left: `${(pos(2016) + pos(2017)) / 2}%` }} />}
            {/* era rail: two hairline segments with a gap; joined by a dashed link where the eras are linked */}
            <div class="absolute left-0 right-0 top-[22px] h-[2px]">
              <div class="absolute h-full rounded-full" style={{ left: `${pos(1992) - 0.8}%`, width: `${pos(s0) - pos(1992) + 1.6}%`, background: viirs ? 'rgba(217,138,38,.35)' : 'rgba(39,170,156,.55)' }} />
              <div class="absolute h-full rounded-full transition-colors duration-300" style={{ left: `${pos(s1) - 0.8}%`, width: `${pos(2024) - pos(s1) + 1.6}%`, background: era2 }} />
              {br && <span class="absolute top-[-3px] h-[8px] border-l-2 border-dashed border-ink-2" style={{ left: `${(pos(s0) + pos(s1)) / 2}%` }} title={s.rh.linkBanner} />}
            </div>
            {/* each label within its era's width */}
            <div class="absolute top-[26px] text-[10px] leading-none text-ink-3 truncate" style={{ left: `${pos(1992) - 0.8}%`, maxWidth: `${pos(s0) - pos(1992) + 1.6}%` }} title={`1992 · ${eraNames[0]}`}>1992 · {eraNames[0]}</div>
            <div class={`absolute top-[26px] text-[10px] leading-none text-right truncate transition-colors duration-300 ${banner ? 'text-rose font-semibold' : 'text-ink-3'}`} style={{ right: `${100 - pos(2024) - 0.8}%`, maxWidth: `${pos(2024) - pos(s1) + 1.6}%` }} title={`${eraNames[1]} · 2024`}>{eraNames[1]} · 2024</div>
          </div>
        </div>
      </div>
      {range && <span id={hintId} class="sr-only">{hint}</span>}
      <span class="sr-only" role="status">{banner ? banner_ : ''}</span>
      <span class="sr-only">{eraOf(ds, year) === 1 ? eraNames[0] : eraNames[1]}</span>
    </div>
  );
}
