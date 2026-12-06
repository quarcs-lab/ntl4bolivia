// Monthly (2.1): the two monthly VIIRS-like datasets, April 1992 – December 2024. A map of any month; the selection's
// monthly series (a municipality, a department or Bolivia) with the annual dataset's value of each year behind it,
// the seam (2012-03 | 2012-04) and the January 2017 step; its flagged months; its typical month in each era; and every
// month as a year × month grid. Change is read within one era, as everywhere on the site; the monthly datasets are not
// evaluated against benchmarks (only amendment 2's seam check ran on them).
import { useEffect, useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import MapView from './MapView';
import { PlotBox } from './charts';
import { Card, Loading, PageHead, tr, useFiles, useMeta } from './analysis';
import { seqScale, type ClassScale } from '../lib/scales';
import { ACCENT, DARK0, INK, NIGHT, SERIES } from '../lib/palette';
import { fmt, int, type Lang } from '../lib/format';
import { asset, link } from '../lib/links';
import { statPath, type AggFile, type StatFile } from '../lib/data';
import { GROUP_LABEL, changeExact, changeKind, fmtChange, fmtStat, groupOf, unitOf, type Group } from '../lib/statistics';
import type { StatId } from '../lib/eras';
import {
  DEFAULT_MDS, MONTHLY, PERIODS, SEAM_M, STEP_M, T_SEAM, T_STEP, VIIRS_2012, annualOf, eraOfP, isMRH, isMonthly, loadMonthlyMeta, mBounds,
  mStatPath, monthName, monthOf, periodIndex, periodLabel, seasonal, tOf, yearOf,
  type MAggFile, type MFlagsFile, type MLinkFile, type MStatFile, type MonthlyId, type MonthlyMeta,
} from '../lib/periods';

type Files = { x: MStatFile; agg: MAggFile; flags: MFlagsFile; link: MLinkFile | null; topo: any; ann: StatFile | null; annAgg: AggFile | null };
const ERA_C = { 1: '#338ced', 2: '#d28e05' } as const; // validated with the COMPARE set on the card surface (DESIGN.md §6)
const SHARE_C = { obs: '#338ced', fire: '#dc4a63' } as const;
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;
const DEFAULT_P = PERIODS[PERIODS.length - 1];
const ZONES = ['BO', '1', '2', '3', '4', '5', '6', '7', '8', '9'];

/** The state in the URL: ?ds=&stat=&p=&u= (a municipality's INE code) &z= (a department's code or BO); defaults left out. */
function fromUrl() {
  const q = typeof location === 'undefined' ? new URLSearchParams() : new URLSearchParams(location.search);
  const ds = q.get('ds'), stat = q.get('stat'), p = q.get('p'), u = q.get('u'), z = q.get('z');
  return { ds: isMonthly(ds) ? ds : DEFAULT_MDS, stat: stat && /^[a-z0-9_]+$/.test(stat) ? stat : 'ntl_mean', p: p && PERIODS.includes(p) ? p : DEFAULT_P,
    u: u && /^\d{6}$/.test(u) ? u : null, z: z && ZONES.includes(z) ? z : 'BO' };
}
function toUrl(s: { ds: MonthlyId; stat: StatId; p: string; u: string | null; z: string }) {
  if (typeof history === 'undefined') return;
  const url = new URL(location.href);
  const set = (k: string, v: string | null, dflt: string | null) => (v === null || v === dflt ? url.searchParams.delete(k) : url.searchParams.set(k, v));
  set('ds', s.ds, DEFAULT_MDS); set('stat', s.stat, 'ntl_mean'); set('p', s.p, DEFAULT_P); set('u', s.u, null); set('z', s.z, 'BO');
  if (url.href !== location.href) history.replaceState(history.state, '', url);
}

/** Click selects a month; a mouse press does not make Plot's tip sticky. */
function pickOnClick(p: Element, pick: (v: any) => void) {
  p.addEventListener('pointerdown', (e) => { if ((e as PointerEvent).pointerType === 'mouse') e.stopImmediatePropagation(); }, { capture: true });
  p.addEventListener('click', () => { const v = (p as any).value; if (v) pick(v); });
  (p as any).style.cursor = 'pointer';
}

export default function MonthlyView({ lang }: { lang: Lang }) {
  const t = tr(lang), es = lang === 'es';
  const meta = useMeta();
  const [MM, setMM] = useState<MonthlyMeta | null>(null);
  useEffect(() => { loadMonthlyMeta().then(setMM).catch(() => {}); }, []);
  const [st, setSt] = useState(fromUrl);
  const { ds, stat, p, u, z } = st;
  const set = (x: Partial<typeof st>) => setSt((o) => ({ ...o, ...x }));
  useEffect(() => { toUrl(st); }, [st]);
  // a statistic the dataset lacks becomes its family's headline (the reharmonized dataset carries 9 of the 14)
  useEffect(() => {
    if (!MM || !meta) return;
    if (!MM.datasets[ds].stats.includes(stat)) set({ stat: meta.stats[stat]?.family === 'pw' ? 'ntl_pw' : 'ntl_mean' });
  }, [MM, meta, ds]);
  const [playing, setPlaying] = useState(false);
  const j = periodIndex(p);
  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => setSt((o) => {
      const k = periodIndex(o.p);
      if (k >= PERIODS.length - 1) { setPlaying(false); return o; }
      return { ...o, p: PERIODS[k + 1] };
    }), 320);
    return () => clearInterval(id);
  }, [playing]);

  const annual = annualOf(ds);
  const annHas = !!meta && meta.datasets[annual].stats.includes(stat);
  const ok = !!MM && MM.datasets[ds].stats.includes(stat);
  const { data } = useFiles<Files>({
    x: ok ? mStatPath(ds, stat) : null, agg: `ds/${ds}/agg.json`, flags: `ds/${ds}/flags.json`, link: isMRH(ds) ? `ds/${ds}/link.json` : null,
    topo: 'geo.topojson', ann: ok && annHas ? statPath(annual, stat) : null, annAgg: ok && annHas ? `ds/${annual}/agg.json` : null,
  } as any, [ds, stat, ok, annHas]);

  const scale: ClassScale | null = useMemo(() => {
    if (!MM || !meta) return null;
    const vm = MM.datasets[ds].vars[stat];
    if (!vm) return null;
    const kind = meta.stats[stat]?.scale === 'linear' ? 'linear' : 'log';
    const eps = vm.eps ?? vm.eps_auto ?? 1e-3;
    return seqScale(kind, eps, kind === 'linear' ? Math.min(vm.p995 ?? vm.max ?? 1, vm.max ?? 1) || 1 : (vm.p995 ?? vm.max ?? 1), kind === 'log' ? vm.p005 ?? 0 : 0,
      undefined, kind === 'linear' ? vm.q9 : null);
  }, [MM, meta, ds, stat]);

  if (!meta || !MM) return <Loading lang={lang} />;
  const D = MM.datasets[ds];
  const ui = meta.units.findIndex((x) => x.i === u);
  const unit = ui >= 0 ? meta.units[ui] : null;
  const deptName = (code: string) => meta.depts.find((d) => String(d.code) === code)?.name ?? code;
  const selName = unit ? unit.n : z === 'BO' ? 'Bolivia' : deptName(z);
  const st0 = meta.stats[stat];
  const ratio = changeKind(meta, stat) === 'ratio';
  const log = st0?.scale !== 'linear';
  const fv = (v: number | null | undefined) => fmtStat(meta, annual, stat, v, lang);
  const sname = st0?.[lang].name ?? stat;

  // the selection's monthly values, 95 % bounds (reharmonized, era 1) and annual values
  const sel = (() => {
    if (!data || !data.x) return null;
    let vals: (number | null)[] = [], lo: (number | null)[] | null = null, hi: (number | null)[] | null = null, ann: (number | null)[] | null = null;
    if (unit) {
      vals = data.x.data[ui];
      if (data.link && st0?.rh && st0.kind !== 'size') [lo, hi] = mBounds(vals, data.link[st0.family].sd[ui]);
      ann = data.ann?.data[ui] ?? null;
    } else {
      vals = data.agg.v[stat]?.[z] ?? [];
      lo = data.agg.lo?.[stat]?.[z] ?? null; hi = data.agg.hi?.[stat]?.[z] ?? null;
      ann = (data.annAgg?.v as any)?.[stat]?.[z] ?? null;
    }
    return { vals, lo, hi, ann };
  })();

  const colors: Record<string, string> = {};
  const undef = new Set<string>();
  if (data?.x && scale) meta.units.forEach((x, i) => { const v = data.x.data[i]?.[j]; if (v === null || v === undefined) undef.add(x.i); colors[x.i] = scale.colorOf(v); });
  const flagsAt = (i: number, k: number) => (data ? MM.flags.filter((f) => data.flags.units[f]?.[i]?.includes(k)) : []);
  const FLAG: Record<string, [string, string]> = {
    flag_obs_gap: [t('No clear-sky observation', 'Sin observación despejada'), t('More than a tenth of the unit’s usual light fell on pixels that VIIRS did not see under clear sky that month; the source records them as 0, so the month reads darker than it was.', 'Más de una décima parte de la luz habitual de la unidad cayó en píxeles que VIIRS no vio con cielo despejado ese mes; la fuente los registra como 0, así que el mes se lee más oscuro de lo que fue.')],
    flag_fire: [t('Fire', 'Incendio'), t('More than a tenth of the month’s light fell on pixels with an active fire (NASA FIRMS): that light may be burning, not settlement.', 'Más de una décima parte de la luz del mes cayó en píxeles con un incendio activo (NASA FIRMS): esa luz puede ser fuego, no asentamientos.')],
    flag_repeat_months: [t('Repeated months', 'Meses repetidos'), t('A reconstructed month whose image of the unit repeats another month of the same year exactly: its change from that month is not observed.', 'Un mes reconstruido cuya imagen de la unidad repite exactamente otro mes del mismo año: su cambio respecto de ese mes no se observa.')],
    flag_viirs_2012: [t('First VIIRS months', 'Primeros meses VIIRS'), t('April–December 2012: the first VIIRS months sit low in the source.', 'Abril–diciembre de 2012: los primeros meses VIIRS están bajos en la fuente.')],
  };
  const rhAll = MM.datasets['viirs-like-monthly-reharmonized'].stats;
  const groups = new Map<Group, StatId[]>();
  for (const s of MM.menu) { const g = groupOf(meta.stats[s]); groups.set(g, [...(groups.get(g) ?? []), s]); }
  const pickStat = (s: StatId) => set(D.stats.includes(s) ? { stat: s } : { stat: s, ds: 'viirs-like-monthly-original' });

  // the month's context, in a few chips
  const chips: string[] = [eraOfP(p) === 1 ? t('Era 1: reconstructed from DMSP', 'Era 1: reconstruida desde DMSP') : t('Era 2: VIIRS', 'Era 2: VIIRS')];
  if (p >= VIIRS_2012[0] && p <= VIIRS_2012[1]) chips.push(t('First VIIRS months: they sit low', 'Primeros meses VIIRS: están bajos'));
  if (p === SEAM_M[1]) chips.push(t('First month after the seam', 'Primer mes tras la costura'));
  if (p === STEP_M) chips.push(t('January 2017: VIIRS input step', 'Enero de 2017: cambio de insumo VIIRS'));

  // the selection's read-outs at the month
  const v = sel?.vals[j] ?? null;
  const jy = j - 12, sameEra = jy >= 0 && eraOfP(PERIODS[jy]) === eraOfP(p);
  const yoy = sameEra && sel ? changeExact(meta, stat, sel.vals[jy], v) : null;
  const rank = unit && data?.x && v !== null ? 1 + meta.units.filter((_, i) => (data.x.data[i][j] ?? -Infinity) > (v as number)).length : null;
  const top = data?.x ? meta.units.map((x, i) => ({ i, n: x.n, d: x.d, v: data.x.data[i][j] })).filter((r) => r.v !== null).sort((a, b) => (b.v as number) - (a.v as number)).slice(0, 10) : [];
  const unitFlags = unit && data ? flagsAt(ui, j) : [];

  return (
    <div>
      <PageHead eyebrow={t('Analyze · new in 2.1', 'Analizar · nuevo en 2.1')} title={t('Monthly night lights: seasons and short shocks', 'Luces nocturnas mensuales: estaciones y choques breves')}
        lead={<>{t('Every month from April 1992 to December 2024 for Bolivia’s 343 municipalities, from Cheng et al.’s monthly VIIRS-like series: what yearly data cannot show, such as the dry and rainy seasons, the 2019 crisis, the 2020 lockdown or the fuel shortages of 2023–24. As in the annual datasets, the source changes in 2012 (between March and April), and change is read within one era. The monthly datasets are not evaluated against benchmarks; read their ',
          'Cada mes de abril de 1992 a diciembre de 2024 para los 343 municipios de Bolivia, desde la serie mensual VIIRS-like de Cheng et al.: lo que los datos anuales no pueden mostrar, como las estaciones seca y lluviosa, la crisis de 2019, la cuarentena de 2020 o la escasez de combustible de 2023–24. Como en los conjuntos anuales, la fuente cambia en 2012 (entre marzo y abril) y el cambio se lee dentro de una era. Los conjuntos mensuales no se evalúan contra referencias; lea sus ')}
          <a class="text-sand hover:underline" href={link('docs', lang, `${ds}/quality`)}>{t('limitations', 'limitaciones')}</a>.</>}>
        <div class="seg" role="group" aria-label={t('Dataset', 'Conjunto de datos')}>
          {MONTHLY.map((d) => <button aria-pressed={ds === d} onClick={() => set({ ds: d })}>{isMRH(d) ? t('Reharmonized', 'Rearmonizado') : t('Original', 'Original')}</button>)}
        </div>
        <select class="ctl max-w-[19rem]" value={stat} onChange={(e) => pickStat((e.target as HTMLSelectElement).value)} aria-label={t('Statistic', 'Estadístico')}>
          {[...groups.entries()].map(([g, ss]) => (
            <optgroup label={GROUP_LABEL[lang][g]}>
              {ss.map((s) => <option value={s}>{meta.stats[s]?.[lang].name ?? s}{isMRH(ds) && !rhAll.includes(s) ? ` · ${t('original only', 'solo original')}` : ''}{s === 'ntl_mean' || s === 'ntl_pw' ? ' ★' : ''}</option>)}
            </optgroup>
          ))}
        </select>
        <a class="chip !text-[12px] font-mono hover:!text-ink" href={link('data', lang, ds)}>{ds}</a>
      </PageHead>
      <p class={`-mt-2 mb-4 text-[12.5px] max-w-[110ch] ${isMRH(ds) ? 'text-ink-3' : 'text-sand'}`}>
        {isMRH(ds)
          ? t('Reharmonized: era 1 is put on era 2’s scale unit by unit, with links re-fitted on the monthly images; before the seam each value carries a 95 % interval. The January 2017 step is reduced, not removed, and the seam check still fails in the middle fifths: read change within one era.',
            'Rearmonizado: la era 1 se lleva a la escala de la era 2 unidad por unidad, con enlaces reajustados sobre las imágenes mensuales; antes de la costura cada valor lleva un intervalo de 95 %. El cambio de enero de 2017 se reduce, no se elimina, y la prueba de la costura aún falla en los quintos intermedios: lea el cambio dentro de una era.')
          : t('Original: the source’s values. Its two eras do not match (amendment 2’s seam check fails), so change is read within one era.',
            'Original: los valores de la fuente. Sus dos eras no coinciden (la prueba de costura de la enmienda 2 falla), así que el cambio se lee dentro de una era.')}{' '}
        <a class="underline hover:text-ink" href={link('evaluation', lang) + '#monthly'}>{t('The seam check', 'La prueba de la costura')}</a>
      </p>

      {/* the month */}
      <div class="card px-4 py-3 mb-4 flex flex-wrap items-center gap-x-4 gap-y-2">
        <div class="flex items-center gap-1.5">
          <button class="btn !px-2.5 !py-1" aria-label={t('Previous month', 'Mes anterior')} disabled={j <= 0} onClick={() => set({ p: PERIODS[Math.max(0, j - 1)] })}>‹</button>
          <button class="btn !px-3 !py-1 min-w-[84px]" onClick={() => { if (!playing && j >= PERIODS.length - 1) set({ p: PERIODS[0] }); setPlaying(!playing); }}>{playing ? t('Pause', 'Pausa') : t('Play', 'Reproducir')}</button>
          <button class="btn !px-2.5 !py-1" aria-label={t('Next month', 'Mes siguiente')} disabled={j >= PERIODS.length - 1} onClick={() => set({ p: PERIODS[Math.min(PERIODS.length - 1, j + 1)] })}>›</button>
        </div>
        <label class="inline-flex items-center gap-2 text-[13px] text-ink-2">{t('Year', 'Año')}
          <select class="ctl" value={yearOf(p)} onChange={(e) => { const y = +(e.target as HTMLSelectElement).value; const m = Math.max(monthOf(p), y === 1992 ? 4 : 1); set({ p: `${y}-${String(m).padStart(2, '0')}` }); }}>
            {MM.years.map((y) => <option value={y}>{y}</option>)}</select></label>
        <label class="inline-flex items-center gap-2 text-[13px] text-ink-2">{t('Month', 'Mes')}
          <select class="ctl" value={monthOf(p)} onChange={(e) => set({ p: `${yearOf(p)}-${String((e.target as HTMLSelectElement).value).padStart(2, '0')}` })}>
            {Array.from({ length: 12 }, (_, k) => k + 1).filter((m) => yearOf(p) > 1992 || m >= 4).map((m) => <option value={m}>{monthName(m, lang)}</option>)}</select></label>
        <input type="range" class="flex-1 min-w-[180px] accent-[#dc4a63]" min={0} max={PERIODS.length - 1} value={j} aria-label={t('Month', 'Mes')}
          aria-valuetext={periodLabel(p, lang)} onInput={(e) => set({ p: PERIODS[+(e.target as HTMLInputElement).value] })} />
        <div class="w-full flex flex-wrap items-center gap-2">
          <span class="text-[18px] font-semibold num">{periodLabel(p, lang)}</span>
          {chips.map((c) => <span class="chip !text-[11.5px]">{c}</span>)}
        </div>
      </div>

      {!data || !data.x || !scale || !sel ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          <div class="grid gap-4 lg:grid-cols-[minmax(0,1fr)_380px]">
            <div class="card overflow-hidden min-w-0">
              <div class="relative h-[420px] sm:h-[540px]">
                <MapView topo={data.topo} level="mun" colors={colors} undef={undef} selected={unit?.i ?? null} onPick={(id) => set({ u: id })}
                  fallbackLabel={t('Simplified map (WebGL unavailable)', 'Mapa simplificado (WebGL no disponible)')} ariaLabel={t(`Map of ${sname}, ${periodLabel(p, 'en')}`, `Mapa de ${sname}, ${periodLabel(p, 'es')}`)} />
                <MapLegend lang={lang} scale={scale} title={sname} unit={unitOf(meta, annual, stat, lang)} share={st0?.unit === 'share'} />
              </div>
            </div>
            <Card title={selName} sub={periodLabel(p, lang, true)}>
              <div class="mt-2 flex flex-wrap items-center gap-2">
                <select class="ctl" value={unit ? '' : z} onChange={(e) => set({ z: (e.target as HTMLSelectElement).value, u: null })} aria-label={t('Bolivia or a department', 'Bolivia o un departamento')}>
                  {unit && <option value="">{t('A municipality (map)', 'Un municipio (mapa)')}</option>}
                  <option value="BO">Bolivia</option>
                  {meta.depts.map((d) => <option value={String(d.code)}>{d.name}</option>)}
                </select>
                {unit && <a class="btn !py-1 !px-2.5 text-[12.5px]" href={link('municipality', lang, unit.i)}>{t('Annual profile', 'Perfil anual')} →</a>}
              </div>
              <dl class="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-[13.5px]">
                <dt class="text-ink-3">{sname}</dt><dd class="num text-right text-[16px] font-semibold">{fv(v)}</dd>
                {isMRH(ds) && sel.lo && sel.hi && eraOfP(p) === 1 && sel.lo[j] !== null && <><dt class="text-ink-3">{unit ? t('95 % interval', 'Intervalo de 95 %') : t('Envelope', 'Envolvente')}</dt>
                  <dd class="num text-right text-ink-2">{fv(sel.lo[j])} – {fv(sel.hi[j])}</dd></>}
                <dt class="text-ink-3">{t(`Same month, ${yearOf(p) - 1}`, `Mismo mes, ${yearOf(p) - 1}`)}</dt>
                <dd class="num text-right text-ink-2">{sameEra ? fmtChange(meta, stat, yoy, lang) : <span title={t('Across the seam: not read', 'A través de la costura: no se lee')}>{t('across the seam', 'cruza la costura')}</span>}</dd>
                {rank !== null && <><dt class="text-ink-3">{t('Rank this month', 'Posición este mes')}</dt><dd class="num text-right text-ink-2">{rank} {t('of', 'de')} 343</dd></>}
              </dl>
              {unitFlags.length > 0 && <ul class="mt-3 grid gap-1 text-[12.5px] text-sand">{unitFlags.map((f) => <li title={FLAG[f]?.[1]}>⚑ {FLAG[f]?.[0] ?? f}</li>)}</ul>}
              <h3 class="mt-4 text-[13px] font-semibold text-ink-2">{t('Brightest this month', 'Más brillantes este mes')}</h3>
              <ol class="mt-1 grid gap-0.5 text-[13px]">
                {top.map((r, k) => (
                  <li><button class={`w-full flex items-center gap-2 px-2 py-1 rounded-lg text-left hover:bg-surface-2 ${r.i === ui ? 'bg-surface-2' : ''}`} onClick={() => set({ u: meta.units[r.i].i })}>
                    <span class="num text-ink-3 w-5">{k + 1}</span><span class="flex-1 min-w-0 truncate">{r.n}</span><span class="num text-ink-2">{fv(r.v)}</span>
                  </button></li>
                ))}
              </ol>
            </Card>
          </div>

          <Card title={t(`${selName}: every month`, `${selName}: cada mes`)} sub={sname}>
            <SeriesChart lang={lang} ds={ds} vals={sel.vals} lo={sel.lo} hi={sel.hi} ann={sel.ann} bands={unit ? data.x.bands : null} log={log} p={p}
              fv={fv} name={selName} pick={(q) => set({ p: q })} annual={annual} />
            <div class="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
              <span class="inline-flex items-center gap-1.5"><span class="w-5 h-[2px]" style={{ background: SERIES['viirs-like'] }} />{t('monthly value', 'valor mensual')}</span>
              {sel.ann && <span class="inline-flex items-center gap-1.5"><span class="w-5 h-[2px]" style={{ background: INK[1], opacity: 0.75 }} />{t(`the year’s value in ${annual}`, `el valor del año en ${annual}`)}</span>}
              {unit && <span class="inline-flex items-center gap-1.5"><span class="w-5 h-3 rounded-sm" style={{ background: INK[3], opacity: 0.25 }} />{t('middle 50 % and 80 % of municipalities', '50 % y 80 % centrales de los municipios')}</span>}
              {isMRH(ds) && sel.lo && <span class="inline-flex items-center gap-1.5"><span class="w-5 h-3 rounded-sm" style={{ background: SERIES['viirs-like'], opacity: 0.25 }} />{unit ? t('95 % interval of the link (era 1)', 'intervalo de 95 % del enlace (era 1)') : t('envelope: every unit at the end of its 95 % interval', 'envolvente: cada unidad en el extremo de su intervalo de 95 %')}</span>}
              <span class="text-ink-3">{t('Click a month to map it. The line breaks at the seam; the dotted rule is the January 2017 step', 'Haga clic en un mes para mapearlo. La línea se corta en la costura; la regla punteada es el cambio de enero de 2017')}{log ? t('; log scale, dark months drop out', '; escala log, los meses oscuros no se dibujan') : ''}.</span>
            </div>
            {unit
              ? <FlagStrip lang={lang} flags={MM.flags} idx={MM.flags.map((f) => data.flags.units[f]?.[ui] ?? [])} names={FLAG} p={p} pick={(q) => set({ p: q })} />
              : <ShareChart lang={lang} obs={data.agg.shares?.obs_none_light_share?.[z] ?? null} fire={data.agg.shares?.fire_light_share?.[z] ?? null} p={p} pick={(q) => set({ p: q })} />}
          </Card>

          <div class="grid gap-4 lg:grid-cols-2">
            <Card title={t('The typical month, by era', 'El mes típico, por era')} sub={selName}>
              <p class="mt-1 text-[12.5px] text-ink-3">{ratio
                ? t('Each month against its year’s 12-month mean: the median over the full years of each era (1993–2011, 2013–2024).', 'Cada mes frente a la media de 12 meses de su año: la mediana sobre los años completos de cada era (1993–2011, 2013–2024).')
                : t('Each month minus its year’s 12-month mean: the median over the full years of each era (1993–2011, 2013–2024).', 'Cada mes menos la media de 12 meses de su año: la mediana sobre los años completos de cada era (1993–2011, 2013–2024).')}</p>
              <SeasonChart lang={lang} vals={sel.vals} ratio={ratio} fmtD={(d) => fmtChange(meta, stat, d, lang)} />
              <p class="mt-2 text-[12px] text-ink-3">{t('The two eras do not share a cycle: era 2’s mixes light on the ground with clouds (the wet months read dark) and fires (the dry months); era 1’s comes from DMSP months through a model, and some of its months repeat another of the same year. Fit a seasonal adjustment on each era separately.',
                'Las dos eras no comparten un ciclo: el de la era 2 mezcla la luz en el suelo con nubes (los meses húmedos se leen oscuros) e incendios (los meses secos); el de la era 1 viene de meses DMSP a través de un modelo, y algunos de sus meses repiten otro del mismo año. Ajuste la estacionalidad en cada era por separado.')}</p>
            </Card>
            <Card title={t('Every month at a glance', 'Todos los meses de un vistazo')} sub={selName}>
              <Grid lang={lang} vals={sel.vals} scale={scale} fv={fv} p={p} pick={(q) => set({ p: q })} />
            </Card>
          </div>

          <Card title={t('Reading the monthly data', 'Cómo leer los datos mensuales')}>
            <ul class="mt-2 grid gap-1.5 text-[13.5px] text-ink-2 list-disc pl-5">
              <li>{t('The seam: until March 2012 the months are reconstructed from DMSP, from April 2012 they are VIIRS. The original dataset keeps the source’s values; the reharmonized one links era 1 to era 2 unit by unit, with an interval.', 'La costura: hasta marzo de 2012 los meses se reconstruyen desde DMSP; desde abril de 2012 son VIIRS. El conjunto original conserva los valores de la fuente; el rearmonizado enlaza la era 1 con la era 2 unidad por unidad, con un intervalo.')}</li>
              <li>{t('Flags mark months to read with care: no clear-sky observation (clouds read as darkness), fires (light that may be burning, not settlement), reconstructed months that repeat another of their year, and the first VIIRS months (April–December 2012), which sit low.', 'Las banderas marcan meses que se leen con cuidado: sin observación despejada (las nubes se leen como oscuridad), incendios (luz que puede ser fuego, no asentamientos), meses reconstruidos que repiten otro de su año y los primeros meses VIIRS (abril–diciembre de 2012), que están bajos.')}
                {' '}{t(`In this dataset: ${MM.flags.map((f) => `${FLAG[f]?.[0] ?? f} ${int(D.flag_counts[f] ?? 0, lang)}`).join(' · ')} unit-months of ${int(D.rows, lang)}.`, `En este conjunto: ${MM.flags.map((f) => `${FLAG[f]?.[0] ?? f} ${int(D.flag_counts[f] ?? 0, lang)}`).join(' · ')} unidades-mes de ${int(D.rows, lang)}.`)}</li>
              <li>{t('The months do not average to the annual dataset: the source’s annual composites are made apart from its months. For yearly levels and growth, use the annual datasets.', 'Los meses no promedian al conjunto anual: los compuestos anuales de la fuente se hacen aparte de sus meses. Para niveles y crecimiento anuales, use los conjuntos anuales.')}</li>
              <li>{t('Statistics with the PW mean’s ★ and the plain mean’s ★ are the headlines; the monthly datasets as a whole are not evaluated against benchmarks.', 'Los estadísticos con ★ (la media simple y la media ponderada) son los principales; los conjuntos mensuales en su conjunto no se evalúan contra referencias.')}</li>
            </ul>
            <div class="mt-4 flex flex-wrap gap-2">
              <a class="btn" href={link('data', lang, ds)}>{t('Download', 'Descargar')}</a>
              <a class="btn" href={link('docs', lang, ds)}>{t('Documentation', 'Documentación')}</a>
              <a class="btn" href={asset(`data/${ds}/notebooks/monthly.html`)}>{t('The executed notebook', 'El cuaderno ejecutado')} ↗</a>
              <a class="btn" href={link('apps', lang)}>{t('Earth Engine app', 'App de Earth Engine')}</a>
              <a class="btn" href={link('ai', lang)} hreflang={es ? 'en' : undefined}>API · MCP</a>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}

function MapLegend({ lang, scale, title, unit, share }: { lang: Lang; scale: ClassScale; title: string; unit: string; share: boolean }) {
  const lab = (v: number) => (share ? `${fmt(v * 100, lang)}%` : fmt(v, lang));
  const es = lang === 'es';
  return (
    <div class="absolute left-3 bottom-3 z-10 card !bg-night/85 backdrop-blur px-3 py-2.5 max-w-[calc(100%-24px)] w-[310px]">
      <div class="text-[12px] text-ink font-semibold">{title}{!share && unit ? <span class="text-ink-3 font-normal"> · {unit}</span> : null}</div>
      <div class="mt-1.5 flex h-[10px] rounded-sm overflow-hidden">{NIGHT.map((c) => <span class="flex-1" style={{ background: c }} />)}</div>
      <div class="relative h-[14px] mt-0.5 text-[9.5px] text-ink-3 num">
        {scale.breaks.map((b, i) => ([1, 3, 5].includes(i) ? <span class="absolute -translate-x-1/2 whitespace-nowrap" style={{ left: `${((i + 1) / NIGHT.length) * 100}%` }}>{lab(b)}</span> : null))}
        <span class="absolute right-0 whitespace-nowrap">≥{lab(scale.max)}</span>
      </div>
      <div class="mt-1.5 flex flex-wrap gap-x-3 gap-y-1 text-[10.5px] text-ink-2">
        <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px]" style={{ background: DARK0 }} />{es ? '0 = oscuridad observada' : '0 = observed dark'}</span>
        <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded-[3px] border border-white/10" style={{ background: 'repeating-linear-gradient(135deg, rgba(169,190,187,.55) 0 1px, #0e2125 1px 4px)' }} />{es ? 'No definido' : 'Not defined'}</span>
        <span class="text-ink-3">{es ? 'Clases fijas para los 393 meses' : 'Fixed classes for all 393 months'}</span>
      </div>
    </div>
  );
}

