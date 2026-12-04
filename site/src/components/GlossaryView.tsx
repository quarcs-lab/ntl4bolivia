// The glossary: the PRIMER table of both series (merged) and the words this site uses.
import { useState } from 'preact/hooks';
import type { Lang } from '../lib/format';
import { link } from '../lib/links';
import { ES_MEANING, ES_TERM, SITE_TERMS, type GEntry, type Series } from '../lib/glossary';

const NAME: Record<Series, string> = { 'viirs-like': 'VIIRS-like', 'dmsp-like': 'DMSP-like' };

/** Bold, italics and code; nothing else (the cells are short and plain). */
function Md({ s }: { s: string }) {
  return <>{s.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g).map((p) =>
    p.startsWith('**') ? <strong class="text-ink font-semibold">{p.slice(2, -2)}</strong>
      : p.startsWith('`') ? <code class="text-[0.9em] text-sand">{p.slice(1, -1)}</code>
        : p.startsWith('*') && p.length > 2 ? <em>{p.slice(1, -1)}</em> : p)}</>;
}

const refName = (ds: string) => ds;
const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export default function GlossaryView({ lang, entries }: { lang: Lang; entries: GEntry[] }) {
  const es = lang === 'es';
  const [q, setQ] = useState('');
  const term = (e: GEntry) => (es && ES_TERM[e.key]) || e.term;
  const mean = (md: string) => (es && ES_MEANING[md]) || md;
  const missing = (md: string) => es && !ES_MEANING[md];
  const hit = (...parts: string[]) => !q.trim() || fold(parts.join(' ')).includes(fold(q.trim()));
  const primer = entries.filter((e) => hit(term(e), e.key, ...e.meanings.map((m) => mean(m.md))));
  const site = SITE_TERMS.filter((t) => hit(t.term[0], t.term[1], es ? t.md[1] : t.md[0]));

  return (
    <div class="pt-10 max-w-[900px]">
      <div class="eyebrow">{es ? 'Aprender' : 'Learn'}</div>
      <h1 class="mt-1 text-[36px] font-semibold tracking-tight">{es ? 'Glosario' : 'Glossary'}</h1>
      <p class="mt-3 text-ink-2 max-w-[70ch]">{es
        ? 'Las palabras de la teledetección, tal como las define la introducción de cada serie, y las palabras que usa este sitio.'
        : 'The words of remote sensing, as each series’ primer defines them, and the words this site uses.'}</p>
      <input type="search" value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)}
        placeholder={es ? 'Filtrar palabras…' : 'Filter words…'} aria-label={es ? 'Filtrar el glosario' : 'Filter the glossary'}
        class="mt-6 w-full max-w-[360px] rounded-xl border border-white/10 bg-surface-1 px-3 py-2 text-[14px] placeholder:text-ink-3 focus:outline-none focus:border-sand/60" />

      <section class="mt-8">
        <h2 class="text-[20px] font-semibold">{es ? 'Teledetección' : 'Remote sensing'}</h2>
        <p class="mt-1 text-[13px] text-ink-3">{es ? 'De la introducción (PRIMER) de ' : 'From the primer (PRIMER) of '}
          <a class="underline decoration-white/25 hover:decoration-sand" href={link('docs', lang, 'viirs-like-original-pw/primer') + '#6-the-words-in-one-table'}>VIIRS-like</a>{es ? ' y ' : ' and '}
          <a class="underline decoration-white/25 hover:decoration-sand" href={link('docs', lang, 'dmsp-like-original-pw/primer') + '#6-the-words-in-one-table'}>DMSP-like</a>.</p>
        <dl class="mt-4 card divide-y divide-white/[.06]">
          {primer.map((e) => (
            <div class="grid sm:grid-cols-[220px_1fr] gap-x-6 gap-y-1 px-5 py-3.5">
              <dt class="text-[15px]"><Md s={term(e)} /></dt>
              <dd class="text-[14.5px] text-ink-2 grid gap-1.5">
                {e.meanings.map((m) => (
                  <div>
                    {e.meanings.length > 1 && <span class="chip !py-0 mr-2 align-[1px]">{m.series.map((s) => NAME[s]).join(' · ')}</span>}
                    {e.meanings.length === 1 && m.series.length === 1 && <span class="chip !py-0 mr-2 align-[1px]">{NAME[m.series[0]]}</span>}
                    <Md s={mean(m.md)} />
                    {missing(m.md) && <span class="chip !py-0 ml-2" title="Sin traducción todavía">EN</span>}
                  </div>
                ))}
              </dd>
            </div>
          ))}
          {!primer.length && <p class="px-5 py-4 text-ink-3 text-[14px]">{es ? 'Ninguna palabra coincide.' : 'No word matches.'}</p>}
        </dl>
      </section>

      <section class="mt-10">
        <h2 class="text-[20px] font-semibold">{es ? 'Las palabras de este sitio' : 'Words this site uses'}</h2>
        <dl class="mt-4 card divide-y divide-white/[.06]">
          {site.map((t) => (
            <div class="grid sm:grid-cols-[220px_1fr] gap-x-6 gap-y-1 px-5 py-3.5">
              <dt class="text-[15px] font-semibold text-ink">{es ? t.term[1] : t.term[0]}</dt>
              <dd class="text-[14.5px] text-ink-2">
                <Md s={es ? t.md[1] : t.md[0]} />
                {t.refs && <span class="ml-1.5 text-[13px] text-ink-3">{es ? 'Ver ' : 'See '}{t.refs.map(([ds, doc, id], i) => (
                  <>{i > 0 && ', '}<a class="text-sand underline decoration-sand/30 hover:decoration-sand" href={`${link('docs', lang, `${ds}/${doc}`)}#${id}`}>{refName(ds)} {/^[LD]\d/.test(id) ? id : id.startsWith('var-') ? id.slice(4) : doc}</a></>
                ))}.</span>}
              </dd>
            </div>
          ))}
          {!site.length && <p class="px-5 py-4 text-ink-3 text-[14px]">{es ? 'Ninguna palabra coincide.' : 'No word matches.'}</p>}
        </dl>
      </section>
    </div>
  );
}
