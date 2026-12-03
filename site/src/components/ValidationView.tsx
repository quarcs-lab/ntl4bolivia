// Validation: what the series can be used for (the pipelines' own fitness-for-use verdicts), and how
// light lines up with what is measured on the ground: census population, electricity and assets, the
// SDSN municipal Atlas, department GDP. The audited numbers are partial correlations net of size with
// province-clustered inference (QUALITY §1, validation notebooks); the charts here are simple rank
// correlations, and say so.
import { useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, SeriesSwitch, MeasureSelect, Card, PageHead, Loading, spearman, rhoCI, OriginalBanner } from './analysis';
import { YEARS, eraRange, isPartial, type DS } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { isPreview } from '../lib/links';
import type { Core, Agg } from '../lib/data';

type Fit = { use: string; verdict: string; evidence: string; level: 'good' | 'fair' | 'poor' | 'na' };
type Bench = { census: Record<string, { pop: (number | null)[]; elec: (number | null)[]; grid: (number | null)[] }>;
  assets: Record<string, { index: (number | null)[]; internet: (number | null)[] }>;
  atlas: { ind: { k: string; t: string; sdg: number; kind: string; fam: string; sign: number }[]; v: Record<string, Record<string, (number | null)[]>> };
  gdp: Record<string, { y: number; gdp: number; extr: number; p: number }[]> };
type Files = { fv: Fit[]; fd: Fit[]; bench: Bench; core: Core; agg: Agg };

// chip text for 'poor' is a lighter rose: #dc4a63 on the card is 4.4:1, under AA for small text
const LEVEL = { good: ['#0aac23', 'credible'], fair: ['#d28e05', 'with care'], poor: ['#dc4a63', 'no'], na: ['#87a09d', 'not testable'] } as const;
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;
const dl = (p: string) => (isPreview() ? null : `${import.meta.env.BASE_URL.replace(/\/?$/, '/')}data/${p}`);

/** **bold** and `code` from the pipeline's Markdown cells, as elements (never as HTML). */
function Md({ s }: { s: string }) {
  return <>{s.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((p) => p.startsWith('**') ? <strong class="text-ink">{p.slice(2, -2)}</strong>
    : p.startsWith('`') ? <code class="text-[0.92em] text-sand">{p.slice(1, -1)}</code> : p)}</>;
}

function Fitness({ rows, ds, lang }: { rows: Fit[]; ds: DS; lang: Lang }) {
  const t = tr(lang);
  const lab = { good: t('credible', 'creíble'), fair: t('use with care', 'con cuidado'), poor: t('not credible', 'no creíble'), na: t('not testable', 'no comprobable') };
  return (
    <div class="grid gap-2 mt-3">
      {rows.map((r) => (
        <details class="rounded-xl border border-white/[.07] bg-[#0a191c] px-4 py-3 group">
          <summary class="cursor-pointer list-none flex flex-wrap items-start gap-x-3 gap-y-1">
            <span class="chip !text-[11.5px] shrink-0" style={{ borderColor: LEVEL[r.level][0], color: r.level === 'poor' ? '#ec6f84' : LEVEL[r.level][0] }}>● {lab[r.level]}</span>
            <span class="text-[14px] text-ink-2 min-w-0 flex-1"><Md s={r.use} /></span>
            <span class="text-[13px] text-ink-2 basis-full sm:basis-auto"><Md s={r.verdict} /></span>
          </summary>
          <p class="mt-2 text-[13px] text-ink-3 leading-relaxed" lang="en"><Md s={r.evidence} /></p>
        </details>
      ))}
      <p class="text-[12px] text-ink-3">{t(`From QUALITY.md §1 of the ${ds === 'viirs' ? 'VIIRS-like' : 'DMSP-like'} pipeline, word for word; open a row for the evidence. Codes in brackets point to the claims register.`,
        `De QUALITY.md §1 del pipeline ${ds === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}, textual (en inglés); abra una fila para ver la evidencia. Los códigos entre corchetes remiten al registro de afirmaciones.`)}</p>
    </div>
  );
}

