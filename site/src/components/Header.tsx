import { useState } from 'preact/hooks';
import { t } from '../i18n/ui';
import { link, type Route } from '../lib/links';
import type { Lang } from '../lib/format';
import Search from './Search';

type Props = { lang: Lang; active?: Route; langHref?: string; onLang?: () => void };

export default function Header({ lang, active, langHref, onLang }: Props) {
  const s = t(lang);
  const [open, setOpen] = useState(false);
  const [menu, setMenu] = useState(false);
  const item = (r: Route, label: string) => (
    <a href={link(r, lang)} aria-current={active === r ? 'page' : undefined}
      class={`px-3 py-2 rounded-lg text-[14px] ${active === r ? 'text-ink bg-surface-2' : 'text-ink-2 hover:text-ink hover:bg-surface-1'}`}>{label}</a>
  );
  const analyze: [Route, string][] = [['rankings', s.nav.rankings], ['compare', s.nav.compare]];
  const onOriginal: [Route, string][] = [['validation', s.nav.validation], ['anomalies', s.nav.anomalies]];
  return (
    <header class="sticky top-0 z-40 border-b border-white/[.07] bg-night/85 backdrop-blur-md">
      <div class="mx-auto max-w-[1400px] px-4 h-[60px] flex items-center gap-3">
        <a href={link('home', lang)} class="flex items-center gap-2.5 shrink-0" aria-label="NTL4Bolivia home">
          <svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
            <circle cx="13" cy="13" r="12" fill="#0b1e22" stroke="rgba(255,255,255,.15)" />
            <circle cx="9" cy="10" r="2.2" fill="#faf6af" /><circle cx="16.5" cy="15" r="1.6" fill="#eca004" />
            <circle cx="12" cy="18" r="1.1" fill="#e05533" /><circle cx="18" cy="8.5" r="0.9" fill="#c83852" />
          </svg>
          <span class="font-semibold tracking-tight text-[16px]">NTL<span class="text-sand">4</span>Bolivia</span>
        </a>
        <nav class="hidden lg:flex items-center gap-0.5 ml-4" aria-label="Main">
          {item('explore', s.nav.explore)}
          <div class="relative" onMouseLeave={() => setMenu(false)}>
            <button class={`px-3 py-2 rounded-lg text-[14px] ${['rankings', 'compare', 'validation', 'anomalies'].includes(active as string) ? 'text-ink bg-surface-2' : 'text-ink-2 hover:text-ink hover:bg-surface-1'}`}
              aria-expanded={menu} onClick={() => setMenu(!menu)} onMouseEnter={() => setMenu(true)}>{s.nav.analyze} ▾</button>
            {menu && (
              <div class="absolute left-0 top-full pt-1">
                <div class="card p-1.5 min-w-[240px] shadow-2xl">
                  {analyze.map(([r, l]) => <a href={link(r, lang)} class="block px-3 py-2 rounded-lg text-[14px] text-ink-2 hover:text-ink hover:bg-surface-2">{l}</a>)}
                  <p class="px-3 pt-2.5 pb-1 text-[11.5px] uppercase tracking-wide text-ink-3 border-t border-white/[.07] mt-1">{lang === 'es' ? 'Sobre los paneles originales' : 'On the original panels'}</p>
                  {onOriginal.map(([r, l]) => <a href={link(r, lang)} class="block px-3 py-2 rounded-lg text-[14px] text-ink-2 hover:text-ink hover:bg-surface-2">{l}</a>)}
                </div>
              </div>
            )}
          </div>
          {item('methods', s.nav.methods)}
          {item('learn', s.nav.learn)}
          {item('docs', s.nav.docs)}
          {item('data', s.nav.data)}
          {item('original', s.nav.original)}
        </nav>
        <div class="ml-auto flex items-center gap-2">
          <div class="hidden md:block w-[260px]"><Search lang={lang} compact /></div>
          {onLang
            ? <button class="btn !px-2.5 !py-1.5 text-[13px]" onClick={onLang} title={s.langLabel}>{s.lang}</button>
            : <a class="btn !px-2.5 !py-1.5 text-[13px]" href={langHref} hreflang={lang === 'en' ? 'es' : 'en'} title={s.langLabel}>{s.lang}</a>}
          <button class="lg:hidden btn !px-2.5 !py-1.5" aria-label="Menu" aria-expanded={open} onClick={() => setOpen(!open)}>☰</button>
        </div>
      </div>
      {open && (
        <nav class="lg:hidden border-t border-white/[.07] px-4 py-3 grid gap-1" aria-label="Main (mobile)">
          <div class="mb-2"><Search lang={lang} /></div>
          {item('explore', s.nav.explore)}
          {analyze.map(([r, l]) => item(r, l))}
          {item('methods', s.nav.methods)}{item('learn', s.nav.learn)}{item('docs', s.nav.docs)}{item('data', s.nav.data)}
          {item('original', s.nav.original)}{onOriginal.map(([r, l]) => item(r, l))}
        </nav>
      )}
    </header>
  );
}
