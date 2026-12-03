// Anomalies: the space-time screen of the pipelines (spikes, dips, level shifts, trend changes, spatial
// outliers), filtered and mapped. Statistical leads to look into, not events: a context tag (seam,
// 2017 step, dark, low signal, small unit, window edge) explains a flag away before it is a candidate.
import { useMemo, useState } from 'preact/hooks';
import * as Plot from '@observablehq/plot';
import MapView from './MapView';
import { PlotBox } from './charts';
import { useFiles, useMeta, tr, SeriesSwitch, Card, PageHead, Loading, Th, OriginalBanner } from './analysis';
import { eraOf, SEAM, STEP_2017, YEARS, type DS } from '../lib/eras';
import { INK, NIGHT, DARK0, SERIES, ACCENT } from '../lib/palette';
import { fmt, type Lang } from '../lib/format';
import { link } from '../lib/links';
import { getJSON, type Core } from '../lib/data';

type An = { cols: string[]; types: string[]; windows: string[]; tags: string[]; rows: [number, string, number, number, number, number, number, number, number, string, string][] };
type Files = { an: An; core: Core; short: { data: (number | null)[][] }; topo: any };
const MEASURES = ['ntl_pw_mean', 'ntl_pc_census', 'ntl_mean_lit', 'lit_share'] as const;
const GROUPS = ['level shift', 'trend change', 'spike', 'dip', 'spatial'] as const;
const GCOL: Record<string, string> = { 'level shift': '#338ced', 'trend change': '#d28e05', spike: '#dc4a63', dip: '#9887ef', spatial: '#0aac23' };
const BREAKS = [1, 2, 3, 4, 6, 8, 11, 15];
const groupOf = (t: string) => (GROUPS.includes(t as any) ? t : 'spatial');
const tipStyle = { fill: '#122b30', stroke: 'rgba(255,255,255,.18)', textPadding: 8 } as const;

