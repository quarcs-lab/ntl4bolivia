// Validation: what each dataset's evaluated statistics (the mean and the PW mean) can be used for (the common
// evaluation's recommendation), and how light lines up with what is measured on the ground: census population,
// electricity and assets, the SDSN municipal Atlas, department GDP. The audited numbers are the validation notebook
// of the chosen evaluated statistic (partial correlations net of size, province-clustered); the interactive charts
// take any statistic of the dataset and are simple rank correlations, and say so.
import { useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, Selector, StatSelect, Card, PageHead, Loading, spearman, rhoCI, useSel } from './analysis';
import { eraRange, eraBreak, isPartial, seriesOf, EVALUATED, type StatId } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { asset, link } from '../lib/links';
import { normAgg, statPath, type AggFile, type StatFile } from '../lib/data';
import { fmtStat, hasStat, isEvaluated, keepStat, statName } from '../lib/statistics';

type Bench = { census: Record<string, { pop: (number | null)[]; elec: (number | null)[]; grid: (number | null)[] }>;
  assets: Record<string, { index: (number | null)[]; internet: (number | null)[] }>;
  atlas: { ind: { k: string; t: string; sdg: number; kind: string; fam: string; sign: number }[]; v: Record<string, Record<string, (number | null)[]>> };
  gdp: Record<string, { y: number; gdp: number; extr: number; p: number }[]> };
type Files = { bench: Bench; x: StatFile; ax: StatFile; agg: AggFile; sum: any };
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

