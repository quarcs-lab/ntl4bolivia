export function quantile(sorted: number[], p: number) {
  if (!sorted.length) return null;
  const i = (sorted.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}
export const finite = (a: (number | null)[]) => a.filter((v): v is number => v !== null && v !== undefined && Number.isFinite(v));
/** p10, p25, p50, p75, p90 per year of a units × years cube. With missingLow (the reharmonized panels,
 *  where a missing value means the source is dark), a missing unit counts as the dimmest: a percentile
 *  that falls among the missing units is null, never computed from the units that have a value. */
export function bands(rows: (number | null)[][], years: number[], missingLow = false) {
  return years.map((y, j) => {
    const col = finite(rows.map((r) => r[j])).sort((a, b) => a - b);
    const nMiss = missingLow ? rows.length - col.length : 0;
    const q = (p: number) => {
      if (!nMiss) return quantile(col, p);
      const pos = p * (rows.length - 1) - nMiss;
      if (pos < 0 || !col.length) return null;
      const lo = Math.floor(pos), hi = Math.min(Math.ceil(pos), col.length - 1);
      return col[lo] + (col[hi] - col[lo]) * (pos - lo);
    };
    return { year: y, p10: q(0.1), p25: q(0.25), p50: q(0.5), p75: q(0.75), p90: q(0.9) };
  });
}
/** Rank (1 = highest) of each index for one column; nulls get null. Ties share the better rank. */
export function ranks(col: (number | null)[]) {
  const idx = col.map((v, i) => [v, i] as const).filter(([v]) => v !== null && Number.isFinite(v as number)) as [number, number][];
  idx.sort((a, b) => b[0] - a[0]);
  const r: (number | null)[] = col.map(() => null);
  let prev = NaN, prevRank = 0;
  idx.forEach(([v, i], k) => { const rk = v === prev ? prevRank : k + 1; r[i] = rk; prev = v; prevRank = rk; });
  return { rank: r, n: idx.length };
}
