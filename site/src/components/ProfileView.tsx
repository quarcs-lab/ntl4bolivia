// A municipality profile: one page per unit, the same layout for all 343. The headline is the unit's total
// light and the default dataset's mean light in 2024, with their ranks, and growth within each era (never across
// the seam). The trajectory takes any dataset and statistic (?ds=&stat=): the evaluated statistics and total
// light are in the page; any other statistic is fetched (unit/<ine>.json, the dataset's agg.json and stat file).
import { useEffect, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { bounds, loadAgg, loadStatFile, loadUnit, type Agg, type StatFile, type UnitFile, type Values } from '../lib/data';
import { PlotBox, trajectory, type Series } from './charts';
import type { ProfileData, UnitLink } from '../lib/profile';
import { DATASETS, DEFAULT_DS, HEADLINE, eraBreak, eraOf, isPartial, isRH, originalOf, seamOf, seriesOf, twinOf, type DatasetId, type SeriesKey, type StatId } from '../lib/eras';
import { ACCENT, INK, SERIES, ORIGINAL } from '../lib/palette';
import { Selector, StatNote, Loading, useMeta, useSel, DEFAULT_SEL } from './analysis';
import { changeKind, fmtDiff, fmtStat, hasInterval, hasStat, isEvaluated } from '../lib/statistics';
import { ranks } from '../lib/stats';
import { fmt, int, pct, signedPct, type Lang } from '../lib/format';
import { link, linkQ } from '../lib/links';
import { t } from '../i18n/ui';

export type ProfileDS = Record<DatasetId, { cite: string; version: string }>;
/** The names of the embedded statistics, for the headline tiles (drawn before meta.json arrives). */
export type ProfileNames = Record<StatId, { en: string; es: string }>;
type Props = { lang: Lang; pjson: string; names: ProfileNames; unitsText: Record<SeriesKey, Record<string, string>>; datasets: ProfileDS };
const Y = Array.from({ length: 33 }, (_, i) => 1992 + i);
const tip = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)' } as const;
/** Units whose department and Bolivia values sit on the unit's own scale (not totals, counts or people). */
const onUnitScale = (unit: string | undefined) => unit !== 'sum' && unit !== 'count' && unit !== 'persons';