export default function ValidationView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [ds, setDs] = useState<DS>('viirs');
  const [v, setV] = useState('ntl_pw_mean');
  const [bm, setBm] = useState('pop');
  const [yr, setYr] = useState(2024);
  const [ay, setAy] = useState(2024);
  const [av, setAv] = useState('ntl_pc_census');
  const { data } = useFiles<Files>({ fv: 'viirs/fitness.json', fd: 'dmsp/fitness.json', bench: 'bench.json', core: `${ds}/core.json`, agg: `${ds}/agg.json` }, [ds]);
  const changeDs = (d: DS) => { setDs(d); if (!meta?.measures.find((x) => x.id === v)?.datasets.includes(d)) setV('ntl_pw_mean'); };

  // benchmark choices and the census or Atlas years they exist for
  const choices = useMemo(() => {
    if (!data) return [];
    const B = data.bench;
    const c: { k: string; en: string; es: string; years: number[]; get: (y: number) => (number | null)[]; log?: boolean; sign: number }[] = [
      { k: 'pop', en: 'Census population', es: 'Población censal', years: Object.keys(B.census).map(Number), get: (y) => B.census[y].pop, log: true, sign: 1 },
      { k: 'elec', en: 'Households with electricity (share)', es: 'Hogares con electricidad (proporción)', years: Object.keys(B.census).map(Number), get: (y) => B.census[y].elec, sign: 1 },
      { k: 'asset', en: 'Household asset index', es: 'Índice de bienes del hogar', years: Object.keys(B.assets).map(Number), get: (y) => B.assets[y].index, sign: 1 },
      ...B.atlas.ind.map((a) => ({ k: `atlas:${a.k}`, en: `SDG ${a.sdg || '·'} · ${a.t}`, es: `ODS ${a.sdg || '·'} · ${a.t}`, years: Object.keys(B.atlas.v[a.k]).map(Number), get: (y: number) => B.atlas.v[a.k][y], sign: a.sign })),
    ];
    return c;
  }, [data]);
  const ch = choices.find((c) => c.k === bm) ?? choices[0];
  const year = ch && !ch.years.includes(yr) ? ch.years[ch.years.length - 1] : yr;

  const pts = useMemo(() => {
    if (!meta || !data || !ch || !data.core.data[v]) return [];
    const yb = ch.get(year), j = year - 1992;
    return meta.units.map((u, i) => ({ i, name: u.n, x: data.core.data[v][i][j], y: yb[i] }))
      .filter((p) => p.x !== null && p.y !== null && Number.isFinite(p.x) && Number.isFinite(p.y as number));
  }, [meta, data, ch, v, year]);

  const forest = useMemo(() => {
    if (!meta || !data || !data.core.data[av]) return [];
    const j = ay - 1992;
    const light = meta.units.map((_, i) => data.core.data[av][i][j]);
    return data.bench.atlas.ind.filter((a) => a.sign !== 0 && a.kind !== 'composite' && data.bench.atlas.v[a.k][ay]).map((a) => {
      const r = spearman(light, data.bench.atlas.v[a.k][ay]);
      if (r.rho === null) return null;
      const [lo, hi] = rhoCI(r.rho, r.n);
      return { ...a, rho: r.rho, lo, hi, n: r.n, ok: Math.sign(r.rho) === a.sign, sig: lo > 0 || hi < 0 };
    }).filter(Boolean).sort((p: any, q: any) => q.rho * q.sign - p.rho * p.sign) as any[];
  }, [meta, data, av, ay]);

  if (!meta) return <Loading lang={lang} />;
  const m = meta.measures.find((x) => x.id === v);
  const rs = pts.length ? spearman(pts.map((p) => p.x as number), pts.map((p) => p.y as number)) : null;
  const ci = rs?.rho != null ? rhoCI(rs.rho, rs.n) : null;
  const nb = forest.length, nOk = forest.filter((f) => f.ok).length, nSig = forest.filter((f) => f.ok && f.sig).length;
  const notebook = ds === 'viirs' ? 'viirs-like/bolivia343_validation.html' : 'dmsp-like/bolivia343_dmsplike_validation.html';

  return (
    <div>
      <OriginalBanner lang={lang} what={['This validation was computed on the original panels, as published. The reharmonized panels are checked against the census in their own tests.', 'Esta validación se calculó con los paneles originales, tal como se publicaron. Los paneles rearmonizados se comparan con el censo en sus propias pruebas.']} />
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Validation: lights are not GDP', 'Validación: las luces no son el PIB')}
        lead={t('Night lights measure light, not income. How far they track what is measured on the ground (population, electricity, household assets, the SDSN municipal Atlas, department GDP) decides what each series can be used for.',
          'Las luces nocturnas miden luz, no ingreso. Cuánto siguen a lo que se mide en terreno (población, electricidad, bienes de los hogares, el Atlas municipal de SDSN, el PIB departamental) decide para qué sirve cada serie.')}>
        <SeriesSwitch ds={ds} set={changeDs} lang={lang} />
        {dl(notebook) && <a class="btn" href={dl(notebook)!}>{t('The validation notebook (executed)', 'El cuaderno de validación (ejecutado)')} ↗</a>}
      </PageHead>
      {!data ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('What each series can be used for', 'Para qué sirve cada serie')} sub={ds === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}>
            <Fitness rows={ds === 'viirs' ? data.fv : data.fd} ds={ds} lang={lang} />
          </Card>

          <Card title={t('Light against a benchmark', 'Luz frente a un indicador de referencia')} sub={t('one dot per municipality', 'un punto por municipio')}>
            <div class="mt-3 flex flex-wrap gap-2.5 items-center">
              <MeasureSelect measures={meta.measures} ds={ds} v={v} set={setV} lang={lang} only={(x) => !['pop_census'].includes(x.id)} />
              <select class="ctl max-w-full sm:max-w-[420px]" value={ch?.k} onChange={(e) => setBm((e.target as HTMLSelectElement).value)} aria-label={t('Benchmark', 'Referencia')}>
                {choices.map((c) => <option value={c.k}>{c[lang]}</option>)}
              </select>
              <div class="seg" role="group">{ch?.years.map((y) => <button aria-pressed={year === y} onClick={() => setYr(y)}>{y}</button>)}</div>
            </div>
            <p class="mt-2 text-[13px] text-ink-2">
              {rs?.rho != null && ci ? <>{t('Spearman rank correlation', 'Correlación de rangos de Spearman')} <strong class="text-ink num">ρ = {fmt(rs.rho, lang)}</strong> ({t('approx. 95%', 'aprox. 95%')} {fmt(ci[0], lang)} – {fmt(ci[1], lang)}), n = {rs.n}. </> : null}
              {t('A simple correlation: larger places are brighter and better served at once. The audited figures, net of size and with province-clustered errors, are in the verdicts above.',
                'Una correlación simple: los lugares más grandes son a la vez más brillantes y mejor servidos. Las cifras auditadas, netas de tamaño y con errores agrupados por provincia, están en los veredictos de arriba.')}
              {isPartial(ds, year) ? ' ' + t(`${year} is a partial year in this series.`, `${year} es un año parcial en esta serie.`) : ''}
            </p>
            <PlotBox label={t('Scatter of light against the benchmark', 'Dispersión de la luz frente a la referencia')} height={400} deps={[ds, v, bm, year, lang, pts]} build={(w) => {
              const P = pts.filter((p) => m?.scale !== 'log' || (p.x as number) > 0).filter((p) => !ch?.log || (p.y as number) > 0);
              if (!P.length) return null;
              return Plot.plot({ width: w, height: 400, marginLeft: 56, marginBottom: 40, marginTop: 12, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
                x: { type: m?.scale === 'log' ? 'log' : 'linear', label: `${m?.[lang].name} ${year} →`, grid: true, tickSize: 0, ticks: 5, tickFormat: (x: number) => fmt(x, lang) },
                y: { type: ch?.log ? 'log' : 'linear', label: `↑ ${ch?.[lang].slice(0, 60)}`, grid: true, tickSize: 0, ticks: 5, tickFormat: (x: number) => fmt(x, lang) },
                marks: [Plot.dot(P, { x: 'x', y: 'y', r: 3.2, fill: SERIES[ds], fillOpacity: 0.6 }),
                  Plot.tip(P, Plot.pointer({ x: 'x', y: 'y', ...tipStyle, title: (d: any) => `${d.name}\n${fmt(d.x, lang)} · ${fmt(d.y, lang)}` }))] });
            }} />
          </Card>

          <Card title={t('The SDSN municipal Atlas, indicator by indicator', 'El Atlas municipal de SDSN, indicador por indicador')} sub={t('rank correlation with light, approx. 95% intervals', 'correlación de rangos con la luz, intervalos aprox. del 95%')}>
            <div class="mt-3 flex flex-wrap gap-2.5 items-center">
              <MeasureSelect measures={meta.measures} ds={ds} v={av} set={setAv} lang={lang} only={(x) => !['pop_census'].includes(x.id)} />
              <div class="seg" role="group">{[2012, 2024].map((y) => <button aria-pressed={ay === y} onClick={() => setAy(y)}>{y}</button>)}</div>
            </div>
            <p class="mt-2 text-[13px] text-ink-2">{t(`${nOk} of ${nb} signed indicators have the expected sign; ${nSig} of them clearly (interval away from zero). `, `${nOk} de ${nb} indicadores con signo esperado lo tienen; ${nSig} de ellos con claridad (intervalo lejos de cero). `)}
              {t('Simple correlations, not net of size: the audited count (partial correlations) is in the verdicts above. The composite IDS index is left out because some of its inputs are satellite-based.', 'Correlaciones simples, no netas de tamaño: el conteo auditado (correlaciones parciales) está en los veredictos de arriba. El índice compuesto IDS se excluye porque algunos de sus insumos son satelitales.')}</p>
            <div class="mt-3 grid gap-x-6 lg:grid-cols-2">
              {forest.map((f: any) => {
                const X = (r: number) => `${((r + 1) / 2) * 100}%`;
                return (
                  <div class="grid grid-cols-[minmax(0,1fr)_minmax(120px,38%)] items-center gap-3 py-1.5 border-t border-white/[.05]">
                    <div class="text-[12.5px] text-ink-2 leading-snug"><span class="text-ink-3">{lang === 'es' ? 'ODS' : 'SDG'} {f.sdg}</span> · <span lang="en">{f.t}</span></div>
                    <div class="relative h-5" title={`ρ = ${fmt(f.rho, lang)} [${fmt(f.lo, lang)}, ${fmt(f.hi, lang)}]`}>
                      <div class="absolute inset-y-0 border-l border-white/20" style={{ left: '50%' }} />
                      <div class="absolute top-1/2 h-[2px] -translate-y-1/2 rounded" style={{ left: X(f.lo), width: `calc(${X(f.hi)} - ${X(f.lo)})`, background: f.ok ? '#0aac23' : ACCENT, opacity: 0.55 }} />
                      <div class="absolute top-1/2 w-2.5 h-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full" style={{ left: X(f.rho), background: f.ok ? '#0aac23' : ACCENT }} />
                    </div>
                  </div>
                );
              })}
            </div>
            <div class="mt-2 flex flex-wrap gap-4 text-[12px] text-ink-3">
              <span><span class="inline-block w-2.5 h-2.5 rounded-full align-middle mr-1" style={{ background: '#0aac23' }} />{t('expected sign', 'signo esperado')}</span>
              <span><span class="inline-block w-2.5 h-2.5 rounded-full align-middle mr-1" style={{ background: ACCENT }} />{t('unexpected sign', 'signo inesperado')}</span>
              <span>{t('scale −1 … 0 … +1; indicators where higher is worse (poverty) are expected to fall with light', 'escala −1 … 0 … +1; en los indicadores donde más es peor (pobreza) se espera que bajen con la luz')}</span>
            </div>
          </Card>

          <Card title={t('Department GDP: a consistency check, not an estimate', 'PIB departamental: un control de coherencia, no una estimación')} sub={t('total light and GDP, first full year of each era = 100', 'luz total y PIB, primer año completo de cada era = 100')}>
            <p class="mt-2 text-[13px] text-ink-2">{t('Nine departments cannot validate growth: the tests have no power (see the verdict above). The panels show whether light and GDP move in the same broad direction inside each era.', 'Nueve departamentos no pueden validar el crecimiento: las pruebas no tienen potencia (vea el veredicto de arriba). Los paneles muestran si luz y PIB se mueven en la misma dirección general dentro de cada era.')}</p>
            <div class="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {meta.depts.map((d) => (
                <div class="rounded-xl border border-white/[.06] p-3">
                  <div class="text-[13px] font-semibold">{d.name}</div>
                  <PlotBox label={`${d.name}: GDP and light`} height={150} deps={[ds, lang, data]} build={(w) => {
                    const light = data.agg.dept[String(d.code)]?.ntl_sum ?? [];
                    const gdp = data.bench.gdp[String(d.code)] ?? [];
                    const rows: any[] = [];
                    for (const e of [1, 2] as const) {
                      const [a, b] = eraRange(ds, e); let y0 = a; while (isPartial(ds, y0)) y0++;
                      const l0 = light[y0 - 1992], g0 = gdp.find((g) => g.y === y0)?.gdp;
                      for (let y = y0; y <= b; y++) {
                        const l = light[y - 1992]; if (l0 && l) rows.push({ s: 'light', e, y, v: (l / l0) * 100 });
                        const g = gdp.find((q) => q.y === y); if (g0 && g) rows.push({ s: 'gdp', e, y, v: (g.gdp / g0) * 100, p: g.p });
                      }
                    }
                    if (!rows.length) return null;
                    return Plot.plot({ width: w, height: 150, marginLeft: 34, marginRight: 6, marginTop: 6, marginBottom: 20, style: { background: 'transparent', color: INK[2], fontSize: '10px' },
                      x: { domain: [1991.5, 2024.5], tickFormat: 'd', ticks: [1992, 2008, 2024], label: null, tickSize: 0 }, y: { type: 'log', grid: true, label: null, ticks: 3, tickSize: 0, tickFormat: (x: number) => fmt(x, lang) },
                      marks: [Plot.ruleX([eraRange(ds, 1)[1] + 0.5], { stroke: 'rgba(242,247,246,.3)' }),
                        Plot.lineY(rows.filter((r) => r.s === 'gdp'), { x: 'y', y: 'v', z: 'e', stroke: INK[1], strokeWidth: 1.6 }),
                        Plot.lineY(rows.filter((r) => r.s === 'light'), { x: 'y', y: 'v', z: 'e', stroke: SERIES[ds], strokeWidth: 1.8 }),
                        Plot.tip(rows, Plot.pointerX({ x: 'y', y: 'v', ...tipStyle, title: (r: any) => `${r.s === 'gdp' ? t('GDP', 'PIB') + (r.p ? ' (p)' : '') : t('Total light', 'Luz total')} ${r.y}\n${fmt(r.v, lang)}` }))] });
                  }} />
                </div>
              ))}
            </div>
            <div class="mt-2 flex flex-wrap gap-4 text-[12px] text-ink-3">
              <span><span class="inline-block w-4 h-[2px] align-middle mr-1" style={{ background: SERIES[ds] }} />{t('total light', 'luz total')}</span>
              <span><span class="inline-block w-4 h-[2px] align-middle mr-1" style={{ background: INK[1] }} />{t('GDP at market prices, INE (p = preliminary)', 'PIB a precios de mercado, INE (p = preliminar)')}</span>
              <span>{t('log scale; the vertical rule is the change of instrument', 'escala log; la línea vertical es el cambio de instrumento')}</span>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
