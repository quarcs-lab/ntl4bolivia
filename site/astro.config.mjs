// NTL4Bolivia site. Static output; English at /, Spanish at /es/ (thin route files share one view).
import { defineConfig } from 'astro/config';
import preact from '@astrojs/preact';
import mdx from '@astrojs/mdx';
import tailwindcss from '@tailwindcss/vite';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import rehypeDocLinks from './scripts/rehype-doc-links.mjs';

const BASE = process.env.SITE_BASE || '/';

/** Root-relative links in the rendered pipeline docs (/docs/…, /data/…) get the site's base path. */
function rehypeBaseLinks() {
  const prefix = BASE.replace(/\/$/, '');
  const walk = (node) => {
    if (node.type === 'element' && node.tagName === 'a' && typeof node.properties?.href === 'string'
        && node.properties.href.startsWith('/') && !node.properties.href.startsWith('//')) {
      node.properties.href = prefix + node.properties.href;
    }
    (node.children || []).forEach(walk);
  };
  return (tree) => { if (prefix) walk(tree); };
}

export default defineConfig({
  site: process.env.SITE_URL || 'https://quarcs-lab.github.io',
  base: BASE,
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  integrations: [preact(), mdx()],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [[rehypeKatex, { strict: false, throwOnError: false }], rehypeDocLinks, rehypeBaseLinks],
    shikiConfig: { theme: 'github-dark-dimmed' },
  },
  vite: { plugins: [tailwindcss()] },
});