const xAxis = (narrow: boolean) => ({ domain: [1992.2, 2025.05], ticks: narrow ? [1992, 2000, 2008, 2016, 2024] : [1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024],
  tickFormat: 'd', label: null, tickSize: 0 } as const);
const eraMarks = (rh: boolean) => [
  Plot.rect([{ x1: 1992.2, x2: T_SEAM }], { x1: 'x1', x2: 'x2', fill: 'rgba(255,255,255,0.035)' }),
  Plot.ruleX([T_SEAM], { stroke: 'rgba(242,247,246,.32)', ...(rh ? { strokeDasharray: '5,3' } : {}) }),
  Plot.ruleX([T_STEP], { stroke: 'rgba(242,247,246,.32)', strokeDasharray: '1.5,3' }),
];

function SeriesChart(o: { lang: Lang; ds: MonthlyId; vals: (number | null)[]; lo: (number | null)[] | null; hi: (number | null)[] | null; ann: (number | null)[] | null;
  bands: MStatFile['bands'] | null; log: boolean; p: string; fv: (v: number | null) => string; name: string; pick: (p: string) => void; annual: string }) {
  const t = tr(o.lang);
  return (
    <PlotBox label={t(`${o.name}: monthly series`, `${o.name}: serie mensual`)} height={300} deps={[o.vals, o.p, o.ann, o.bands, o.lo, o.lang]} build={(w) => {
      const good = (v: number | null | undefined): v is number => v !== null && v !== undefined && Number.isFinite(v) && (!o.log || v > 0);
      const rows = PERIODS.map((q, k) => ({ p: q, t: tOf(q), v: o.vals[k], e: eraOfP(q), lo: o.lo?.[k] ?? null, hi: o.hi?.[k] ?? null })).filter((r) => good(r.v));
      if (!rows.length) return null;
      // the annual dataset's value of each year, over the months it covers (1992 and 2012 are April–December)
      const ann = (o.ann ?? []).map((v, k) => ({ y: 1992 + k, v })).filter((r) => good(r.v)).map((r) => ({ ...r, a: r.y === 1992 || r.y === 2012 ? r.y + 0.25 : r.y, b: r.y + 1 }));
      const bands = o.bands ? PERIODS.map((q, k) => ({ t: tOf(q), e: eraOfP(q), p10: o.bands!.p10[k], p25: o.bands!.p25[k], p75: o.bands!.p75[k], p90: o.bands!.p90[k] })) : [];
      const all = [...rows.map((r) => r.v as number), ...ann.map((r) => r.v as number), ...rows.flatMap((r) => [r.lo, r.hi]).filter(good)];
      let lo = Math.min(...all), hi = Math.max(...all);
      for (const b of bands) { if (good(b.p90)) hi = Math.max(hi, b.p90); if (good(b.p10)) lo = Math.min(lo, Math.max(b.p10, hi / 2000)); }
      const clamp = (v: number | null) => (v === null ? null : o.log ? Math.max(v, lo) : v);
      const ivl = rows.filter((r) => good(r.lo) && good(r.hi) && (r.lo !== r.v || r.hi !== r.v));
      const cur = rows.find((r) => r.p === o.p);
      const narrow = w < 560;
      const plot = Plot.plot({
        width: w, height: 300, marginLeft: 50, marginRight: 12, marginTop: 20, marginBottom: 26,
        style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
        x: xAxis(narrow),
        y: { type: o.log ? 'log' : 'linear', domain: o.log ? [lo * 0.9, hi * 1.1] : [Math.min(0, lo), hi * 1.05], grid: true, nice: !o.log, label: null, ticks: 5, tickSize: 0,
          tickFormat: (x: number) => fmt(x, o.lang) },
        marks: [
          ...eraMarks(isMRH(o.ds)),
          ...[0, 1].map((k) => Plot.text([{ x: k === 0 ? (1992.2 + T_SEAM) / 2 : (T_SEAM + 2025.05) / 2, t: k === 0 ? t('Reconstructed from DMSP', 'Reconstruida desde DMSP') : 'VIIRS' }],
            { x: 'x', text: 't', frameAnchor: 'top', lineAnchor: 'bottom', dy: -4, fill: INK[3], fontSize: 10.5 })),
          Plot.text([{ x: T_STEP }], { x: 'x', text: () => '2017', frameAnchor: 'bottom', dy: -4, dx: 3, textAnchor: 'start', fill: INK[3], fontSize: 9.5 }),
          ...(bands.length ? [
            Plot.areaY(bands.filter((b) => good(b.p10) && good(b.p90)), { x: 't', y1: (d) => clamp(d.p10), y2: (d) => clamp(d.p90), z: 'e', fill: INK[3], fillOpacity: 0.1, curve: 'step' }),
            Plot.areaY(bands.filter((b) => good(b.p25) && good(b.p75)), { x: 't', y1: (d) => clamp(d.p25), y2: (d) => clamp(d.p75), z: 'e', fill: INK[3], fillOpacity: 0.15, curve: 'step' }),
          ] : []),
          ...(ivl.length ? [Plot.areaY(ivl, { x: 't', y1: (d) => clamp(d.lo), y2: 'hi', z: 'e', fill: SERIES['viirs-like'], fillOpacity: 0.22, curve: 'linear' })] : []),
          Plot.ruleY(ann, { y: 'v', x1: 'a', x2: 'b', stroke: INK[1], strokeOpacity: 0.75, strokeWidth: 1.6 }),
          Plot.lineY(rows, { x: 't', y: 'v', z: 'e', stroke: SERIES['viirs-like'], strokeWidth: 1.3 }),
          Plot.ruleX([tOf(o.p)], { stroke: ACCENT, strokeOpacity: 0.7 }),
          ...(cur ? [Plot.dot([cur], { x: 't', y: 'v', r: 4.5, fill: ACCENT, stroke: '#071417', strokeWidth: 1.5 })] : []),
          Plot.tip(rows, Plot.pointerX({ x: 't', y: 'v', ...tipStyle,
            title: (r: any) => `${periodLabel(r.p, o.lang)}\n${o.fv(r.v)}${r.lo !== null && r.hi !== null && (r.lo !== r.v || r.hi !== r.v) ? `\n95 %: ${o.fv(r.lo)} – ${o.fv(r.hi)}` : ''}${(() => { const a = ann.find((q) => q.y === yearOf(r.p)); return a ? `\n${t('year', 'año')} ${a.y} (${o.annual}): ${o.fv(a.v)}` : ''; })()}` })),
        ],
      });
      pickOnClick(plot, (r) => r.p && o.pick(r.p));
      return plot;
    }} />
  );
}

