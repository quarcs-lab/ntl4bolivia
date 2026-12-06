import { t } from '../i18n/ui';
import { asset, link } from '../lib/links';
import { DEFAULT_DS } from '../lib/eras';
import type { Lang } from '../lib/format';

export const REPO = 'https://github.com/quarcs-lab/ntl4bolivia';

export default function Footer({ lang, version }: { lang: Lang; version: string }) {
  const s = t(lang), es = lang === 'es';
  return (
    <footer class="mt-24 border-t border-white/[.07]">
      <div class="mx-auto max-w-[1440px] px-4 py-10 grid gap-8 md:grid-cols-4 text-[13px] text-ink-2">
        <div class="md:col-span-2">
          <div class="font-semibold text-ink text-[15px]">NTL<span class="text-sand">4</span>Bolivia {version}</div>
          <p class="mt-2 max-w-[56ch]">{s.tagline}. {es
            ? 'Dos series de luz (VIIRS-like, Cheng et al. 2026; DMSP-like, Chiovelli et al. 2026), originales o rearmonizadas, con muchos estadísticos zonales por municipio y año (y, desde 2.1, por mes en VIIRS-like); la media simple y la ponderada por población, evaluadas con los mismos criterios, congelados antes de la ejecución.'
            : 'Two light series (VIIRS-like, Cheng et al. 2026; DMSP-like, Chiovelli et al. 2026), original or reharmonized, with many zonal statistics per municipality and year (and, since 2.1, per month in VIIRS-like); the plain and the population-weighted mean evaluated on the same criteria, frozen before the run.'}</p>
          <p class="mt-2 text-ink-3">{es
            ? 'Las luces nocturnas aproximan la actividad humana; no son el PIB ni la pobreza.'
            : 'Night lights are a proxy for human activity; they are not GDP or poverty.'}</p>
        </div>
        <div class="grid gap-1.5 content-start">
          <a class="hover:text-ink" href={link('data', lang, DEFAULT_DS)}>{s.nav.data}</a>
          <a class="hover:text-ink" href={link('evaluation', lang)}>{s.nav.evaluation}</a>
          <a class="hover:text-ink" href={link('findings', lang)}>{s.nav.findings}</a>
          <a class="hover:text-ink" href={link('methods', lang)}>{s.nav.methods}</a>
          <a class="hover:text-ink" href={link('docs', lang)}>{s.nav.docs}</a>
          <a class="hover:text-ink" href={link('data', lang, 'replication')}>{es ? 'Replicación' : 'Replication'}</a>
          <a class="hover:text-ink" href={`${REPO}/tree/main/legacy`}>{s.footer.legacy}</a>
        </div>
        <div class="grid gap-1.5 content-start">
          <a class="hover:text-ink" href={link('cite', lang)}>{s.footer.cite}</a>
          <a class="hover:text-ink" href={link('about', lang)}>{s.footer.about}</a>
          <a class="hover:text-ink" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{s.nav.ai}</a>
          <a class="hover:text-ink" href={asset('llms.txt')}>{s.footer.ai}</a>
          <a class="hover:text-ink" href={REPO}>{s.footer.code}</a>
          <span class="text-ink-3">{s.footer.licence} · QuaRCS-lab, Nagoya University</span>
        </div>
      </div>
    </footer>
  );
}
