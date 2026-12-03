export function quantile(sorted: number[], p: number) {
  if (!sorted.length) return null;
  const i = (sorted.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}
export const finite = (a: (number | null)[]) => a.filter((v): v is number => v !== null && v !== undefined && Number.isFinite(v));
export function bands(rows: (number | null)[][], years: number[]) {
  // rows: units × years. Returns p10, p25, p50, p75, p90 per year.
  return years.map((y, j) => {
    const col = finite(rows.map((r) => r[j])).sort((a, b) => a - b);
    return { year: y, p10: quantile(col, 0.1), p25: quantile(col, 0.25), p50: quantile(col, 0.5), p75: quantile(col, 0.75), p90: quantile(col, 0.9) };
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