function FlagStrip({ lang, flags, idx, names, p, pick }: { lang: Lang; flags: string[]; idx: number[][]; names: Record<string, [string, string]>; p: string; pick: (p: string) => void }) {
  const t = tr(lang);
  const n = idx.reduce((a, x) => a + x.length, 0);
  return (
    <div class="mt-4">
      <h3 class="text-[13px] font-semibold text-ink-2">{t('Flagged months', 'Meses con bandera')} <span class="font-normal text-ink-3">· {n ? int(n, lang) : t('none', 'ninguno')}</span></h3>
      <PlotBox label={t('Flagged months of the selected municipality', 'Meses con bandera del municipio seleccionado')} height={136} deps={[idx, p, lang]} build={(w) => {
        const rows = flags.flatMap((f, k) => idx[k].map((jj) => ({ f: names[f]?.[0] ?? f, p: PERIODS[jj], t: tOf(PERIODS[jj]), why: names[f]?.[1] ?? '' })));
        const labels = flags.map((f) => names[f]?.[0] ?? f);
        // narrow screens: each row's name above its ticks, inside the plot (a left margin would clip the names)
        const narrow = w < 520;
        const plot = Plot.plot({
          width: w, height: 136, marginLeft: narrow ? 2 : Math.min(170, w * 0.36), marginRight: 12, marginTop: 6, marginBottom: 22,
          style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
          x: xAxis(w < 560), y: { domain: labels, label: null, tickSize: 0, axis: narrow ? null : 'left', padding: 0.08 },
          marks: [
            ...eraMarks(false).slice(0, 1),
            Plot.ruleX([T_SEAM], { stroke: 'rgba(242,247,246,.32)' }),
            Plot.tickX(rows, { x: 't', y: 'f', stroke: INK[1], strokeOpacity: 0.85, strokeWidth: 1.4, insetTop: narrow ? 12 : 0 }),
            ...(narrow ? [Plot.text(labels, { y: (d: string) => d, text: (d: string) => d, frameAnchor: 'left', textAnchor: 'start', dx: 4, dy: -7, fill: INK[2], fontSize: 10.5 })] : []),
            Plot.ruleX([tOf(p)], { stroke: ACCENT, strokeOpacity: 0.7 }),
            Plot.tip(rows, Plot.pointer({ x: 't', y: 'f', ...tipStyle, title: (r: any) => `${periodLabel(r.p, lang)} · ${r.f}\n${r.why}` })),
          ],
        });
        pickOnClick(plot, (r) => r.p && pick(r.p));
        return plot;
      }} />
    </div>
  );
}

