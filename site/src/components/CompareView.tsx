// Compare the two series: by rank and by growth inside common windows, never by level. The
// reharmonized panels (default) allow windows across the seam; the original ones only within an era.
import { useEffect, useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, MeasureSelect, YearSelect, Card, PageHead, Loading, growth, spearman, Th, EditionTabs, EditionNote, urlEdition, syncEdition } from './analysis';
import { YEARS, SEAM, STEP_2017, crossesStep, editionDS, type Edition } from '../lib/eras';
import { INK, SERIES, ACCENT } from '../lib/palette';
import { fmt, signedPct, type Lang } from '../lib/format';
import { link } from '../lib/links';
import type { Core, Agg } from '../lib/data';

type Files = { cv: Core; cd: Core; av: Agg; ad: Agg };
/** Original panels: windows inside one era in both series: 1993 (VIIRS-like 1992 is partial) to 2011, and 2014 to 2024. */
const WIN_ORIG: [number, number][] = [[1993, 2011], [2014, 2024], [2014, 2016], [2017, 2024]];
/** Reharmonized panels: one scale in each series, so windows may cross both seams. */
const WIN_RH: [number, number][] = [[1993, 2024], [1993, 2011], [2011, 2014], [2014, 2024]];
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;
const base = (w: number, h: number) => ({ width: w, height: h, style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' } });

export default function CompareView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [v, setV] = useState('ntl_pw_mean');
  const [ed, setEd] = useState<Edition>(urlEdition);
  useEffect(() => syncEdition(ed), [ed]);
  const [dv, dd] = editionDS(ed);
  const WINDOWS = ed === 'rh' ? WIN_RH : WIN_ORIG;
  const [win, setWin] = useState(0);
  useEffect(() => { setWin(ed === 'rh' ? 0 : 1); setSel(null); }, [ed]);
  useEffect(() => { if (meta && !meta.measures.some((x) => x.id === v && x.datasets.includes(dv) && x.datasets.includes(dd))) setV('ntl_pw_mean'); }, [meta, ed]);
  const [year, setYear] = useState(2024);
  const [sel, setSel] = useState<number | null>(null);
  const { data } = useFiles<Files>({ cv: `${dv}/core.json`, cd: `${dd}/core.json`, av: `${dv}/agg.json`, ad: `${dd}/agg.json` }, [ed]);

  const rho = useMemo(() => {
    if (!data?.cv.data[v] || !data.cd.data[v]) return [];
    return YEARS.map((y, j) => ({ year: y, ...spearman(data.cv.data[v].map((r) => r[j]), data.cd.data[v].map((r) => r[j])) }));
  }, [data, v]);

  const scatter = useMemo(() => {
    if (!meta || !data?.cv.data[v] || !data.cd.data[v]) return [];
    const [a, b] = WINDOWS[win];
    const ev = meta.datasets[dv].vars[v], edm = meta.datasets[dd].vars[v];
    const epsV = ev?.eps ?? ev?.eps_auto ?? 1e-6, epsD = edm?.eps ?? edm?.eps_auto ?? 1e-6;
    const dark = (c: (number | null)[][], i: number) => !c[i][a - 1992] && !c[i][b - 1992]; // zero (or missing) at both ends
    return meta.units.map((u, i) => ({ i, name: u.n, dark: dark(data.cv.data[v], i) || dark(data.cd.data[v], i),
      x: growth(data.cv.data[v][i][a - 1992], data.cv.data[v][i][b - 1992], epsV),
      y: growth(data.cd.data[v][i][a - 1992], data.cd.data[v][i][b - 1992], epsD) }))
      .filter((r) => r.x !== null && r.y !== null).map((r) => ({ ...r, lx: Math.log1p(r.x as number), ly: Math.log1p(r.y as number) }));
  }, [meta, data, v, win, ed]);

  const disagree = useMemo(() => {
    if (!meta || !data?.cv.data[v] || !data.cd.data[v]) return [];
    const j = year - 1992;
    const rank = (col: (number | null)[]) => { const o = col.map((x, i) => [x, i] as const).filter(([x]) => x !== null && Number.isFinite(x as number)).sort((p, q) => (q[0] as number) - (p[0] as number)); const r = new Map<number, number>(); o.forEach(([, i], k) => r.set(i, k + 1)); return r; };
    const rv = rank(data.cv.data[v].map((r) => r[j])), rd = rank(data.cd.data[v].map((r) => r[j]));
    return meta.units.map((u, i) => ({ i, u, a: rv.get(i) ?? null, b: rd.get(i) ?? null }))
      .filter((r) => r.a !== null && r.b !== null).map((r) => ({ ...r, d: (r.b as number) - (r.a as number) }))
      .sort((p, q) => Math.abs(q.d) - Math.abs(p.d)).slice(0, 15);
  }, [meta, data, v, year]);

  if (!meta) return <Loading lang={lang} />;
  const common = meta.measures.filter((m) => m.datasets.includes(dv) && m.datasets.includes(dd));
  const m = common.find((x) => x.id === v);
  const lit = scatter.filter((r) => !r.dark);
  const nDark = scatter.length - lit.length;
  const sc = lit.length ? spearman(lit.map((r) => r.lx), lit.map((r) => r.ly)) : null;
  const [wa, wb] = WINDOWS[win];
  const winLabel = (k: number) => `${WINDOWS[k][0]}→${WINDOWS[k][1]}`;

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Compare the two series', 'Comparar las dos series')}
        lead={t('The two series measure light in different units, from different sensors and models, so their levels are never compared. What can be compared is how they rank municipalities and how much they say each one grew, within windows that stay inside one era in both series.',
          'Las dos series miden la luz en unidades distintas, con sensores y modelos distintos, así que sus niveles nunca se comparan. Lo comparable es cómo ordenan a los municipios y cuánto dicen que creció cada uno, en ventanas que quedan dentro de una sola era en ambas series.')}>
        <MeasureSelect measures={meta.measures} ds={[dv, dd]} v={v} set={setV} lang={lang} />
      </PageHead>
      <div class="mb-4 flex flex-wrap items-end gap-x-4 gap-y-1.5"><EditionTabs ed={ed} set={setEd} lang={lang} /><EditionNote ed={ed} lang={lang} /></div>

      <div class="grid gap-4 md:grid-cols-3 mb-4">
        {[
          [t('Why they differ', 'Por qué difieren'), t('VIIRS-like is radiance at ~464 m, reconstructed from DMSP before 2012; DMSP-like is digital numbers at ~928 m, converted from VIIRS after 2013. Saturation, blooming and the models behind each era differ.', 'VIIRS-like es radiancia a ~464 m, reconstruida desde DMSP antes de 2012; DMSP-like son números digitales a ~928 m, convertidos desde VIIRS después de 2013. La saturación, el desborde de luz y los modelos de cada era difieren.')],
          [t('Agreement is partly built in', 'El acuerdo es en parte de construcción'), t('Before 2012 both series come from DMSP imagery; after 2014 both come from VIIRS. Where they agree there, it is partly by construction, not independent confirmation.', 'Antes de 2012 ambas series vienen de imágenes DMSP; después de 2014 ambas vienen de VIIRS. Donde coinciden en esos años, es en parte por construcción, no una confirmación independiente.')],
          ed === 'rh'
            ? [t('Common windows', 'Ventanas comunes'), t('Each reharmonized series is on one scale from 1992 to 2024, so a window may cross the seams (2011→2012 in VIIRS-like, 2013→2014 in DMSP-like). Units the source records as dark at either end have no growth and are left out.', 'Cada serie rearmonizada está en una sola escala de 1992 a 2024, así que una ventana puede cruzar las costuras (2011→2012 en VIIRS-like, 2013→2014 en DMSP-like). Las unidades que la fuente registra como oscuras en algún extremo no tienen crecimiento y se excluyen.')]
            : [t('Common windows', 'Ventanas comunes'), t('1993→2011 (DMSP era in both) and 2014→2024 (VIIRS era in both), also split at the January 2017 input step: 2014→2016 and 2017→2024. 2012 and 2013 sit in different eras in the two series.', '1993→2011 (era DMSP en ambas) y 2014→2024 (era VIIRS en ambas), también partida en el cambio de insumo de enero de 2017: 2014→2016 y 2017→2024. 2012 y 2013 caen en eras distintas en cada serie.')],
        ].map(([h, p]) => <div class="card p-5"><h2 class="text-[15px] font-semibold">{h}</h2><p class="mt-2 text-[13.5px] text-ink-2">{p}</p></div>)}
      </div>

      {!data ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <Card title={t('Do they rank municipalities alike?', '¿Ordenan igual a los municipios?')} sub={`${m?.[lang].name} · ${t('Spearman rank correlation by year', 'correlación de rangos de Spearman por año')}`}>
            <PlotBox label={t('Rank agreement by year', 'Concordancia de rangos por año')} height={260} deps={[v, lang, rho, ed]} build={(w) => {
              const pts = rho.filter((r) => r.rho !== null);
              if (!pts.length) return null;
              const era = (y: number) => (y <= 2011 ? 1 : y <= 2013 ? 2 : 3);
              return Plot.plot({ ...base(w, 260), marginLeft: 44, marginTop: 24, marginBottom: 28,
                x: { domain: [1991.5, 2024.5], tickFormat: 'd', label: null, tickSize: 0 },
                y: { domain: [Math.min(0.5, ...pts.map((r) => r.rho as number)) - 0.02, 1], grid: true, label: null, tickSize: 0 },
                marks: [
                  Plot.rect([{ x1: 1991.5, x2: 2011.5, t: t('both DMSP-based', 'ambas con base DMSP') }, { x1: 2013.5, x2: 2024.5, t: t('both VIIRS-based', 'ambas con base VIIRS') }], { x1: 'x1', x2: 'x2', fill: 'rgba(255,255,255,0.035)' }),
                  Plot.text([{ x: 2001.5, t: t('both from DMSP imagery', 'ambas desde imágenes DMSP') }, { x: 2019, t: t('both from VIIRS imagery', 'ambas desde imágenes VIIRS') }, { x: 2012.5, t: t('mixed', 'mixto') }], { x: 'x', text: 't', frameAnchor: 'top', dy: -16, fill: INK[3], fontSize: 10.5 }),
                  Plot.ruleX([SEAM.viirs[0] + 0.5, SEAM.dmsp[0] + 0.5], { stroke: 'rgba(242,247,246,.32)', ...(ed === 'rh' ? { strokeDasharray: '5,3' } : {}) }),
                  ...(ed === 'rh' ? [] : [Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' })]),
                  Plot.lineY(pts, { x: 'year', y: 'rho', z: (d: any) => (ed === 'rh' ? 1 : era(d.year)), stroke: INK[1], strokeWidth: 2 }),
                  Plot.dot(pts, { x: 'year', y: 'rho', r: 3, fill: INK[1] }),
                  Plot.tip(pts, Plot.pointerX({ x: 'year', y: 'rho', ...tipStyle, title: (d: any) => `${d.year}\nρ = ${fmt(d.rho, lang)} · n = ${d.n}` })),
                ] });
            }} />
          </Card>

          <div class="grid gap-4 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)] items-start">
            <Card title={t('Do they agree on growth?', '¿Coinciden en el crecimiento?')} sub={`${m?.[lang].name} · ${winLabel(win)}`}>
              <div class="mt-3 seg flex-wrap" role="group">{WINDOWS.map((_, k) => <button aria-pressed={win === k} onClick={() => setWin(k)}>{winLabel(k)}</button>)}</div>
              <p class="mt-2 text-[13px] text-ink-2">{t('One dot per municipality: growth in VIIRS-like (across) against DMSP-like (up), on a log scale of the growth factor. The diagonal is perfect agreement.', 'Un punto por municipio: crecimiento en VIIRS-like (horizontal) frente a DMSP-like (vertical), en escala logarítmica del factor de crecimiento. La diagonal es acuerdo perfecto.')}
                {sc?.rho !== null && sc ? ` ρ = ${fmt(sc.rho, lang)}, n = ${sc.n}.` : ''}
                {nDark ? ' ' + t(`${nDark} units dark at both ends in either series are left out: they have no growth to compare.`, `Se excluyen ${nDark} unidades sin luz en ambos extremos en alguna serie: no tienen crecimiento que comparar.`) : ''}</p>
              {crossesStep(wa, wb, dv) && <p class="mt-1 text-[12.5px] text-sand">{t('This window crosses the January 2017 VIIRS input step in both series; 2014→2016 and 2017→2024 avoid it.', 'Esta ventana cruza el cambio de insumo VIIRS de enero de 2017 en ambas series; 2014→2016 y 2017→2024 lo evitan.')}</p>}
              <PlotBox label={t('Growth scatter', 'Dispersión del crecimiento')} height={380} deps={[v, win, sel, lang, lit.length, scatter, ed]} build={(w) => {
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
                    Plot.dot(lit, { x: 'lx', y: 'ly', r: 3.2, fill: SERIES.dmsp, fillOpacity: 0.55, stroke: SERIES.viirs, strokeOpacity: 0.6, strokeWidth: 0.8 }),
                    Plot.dot(lit.filter((r) => r.i === sel), { x: 'lx', y: 'ly', r: 7, stroke: ACCENT, strokeWidth: 2.2, fill: 'none' }),
                    Plot.tip(lit, Plot.pointer({ x: 'lx', y: 'ly', ...tipStyle, title: (d: any) => `${d.name}\nVIIRS-like ${signedPct(d.x, lang)} · DMSP-like ${signedPct(d.y, lang)}` })),
                  ] });
              }} />
            </Card>
            <Card title={t('Bolivia, indexed', 'Bolivia, indexada')} sub={`${m?.[lang].name} · ${t('first year of each window = 100', 'primer año de cada ventana = 100')}`}>
              <PlotBox label={t('National trajectories indexed', 'Trayectorias nacionales indexadas')} height={300} deps={[v, win, lang, data, ed]} build={(w) => {
                const rows = (['viirs', 'dmsp'] as const).flatMap((d) => {
                  const s = (d === 'viirs' ? data.av : data.ad).nat[v]; if (!s) return [];
                  const b0 = s[wa - 1992]; if (!b0) return [];
                  return YEARS.filter((y) => y >= wa && y <= wb).map((y) => ({ d, y, v: ((s[y - 1992] ?? NaN) / b0) * 100 })).filter((r) => Number.isFinite(r.v));
                });
                if (!rows.length) return null;
                return Plot.plot({ ...base(w, 300), marginLeft: 44, marginRight: 80, marginBottom: 28,
                  x: { tickFormat: 'd', label: null, tickSize: 0, ticks: 5 }, y: { grid: true, label: null, tickSize: 0 },
                  marks: [Plot.ruleY([100], { stroke: 'rgba(242,247,246,.3)' }),
                    ...(['viirs', 'dmsp'] as const).map((d) => Plot.lineY(rows.filter((r) => r.d === d), { x: 'y', y: 'v', stroke: SERIES[d], strokeWidth: 2, ...(d === 'dmsp' ? { strokeDasharray: '5,3' } : {}) })),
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
