// One place that turns a route into a link: paths on the web build, #hash routes in the preview.
import type { Lang } from './format';
export type Route = 'home' | 'explore' | 'municipality' | 'learn' | 'story' | 'docs' | 'data' | 'cite' | 'about' | 'rankings' | 'compare' | 'validation' | 'anomalies' | 'which' | 'glossary' | 'methods' | 'original';
type Linker = (route: Route, lang: Lang, arg?: string) => string;
const base = () => (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/');
const PATHS: Record<Route, (a?: string) => string> = {
  home: () => '', explore: () => 'explore/', municipality: (id) => `municipality/${id}/`, learn: () => 'learn/',
  story: () => 'learn/pixel-to-panel/', which: () => 'learn/which-measure/', glossary: () => 'learn/glossary/', docs: (a) => (a ? `docs/${a}/` : 'docs/'),
  data: (ds) => `data/${ds || 'viirs-like-reharmonized'}/`, cite: () => 'cite/', about: () => 'about/', rankings: () => 'rankings/',
  compare: () => 'compare-series/', validation: () => 'validation/', anomalies: () => 'anomalies/',
  methods: () => 'methods/', original: () => 'original/',
};
let linker: Linker = (r, lang, a) => base() + (lang === 'es' ? 'es/' : '') + PATHS[r](a);
export const setLinker = (l: Linker) => { linker = l; };
export const link = (r: Route, lang: Lang, arg?: string) => linker(r, lang, arg);
/** The same page in the other language (web build only). */
export function swapLang(pathname: string, to: Lang) {
  const b = base();
  const rest = pathname.startsWith(b) ? pathname.slice(b.length) : pathname.replace(/^\//, '');
  const bare = rest.replace(/^es(\/|$)/, '');
  return b + (to === 'es' ? 'es/' : '') + bare;
}

// Links with a query string (the preview's #hash routes cannot carry one: it is dropped there).
let preview = false;
export const setPreview = (b: boolean) => { preview = b; };
export const isPreview = () => preview;
export const linkQ = (r: Route, lang: Lang, q: string, arg?: string) => link(r, lang, arg) + (preview || !q ? '' : `?${q}`);