function ShareChart({ lang, obs, fire, p, pick }: { lang: Lang; obs: (number | null)[] | null; fire: (number | null)[] | null; p: string; pick: (p: string) => void }) {
  const t = tr(lang);
  if (!obs && !fire) return null;
  const L = { obs: t('lit land with no clear-sky observation', 'tierra iluminada sin observación despejada'), fire: t('lit land in a fire (FIRMS)', 'tierra iluminada en un incendio (FIRMS)') };
  return (
    <div class="mt-4">
      <h3 class="text-[13px] font-semibold text-ink-2">{t('Clouds and fires', 'Nubes e incendios')} <span class="font-normal text-ink-3">· {t('share of lit land', 'proporción de la tierra iluminada')}</span></h3>
      <PlotBox label={t('Shares of lit land with no observation and in a fire', 'Proporciones de tierra iluminada sin observación y en incendio')} height={150} deps={[obs, fire, p, lang]} build={(w) => {
        const rows = (['obs', 'fire'] as const).flatMap((k) => ((k === 'obs' ? obs : fire) ?? []).map((v, jj) => ({ k, s: L[k], p: PERIODS[jj], t: tOf(PERIODS[jj]), v, e: eraOfP(PERIODS[jj]) })))
          .filter((r) => r.v !== null && Number.isFinite(r.v as number));
        if (!rows.length) return null;
        const plot = Plot.plot({
          width: w, height: 150, marginLeft: 50, marginRight: 12, marginTop: 8, marginBottom: 22,
          style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
          x: xAxis(w < 560), y: { grid: true, label: null, ticks: 3, tickSize: 0, tickFormat: (x: number) => `${fmt(x * 100, lang)}%` },
          marks: [
            ...eraMarks(false),
            ...(['obs', 'fire'] as const).map((k) => Plot.lineY(rows.filter((r) => r.k === k), { x: 't', y: 'v', z: 'e', stroke: SHARE_C[k], strokeWidth: 1.2 })),
            Plot.ruleX([tOf(p)], { stroke: ACCENT, strokeOpacity: 0.7 }),
            Plot.tip(rows, Plot.pointerX({ x: 't', y: 'v', ...tipStyle, title: (r: any) => `${periodLabel(r.p, lang)}\n${r.s}: ${fmt((r.v as number) * 100, lang)}%` })),
          ],
        });
        pickOnClick(plot, (r) => r.p && pick(r.p));
        return plot;
      }} />
      <div class="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
        {(['obs', 'fire'] as const).map((k) => <span class="inline-flex items-center gap-1.5"><span class="w-5 h-[2px]" style={{ background: SHARE_C[k] }} />{L[k]}</span>)}
        <span class="text-ink-3">{t('No-observation shares exist from April 2012 (VIIRS), fire shares from November 2000.', 'Las proporciones sin observación existen desde abril de 2012 (VIIRS); las de incendio, desde noviembre de 2000.')}</span>
      </div>
    </div>
  );
}