export default function ValidationView({ lang }: { lang: Lang }) {
  const t = tr(lang), es = lang === 'es';
  const meta = useMeta();
  // the page's selection: a dataset and one of its evaluated statistics (the notebook cards); the scatter and the
  // Atlas card take any statistic of the dataset (vSel, avSel: '' = the page's statistic)
  const [selection, setSelection] = useSel(meta, undefined, isEvaluated);
  const { ds, stat } = selection;
  const sk = seriesOf(ds);
  const [vSel, setV] = useState<StatId>('');
  const [avSel, setAv] = useState<StatId>('');
  const [bm, setBm] = useState('pop');
  const [yr, setYr] = useState(2024);
  const [ay, setAy] = useState(2024);
  const own = (x: StatId) => (meta && x && hasStat(meta, ds, x) ? x : x && meta ? keepStat(meta, ds, x) : stat);
  const v = vSel ? own(vSel) : stat, av = avSel ? own(avSel) : stat;
  const { data } = useFiles<Files>({ bench: 'bench.json', x: statPath(ds, v), ax: statPath(ds, av), agg: `ds/${ds}/agg.json`, sum: `ds/${ds}/summary.json` }, [ds, v, av]);
  const cubeOf = (x: StatId) => (!data ? undefined : x === v ? data.x.data : x === av ? data.ax.data : undefined);
  const notCensus = (x: StatId) => x !== 'ntl_pc_census' && hasStat(meta!, ds, x);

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
    const cube = cubeOf(v);
    if (!meta || !data || !ch || !cube) return [];
    const yb = ch.get(year), j = year - 1992;
    return meta.units.map((u, i) => ({ i, name: u.n, x: cube[i][j], y: yb[i] }))
      .filter((q) => q.x !== null && q.y !== null && Number.isFinite(q.x) && Number.isFinite(q.y as number));
  }, [meta, data, ch, v, year]);

  const forest = useMemo(() => {
    const cube = cubeOf(av);
    if (!meta || !data || !cube) return [];
    const j = ay - 1992;
    const light = meta.units.map((_, i) => cube[i][j]);
    return data.bench.atlas.ind.filter((a) => a.sign !== 0 && a.kind !== 'composite' && data.bench.atlas.v[a.k][ay]).map((a) => {
      const r = spearman(light, data.bench.atlas.v[a.k][ay]);
      if (r.rho === null) return null;
      const [lo, hi] = rhoCI(r.rho, r.n);
      return { ...a, rho: r.rho, lo, hi, n: r.n, ok: Math.sign(r.rho) === a.sign, sig: lo > 0 || hi < 0 };
    }).filter(Boolean).sort((p: any, q: any) => q.rho * q.sign - p.rho * p.sign) as any[];
  }, [meta, data, av, ay]);

  if (!meta) return <Loading lang={lang} />;
  const m = meta.stats[v];
  const rs = pts.length ? spearman(pts.map((q) => q.x as number), pts.map((q) => q.y as number)) : null;
  const ci = rs?.rho != null ? rhoCI(rs.rho, rs.n) : null;
  const nb = forest.length, nOk = forest.filter((f) => f.ok).length, nSig = forest.filter((f) => f.ok && f.sig).length;
  const F = meta.datasets[ds].fitness;
  const V = data?.sum?.statistics?.[stat]?.validation;
  const A2 = (V?.A2?.rows ?? []) as any[];
  const B4 = (V?.B4?.seam ?? []) as any[];
  const sColor = SERIES[sk];
  const agg = data ? normAgg(data.agg) : null;
  const notebook = asset(`data/${ds}/notebooks/validation_${stat}.html`);

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Validation: lights are not GDP', 'Validación: las luces no son el PIB')}
        lead={t('Night lights measure light, not income. How far each dataset tracks what is measured on the ground (population, electricity, household assets, the SDSN municipal Atlas, department GDP) decides what it can be used for. The audited validation covers the two evaluated statistics, the mean and the PW mean; the interactive charts take any statistic.',
          'Las luces nocturnas miden luz, no ingreso. Cuánto sigue cada conjunto a lo que se mide en terreno (población, electricidad, bienes de los hogares, el Atlas municipal de SDSN, el PIB departamental) decide para qué sirve. La validación auditada cubre los dos estadísticos evaluados, la media y la media ponderada; los gráficos interactivos aceptan cualquier estadístico.')}>
        <Selector meta={meta} sel={selection} set={setSelection} lang={lang} only={isEvaluated} />
        <a class="btn" href={notebook}>{t('The validation notebook (executed)', 'El cuaderno de validación (ejecutado)')} ↗</a>
      </PageHead>
      <p class="-mt-2 mb-4 text-[12.5px] text-ink-3"><a href={link('data', lang, ds)} class="font-mono text-ink-2 hover:underline">{ds}</a> · <span class="font-mono">{stat}</span></p>
      {!data ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('What the evaluation recommends this dataset for', 'Para qué recomienda la evaluación este conjunto')} sub={t('the common evaluation, criteria fixed before the run', 'la evaluación común, criterios fijados antes de ejecutarla')}>
            <ul class="mt-2 grid gap-1 text-[13.5px] text-ink-2 list-disc pl-5" lang="en">{F.bullets.map((b) => <li>{b.replace(/`/g, '')}</li>)}</ul>
            <div class="mt-3 overflow-x-auto"><table class="w-full text-[13.5px] min-w-[620px]">
              <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{t('Purpose', 'Propósito')}</th><th class="text-left font-normal">{t('Recommended', 'Recomendado')}</th>
                {EVALUATED.map((e) => <th class={`text-left font-normal ${e === stat ? 'text-ink' : ''}`}>{statName(meta, e, lang, true)}</th>)}</tr></thead>
              <tbody>{F.rows.map((r) => <tr class="border-t border-white/[.05]"><td class="py-1.5 pr-3" lang="en">{r.purpose}</td>
                <td class={`pr-3 font-mono text-[12.5px] ${r.recommended === `${ds}/${stat}` ? 'text-[#7fe3d6]' : r.recommended.startsWith('none') ? 'text-sand' : 'text-ink-2'}`}>{r.recommended}</td>
                {EVALUATED.map((e) => <td class={`pr-3 num ${e === stat ? 'text-ink' : 'text-ink-3'}`}>{r.evidence[e] ?? '—'}</td>)}</tr>)}</tbody>
            </table></div>
            <a class="mt-3 inline-block text-[13px] text-sand hover:underline" href={link('evaluation', lang)}>{t('The evaluation, criterion by criterion', 'La evaluación, criterio por criterio')} →</a>
          </Card>

          {A2.length > 0 && (
            <Card title={t('Levels against the census, net of size', 'Niveles frente al censo, netos de tamaño')} sub={`${statName(meta, stat, lang)} · ${t('the validation notebook (A2): partial correlation given ln population, province-cluster bootstrap 95 % CI, Holm-adjusted p', 'el cuaderno de validación (A2): correlación parcial dado ln población, IC 95 % por bootstrap agrupado por provincia, p ajustado por Holm')}`}>
              <div class="mt-3 grid gap-x-6 lg:grid-cols-2">
                {A2.map((r) => {
                  const X = (x: number) => `${((x + 1) / 2) * 100}%`;
                  return (
                    <div class="grid grid-cols-[minmax(0,1fr)_minmax(120px,40%)] items-center gap-3 py-1.5 border-t border-white/[.05]">
                      <div class="text-[12.5px] text-ink-2 leading-snug"><span lang="en">{r.benchmark}</span> <span class="text-ink-3 num">{r.year}{r['light year'] !== r.year ? ` (${t('light', 'luz')} ${r['light year']})` : ''} · n = {r.n}</span></div>
                      <div class="relative h-5" title={`r = ${fmt(r.partial_r, lang)} [${fmt(r.ci_lo, lang)}, ${fmt(r.ci_hi, lang)}] · p (Holm) = ${fmt(r.p_holm, lang)}`}>
                        <div class="absolute inset-y-0 border-l border-white/20" style={{ left: '50%' }} />
                        <div class="absolute top-1/2 h-[2px] -translate-y-1/2 rounded" style={{ left: X(r.ci_lo), width: `calc(${X(r.ci_hi)} - ${X(r.ci_lo)})`, background: sColor, opacity: 0.6 }} />
                        <div class="absolute top-1/2 w-2.5 h-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full" style={{ left: X(r.partial_r), background: sColor }} />
                      </div>
                    </div>
                  );
                })}
              </div>
              <p class="mt-2 text-[12px] text-ink-3">{t('Scale −1 … 0 … +1. In the census years the light year is the nearest full year of the series.', 'Escala −1 … 0 … +1. En los años censales el año de luz es el año completo más cercano de la serie.')}</p>
            </Card>
          )}

          {B4.length > 0 && (
            <Card title={t('The seam, by brightness fifth', 'La costura, por quinto de brillo')} sub={`${statName(meta, stat, lang)} · ${t('the validation notebook (B4): the seam change of each fifth against its range of ordinary within-era changes', 'el cuaderno de validación (B4): el cambio en la costura de cada quinto frente a su rango de cambios ordinarios dentro de una era')}`}>
              <PlotBox label={t('Seam change by fifth', 'Cambio en la costura por quinto')} height={230} deps={[ds, stat, lang, B4]} build={(w) => {
                const rows = B4.filter((r) => r.change !== null);
                if (!B4.length) return null;
                return Plot.plot({ width: w, height: 230, marginLeft: 46, marginTop: 10, marginBottom: 28, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
                  x: { domain: B4.map((r) => r.fifth), label: null, tickSize: 0, padding: 0.4 }, y: { grid: true, label: t('log change', 'cambio log'), labelAnchor: 'top', tickSize: 0 },
                  marks: [Plot.ruleY([0], { stroke: 'rgba(242,247,246,.3)' }),
                    Plot.barY(B4, { x: 'fifth', y1: 'ordinary min', y2: 'ordinary max', fill: 'rgba(255,255,255,.1)' }),
                    Plot.tickY(B4, { x: 'fifth', y: 'ordinary median', stroke: INK[3], strokeWidth: 1.5 }),
                    Plot.dot(rows, { x: 'fifth', y: 'change', r: 5, stroke: sColor, strokeWidth: 2, fill: (d: any) => (d['outside ordinary range'] ? ACCENT : '#0b1e22') }),
                    Plot.tip(B4, Plot.pointerX({ x: 'fifth', y: (d: any) => d.change ?? d['ordinary median'], ...tipStyle,
                      title: (d: any) => `${d.fifth} · ${d.units} ${t('units', 'unidades')}\n${t('seam', 'costura')}: ${d.change === null ? '—' : fmt(d.change, lang)}\n${t('ordinary', 'ordinario')}: ${fmt(d['ordinary min'], lang)} … ${fmt(d['ordinary max'], lang)}` }))] });
              }} />
              <p class="mt-1 text-[12px] text-ink-3">{t(`Grey bar: the range of ordinary changes over windows of the same length inside one era; tick: their median; dot: the change across the seam (${eraBreak(ds)[0]}→${eraBreak(ds)[1]}), red when outside the ordinary range. A fifth with no units has no dot.`,
                `Barra gris: el rango de cambios ordinarios en ventanas de la misma longitud dentro de una era; marca: su mediana; punto: el cambio a través de la costura (${eraBreak(ds)[0]}→${eraBreak(ds)[1]}), rojo si queda fuera del rango ordinario. Un quinto sin unidades no tiene punto.`)}</p>
            </Card>
          )}

          <Card title={t('Light against a benchmark', 'Luz frente a un indicador de referencia')} sub={t('one dot per municipality', 'un punto por municipio')}>
            <div class="mt-3 flex flex-wrap gap-2.5 items-center">
              <StatSelect meta={meta} ds={ds} stat={v} pick={(x) => setV(x === stat ? '' : x)} lang={lang} only={notCensus} />
              <select class="ctl max-w-full sm:max-w-[420px]" value={ch?.k} onChange={(e) => setBm((e.target as HTMLSelectElement).value)} aria-label={t('Benchmark', 'Referencia')}>
                {choices.map((c) => <option value={c.k}>{c[lang]}</option>)}
              </select>
              <div class="seg" role="group">{ch?.years.map((y) => <button aria-pressed={year === y} onClick={() => setYr(y)}>{y}</button>)}</div>
            </div>
            <p class="mt-2 text-[13px] text-ink-2">
              {rs?.rho != null && ci ? <>{t('Spearman rank correlation', 'Correlación de rangos de Spearman')} <strong class="text-ink num">ρ = {fmt(rs.rho, lang)}</strong> ({t('approx. 95%', 'aprox. 95%')} {fmt(ci[0], lang)} – {fmt(ci[1], lang)}), n = {rs.n}. </> : null}
              {t('A simple correlation: larger places are brighter and better served at once. The audited figures, net of size and with province-clustered errors, are in the notebook card above.',
                'Una correlación simple: los lugares más grandes son a la vez más brillantes y mejor servidos. Las cifras auditadas, netas de tamaño y con errores agrupados por provincia, están en la tarjeta del cuaderno, arriba.')}
              {isPartial(ds, year) ? ' ' + t(`${year} is a partial year in this series.`, `${year} es un año parcial en esta serie.`) : ''}
            </p>
            <PlotBox label={t('Scatter of light against the benchmark', 'Dispersión de la luz frente a la referencia')} height={400} deps={[ds, v, bm, year, lang, pts]} build={(w) => {
              const P = pts.filter((q) => m.scale !== 'log' || (q.x as number) > 0).filter((q) => !ch?.log || (q.y as number) > 0);
              if (!P.length) return null;
              return Plot.plot({ width: w, height: 400, marginLeft: 56, marginBottom: 40, marginTop: 12, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
                x: { type: m.scale === 'log' ? 'log' : 'linear', label: `${m[lang].name} ${year} →`, grid: true, tickSize: 0, ticks: 5, tickFormat: (x: number) => fmtStat(meta, ds, v, x, lang, false) },
                y: { type: ch?.log ? 'log' : 'linear', label: `↑ ${ch?.[lang].slice(0, 60)}`, grid: true, tickSize: 0, ticks: 5, tickFormat: (x: number) => fmt(x, lang) },
                marks: [Plot.dot(P, { x: 'x', y: 'y', r: 3.2, fill: sColor, fillOpacity: 0.6 }),
                  Plot.tip(P, Plot.pointer({ x: 'x', y: 'y', ...tipStyle, title: (d: any) => `${d.name}\n${fmtStat(meta, ds, v, d.x, lang)} · ${fmt(d.y, lang)}` }))] });
            }} />
          </Card>

          <Card title={t('The SDSN municipal Atlas, indicator by indicator', 'El Atlas municipal de SDSN, indicador por indicador')} sub={t('rank correlation with light, approx. 95% intervals', 'correlación de rangos con la luz, intervalos aprox. del 95%')}>
            <div class="mt-3 flex flex-wrap gap-2.5 items-center">
              <StatSelect meta={meta} ds={ds} stat={av} pick={(x) => setAv(x === stat ? '' : x)} lang={lang} only={notCensus} />
              <div class="seg" role="group">{[2012, 2024].map((y) => <button aria-pressed={ay === y} onClick={() => setAy(y)}>{y}</button>)}</div>
            </div>
            <p class="mt-2 text-[13px] text-ink-2">{t(`${nOk} of ${nb} signed indicators have the expected sign; ${nSig} of them clearly (interval away from zero). `, `${nOk} de ${nb} indicadores con signo esperado lo tienen; ${nSig} de ellos con claridad (intervalo lejos de cero). `)}
              {t('Simple correlations, not net of size. The composite IDS index is left out because some of its inputs are satellite-based.', 'Correlaciones simples, no netas de tamaño. El índice compuesto IDS se excluye porque algunos de sus insumos son satelitales.')}</p>
            <div class="mt-3 grid gap-x-6 lg:grid-cols-2">
              {forest.map((f: any) => {
                const X = (r: number) => `${((r + 1) / 2) * 100}%`;
                return (
                  <div class="grid grid-cols-[minmax(0,1fr)_minmax(120px,38%)] items-center gap-3 py-1.5 border-t border-white/[.05]">
                    <div class="text-[12.5px] text-ink-2 leading-snug"><span class="text-ink-3">{es ? 'ODS' : 'SDG'} {f.sdg}</span> · <span lang="en">{f.t}</span></div>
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

          <Card title={t('Department GDP: a consistency check, not an estimate', 'PIB departamental: un control de coherencia, no una estimación')} sub={t('total light of the dataset and GDP, first full year of each era = 100', 'luz total del conjunto y PIB, primer año completo de cada era = 100')}>
            <p class="mt-2 text-[13px] text-ink-2">{t('Nine departments cannot validate growth: the tests have no power. The panels show whether light and GDP move in the same broad direction inside each era.', 'Nueve departamentos no pueden validar el crecimiento: las pruebas no tienen potencia. Los paneles muestran si luz y PIB se mueven en la misma dirección general dentro de cada era.')}</p>
            <div class="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {meta.depts.map((d) => (
                <div class="rounded-xl border border-white/[.06] p-3">
                  <div class="text-[13px] font-semibold">{d.name}</div>
                  <PlotBox label={`${d.name}: GDP and light`} height={150} deps={[ds, lang, data]} build={(w) => {
                    const light = agg?.dept[String(d.code)]?.ntl_sum ?? [];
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
                        Plot.lineY(rows.filter((r) => r.s === 'light'), { x: 'y', y: 'v', z: 'e', stroke: sColor, strokeWidth: 1.8 }),
                        Plot.tip(rows, Plot.pointerX({ x: 'y', y: 'v', ...tipStyle, title: (r: any) => `${r.s === 'gdp' ? t('GDP', 'PIB') + (r.p ? ' (p)' : '') : t('Total light', 'Luz total')} ${r.y}\n${fmt(r.v, lang)}` }))] });
                  }} />
                </div>
              ))}
            </div>
            <div class="mt-2 flex flex-wrap gap-4 text-[12px] text-ink-3">
              <span><span class="inline-block w-4 h-[2px] align-middle mr-1" style={{ background: sColor }} />{t('total light of the dataset (ntl_sum)', 'luz total del conjunto (ntl_sum)')}</span>
              <span><span class="inline-block w-4 h-[2px] align-middle mr-1" style={{ background: INK[1] }} />{t('GDP at market prices, INE (p = preliminary)', 'PIB a precios de mercado, INE (p = preliminar)')}</span>
              <span>{t('log scale; the vertical rule is the change of instrument', 'escala log; la línea vertical es el cambio de instrumento')}</span>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
