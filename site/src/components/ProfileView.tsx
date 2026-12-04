// A municipality profile: one page per unit, the same layout for all 343. It leads with the
// reharmonized panels; the original panels are a tab of the trajectory and an overlay.
import { useEffect, useState } from 'preact/hooks';
import { getJSON } from '../lib/data';
import * as Plot from '@observablehq/plot';
import { PlotBox, trajectory, type Series } from './charts';
import type { ProfileData } from '../lib/profile';
import type { Measure } from '../lib/data';
import { SEAM, eraOf, isPartial, isRH, seriesOf, editionOf, dsOf, editionDS, ALL_DS, type DS, type Edition } from '../lib/eras';
import { ACCENT, INK, SERIES, ORIGINAL } from '../lib/palette';
import { EditionTabs, urlEdition, syncEdition } from './analysis';
import { fmt, int, pct, signedPct, type Lang } from '../lib/format';
import { link, linkQ } from '../lib/links';
import { apa } from '../lib/cite';
import { t } from '../i18n/ui';

type Props = { lang: Lang; p?: ProfileData; pjson?: string; measures: Measure[]; unitsText: Record<DS, Record<string, string>>; preview?: boolean };
const Y = Array.from({ length: 33 }, (_, i) => 1992 + i);

export default function ProfileView({ lang, p: given, pjson, measures, unitsText, preview }: Props) {
  const [p] = useState<ProfileData>(() => given ?? JSON.parse(pjson!));
  const [bandsAll, setBands] = useState<Partial<Record<DS, Record<string, any[]>>>>({});
  useEffect(() => { ALL_DS.forEach((d) => getJSON(`${d}/bands.json`).then((b) => setBands((o) => ({ ...o, [d]: b }))).catch(() => {})); }, []);
  const s = t(lang), es = lang === 'es';
  const [ds, setDs] = useState<DS>('viirs_rh');
  useEffect(() => { if (urlEdition() === 'orig') setDs('viirs'); }, []);
  useEffect(() => syncEdition(editionOf(ds)), [ds]);
  const [showOrig, setShowOrig] = useState(false);
  const ed = editionOf(ds);
  const [v, setV] = useState('ntl_pw_mean');
  const [table, setTable] = useState(false);
  const [copied, setCopied] = useState(false);
  const u = p.unit;
  const V = p.per.viirs_rh, D = p.per.dmsp_rh;
  const m = measures.find((x) => x.id === v && x.datasets.includes(ds)) ?? measures.find((x) => x.id === 'ntl_pw_mean')!;
  const lo = (d: DS, varName: string, y: number) => p.per[d].lo?.[varName]?.[y - 1992] ?? null;
  const hi = (d: DS, varName: string, y: number) => p.per[d].hi?.[varName]?.[y - 1992] ?? null;
  const unitOf = (mm: Measure, d: DS) => (mm.unit === 'share' || mm.unit === 'persons' ? '' : unitsText[d][mm.unit === 'bright' ? 'bright_short' : mm.unit]);
  const fv = (mm: Measure, d: DS, x: number | null) => (mm.unit === 'share' ? (x === null ? '—' : `${fmt(x * 100, lang)}%`) : fmt(x, lang, unitOf(mm, d)));
  const at = (d: DS, varName: string, y: number) => p.per[d].series[varName]?.[y - 1992] ?? null;
  const growth = (d: DS, varName: string, a: number, b: number) => { const x0 = at(d, varName, a), x1 = at(d, varName, b); return x0 && x1 ? x1 / x0 - 1 : null; };
  const pw = measures.find((x) => x.id === 'ntl_pw_mean')!;
  const pc = measures.find((x) => x.id === 'ntl_pc_census')!;
  /** Growth from a to b with its 95 % range (the start year's link bounds; the end year has none after the seam). */
  const growthIvl = (d: DS, varName: string, a: number, b: number) => {
    const x1 = at(d, varName, b), l0 = lo(d, varName, a), h0 = hi(d, varName, a);
    return x1 && l0 && h0 && (l0 !== at(d, varName, a) || h0 !== at(d, varName, a)) ? [x1 / h0 - 1, x1 / l0 - 1] as const : null;
  };
  // the DMSP-like reharmonized series has no value where DMSP saw no light: start at its first lit year
  const dStart = Y.find((y) => (at('dmsp_rh', 'ntl_pw_mean', y) ?? 0) > 0) ?? 2014;
  const dOk = dStart < 2024; // a unit first lit in 2024 has no DMSP-like growth window
  const gV = growthIvl('viirs_rh', 'ntl_pw_mean', 1993, 2024), gD = dOk ? growthIvl('dmsp_rh', 'ntl_pw_mean', dStart, 2024) : null;
  const rangeTxt = (g: readonly [number, number] | null) => (g ? `95 %: ${signedPct(g[0], lang)} … ${signedPct(g[1], lang)}` : '');
  const type = u.t === 'municipality' ? (es ? 'Municipio' : 'Municipality') : u.t === 'tioc' ? 'TIOC' : (es ? 'Autonomía indígena' : 'Indigenous autonomy');

  // trajectory series: the unit, its department and Bolivia (aggregates are comparable for brightness, shares and per-person measures)
  const comparable = m.unit !== 'sum' && m.unit !== 'persons';
  const P = p.per[ds];
  const series: Series[] = [{ id: 'u', label: u.n, color: ACCENT, values: P.series[m.id], width: 2.4, dots: true,
    ...(P.lo?.[m.id] ? { lo: P.lo[m.id], hi: P.hi[m.id] } : {}) }];
  const O = p.per[dsOf(seriesOf(ds), 'orig')];
  if (isRH(ds) && showOrig && O?.series[m.id]) series.push({ id: 'o', label: `${u.n} · ${s.rh.orig}`, color: ORIGINAL, values: O.series[m.id], width: 1.5, dash: '4,3', breakAtSeam: true });
  if (comparable && P.dept?.[m.id]) series.push({ id: 'd', label: `${p.deptName} (${es ? 'depto.' : 'dept.'})`, color: INK[2], values: P.dept[m.id], width: 1.5, dash: '1.5,2.5' });
  if (comparable && P.nat?.[m.id]) series.push({ id: 'n', label: 'Bolivia', color: INK[1], values: P.nat[m.id], width: 1.5 });
  const band = comparable ? bandsAll[ds]?.[m.id] ?? null : null;
  const kpis = [
    { l: `${pw[lang].name} · 2024`, v: fv(pw, 'viirs_rh', at('viirs_rh', 'ntl_pw_mean', 2024)), sub: `${s.rank} ${V.rank[32] ?? '—'} ${s.of} 343 · ${V.deptRank[32] ?? '—'} ${s.of} ${V.deptN} ${s.inDept}` },
    { l: `${es ? 'Crecimiento' : 'Growth'} 1993→2024`, v: signedPct(growth('viirs_rh', 'ntl_pw_mean', 1993, 2024), lang),
      sub: rangeTxt(gV) || (es ? 'Brillo donde vive la gente, en una sola escala' : 'Brightness where people live, on one scale') },
    { l: `${es ? 'Crecimiento' : 'Growth'} 2013→2024`, v: signedPct(growth('viirs_rh', 'ntl_pw_mean', 2013, 2024), lang), sub: es ? 'Era VIIRS, sin el salto de 2017' : 'VIIRS era, 2017 step removed' },
    { l: `${pc[lang].name} · 2024`, v: fmt(at('viirs_rh', 'ntl_pc_census', 2024), lang), sub: unitsText.viirs.pc },
    { l: `DMSP-like · ${es ? 'crecimiento' : 'growth'}${dOk ? ` ${dStart}→2024` : ''}`, v: dOk ? signedPct(growth('dmsp_rh', 'ntl_pw_mean', dStart, 2024), lang) : '—',
      sub: rangeTxt(gD) || `${fmt(at('dmsp_rh', 'ntl_pw_mean', 2024), lang)} DN ${es ? 'en' : 'in'} 2024` },
  ];
  const csv = () => {
    const vars = Array.from(new Set(ALL_DS.flatMap((d) => Object.keys(p.per[d].series))));
    const head = ['dataset', 'ine_mun_id', 'geo_id', 'name', 'year', ...vars, ...vars.flatMap((k) => [`${k}_lo`, `${k}_hi`])].join(',');
    const slug = (d: DS) => `${seriesOf(d) === 'viirs' ? 'viirs-like' : 'dmsp-like'}${isRH(d) ? '-reharmonized' : ''}`;
    const rows = ALL_DS.flatMap((d) => Y.map((y, j) => [slug(d), u.i, u.g, `"${u.n}"`, y, ...vars.map((k) => p.per[d].series[k]?.[j] ?? ''),
      ...vars.flatMap((k) => [p.per[d].lo?.[k]?.[j] ?? '', p.per[d].hi?.[k]?.[j] ?? ''])].join(',')));
    return [head, ...rows].join('\n');
  };
  const downloadCsv = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv()], { type: 'text/csv' }));
    a.download = `ntl4bolivia_${u.i}.csv`; a.click();
  };
  const copy = async (txt: string) => { try { await navigator.clipboard.writeText(txt); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch {} };
  // the indexed chart's base: 2014 in the original panels; in the reharmonized ones the first year (from 1993) both series have a value
  const ixBase = ed === 'orig' ? 2014 : Y.find((y) => y >= 1993 && editionDS('rh').every((d) => (at(d, 'ntl_pw_mean', y) ?? 0) > 0)) ?? 2014;
  const atlasRows = Object.entries(p.atlas || {}).filter(([k]) => p.atlasMeta[k]);
  const atlasYears = Array.from(new Set(atlasRows.flatMap(([, v]) => Object.keys(v as any)))).sort();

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

      <section class="mt-6 card p-5">
        <div class="flex flex-wrap items-center gap-2.5">
          <h2 class="text-[17px] font-semibold mr-2">{es ? 'Trayectoria 1992–2024' : 'Trajectory 1992–2024'}</h2>
          <EditionTabs ed={ed} set={(e: Edition) => setDs(dsOf(seriesOf(ds), e))} lang={lang} />
        </div>
        <div class="mt-3 flex flex-wrap items-center gap-2.5">
          <div class="seg">{editionDS(ed).map((d) => <button aria-pressed={ds === d} onClick={() => setDs(d)}><span class="inline-block w-2 h-2 rounded-full mr-1.5" style={{ background: SERIES[d] }} />{s.ds[d]}</button>)}</div>
          <select class="ctl" value={m.id} onChange={(e) => setV((e.target as HTMLSelectElement).value)} aria-label={s.measure}>
            {measures.filter((x) => x.datasets.includes(ds)).map((x) => <option value={x.id}>{x[lang].name}</option>)}
          </select>
          {isRH(ds) && <label class="flex items-center gap-1.5 text-[13px] text-ink-2 cursor-pointer"><input type="checkbox" checked={showOrig} onChange={() => setShowOrig(!showOrig)} class="accent-[#dc4a63]" />{es ? 'Ver el panel original' : 'Show the original panel'}</label>}
          <div class="seg ml-auto"><button aria-pressed={!table} onClick={() => setTable(false)}>{s.chart}</button><button aria-pressed={table} onClick={() => setTable(true)}>{s.table}</button></div>
        </div>
        <p class="mt-2 text-[13px] text-ink-2 max-w-[90ch]">{m[lang].desc} <span class="text-ink-3">{m[lang].caveat}</span></p>
        <p class={`mt-1 text-[12.5px] max-w-[90ch] ${isRH(ds) ? 'text-ink-3' : 'text-sand'}`}>{isRH(ds) ? s.rh.rhNote : s.rh.origNote}{' '}
          <a class="underline hover:text-ink" href={link(isRH(ds) ? 'methods' : 'original', lang)}>{isRH(ds) ? s.readMethods : (es ? 'Por qué' : 'Why')}</a></p>
        {isRH(ds) && P.link && <LinkLine lang={lang} ds={ds} link={m.id === 'ntl_pw_mean' ? P.link.pw : P.link.sum} />}
        {!table ? (
          <>
            <PlotBox label={m[lang].name} height={320} deps={[ds, m.id, lang, !!band, showOrig]}
              build={(w) => trajectory({ ds, lang, years: Y, series, bands: band, bandColor: SERIES[ds], log: m.scale === 'log', width: w, height: 320,
                unit: m.unit === 'share' ? undefined : unitOf(m, ds), eraLabels: s.era[ds] as any, stepLabel: s.step2017 })} />
            <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
              {series.map((x) => <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-[2px]" style={x.dash && x.id !== 'd' ? { borderTop: `2px dashed ${x.color}` } : { background: x.color }} />{x.label}</span>)}
              {series[0].lo && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: ACCENT, opacity: 0.3 }} />{s.rh.band}</span>}
              {band && <span class="inline-flex items-center gap-1.5"><span class="w-3.5 h-2 rounded-sm" style={{ background: SERIES[ds], opacity: 0.35 }} />{s.p1090} / {s.p2575}</span>}
              <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full border-2" style={{ borderColor: ACCENT }} />{s.badge.partial}</span>
            </div>
          </>
        ) : (
          <div class="mt-3 max-h-[360px] overflow-auto text-[13px]" tabIndex={0}>
            <table class="w-full num"><thead class="sticky top-0 bg-surface-1 text-ink-3"><tr><th class="text-left py-1">{s.year}</th>{series.map((x) => <th class="text-right py-1">{x.label}</th>)}</tr></thead>
              <tbody>{Y.map((y, j) => <tr class={`border-t border-white/5 ${isPartial(ds, y) ? 'text-sand' : ''}`}><td class="py-1">{y}{y === SEAM[ds][1] ? ` · ${es ? 'cambio de fuente' : 'source change'}` : ''}</td>{series.map((x) => <td class="text-right">{fv(m, ds, x.values[j])}</td>)}</tr>)}</tbody></table>
          </div>
        )}
      </section>

      <section class="mt-4 grid gap-4 lg:grid-cols-2">
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Puesto entre 343 unidades' : 'Rank among 343 units'} <span class="text-ink-3 font-normal text-[13px]">· {pw[lang].short} · {s.ds[ds]}</span></h2>
          <PlotBox label="Rank" height={220} deps={[ds, lang]} build={(w) => {
            const rows = Y.map((y, j) => ({ y, r: p.per[ds].rank[j], era: isRH(ds) ? 1 : eraOf(ds, y) })).filter((d) => d.r);
            return Plot.plot({ width: w, height: 220, marginLeft: 40, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { domain: [1991.5, 2024.5], ticks: [1992, 2002, 2012, 2024], tickFormat: 'd', label: null, tickSize: 0 },
              y: { type: 'log', domain: [343, 1], ticks: [1, 3, 10, 30, 100, 343], tickFormat: 'd', label: null, grid: true, tickSize: 0 },
              marks: [Plot.ruleX([SEAM[ds][0] + 0.5], { stroke: 'rgba(242,247,246,.3)', ...(isRH(ds) ? { strokeDasharray: '5,3' } : {}) }),
                Plot.lineY(rows, { x: 'y', y: 'r', z: 'era', stroke: ACCENT, strokeWidth: 2 }),
                Plot.dot(rows, { x: 'y', y: 'r', r: 2.6, fill: (d) => (isPartial(ds, d.y) ? '#0b1e22' : ACCENT), stroke: ACCENT }),
                Plot.tip(rows, Plot.pointerX({ x: 'y', y: 'r', fill: '#122b30', stroke: 'rgba(255,255,255,.18)', title: (d) => `${d.y}: ${s.rank} ${d.r} ${s.of} 343` }))] });
          }} />
          <p class="text-[12px] text-ink-3 mt-1">{isRH(ds)
            ? (es ? '1 = el más brillante. En el panel rearmonizado se comparan niveles y puestos a través de la costura (línea discontinua). Las unidades sin valor no tienen puesto.' : '1 = brightest. In the reharmonized panel levels and ranks compare across the seam (dashed line). Units without a value have no rank.')
            : (es ? '1 = el más brillante. Los puestos sí se comparan entre eras; los niveles no.' : '1 = brightest. Ranks can be compared across eras; levels cannot.')}</p>
        </div>
        <div class="card p-5">
          <h2 class="text-[16px] font-semibold">{es ? 'Las dos series, como índice' : 'The two series, indexed'} <span class="text-ink-3 font-normal text-[13px]">· {ixBase} = 100</span></h2>
          <PlotBox label="Indexed" height={220} deps={[lang, ed]} build={(w) => {
            const pair = editionDS(ed);
            const rows = pair.flatMap((d) => { const b = at(d, 'ntl_pw_mean', ixBase); return Y.filter((y) => y >= ixBase).map((y) => ({ d, y, v: b ? (100 * (at(d, 'ntl_pw_mean', y) ?? NaN)) / b : null })); }).filter((r) => r.v !== null && Number.isFinite(r.v));
            if (!rows.length) return null;
            return Plot.plot({ width: w, height: 220, marginLeft: 40, marginRight: 70, marginTop: 14, style: { background: 'transparent', color: INK[2], fontSize: '11px' },
              x: { tickFormat: 'd', label: null, ticks: ed === 'rh' ? [ixBase, 2004, 2014, 2024].filter((x, k, a) => a.indexOf(x) === k) : [2014, 2017, 2020, 2024], tickSize: 0 }, y: { grid: true, label: null, tickSize: 0 },
              marks: [Plot.ruleY([100], { stroke: 'rgba(242,247,246,.3)' }),
                ...pair.map((d) => Plot.lineY(rows.filter((r) => r.d === d), { x: 'y', y: 'v', stroke: SERIES[d], strokeWidth: 2, ...(seriesOf(d) === 'dmsp' ? { strokeDasharray: '5,3' } : {}) })),
                Plot.text(rows.filter((r) => r.y === 2024), { x: 'y', y: 'v', text: (r: any) => s.ds[r.d as DS], dx: 6, textAnchor: 'start', fill: INK[1] }),
                Plot.tip(rows, Plot.pointer({ x: 'y', y: 'v', fill: '#122b30', stroke: 'rgba(255,255,255,.18)', title: (r) => `${s.ds[r.d as DS]} ${r.y}: ${fmt(r.v, lang)}` }))] });
          }} />
          <p class="text-[12px] text-ink-3 mt-1">{ed === 'rh'
            ? (es ? 'Brillo donde vive la gente, desde el primer año con valor en ambas series. Compare su crecimiento, nunca sus niveles: miden en unidades distintas.' : 'Brightness where people live, from the first year both series have a value. Compare their growth, never their levels: they measure in different units.')
            : (es ? 'Ambas series se basan en VIIRS desde 2014: compare su crecimiento, nunca sus niveles.' : 'Both series are VIIRS-based from 2014: compare their growth, never their levels.')}</p>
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
        <h2 class="text-[16px] font-semibold">{es ? 'Señales de anomalía' : 'Anomaly flags'} <span class="text-ink-3 font-normal text-[13px]">· {es ? 'en los paneles originales' : 'on the original panels'}</span></h2>
        <p class="text-[13px] text-ink-2 mt-1">{es ? 'Pistas estadísticas, no eventos confirmados: picos, quiebres y atípicos espaciales detectados en la serie.' : 'Statistical leads, not confirmed events: spikes, breaks and spatial outliers detected in the series.'}</p>
        <div class="mt-3 grid grid-cols-1 gap-4 md:grid-cols-2">
          {(['viirs', 'dmsp'] as DS[]).map((d) => {
            const a = (p.anomalies?.[d] || []) as any[];
            return (
              <div class="min-w-0">
                <div class="text-[13px] font-semibold mb-1.5 flex items-center gap-1.5"><span class="w-2 h-2 rounded-full" style={{ background: SERIES[d] }} />{s.ds[d]} <span class="text-ink-3 font-normal">· {a.length}</span></div>
                {a.length === 0 ? <p class="text-[13px] text-ink-3">{es ? 'Sin señales.' : 'No flags.'}</p> : (
                  <ul class="text-[12.5px] grid gap-1 max-h-[200px] overflow-auto" tabIndex={0} aria-label={`${es ? 'Señales' : 'Flags'}: ${s.ds[d]}`}>{a.slice(0, 30).map((x) => (
                    <li class="flex flex-wrap items-center gap-x-2 gap-y-0.5 border-t border-white/5 pt-1"><span class="num text-ink w-10">{x.y}</span><span class="text-ink-2">{x.t}</span><span class="text-ink-3">{x.m}</span>{x.tag && <span class="chip !py-0.5">{x.tag}</span>}{x.c > 0 && <span class="chip !py-0.5">{es ? 'corroborada' : 'corroborated'}</span>}</li>
                  ))}</ul>
                )}
              </div>
            );
          })}
        </div>
      </section>

      <section class="mt-4 card p-5 grid gap-4 md:grid-cols-[minmax(0,1fr)_auto] items-start">
        <div>
          <h2 class="text-[16px] font-semibold">{es ? 'Datos y cita' : 'Data and citation'}</h2>
          <p class="mt-2 text-[13px] text-ink-2 font-mono leading-relaxed">{apa(isRH(ds) ? ds : 'viirs_rh')}</p>
        </div>
        <div class="flex flex-wrap gap-2">
          {preview
            ? <button class="btn btn-primary !py-1.5 text-[13px]" onClick={() => copy(csv())}>{copied ? (es ? 'Copiado' : 'Copied') : (es ? 'Copiar CSV de este municipio' : 'Copy this unit as CSV')}</button>
            : <button class="btn btn-primary !py-1.5 text-[13px]" onClick={downloadCsv}>{es ? 'CSV de este municipio' : 'This unit as CSV'}</button>}
          <a class="btn !py-1.5 text-[13px]" href={link('data', lang, 'viirs-like-reharmonized')}>{es ? 'Panel completo' : 'Full panel'}</a>
          <a class="btn !py-1.5 text-[13px]" href={linkQ('explore', lang, `unit=${u.i}`)}>{es ? 'Ver en el mapa' : 'See on the map'}</a>
        </div>
      </section>
    </div>
  );
}

/** The unit's link across the seam: its factor, the 95 % range, and whether its own data identify it. */
function LinkLine({ lang, ds, link: l }: { lang: Lang; ds: DS; link: number[] }) {
  const s = t(lang), es = lang === 'es';
  if (!l || l[0] === null) return null;
  const [ln, sd, , prior] = l;
  return (
    <p class="mt-1 text-[12.5px] text-ink-2">
      {es ? 'Enlace' : 'Link'} {SEAM[ds][0]}→{SEAM[ds][1]}: <span class="num text-ink">×{fmt(Math.exp(ln), lang)}</span>{' '}
      <span class="num">({s.rh.interval} ×{fmt(Math.exp(ln - 1.96 * sd), lang)} – ×{fmt(Math.exp(ln + 1.96 * sd), lang)})</span> · <span class="text-ink-3">{prior ? s.rh.prior : s.rh.own}</span>
    </p>
  );
}
