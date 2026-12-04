// A municipality profile: one page per unit, the same layout for all 343. The headline is the unit's total
// light and the default dataset's level in 2024, with their ranks, and growth within each era (never across
// the seam). The trajectory switches among the eight datasets (?ds=).
import { useEffect, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { loadBands, type Measure } from '../lib/data';
import { PlotBox, trajectory, type Series } from './charts';
import type { ProfileData } from '../lib/profile';
import { DEFAULT_DS, DATASETS, eraBreak, eraOf, isPartial, isRH, originalOf, seamOf, seriesOf, twinOf, type DS, type DatasetId, type SeriesKey } from '../lib/eras';
import { ACCENT, INK, SERIES, ORIGINAL } from '../lib/palette';
import { DatasetSwitch, useDS } from './analysis';
import { fmt, int, pct, signedPct, type Lang } from '../lib/format';
import { link, linkQ } from '../lib/links';
import { t } from '../i18n/ui';

export type ProfileDS = Record<DatasetId, { measure: string; cite: string; version: string }>;
type Props = { lang: Lang; pjson: string; measures: Measure[]; unitsText: Record<SeriesKey, Record<string, string>>; datasets: ProfileDS };
const Y = Array.from({ length: 33 }, (_, i) => 1992 + i);
const tip = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)' } as const;

