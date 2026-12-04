import { t } from '../i18n/ui';
import { link } from '../lib/links';
import type { Lang } from '../lib/format';

export default function Footer({ lang }: { lang: Lang }) {
  const s = t(lang);
  return (
    <footer class="mt-24 border-t border-white/[.07]">
      <div class="mx-auto max-w-[1400px] px-4 py-10 grid gap-8 md:grid-cols-4 text-[13px] text-ink-2">
        <div class="md:col-span-2">
          <div class="font-semibold text-ink text-[15px]">NTL<span class="text-sand">4</span>Bolivia</div>
          <p class="mt-2 max-w-[52ch]">{s.tagline}. {lang === 'es'
            ? 'Paneles rearmonizados VIIRS-like v1.1.1 y DMSP-like v1.0.1, construidos sobre los paneles originales VIIRS-like v3.1.1 (Cheng et al. 2026) y DMSP-like v1.0 (Chiovelli et al. 2026).'
            : 'Reharmonized panels VIIRS-like v1.1.1 and DMSP-like v1.0.1, built on the original panels VIIRS-like v3.1.1 (Cheng et al. 2026) and DMSP-like v1.0 (Chiovelli et al. 2026).'}</p>
          <p class="mt-2 text-ink-3">{lang === 'es'
            ? 'Las luces nocturnas aproximan la actividad humana; no son el PIB ni la pobreza.'
            : 'Night lights are a proxy for human activity; they are not GDP or poverty.'}</p>
        </div>
        <div class="grid gap-1.5 content-start">
          <a class="hover:text-ink" href={link('data', lang, 'viirs-like-reharmonized')}>{s.nav.data}: VIIRS-like</a>
          <a class="hover:text-ink" href={link('data', lang, 'dmsp-like-reharmonized')}>{s.nav.data}: DMSP-like</a>
          <a class="hover:text-ink" href={link('methods', lang)}>{s.nav.methods}</a>
          <a class="hover:text-ink" href={link('data', lang, 'replication')}>{lang === 'es' ? 'Kit de replicación' : 'Replication kit'}</a>
          <a class="hover:text-ink" href={link('original', lang)}>{s.nav.original}</a>
          <a class="hover:text-ink" href={link('docs', lang)}>{s.nav.docs}</a>
          <a class="hover:text-ink" href={link('story', lang)}>{s.nav.learn}</a>
        </div>
        <div class="grid gap-1.5 content-start">
          <a class="hover:text-ink" href={link('cite', lang)}>{s.footer.cite}</a>
          <a class="hover:text-ink" href={link('about', lang)}>{s.footer.about}</a>
          <a class="hover:text-ink" href="https://github.com/quarcs-lab/ntl4bolivia">{s.footer.code}</a>
          <span class="text-ink-3">{s.footer.licence} · QuaRCS-lab</span>
        </div>
      </div>
    </footer>
  );
}
