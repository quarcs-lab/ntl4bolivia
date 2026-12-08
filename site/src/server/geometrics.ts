// Build-time access to the geometrics articles' exported results (src/data/geometrics/<slug>.json, written by
// scripts/build_geometrics.py): facts, tables and the list of figures. A missing key fails the build.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { GEO_ARTICLES, geoArticle, colabUrl, fmtFact } from '../lib/geometricsArticles';

export interface GeoData {
  slug: string; notebook: string; geometrics: string;
  facts: Record<string, number | string | boolean>;
  tables: Record<string, { columns: string[]; rows: string[][] }>;
  figs: Record<string, { bytes: number; height: number | null }>;
}
const DIR = join(process.cwd(), 'src', 'data', 'geometrics');
const bySlug: Record<string, GeoData> = Object.fromEntries(GEO_ARTICLES
  .filter((a) => existsSync(join(DIR, `${a.slug}.json`)))
  .map((a) => [a.slug, JSON.parse(readFileSync(join(DIR, `${a.slug}.json`), 'utf8')) as GeoData]));

export function geoData(slug: string): GeoData {
  const d = bySlug[slug];
  if (!d) throw new Error(`geometrics: no results for "${slug}" (run npm run geometrics)`);
  return d;
}
/** The article a page belongs to, from its URL (/…/learn/geometrics/<slug>/). */
export function slugOf(pathname: string): string {
  const m = pathname.match(/learn\/geometrics\/([^/]+)/);
  if (!m || !geoArticle(m[1])) throw new Error(`geometrics: ${pathname} is not an article page`);
  return m[1];
}
export function fact(slug: string, k: string) {
  const f = geoData(slug).facts;
  if (!(k in f)) throw new Error(`geometrics: ${slug} has no fact "${k}"`);
  return f[k];
}
export function table(slug: string, id: string) {
  const t = geoData(slug).tables[id];
  if (!t) throw new Error(`geometrics: ${slug} has no table "${id}"`);
  return t;
}
export function figure(slug: string, id: string) {
  const f = geoData(slug).figs[id];
  if (!f) throw new Error(`geometrics: ${slug} has no figure "${id}"`);
  return f;
}
export const allGeoData = () => GEO_ARTICLES.filter((a) => bySlug[a.slug]).map((a) => bySlug[a.slug]);

/** The attributes of an MDX component tag: name="text", name={number} or a bare name (true). */
function attrs(s: string): Record<string, string | number | boolean> {
  const o: Record<string, string | number | boolean> = {};
  for (const m of s.matchAll(/(\w+)(?:=(?:"([^"]*)"|\{([^}]*)\}))?/g)) o[m[1]] = m[2] ?? (m[3] !== undefined ? Number(m[3]) : true);
  return o;
}

/**
 * An article as plain Markdown for AI tools (the site's index.md copies): every <N> becomes its formatted fact, every
 * <Table> a Markdown table, every <Fig> its caption and the URL of its Plotly JSON, and relative links absolute.
 * `abs` turns a site route into an absolute URL.
 */
export function articleMarkdown(slug: string, body: string, abs: (route: string) => string): string {
  const a = geoArticle(slug);
  if (!a) throw new Error(`geometrics: no article "${slug}"`);
  const route = ['learn', 'geometrics', slug];
  let md = body
    .replace(/<N\s+([^>]*?)\/>/g, (_, s) => {
      const o = attrs(s);
      return fmtFact(fact(slug, String(o.k)), { d: typeof o.d === 'number' ? o.d : undefined, p: !!o.p, pct: !!o.pct, abs: !!o.abs });
    })
    .replace(/<Table\s+([^>]*?)\/>/g, (_, s) => {
      const o = attrs(s);
      const t = table(slug, String(o.id));
      const row = (r: string[]) => `| ${r.map((c) => c.replace(/\|/g, '\\|')).join(' | ')} |`;
      return `${o.caption ? `${o.caption}\n\n` : ''}${row(t.columns)}\n|${t.columns.map(() => ' --- ').join('|')}|\n${t.rows.map(row).join('\n')}`;
    })
    .replace(/<Fig\s+([^>]*?)\/>/g, (_, s) => {
      const o = attrs(s);
      figure(slug, String(o.id));
      return `[Figure: ${o.caption ?? o.id} Interactive Plotly figure: ${abs(`geometrics/${slug}/${o.id}.json`)}]`;
    })
    .replace(/<\/?(details|summary)>/g, '')
    .replace(/\]\(((?:\.\.\/)+)([^)]*)\)/g, (_, up: string, rest: string) => `](${abs(route.slice(0, route.length - up.length / 3).concat(rest ? [rest] : []).join('/'))})`);
  md = md.replace(/\n{3,}/g, '\n\n').trim();
  return `# ${a.title}\n\n${a.lede}\n\nPage: ${abs(`learn/geometrics/${slug}/`)} · Notebook (Google Colab): ${colabUrl(a)} · geometrics ${geoData(slug).geometrics}\n\n${md}\n`;
}
