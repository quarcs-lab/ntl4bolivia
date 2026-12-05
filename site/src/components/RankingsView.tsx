// Rankings and distributions: every municipality ranked for a dataset, statistic and year; the "343 lives"
// chart (every trajectory, with the middle 80% and 50% bands); dots by department; department and
// national figures (the same statistic over their pixels). Levels are ranked within a year; change is computed
// within one era, in every dataset.
import { useEffect, useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox, deptStrip } from './charts';
import { useFiles, useMeta, tr, Selector, StatNote, DatasetNote, YearSelect, DeptSelect, Card, PageHead, Loading, Th, useSel } from './analysis';
import { isRH, originalOf, seriesOf, eraBreak } from '../lib/eras';
import { t as ui } from '../i18n/ui';
import { defaultWindow, eraOf, STEP_2017, YEARS, type DS } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { ranks } from '../lib/stats';
import { normAgg, statPath, type AggFile, type StatFile } from '../lib/data';
import { changeExact, fmtChange, fmtStat, hasStat, statName } from '../lib/statistics';

type Files = { stat: StatFile; agg: AggFile; oagg: AggFile };
type SortKey = 'rank' | 'name' | 'growth';

function lives(o: { ds: DS; lang: Lang; cube: (number | null)[][]; ids: string[]; names: string[]; hi: Set<number>; nat: (number | null)[];
  bands: any[] | undefined; log: boolean; width: number; color: string; eraLabels: [string, string]; format: (v: number) => string; sel: number | null }) {
  const rows: any[] = [];
  o.cube.forEach((vals, i) => vals.forEach((v, j) => {
    if (v === null || !Number.isFinite(v) || (o.log && v <= 0)) return;  // the log floor below drops the darkest tail
    rows.push({ i, id: o.ids[i], name: o.names[i], year: YEARS[j], v, era: eraOf(o.ds, YEARS[j]), hi: o.hi.has(i) });
  }));
  if (!rows.length) return null;
  const vs = rows.map((r) => r.v).sort((a, b) => a - b);
  const hiV = vs[Math.floor(vs.length * 0.999)];
  const lo = o.log ? Math.max(vs[0], hiV / 3000) : Math.min(0, vs[0]);
  const [s0, s1] = eraBreak(o.ds);
  const zEra = (y: number) => eraOf(o.ds, y);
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
      Plot.ruleX([s0 + 0.5], { stroke: 'rgba(242,247,246,.32)', ...(isRH(o.ds) ? { strokeDasharray: '5,3' } : {}) }),
      ...(isRH(o.ds) ? [] : [Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' })]),
      Plot.areaY(band, { x: 'year', y1: (d: any) => clamp(d.p10), y2: (d: any) => clamp(d.p90), z: 'era', fill: o.color, fillOpacity: 0.12 }),
      Plot.areaY(band, { x: 'year', y1: (d: any) => clamp(d.p25), y2: (d: any) => clamp(d.p75), z: 'era', fill: o.color, fillOpacity: 0.16 }),
      Plot.lineY(faint, { x: 'year', y: 'v', z: (d: any) => `${d.i}|${d.era}`, stroke: o.color, strokeOpacity: strong.length ? 0.05 : 0.09, strokeWidth: 0.7 }),
      Plot.lineY(strong, { x: 'year', y: 'v', z: (d: any) => `${d.i}|${d.era}`, stroke: o.color, strokeOpacity: 0.6, strokeWidth: 1.1 }),
      Plot.lineY(nat, { x: 'year', y: 'v', z: 'era', stroke: INK[1], strokeWidth: 2.2 }),
      Plot.lineY(sel, { x: 'year', y: 'v', z: 'era', stroke: ACCENT, strokeWidth: 2.4 }),
      Plot.tip(strong.length ? strong : rows, Plot.pointer({ x: 'year', y: 'v', fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8,
        title: (d: any) => `${d.name}\n${d.year}: ${o.format(d.v)}`, maxRadius: 30 })),
    ],
  });
}

