// Home, panels 5 and 6: the year's distribution and ranking of the dataset's measure, as the Explorer draws them
// (`rankBars`, `deptStrip`, the series colour), synced with the dashboard: the dataset switch, the timeline's year
// and the selected municipality, which a click on a bar or a dot changes everywhere.
import { useMemo } from 'preact/hooks';
import { PlotBox, rankBars, deptStrip, rowsHeight } from './charts';
import { ACCENT, SERIES } from '../lib/palette';
import { isPartial, seriesOf, weightOf, type DatasetId } from '../lib/eras';
import { fmt, int, type Lang } from '../lib/format';
import { t } from '../i18n/ui';
import type { Core, Meta } from '../lib/data';

type Props = { lang: Lang; ds: DatasetId; meta: Meta | null; C?: Core; year: number; unit: string; onUnit: (id: string) => void };
type Row = { id: string; name: string; sub: string; dept: string; v: number | null };
const box = 'rounded-3xl border border-white/[.08] bg-night p-4 sm:p-5 xl:h-[500px] flex flex-col';

/** The 343 units' values in one year of the dataset, in units.csv order. */
function useRows({ meta, C, ds, year }: Pick<Props, 'meta' | 'C' | 'ds' | 'year'>) {
  const V = meta?.datasets[ds].measure ?? '';
  return useMemo<Row[]>(() => {
    if (!meta || !C?.data[V]) return [];
    const dn = Object.fromEntries(meta.depts.map((d) => [d.code, d.name]));
    return meta.units.map((u, i) => ({ id: u.i, name: u.n, sub: dn[u.d], dept: dn[u.d], v: C.data[V][i][year - 1992] }));
  }, [meta, C, V, year]);
}
const loading = <div class="flex-1 min-h-[300px] animate-pulse bg-surface-1/40 rounded-2xl" />;
const partial = (ds: DatasetId, year: number, lang: Lang) => (isPartial(ds, year) ? ` · ${t(lang).badge.partial.toLowerCase()}` : '');

/** Panel 6: the ten brightest and the ten dimmest units in the year (ties keep units.csv order, as in the Explorer), in
 *  compact rows (16 px, 10.5 px names) so both lists fit the panel's 500 px. */
const N = 10, ROW = 16, FONT = 10.5;
export function TopBottomPanel(p: Props) {
  const { lang, ds, meta, year, unit, onUnit } = p;
  const es = lang === 'es';
  const rows = useRows(p);
  const sorted = useMemo(() => rows.filter((r) => r.v !== null && Number.isFinite(r.v)).sort((a, b) => (b.v as number) - (a.v as number)), [rows]);
  const top = sorted.slice(0, N), bottom = sorted.slice(-N).reverse();
  const dark = sorted.filter((r) => r.v === 0).length;
  const color = SERIES[seriesOf(ds)], u = meta?.units_text[seriesOf(ds)]?.bright_short;
  const list = (title: string, sub: string, rs: Row[]) => (
    <div>
      <div class="flex items-baseline justify-between gap-2"><span class="eyebrow">{title}</span><span class="text-[11.5px] text-ink-3 num">{sub}</span></div>
      <PlotBox label={`${title}, ${year}`} height={rowsHeight(N, ROW)} deps={[rs, unit, lang, color]}
        build={(w) => rankBars({ rows: rs, color, width: w, lang, unit: u, selected: unit, onPick: onUnit, rowH: ROW, fontSize: FONT })} />
    </div>
  );
  return (
    <div class={`${box} gap-2`}>
      {!sorted.length ? loading : (
        <>
          {list(es ? `Los ${N} más brillantes` : `Top ${N}`, `${year}${partial(ds, year, lang)}`, top)}
          {list(es ? `Los ${N} menos brillantes` : `Bottom ${N}`, es ? 'el más tenue primero' : 'dimmest first', bottom)}
          <p class="mt-auto text-[12px] text-ink-3 min-h-[18px]">{dark === 0 ? '' : es
            ? `${int(dark, lang)} de las ${sorted.length} unidades registran 0 (oscuridad observada) en ${year}${dark > N ? `; los ${N} últimos están entre ellas, en el orden de la lista de unidades` : ''}.`
            : `${int(dark, lang)} of the ${sorted.length} units record 0 (observed dark) in ${year}${dark > N ? `; the bottom ${N} are among them, in the order of the unit list` : ''}.`}</p>
        </>
      )}
    </div>
  );
}

