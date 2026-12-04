// Quick jump to a municipality: accent-insensitive name, INE code (pads a dropped leading zero),
// geo_id or department. Names shared by several units always show their department and are
// never auto-selected. Below the municipalities, the site's pages (Pagefind full-text index, built after
// the site; loaded on the first query of three letters or more, in the page's language).
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { fold, type Lang } from '../lib/format';
import { loadMeta, type Meta, type Unit } from '../lib/data';
import { link } from '../lib/links';
import { t } from '../i18n/ui';

type Props = { lang: Lang; compact?: boolean; onPick?: (u: Unit) => void; placeholder?: string; autofocus?: boolean;
  /** ⌘K focuses this box (compact only); off for a second compact box on the page, so the header's keeps it */
  hotkey?: boolean };

type Hit = { url: string; title: string; excerpt: string };
let pf: any = null; // the Pagefind module, false when it is not there (astro dev)
async function pagefind() {
  if (pf === null) {
    try {
      pf = await import(/* @vite-ignore */ `${import.meta.env.BASE_URL.replace(/\/?$/, '/')}pagefind/pagefind.js`);
      await pf.options({ excerptLength: 16 });
    } catch { pf = false; }
  }
  return pf || null;
}

export function matchUnits(meta: Meta, q: string, max = 8): Unit[] {
  const f = fold(q.trim());
  if (!f) return [];
  const digits = f.replace(/\D/g, '');
  const dept = new Map(meta.depts.map((d) => [d.code, fold(d.name)]));
  const scored: [number, Unit][] = [];
  for (const u of meta.units) {
    const name = fold(u.n);
    let s = 0;
    if (digits.length >= 5 && (u.i === digits.padStart(6, '0') || u.i.startsWith(digits.padStart(6, '0')))) s = 100;
    else if (fold(u.g) === f) s = 95;
    else if (name === f) s = 90;
    else if (name.startsWith(f)) s = 80;
    else if (name.split(/[\s-]+/).some((w) => w.startsWith(f))) s = 70;
    else if (name.includes(f)) s = 50;
    else if (dept.get(u.d)?.startsWith(f)) s = 20;
    if (s) scored.push([s - name.length / 100, u]);
  }
  return scored.sort((a, b) => b[0] - a[0]).slice(0, max).map(([, u]) => u);
}

export default function Search({ lang, compact, onPick, placeholder, autofocus, hotkey = true }: Props) {
  const s = t(lang);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [q, setQ] = useState('');
  const [open, setOpen] = useState(false);
  const [hi, setHi] = useState(0);
  const box = useRef<HTMLInputElement>(null);
  useEffect(() => { if (open && !meta) loadMeta().then(setMeta).catch(() => {}); }, [open]);
  useEffect(() => { if (autofocus) box.current?.focus(); }, []);
  useEffect(() => {
    const k = (e: KeyboardEvent) => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k' && compact && hotkey) { e.preventDefault(); box.current?.focus(); } };
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k);
  }, []);
  const res = useMemo(() => (meta ? matchUnits(meta, q, 6) : []), [meta, q]);
  const [hits, setHits] = useState<Hit[] | null>(null);
  useEffect(() => {
    if (onPick || q.trim().length < 3) { setHits(null); return; }
    let live = true;
    pagefind().then(async (P) => {
      if (!P) return;
      const r = await P.debouncedSearch(q.trim(), {}, 220);
      if (!r || !live) return;
      const d = await Promise.all(r.results.slice(0, 5).map((x: any) => x.data()));
      if (live) setHits(d.map((x: any) => ({ url: x.url, title: x.meta?.title?.replace(/ · NTL4Bolivia$/, '') ?? x.url, excerpt: x.excerpt })));
    }).catch(() => {});
    return () => { live = false; };
  }, [q]);
  const shared = useMemo(() => new Set(meta?.shared_names ?? []), [meta]);
  const deptName = (d: number) => meta?.depts.find((x) => x.code === d)?.name ?? '';
  const go = (u: Unit) => { setOpen(false); setQ(''); if (onPick) onPick(u); else location.href = link('municipality', lang, u.i); };
  return (
    <div class="relative">
      <input ref={box} type="search" value={q} placeholder={placeholder ?? s.search} aria-label={s.search}
        class={`ctl w-full ${compact ? '!py-1.5 !text-[13px]' : ''}`}
        onFocus={() => setOpen(true)} onBlur={() => setTimeout(() => setOpen(false), 150)}
        onInput={(e) => { setQ((e.target as HTMLInputElement).value); setHi(0); setOpen(true); }}
        onKeyDown={(e) => {
          if (e.key === 'ArrowDown') { setHi(Math.min(hi + 1, res.length - 1)); e.preventDefault(); }
          if (e.key === 'ArrowUp') { setHi(Math.max(hi - 1, 0)); e.preventDefault(); }
          if (e.key === 'Enter' && res[hi]) {
            // a shared name is never auto-picked from a bare name: the reader must choose the department
            const ambiguous = shared.has(res[hi].n) && fold(q) === fold(res[hi].n) && hi === 0 && res.filter((r) => r.n === res[hi].n).length > 1;
            if (!ambiguous) go(res[hi]);
          }
          if (e.key === 'Escape') setOpen(false);
        }} />
      {compact && hotkey && !q && <kbd class="hidden xl:block absolute right-2.5 top-1/2 -translate-y-1/2 text-[11px] text-ink-3 pointer-events-none">⌘K</kbd>}
      {open && q && (
        <ul class="absolute z-50 mt-1 w-full min-w-[280px] card p-1 shadow-2xl max-h-[340px] overflow-auto" role="listbox">
          {!meta && <li class="px-3 py-2 text-ink-3 text-[13px]">{s.loading}</li>}
          {meta && !res.length && !hits?.length && <li class="px-3 py-2 text-ink-3 text-[13px]">{s.noMatch}</li>}
          {res.map((u, k) => (
            <li role="option" aria-selected={k === hi}>
              <button class={`w-full text-left px-3 py-2 rounded-lg flex items-baseline gap-2 ${k === hi ? 'bg-surface-2' : 'hover:bg-surface-2'}`}
                onMouseDown={(e) => e.preventDefault()} onClick={() => go(u)}>
                <span class="text-[14px] text-ink">{u.n}</span>
                <span class={`text-[12px] ${shared.has(u.n) ? 'text-sand' : 'text-ink-3'}`}>{deptName(u.d)}</span>
                <span class="ml-auto text-[11px] text-ink-3 num">{u.i}</span>
              </button>
            </li>
          ))}
          {hits && hits.length > 0 && <>
            <li class="px-3 pt-2 pb-1 text-[11px] uppercase tracking-wide text-ink-3" role="presentation">{s.pages}</li>
            {hits.map((h) => (
              <li><a href={h.url} class="block px-3 py-2 rounded-lg hover:bg-surface-2" onMouseDown={(e) => e.preventDefault()}>
                <span class="block text-[13.5px] text-ink truncate">{h.title}</span>
                <span class="block text-[12px] text-ink-3 line-clamp-2 [&_mark]:bg-transparent [&_mark]:text-sand" dangerouslySetInnerHTML={{ __html: h.excerpt }} />
              </a></li>
            ))}
          </>}
        </ul>
      )}
    </div>
  );
}
