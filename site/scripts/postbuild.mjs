// After `astro build` (and Pagefind): the sitemap. Every built page except those marked noindex (notices, 404),
// English and Spanish, with hreflang alternates. Usage: node scripts/postbuild.mjs [dist]
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const DIST = process.argv[2] || 'dist';
const SITE = (process.env.SITE_URL || 'https://quarcs-lab.github.io').replace(/\/$/, '') + (process.env.SITE_BASE || '/').replace(/\/?$/, '/');
const pages = [];
const walk = (d) => {
  for (const f of readdirSync(d)) {
    const p = join(d, f);
    if (statSync(p).isDirectory()) { if (!['_astro', 'pagefind', 'data', 'api', 'app-data', 'imagery', 'geolibre', 'mcp'].includes(relative(DIST, p))) walk(p); }
    else if (f === 'index.html') {
      const html = readFileSync(p, 'utf8');
      if (!/<meta name="robots" content="noindex"/.test(html)) pages.push(relative(DIST, d).split('\\').join('/'));
    }
  }
};
walk(DIST);
pages.sort();
const set = new Set(pages);
const day = new Date().toISOString().slice(0, 10);
const loc = (p) => SITE + (p ? `${p}/` : '');
const enOf = (p) => (p === 'es' ? '' : p.startsWith('es/') ? p.slice(3) : p);
const xml = ['<?xml version="1.0" encoding="UTF-8"?>',
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
  ...pages.map((p) => {
    const en = enOf(p), es = en ? `es/${en}` : 'es';
    const alt = set.has(en) && set.has(es)
      ? `\n    <xhtml:link rel="alternate" hreflang="en" href="${loc(en)}"/>\n    <xhtml:link rel="alternate" hreflang="es" href="${loc(es)}"/>` : '';
    return `  <url>\n    <loc>${loc(p)}</loc>\n    <lastmod>${day}</lastmod>${alt}\n  </url>`;
  }), '</urlset>', ''].join('\n');
writeFileSync(join(DIST, 'sitemap.xml'), xml);
console.log(`postbuild: sitemap.xml with ${pages.length} pages`);
