// The Evaluation page: which dataset for which purpose, decided by criteria frozen before the run
// (evaluation/CRITERIA.md). Rendered at build time from app-data/v2/evaluation.json, so its text and tables
// are in the HTML; the two seam charts hydrate.
import { PlotBox } from './charts';
import { seamFifths } from './evalCharts';
import { CRITERIA, PURPOSES, PURPOSE, recOf, type Evaluation, type Purpose } from '../lib/evaluation';
import { DATASETS, SERIES_KEYS, isRH, seriesOf, weightOf, type DatasetId, type SeriesKey } from '../lib/eras';
import { INK, SERIES } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { asset, link } from '../lib/links';
import { t as ui } from '../i18n/ui';

type Props = { lang: Lang; ev: Evaluation; titles: Record<DatasetId, string> };
type Bi = [string, string];

/** What each criterion measures, in one sentence (evaluation/CRITERIA.md §3 has the full statistic). */
const WHAT: Record<string, Bi> = {
  C1: ['For each brightness fifth, the seam change of the fifth’s median log measure against the ordinary changes of the same length inside one era (z, in MADs), and the rank of the seam among all those windows.',
    'Para cada quinto de brillo, el cambio en la costura de la mediana log del quinto frente a los cambios ordinarios de la misma longitud dentro de una era (z, en MAD), y el rango de la costura entre todas esas ventanas.'],
  C2: ['How often C1 catches an injected graded seam (Q1 + δ … Q5 0): if C1 cannot catch a seam of δ = 0.5, its pass means little.',
    'Con qué frecuencia C1 detecta una costura graduada inyectada (Q1 + δ … Q5 0): si C1 no detecta una costura de δ = 0,5, aprobarla dice poco.'],
  C3: ['Within-department partial rank correlation of the unit’s change across the seam with the census change (electrification, ln population, assets).',
    'Correlación parcial de rangos dentro de cada departamento entre el cambio de la unidad a través de la costura y el cambio censal (electrificación, ln población, bienes).'],
  C4: ['As C3, for census windows inside one era.', 'Como C3, para ventanas censales dentro de una era.'],
  C5: ['Within-department rank correlation of the log level with electrification, population density, assets and SDSN’s IDS in 2001, 2012 and 2024.',
    'Correlación de rangos dentro de cada departamento entre el nivel log y la electrificación, la densidad de población, los bienes y el IDS de SDSN en 2001, 2012 y 2024.'],
  C6: ['Rank correlation of the two series’ log changes, same kind and weight.', 'Correlación de rangos de los cambios log de las dos series, del mismo tipo y peso.'],
  C7: ['Share of unit-years whose measure is 0 or missing (they drop out of any log analysis).', 'Proporción de unidad-años cuya medida es 0 o falta (salen de todo análisis en logs).'],
  C8: ['The link’s emulation step at placebo seams where the truth is known, against persistence (the base year carried forward).',
    'El paso de emulación del enlace en costuras placebo donde se conoce la verdad, frente a la persistencia (el año base repetido).'],
  C9: ['Coverage of the published 95 % intervals’ emulation part in the placebo tasks, leaving each task out.',
    'Cobertura de la parte de emulación de los intervalos del 95 % publicados en las tareas placebo, dejando fuera cada tarea.'],
  C10: ['Whether the 2013 anchor’s own noise leaks into the link (near 0 is good).', 'Si el ruido propio del ancla de 2013 se filtra al enlace (cerca de 0 es bueno).'],
};

const STEP: Record<string, Bi> = {
  primary: ['primary criterion', 'criterio principal'], C7: ['fewer zeros (C7)', 'menos ceros (C7)'], simpler: ['the simpler dataset (original before reharmonized)', 'el conjunto más simple (original antes que rearmonizado)'],
};
const reasonEs = (s: string) => s.replace('fails C1', 'falla C1').replace('C2 power below the gate', 'potencia de C2 bajo el umbral').replace('no dataset passes the seam gate', 'ningún conjunto pasa la compuerta de la costura');