export default function ProfileView({ lang, pjson, names, unitsText, datasets }: Props) {
  const [p] = useState<ProfileData>(() => JSON.parse(pjson));
  const s = t(lang), es = lang === 'es';
  const meta = useMeta();
  const [sel, setSel] = useSel(meta, DEFAULT_SEL);
  const { ds, stat } = sel;
  const sk = seriesOf(ds);
  const [uf, setUf] = useState<UnitFile | null>(null);
  const [aggs, setAggs] = useState<Partial<Record<DatasetId, Agg>>>({});
  const [files, setFiles] = useState<Record<string, StatFile>>({});
  const [showOrig, setShowOrig] = useState(false);
  const [table, setTable] = useState(false);
  const u = p.unit;
  const tw = twinOf(ds), od = originalOf(ds);
  const embedded = (k: DatasetId, x: StatId) => !!p.per[k]?.series[x];
  const needUnit = !embedded(ds, stat) || !embedded(tw, stat) || (showOrig && !embedded(od, stat));
  useEffect(() => { if (needUnit && !uf) loadUnit(u.i).then(setUf).catch(() => {}); }, [needUnit]);
  useEffect(() => { if (!embedded(ds, stat) && !aggs[ds]) loadAgg(ds).then((a) => setAggs((o) => ({ ...o, [ds]: a }))).catch(() => {}); }, [ds, stat]);
  // the statistic's file: the yearly bands, and the ranks of a statistic not in the page
  useEffect(() => {
    const k = `${ds}|${stat}`;
    if (meta && hasStat(meta, ds, stat) && !files[k]) loadStatFile(ds, stat).then((f) => setFiles((o) => ({ ...o, [k]: f }))).catch(() => {});
  }, [meta, ds, stat]);

  /** The unit's values of a statistic in a dataset (the page's, else the fetched unit file's). */
  const vals = (k: DatasetId, x: StatId): Values | null => p.per[k]?.series[x] ?? uf?.values[k]?.[x] ?? null;
  const at = (k: DatasetId, x: StatId, y: number) => vals(k, x)?.[y - 1992] ?? null;
  /** Growth from a to b (both inside one era); null when the start is dark. */
  const growth = (k: DatasetId, x: StatId, a: number, b: number) => { const x0 = at(k, x, a), x1 = at(k, x, b); return x0 !== null && x1 !== null && x0 > 0 ? x1 / x0 - 1 : null; };
  const kfmt = (k: DatasetId, x: number | null, unit: 'bright_short' | 'sum_short') => fmt(x, lang, unitsText[seriesOf(k)][unit]);
  const type = u.t === 'municipality' ? (es ? 'Municipio' : 'Municipality') : u.t === 'tioc' ? 'TIOC' : (es ? 'Autonomía indígena' : 'Indigenous autonomy');
  const VO: DatasetId = 'viirs-like-original', DO: DatasetId = 'dmsp-like-original';
  const PV = p.per[VO], PD = p.per[DEFAULT_DS];
  const kpis = [
    { l: `${names.ntl_sum[lang]} · 2024`, v: kfmt(VO, at(VO, 'ntl_sum', 2024), 'sum_short'),
      sub: `${VO} · ${s.rank} ${PV.rank.ntl_sum[32] ?? '—'} ${s.of} 343 · ${PV.deptRank.ntl_sum[32] ?? '—'} ${s.of} ${PV.deptN} ${s.inDept}` },
    { l: `${names.ntl_mean[lang]} · 2024`, v: kfmt(DEFAULT_DS, at(DEFAULT_DS, 'ntl_mean', 2024), 'bright_short'),
      sub: `${DEFAULT_DS} · ${s.rank} ${PD.rank.ntl_mean[32] ?? '—'} ${s.of} 343` },
    { l: `${es ? 'Crecimiento' : 'Growth'} 2013→2024 · VIIRS`, v: signedPct(growth(DEFAULT_DS, 'ntl_mean', 2013, 2024), lang),
      sub: es ? 'Era 2 de VIIRS-like (luz media sobre la tierra)' : 'VIIRS-like era 2 (mean light over land)' },
    { l: `${es ? 'Crecimiento' : 'Growth'} 1993→2011 · ${es ? 'reconstr.' : 'reconstr.'}`, v: signedPct(growth(DEFAULT_DS, 'ntl_mean', 1993, 2011), lang),
      sub: es ? 'Era 1 de VIIRS-like, reconstruida desde DMSP' : 'VIIRS-like era 1, reconstructed from DMSP' },
    { l: `DMSP-like · ${es ? 'crecimiento' : 'growth'} 2014→2024`, v: signedPct(growth(DO, 'ntl_mean', 2014, 2024), lang),
      sub: `${fmt(at(DO, 'ntl_mean', 2024), lang)} DN ${es ? 'en' : 'in'} 2024 · ${DO}` },
  ];
  const atlasRows = Object.entries(p.atlas || {}).filter(([k]) => p.atlasMeta[k]);
  const atlasYears = Array.from(new Set(atlasRows.flatMap(([, x]) => Object.keys(x as any)))).sort();
  const [b0] = eraBreak(ds);

  // ---- the selected statistic (once meta.json is in)
  const st = meta?.stats[stat];
  const fv = (x: number | null | undefined) => (meta ? fmtStat(meta, ds, stat, x, lang) : fmt(x, lang));
  const P = p.per[ds];
  const fam = st?.family ?? 'mean';
  const L: UnitLink | null = (P.link?.[fam] as UnitLink | undefined) ?? null;
  const v = vals(ds, stat);
  const ivl = !!meta && hasInterval(meta, ds, stat);
  /** the 95 % bounds of a scaled statistic in a reharmonized dataset: the page's, else from the unit's link */
  const band95 = (): [Values, Values] | null => {
    if (!ivl || !v) return null;
    if (P.lo?.[stat] && P.hi?.[stat]) return [P.lo[stat], P.hi[stat]];
    if (!L) return null;
    const [[lo], [hi]] = bounds(ds, [v], { ln: [L.ln], sd: [L.sd], csd: [L.csd], id: [L.id], dark: [] });
    return [lo, hi];
  };
  const b95 = band95();
  const series: Series[] = [];
  if (v) series.push({ id: 'u', label: u.n, color: ACCENT, values: v, width: 2.4, dots: true, ...(b95 ? { lo: b95[0], hi: b95[1] } : {}) });
  const ov = vals(od, stat);
  if (ivl && showOrig && ov) series.push({ id: 'o', label: `${u.n} · ${od}`, color: ORIGINAL, values: ov, width: 1.5, dash: '4,3' });
  const A = aggs[ds];
  const dline = P.dept[stat] ?? A?.dept[String(u.d)]?.[stat], nline = P.nat[stat] ?? A?.nat[stat];
  if (onUnitScale(st?.unit) && dline) series.push({ id: 'd', label: `${p.deptName} (${es ? 'depto.' : 'dept.'})`, color: INK[2], values: dline, width: 1.5, dash: '1.5,2.5' });
  if (onUnitScale(st?.unit) && nline) series.push({ id: 'n', label: 'Bolivia', color: INK[1], values: nline, width: 1.5 });
  const F = files[`${ds}|${stat}`];
  const band = onUnitScale(st?.unit) ? F?.bands ?? null : null;
  const idx = meta ? meta.units.findIndex((x) => x.i === u.i) : -1;
  const rankRow: (number | null)[] | null = P.rank[stat] ?? (F && idx >= 0 ? Y.map((_, j) => ranks(F.data.map((r) => r[j])).rank[idx]) : null);
  const anStat = isEvaluated(stat) ? stat : HEADLINE[fam];
  const anomalies = p.anomalies?.[ds]?.[anStat] ?? [];
  const ratio = !meta || changeKind(meta, stat) === 'ratio';

  const csv = async () => {
    const U = uf ?? (await loadUnit(u.i));
    const head = 'dataset,statistic,ine_mun_id,geo_id,name,year,value,lo,hi';
    const rows = DATASETS.flatMap((k) => Object.keys(U.values[k] ?? {}).flatMap((x) => {
      const val = U.values[k][x];
      const lk = meta && isRH(k) && hasInterval(meta, k, x) ? (p.per[k].link?.[meta.stats[x].family] as UnitLink | undefined) : undefined;
      const bb = lk ? bounds(k, [val], { ln: [lk.ln], sd: [lk.sd], csd: [lk.csd], id: [lk.id], dark: [] }) : null;
      return Y.map((y, j) => [k, x, u.i, u.g, `"${u.n.replace(/"/g, '""')}"`, y, val[j] ?? '', bb?.[0][0][j] ?? '', bb?.[1][0][j] ?? ''].join(','));
    }));
    return [head, ...rows].join('\n');
  };
  const downloadCsv = async () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([await csv()], { type: 'text/csv' }));
    a.download = `ntl4bolivia_${u.i}.csv`; a.click();
  };
  const eraLabels = (isRH(ds) ? s.eraRH : s.era)[sk] as unknown as [string, string];
  const q = [ds !== DEFAULT_DS ? `ds=${ds}` : '', stat !== DEFAULT_SEL.stat ? `stat=${stat}` : ''].filter(Boolean).join('&');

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
          <a class="mt-3 inline-block text-[13.5px] text-sand hover:underline" href={linkQ('monthly', lang, `u=${u.i}`)}>{es ? 'Su serie mes a mes (1992–2024)' : 'Its series month by month (1992–2024)'} →</a>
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
        <div class="flex flex-wrap items-start gap-2.5">
          <h2 class="text-[17px] font-semibold mr-2 mt-1">{es ? 'Trayectoria 1992–2024' : 'Trajectory 1992–2024'}</h2>
          {meta && <Selector meta={meta} sel={sel} set={setSel} lang={lang} all />}
          <a href={link('data', lang, ds)} class="chip !text-[12px] font-mono hover:!text-ink mt-1.5">{ds}</a>
          <div class="seg ml-auto mt-0.5"><button aria-pressed={!table} onClick={() => setTable(false)}>{s.chart}</button><button aria-pressed={table} onClick={() => setTable(true)}>{s.table}</button></div>
        </div>
        {!meta || !st ? <div class="mt-4"><Loading lang={lang} /></div> : (
          <>
            <div class="mt-2"><StatNote meta={meta} ds={ds} stat={stat} lang={lang} /></div>
            <p class={`mt-1 text-[12.5px] max-w-[90ch] ${isRH(ds) ? 'text-ink-3' : 'text-sand'}`}>{isRH(ds) ? s.rh.rhNote : s.rh.origNote}{' '}
              <a class="underline hover:text-ink" href={link(isRH(ds) ? 'methods' : 'evaluation', lang)}>{isRH(ds) ? s.readMethods : (es ? 'Qué conjunto para qué' : 'Which dataset for what')}</a></p>
            {ivl && L && (
              <div class="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1">
                <LinkLine lang={lang} ds={ds} l={L} family={fam} />
                <label class="flex items-center gap-1.5 text-[13px] text-ink-2 cursor-pointer"><input type="checkbox" checked={showOrig} onChange={() => setShowOrig(!showOrig)} class="accent-[#dc4a63]" />{es ? 'Ver el original' : 'Show the original'}</label>
              </div>
            )}
            {!v ? <div class="mt-4"><Loading lang={lang} /></div> : !table ? (
              <>
                <PlotBox label={st[lang].name} height={320} deps={[ds, stat, lang, !!band, showOrig, series.length]}
                  build={(w) => trajectory({ ds, lang, years: Y, series, bands: band, bandColor: SERIES[sk], log: st.scale === 'log', width: w, height: 320,
                    format: (x) => fv(x), eraLabels, stepLabel: s.step2017 })} />
                <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
                  {series.map((x) => <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-[2px]" style={x.dash && x.id !== 'd' ? { borderTop: `2px dashed ${x.color}` } : { background: x.color }} />{x.label}</span>)}
                  {series[0]?.lo && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: ACCENT, opacity: 0.3 }} />{s.rh.band}</span>}
                  {band && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: SERIES[sk], opacity: 0.35 }} />{s.p1090} / {s.p2575}</span>}
                  {sk === 'viirs-like' && <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ACCENT }} />{s.badge.partial}</span>}
                </div>
                {!onUnitScale(st.unit) && <p class="mt-1 text-[12px] text-ink-3">{es ? 'Un total, un conteo o personas: los valores del departamento y de Bolivia no están en la escala de una unidad y no se dibujan.' : 'A total, a count or people: the department’s and Bolivia’s values are not on a unit’s scale and are not drawn.'}</p>}
              </>
            ) : (
              <div class="mt-3 max-h-[360px] overflow-auto text-[13px]" tabIndex={0}>
                <table class="w-full num"><thead class="sticky top-0 bg-surface-1 text-ink-3"><tr><th class="text-left py-1">{s.year}</th>{series.map((x) => <th class="text-right py-1">{x.label}</th>)}
                  {series[0]?.lo && <th class="text-right py-1">{s.rh.interval}</th>}</tr></thead>
                  <tbody>{Y.map((y, j) => <tr class={`border-t border-white/5 ${isPartial(ds, y) ? 'text-sand' : ''}`}><td class="py-1">{y}{y === b0 + 1 ? ' · era 2' : ''}</td>{series.map((x) => <td class="text-right">{fv(x.values[j])}</td>)}
                    {series[0]?.lo && <td class="text-right">{series[0].lo[j] !== series[0].values[j] || series[0].hi![j] !== series[0].values[j] ? `${fv(series[0].lo[j])} – ${fv(series[0].hi![j])}` : ''}</td>}</tr>)}</tbody></table>
              </div>
            )}
          </>
        )}
      </section>

      <section class="mt-4 grid gap-4 lg:grid-cols-2">
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Puesto entre 343 unidades' : 'Rank among 343 units'} <span class="text-ink-3 font-normal text-[13px]">· <span class="font-mono">{ds}</span> · <span class="font-mono">{stat}</span></span></h2>
          {!rankRow ? <Loading lang={lang} /> : <PlotBox label="Rank" height={220} deps={[ds, stat, lang, !!rankRow]} build={(w) => {
            const rows = Y.map((y, j) => ({ y, r: rankRow[j], era: eraOf(ds, y) })).filter((d) => d.r);
            return Plot.plot({ width: w, height: 220, marginLeft: 40, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { domain: [1991.5, 2024.5], ticks: [1992, 2002, 2012, 2024], tickFormat: 'd', label: null, tickSize: 0 },
              y: { type: 'log', domain: [343, 1], ticks: [1, 3, 10, 30, 100, 343], tickFormat: 'd', label: null, grid: true, tickSize: 0 },
              marks: [Plot.ruleX([b0 + 0.5], { stroke: 'rgba(242,247,246,.3)', ...(isRH(ds) ? { strokeDasharray: '5,3' } : {}) }),
                Plot.lineY(rows, { x: 'y', y: 'r', z: 'era', stroke: ACCENT, strokeWidth: 2 }),
                Plot.dot(rows, { x: 'y', y: 'r', r: 2.6, fill: (d) => (isPartial(ds, d.y) ? '#0b1e22' : ACCENT), stroke: ACCENT }),
                Plot.tip(rows, Plot.pointerX({ x: 'y', y: 'r', ...tip, title: (d) => `${d.y}: ${s.rank} ${d.r} ${s.of} 343` }))] });
          }} />}
          <p class="text-[12px] text-ink-3 mt-1">{es
            ? '1 = el valor más alto del estadístico; los valores iguales comparten el mejor puesto. Un puesto compara unidades en un mismo año; a través de la costura los puestos de las unidades más tenues se mueven porque saltan más que las brillantes.'
            : '1 = the highest value of the statistic; equal values share the better rank. A rank compares units within one year; across the seam the dimmest units’ ranks move, because they jump more than the bright ones.'}</p>
        </div>
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Las dos series en la era VIIRS' : 'The two series in the VIIRS era'} <span class="text-ink-3 font-normal text-[13px]">· {ratio ? '2014 = 100' : (es ? 'cambio desde 2014' : 'change from 2014')}</span></h2>
          {meta && <PlotBox label="Indexed" height={220} deps={[lang, ds, stat, !!uf]} build={(w) => {
            const pair = [ds, tw].filter((d) => hasStat(meta, d, stat)).sort();
            const rows = pair.flatMap((d) => { const b = at(d, stat, 2014); return Y.filter((y) => y >= 2014).map((y) => {
              const x = at(d, stat, y);
              return { d, y, v: b === null || x === null ? null : ratio ? (b ? (100 * x) / b : null) : x - b };
            }); }).filter((r) => r.v !== null && Number.isFinite(r.v));
            if (!rows.length) return null;
            return Plot.plot({ width: w, height: 220, marginLeft: 44, marginRight: 80, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { tickFormat: 'd', label: null, ticks: [2014, 2017, 2020, 2024], tickSize: 0 },
              y: { grid: true, label: null, tickSize: 0, ...(ratio ? {} : { tickFormat: (x: number) => fmtDiff(meta, stat, x, lang) }) },
              marks: [Plot.ruleY([ratio ? 100 : 0], { stroke: 'rgba(242,247,246,.3)' }),
                ...pair.map((d) => Plot.lineY(rows.filter((r) => r.d === d), { x: 'y', y: 'v', stroke: SERIES[seriesOf(d)], strokeWidth: 2, ...(seriesOf(d) === 'dmsp-like' ? { strokeDasharray: '5,3' } : {}) })),
                Plot.text(rows.filter((r) => r.y === 2024), { x: 'y', y: 'v', text: (r: any) => s.ds[seriesOf(r.d)], dx: 6, textAnchor: 'start', fill: INK[1] }),
                Plot.tip(rows, Plot.pointer({ x: 'y', y: 'v', ...tip, title: (r) => `${r.d} ${r.y}: ${ratio ? fmt(r.v, lang) : fmtDiff(meta, stat, r.v, lang)}` }))] });
          }} />}
          <p class="text-[12px] text-ink-3 mt-1">{es
            ? `${ds} y ${tw}, ${ratio ? 'índice 2014 = 100' : 'diferencia con 2014'}: desde 2014 ambas series se basan en VIIRS. Compare su cambio, nunca sus niveles: miden en unidades distintas.${meta && !hasStat(meta, tw, stat) ? ` ${tw} no tiene este estadístico.` : ''}`
            : `${ds} and ${tw}, ${ratio ? 'indexed to 2014 = 100' : 'difference from 2014'}: from 2014 both series are VIIRS-based. Compare their change, never their levels: they measure in different units.${meta && !hasStat(meta, tw, stat) ? ` ${tw} does not have this statistic.` : ''}`}</p>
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
            <thead class="text-ink-3"><tr><th class="text-left font-normal py-1">{es ? 'Indicador' : 'Indicator'}</th>{atlasYears.map((y) => <th class="text-right font-normal num pl-4">{y}</th>)}</tr></thead>
            <tbody>{atlasRows.map(([k, vals]) => <tr class="border-t border-white/5"><td class="py-1.5 pr-3"><span class="text-ink-3 num mr-1.5">{p.atlasMeta[k].sdg ? `${es ? 'ODS' : 'SDG'} ${p.atlasMeta[k].sdg}` : (es ? 'Índice' : 'Index')}</span>{p.atlasMeta[k].title}</td>{atlasYears.map((y) => <td class="text-right num pl-4 whitespace-nowrap">{fmt((vals as any)[y] ?? null, lang)}</td>)}</tr>)}</tbody>
          </table>
          <p class="text-[12px] text-ink-3 mt-3">{es ? 'Referencias externas para validar, no medidas de luz.' : 'External benchmarks for validation, not light measures.'}</p>
        </div>
      </section>

      <section class="mt-4 card p-5">
        <h2 class="text-[16px] font-semibold">{es ? 'Señales de anomalía' : 'Anomaly flags'} <span class="text-ink-3 font-normal text-[13px]">· <span class="font-mono">{ds}</span> · <span class="font-mono">{anStat}</span> · {anomalies.length}</span></h2>
        <p class="text-[13px] text-ink-2 mt-1">{es ? 'Pistas estadísticas, no eventos confirmados: saltos, cambios de tendencia y atípicos espaciales detectados en un estadístico evaluado del conjunto (la media o la media ponderada).' : 'Statistical leads, not confirmed events: level shifts, trend changes and spatial outliers detected in an evaluated statistic of the dataset (the mean or the PW mean).'}{' '}
          <a class="text-sand hover:underline" href={linkQ('anomalies', lang, [ds === DEFAULT_DS ? '' : `ds=${ds}`, anStat === DEFAULT_SEL.stat ? '' : `stat=${anStat}`].filter(Boolean).join('&'))}>{es ? 'Todas las anomalías' : 'All anomalies'} →</a></p>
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
          <button class="btn btn-primary !py-1.5 text-[13px]" onClick={downloadCsv}>{es ? 'CSV de este municipio (4 conjuntos, todos los estadísticos)' : 'This unit as CSV (4 datasets, every statistic)'}</button>
          <a class="btn !py-1.5 text-[13px]" href={link('data', lang, ds)}>{es ? 'Conjunto completo' : 'Full dataset'}</a>
          <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, `unit=${u.i}${q ? `&${q}` : ''}`)}>{es ? 'Ver en el mapa' : 'See on the map'}</a>
          <a class="btn !py-1.5 text-[13px]" href={linkQ('monthly', lang, `u=${u.i}`)}>{es ? 'Serie mensual' : 'Monthly series'}</a>
        </div>
      </section>
    </div>
  );
}

/** The unit's link of a family across the seam: its factor, the 95 % range, and whether its own data identify it. */
function LinkLine({ lang, ds, l, family }: { lang: Lang; ds: DatasetId; l: UnitLink; family: 'mean' | 'pw' }) {
  const s = t(lang), es = lang === 'es';
  if (l.ln === null || l.ln === undefined) return null;
  const [a, b] = seamOf(ds);
  return (
    <p class="text-[12.5px] text-ink-2">
      {es ? (family === 'pw' ? 'Enlace de los estadísticos de población' : 'Enlace de los estadísticos de área') : (family === 'pw' ? 'Link of the people statistics' : 'Link of the area statistics')} {a}→{b}: <span class="num text-ink">×{fmt(Math.exp(l.ln), lang)}</span>{' '}
      <span class="num">({s.rh.interval} ×{fmt(Math.exp(l.ln - 1.96 * l.sd), lang)} – ×{fmt(Math.exp(l.ln + 1.96 * l.sd), lang)})</span> · <span class="text-ink-3">{l.id ? s.rh.own : s.rh.prior}</span>
    </p>
  );
}