function SeasonChart({ lang, vals, ratio, fmtD }: { lang: Lang; vals: (number | null)[]; ratio: boolean; fmtD: (d: number | null) => string }) {
  const t = tr(lang);
  const S = seasonal(vals, ratio);
  const label = { 1: t('Era 1 (1993–2011)', 'Era 1 (1993–2011)'), 2: t('Era 2 (2013–2024)', 'Era 2 (2013–2024)') };
  const rows = ([1, 2] as const).flatMap((e) => S[e].filter((r) => r.v !== null).map((r) => ({ ...r, e, s: label[e] })));
  return (
    <>
      <PlotBox label={t('Typical month by era', 'Mes típico por era')} height={250} deps={[vals, ratio, lang]} build={(w) => {
        if (!rows.length) return null;
        const last = ([1, 2] as const).map((e) => rows.filter((r) => r.e === e).pop()).filter(Boolean);
        const wide = w >= 520;
        return Plot.plot({
          width: w, height: 250, marginLeft: 50, marginRight: wide ? 112 : 14, marginTop: 10, marginBottom: 26,
          style: { background: 'transparent', color: INK[2], fontSize: '11px', overflow: 'visible' },
          x: { domain: [0.6, 12.4], ticks: Array.from({ length: 12 }, (_, k) => k + 1), tickFormat: (m: number) => monthName(m, lang, true).slice(0, wide ? 3 : 1), label: null, tickSize: 0 },
          y: { grid: true, label: null, ticks: 5, tickSize: 0, tickFormat: (d: number) => fmtD(d) },
          marks: [
            Plot.ruleY([0], { stroke: 'rgba(242,247,246,.35)' }),
            ...([1, 2] as const).map((e) => Plot.lineY(rows.filter((r) => r.e === e), { x: 'm', y: 'v', stroke: ERA_C[e], strokeWidth: 2 })),
            ...([1, 2] as const).map((e) => Plot.dot(rows.filter((r) => r.e === e), { x: 'm', y: 'v', r: 3, fill: ERA_C[e], stroke: '#0b1e22', strokeWidth: 1.2 })),
            ...(wide ? last.map((r: any) => Plot.text([r], { x: 'm', y: 'v', text: 's', dx: 8, textAnchor: 'start', fill: INK[1], fontSize: 11 })) : []),
            Plot.tip(rows, Plot.pointer({ x: 'm', y: 'v', ...tipStyle, title: (r: any) => `${r.s} · ${monthName(r.m, lang)}\n${fmtD(r.v)} (${r.n} ${t('years', 'años')})` })),
          ],
        });
      }} />
      <div class="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-[12px] text-ink-2">
        {([1, 2] as const).map((e) => <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style={{ background: ERA_C[e] }} />{label[e]}</span>)}
      </div>
    </>
  );
}