export default function AnomaliesView({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const meta = useMeta();
  const [ds, setDs] = useState<DS>('viirs');
  const [ms, setMs] = useState<string>('all');
  const [grp, setGrp] = useState<string>('all');
  const [cand, setCand] = useState(true);
  const [shortOnly, setShortOnly] = useState(false);
  const [minC, setMinC] = useState(1);
  const [eraF, setEraF] = useState<0 | 1 | 2>(0);
  const [sel, setSel] = useState<number | null>(null);
  const { data } = useFiles<Files>({ an: `${ds}/anomalies.json`, core: `${ds}/core.json`, short: `${ds}/var/anom_shortlist.json`, topo: 'geo.topojson' }, [ds]);

  const T = useMemo(() => {
    if (!data) return null;
    const tagBit = (name: string) => 1 << data.an.tags.indexOf(name);
    const candBit = data.an.tags.includes('candidate') ? tagBit('candidate') : 0;
    const shortlisted = new Set(data.short.data.map((r, i) => (r.some((x) => x === 1) ? i : -1)).filter((i) => i >= 0));
    // one flag = a distinct (unit, measure, kind, year); a candidate if any window left it untagged
    const flags = new Map<string, { u: number; m: string; y: number; type: string; g: string; cand: boolean; corrob: number; rows: An['rows'] }>();
    for (const r of data.an.rows) {
      const [u, m, y, ti, , , , tags, corrob] = r;
      const type = data.an.types[ti], k = `${u}|${m}|${y}|${type}`;
      const f = flags.get(k) ?? { u, m, y, type, g: groupOf(type), cand: false, corrob: 0, rows: [] };
      f.cand = f.cand || (tags & candBit) !== 0; f.corrob = Math.max(f.corrob, corrob); f.rows.push(r); flags.set(k, f);
    }
    return { flags: [...flags.values()], shortlisted };
  }, [data]);

  const shown = useMemo(() => T ? T.flags.filter((f) => (ms === 'all' || f.m === ms) && (grp === 'all' || f.g === grp) && (!cand || f.cand) && f.corrob >= minC
    && (!shortOnly || T.shortlisted.has(f.u)) && (!eraF || eraOf(ds, f.y) === eraF)) : [], [T, ms, grp, cand, minC, shortOnly, eraF, ds]);
  const counts = useMemo(() => { const c = new Map<number, number>(); for (const f of shown) c.set(f.u, (c.get(f.u) ?? 0) + 1); return c; }, [shown]);

  if (!meta) return <Loading lang={lang} />;
  const colors: Record<string, string> = {};
  meta.units.forEach((u, i) => { const n = counts.get(i) ?? 0; let k = 0; while (k < BREAKS.length && n >= BREAKS[k]) k++; colors[u.i] = n === 0 ? DARK0 : NIGHT[Math.min(NIGHT.length - 1, k)]; });
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 25);
  const selU = sel !== null ? meta.units[sel] : null;
  const mName = (m: string) => meta.measures.find((x) => x.id === m)?.[lang].short ?? m;
  const gName: Record<string, string> = { 'level shift': t('level shift', 'cambio de nivel'), 'trend change': t('trend change', 'cambio de tendencia'), spike: t('spike', 'pico'), dip: t('dip', 'caída'), spatial: t('spatial outlier', 'atípico espacial') };
  const tagName: Record<string, string> = { seam: t('seam', 'empalme'), 'system-step': t('2017 step', 'cambio 2017'), 'dark/zero': t('dark', 'sin luz'), 'low-signal': t('low signal', 'señal baja'),
    'small-unit': t('small unit', 'unidad pequeña'), 'window-edge': t('window edge', 'borde de ventana'), candidate: t('candidate', 'candidato'), switch: t('switch 2013–15', 'cambio 2013–15'), 'sensor-2009': t('2009 sensor', 'sensor 2009') };
  const unitFlags = selU && T ? T.flags.filter((f) => f.u === sel).sort((a, b) => a.y - b.y || a.m.localeCompare(b.m)) : [];
  const [s0] = SEAM[ds];

  return (
    <div>
      <OriginalBanner lang={lang} what={['The anomaly screen was run on the original panels, within each era.', 'La búsqueda de anomalías se hizo con los paneles originales, dentro de cada era.']} />
      <PageHead eyebrow={t('Analyze', 'Analizar')} title={t('Anomalies: statistical leads, not events', 'Anomalías: pistas estadísticas, no eventos')}
        lead={t('Each series was screened unit by unit for spikes, dips, level shifts, trend changes and spatial outliers. A flag is a place and year worth a closer look, not a finding: check it against local knowledge and the imagery before reading anything into it.',
          'Cada serie se revisó unidad por unidad buscando picos, caídas, cambios de nivel, cambios de tendencia y atípicos espaciales. Una señal es un lugar y año que vale la pena mirar, no un hallazgo: contrástela con el conocimiento local y las imágenes antes de interpretarla.')}>
        <SeriesSwitch ds={ds} set={(d) => { setDs(d); setSel(null); }} lang={lang} />
        <select class="ctl" value={ms} onChange={(e) => setMs((e.target as HTMLSelectElement).value)} aria-label={t('Measure', 'Medida')}>
          <option value="all">{t('All four measures', 'Las cuatro medidas')}</option>{MEASURES.map((m) => <option value={m}>{mName(m)}</option>)}
        </select>
        <select class="ctl" value={grp} onChange={(e) => setGrp((e.target as HTMLSelectElement).value)} aria-label={t('Type', 'Tipo')}>
          <option value="all">{t('All types', 'Todos los tipos')}</option>{GROUPS.map((g) => <option value={g}>{gName[g]}</option>)}
        </select>
        <select class="ctl" value={eraF} onChange={(e) => setEraF(+(e.target as HTMLSelectElement).value as any)} aria-label={t('Era', 'Era')}>
          <option value={0}>{t('Both eras', 'Ambas eras')}</option>
          <option value={1}>{ds === 'viirs' ? t('Reconstructed 1992–2011', 'Reconstruida 1992–2011') : 'DMSP 1992–2013'}</option>
          <option value={2}>{ds === 'viirs' ? 'VIIRS 2012–2024' : t('VIIRS-derived 2014–2024', 'Derivada de VIIRS 2014–2024')}</option>
        </select>
        <select class="ctl" value={minC} onChange={(e) => setMinC(+(e.target as HTMLSelectElement).value)} aria-label={t('Corroboration', 'Corroboración')}>
          {[1, 2, 3, 4].map((c) => <option value={c}>{c === 1 ? t('Any corroboration', 'Cualquier corroboración') : t(`≥ ${c} measures agree`, `≥ ${c} medidas coinciden`)}</option>)}
        </select>
        <label class="inline-flex items-center gap-2 text-[13px] text-ink-2"><input type="checkbox" checked={cand} onChange={(e) => setCand((e.target as HTMLInputElement).checked)} />{t('Candidates only', 'Solo candidatos')}</label>
        <label class="inline-flex items-center gap-2 text-[13px] text-ink-2"><input type="checkbox" checked={shortOnly} onChange={(e) => setShortOnly((e.target as HTMLInputElement).checked)} />{t('Shortlist only', 'Solo lista corta')}</label>
      </PageHead>
      {!data || !T ? <Loading lang={lang} /> : (
        <div class="grid gap-4">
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
                    {T.shortlisted.has(i) && <span class="chip !py-0.5 !text-sand !border-sand/40">{t('shortlist', 'lista corta')}</span>}
                    <span class="num text-ink-2 w-6 text-right">{n}</span>
                  </button></li>
                ))}
                {!top.length && <li class="text-ink-3 px-2 py-3">{t('No flag matches these filters.', 'Ninguna señal coincide con estos filtros.')}</li>}
              </ol>
            </Card>
          </div>

          {selU && (
            <Card title={<a class="hover:underline" href={link('municipality', lang, selU.i)}>{selU.n}</a>} sub={`${t('flags marked on its series', 'señales marcadas en su serie')} · ${ds === 'viirs' ? 'VIIRS-like' : 'DMSP-like'}`}>
              <div class="mt-3 grid gap-3 md:grid-cols-2">
                {MEASURES.map((m) => (
                  <div class="rounded-xl border border-white/[.06] p-3 min-w-0">
                    <div class="text-[13px] font-semibold">{mName(m)}</div>
                    <PlotBox label={`${selU.n}: ${mName(m)}`} height={170} deps={[ds, sel, lang, shown]} build={(w) => {
                      const vals = data.core.data[m]?.[sel!] ?? [];
                      const log = true; // all four screened measures are log measures; zero years drop out, their flags stay as rules
                      const line = vals.map((v, j) => ({ y: YEARS[j], v, e: eraOf(ds, YEARS[j]) })).filter((r) => r.v !== null && (!log || (r.v as number) > 0));
                      const fl = unitFlags.filter((f) => f.m === m);
                      const flShown = new Set(shown.filter((f) => f.u === sel && f.m === m).map((f) => `${f.y}|${f.type}`));
                      if (!line.length && !fl.length) return null;
                      return Plot.plot({ width: w, height: 170, marginLeft: 40, marginRight: 8, marginTop: 8, marginBottom: 20, style: { background: 'transparent', color: INK[2], fontSize: '10px', overflow: 'visible' },
                        x: { domain: [1991.5, 2024.5], tickFormat: 'd', ticks: [1992, 2000, 2008, 2016, 2024], label: null, tickSize: 0 },
                        y: { type: log ? 'log' : 'linear', grid: true, label: null, ticks: 3, tickSize: 0, tickFormat: (x: number) => fmt(x, lang) },
                        marks: [Plot.ruleX([s0 + 0.5], { stroke: 'rgba(242,247,246,.3)' }), Plot.ruleX([STEP_2017 - 0.5], { stroke: 'rgba(242,247,246,.3)', strokeDasharray: '1.5,3' }),
                          ...fl.map((f) => Plot.ruleX([f.y], { stroke: GCOL[f.g], strokeOpacity: flShown.has(`${f.y}|${f.type}`) ? 0.95 : 0.25, strokeWidth: flShown.has(`${f.y}|${f.type}`) ? 2 : 1 })),
                          Plot.lineY(line, { x: 'y', y: 'v', z: 'e', stroke: SERIES[ds], strokeWidth: 1.8 }),
                          Plot.tip(line, Plot.pointerX({ x: 'y', y: 'v', ...tipStyle, title: (r: any) => `${r.y}: ${fmt(r.v, lang)}${fl.filter((f) => f.y === r.y).map((f) => `\n${gName[f.g]}${f.cand ? ' · ' + t('candidate', 'candidato') : ''}`).join('')}` }))] });
                    }} />
                  </div>
                ))}
              </div>
              <div class="mt-2 flex flex-wrap gap-4 text-[12px] text-ink-3">
                {GROUPS.map((g) => <span><span class="inline-block w-[3px] h-3 align-middle mr-1.5" style={{ background: GCOL[g] }} />{gName[g]}</span>)}
                <span>{t('bright rules: flags that pass the filters', 'líneas intensas: señales que pasan los filtros')}</span>
              </div>
              <div class="mt-4 overflow-x-auto max-h-[420px] overflow-y-auto rounded-xl border border-white/[.06]">
                <table class="w-full text-[13px] min-w-[760px]">
                  <thead><tr><Th>{t('Year', 'Año')}</Th><Th>{t('Measure', 'Medida')}</Th><Th>{t('Type', 'Tipo')}</Th><Th>{t('Window', 'Ventana')}</Th><Th right>{t('Effect', 'Efecto')}</Th><Th right>{t('Measures agreeing', 'Medidas que coinciden')}</Th><Th>{t('Context', 'Contexto')}</Th><Th>{t('Detail', 'Detalle')}</Th></tr></thead>
                  <tbody>{unitFlags.flatMap((f) => f.rows.map((r) => {
                    const tags = data.an.tags.filter((_, b) => (r[7] & (1 << b)) !== 0);
                    return (
                      <tr class="border-t border-white/[.05] align-top">
                        <td class="py-1.5 px-2 num">{f.y}</td><td class="py-1.5 px-2">{mName(f.m)}</td>
                        <td class="py-1.5 px-2"><span class="inline-block w-2 h-2 rounded-full mr-1.5" style={{ background: GCOL[f.g] }} /><span lang="en">{f.type}</span></td>
                        <td class="py-1.5 px-2 num text-ink-2">{data.an.windows[r[4]]}</td><td class="py-1.5 px-2 text-right num">{fmt(r[6], lang)}</td>
                        <td class="py-1.5 px-2 text-right num">{r[8]}</td>
                        <td class="py-1.5 px-2"><div class="flex flex-wrap gap-1">{tags.map((g) => <span class={`chip !py-0.5 ${g === 'candidate' ? '!text-sand !border-sand/40' : ''}`}>{tagName[g] ?? g}</span>)}</div></td>
                        <td class="py-1.5 px-2 text-ink-3 text-[12px]" lang="en">{r[10]}</td>
                      </tr>);
                  }))}</tbody>
                </table>
              </div>
            </Card>
          )}

          <Card title={t('How to read a flag', 'Cómo leer una señal')}>
            <ul class="mt-2 grid gap-1.5 text-[13.5px] text-ink-2 list-disc pl-5">
              <li>{t('A context tag explains a flag away: it falls at the change of instrument or the January 2017 step, the unit is dark, has few lit pixels or is very small, or the break is at the edge of the window. A flag with no tag is a candidate.', 'Una etiqueta de contexto explica la señal: cae en el cambio de instrumento o en el cambio de enero de 2017, la unidad está a oscuras, tiene pocos píxeles iluminados o es muy pequeña, o el quiebre está en el borde de la ventana. Una señal sin etiqueta es un candidato.')}</li>
              <li>{t('Corroboration counts how many of the four measures flag the same unit and year. The shortlist is the units with a candidate that three or more measures corroborate in the latest era.', 'La corroboración cuenta cuántas de las cuatro medidas marcan la misma unidad y año. La lista corta son las unidades con un candidato que tres o más medidas corroboran en la era más reciente.')}</li>
              <li>{t('A flag is counted once per measure, kind and year, even when several screening windows found it.', 'Una señal se cuenta una vez por medida, tipo y año, aunque varias ventanas de búsqueda la hayan encontrado.')}</li>
            </ul>
          </Card>
        </div>
      )}
    </div>
  );
}
