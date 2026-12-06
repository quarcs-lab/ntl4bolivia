// The Evaluation page: which dataset and statistic for which purpose, decided by criteria frozen before the run
// (evaluation/CRITERIA.md). It evaluated eight series, the plain mean and the PW mean of the four datasets, labelled
// `<dataset>/<statistic>` since amendment 1. Rendered at build time from app-data/v3/evaluation.json, so its text and
// tables are in the HTML; the two seam charts hydrate.
import { PlotBox } from './charts';
import { seamFifths } from './evalCharts';
import { CRITERIA, PURPOSES, PURPOSE, evalIds, recOf, splitEval, type EvalId, type Evaluation, type MTest, type Purpose } from '../lib/evaluation';
import { SERIES_KEYS, isRH, seriesOf, type DatasetId, type SeriesKey } from '../lib/eras';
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
  C6: ['Rank correlation of the two series’ log changes, same kind and statistic.', 'Correlación de rangos de los cambios log de las dos series, del mismo tipo y estadístico.'],
  C7: ['Share of unit-years whose measure is 0 or missing (they drop out of any log analysis).', 'Proporción de unidad-años cuya medida es 0 o falta (salen de todo análisis en logs).'],
  C8: ['The link’s emulation step at placebo seams where the truth is known, against persistence (the base year carried forward).',
    'El paso de emulación del enlace en costuras placebo donde se conoce la verdad, frente a la persistencia (el año base repetido).'],
  C9: ['Coverage of the published 95 % intervals’ emulation part in the placebo tasks, leaving each task out.',
    'Cobertura de la parte de emulación de los intervalos del 95 % publicados en las tareas placebo, dejando fuera cada tarea.'],
  C10: ['Whether the 2013 anchor’s own noise leaks into the link (near 0 is good).', 'Si el ruido propio del ancla de 2013 se filtra al enlace (cerca de 0 es bueno).'],
};

const STEP: Record<string, Bi> = {
  primary: ['primary criterion', 'criterio principal'], C7: ['fewer zeros (C7)', 'menos ceros (C7)'], simpler: ['the simpler series (original before reharmonized)', 'la serie más simple (original antes que rearmonizada)'],
};
const reasonEs = (s: string) => s.replace('fails C1', 'falla C1').replace('C2 power below the gate', 'potencia de C2 bajo el umbral').replace('no dataset passes the seam gate', 'ningún conjunto pasa la compuerta de la costura');