export default function EvaluationView({ lang, ev, titles }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = ui(lang);
  const R = ev.results;
  const short = (d: DatasetId) => `${s.ds[seriesOf(d)]} · ${s.kind[isRH(d) ? 'reharmonized' : 'original']} · ${s.weight[weightOf(d)]}`;
  const DS = ({ d }: { d: DatasetId }) => <a href={link('data', lang, d)} class="font-mono text-[12.5px] text-ink hover:underline">{d}</a>;
  const ci = (c?: [number, number]) => (c ? ` [${fmt(c[0], lang)}, ${fmt(c[1], lang)}]` : '');
  const yes = (b: boolean | undefined) => (b === undefined ? '—' : b ? L('yes', 'sí') : 'no');
  const H2 = ({ id, children }: { id: string; children: any }) => <h2 id={id} class="scroll-mt-24 text-[24px] font-semibold tracking-tight">{children}</h2>;
  const scopes = (p: Purpose): (SeriesKey | 'overall')[] => (p === 'L' ? ['overall', ...SERIES_KEYS] : [...SERIES_KEYS]);

  return (
    <div class="pb-8">
      <header class="pt-10 pb-6 max-w-[860px]">
        <div class="eyebrow">{L('The common evaluation', 'La evaluación común')}</div>
        <h1 class="mt-2 text-[34px] sm:text-[42px] font-semibold tracking-tight leading-[1.1]">{L('Which dataset for which purpose', 'Qué conjunto de datos para qué propósito')}</h1>
        <p class="mt-4 text-[16px] text-ink-2 leading-relaxed">{L(
          `The eight datasets were compared on ten criteria and decision rules written and frozen on ${ev.frozen}, before the evaluation was run (their SHA-256 is in criteria.lock; random seed ${ev.seed}). Each criterion is computed identically for all eight. A dataset is better than another on a correlation only if the province-cluster bootstrap 95 % interval of the difference excludes 0 after the Holm adjustment; otherwise the two are tied and the tie-breakers decide.`,
          `Los ocho conjuntos se compararon con diez criterios y reglas de decisión escritos y congelados el ${ev.frozen}, antes de ejecutar la evaluación (su SHA-256 está en criteria.lock; semilla ${ev.seed}). Cada criterio se calcula igual para los ocho. Un conjunto es mejor que otro en una correlación solo si el intervalo del 95 % de la diferencia, por bootstrap agrupado por provincia, excluye el 0 tras el ajuste de Holm; si no, están empatados y deciden los criterios de desempate.`)}</p>
        <div class="mt-4 flex flex-wrap gap-2">
          <a class="btn" href={link('docs', lang, 'evaluation/criteria')}>{L('The criteria (CRITERIA.md)', 'Los criterios (CRITERIA.md, en inglés)')}</a>
          <a class="btn" href={link('docs', lang, 'evaluation/recommendation')}>{L('The recommendation (RECOMMENDATION.md)', 'La recomendación (en inglés)')}</a>
          <a class="btn" href={asset('data/evaluation/scorecard.csv')}>{L('Scorecard (CSV)', 'Tabla de resultados (CSV)')}</a>
          <a class="btn" href={asset('data/evaluation/results/recommendation.json')}>{L('Decision trail (JSON)', 'Rastro de decisión (JSON)')}</a>
        </div>
      </header>

      <section class="grid gap-4">
        <H2 id="recommendation">{L('The recommendation', 'La recomendación')}</H2>
        <div class="grid gap-4 lg:grid-cols-3">
          {PURPOSES.map((p) => (
            <div class="card p-5">
              <div class="eyebrow">{PURPOSE[p].crit}</div>
              <h3 class="mt-1 text-[18px] font-semibold">{PURPOSE[p][lang]}</h3>
              <ul class="mt-3 grid gap-3">
                {scopes(p).map((sc) => {
                  const r = recOf(ev, p, sc);
                  if (!r) return null;
                  const scopeName = sc === 'overall' ? L('Among all eight', 'Entre los ocho') : s.ds[sc];
                  return (
                    <li class="border-t border-white/[.06] pt-3">
                      <div class="text-[12.5px] text-ink-3">{scopeName}</div>
                      {r.choice ? <>
                        <div class="mt-0.5 flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[seriesOf(r.choice)] }} /><DS d={r.choice} /></div>
                        <div class="text-[12.5px] text-ink-2">{titles[r.choice]}</div>
                        {r.detail.trail && <div class="mt-1 text-[12px] text-ink-3">{L('decided at', 'decidido en')}: {r.detail.trail.map((x) => STEP[x.step]?.[es ? 1 : 0] ?? x.step).join(' → ')}
                          {r.detail.trail[0]?.tied && r.detail.trail[0].tied.length > 1 ? L(` (${r.detail.trail[0].tied.length} tied on the primary criterion)`, ` (${r.detail.trail[0].tied.length} empatados en el criterio principal)`) : ''}</div>}
                      </> : <>
                        <div class="mt-0.5 text-[15px] font-semibold text-sand">{L('None recommended', 'Ninguno recomendado')}</div>
                        <div class="text-[12.5px] text-ink-2">{es ? reasonEs(r.detail.reason ?? '') : r.detail.reason}</div>
                        {r.detail.failed && !Array.isArray(r.detail.failed) && (
                          <ul class="mt-1 grid gap-0.5 text-[12px] text-ink-3">
                            {Object.entries(r.detail.failed).map(([d, why]) => <li><span class="font-mono">{d.replace(/^(viirs|dmsp)-like-/, '')}</span>: {es ? reasonEs(why) : why}</li>)}
                          </ul>
                        )}
                      </>}
                    </li>
                  );
                })}
                {p !== 'L' && <li class="border-t border-white/[.06] pt-3 text-[12.5px] text-ink-3">{L('Among all eight: not compared (the windows of this criterion differ between the series).', 'Entre los ocho: no se comparan (las ventanas de este criterio difieren entre las series).')}</li>}
              </ul>
            </div>
          ))}
        </div>
        <div class="card p-5 text-[14px] text-ink-2 leading-relaxed">
          <h3 class="text-[16px] font-semibold text-ink">{L('What this means in practice', 'Qué significa en la práctica')}</h3>
          <ul class="mt-2 grid gap-1.5 list-disc pl-5">
            <li>{L('For a cross-section in one year (ranking units, a regression on a level), use ', 'Para un corte transversal de un año (ordenar unidades, una regresión sobre un nivel), use ')}<DS d="viirs-like-original-mean" />{L('. All eight are tied on the primary criterion; it has the fewest zeros.', '. Los ocho empatan en el criterio principal; este tiene menos ceros.')}</li>
            <li>{L('For change within one era, use the original plain mean of the series whose era you need. Read change only between two years of the same era.', 'Para el cambio dentro de una era, use la media simple original de la serie cuya era necesita. Lea el cambio solo entre dos años de la misma era.')}</li>
            <li>{L('For change across the seam (for example 2001 → 2024), no dataset is recommended in version 1.0. If you need such a change, take it from a reharmonized dataset, report its 95 % interval, and say that the evaluation did not validate it. The API and the MCP server do exactly this.', 'Para el cambio a través de la costura (por ejemplo 2001 → 2024), la versión 1.0 no recomienda ningún conjunto. Si necesita ese cambio, tómelo de un conjunto rearmonizado, informe su intervalo del 95 % y diga que la evaluación no lo validó. La API y el servidor MCP hacen exactamente eso.')}
              {' '}<a class="text-sand hover:underline" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{s.nav.ai}</a></li>
          </ul>
        </div>
      </section>

      <section class="mt-12 grid gap-4">
        <H2 id="seam">{L('Why nothing passes across the seam', 'Por qué nada pasa a través de la costura')}</H2>
        <p class="text-[14.5px] text-ink-2 max-w-[860px] leading-relaxed">{L(
          `C1 measures, for each brightness fifth, how far the change across the seam departs from the ordinary changes inside one era. A dataset passes only if no fifth’s seam ranks beyond the 5 % level and C2 shows the test could catch a seam of half a log point. In the VIIRS-like series the dimmest fifth jumps at the seam in both original datasets (in the population-weighted one, four fifths do). Reharmonization removes most of the jump, but the population-weighted version still fails in the dimmest fifth, and the plain mean passes C1 with a power below the gate. In the DMSP-like series every dataset passes C1, but with ${R['dmsp-like-original-mean'].C1.ordinary_windows} ordinary windows and few lit units in the dark fifths the test cannot tell a seam of δ = 0.5 from noise, so a pass is not evidence of continuity.`,
          `C1 mide, para cada quinto de brillo, cuánto se aparta el cambio a través de la costura de los cambios ordinarios dentro de una era. Un conjunto pasa solo si la costura de ningún quinto queda más allá del nivel del 5 % y C2 muestra que la prueba podría detectar una costura de medio punto log. En la serie VIIRS-like el quinto más tenue salta en la costura en los dos conjuntos originales (en el ponderado por población, cuatro quintos). La rearmonización elimina la mayor parte del salto, pero la versión ponderada sigue fallando en el quinto más tenue, y la media simple pasa C1 con una potencia bajo el umbral. En la serie DMSP-like todos pasan C1, pero con ${R['dmsp-like-original-mean'].C1.ordinary_windows} ventanas ordinarias y pocas unidades iluminadas en los quintos oscuros la prueba no distingue una costura de δ = 0,5 del ruido, así que aprobar no es evidencia de continuidad.`)}</p>
        <div class="grid gap-4 md:grid-cols-2">
          {SERIES_KEYS.map((sk) => (
            <div class="card p-4">
              <h3 class="text-[15px] font-semibold">{s.ds[sk]} <span class="text-ink-3 font-normal">· C1 · {sk === 'viirs-like' ? '2011 → 2013' : '2013 → 2014'}</span></h3>
              <PlotBox label={L(`${s.ds[sk]}: the seam by brightness fifth`, `${s.ds[sk]}: la costura por quinto de brillo`)} height={240} deps={[lang]}
                build={(w) => seamFifths({ ev, series: sk, lang, width: w, height: 240 })} />
              <table class="mt-2 w-full text-[12.5px]">
                <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{s.dataset}</th><th class="text-right font-normal">C1</th><th class="text-right font-normal">{L('C2 power at δ = 0.5', 'Potencia C2 en δ = 0,5')}</th></tr></thead>
                <tbody>{DATASETS.filter((d) => seriesOf(d) === sk).map((d) => (
                  <tr class="border-t border-white/[.05]"><td class="py-1 font-mono">{d.replace(/^(viirs|dmsp)-like-/, '')}</td>
                    <td class={`text-right ${R[d].C1.passes ? '' : 'text-sand'}`}>{R[d].C1.passes ? L('passes', 'pasa') : L('fails', 'falla')}</td>
                    <td class={`text-right num ${R[d].C2.has_power ? '' : 'text-sand'}`}>{fmt(R[d].C2.power['0.5'], lang)}</td></tr>
                ))}</tbody>
              </table>
            </div>
          ))}
        </div>
        <p class="text-[12.5px] text-ink-3">{L('Dots: z of each fifth (filled = the seam ranks beyond the 5 % level). Dashed grey: original; coloured: reharmonized; thin: plain mean; thick: population-weighted. The power gate is 0.8.',
          'Puntos: z de cada quinto (relleno = la costura queda más allá del nivel del 5 %). Gris discontinuo: original; en color: rearmonizado; fino: media simple; grueso: ponderada por población. El umbral de potencia es 0,8.')}</p>
      </section>

      <section class="mt-12 grid gap-4">
        <H2 id="scorecard">{L('The scorecard', 'La tabla de resultados')}</H2>
        <p class="text-[14px] text-ink-2 max-w-[860px]">{L('Every criterion for every dataset. Correlations are means over benchmarks with their province-cluster bootstrap 95 % interval. C8–C10 apply to the reharmonized datasets only.',
          'Cada criterio para cada conjunto. Las correlaciones son medias sobre los indicadores, con su intervalo del 95 % por bootstrap agrupado por provincia. C8–C10 solo se aplican a los conjuntos rearmonizados.')}</p>
        <div class="card overflow-x-auto">
          <table class="w-full text-[12.5px] min-w-[1080px]">
            <thead class="text-ink-3 text-left"><tr>
              <th class="font-normal p-2">{s.dataset}</th><th class="font-normal p-2">C1</th><th class="font-normal p-2">C2 (δ = 0.5)</th><th class="font-normal p-2">C3 ρ</th><th class="font-normal p-2">C4 ρ</th>
              <th class="font-normal p-2">C5 ρ</th><th class="font-normal p-2">C6 ρ</th><th class="font-normal p-2">C7</th><th class="font-normal p-2">C8</th><th class="font-normal p-2">C9</th><th class="font-normal p-2">C10 ρ</th>
            </tr></thead>
            <tbody>{DATASETS.map((d) => {
              const r = R[d], rh = isRH(d);
              return (
                <tr class="border-t border-white/[.05] align-top">
                  <td class="p-2"><DS d={d} /><div class="text-ink-3 text-[11.5px]">{short(d)}</div></td>
                  <td class={`p-2 ${r.C1.passes ? '' : 'text-sand'}`}>{r.C1.passes ? L('passes', 'pasa') : L('fails', 'falla')}</td>
                  <td class={`p-2 num ${r.C2.has_power ? '' : 'text-sand'}`}>{fmt(r.C2.power['0.5'], lang)}</td>
                  <td class="p-2 num">{fmt(r.C3.mean_rho, lang)}<div class="text-ink-3">{ci(r.C3.mean_ci)}</div></td>
                  <td class="p-2 num">{fmt(r.C4.mean_rho, lang)}<div class="text-ink-3">{ci(r.C4.mean_ci)}</div></td>
                  <td class="p-2 num">{fmt(r.C5.mean_rho, lang)}<div class="text-ink-3">{ci(r.C5.mean_ci)}</div></td>
                  <td class="p-2 num">{fmt(r.C6.mean_rho, lang)}</td>
                  <td class="p-2 num">{fmt(r.C7.overall * 100, lang)} %</td>
                  <td class="p-2">{rh ? <>{yes(r.C8.beats_persistence)}<div class="text-ink-3 num">{fmt(r.C8.median_abs_error, lang)} {L('vs', 'vs')} {fmt(r.C8.median_abs_error_persistence, lang)}</div></> : <span class="text-ink-3">n/a</span>}</td>
                  <td class="p-2">{rh ? <>{yes(r.C9.meets_threshold)}<div class="text-ink-3 num">{fmt(r.C9.overall * 100, lang)} %</div></> : <span class="text-ink-3">n/a</span>}</td>
                  <td class="p-2 num">{rh ? fmt(r.C10.pooled_within_fifth, lang) : <span class="text-ink-3">n/a</span>}</td>
                </tr>
              );
            })}</tbody>
          </table>
        </div>
        <p class="text-[12.5px] text-ink-3">{L('C7: share of unit-years at 0 or missing. C8: median absolute error of the emulation against persistence. C9: coverage of the 95 % intervals in held-out placebo tasks (gate 0.90 in every fifth).',
          'C7: proporción de unidad-años en 0 o faltantes. C8: error absoluto mediano de la emulación frente a la persistencia. C9: cobertura de los intervalos del 95 % en tareas placebo excluidas (umbral 0,90 en cada quinto).')}</p>
      </section>

      <section class="mt-12 grid gap-4">
        <H2 id="criteria">{L('The ten criteria', 'Los diez criterios')}</H2>
        <div class="grid gap-3 md:grid-cols-2">
          {CRITERIA.map((c) => (
            <div id={c.id} class="card p-4 scroll-mt-24">
              <div class="flex items-baseline gap-2"><span class="font-mono text-sand">{c.id}</span><h3 class="text-[15px] font-semibold">{c[lang]}</h3>
                <span class="ml-auto text-[11.5px] text-ink-3">{c.purposes.join(', ')}{c.rhOnly ? L(' · reharmonized only', ' · solo rearmonizados') : ''}</span></div>
              <p class="mt-1.5 text-[13.5px] text-ink-2 leading-relaxed">{WHAT[c.id][es ? 1 : 0]}</p>
            </div>
          ))}
        </div>
        <div class="card p-5 text-[13.5px] text-ink-2 leading-relaxed">
          <h3 class="text-[15px] font-semibold text-ink">{L('Decision rules', 'Reglas de decisión')}</h3>
          <ul class="mt-2 grid gap-1 list-disc pl-5">
            <li><strong class="text-ink">{PURPOSE.L[lang]}</strong>: {L('C5, then fewer zeros (C7), then the simpler dataset.', 'C5, luego menos ceros (C7), luego el conjunto más simple.')}</li>
            <li><strong class="text-ink">{PURPOSE.W[lang]}</strong>: {L('C4, then C7, then the simpler dataset.', 'C4, luego C7, luego el conjunto más simple.')}</li>
            <li><strong class="text-ink">{PURPOSE.S[lang]}</strong>: {L('C3 among the datasets that pass C1 with C2’s power at δ = 0.5 of at least 0.8; then C8, C9, C6 and the simpler dataset. If none passes the gate, none is recommended.',
              'C3 entre los conjuntos que pasan C1 con una potencia de C2 en δ = 0,5 de al menos 0,8; luego C8, C9, C6 y el conjunto más simple. Si ninguno pasa la compuerta, no se recomienda ninguno.')}</li>
          </ul>
          <p class="mt-2 text-[12.5px] text-ink-3">{L('Units are grouped by common brightness fifths (quintiles of the viirs-like-original-pw mean level over 2009–2011). All criteria use logs of the measure: a unit-year at 0 is missing in logs.',
            'Las unidades se agrupan en quintos de brillo comunes (quintiles del nivel medio de viirs-like-original-pw en 2009–2011). Todos los criterios usan logs de la medida: un unidad-año en 0 falta en logs.')}</p>
          <p class="mt-1 text-[12px] text-ink-3 font-mono break-all">{Object.entries(ev.lock).map(([f, h]) => `${f} ${h.slice(0, 16)}…`).join(' · ')}</p>
        </div>
      </section>
      <p class="mt-6 text-[12px]" style={{ color: INK[3] }}>{L('Every number on this page is read from evaluation/results/ at build time.', 'Cada cifra de esta página se lee de evaluation/results/ al construir el sitio.')}</p>
    </div>
  );
}