export default function RankingsView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [selection, setSelection] = useSel(meta);
  const { ds, stat: v } = selection;
  const [year, setYear] = useState(2024);
  const [dept, setDept] = useState(0);
  const [sort, setSort] = useState<SortKey>('rank');
  const [sel, setSel] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const sk = seriesOf(ds);
  const ok = !!meta && hasStat(meta, ds, v);
  const { data } = useFiles<Files>({ stat: ok ? statPath(ds, v) : null, agg: `ds/${ds}/agg.json`, oagg: `ds/${originalOf(ds)}/agg.json` }, [ds, v, ok]);

  const m = meta?.stats[v];
  const fv = (x: number | null | undefined) => (meta ? fmtStat(meta, ds, v, x, lang) : '—');
  const fc = (x: number | null | undefined) => (meta ? fmtChange(meta, v, x, lang) : '—');
  const [w0, w1] = defaultWindow(ds, year);
  const j = year - 1992;

  const table = useMemo(() => {
    if (!meta || !data?.stat) return [];
    const cube = data.stat.data;
    const rows = meta.units.map((u, i) => ({ i, u, v: cube[i][j], g: changeExact(meta, v, cube[i][w0 - 1992], cube[i][w1 - 1992]) }));
    const { rank } = ranks(rows.map((r) => r.v)); // tied values share the better rank, as on the map
    return rows.map((r) => ({ ...r, rank: rank[r.i] }));
  }, [meta, data, v, year]);

  if (!meta) return <Loading lang={lang} />;
  const depts = meta.depts.map((d) => d.name);
  const dn = Object.fromEntries(meta.depts.map((d) => [d.code, d.name])) as Record<number, string>;
  const shown = table.filter((r) => (!dept || r.u.d === dept) && (!q || r.u.n.toLowerCase().includes(q.toLowerCase())))
    .sort((a, b) => sort === 'name' ? a.u.n.localeCompare(b.u.n, lang) : sort === 'growth' ? ((b.g ?? -Infinity) - (a.g ?? -Infinity)) : ((a.rank ?? 1e9) - (b.rank ?? 1e9)));
  const hi = new Set(dept ? table.filter((r) => r.u.d === dept).map((r) => r.i) : []);
  const eraLabels = (isRH(ds) ? ui(lang).eraRH : ui(lang).era)[sk] as unknown as [string, string];
  const A = data ? normAgg(data.agg) : null, OA = data ? normAgg(data.oagg) : null;
  // two context columns: total light and the share of land lit (from the original dataset when this one lacks it)
  const extra = ['ntl_sum', 'share_lit'].filter((x) => x !== v).map((x) => ({ id: x, own: hasStat(meta, ds, x) }));
  const deptRows = A && OA ? [...meta.depts.map((d) => ({ name: d.name, n: d.n, s: A.dept[String(d.code)], o: OA.dept[String(d.code)],
    lo: A.lo?.dept[String(d.code)], hi: A.hi?.dept[String(d.code)] })), { name: 'Bolivia', n: 343, s: A.nat, o: OA.nat, lo: A.lo?.nat, hi: A.hi?.nat }] : [];
  const env = isRH(ds) && !!A?.lo?.nat[v];
  const cube = data?.stat?.data;
  const color = SERIES[sk];

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Rankings and distributions', 'Clasificaciones y distribuciones')}
        lead={t('Every municipality ranked for one dataset, statistic and year, and how the whole distribution moved. Ranks compare places within a year; change is computed within one era, in every dataset.',
            'Todos los municipios clasificados para un conjunto de datos, estadístico y año, y cómo se movió toda la distribución. Los puestos comparan lugares dentro de un año; el cambio se calcula dentro de una era, en todos los conjuntos.')}>
        <Selector meta={meta} sel={selection} set={setSelection} lang={lang} all />
        <YearSelect years={YEARS} y={year} set={setYear} lang={lang} />
        <DeptSelect meta={meta} d={dept} set={setDept} lang={lang} />
      </PageHead>
      <div class="mb-4 grid gap-1.5"><div class="flex flex-wrap items-center gap-x-3 gap-y-1.5"><a href={link('data', lang, ds)} class="chip !text-[12px] font-mono hover:!text-ink">{ds}</a><DatasetNote ds={ds} lang={lang} /></div>
        <StatNote meta={meta} ds={ds} stat={v} lang={lang} /></div>
      {!data || !cube || !m ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('343 lives', '343 vidas')} sub={`${m[lang].name} · ${t('every municipality, 1992–2024', 'todos los municipios, 1992–2024')}`}>
            <p class="mt-1 text-[13px] text-ink-2">{t('Thin lines: municipalities. Shaded: the middle 80% and 50%. White: Bolivia. ', 'Líneas finas: municipios. Sombreado: el 80% y el 50% central. Blanco: Bolivia. ')}
              {dept ? t(`Highlighted: ${dn[dept]}.`, `Resaltado: ${dn[dept]}.`) : t('Pick a department to highlight its municipalities.', 'Elija un departamento para resaltar sus municipios.')}</p>
            <PlotBox label={t('All municipal trajectories', 'Todas las trayectorias municipales')} height={420} deps={[ds, v, dept, sel, lang, data]}
              build={(w) => lives({ ds, lang, cube, ids: meta.units.map((u) => u.i), names: meta.units.map((u) => u.n), hi, nat: A!.nat[v] ?? [],
                bands: data.stat.bands, log: m.scale === 'log', width: w, color, eraLabels, format: (x) => fv(x), sel })} />
          </Card>

          <div class="grid gap-4 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)] items-start">
            <Card title={t('Ranking', 'Clasificación')} sub={`${year} · ${t('change', 'cambio')} ${w0}→${w1}`}>
              <div class="mt-3 flex items-center gap-2">
                <input class="ctl w-full" type="search" placeholder={t('Filter by name…', 'Filtrar por nombre…')} value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} />
                <span class="text-[12px] text-ink-3 whitespace-nowrap">{shown.length} / 343</span>
              </div>
              <div class="mt-3 max-h-[392px] overflow-auto rounded-xl border border-white/[.06]" tabIndex={0}>
                <table class="w-full text-[13.5px]">
                  <thead><tr>
                    <Th onClick={() => setSort('rank')} active={sort === 'rank'}>#</Th>
                    <Th onClick={() => setSort('name')} active={sort === 'name'}>{t('Municipality', 'Municipio')}</Th>
                    <Th right>{m[lang].short}</Th>
                    <Th right onClick={() => setSort('growth')} active={sort === 'growth'}>{w0}→{w1}</Th>
                  </tr></thead>
                  <tbody>{shown.map((r) => (
                    <tr class={`border-t border-white/[.05] hover:bg-surface-2 cursor-pointer ${sel === r.i ? 'bg-surface-2' : ''}`} onClick={() => setSel(sel === r.i ? null : r.i)}>
                      <td class="py-1.5 px-2 num text-ink-3">{r.rank ?? '—'}</td>
                      <td class="py-1.5 px-2"><a class="hover:underline" href={link('municipality', lang, r.u.i)} onClick={(e) => e.stopPropagation()}>{r.u.n}</a>
                        <span class="text-ink-3 text-[12px]"> · {dn[r.u.d]}</span></td>
                      <td class="py-1.5 px-2 text-right num">{fv(r.v)}</td>
                      <td class="py-1.5 px-2 text-right num text-ink-2">{fc(r.g)}</td>
                    </tr>))}</tbody>
                </table>
              </div>
              <p class="mt-2 text-[12px] text-ink-3">{t('Click a row to trace it in the charts. Change is computed within the era of the selected year, from its first full year: growth for most statistics (a unit at 0 at the start has none), a difference for shares and the Gini.', 'Haga clic en una fila para verla en los gráficos. El cambio se calcula dentro de la era del año elegido, desde su primer año completo: crecimiento para la mayoría de los estadísticos (una unidad en 0 al inicio no lo tiene), una diferencia para las proporciones y el Gini.')}</p>
            </Card>
            <Card title={t('By department', 'Por departamento')} sub={`${year} · ${t('one dot per municipality, tick = median', 'un punto por municipio, marca = mediana')}`}>
              <PlotBox label={t('Municipalities by department', 'Municipios por departamento')} height={330} deps={[ds, v, year, sel, lang, data]}
                build={(w) => deptStrip({ rows: meta.units.map((u, i) => ({ id: String(i), name: u.n, dept: dn[u.d], v: cube[i][j] })),
                  depts, color, log: m.scale === 'log', width: w, lang, format: (x) => fv(x), selected: sel === null ? null : String(sel), onPick: (id) => setSel(+id) })} />
            </Card>
          </div>

          <Card title={t('Departments and Bolivia', 'Departamentos y Bolivia')} sub={`${year} · ${t('the same statistic over their pixels', 'el mismo estadístico sobre sus píxeles')}`}>
            <div class="mt-3 overflow-x-auto">
              <table class="w-full text-[13.5px] min-w-[620px]">
                <thead><tr><Th>{t('Department', 'Departamento')}</Th><Th right>{t('Units', 'Unidades')}</Th><Th right>{m[lang].short}</Th><Th right>{w0}→{w1}</Th>
                  {extra.map((x) => <Th right>{statName(meta, x.id, lang, true)}{x.own ? '' : ` (${t('original', 'original')})`}</Th>)}{env && <Th right>{t('Envelope', 'Envolvente')}</Th>}</tr></thead>
                <tbody>{deptRows.map((r) => (
                  <tr class={`border-t border-white/[.05] ${r.name === 'Bolivia' ? 'font-semibold' : ''}`}>
                    <td class="py-1.5 px-2">{r.name}</td><td class="py-1.5 px-2 text-right num text-ink-3">{r.n}</td>
                    <td class="py-1.5 px-2 text-right num">{fv(r.s[v]?.[j] ?? null)}</td>
                    <td class="py-1.5 px-2 text-right num text-ink-2">{fc(changeExact(meta, v, r.s[v]?.[w0 - 1992], r.s[v]?.[w1 - 1992]))}</td>
                    {extra.map((x) => <td class="py-1.5 px-2 text-right num text-ink-2">{fmtStat(meta, x.own ? ds : originalOf(ds), x.id, (x.own ? r.s : r.o)[x.id]?.[j] ?? null, lang, false)}</td>)}
                    {env && <td class="py-1.5 px-2 text-right num text-ink-3">{(() => { const lo = r.lo?.[v]?.[j], hi = r.hi?.[v]?.[j];
                      return lo !== null && lo !== undefined && lo !== r.s[v]?.[j] ? `${fv(lo)} – ${fv(hi ?? null)}` : ''; })()}</td>}
                  </tr>))}</tbody>
              </table>
            </div>
            <p class="mt-2 text-[12px] text-ink-3">{t('Each department’s and Bolivia’s value is the same statistic computed over all their pixels (data/aggregates.csv): a mean is the land-pixel-weighted mean of its units’ means, a PW mean the population-weighted one, a total their sum; a percentile or a maximum is the department’s own, not an average of its units’. A reharmonized envelope (mean, PW mean, total, light per person) puts every unit at the end of its 95 % interval: it is wider than a 95 % interval of the aggregate. The formulas are on the methods page.',
              'El valor de cada departamento y de Bolivia es el mismo estadístico calculado sobre todos sus píxeles (data/aggregates.csv): una media es la media de las medias de sus unidades ponderada por píxeles de tierra, una media ponderada la ponderada por población, un total su suma; un percentil o un máximo es el del departamento, no un promedio de los de sus unidades. Una envolvente rearmonizada (media, media ponderada, total, luz por persona) pone cada unidad en el extremo de su intervalo del 95 %: es más ancha que un intervalo del 95 % del agregado. Las fórmulas están en la página de métodos.')}</p>
          </Card>
        </div>
      )}
    </div>
  );
}