export default function ProfileView({ lang, pjson, measures, unitsText, datasets }: Props) {
  const [p] = useState<ProfileData>(() => JSON.parse(pjson));
  const s = t(lang), es = lang === 'es';
  const [ds, setDs] = useDS(DEFAULT_DS);
  const sk = seriesOf(ds);
  const own = datasets[ds].measure;
  const [v, setV] = useState(own);
  useEffect(() => { if (!measures.some((m) => m.id === v && (m.panels.includes(ds) || m.panels.includes(sk)))) setV(datasets[ds].measure); }, [ds]);
  const [bandsAll, setBands] = useState<Partial<Record<DS, Record<string, any[]>>>>({});
  const [showOrig, setShowOrig] = useState(false);
  const [table, setTable] = useState(false);
  const u = p.unit;
  const avail = measures.filter((m) => m.panels.includes(ds) || m.panels.includes(sk));
  const m = avail.find((x) => x.id === v) ?? avail.find((x) => x.id === own)!;
  const pk: DS = m.panels.includes(ds) ? ds : sk;
  useEffect(() => { if (!bandsAll[pk]) loadBands(pk).then((b) => setBands((o) => ({ ...o, [pk]: b }))).catch(() => {}); }, [pk]);
  const unitOf = (mm: Measure, k: DS) => (mm.unit === 'share' || mm.unit === 'persons' ? '' : unitsText[seriesOf(k)][mm.unit === 'bright' ? 'bright_short' : mm.unit]);
  const fv = (mm: Measure, k: DS, x: number | null | undefined) => (mm.unit === 'share' ? (x === null || x === undefined ? '—' : `${fmt(x * 100, lang)}%`) : fmt(x, lang, unitOf(mm, k)));
  const at = (k: DS, varName: string, y: number) => p.per[k]?.series[varName]?.[y - 1992] ?? null;
  /** Growth from a to b (both inside one era); null when the start is dark. */
  const growth = (k: DS, varName: string, a: number, b: number) => { const x0 = at(k, varName, a), x1 = at(k, varName, b); return x0 !== null && x1 !== null && x0 > 0 ? x1 / x0 - 1 : null; };
  const M = (id: string) => measures.find((x) => x.id === id)!;
  const type = u.t === 'municipality' ? (es ? 'Municipio' : 'Municipality') : u.t === 'tioc' ? 'TIOC' : (es ? 'Autonomía indígena' : 'Indigenous autonomy');
  const VS = p.per['viirs-like'], VD = p.per[DEFAULT_DS];
  const dDef: DatasetId = 'dmsp-like-original-mean';
  const kpis = [
    { l: `${M('ntl_sum')[lang].name} · 2024`, v: fv(M('ntl_sum'), 'viirs-like', at('viirs-like', 'ntl_sum', 2024)),
      sub: `VIIRS-like · ${s.rank} ${VS.rank[32] ?? '—'} ${s.of} 343 · ${VS.deptRank[32] ?? '—'} ${s.of} ${VS.deptN} ${s.inDept}` },
    { l: `${M('ntl_mean')[lang].name} · 2024`, v: fv(M('ntl_mean'), DEFAULT_DS, at(DEFAULT_DS, 'ntl_mean', 2024)),
      sub: `${DEFAULT_DS} · ${s.rank} ${VD.rank[32] ?? '—'} ${s.of} 343` },
    { l: `${es ? 'Crecimiento' : 'Growth'} 2013→2024 · VIIRS`, v: signedPct(growth(DEFAULT_DS, 'ntl_mean', 2013, 2024), lang),
      sub: es ? 'Era 2 de VIIRS-like (luz media sobre la tierra)' : 'VIIRS-like era 2 (mean light over land)' },
    { l: `${es ? 'Crecimiento' : 'Growth'} 1993→2011 · ${es ? 'reconstr.' : 'reconstr.'}`, v: signedPct(growth(DEFAULT_DS, 'ntl_mean', 1993, 2011), lang),
      sub: es ? 'Era 1 de VIIRS-like, reconstruida desde DMSP' : 'VIIRS-like era 1, reconstructed from DMSP' },
    { l: `DMSP-like · ${es ? 'crecimiento' : 'growth'} 2014→2024`, v: signedPct(growth(dDef, 'ntl_mean', 2014, 2024), lang),
      sub: `${fmt(at(dDef, 'ntl_mean', 2024), lang)} DN ${es ? 'en' : 'in'} 2024 · ${dDef}` },
  ];

  // trajectory: the unit, its department and Bolivia (aggregates are comparable for means, shares and per-person measures)
  const comparable = m.unit !== 'sum' && m.unit !== 'persons';
  const P = p.per[pk];
  const rhOwn = isRH(ds) && m.id === own;
  const series: Series[] = [{ id: 'u', label: u.n, color: ACCENT, values: P.series[m.id], width: 2.4, dots: true,
    ...(rhOwn && P.lo?.[m.id] ? { lo: P.lo[m.id], hi: P.hi![m.id] } : {}) }];
  const od = originalOf(ds), O = p.per[od];
  if (rhOwn && showOrig && O) series.push({ id: 'o', label: `${u.n} · ${od}`, color: ORIGINAL, values: O.series[datasets[od].measure], width: 1.5, dash: '4,3' });
  if (comparable && P.dept?.[m.id]) series.push({ id: 'd', label: `${p.deptName} (${es ? 'depto.' : 'dept.'})`, color: INK[2], values: P.dept[m.id], width: 1.5, dash: '1.5,2.5' });
  if (comparable && P.nat?.[m.id]) series.push({ id: 'n', label: 'Bolivia', color: INK[1], values: P.nat[m.id], width: 1.5 });
  const band = comparable ? bandsAll[pk]?.[m.id] ?? null : null;
  const csv = () => {
    const head = 'panel,variable,ine_mun_id,geo_id,name,year,value,lo,hi';
    const keys = [...DATASETS, 'viirs-like', 'dmsp-like'] as DS[];
    const rows = keys.flatMap((k) => Object.keys(p.per[k].series).flatMap((vn) => Y.map((y, j) =>
      [k, vn, u.i, u.g, `"${u.n.replace(/"/g, '""')}"`, y, p.per[k].series[vn][j] ?? '', p.per[k].lo?.[vn]?.[j] ?? '', p.per[k].hi?.[vn]?.[j] ?? ''].join(','))));
    return [head, ...rows].join('\n');
  };
  const downloadCsv = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv()], { type: 'text/csv' }));
    a.download = `ntl4bolivia_${u.i}.csv`; a.click();
  };
  const atlasRows = Object.entries(p.atlas || {}).filter(([k]) => p.atlasMeta[k]);
  const atlasYears = Array.from(new Set(atlasRows.flatMap(([, x]) => Object.keys(x as any)))).sort();
  const [b0] = eraBreak(ds);
  const tw = twinOf(ds);
  const anomalies = p.anomalies?.[ds] ?? [];
  const eraLabels = (isRH(pk) ? s.eraRH : s.era)[sk] as unknown as [string, string];

  return (
    <div class="pt-6">
      <nav class="text-[13px] text-ink-3" aria-label="Breadcrumb">
        <a class="hover:text-ink" href={link('explore', lang)}>{s.nav.municipalities}</a> › <span>{p.deptName}</span> › <span class="text-ink-2">{u.n}</span>
      </nav>
      <div class="mt-3 grid gap-6 md:grid-cols-[minmax(0,1fr)_auto] items-start">
        <div>
          <h1 class="text-[34px] sm:text-[42px] font-semibold tracking-tight leading-tight">{u.n}</h1>
          <div class="mt-3 flex flex-wrap gap-1.5">
            <span class="chip">{type}</span><span class="chip">{es ? 'Departamento' : 'Department'}: {p.deptName}</span>
            <span class="chip num">INE {u.i}</span><span class="chip num">{u.g}</span>
            <span class="chip num">{int(u.area, lang)} km²</span><span class="chip num">{es ? 'Población al 1 jul 2024' : 'Population at 1 Jul 2024'}: {int(u.popc24, lang)}</span>
          </div>
          {p.sharedName && <p class="mt-3 text-[13px] text-sand">{es ? `Hay más de una unidad llamada “${u.n}”: esta es la de ${p.deptName} (INE ${u.i}).` : `More than one unit is called “${u.n}”: this is the one in ${p.deptName} (INE ${u.i}).`}</p>}
        </div>
        <svg width={p.locator.w * 0.72} height={p.locator.h * 0.72} viewBox={`0 0 ${p.locator.w} ${p.locator.h}`} class="hidden sm:block" role="img" aria-label={es ? `Ubicación de ${u.n}` : `Location of ${u.n}`}>
          <path d={p.locator.nation} fill="#0b1e22" stroke="rgba(242,247,246,.5)" stroke-width="1" />
          <path d={p.locator.dept} fill="rgba(220,74,99,.12)" stroke="rgba(242,247,246,.55)" stroke-width="1" />
          <path d={p.locator.unit} fill={ACCENT} stroke={ACCENT} stroke-width="0.8" />
          <circle cx={p.locator.cx} cy={p.locator.cy} r="7" fill="none" stroke={ACCENT} stroke-width="1.5" />
        </svg>
      </div>

      <section class="mt-6 grid gap-3 grid-cols-2 lg:grid-cols-5">
        {kpis.map((k, i) => (
          <div class={`card p-4 ${i === 0 ? 'col-span-2 lg:col-span-1' : ''}`}>
            <div class="text-[12px] text-ink-3 leading-snug min-h-[32px]">{k.l}</div>
            <div class="text-[26px] font-semibold num mt-1 leading-tight">{k.v}</div>
            <div class="text-[11.5px] text-ink-3 mt-1">{k.sub}</div>
          </div>
        ))}
      </section>
      <p class="mt-2 text-[12px] text-ink-3 max-w-[100ch]">{s.crossEra} {s.acrossSeam} <a class="underline hover:text-ink" href={link('evaluation', lang)}>{es ? 'La evaluación' : 'The evaluation'}</a></p>

      <section class="mt-6 card p-5">
        <div class="flex flex-wrap items-center gap-2.5">
          <h2 class="text-[17px] font-semibold mr-2">{es ? 'Trayectoria 1992–2024' : 'Trajectory 1992–2024'}</h2>
          <DatasetSwitch ds={ds} set={setDs} lang={lang} />
          <a href={link('data', lang, ds)} class="chip !text-[12px] font-mono hover:!text-ink">{ds}</a>
        </div>
        <div class="mt-3 flex flex-wrap items-center gap-2.5">
          <select class="ctl" value={m.id} onChange={(e) => setV((e.target as HTMLSelectElement).value)} aria-label={s.measure}>
            <optgroup label={es ? 'Medida del conjunto' : 'The dataset’s measure'}>{avail.filter((x) => x.panels.includes(ds)).map((x) => <option value={x.id}>{x[lang].name}</option>)}</optgroup>
            <optgroup label={s.aux}>{avail.filter((x) => !x.panels.includes(ds)).map((x) => <option value={x.id}>{x[lang].name}</option>)}</optgroup>
          </select>
          {rhOwn && <label class="flex items-center gap-1.5 text-[13px] text-ink-2 cursor-pointer"><input type="checkbox" checked={showOrig} onChange={() => setShowOrig(!showOrig)} class="accent-[#dc4a63]" />{es ? 'Ver el original' : 'Show the original'}</label>}
          <div class="seg ml-auto"><button aria-pressed={!table} onClick={() => setTable(false)}>{s.chart}</button><button aria-pressed={table} onClick={() => setTable(true)}>{s.table}</button></div>
        </div>
        <p class="mt-2 text-[13px] text-ink-2 max-w-[90ch]">{m[lang].desc} <span class="text-ink-3">{m[lang].caveat}</span></p>
        <p class={`mt-1 text-[12.5px] max-w-[90ch] ${isRH(ds) ? 'text-ink-3' : 'text-sand'}`}>{isRH(ds) ? s.rh.rhNote : s.rh.origNote}{' '}
          <a class="underline hover:text-ink" href={link(isRH(ds) ? 'methods' : 'evaluation', lang)}>{isRH(ds) ? s.readMethods : (es ? 'Qué conjunto para qué' : 'Which dataset for what')}</a></p>
        {rhOwn && P.link && <LinkLine lang={lang} ds={ds} l={P.link} />}
        {!table ? (
          <>
            <PlotBox label={m[lang].name} height={320} deps={[ds, m.id, lang, !!band, showOrig]}
              build={(w) => trajectory({ ds: pk, lang, years: Y, series, bands: band, bandColor: SERIES[sk], log: m.scale === 'log', width: w, height: 320,
                unit: m.unit === 'share' ? undefined : unitOf(m, pk), eraLabels, stepLabel: s.step2017 })} />
            <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
              {series.map((x) => <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-[2px]" style={x.dash && x.id !== 'd' ? { borderTop: `2px dashed ${x.color}` } : { background: x.color }} />{x.label}</span>)}
              {series[0].lo && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: ACCENT, opacity: 0.3 }} />{s.rh.band}</span>}
              {band && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: SERIES[sk], opacity: 0.35 }} />{s.p1090} / {s.p2575}</span>}
              {sk === 'viirs-like' && <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ACCENT }} />{s.badge.partial}</span>}
            </div>
          </>
        ) : (
          <div class="mt-3 max-h-[360px] overflow-auto text-[13px]" tabIndex={0}>
            <table class="w-full num"><thead class="sticky top-0 bg-surface-1 text-ink-3"><tr><th class="text-left py-1">{s.year}</th>{series.map((x) => <th class="text-right py-1">{x.label}</th>)}
              {series[0].lo && <th class="text-right py-1">{s.rh.interval}</th>}</tr></thead>
              <tbody>{Y.map((y, j) => <tr class={`border-t border-white/5 ${isPartial(ds, y) ? 'text-sand' : ''}`}><td class="py-1">{y}{y === b0 + 1 ? ` · ${es ? 'era 2' : 'era 2'}` : ''}</td>{series.map((x) => <td class="text-right">{fv(m, pk, x.values[j])}</td>)}
                {series[0].lo && <td class="text-right">{series[0].lo[j] !== series[0].values[j] || series[0].hi![j] !== series[0].values[j] ? `${fmt(series[0].lo[j], lang)} – ${fmt(series[0].hi![j], lang)}` : ''}</td>}</tr>)}</tbody></table>
          </div>
        )}
      </section>

      <section class="mt-4 grid gap-4 lg:grid-cols-2">
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Puesto entre 343 unidades' : 'Rank among 343 units'} <span class="text-ink-3 font-normal text-[13px]">· <span class="font-mono">{ds}</span></span></h2>
          <PlotBox label="Rank" height={220} deps={[ds, lang]} build={(w) => {
            const rows = Y.map((y, j) => ({ y, r: p.per[ds].rank[j], era: eraOf(ds, y) })).filter((d) => d.r);
            return Plot.plot({ width: w, height: 220, marginLeft: 40, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { domain: [1991.5, 2024.5], ticks: [1992, 2002, 2012, 2024], tickFormat: 'd', label: null, tickSize: 0 },
              y: { type: 'log', domain: [343, 1], ticks: [1, 3, 10, 30, 100, 343], tickFormat: 'd', label: null, grid: true, tickSize: 0 },
              marks: [Plot.ruleX([b0 + 0.5], { stroke: 'rgba(242,247,246,.3)', ...(isRH(ds) ? { strokeDasharray: '5,3' } : {}) }),
                Plot.lineY(rows, { x: 'y', y: 'r', z: 'era', stroke: ACCENT, strokeWidth: 2 }),
                Plot.dot(rows, { x: 'y', y: 'r', r: 2.6, fill: (d) => (isPartial(ds, d.y) ? '#0b1e22' : ACCENT), stroke: ACCENT }),
                Plot.tip(rows, Plot.pointerX({ x: 'y', y: 'r', ...tip, title: (d) => `${d.y}: ${s.rank} ${d.r} ${s.of} 343` }))] });
          }} />
          <p class="text-[12px] text-ink-3 mt-1">{es
            ? '1 = el más brillante, en la medida del conjunto. Un puesto compara unidades en un mismo año; a través de la costura los puestos de las unidades más tenues se mueven porque saltan más que las brillantes.'
            : '1 = brightest, on the dataset’s measure. A rank compares units within one year; across the seam the dimmest units’ ranks move, because they jump more than the bright ones.'}</p>
        </div>
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Las dos series en la era VIIRS' : 'The two series in the VIIRS era'} <span class="text-ink-3 font-normal text-[13px]">· 2014 = 100</span></h2>
          <PlotBox label="Indexed" height={220} deps={[lang, ds]} build={(w) => {
            const pair = [ds, tw].sort();
            const rows = pair.flatMap((d) => { const k = datasets[d].measure, b = at(d, k, 2014); return Y.filter((y) => y >= 2014).map((y) => ({ d, y, v: b ? (100 * (at(d, k, y) ?? NaN)) / b : null })); })
              .filter((r) => r.v !== null && Number.isFinite(r.v));
            if (!rows.length) return null;
            return Plot.plot({ width: w, height: 220, marginLeft: 40, marginRight: 80, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { tickFormat: 'd', label: null, ticks: [2014, 2017, 2020, 2024], tickSize: 0 }, y: { grid: true, label: null, tickSize: 0 },
              marks: [Plot.ruleY([100], { stroke: 'rgba(242,247,246,.3)' }),
                ...pair.map((d) => Plot.lineY(rows.filter((r) => r.d === d), { x: 'y', y: 'v', stroke: SERIES[seriesOf(d)], strokeWidth: 2, ...(seriesOf(d) === 'dmsp-like' ? { strokeDasharray: '5,3' } : {}) })),
                Plot.text(rows.filter((r) => r.y === 2024), { x: 'y', y: 'v', text: (r: any) => s.ds[seriesOf(r.d)], dx: 6, textAnchor: 'start', fill: INK[1] }),
                Plot.tip(rows, Plot.pointer({ x: 'y', y: 'v', ...tip, title: (r) => `${r.d} ${r.y}: ${fmt(r.v, lang)}` }))] });
          }} />
          <p class="text-[12px] text-ink-3 mt-1">{es
            ? `${ds} y ${tw}, índice 2014 = 100: desde 2014 ambas series se basan en VIIRS. Compare su crecimiento, nunca sus niveles: miden en unidades distintas.`
            : `${ds} and ${tw}, indexed to 2014 = 100: from 2014 both series are VIIRS-based. Compare their growth, never their levels: they measure in different units.`}</p>
        </div>
      </section>

      <section class="mt-4 grid gap-4 lg:grid-cols-2">
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Censos: población y electricidad' : 'Census: population and electricity'}</h2>
          <table class="mt-3 w-full text-[13.5px] num">
            <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{es ? 'Censo' : 'Census'}</th><th class="text-right font-normal">{es ? 'Población' : 'Population'}</th><th class="text-right font-normal">{es ? 'Hogares con electricidad' : 'Households with electricity'}</th><th class="text-right font-normal">{es ? 'Red pública' : 'Grid'}</th></tr></thead>
            <tbody>{(p.census || []).map((c: any) => <tr class="border-t border-white/5"><td class="py-1.5">{c.y}</td><td class="text-right">{c.pop ? int(c.pop, lang) : '—'}</td><td class="text-right">{pct(c.elec, lang)}</td><td class="text-right">{pct(c.grid, lang)}</td></tr>)}</tbody>
          </table>
          {p.assets?.length > 0 && (
            <table class="mt-4 w-full text-[13.5px] num">
              <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{es ? 'Censo' : 'Census'}</th><th class="text-right font-normal">{es ? 'Índice de activos' : 'Asset index'}</th><th class="text-right font-normal">Internet</th><th class="text-right font-normal">{es ? 'Refrigerador' : 'Fridge'}</th><th class="text-right font-normal">TV</th></tr></thead>
              <tbody>{p.assets.map((a: any) => <tr class="border-t border-white/5"><td class="py-1.5">{a.y}</td><td class="text-right">{fmt(a.index, lang)}</td><td class="text-right">{pct(a.internet, lang)}</td><td class="text-right">{pct(a.fridge, lang)}</td><td class="text-right">{pct(a.tv, lang)}</td></tr>)}</tbody>
            </table>
          )}
          <p class="text-[12px] text-ink-3 mt-3">INE, {es ? 'censos 1992–2024, armonizados a las 343 unidades de 2024' : 'censuses 1992–2024, harmonised to the 343 units of 2024'}.</p>
        </div>
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Atlas ODS de SDSN Bolivia' : 'SDSN Bolivia SDG Atlas'}</h2>
          <table class="mt-3 w-full text-[13.5px]">
            <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{es ? 'Indicador' : 'Indicator'}</th>{atlasYears.map((y) => <th class="text-right font-normal num">{y}</th>)}</tr></thead>
            <tbody>{atlasRows.map(([k, vals]) => <tr class="border-t border-white/5"><td class="py-1.5 pr-3"><span class="text-ink-3 num mr-1.5">{p.atlasMeta[k].sdg ? `${es ? 'ODS' : 'SDG'} ${p.atlasMeta[k].sdg}` : (es ? 'Índice' : 'Index')}</span>{p.atlasMeta[k].title}</td>{atlasYears.map((y) => <td class="text-right num">{fmt((vals as any)[y] ?? null, lang)}</td>)}</tr>)}</tbody>
          </table>
          <p class="text-[12px] text-ink-3 mt-3">{es ? 'Referencias externas para validar, no medidas de luz.' : 'External benchmarks for validation, not light measures.'}</p>
        </div>
      </section>

      <section class="mt-4 card p-5">
        <h2 class="text-[16px] font-semibold">{es ? 'Señales de anomalía' : 'Anomaly flags'} <span class="text-ink-3 font-normal text-[13px]">· <span class="font-mono">{ds}</span> · {anomalies.length}</span></h2>
        <p class="text-[13px] text-ink-2 mt-1">{es ? 'Pistas estadísticas, no eventos confirmados: saltos, cambios de tendencia y atípicos espaciales detectados en la serie del conjunto.' : 'Statistical leads, not confirmed events: level shifts, trend changes and spatial outliers detected in the dataset’s series.'}{' '}
          <a class="text-sand hover:underline" href={linkQ('anomalies', lang, ds === DEFAULT_DS ? '' : `ds=${ds}`)}>{es ? 'Todas las anomalías' : 'All anomalies'} →</a></p>
        {anomalies.length === 0 ? <p class="mt-3 text-[13px] text-ink-3">{es ? 'Sin señales en este conjunto.' : 'No flags in this dataset.'}</p> : (
          <ul class="mt-3 text-[12.5px] grid gap-1 max-h-[220px] overflow-auto" tabIndex={0} aria-label={es ? 'Señales' : 'Flags'}>{anomalies.slice(0, 40).map((x) => (
            <li class="flex flex-wrap items-center gap-x-2 gap-y-0.5 border-t border-white/5 pt-1"><span class="num text-ink w-10">{x.y}</span><span class="text-ink-2">{x.t}</span><span class="text-ink-3 num">{x.w}</span>{x.tag && <span class="chip !py-0.5">{x.tag}</span>}{x.c > 0 && <span class="chip !py-0.5">{es ? `corroborada ×${x.c}` : `corroborated ×${x.c}`}</span>}</li>
          ))}</ul>
        )}
      </section>

      <section class="mt-4 card p-5 grid gap-4 md:grid-cols-[minmax(0,1fr)_auto] items-start">
        <div>
          <h2 class="text-[16px] font-semibold">{es ? 'Datos y cita' : 'Data and citation'}</h2>
          <p class="mt-2 text-[13px] text-ink-2 font-mono leading-relaxed">{datasets[ds].cite} License CC BY 4.0.</p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="btn btn-primary !py-1.5 text-[13px]" onClick={downloadCsv}>{es ? 'CSV de este municipio (8 conjuntos)' : 'This unit as CSV (8 datasets)'}</button>
          <a class="btn !py-1.5 text-[13px]" href={link('data', lang, ds)}>{es ? 'Conjunto completo' : 'Full dataset'}</a>
          <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, `unit=${u.i}${ds === DEFAULT_DS ? '' : `&ds=${ds}`}`)}>{es ? 'Ver en el mapa' : 'See on the map'}</a>
        </div>
      </section>
    </div>
  );
}

/** The unit's link across the seam: its factor, the 95 % range, and whether its own data identify it. */
function LinkLine({ lang, ds, l }: { lang: Lang; ds: DatasetId; l: { ln: number; sd: number; id: number } }) {
  const s = t(lang), es = lang === 'es';
  if (l.ln === null || l.ln === undefined) return null;
  const [a, b] = seamOf(ds);
  return (
    <p class="mt-1 text-[12.5px] text-ink-2">
      {es ? 'Enlace' : 'Link'} {a}→{b}: <span class="num text-ink">×{fmt(Math.exp(l.ln), lang)}</span>{' '}
      <span class="num">({s.rh.interval} ×{fmt(Math.exp(l.ln - 1.96 * l.sd), lang)} – ×{fmt(Math.exp(l.ln + 1.96 * l.sd), lang)})</span> · <span class="text-ink-3">{l.id ? s.rh.own : s.rh.prior}</span>
    </p>
  );
}
