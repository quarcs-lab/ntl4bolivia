// Anomalies: each dataset's space-time screen of its two evaluated statistics (the anomaly notebook of the mean or
// the PW mean: spikes, dips, level shifts, trend changes, spatial outliers), filtered and mapped. Statistical leads to look into,
// not events: a context tag (seam, 2017 step, dark, low signal, small unit, window edge, 2009 sensor) explains
// a flag away before it is a candidate.
import { useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import MapView from './MapView';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, Selector, Card, PageHead, Loading, Th, useSel } from './analysis';
import { eraOf, eraBreak, eraRange, isRH, seriesOf, STEP_2017, YEARS } from '../lib/eras';
import { INK, NIGHT, DARK0, SERIES, ACCENT } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { t as ui } from '../i18n/ui';
import { asset, link } from '../lib/links';
import { statPath, type StatFile } from '../lib/data';
import { fmtStat, isEvaluated, statName } from '../lib/statistics';

type An = { stat: string; col: string; cols: string[]; types: string[]; windows: string[]; tags: string[]; rows: [number, number, number, number, number, number, number, number, string, string][] };
type Files = { an: An; x: StatFile; topo: any; sum: any };
const GROUPS = ['level shift', 'trend change', 'spike', 'dip', 'spatial'] as const;
const GCOL: Record<string, string> = { 'level shift': '#338ced', 'trend change': '#d28e05', spike: '#dc4a63', dip: '#9887ef', spatial: '#0aac23' };
const BREAKS = [1, 2, 3, 4, 6, 8, 11, 15];
const groupOf = (t: string) => (GROUPS.includes(t as any) ? t : 'spatial');
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

