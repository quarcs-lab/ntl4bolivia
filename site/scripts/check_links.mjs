// Every internal link of the built site resolves: in the HTML pages (href and src, with #anchors checked against
// the target's ids), and every site URL in llms.txt, llms-full.txt, the API index and the Markdown copies.
// Usage: SITE_BASE=/ntl4bolivia/ node scripts/check_links.mjs [dist]
import { readdirSync, readFileSync, statSync, existsSync } from 'node:fs';
import { join, relative, dirname } from 'node:path';

const DIST = process.argv[2] || 'dist';
const BASE = (process.env.SITE_BASE || '/').replace(/\/?$/, '/');
const ORIGIN = (process.env.SITE_URL || 'https://quarcs-lab.github.io').replace(/\/$/, '');
const SITE = ORIGIN + BASE;
// Other project sites on the same GitHub Pages origin: GDO-Bolivia and geo4bolivia's documentation (src/lib/gdo.ts),
// and the geometrics package's (src/lib/geometricsArticles.ts). They are external sites, checked by their own builds;
// any other URL on the origin outside BASE is still broken.
const SIBLINGS = ['/gdo4bolivia/', '/geo4bolivia/', '/geometrics/'].map((p) => ORIGIN + p);
const sibling = (u) => SIBLINGS.some((s) => u.startsWith(s));
const SKIP_DIRS = new Set(['_astro', 'pagefind', 'imagery']);
const html = [], md = [];
const walk = (d) => {
  for (const f of readdirSync(d)) {
    const p = join(d, f);
    if (statSync(p).isDirectory()) { if (!SKIP_DIRS.has(relative(DIST, p))) walk(p); }
    else if (f.endsWith('.html')) html.push(p);
    else if (f === 'index.md') md.push(p);
  }
};
walk(DIST);
const ids = new Map();
const idsOf = (file) => {
  if (!ids.has(file)) {
    const s = existsSync(file) ? readFileSync(file, 'utf8') : '';
    ids.set(file, new Set([...s.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])));
  }
  return ids.get(file);
};
/** A site path (under BASE, without query) -> the file that serves it, or null. */
const target = (path) => {
  let p = decodeURIComponent(path.slice(BASE.length));
  if (p === '' || p.endsWith('/')) p += 'index.html';
  const f = join(DIST, p);
  if (existsSync(f) && statSync(f).isFile()) return f;
  if (existsSync(join(f, 'index.html'))) return join(f, 'index.html');
  return null;
};
const bad = [];
let n = 0;
const check = (from, href) => {
  if (!href || /^(mailto:|tel:|javascript:|data:)/.test(href)) return;
  let path, hash = '';
  if (href.startsWith(SITE)) href = BASE + href.slice(SITE.length);
  if (sibling(href)) return;                                          // another project site: external
  if (href.startsWith(ORIGIN + '/')) { bad.push([relative(DIST, from), href, 'on this site but outside the base path']); return; }
  if (/^https?:/.test(href) || href.startsWith('//')) return;          // external: not checked here
  if (href.startsWith('#')) { path = null; hash = href.slice(1); }
  else {
    const u = new URL(href, `http://x${BASE}${relative(DIST, from).split('\\').join('/')}`);
    path = href.startsWith('/') ? href.split(/[?#]/)[0] : u.pathname; hash = (href.split('#')[1] || '');
    if (!path.startsWith(BASE)) { bad.push([from, href, 'outside the base path']); return; }
  }
  n++;
  const file = path === null ? from : target(path);
  if (!file) { bad.push([relative(DIST, from), href, 'missing']); return; }
  if (hash && file.endsWith('.html') && !/^:~:/.test(hash) && !idsOf(file).has(decodeURIComponent(hash))) bad.push([relative(DIST, from), href, 'no such anchor']);
};
for (const f of html) {
  const s = readFileSync(f, 'utf8');
  if (/<meta http-equiv="refresh"/.test(s) && /noindex/.test(s)) { /* notices still checked */ }
  for (const m of s.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const h = m[1].replace(/&amp;|&#38;|&#x26;/gi, '&');   // an escaped & of a query string is not an anchor
    if (h.includes('{') || h.startsWith('#') && h.length === 1) continue;
    check(f, h);
  }
}
const allUrls = (text) => [...text.matchAll(/https?:\/\/[^\s)<>"'`\]]+/g)].map((m) => m[0].replace(/[.,;:]+$/, '')).filter((u) => !u.includes('{'));
const urlsIn = (text) => allUrls(text).filter((u) => u.startsWith(SITE));
const api = [];
const walkApi = (d) => { for (const f of readdirSync(d)) { const p = join(d, f); if (statSync(p).isDirectory()) walkApi(p); else if (/\.(json|html)$/.test(f)) api.push(p); } };
if (existsSync(join(DIST, 'api'))) walkApi(join(DIST, 'api'));
const texts = [join(DIST, 'llms.txt'), join(DIST, 'llms-full.txt'), join(DIST, 'robots.txt'), join(DIST, 'sitemap.xml'), ...api, ...md];
for (const f of texts) {
  const text = readFileSync(f, 'utf8');
  for (const u of allUrls(text)) if (u.startsWith(ORIGIN + '/') && !u.startsWith(SITE) && !sibling(u)) bad.push([relative(DIST, f), u, 'on this site but outside the base path']);
  for (const u of urlsIn(text)) {
    const p = BASE + u.slice(SITE.length).split(/[?#]/)[0];
    n++;
    if (!target(p)) bad.push([relative(DIST, f), u, 'missing']);
  }
}
const uniq = [...new Map(bad.map((b) => [b.join(' '), b])).values()];
console.log(`check_links: ${n.toLocaleString('en')} links in ${html.length} HTML pages and ${texts.length} text files (llms, robots, sitemap, the API, the Markdown copies); ${uniq.length} broken`);
for (const [f, h, why] of uniq.slice(0, 60)) console.log(`  ${f}: ${h} (${why})`);
process.exit(uniq.length ? 1 : 0);
