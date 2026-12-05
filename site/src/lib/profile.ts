// Everything a municipality profile needs at first paint, computed at build time from the web data: for each of the
// four datasets, the statistics in PROFILE_STATS (the two evaluated ones and total light) with ranks, department and
// Bolivia lines, and for a reharmonized dataset their 95 % bounds and the unit's two links (area, people). Every other
// statistic is fetched in the browser from unit/<ine>.json when it is picked.
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
import type { Agg, Core, Meta, UnitFile, Values } from './data';
import type { DatasetId, Family, StatId } from './eras';
import { ranks } from './stats';

/** The statistics embedded in every profile page. */
export const PROFILE_STATS: StatId[] = ['ntl_mean', 'ntl_pw', 'ntl_sum'];
export type UnitLink = { ln: number; sd: number; csd: number; id: number };
export type PanelRow = { series: Record<StatId, Values>; lo: Record<StatId, Values> | null; hi: Record<StatId, Values> | null;
  /** the unit's link of each family and its flag_rh_dark per year (reharmonized only) */
  link: Partial<Record<Family, UnitLink>> | null; dark: Partial<Record<Family, number[]>> | null;
  /** rank among the 343 units (1 = highest value) and within the department, per statistic and year */
  rank: Record<StatId, (number | null)[]>; deptRank: Record<StatId, (number | null)[]>; deptN: number;
  dept: Record<StatId, Values>; nat: Record<StatId, Values> };
export type ProfileData = ReturnType<typeof buildProfile>;

export function buildProfile(id: string, meta: Meta, core: Record<DatasetId, Core>, agg: Record<DatasetId, Agg>, unit: UnitFile, topo: any) {
  const i = meta.units.findIndex((u) => u.i === id);
  if (i < 0) throw new Error(`profile: no unit ${id}`);
  const u = meta.units[i];
  const members = meta.units.map((x, k) => [x, k] as const).filter(([x]) => x.d === u.d).map(([, k]) => k);
  const per = Object.fromEntries((Object.keys(core) as DatasetId[]).map((k) => {
    const C = core[k], A = agg[k];
    const pick = (cube?: Record<string, Values[]>) => (cube ? Object.fromEntries(Object.keys(cube).map((v) => [v, cube[v][i]])) : null);
    const by = <T,>(f: (st: StatId) => T) => Object.fromEntries(C.stats.map((st) => [st, f(st)])) as Record<StatId, T>;
    const L = C.link;
    const fam = (f: (l: NonNullable<typeof L>[Family]) => any) => (L ? Object.fromEntries((Object.keys(L) as Family[]).map((x) => [x, f(L[x])])) : null);
    const row: PanelRow = { series: pick(C.data)!, lo: pick(C.lo), hi: pick(C.hi),
      link: fam((l) => ({ ln: l!.ln[i], sd: l!.sd[i], csd: l!.csd[i], id: l!.id[i] })), dark: fam((l) => l!.dark[i]),
      rank: by((st) => meta.years.map((_, j) => ranks(C.data[st].map((r) => r[j])).rank[i])),
      deptRank: by((st) => meta.years.map((_, j) => ranks(members.map((m) => C.data[st][m][j])).rank[members.indexOf(i)])),
      deptN: members.length, dept: by((st) => A.dept[String(u.d)][st]), nat: by((st) => A.nat[st]) };
    return [k, row];
  })) as Record<DatasetId, PanelRow>;
  return { unit: u, deptName: meta.depts.find((d) => d.code === u.d)!.name, per, census: unit.census, assets: unit.assets, atlas: unit.atlas,
    atlasMeta: meta.atlas, anomalies: unit.anomalies, locator: locator(topo, id, u.d, meta), sharedName: meta.shared_names.includes(u.n) };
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
