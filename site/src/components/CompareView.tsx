// Compare the two series: by rank and by growth inside common windows, never by level. The windows stay
// inside one era in both series, for every kind and weight; units dark (zero) at either end of a window have
// no growth to compare and are left out, with their count shown.
import { useEffect, useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, YearSelect, Card, PageHead, Loading, growthExact, spearman, Th, DatasetSwitch, useDS } from './analysis';
import { YEARS, ERAS, STEP_2017, crossesStep, dsOf, isRH, kindOf, weightOf, type DatasetId, type DS } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, signedPct, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { ranks } from '../lib/stats';
import { normAgg, panelOf, type Core } from '../lib/data';

type Files = { cv: Core; cd: Core; av: any; ad: any };
/** Windows inside one era in both series: 1993 (VIIRS-like 1992 is partial) to 2011, and 2014 to 2024; the
 *  original datasets also split the VIIRS era at the January 2017 input step. */
const WIN_ORIG: [number, number][] = [[1993, 2011], [2014, 2024], [2014, 2016], [2017, 2024]];
const WIN_RH: [number, number][] = [[1993, 2011], [2014, 2024]];
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;
const base = (w: number, h: number) => ({ width: w, height: h, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' } });
const lit = (x: number | null | undefined): x is number => x !== null && x !== undefined && x > 0;

export default function CompareView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [ds, setDs] = useDS();
  const K = kindOf(ds), W = weightOf(ds);
  const dv: DatasetId = dsOf('viirs-like', K, W), dd: DatasetId = dsOf('dmsp-like', K, W);
  const [vSel, setV] = useState('');
  const v = vSel || meta?.datasets[dv].measure || '';
  const WINDOWS = isRH(ds) ? WIN_RH : WIN_ORIG;
  const [win, setWin] = useState(1);
  useEffect(() => { if (win >= WINDOWS.length) setWin(1); setSel(null); }, [ds]);
  const [year, setYear] = useState(2024);
  const [sel, setSel] = useState<number | null>(null);
  const pv: DS = meta ? panelOf(meta, dv, v) : dv, pd: DS = meta ? panelOf(meta, dd, v) : dd;
  const { data } = useFiles<Files>({ cv: `ds/${pv}/core.json`, cd: `ds/${pd}/core.json`, av: `ds/${pv}/agg.json`, ad: `ds/${pd}/agg.json` }, [pv, pd]);

  /** Rank agreement by year, among the units lit in both series that year (n falls where DMSP-like is dark). */
  const rho = useMemo(() => {
    if (!data?.cv.data[v] || !data.cd.data[v]) return [];
    return YEARS.map((y, j) => {
      const a = data.cv.data[v].map((r) => r[j]), b = data.cd.data[v].map((r) => r[j]);
      const keep = a.map((x, i) => lit(x) && lit(b[i]));
      return { year: y, ...spearman(a.map((x, i) => (keep[i] ? x : null)), b.map((x, i) => (keep[i] ? x : null))) };
    });
  }, [data, v]);

  const scatter = useMemo(() => {
    if (!meta || !data?.cv.data[v] || !data.cd.data[v]) return { rows: [], nDark: 0 };
    const [a, b] = WINDOWS[Math.min(win, WINDOWS.length - 1)];
    const C1 = data.cv.data[v], C2 = data.cd.data[v];
    const ok = (c: (number | null)[][], i: number) => lit(c[i][a - 1992]) && lit(c[i][b - 1992]);
    const rows = meta.units.map((u, i) => ({ i, name: u.n, ok: ok(C1, i) && ok(C2, i),
      x: growthExact(C1[i][a - 1992], C1[i][b - 1992]), y: growthExact(C2[i][a - 1992], C2[i][b - 1992]) }));
    const kept = rows.filter((r) => r.ok && r.x !== null && r.y !== null).map((r) => ({ ...r, lx: Math.log1p(r.x as number), ly: Math.log1p(r.y as number) }));
    return { rows: kept, nDark: rows.length - kept.length };
  }, [meta, data, v, win, ds]);

  const disagree = useMemo(() => {
    if (!meta || !data?.cv.data[v] || !data.cd.data[v]) return [];
    const j = year - 1992;
    const rv = ranks(data.cv.data[v].map((r) => r[j])).rank, rd = ranks(data.cd.data[v].map((r) => r[j])).rank; // tied values share the better rank
    return meta.units.map((u, i) => ({ i, u, a: rv[i], b: rd[i] }))
      .filter((r) => r.a !== null && r.b !== null).map((r) => ({ ...r, d: (r.b as number) - (r.a as number) }))
      .sort((p, q) => Math.abs(q.d) - Math.abs(p.d)).slice(0, 15);
  }, [meta, data, v, year]);

  if (!meta) return <Loading lang={lang} />;
  const common = meta.measures.filter((m) => (m.panels.includes(dv) || m.panels.includes('viirs-like')) && (m.panels.includes(dd) || m.panels.includes('dmsp-like')));
  const m = common.find((x) => x.id === v);
  const sc = scatter.rows.length ? spearman(scatter.rows.map((r) => r.lx), scatter.rows.map((r) => r.ly)) : null;
  const [wa, wb] = WINDOWS[Math.min(win, WINDOWS.length - 1)];
  const winLabel = (k: number) => `${WINDOWS[k][0]}→${WINDOWS[k][1]}`;
  const av = data ? normAgg(data.av) : null, ad = data ? normAgg(data.ad) : null;

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Compare the two series', 'Comparar las dos series')}
        lead={t('The two series measure light in different units, from different sensors and models, so their levels are never compared. What can be compared is how they rank municipalities and how much they say each one grew, within windows that stay inside one era in both series.',
          'Las dos series miden la luz en unidades distintas, con sensores y modelos distintos, así que sus niveles nunca se comparan. Lo comparable es cómo ordenan a los municipios y cuánto dicen que creció cada uno, en ventanas que quedan dentro de una sola era en ambas series.')}>
        <DatasetSwitch ds={ds} set={setDs} lang={lang} noSeries />
        <select class="ctl" value={v} onChange={(e) => { const x = (e.target as HTMLSelectElement).value; setV(x === meta.datasets[dv].measure ? '' : x); }} aria-label={t('Measure', 'Medida')}>
          {common.map((x) => <option value={x.id}>{x[lang].name}</option>)}
        </select>
      </PageHead>
      <p class="mb-4 text-[12.5px] text-ink-3"><span class="font-mono text-ink-2">{dv}</span> {t('against', 'frente a')} <span class="font-mono text-ink-2">{dd}</span>{m && !m.panels.includes(dv) ? ` · ${t('a series auxiliary, on the original scale', 'un auxiliar de la serie, en la escala original')}` : ''}</p>

      <div class="grid gap-4 md:grid-cols-3 mb-4">
        {[
          [t('Why they differ', 'Por qué difieren'), t('VIIRS-like is radiance at ~464 m, reconstructed from DMSP before 2012; DMSP-like is digital numbers at ~928 m, converted from VIIRS after 2013. Saturation, blooming and the models behind each era differ.', 'VIIRS-like es radiancia a ~464 m, reconstruida desde DMSP antes de 2012; DMSP-like son números digitales a ~928 m, convertidos desde VIIRS después de 2013. La saturación, el desborde de luz y los modelos de cada era difieren.')],
          [t('Agreement is partly built in', 'El acuerdo es en parte de construcción'), t('Before 2012 both series come from DMSP imagery; after 2014 both come from VIIRS. Where they agree there, it is partly by construction, not independent confirmation.', 'Antes de 2012 ambas series vienen de imágenes DMSP; después de 2014 ambas vienen de VIIRS. Donde coinciden en esos años, es en parte por construcción, no una confirmación independiente.')],
          [t('Common windows', 'Ventanas comunes'), isRH(ds)
            ? t('1993→2011 (era 1 in both) and 2014→2024 (era 2 in both): 2012 and 2013 sit in different eras in the two series. The reharmonized datasets remove the January 2017 step, so era 2 is not split. Units dark at either end are left out.', '1993→2011 (era 1 en ambas) y 2014→2024 (era 2 en ambas): 2012 y 2013 caen en eras distintas en cada serie. Los conjuntos rearmonizados quitan el salto de enero de 2017, así que la era 2 no se parte. Se excluyen las unidades oscuras en algún extremo.')
            : t('1993→2011 (DMSP era in both) and 2014→2024 (VIIRS era in both), also split at the January 2017 input step: 2014→2016 and 2017→2024. 2012 and 2013 sit in different eras in the two series. Units dark at either end are left out.', '1993→2011 (era DMSP en ambas) y 2014→2024 (era VIIRS en ambas), también partida en el cambio de insumo de enero de 2017: 2014→2016 y 2017→2024. 2012 y 2013 caen en eras distintas en cada serie. Se excluyen las unidades oscuras en algún extremo.')],
        ].map(([h, p]) => <div class="card p-5"><h2 class="text-[15px] font-semibold">{h}</h2><p class="mt-2 text-[13.5px] text-ink-2">{p}</p></div>)}
      </div>

      {!data ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('Do they rank municipalities alike?', '¿Ordenan igual a los municipios?')} sub={`${m?.[lang].name} · ${t('Spearman rank correlation by year, among units lit in both series', 'correlación de rangos de Spearman por año, entre unidades iluminadas en ambas series')}`}>
            <PlotBox label={t('Rank agreement by year', 'Concordancia de rangos por año')} height={260} deps={[v, lang, rho, ds]} build={(w) => {
              const pts = rho.filter((r) => r.rho !== null);
              if (!pts.length) return null;
              const era = (y: number) => (y <= 2011 ? 1 : y <= 2013 ? 2 : 3);
              return Plot.plot({ ...base(w, 260), marginLeft: 44, marginTop: 24, marginBottom: 28,
                x: { domain: [1991.5, 2024.5], tickFormat: 'd', label: null, tickSize: 0 },
                y: { domain: [Math.min(0.5, ...pts.map((r) => r.rho as number)) - 0.02, 1], grid: true, label: null, tickSize: 0 },
                marks: [
                  Plot.rect([{ x1: 1991.5, x2: 2011.5, t: t('both DMSP-based', 'ambas con base DMSP') }, { x1: 2013.5, x2: 2024.5, t: t('both VIIRS-based', 'ambas con base VIIRS') }], { x1: 'x1', x2: 'x2', fill: 'rgba(255,255,255,0.035)' }),
                  Plot.text([{ x: 2001.5, t: t('both from DMSP imagery', 'ambas desde imágenes DMSP') }, { x: 2019, t: t('both from VIIRS imagery', 'ambas desde imágenes VIIRS') }, { x: 2012.5, t: t('mixed', 'mixto') }], { x: 'x', text: 't', frameAnchor: 'top', dy: -16, fill: INK[3], fontSize: 10.5 }),
                  Plot.ruleX([ERAS['viirs-like'][0][1] + 0.5, ERAS['dmsp-like'][0][1] + 0.5], { stroke: 'rgba(242,247,246,.32)', ...(isRH(ds) ? { strokeDasharray: '5,3' } : {}) }),
                  ...(isRH(ds) ? [] : [Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' })]),
                  Plot.lineY(pts, { x: 'year', y: 'rho', z: (d: any) => era(d.year), stroke: INK[1], strokeWidth: 2 }),
                  Plot.dot(pts, { x: 'year', y: 'rho', r: 3, fill: INK[1] }),
                  Plot.tip(pts, Plot.pointerX({ x: 'year', y: 'rho', ...tipStyle, title: (d: any) => `${d.year}\nρ = ${fmt(d.rho, lang)} · n = ${d.n}` })),
                ] });
            }} />
            <PlotBox label={t('Units lit in both series, by year', 'Unidades iluminadas en ambas series, por año')} height={110} deps={[v, lang, rho]} build={(w) => {
              const pts = rho.filter((r) => r.n > 0);
              if (!pts.length) return null;
              return Plot.plot({ ...base(w, 110), marginLeft: 44, marginTop: 8, marginBottom: 22,
                x: { domain: [1991.5, 2024.5], tickFormat: 'd', label: null, tickSize: 0, ticks: [1992, 2000, 2008, 2016, 2024] },
                y: { domain: [0, 343], ticks: [0, 100, 200, 343], grid: true, label: null, tickSize: 0 },
                marks: [Plot.barY(pts, { x: 'year', y: 'n', fill: INK[3], fillOpacity: 0.5, insetLeft: 1, insetRight: 1 }),
                  Plot.tip(pts, Plot.pointerX({ x: 'year', y: 'n', ...tipStyle, title: (d: any) => `${d.year}: n = ${d.n}` }))] });
            }} />
            <p class="mt-1 text-[12px] text-ink-3">{t('Bars: the number of units lit in both series each year (n of the correlation). Before 2014 DMSP-like records many units as dark, so n is smaller and the correlation describes the brighter units only.', 'Barras: el número de unidades iluminadas en ambas series cada año (n de la correlación). Antes de 2014 DMSP-like registra muchas unidades como oscuras, así que n es menor y la correlación describe solo a las más brillantes.')}</p>
          </Card>

          <div class="grid gap-4 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)] items-start">
            <Card title={t('Do they agree on growth?', '¿Coinciden en el crecimiento?')} sub={`${m?.[lang].name} · ${winLabel(win)}`}>
              <div class="mt-3 seg flex-wrap" role="group">{WINDOWS.map((_, k) => <button aria-pressed={win === k} onClick={() => setWin(k)}>{winLabel(k)}</button>)}</div>
              <p class="mt-2 text-[13px] text-ink-2">{t('One dot per municipality: growth in VIIRS-like (across) against DMSP-like (up), on a log scale of the growth factor. The diagonal is perfect agreement.', 'Un punto por municipio: crecimiento en VIIRS-like (horizontal) frente a DMSP-like (vertical), en escala logarítmica del factor de crecimiento. La diagonal es acuerdo perfecto.')}
                {sc?.rho !== null && sc ? ` ρ = ${fmt(sc.rho, lang)}, n = ${sc.n}.` : ''}
                {scatter.nDark ? ' ' + t(`${scatter.nDark} units dark (zero) at either end in either series are left out: they have no growth to compare.`, `Se excluyen ${scatter.nDark} unidades oscuras (cero) en algún extremo en alguna serie: no tienen crecimiento que comparar.`) : ''}</p>
              {crossesStep(wa, wb, dv) && <p class="mt-1 text-[12.5px] text-sand">{t('This window crosses the January 2017 VIIRS input step in both series; 2014→2016 and 2017→2024 avoid it.', 'Esta ventana cruza el cambio de insumo VIIRS de enero de 2017 en ambas series; 2014→2016 y 2017→2024 lo evitan.')}</p>}
              <PlotBox label={t('Growth scatter', 'Dispersión del crecimiento')} height={380} deps={[v, win, sel, lang, scatter, ds]} build={(w) => {
                const lit = scatter.rows;
                if (!lit.length) return null;
                const abs = lit.flatMap((r) => [Math.abs(r.lx), Math.abs(r.ly)]).sort((a, b) => a - b);
                const ext = Math.max(0.2, abs[Math.floor((abs.length - 1) * 0.98)] * 1.05); // 98th percentile; the rest sit on the frame
                const tf = (x: number) => signedPct(Math.expm1(x), lang);
                const h = Math.min(380, w);
                return Plot.plot({ ...base(w, h), marginLeft: 52, marginBottom: 36, marginTop: 10,
                  x: { domain: [-ext, ext], label: 'VIIRS-like →', tickFormat: tf, ticks: 5, grid: true, tickSize: 0, clamp: true },
                  y: { domain: [-ext, ext], label: '↑ DMSP-like', tickFormat: tf, ticks: 5, grid: true, tickSize: 0, clamp: true },
                  marks: [
                    Plot.ruleX([0], { stroke: 'rgba(242,247,246,.25)' }), Plot.ruleY([0], { stroke: 'rgba(242,247,246,.25)' }),
                    Plot.line([[-ext, -ext], [ext, ext]], { stroke: 'rgba(242,247,246,.35)', strokeDasharray: '4,4' }),
                    Plot.dot(lit, { x: 'lx', y: 'ly', r: 3.2, fill: SERIES['dmsp-like'], fillOpacity: 0.55, stroke: SERIES['viirs-like'], strokeOpacity: 0.6, strokeWidth: 0.8 }),
                    Plot.dot(lit.filter((r) => r.i === sel), { x: 'lx', y: 'ly', r: 7, stroke: ACCENT, strokeWidth: 2.2, fill: 'none' }),
                    Plot.tip(lit, Plot.pointer({ x: 'lx', y: 'ly', ...tipStyle, title: (d: any) => `${d.name}\nVIIRS-like ${signedPct(d.x, lang)} · DMSP-like ${signedPct(d.y, lang)}` })),
                  ] });
              }} />
            </Card>
            <Card title={t('Bolivia, indexed', 'Bolivia, indexada')} sub={`${m?.[lang].name} · ${t('first year of each window = 100', 'primer año de cada ventana = 100')}`}>
              <PlotBox label={t('National trajectories indexed', 'Trayectorias nacionales indexadas')} height={300} deps={[v, win, lang, data, ds]} build={(w) => {
                const rows = (['viirs', 'dmsp'] as const).flatMap((d) => {
                  const s = (d === 'viirs' ? av! : ad!).nat[v]; if (!s) return [];
                  const b0 = s[wa - 1992]; if (!b0) return [];
                  return YEARS.filter((y) => y >= wa && y <= wb).map((y) => ({ d, y, v: ((s[y - 1992] ?? NaN) / b0) * 100 })).filter((r) => Number.isFinite(r.v));
                });
                if (!rows.length) return null;
                return Plot.plot({ ...base(w, 300), marginLeft: 44, marginRight: 80, marginBottom: 28,
                  x: { tickFormat: 'd', label: null, tickSize: 0, ticks: 5 }, y: { grid: true, label: null, tickSize: 0 },
                  marks: [Plot.ruleY([100], { stroke: 'rgba(242,247,246,.3)' }),
                    ...(['viirs', 'dmsp'] as const).map((d) => Plot.lineY(rows.filter((r) => r.d === d), { x: 'y', y: 'v', stroke: SERIES[d === 'viirs' ? 'viirs-like' : 'dmsp-like'], strokeWidth: 2, ...(d === 'dmsp' ? { strokeDasharray: '5,3' } : {}) })),
                    Plot.text(rows.filter((r) => r.y === wb), { x: 'y', y: 'v', text: (r: any) => (r.d === 'viirs' ? 'VIIRS-like' : 'DMSP-like'), dx: 6, textAnchor: 'start', fill: INK[1] }),
                    Plot.tip(rows, Plot.pointer({ x: 'y', y: 'v', ...tipStyle, title: (r: any) => `${r.d === 'viirs' ? 'VIIRS-like' : 'DMSP-like'} ${r.y}\n${fmt(r.v, lang)}` }))] });
              }} />
            </Card>
          </div>

          <Card title={t('Where they disagree most', 'Donde más discrepan')} sub={`${m?.[lang].name} · ${t('rank in', 'puesto en')} ${year}`}>
            <div class="mt-3"><YearSelect years={YEARS} y={year} set={setYear} lang={lang} /></div>
            <div class="mt-3 overflow-x-auto">
              <table class="w-full text-[13.5px] min-w-[560px]">
                <thead><tr><Th>{t('Municipality', 'Municipio')}</Th><Th right>VIIRS-like</Th><Th right>DMSP-like</Th><Th right>{t('Difference', 'Diferencia')}</Th></tr></thead>
                <tbody>{disagree.map((r) => (
                  <tr class={`border-t border-white/[.05] hover:bg-surface-2 cursor-pointer ${sel === r.i ? 'bg-surface-2' : ''}`} onClick={() => setSel(sel === r.i ? null : r.i)}>
                    <td class="py-1.5 px-2"><a class="hover:underline" href={link('municipality', lang, r.u.i)} onClick={(e) => e.stopPropagation()}>{r.u.n}</a></td>
                    <td class="py-1.5 px-2 text-right num">{r.a}</td><td class="py-1.5 px-2 text-right num">{r.b}</td>
                    <td class="py-1.5 px-2 text-right num text-ink-2">{r.d > 0 ? '+' : ''}{r.d}</td>
                  </tr>))}</tbody>
              </table>
            </div>
            <p class="mt-2 text-[12px] text-ink-3">{t('Rank 1 = brightest. Large gaps are usually dim, small or flaring units, where the sensors and models see the night most differently.', 'Puesto 1 = el más brillante. Las brechas grandes suelen ser unidades tenues, pequeñas o con quema de gas, donde los sensores y modelos ven la noche de forma más distinta.')}</p>
          </Card>
        </div>
      )}
    </div>
  );
}