export default function AnomaliesView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [selection, setSelection] = useSel(meta, undefined, isEvaluated);
  const { ds, stat } = selection;
  const [grp, setGrp] = useState<string>('all');
  const [cand, setCand] = useState(true);
  const [minC, setMinC] = useState(1);
  const [eraF, setEraF] = useState<0 | 1 | 2>(0);
  const [sel, setSel] = useState<number | null>(null);
  const { data } = useFiles<Files>({ an: `ds/${ds}/anomalies/${stat}.json`, x: statPath(ds, stat), topo: 'geo.topojson', sum: `ds/${ds}/summary.json` }, [ds, stat]);

  const T = useMemo(() => {
    if (!data) return null;
    const candBit = data.an.tags.includes('candidate') ? 1 << data.an.tags.indexOf('candidate') : 0;
    // one flag = a distinct (unit, kind, year); a candidate if any window left it untagged
    const flags = new Map<string, { u: number; y: number; type: string; g: string; cand: boolean; corrob: number; rows: An['rows'] }>();
    for (const r of data.an.rows) {
      const [u, y, ti, , , , tags, corrob] = r;
      const type = data.an.types[ti], k = `${u}|${y}|${type}`;
      const g = groupOf(type);
      const f = flags.get(k) ?? { u, y, type, g, cand: false, corrob: 0, rows: [] };
      f.cand = f.cand || (tags & candBit) !== 0; f.corrob = Math.max(f.corrob, corrob); f.rows.push(r); flags.set(k, f);
    }
    return { flags: [...flags.values()] };
  }, [data]);

  const shown = useMemo(() => T ? T.flags.filter((f) => (grp === 'all' || f.g === grp) && (!cand || f.cand) && f.corrob >= minC
    && (!eraF || eraOf(ds, f.y) === eraF)) : [], [T, grp, cand, minC, eraF, ds]);
  const counts = useMemo(() => { const c = new Map<number, number>(); for (const f of shown) c.set(f.u, (c.get(f.u) ?? 0) + 1); return c; }, [shown]);

  if (!meta) return <Loading lang={lang} />;
  const colors: Record<string, string> = {};
  meta.units.forEach((u, i) => { const n = counts.get(i) ?? 0; let k = 0; while (k < BREAKS.length && n >= BREAKS[k]) k++; colors[u.i] = n === 0 ? DARK0 : NIGHT[Math.min(NIGHT.length - 1, k)]; });
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 25);
  const selU = sel !== null ? meta.units[sel] : null;
  const measure = stat;
  const mm = meta.stats[stat];
  const gName: Record<string, string> = { 'level shift': t('level shift', 'cambio de nivel'), 'trend change': t('trend change', 'cambio de tendencia'), spike: t('spike', 'pico'), dip: t('dip', 'caída'), spatial: t('spatial outlier', 'atípico espacial') };
  const tagName: Record<string, string> = { seam: t('seam', 'costura'), 'system-step': t('2017 step', 'cambio 2017'), 'dark/zero': t('dark', 'sin luz'), 'low-signal': t('low signal', 'señal baja'),
    'small-unit': t('small unit', 'unidad pequeña'), 'window-edge': t('window edge', 'borde de ventana'), candidate: t('candidate', 'candidato'), 'sensor-2009': t('2009 sensor', 'sensor 2009') };
  const unitFlags = selU && T ? T.flags.filter((f) => f.u === sel).sort((a, b) => a.y - b.y) : [];
  const [s0] = eraBreak(ds);
  const sk = seriesOf(ds);
  const eraName = (e: 1 | 2) => `${(isRH(ds) ? ui(lang).eraRH : ui(lang).era)[sk][e - 1]} ${eraRange(ds, e).join('–')}`;
  const F = data?.sum?.statistics?.[stat]?.anomalies?.flags;
  const notebook = asset(`data/${ds}/notebooks/anomalies_${stat}.html`);
  const companions = F?.all_series ? Object.keys(F.all_series).filter((x) => x !== stat) : [];

  return (
    <div>
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Anomalies: statistical leads, not events', 'Anomalías: pistas estadísticas, no eventos')}
        lead={t('Each dataset was screened unit by unit for spikes, dips, level shifts, trend changes and spatial outliers in its two evaluated statistics, the mean and the PW mean. A flag is a place and year worth a closer look, not a finding: check it against local knowledge and the imagery before reading anything into it.',
          'Cada conjunto se revisó unidad por unidad buscando picos, caídas, cambios de nivel, cambios de tendencia y atípicos espaciales en sus dos estadísticos evaluados, la media y la media ponderada. Una señal es un lugar y año que vale la pena mirar, no un hallazgo: contrástela con el conocimiento local y las imágenes antes de interpretarla.')}>
        <Selector meta={meta} sel={selection} set={(x) => { setSelection(x); setSel(null); }} lang={lang} only={isEvaluated} />
        <a class="btn" href={notebook}>{t('The anomaly notebook (executed)', 'El cuaderno de anomalías (ejecutado)')} ↗</a>
      </PageHead>
      <div class="-mt-2 mb-4 flex flex-wrap items-center gap-2.5">
        <a href={link('data', lang, ds)} class="font-mono text-[12.5px] text-ink-2 hover:underline mr-2">{ds}</a>
        <select class="ctl" value={grp} onChange={(e) => setGrp((e.target as HTMLSelectElement).value)} aria-label={t('Type', 'Tipo')}>
          <option value="all">{t('All types', 'Todos los tipos')}</option>{GROUPS.map((g) => <option value={g}>{gName[g]}</option>)}
        </select>
        <select class="ctl" value={eraF} onChange={(e) => setEraF(+(e.target as HTMLSelectElement).value as any)} aria-label={t('Era', 'Era')}>
          <option value={0}>{t('Both eras', 'Ambas eras')}</option><option value={1}>{eraName(1)}</option><option value={2}>{eraName(2)}</option>
        </select>
        <select class="ctl" value={minC} onChange={(e) => setMinC(+(e.target as HTMLSelectElement).value)} aria-label={t('Corroboration', 'Corroboración')}>
          {[1, 2, 3, 4].map((c) => <option value={c}>{c === 1 ? t('Any corroboration', 'Cualquier corroboración') : t(`≥ ${c} statistics agree`, `≥ ${c} estadísticos coinciden`)}</option>)}
        </select>
        <label class="inline-flex items-center gap-2 text-[13px] text-ink-2"><input type="checkbox" checked={cand} onChange={(e) => setCand((e.target as HTMLInputElement).checked)} />{t('Candidates only', 'Solo candidatos')}</label>
      </div>
      {!data || !T ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
          {F && <p class="text-[13px] text-ink-2">{t(`The screen of ${statName(meta, stat, lang)} (${measure}): ${F.rows} flags over all windows in ${F.units} units, ${meta.datasets[ds].anomalies[stat]?.candidates ?? F.candidates} of them candidates (no context tag).`,
            `La búsqueda en ${statName(meta, stat, lang)} (${measure}): ${F.rows} señales en todas las ventanas en ${F.units} unidades, ${meta.datasets[ds].anomalies[stat]?.candidates ?? F.candidates} de ellas candidatas (sin etiqueta de contexto).`)}</p>}
          <div class="grid gap-4 lg:grid-cols-[minmax(0,1fr)_380px]">
            <div class="card overflow-hidden min-w-0">
              <div class="relative h-[420px] sm:h-[520px]">
                <MapView topo={data.topo} level="mun" colors={colors} selected={selU?.i ?? null} onPick={(id) => setSel(meta.units.findIndex((u) => u.i === id))} fallbackLabel={t('Simplified map', 'Mapa simplificado')} />
                <div class="absolute left-3 bottom-3 card px-3 py-2 text-[11.5px] text-ink-2 bg-[#0b1e22]/90">
                  <div class="font-semibold text-ink text-[12px]">{t('Flags per unit', 'Señales por unidad')}</div>
                  <div class="mt-1.5 flex items-center gap-[2px]">
                    <span class="w-5 h-3 rounded-sm" style={{ background: DARK0 }} />
                    {BREAKS.map((_, k) => <span class="w-5 h-3 rounded-sm" style={{ background: NIGHT[Math.min(NIGHT.length - 1, k + 1)] }} />)}
                  </div>
                  <div class="flex justify-between text-ink-3 mt-0.5"><span>0</span><span>{BREAKS[3]}</span><span>≥{BREAKS[BREAKS.length - 1]}</span></div>
                </div>
              </div>
            </div>
            <Card title={t('Most flagged', 'Más señales')} sub={t(`${shown.length} flags in ${counts.size} units`, `${shown.length} señales en ${counts.size} unidades`)}>
              <ol class="mt-3 grid gap-0.5 max-h-[440px] overflow-auto text-[13.5px]">
                {top.map(([i, n]) => (
                  <li><button class={`w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-left hover:bg-surface-2 ${sel === i ? 'bg-surface-2' : ''}`} onClick={() => setSel(i)}>
                    <span class="flex-1 min-w-0 truncate">{meta.units[i].n}</span>
                    <span class="num text-ink-2 w-6 text-right">{n}</span>
                  </button></li>
                ))}
                {!top.length && <li class="text-ink-3 px-2 py-3">{t('No flag matches these filters.', 'Ninguna señal coincide con estos filtros.')}</li>}
              </ol>
            </Card>
          </div>

          {selU && (
            <Card title={<a class="hover:underline" href={link('municipality', lang, selU.i)}>{selU.n}</a>} sub={`${t('flags marked on its series', 'señales marcadas en su serie')} · ${mm?.[lang].name ?? measure}`}>
              <PlotBox label={`${selU.n}: ${measure}`} height={220} deps={[ds, sel, lang, shown]} build={(w) => {
                const vals = data.x.data[sel!] ?? [];
                const line = vals.map((v, j) => ({ y: YEARS[j], v, e: eraOf(ds, YEARS[j]) })).filter((r) => r.v !== null && (r.v as number) > 0);
                const flShown = new Set(shown.filter((f) => f.u === sel).map((f) => `${f.y}|${f.type}`));
                if (!line.length && !unitFlags.length) return null;
                return Plot.plot({ width: w, height: 220, marginLeft: 44, marginRight: 8, marginTop: 8, marginBottom: 22, style: { background: 'transparent', color: INK[2], fontSize: '10.5px', overflow: 'visible' },
                  x: { domain: [1991.5, 2024.5], tickFormat: 'd', ticks: [1992, 2000, 2008, 2016, 2024], label: null, tickSize: 0 },
                  y: { type: 'log', grid: true, label: null, ticks: 4, tickSize: 0, tickFormat: (x: number) => fmt(x, lang) },
                  marks: [Plot.ruleX([s0 + 0.5], { stroke: 'rgba(242,247,246,.3)', ...(isRH(ds) ? { strokeDasharray: '5,3' } : {}) }),
                    ...(isRH(ds) ? [] : [Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.3)', strokeDasharray: '1.5,3' })]),
                    ...unitFlags.map((f) => Plot.ruleX([f.y], { stroke: GCOL[f.g], strokeOpacity: flShown.has(`${f.y}|${f.type}`) ? 0.95 : 0.25, strokeWidth: flShown.has(`${f.y}|${f.type}`) ? 2 : 1 })),
                    Plot.lineY(line, { x: 'y', y: 'v', z: 'e', stroke: SERIES[sk], strokeWidth: 1.8 }),
                    Plot.tip(line, Plot.pointerX({ x: 'y', y: 'v', ...tipStyle, title: (r: any) => `${r.y}: ${fmt(r.v, lang)}${unitFlags.filter((f) => f.y === r.y).map((f) => `\n${gName[f.g]}${f.cand ? ' · ' + t('candidate', 'candidato') : ''}`).join('')}` }))] });
              }} />
              <div class="mt-2 flex flex-wrap gap-4 text-[12px] text-ink-3">
                {GROUPS.map((g) => <span><span class="inline-block w-[3px] h-3 align-middle mr-1.5" style={{ background: GCOL[g] }} />{gName[g]}</span>)}
                <span>{t('bright rules: flags that pass the filters; log scale, dark years drop out', 'líneas intensas: señales que pasan los filtros; escala log, los años oscuros no se dibujan')}</span>
              </div>
              <div class="mt-4 overflow-x-auto max-h-[420px] overflow-y-auto rounded-xl border border-white/[.06]">
                <table class="w-full text-[13px] min-w-[760px]">
                  <thead><tr><Th>{t('Year', 'Año')}</Th><Th>{t('Type', 'Tipo')}</Th><Th>{t('Window', 'Ventana')}</Th><Th right>{t('Effect', 'Efecto')}</Th><Th right>{t('Measures agreeing', 'Medidas que coinciden')}</Th><Th>{t('Context', 'Contexto')}</Th><Th>{t('Detail', 'Detalle')}</Th></tr></thead>
                  <tbody>{unitFlags.flatMap((f) => f.rows.map((r) => {
                    const tags = data.an.tags.filter((_, b) => (r[6] & (1 << b)) !== 0);
                    return (
                      <tr class="border-t border-white/[.05] align-top">
                        <td class="py-1.5 px-2 num">{f.y}</td>
                        <td class="py-1.5 px-2"><span class="inline-block w-2 h-2 rounded-full mr-1.5" style={{ background: GCOL[f.g] }} /><span lang="en">{f.type}</span></td>
                        <td class="py-1.5 px-2 num text-ink-2">{data.an.windows[r[3]]}</td><td class="py-1.5 px-2 text-right num">{fmt(r[5], lang)}</td>
                        <td class="py-1.5 px-2 text-right num">{r[7]}</td>
                        <td class="py-1.5 px-2"><div class="flex flex-wrap gap-1">{tags.map((g) => <span class={`chip !py-0.5 ${g === 'candidate' ? '!text-sand !border-sand/40' : ''}`}>{tagName[g] ?? g}</span>)}</div></td>
                        <td class="py-1.5 px-2 text-ink-3 text-[12px]" lang="en">{r[9]}</td>
                      </tr>);
                  }))}</tbody>
                </table>
              </div>
            </Card>
          )}

          <Card title={t('How to read a flag', 'Cómo leer una señal')}>
            <ul class="mt-2 grid gap-1.5 text-[13.5px] text-ink-2 list-disc pl-5">
              <li>{t('A context tag explains a flag away: it falls at the change of instrument, at the January 2017 step or (DMSP-like) at the 2009 sensor change, the unit is dark, has few lit pixels or is very small, or the break is at the edge of the window. A flag with no tag is a candidate.', 'Una etiqueta de contexto explica la señal: cae en el cambio de instrumento, en el cambio de enero de 2017 o (DMSP-like) en el cambio de sensor de 2009, la unidad está a oscuras, tiene pocos píxeles iluminados o es muy pequeña, o el quiebre está en el borde de la ventana. Una señal sin etiqueta es un candidato.')}</li>
              <li>{t(`Corroboration counts how many statistics of the dataset flag the same unit within one year: the screened one and its companions${companions.length ? ` (${companions.map((x) => statName(meta, x, lang)).join(', ')})` : ''}.`,
                `La corroboración cuenta cuántos estadísticos del conjunto marcan la misma unidad en un plazo de un año: el analizado y sus acompañantes${companions.length ? ` (${companions.map((x) => statName(meta, x, lang)).join(', ')})` : ''}.`)}</li>
              <li>{t('A flag is counted once per kind and year, even when several screening windows found it.', 'Una señal se cuenta una vez por tipo y año, aunque varias ventanas de búsqueda la hayan encontrado.')}</li>
            </ul>
          </Card>
        </div>
      )}
    </div>
  );
}