/** The grid's own classes: the ninths of the selection's positive months, so that its seasons and shocks show (on
 *  the map's classes, fixed over every unit and month, a department's months fall in two or three classes). Null if
 *  the ninths tie (a dim selection whose months repeat): the grid then keeps the map's classes. */
function ownScale(vals: (number | null)[]): (ClassScale & { lo: number; hi: number }) | null {
  const v = vals.filter((x): x is number => x !== null && Number.isFinite(x) && x > 0).sort((a, b) => a - b);
  const n = NIGHT.length;
  if (v.length < 2 * n) return null;
  const q = Array.from({ length: n - 1 }, (_, i) => v[Math.floor(((i + 1) * v.length) / n)]);
  if (!q.every((b, i) => i === 0 || b > q[i - 1])) return null;
  return { ...seqScale('linear', 1, v[v.length - 1], 0, n, q), lo: v[0], hi: v[v.length - 1] };
}

function Grid({ lang, vals, scale, fv, p, pick }: { lang: Lang; vals: (number | null)[]; scale: ClassScale; fv: (v: number | null) => string; p: string; pick: (p: string) => void }) {
  const t = tr(lang);
  const own = useMemo(() => ownScale(vals), [vals]);
  const sc = own ?? scale;
  return (
    <>
      <p class="mt-1 text-[12.5px] text-ink-3">{own
        ? t('One row per year, one cell per month, coloured by the ninths of this selection’s own months (darkest ninth to brightest), so that its seasons show; the white line is the seam. Click a cell to map that month.',
          'Una fila por año, una celda por mes, coloreada por los novenos de los propios meses de esta selección (del noveno más oscuro al más brillante), para que se vean sus estaciones; la línea blanca es la costura. Haga clic en una celda para mapear ese mes.')
        : t('One row per year, one cell per month, in the map’s colours; the white line is the seam. Click a cell to map that month.', 'Una fila por año, una celda por mes, con los colores del mapa; la línea blanca es la costura. Haga clic en una celda para mapear ese mes.')}</p>
    <PlotBox label={t('Every month as a year by month grid', 'Cada mes en una grilla de año por mes')} height={520} deps={[vals, sc, p, lang]} build={(w) => {
      const rows = PERIODS.map((q, k) => ({ p: q, y: yearOf(q), m: monthOf(q), v: vals[k], c: sc.colorOf(vals[k]) }));
      const cur = rows.filter((r) => r.p === p);
      const cell = { x1: (r: any) => r.m - 0.5, x2: (r: any) => r.m + 0.5, y1: (r: any) => r.y - 0.5, y2: (r: any) => r.y + 0.5 };
      // the seam, between era 1 (to March 2012) and era 2 (from April 2012)
      const seam = [{ x: 0.5, y: 2012.5 }, { x: 3.5, y: 2012.5 }, { x: 3.5, y: 2011.5 }, { x: 12.5, y: 2011.5 }];
      const plot = Plot.plot({
        width: w, height: 520, marginLeft: 40, marginRight: 8, marginTop: 22, marginBottom: 6,
        style: { background: 'transparent', color: INK[2], fontSize: '10.5px', overflow: 'visible' },
        x: { domain: [0.5, 12.5], axis: 'top', ticks: Array.from({ length: 12 }, (_, k) => k + 1), tickFormat: (m: number) => monthName(m, lang, true).slice(0, w >= 420 ? 3 : 1), label: null, tickSize: 0 },
        y: { domain: [2024.5, 1991.5], ticks: [1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024], tickFormat: 'd', label: null, tickSize: 0 },
        color: { type: 'identity' },
        marks: [
          Plot.rect(rows, { ...cell, fill: 'c', inset: 0.8, rx: 2 }),
          Plot.line(seam, { x: 'x', y: 'y', stroke: INK[1], strokeWidth: 1.8 }),
          Plot.rect(cur, { ...cell, fill: 'none', stroke: ACCENT, strokeWidth: 2.2, inset: 0.5, rx: 2 }),
          Plot.tip(rows, Plot.pointer({ x: 'm', y: 'y', ...tipStyle, title: (r: any) => `${periodLabel(r.p, lang)}\n${fv(r.v)}` })),
        ],
      });
      pickOnClick(plot, (r) => r.p && pick(r.p));
      return plot;
    }} />
      {own && (
        <div class="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-[11.5px] text-ink-3">
          <span class="num">{fv(own.lo)}</span>
          <span class="flex gap-[2px]" aria-hidden="true">{NIGHT.map((c) => <span class="w-4 h-2.5 rounded-[2px]" style={{ background: c }} />)}</span>
          <span class="num">{fv(own.hi)}</span>
          <span>· {t('ninths of these months', 'novenos de estos meses')}</span>
          <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-[2px]" style={{ background: DARK0 }} />{t('0 = observed dark', '0 = oscuro observado')}</span>
        </div>
      )}
    </>
  );
}
