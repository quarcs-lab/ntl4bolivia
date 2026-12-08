// One place that turns a route into a link (paths under the site's base, /es/ for Spanish).
import type { Lang } from './format';
export type Route = 'home' | 'explore' | 'municipality' | 'learn' | 'story' | 'docs' | 'data' | 'cite' | 'about' | 'rankings' | 'compare'
  | 'validation' | 'anomalies' | 'which' | 'glossary' | 'methods' | 'evaluation' | 'findings' | 'ai' | 'apps' | 'monthly' | 'dictionary' | 'geo';
const base = () => (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/');
const PATHS: Record<Route, (a?: string) => string> = {
  home: () => '', explore: () => 'explore/', municipality: (id) => `municipality/${id}/`, learn: () => 'learn/',
  story: () => 'learn/pixel-to-panel/', which: () => 'learn/which-dataset/', glossary: () => 'learn/glossary/', docs: (a) => (a ? `docs/${a}/` : 'docs/'),
  data: (ds) => (ds && ds !== 'index' ? `data/${ds}/` : 'data/'), cite: () => 'cite/', about: () => 'about/', rankings: () => 'rankings/',
  compare: () => 'compare-series/', validation: () => 'validation/', anomalies: () => 'anomalies/',
  methods: () => 'methods/', evaluation: () => 'evaluation/', findings: () => 'findings/', ai: () => 'ai/', apps: () => 'gee-apps/', monthly: () => 'monthly/', dictionary: () => 'dictionary/',
  geo: (slug) => `learn/geometrics/${slug}/`,
};
/** English-only pages: the Spanish menu links to the English page. */
const EN_ONLY: Route[] = ['ai', 'geo'];
export const link = (r: Route, lang: Lang, arg?: string) => base() + (lang === 'es' && !EN_ONLY.includes(r) ? 'es/' : '') + PATHS[r](arg);
/** A link with a query string (e.g. ?ds=…). */
export const linkQ = (r: Route, lang: Lang, q: string, arg?: string) => link(r, lang, arg) + (q ? `?${q}` : '');
/** The same page in the other language. */
export function swapLang(pathname: string, to: Lang) {
  const b = base();
  const rest = pathname.startsWith(b) ? pathname.slice(b.length) : pathname.replace(/^\//, '');
  const bare = rest.replace(/^es(\/|$)/, '');
  return b + (to === 'es' ? 'es/' : '') + bare;
}
/** An absolute site path from a root-relative one (for data files and the like). */
export const asset = (p: string) => base() + p.replace(/^\//, '');
