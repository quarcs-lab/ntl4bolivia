// Everything a municipality profile needs, computed at build time from the web data, for the ten panel keys:
// the eight datasets (their measure, with lo/hi and the link when reharmonized) and the two series'
// auxiliaries (total light, lit share, light per person, ...: the source's original scale).
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
import type { Agg, Core, Meta } from './data';
import { isSeries, type DS } from './eras';
import { ranks } from './stats';

export type PanelRow = { series: Record<string, (number | null)[]>; lo: Record<string, (number | null)[]> | null; hi: Record<string, (number | null)[]> | null;
  link: { ln: number; sd: number; csd: number; id: number } | null; dark: number[] | null;
  /** the rank (1 = brightest) of the panel's headline (a dataset's measure; total light for a series), per year */
  rank: (number | null)[]; deptRank: (number | null)[]; deptN: number; dept: Record<string, (number | null)[]>; nat: Record<string, (number | null)[]> };
export type ProfileData = ReturnType<typeof buildProfile>;

export function buildProfile(id: string, meta: Meta, core: Partial<Record<DS, Core>>, agg: Partial<Record<DS, Agg>>, unit: any, topo: any) {
  const i = meta.units.findIndex((u) => u.i === id);
  if (i < 0) throw new Error(`profile: no unit ${id}`);
  const u = meta.units[i];
  const members = meta.units.map((x, k) => [x, k] as const).filter(([x]) => x.d === u.d).map(([, k]) => k);
  const per = Object.fromEntries((Object.keys(core) as DS[]).map((k) => {
    const C = core[k]!, A = agg[k]!;
    const head = isSeries(k) ? 'ntl_sum' : meta.datasets[k].measure;
    const pick = (cube?: Record<string, (number | null)[][]>) => (cube ? Object.fromEntries(Object.keys(cube).map((v) => [v, cube[v][i]])) : null);
    const rank = meta.years.map((_, j) => ranks(C.data[head].map((r) => r[j])).rank[i]);
    const deptRank = meta.years.map((_, j) => ranks(members.map((m) => C.data[head][m][j])).rank[members.indexOf(i)]);
    const L = C.link;
    const row: PanelRow = { series: pick(C.data)!, lo: pick(C.lo), hi: pick(C.hi),
      link: L ? { ln: L.ln[i], sd: L.sd[i], csd: L.csd[i], id: L.id[i] } : null, dark: L ? L.dark[i] : null,
      rank, deptRank, deptN: members.length, dept: A.dept[String(u.d)], nat: A.nat };
    return [k, row];
  })) as Record<DS, PanelRow>;
  return { unit: u, deptName: meta.depts.find((d) => d.code === u.d)!.name, per, census: unit.census, assets: unit.assets, atlas: unit.atlas,
    atlasMeta: meta.atlas, anomalies: unit.anomalies as Record<string, { y: number; w: string; t: string; tag: string; c: number }[]>,
    locator: locator(topo, id, u.d, meta), sharedName: meta.shared_names.includes(u.n) };
}

/** A small locator map: Bolivia, the department, the unit (SVG path strings). */
export function locator(topo: any, id: string, dcode: number, meta: Meta, w = 220, h = 250) {
  const nation = feature(topo, topo.objects.nation) as any;
  const depts = feature(topo, topo.objects.dept) as any;
  const muns = feature(topo, topo.objects.mun) as any;
  const proj = geoMercator().fitExtent([[6, 6], [w - 6, h - 6]], nation);
  const path = geoPath(proj).digits(0);
  const dname = meta.depts.find((d) => d.code === dcode)!.name;
  const unitF = muns.features.find((f: any) => f.properties.ine_mun_id === id);
  const [cx, cy] = proj(meta.units.find((x) => x.i === id)!.c as [number, number]) as [number, number];
  return { w, h, nation: path(nation) || '',
    dept: path(depts.features.find((f: any) => f.properties.dept === dname)) || '', unit: path(unitF) || '', cx: Math.round(cx), cy: Math.round(cy) };
}