/** Panel 6's legend row: the selected unit's rank in the year (1 + the units with a higher value). */
export function RankLine(p: Props) {
  const { lang, ds, year, unit } = p;
  const es = lang === 'es';
  const rows = useRows(p);
  const ok = rows.filter((r) => r.v !== null && Number.isFinite(r.v));
  const me = ok.find((r) => r.id === unit);
  if (!me) return null;
  const rank = 1 + ok.filter((r) => (r.v as number) > (me.v as number)).length, ties = ok.filter((r) => r.v === me.v).length;
  const tie = ties > 1 ? (es ? ` (empatado con ${ties - 1})` : ` (tied with ${ties - 1})`) : '';
  return (
    <p class="mt-2 text-[12px] text-ink-2"><span class="text-ink-3">{es ? 'Seleccionado:' : 'Selected:'}</span> {me.name} · <span class="num">{es
      ? `puesto ${rank} de ${ok.length}${tie} en ${year} · ${fmt(me.v, lang)} ${p.meta?.units_text[seriesOf(ds)]?.bright_short ?? ''}`
      : `rank ${rank} of ${ok.length}${tie} in ${year} · ${fmt(me.v, lang)} ${p.meta?.units_text[seriesOf(ds)]?.bright_short ?? ''}`}</span></p>
  );
}

/** Panel 5: one dot per unit by department with a semi-transparent box plot over each department's dots, the selected
 *  unit ringed. The axis is fixed for the dataset (all 33 years), so the dots and the boxes move while the years play
 *  and the axis stays still. */
export function StripPanel(p: Props & { log: boolean; onLog: (log: boolean) => void }) {
  const { lang, ds, meta, C, year, unit, onUnit, log, onLog: setLog } = p;
  const es = lang === 'es';
  const rows = useRows(p);
  const V = meta?.datasets[ds].measure ?? '';
  const range = useMemo(() => { // the smallest positive and the largest value of the dataset's measure, 1992–2024
    let lo = Infinity, hi = 0;
    for (const r of C?.data[V] ?? []) for (const v of r) if (v !== null && Number.isFinite(v)) { if (v > 0 && v < lo) lo = v; if (v > hi) hi = v; }
    return hi > 0 ? { lo, hi } : null;
  }, [C, V]);
  const pw = weightOf(ds) === 'pw';
  const depts = meta?.depts.map((d) => d.name) ?? [];
  return (
    <div class={box}>
      {!rows.length || !range ? loading : (
        <>
          <div class="flex items-center justify-between gap-2">
            <span class="text-[11.5px] text-ink-3">{pw ? (es ? 'Brillo donde vive la gente' : 'Brightness where people live') : (es ? 'Luz media sobre la tierra' : 'Mean light over land')} · <span class="num">{year}{partial(ds, year, lang)}</span></span>
            <div class="seg !p-[2px] text-[11.5px]" role="group" aria-label={es ? 'Escala' : 'Scale'}>
              <button aria-pressed={!log} onClick={() => setLog(false)}>{es ? 'Lineal' : 'Linear'}</button><button aria-pressed={log} onClick={() => setLog(true)}>Log</button></div>
          </div>
          <div class="mt-1 flex-1 min-h-0">
            <PlotBox label={es ? `Cada municipio por departamento, ${year}` : `Every municipality by department, ${year}`} height={400}
              deps={[rows, unit, log, lang, range, ds]}
              build={(w) => deptStrip({ rows, depts, color: SERIES[seriesOf(ds)], log, width: w, height: 400, lang, unit: meta!.units_text[seriesOf(ds)]?.bright_short,
                selected: unit, onPick: onUnit, domain: log ? [range.lo / 1.2, range.hi * 1.2] : [0, range.hi * 1.02], box: true })} />
          </div>
        </>
      )}
    </div>
  );
}

/** Panel 5's legend row: the marks, and the units a log scale cannot show. */
export function StripLegend(p: Props & { log: boolean }) {
  const es = p.lang === 'es';
  const rows = useRows(p);
  const zeros = rows.filter((r) => r.v === 0).length;
  const color = SERIES[seriesOf(p.ds)];
  return (
    <div class="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-[12px] text-ink-2">
      <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style={{ background: color, opacity: 0.6 }} />{es ? 'un municipio' : 'a municipality'}</span>
      <span class="inline-flex items-center gap-1.5"><span class="relative w-6 h-3"><span class="absolute left-0 right-0 top-1/2 h-px bg-ink/55" />
        <span class="absolute left-1 right-1 top-0 bottom-0 rounded-[2px] border border-ink/60" style={{ background: 'rgba(242,247,246,.1)' }} /><span class="absolute left-1/2 -top-0.5 -bottom-0.5 w-[2px] bg-ink" /></span>
        {es ? 'caja: el 50 % central y la mediana; bigotes: hasta 1,5 × el rango intercuartílico' : 'box: the middle 50 % and the median; whiskers: to 1.5 × the interquartile range'}</span>
      <span class="inline-flex items-center gap-1.5"><span class="w-3 h-3 rounded-full border-2" style={{ borderColor: ACCENT }} />{es ? 'seleccionado' : 'selected'}</span>
      {p.log && zeros > 0 && <span class="text-ink-3">{es ? `En escala log no se muestran las ${int(zeros, p.lang)} unidades en 0.` : `The log scale cannot show the ${int(zeros, p.lang)} units at 0.`}</span>}
    </div>
  );
}
