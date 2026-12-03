// Rankings and distributions: every municipality ranked for a series, measure and year; the "343 lives"
// chart (every trajectory, with the middle 80% and 50% bands); dots by department; department and
// national figures. Levels are ranked within a year. In the reharmonized panels (default) change may
// span 1992-2024; in the original ones (a tab) it is computed within one era only.
import { useEffect, useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox, deptStrip } from './charts';
import { useFiles, useMeta, tr, SeriesSwitch, MeasureSelect, YearSelect, DeptSelect, Card, PageHead, Loading, growth, Th, EditionTabs, EditionNote, urlEdition, syncEdition } from './analysis';
import { bridged, isRH, seriesOf, editionOf, dsOf, type Edition } from '../lib/eras';
import { t as ui } from '../i18n/ui';
import { defaultWindow, eraOf, SEAM, STEP_2017, YEARS, type DS } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, signedPct, type Lang } from '../lib/format';
import { link } from '../lib/links';
import type { Core, Agg, Measure } from '../lib/data';

type Files = { core: Core; agg: Agg; bands: Record<string, any[]> };
type SortKey = 'rank' | 'name' | 'growth';

function lives(o: { ds: DS; lang: Lang; cube: (number | null)[][]; ids: string[]; names: string[]; hi: Set<number>; nat: (number | null)[];
  bands: any[] | undefined; log: boolean; width: number; color: string; eraLabels: [string, string]; unit: string; sel: number | null }) {
  const rows: any[] = [];
  o.cube.forEach((vals, i) => vals.forEach((v, j) => {
    if (v === null || !Number.isFinite(v) || (o.log && v <= 0)) return;  // the log floor below drops the darkest tail
    rows.push({ i, id: o.ids[i], name: o.names[i], year: YEARS[j], v, era: bridged(o.ds) ? 1 : eraOf(o.ds, YEARS[j]), hi: o.hi.has(i) });
  }));
  if (!rows.length) return null;
  const vs = rows.map((r) => r.v).sort((a, b) => a - b);
  const hiV = vs[Math.floor(vs.length * 0.999)];
  const lo = o.log ? Math.max(vs[0], hiV / 3000) : Math.min(0, vs[0]);
  const [s0, s1] = SEAM[o.ds];
  const zEra = (y: number) => (bridged(o.ds) ? 1 : eraOf(o.ds, y));
  const band = (o.bands || []).map((b) => ({ ...b, era: zEra(b.year) }));
  const nat = o.nat.map((v, j) => ({ year: YEARS[j], v, era: zEra(YEARS[j]) })).filter((r) => r.v !== null && (!o.log || (r.v as number) > 0));
  const clamp = (v: number | null) => (v === null ? null : o.log ? Math.max(v, lo) : v);
  const vis = rows.filter((r) => !o.log || r.v >= lo);
  const faint = vis.filter((r) => !r.hi), strong = vis.filter((r) => r.hi);
  const sel = rows.filter((r) => r.i === o.sel);
  return Plot.plot({
    width: o.width, height: 420, marginLeft: 50, marginRight: 16, marginTop: 24, marginBottom: 28,
    style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
    x: { domain: [1991.5, 2024.5], tickFormat: 'd', label: null, tickSize: 0, ticks: o.width < 560 ? [1992, 2002, 2012, 2024] : [1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024] },
    y: { type: o.log ? 'log' : 'linear', domain: [o.log ? lo : Math.min(0, lo), hiV * 1.08], grid: true, label: null, tickFormat: (v: number) => fmt(v, o.lang), ticks: 5, tickSize: 0, clamp: true },
    marks: [
      Plot.rect([{ x1: 1991.5, x2: s0 + 0.5 }], { x1: 'x1', x2: 'x2', fill: 'rgba(255,255,255,0.035)' }),
      Plot.text([{ x: (1991.5 + s0 + 0.5) / 2, t: o.eraLabels[0] }, { x: (s1 - 0.5 + 2024.5) / 2, t: o.eraLabels[1] }], { x: 'x', text: 't', frameAnchor: 'top', dy: -16, fill: INK[3], fontSize: 10.5 }),
      Plot.ruleX([s0 + 0.5], { stroke: 'rgba(242,247,246,.32)', ...(bridged(o.ds) ? { strokeDasharray: '5,3' } : {}) }),
      ...(bridged(o.ds) ? [] : [Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' })]),
      Plot.areaY(band, { x: 'year', y1: (d: any) => clamp(d.p10), y2: (d: any) => clamp(d.p90), z: 'era', fill: o.color, fillOpacity: 0.12 }),
      Plot.areaY(band, { x: 'year', y1: (d: any) => clamp(d.p25), y2: (d: any) => clamp(d.p75), z: 'era', fill: o.color, fillOpacity: 0.16 }),
      Plot.lineY(faint, { x: 'year', y: 'v', z: (d: any) => `${d.i}|${d.era}`, stroke: o.color, strokeOpacity: strong.length ? 0.05 : 0.09, strokeWidth: 0.7 }),
      Plot.lineY(strong, { x: 'year', y: 'v', z: (d: any) => `${d.i}|${d.era}`, stroke: o.color, strokeOpacity: 0.6, strokeWidth: 1.1 }),
      Plot.lineY(nat, { x: 'year', y: 'v', z: 'era', stroke: INK[1], strokeWidth: 2.2 }),
      Plot.lineY(sel, { x: 'year', y: 'v', z: 'era', stroke: ACCENT, strokeWidth: 2.4 }),
      Plot.tip(strong.length ? strong : rows, Plot.pointer({ x: 'year', y: 'v', fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8,
        title: (d: any) => `${d.name}\n${d.year}: ${fmt(d.v, o.lang, o.unit)}`, maxRadius: 30 })),
    ],
  });
}

export default function RankingsView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [ds, setDs] = useState<DS>(() => dsOf('viirs', urlEdition()));
  useEffect(() => syncEdition(editionOf(ds)), [ds]);
  const [v, setV] = useState('ntl_pw_mean');
  const [year, setYear] = useState(2024);
  const [dept, setDept] = useState(0);
  const [sort, setSort] = useState<SortKey>('rank');
  const [sel, setSel] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const { data } = useFiles<Files>({ core: `${ds}/core.json`, agg: `${ds}/agg.json`, bands: `${ds}/bands.json` }, [ds]);

  const m: Measure | undefined = meta?.measures.find((x) => x.id === v);
  const changeDs = (d: DS) => { setDs(d); if (!meta?.measures.find((x) => x.id === v)?.datasets.includes(d)) setV('ntl_pw_mean'); };
  const vm = meta?.datasets[ds].vars[v];
  const eps = vm?.eps ?? vm?.eps_auto ?? 1e-6;
  const unit = meta && m ? (m.unit === 'share' || m.unit === 'persons' ? '' : meta.units_text[ds][m.unit === 'bright' ? 'bright_short' : m.unit] || '') : '';
  const isShare = m?.unit === 'share';
  const fv = (x: number | null) => (x === null ? '—' : isShare ? `${fmt(x * 100, lang)}%` : fmt(x, lang, unit));
  const [w0, w1] = defaultWindow(ds, year);
  const j = year - 1992;

  const table = useMemo(() => {
    if (!meta || !data?.core.data[v]) return [];
    const cube = data.core.data[v];
    const rows = meta.units.map((u, i) => ({ i, u, v: cube[i][j], g: growth(cube[i][w0 - 1992], cube[i][w1 - 1992], eps) }));
    const ranked = rows.filter((r) => r.v !== null && Number.isFinite(r.v)).sort((a, b) => (b.v as number) - (a.v as number));
    const rank = new Map<number, number>(); ranked.forEach((r, k) => rank.set(r.i, k + 1));
    return rows.map((r) => ({ ...r, rank: rank.get(r.i) ?? null }));
  }, [meta, data, v, year, eps]);

  if (!meta) return <Loading lang={lang} />;
  const depts = meta.depts.map((d) => d.name);
  const dn = Object.fromEntries(meta.depts.map((d) => [d.code, d.name])) as Record<number, string>;
  const shown = table.filter((r) => (!dept || r.u.d === dept) && (!q || r.u.n.toLowerCase().includes(q.toLowerCase())))
    .sort((a, b) => sort === 'name' ? a.u.n.localeCompare(b.u.n, lang) : sort === 'growth' ? ((b.g ?? -Infinity) - (a.g ?? -Infinity)) : ((a.rank ?? 1e9) - (b.rank ?? 1e9)));
  const hi = new Set(dept ? table.filter((r) => r.u.d === dept).map((r) => r.i) : []);
  const eraLabels = ui(lang).era[ds] as unknown as [string, string];
  const A = data?.agg;
  const deptRows = A ? [...meta.depts.map((d) => ({ name: d.name, n: d.n, s: A.dept[String(d.code)] })), { name: 'Bolivia', n: 343, s: A.nat }] : [];
  const extra = ds === 'viirs' ? ['ntl_sum', 'ntl_sum_res'] : ['ntl_sum'];
  const setEd = (e: Edition) => changeDs(dsOf(seriesOf(ds), e));

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Rankings and distributions', 'Clasificaciones y distribuciones')}
        lead={isRH(ds)
          ? t('Every municipality ranked for one series, measure and year, and how the whole distribution moved. Each reharmonized series is on one scale, so growth may run from 1993 (or 1992) to any year.',
            'Todos los municipios clasificados para una serie, medida y año, y cómo se movió toda la distribución. Cada serie rearmonizada está en una sola escala, así que el crecimiento puede ir de 1993 (o 1992) a cualquier año.')
          : t('Every municipality ranked for one series, measure and year, and how the whole distribution moved. Ranks compare places within a year; growth is computed only within one era.',
            'Todos los municipios clasificados para una serie, medida y año, y cómo se movió toda la distribución. Los puestos comparan lugares dentro de un año; el crecimiento se calcula solo dentro de una era.')}>
        <SeriesSwitch ds={ds} set={changeDs} lang={lang} />
        <MeasureSelect measures={meta.measures} ds={ds} v={v} set={setV} lang={lang} />
        <YearSelect years={YEARS} y={year} set={setYear} lang={lang} />
        <DeptSelect meta={meta} d={dept} set={setDept} lang={lang} />
      </PageHead>
      <div class="mb-4 flex flex-wrap items-end gap-x-4 gap-y-1.5"><EditionTabs ed={editionOf(ds)} set={setEd} lang={lang} /><EditionNote ed={editionOf(ds)} lang={lang} /></div>
      {!data ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('343 lives', '343 vidas')} sub={`${m?.[lang].name} · ${t('every municipality, 1992–2024', 'todos los municipios, 1992–2024')}`}>
            <p class="mt-1 text-[13px] text-ink-2">{t('Thin lines: municipalities. Shaded: the middle 80% and 50%. White: Bolivia. ', 'Líneas finas: municipios. Sombreado: el 80% y el 50% central. Blanco: Bolivia. ')}
              {dept ? t(`Highlighted: ${dn[dept]}.`, `Resaltado: ${dn[dept]}.`) : t('Pick a department to highlight its municipalities.', 'Elija un departamento para resaltar sus municipios.')}</p>
            <PlotBox label={t('All municipal trajectories', 'Todas las trayectorias municipales')} height={420} deps={[ds, v, dept, sel, lang, data]}
              build={(w) => data.core.data[v] ? lives({ ds, lang, cube: data.core.data[v], ids: meta.units.map((u) => u.i), names: meta.units.map((u) => u.n), hi, nat: A!.nat[v] ?? [],
                bands: data.bands[v], log: m?.scale === 'log', width: w, color: SERIES[ds], eraLabels, unit, sel }) : null} />
          </Card>

          <div class="grid gap-4 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)] items-start">
            <Card title={t('Ranking', 'Clasificación')} sub={`${year} · ${t('growth', 'crecimiento')} ${w0}→${w1}`}>
              <div class="mt-3 flex items-center gap-2">
                <input class="ctl w-full" type="search" placeholder={t('Filter by name…', 'Filtrar por nombre…')} value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} />
                <span class="text-[12px] text-ink-3 whitespace-nowrap">{shown.length} / 343</span>
              </div>
              <div class="mt-3 max-h-[392px] overflow-auto rounded-xl border border-white/[.06]" tabIndex={0}>
                <table class="w-full text-[13.5px]">
                  <thead><tr>
                    <Th onClick={() => setSort('rank')} active={sort === 'rank'}>#</Th>
                    <Th onClick={() => setSort('name')} active={sort === 'name'}>{t('Municipality', 'Municipio')}</Th>
                    <Th right>{m?.[lang].short ?? v}</Th>
                    <Th right onClick={() => setSort('growth')} active={sort === 'growth'}>{w0}→{w1}</Th>
                  </tr></thead>
                  <tbody>{shown.map((r) => (
                    <tr class={`border-t border-white/[.05] hover:bg-surface-2 cursor-pointer ${sel === r.i ? 'bg-surface-2' : ''}`} onClick={() => setSel(sel === r.i ? null : r.i)}>
                      <td class="py-1.5 px-2 num text-ink-3">{r.rank ?? '—'}</td>
                      <td class="py-1.5 px-2"><a class="hover:underline" href={link('municipality', lang, r.u.i)} onClick={(e) => e.stopPropagation()}>{r.u.n}</a>
                        <span class="text-ink-3 text-[12px]"> · {dn[r.u.d]}</span></td>
                      <td class="py-1.5 px-2 text-right num">{fv(r.v)}</td>
                      <td class="py-1.5 px-2 text-right num text-ink-2">{signedPct(r.g, lang)}</td>
                    </tr>))}</tbody>
                </table>
              </div>
              <p class="mt-2 text-[12px] text-ink-3">{t(isRH(ds) ? 'Click a row to trace it in the charts. Growth runs from the first full year of the series to the selected year.' : 'Click a row to trace it in the charts. Growth is the change within the era of the selected year, from its first full year.', isRH(ds) ? 'Haga clic en una fila para verla en los gráficos. El crecimiento va del primer año completo de la serie al año elegido.' : 'Haga clic en una fila para verla en los gráficos. El crecimiento es el cambio dentro de la era del año elegido, desde su primer año completo.')}</p>
            </Card>
            <Card title={t('By department', 'Por departamento')} sub={`${year} · ${t('one dot per municipality, tick = median', 'un punto por municipio, marca = mediana')}`}>
              <PlotBox label={t('Municipalities by department', 'Municipios por departamento')} height={330} deps={[ds, v, year, sel, lang, data]}
                build={(w) => data.core.data[v] ? deptStrip({ rows: meta.units.map((u, i) => ({ id: String(i), name: u.n, dept: dn[u.d], v: data.core.data[v][i][j] })),
                  depts, color: SERIES[ds], log: m?.scale === 'log', width: w, lang, unit, selected: sel === null ? null : String(sel), onPick: (id) => setSel(+id) }) : null} />
            </Card>
          </div>

          <Card title={t('Departments and Bolivia', 'Departamentos y Bolivia')} sub={`${year} · ${t('aggregated from the municipal panel', 'agregado desde el panel municipal')}`}>
            <div class="mt-3 overflow-x-auto">
              <table class="w-full text-[13.5px] min-w-[620px]">
                <thead><tr><Th>{t('Department', 'Departamento')}</Th><Th right>{t('Units', 'Unidades')}</Th><Th right>{m?.[lang].short ?? v}</Th><Th right>{w0}→{w1}</Th>
                  {extra.map((x) => <Th right>{meta.measures.find((mm) => mm.id === x)?.[lang].short ?? x}</Th>)}</tr></thead>
                <tbody>{deptRows.map((r) => (
                  <tr class={`border-t border-white/[.05] ${r.name === 'Bolivia' ? 'font-semibold' : ''}`}>
                    <td class="py-1.5 px-2">{r.name}</td><td class="py-1.5 px-2 text-right num text-ink-3">{r.n}</td>
                    <td class="py-1.5 px-2 text-right num">{fv(r.s[v]?.[j] ?? null)}</td>
                    <td class="py-1.5 px-2 text-right num text-ink-2">{signedPct(growth(r.s[v]?.[w0 - 1992], r.s[v]?.[w1 - 1992], eps), lang)}</td>
                    {extra.map((x) => <td class="py-1.5 px-2 text-right num text-ink-2">{fmt(r.s[x]?.[j] ?? null, lang)}</td>)}
                  </tr>))}</tbody>
              </table>
            </div>
            <p class="mt-2 text-[12px] text-ink-3">{t('Totals are sums; brightness where people live is weighted by 2024 population; shares are re-computed from pixel counts. The formulas are on the methods page.',
              'Los totales son sumas; el brillo donde vive la gente se pondera por la población de 2024; las proporciones se recalculan con los conteos de píxeles. Las fórmulas están en la página de métodos.')}</p>
          </Card>
        </div>
      )}
    </div>
  );
}
