// The Learn tab's geometrics articles (scripts/geometrics_articles.json): NTL4Bolivia analysed with the geometrics
// package, one article per method family plus a case study, each replicated by a Colab notebook (notebooks/07-15).
import registry from '../../scripts/geometrics_articles.json';

export interface GeoArticle {
  slug: string; notebook: string; title: string; short: string; lede: string;
  datasets: string[]; years: string; methods: string[];
  figs: Record<string, string>; tables: Record<string, string>;
}
export const GEOMETRICS_VERSION: string = registry.geometrics;
export const GEO_ARTICLES: GeoArticle[] = registry.articles as GeoArticle[];
export const geoArticle = (slug: string) => GEO_ARTICLES.find((a) => a.slug === slug);
const REPO = 'https://github.com/quarcs-lab/ntl4bolivia';
export const colabUrl = (a: GeoArticle) => `https://colab.research.google.com/github/quarcs-lab/ntl4bolivia/blob/main/notebooks/${a.notebook}`;
export const notebookUrl = (a: GeoArticle) => `${REPO}/blob/main/notebooks/${a.notebook}`;
export const GEOMETRICS_URL = 'https://quarcs-lab.github.io/geometrics/';

/** How the articles print a number: `d` decimals, a p-value, a percentage, or three significant digits. */
export function fmtFact(v: unknown, o: { d?: number; p?: boolean; pct?: boolean; abs?: boolean } = {}): string {
  if (typeof v === 'string') return v;
  if (typeof v === 'boolean') return v ? 'yes' : 'no';
  if (typeof v !== 'number' || !Number.isFinite(v)) throw new Error(`fmtFact: not a number: ${String(v)}`);
  let x = o.abs ? Math.abs(v) : v;
  const minus = (s: string) => s.replace(/^-/, '−');
  if (o.p) return x < 0.001 ? '< 0.001' : x.toFixed(3);
  if (o.pct) { x *= 100; return minus(`${x.toFixed(o.d ?? 0)} %`); }
  if (o.d !== undefined) return minus(x.toLocaleString('en-US', { minimumFractionDigits: o.d, maximumFractionDigits: o.d }));
  if (Number.isInteger(x)) return minus(Math.abs(x) < 10000 ? String(x) : x.toLocaleString('en-US')); // years stay 2004
  const s = Number(x.toPrecision(3));
  return minus(Math.abs(s) >= 1000 ? s.toLocaleString('en-US') : String(s));
}