export default function EvaluationView({ lang, ev, titles }: Props) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const s = ui(lang);
  const R = ev.results;
  const IDS = evalIds(ev);
  const part = (id: string) => splitEval(id)!;
  const statLabel = (st: string) => (st === 'ntl_pw' ? L('PW mean', 'media ponderada') : L('plain mean', 'media simple'));
  const short = (id: EvalId) => { const { ds, stat } = part(id); return `${s.ds[seriesOf(ds)]} · ${s.kind[isRH(ds) ? 'reharmonized' : 'original']} · ${statLabel(stat)}`; };
  const DS = ({ d }: { d: EvalId }) => <a href={link('data', lang, part(d).ds)} class="font-mono text-[12.5px] text-ink hover:underline">{d}</a>;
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
          `Eight series, the plain mean and the population-weighted (PW) mean of the four datasets, were compared on ten criteria and decision rules written and frozen on ${ev.frozen}, before the evaluation was run (their SHA-256 is in criteria.lock; random seed ${ev.seed}). Each criterion is computed identically for all eight. A series is better than another on a correlation only if the province-cluster bootstrap 95 % interval of the difference excludes 0 after the Holm adjustment; otherwise the two are tied and the tie-breakers decide. Amendment 1 (${ev.amendment.date}) relabelled the series as dataset/statistic pairs for NTL4Bolivia 2.0; no number changed. The datasets’ other statistics were not evaluated.`,
          `Ocho series, la media simple y la media ponderada por población de los cuatro conjuntos, se compararon con diez criterios y reglas de decisión escritos y congelados el ${ev.frozen}, antes de ejecutar la evaluación (su SHA-256 está en criteria.lock; semilla ${ev.seed}). Cada criterio se calcula igual para las ocho. Una serie es mejor que otra en una correlación solo si el intervalo del 95 % de la diferencia, por bootstrap agrupado por provincia, excluye el 0 tras el ajuste de Holm; si no, están empatadas y deciden los criterios de desempate. La enmienda 1 (${ev.amendment.date}) reetiquetó las series como pares conjunto/estadístico para NTL4Bolivia 2.0; ninguna cifra cambió. Los demás estadísticos de los conjuntos no se evaluaron.`)}</p>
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
                  const scopeName = sc === 'overall' ? L('Among all eight series', 'Entre las ocho series') : s.ds[sc];
                  return (
                    <li class="border-t border-white/[.06] pt-3">
                      <div class="text-[12.5px] text-ink-3">{scopeName}</div>
                      {r.choice ? <>
                        <div class="mt-0.5 flex items-center gap-2"><span class="w-2.5 h-2.5 rounded-full" style={{ background: SERIES[seriesOf(part(r.choice).ds)] }} /><DS d={r.choice} /></div>
                        <div class="text-[12.5px] text-ink-2">{titles[part(r.choice).ds]} · {statLabel(part(r.choice).stat)}</div>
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
                {p !== 'L' && <li class="border-t border-white/[.06] pt-3 text-[12.5px] text-ink-3">{L('Among all eight series: not compared (the windows of this criterion differ between VIIRS-like and DMSP-like).', 'Entre las ocho series: no se comparan (las ventanas de este criterio difieren entre VIIRS-like y DMSP-like).')}</li>}
              </ul>
            </div>
          ))}
        </div>
        <div class="card p-5 text-[14px] text-ink-2 leading-relaxed">
          <h3 class="text-[16px] font-semibold text-ink">{L('What this means in practice', 'Qué significa en la práctica')}</h3>
          <ul class="mt-2 grid gap-1.5 list-disc pl-5">
            <li>{L('For a cross-section in one year (ranking units, a regression on a level), use ', 'Para un corte transversal de un año (ordenar unidades, una regresión sobre un nivel), use ')}<DS d={'viirs-like-original/ntl_mean' as EvalId} />{L(': the plain mean of the original VIIRS-like dataset. All eight series are tied on the primary criterion; it has the fewest zeros.', ': la media simple del conjunto VIIRS-like original. Las ocho series empatan en el criterio principal; esta tiene menos ceros.')}</li>
            <li>{L('Any other statistic (percentiles, extremes, spread, extent of light) was not evaluated: it is offered as computed, and its own caveats apply.', 'Cualquier otro estadístico (percentiles, extremos, dispersión, extensión de la luz) no fue evaluado: se ofrece tal como se calculó, con sus propias advertencias.')}</li>
            <li>{L('For change within one era, use the plain mean of the original dataset of the series whose era you need. Read change only between two years of the same era.', 'Para el cambio dentro de una era, use la media simple del conjunto original de la serie cuya era necesita. Lea el cambio solo entre dos años de la misma era.')}</li>
            <li>{L('For change across the seam (for example 2001 → 2024), the evaluation recommends no series. If you need such a change, take it from a reharmonized dataset, report its 95 % interval, and say that the evaluation did not validate it. The API and the MCP server do exactly this.', 'Para el cambio a través de la costura (por ejemplo 2001 → 2024), la evaluación no recomienda ninguna serie. Si necesita ese cambio, tómelo de un conjunto rearmonizado, informe su intervalo del 95 % y diga que la evaluación no lo validó. La API y el servidor MCP hacen exactamente eso.')}
              {' '}<a class="text-sand hover:underline" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>{s.nav.ai}</a></li>
          </ul>
        </div>
      </section>

      <section class="mt-12 grid gap-4">
        <H2 id="seam">{L('Why nothing passes across the seam', 'Por qué nada pasa a través de la costura')}</H2>
        <p class="text-[14.5px] text-ink-2 max-w-[860px] leading-relaxed">{L(
          `C1 measures, for each brightness fifth, how far the change across the seam departs from the ordinary changes inside one era. A dataset passes only if no fifth’s seam ranks beyond the 5 % level and C2 shows the test could catch a seam of half a log point. In the original VIIRS-like dataset the dimmest fifth jumps at the seam in both statistics (in the PW mean, four fifths do). Reharmonization removes most of the jump, but its PW mean still fails in the dimmest fifth, and its plain mean passes C1 with a power below the gate. In the DMSP-like series every series passes C1, but with ${R['dmsp-like-original/ntl_mean' as EvalId].C1.ordinary_windows} ordinary windows and few lit units in the dark fifths the test cannot tell a seam of δ = 0.5 from noise, so a pass is not evidence of continuity.`,
          `C1 mide, para cada quinto de brillo, cuánto se aparta el cambio a través de la costura de los cambios ordinarios dentro de una era. Un conjunto pasa solo si la costura de ningún quinto queda más allá del nivel del 5 % y C2 muestra que la prueba podría detectar una costura de medio punto log. En el conjunto VIIRS-like original el quinto más tenue salta en la costura en los dos estadísticos (en la media ponderada, cuatro quintos). La rearmonización elimina la mayor parte del salto, pero su media ponderada sigue fallando en el quinto más tenue, y su media simple pasa C1 con una potencia bajo el umbral. En la serie DMSP-like todas las series pasan C1, pero con ${R['dmsp-like-original/ntl_mean' as EvalId].C1.ordinary_windows} ventanas ordinarias y pocas unidades iluminadas en los quintos oscuros la prueba no distingue una costura de δ = 0,5 del ruido, así que aprobar no es evidencia de continuidad.`)}</p>
        <div class="grid gap-4 md:grid-cols-2">
          {SERIES_KEYS.map((sk) => (
            <div class="card p-4">
              <h3 class="text-[15px] font-semibold">{s.ds[sk]} <span class="text-ink-3 font-normal">· C1 · {sk === 'viirs-like' ? '2011 → 2013' : '2013 → 2014'}</span></h3>
              <PlotBox label={L(`${s.ds[sk]}: the seam by brightness fifth`, `${s.ds[sk]}: la costura por quinto de brillo`)} height={240} deps={[lang]}
                build={(w) => seamFifths({ ev, series: sk, lang, width: w, height: 240 })} />
              <table class="mt-2 w-full text-[12.5px]">
                <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{L('Series', 'Serie')}</th><th class="text-right font-normal">C1</th><th class="text-right font-normal">{L('C2 power at δ = 0.5', 'Potencia C2 en δ = 0,5')}</th></tr></thead>
                <tbody>{IDS.filter((d) => seriesOf(part(d).ds) === sk).map((d) => (
                  <tr class="border-t border-white/[.05]"><td class="py-1 font-mono">{d.replace(/^(viirs|dmsp)-like-/, '')}</td>
                    <td class={`text-right ${R[d].C1.passes ? '' : 'text-sand'}`}>{R[d].C1.passes ? L('passes', 'pasa') : L('fails', 'falla')}</td>
                    <td class={`text-right num ${R[d].C2.has_power ? '' : 'text-sand'}`}>{fmt(R[d].C2.power['0.5'], lang)}</td></tr>
                ))}</tbody>
              </table>
            </div>
          ))}
        </div>
        <p class="text-[12.5px] text-ink-3">{L('Dots: z of each fifth (filled = the seam ranks beyond the 5 % level). Dashed grey: original; coloured: reharmonized; thin: plain mean; thick: PW mean. The power gate is 0.8.',
          'Puntos: z de cada quinto (relleno = la costura queda más allá del nivel del 5 %). Gris discontinuo: original; en color: rearmonizado; fino: media simple; grueso: ponderada por población. El umbral de potencia es 0,8.')}</p>
      </section>

      <section class="mt-12 grid gap-4">
        <H2 id="scorecard">{L('The scorecard', 'La tabla de resultados')}</H2>
        <p class="text-[14px] text-ink-2 max-w-[860px]">{L('Every criterion for every evaluated series. Correlations are means over benchmarks with their province-cluster bootstrap 95 % interval. C8–C10 apply to the reharmonized datasets only.',
          'Cada criterio para cada serie evaluada. Las correlaciones son medias sobre los indicadores, con su intervalo del 95 % por bootstrap agrupado por provincia. C8–C10 solo se aplican a los conjuntos rearmonizados.')}</p>
        <div class="card overflow-x-auto">
          <table class="w-full text-[12.5px] min-w-[1080px]">
            <thead class="text-ink-3 text-left"><tr>
              <th class="font-normal p-2">{L('Series', 'Serie')}</th><th class="font-normal p-2">C1</th><th class="font-normal p-2">C2 (δ = 0.5)</th><th class="font-normal p-2">C3 ρ</th><th class="font-normal p-2">C4 ρ</th>
              <th class="font-normal p-2">C5 ρ</th><th class="font-normal p-2">C6 ρ</th><th class="font-normal p-2">C7</th><th class="font-normal p-2">C8</th><th class="font-normal p-2">C9</th><th class="font-normal p-2">C10 ρ</th>
            </tr></thead>
            <tbody>{IDS.map((d) => {
              const r = R[d], rh = isRH(part(d).ds);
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
            <li><strong class="text-ink">{PURPOSE.L[lang]}</strong>: {L('C5, then fewer zeros (C7), then the simpler series (original before reharmonized, plain mean before PW mean).', 'C5, luego menos ceros (C7), luego la serie más simple (original antes que rearmonizada, media simple antes que ponderada).')}</li>
            <li><strong class="text-ink">{PURPOSE.W[lang]}</strong>: {L('C4, then C7, then the simpler series.', 'C4, luego C7, luego la serie más simple.')}</li>
            <li><strong class="text-ink">{PURPOSE.S[lang]}</strong>: {L('C3 among the series that pass C1 with C2’s power at δ = 0.5 of at least 0.8; then C8, C9, C6 and the simpler series. If none passes the gate, none is recommended.',
              'C3 entre las series que pasan C1 con una potencia de C2 en δ = 0,5 de al menos 0,8; luego C8, C9, C6 y la serie más simple. Si ninguna pasa la compuerta, no se recomienda ninguna.')}</li>
          </ul>
          <p class="mt-2 text-[12.5px] text-ink-3">{L('Units are grouped by common brightness fifths (quintiles of the mean level of viirs-like-original/ntl_pw over 2009–2011). All criteria use logs of the statistic: a unit-year at 0 is missing in logs.',
            'Las unidades se agrupan en quintos de brillo comunes (quintiles del nivel medio de viirs-like-original/ntl_pw en 2009–2011). Todos los criterios usan logs del estadístico: un unidad-año en 0 falta en logs.')}</p>
          <p class="mt-1 text-[12px] text-ink-3 font-mono break-all">{ev.lock.map((h) => `${h.path}${h.prefix ? ` [${L('first', 'primeros')} ${h.prefix} bytes]` : ''} ${h.sha256.slice(0, 16)}…`).join(' · ')}</p>
        </div>
      </section>
      {ev.monthly && <MonthlySeam lang={lang} m={ev.monthly} />}
      <p class="mt-6 text-[12px]" style={{ color: INK[3] }}>{L('Every number on this page is read from evaluation/results/ at build time.', 'Cada cifra de esta página se lee de evaluation/results/ al construir el sitio.')}</p>
    </div>
  );
}

/** Amendment 2: the monthly datasets' seam check (M1–M4 by fifth), the rule's verdict, and the same check re-run on
 *  the reharmonized monthly dataset (descriptive). The Monthly series page links here (#monthly). */
function MonthlySeam({ lang, m }: { lang: Lang; m: NonNullable<Evaluation['monthly']> }) {
  const es = lang === 'es', L = (en: string, sp: string) => (es ? sp : en);
  const runs = Object.entries(m.runs);
  const z1 = (z: number | null) => (z === null ? '—' : (es ? z.toFixed(1).replace('.', ',') : z.toFixed(1)));
  const failed = (t: MTest) => [...Object.entries(t.by_fifth).filter(([, v]) => v.fails).map(([q]) => `Q${q}`), ...(t.gradient.fails ? [L('gradient', 'gradiente')] : [])];
  const verdict = (t: MTest) => { const f = failed(t); return f.length ? `${L('fails', 'falla')}: ${f.join(', ')}` : L('passes', 'pasa'); };
  const label = (k: string) => { const [d, c] = k.split('/'); return { d, c, stat: c.startsWith('ntl_pw') ? L('PW mean', 'media ponderada') : L('plain mean', 'media simple') }; };
  const Cell = ({ v }: { v: { z: number | null; fails: boolean } }) => (
    <td class={`p-2 num text-right ${v.fails ? 'text-sand' : ''}`}>{z1(v.z)}{v.fails ? ' ✕' : ''}</td>);
  const H2c = 'scroll-mt-24 text-[24px] font-semibold tracking-tight';
  return (
    <section class="mt-12 grid gap-4">
      <h2 id="monthly" class={H2c}>{L('The monthly datasets’ seam (amendment 2)', 'La costura de los conjuntos mensuales (enmienda 2)')}</h2>
      <p class="text-[14.5px] text-ink-2 max-w-[860px] leading-relaxed">{L(
        `NTL4Bolivia 2.1 adds two monthly VIIRS-like datasets. Amendment 2, frozen on ${m.amendment} before it ran, checks the original one at its seam, ${m.seam[0]} → ${m.seam[1]}, for the plain mean and the PW mean. M1 compares the 12 same-month changes across the seam (so the seasons cancel) with every block of 12 ordinary changes inside one era, by brightness fifth; M2 is M1’s power. M3 tests the one-month jump after each era’s seasons are taken out. M4 repeats both at the January 2017 VIIRS input step, and only describes it. The rule: build a reharmonized monthly dataset unless M1 and M3 pass in every fifth, with M2 power of at least 0.8, for both statistics.`,
        `NTL4Bolivia 2.1 añade dos conjuntos mensuales VIIRS-like. La enmienda 2, congelada el ${m.amendment} antes de ejecutarse, examina el original en su costura, ${m.seam[0]} → ${m.seam[1]}, para la media simple y la media ponderada. M1 compara los 12 cambios del mismo mes a través de la costura (así se cancelan las estaciones) con cada bloque de 12 cambios ordinarios dentro de una era, por quinto de brillo; M2 es la potencia de M1. M3 prueba el salto de un mes tras quitar las estaciones de cada era. M4 repite ambas en el escalón de enero de 2017 de la entrada VIIRS, solo para describirlo. La regla: construir un conjunto mensual rearmonizado salvo que M1 y M3 pasen en todos los quintos, con una potencia de M2 de al menos 0,8, para los dos estadísticos.`)}</p>
      <div class="card p-4 text-[14px] text-ink-2 leading-relaxed max-w-[860px]">
        <strong class="text-ink">{L('Verdict', 'Veredicto')}:</strong>{' '}
        {m.decision.reharmonize
          ? L(`the original failed (${m.decision.missed.join('; ')}), so viirs-like-monthly-reharmonized was built: era 1 linked to era 2 unit by unit, by links re-fitted on the months’ yearly means.`,
            `el original falló (${m.decision.missed.join('; ')}), así que se construyó viirs-like-monthly-reharmonized: la era 1 enlazada a la era 2 unidad por unidad, con enlaces reajustados sobre las medias anuales de los meses.`)
          : L('the original passed; no reharmonized monthly dataset was needed.', 'el original pasó; no hizo falta un conjunto mensual rearmonizado.')}
        {' '}{L('The same check re-run on the reharmonized dataset (below, descriptive) still fails in several fifths: in both monthly datasets, read change within one era. Neither is evaluated against the benchmarks (C3–C10 are annual).',
          'La misma prueba aplicada de nuevo al conjunto rearmonizado (abajo, descriptiva) sigue fallando en varios quintos: en los dos conjuntos mensuales, lea el cambio dentro de una era. Ninguno se evalúa frente a los indicadores (C3–C10 son anuales).')}
      </div>
      <div class="card overflow-x-auto">
        <table class="w-full text-[12.5px] min-w-[980px]">
          <thead class="text-ink-3 text-left"><tr>
            <th class="font-normal p-2">{L('Dataset · column', 'Conjunto · columna')}</th>
            {['1', '2', '3', '4', '5'].map((q) => <th class="font-normal p-2 text-right">M1 Q{q}</th>)}
            <th class="font-normal p-2 text-right">{L('M1 gradient', 'M1 gradiente')}</th>
            <th class="font-normal p-2 text-right">{L('M2 power δ = 0.5', 'M2 potencia δ = 0,5')}</th>
            <th class="font-normal p-2">M3</th><th class="font-normal p-2">{L('M4 (2017 step)', 'M4 (escalón 2017)')}</th>
          </tr></thead>
          <tbody>{runs.map(([k, r]) => { const x = label(k); return (
            <tr class="border-t border-white/[.05] align-top">
              <td class="p-2"><span class="font-mono text-ink">{x.d}</span> · <span class="font-mono">{x.c}</span>
                <div class="text-ink-3 text-[11.5px]">{x.stat} · {r.evaluated ? L('the rule’s check', 'la prueba de la regla') : L('re-run after the links, descriptive', 'aplicada tras los enlaces, descriptiva')}</div></td>
              {['1', '2', '3', '4', '5'].map((q) => <Cell v={r.M1.by_fifth[q]} />)}
              <Cell v={r.M1.gradient} />
              <td class={`p-2 num text-right ${r.M2.has_power ? '' : 'text-sand'}`}>{fmt(r.M2.power['0.5'], lang)}</td>
              <td class={`p-2 ${r.M3.passes ? '' : 'text-sand'}`}>{verdict(r.M3)}</td>
              <td class="p-2 text-ink-3">{L('12 months', '12 meses')}: {verdict(r.M4.block)}<br />{L('one month', 'un mes')}: {verdict(r.M4.one_month)}</td>
            </tr>); })}</tbody>
        </table>
      </div>
      <p class="text-[12.5px] text-ink-3 max-w-[860px]">{L('M1: z of the seam block for each fifth (Q1 the dimmest, Q5 the brightest) and for the gradient Q1 − Q5, in robust standard deviations of the ordinary blocks; ✕ = its rank p is at most 0.05. The power gate is 0.8.',
        'M1: z del bloque de la costura para cada quinto (Q1 el más tenue, Q5 el más brillante) y para el gradiente Q1 − Q5, en desviaciones estándar robustas de los bloques ordinarios; ✕ = su p de rango es como mucho 0,05. El umbral de potencia es 0,8.')}</p>
      <div class="flex flex-wrap gap-2">
        <a class="btn" href={link('docs', lang, 'evaluation/monthly')}>{L('The full check (MONTHLY.md)', 'La prueba completa (MONTHLY.md, en inglés)')}</a>
        <a class="btn" href={`${link('docs', lang, 'evaluation/criteria')}#amendment-2-2026-12-06-the-monthly-viirs-like-datasets-seam-check`}>{L('Amendment 2 (CRITERIA.md)', 'Enmienda 2 (CRITERIA.md, en inglés)')}</a>
        <a class="btn" href={asset('data/evaluation/results/monthly/decision.json')}>{L('The verdict (JSON)', 'El veredicto (JSON)')}</a>
        <a class="btn" href={link('docs', lang, 'viirs-like-monthly-reharmonized/quality')}>{L('The residual seam (QUALITY)', 'La costura residual (QUALITY, en inglés)')}</a>
        <a class="btn" href={link('monthly', lang)}>{L('Monthly series', 'Series mensuales')} →</a>
      </div>
    </section>
  );
}
