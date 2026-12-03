// Everything a municipality profile needs, computed from the web data (at build time on the site,
// in the browser in the claude.ai preview), so both builds show the same numbers.
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
import type { Agg, Core, Meta } from './data';
import type { DS } from './eras';
import { ranks } from './stats';

export type ProfileData = ReturnType<typeof buildProfile>;

/** core and agg hold the panels to profile (the site passes all four; the preview may pass fewer). */
export function buildProfile(id: string, meta: Meta, core: Partial<Record<DS, Core>>, agg: Partial<Record<DS, Agg>>, unit: any, topo: any) {
  const i = meta.units.findIndex((u) => u.i === id);
  const u = meta.units[i];
  const dsList = Object.keys(core) as DS[];
  const per = Object.fromEntries(dsList.map((ds) => {
    const C = core[ds]!, A = agg[ds]!;
    const series = Object.fromEntries(C.vars.map((v) => [v, C.data[v][i]]));
    // reharmonized: the unit's 95 % bounds and its two links (total light, PW mean)
    const lo = C.lo ? Object.fromEntries(C.vars.map((v) => [v, C.lo![v][i]])) : null;
    const hi = C.hi ? Object.fromEntries(C.vars.map((v) => [v, C.hi![v][i]])) : null;
    const lnk = C.link ? { sum: C.link.sum[i], pw: C.link.pw[i] } : null;
    const rank = meta.years.map((_, j) => ranks(C.data.ntl_pw_mean.map((r) => r[j])).rank[i]);
    const members = meta.units.map((x, k) => [x, k] as const).filter(([x]) => x.d === u.d).map(([, k]) => k);
    const deptRank = meta.years.map((_, j) => { const r = ranks(members.map((k) => C.data.ntl_pw_mean[k][j])); return r.rank[members.indexOf(i)]; });
    return [ds, { series, lo, hi, link: lnk, rank, deptRank, deptN: members.length, dept: A.dept[String(u.d)], nat: A.nat }];
  })) as Record<DS, any>;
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
