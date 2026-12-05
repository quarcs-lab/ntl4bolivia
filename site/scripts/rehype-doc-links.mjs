// NTL4Bolivia: cross-links inside the rendered documents.
//
// scripts/docs_sync.mjs writes src/content/techdocs/_links.json: for each dataset, which document defines
// each ID (QUALITY's L-codes, DECISIONS' D-codes) and where its DATA_GUIDE dictionary defines each
// variable; and the evaluation's criteria C1-C10 (evaluation/CRITERIA.md §3). This plugin then:
//   - gives each defining element an anchor: the QUALITY paragraph "**L03. ...**" (id="L03"), the
//     DECISIONS row (id="D07"), the dictionary row (id="var-ntl_mean"), the CRITERIA row (id="C4");
//   - links every other mention of a known ID, with its headline as a tooltip (C-codes go to the criteria);
//   - links inline `code` that names one of the dataset's variables to its dictionary row.
// Mentions in code blocks, headings, links and math are left alone. Links are root-relative (/docs/…);
// rehypeBaseLinks adds the base path afterwards.
import { readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const FILE = fileURLToPath(new URL('../src/content/techdocs/_links.json', import.meta.url));
let cache = { mtime: 0, reg: null };
function registry() {
  try {
    const { mtimeMs } = statSync(FILE);
    if (mtimeMs !== cache.mtime) cache = { mtime: mtimeMs, reg: JSON.parse(readFileSync(FILE, 'utf8')) };
  } catch { cache = { mtime: 0, reg: null }; }
  return cache.reg;
}

const ID = /\b(L\d{2}|D\d{2}|C\d{1,2})\b/g;
const SKIP = new Set(['a', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'svg', 'math']);
const text = (n) => (n.type === 'text' ? n.value : (n.children || []).map(text).join(''));
const isKatex = (n) => [].concat(n.properties?.className || []).some((c) => String(c).startsWith('katex'));
const elems = (n) => (n.children || []).filter((c) => c.type === 'element');

export default function rehypeDocLinks() {
  return (tree, file) => {
    const fm = file.data?.astro?.frontmatter;
    const reg = registry();
    if (!reg || !fm?.dataset || !fm?.doc) return;
    const own = reg[fm.dataset] ?? { ids: {}, vars: {} };   // a dataset's registry, or none (shared, evaluation, project)
    const C = reg._criteria;
    const lookup = (id) => (id[0] === 'C' ? (C[id] ? { href: `/docs/evaluation/criteria/#${id}`, title: C[id].title } : null)
      : own.ids[id] ? { href: `/docs/${fm.dataset}/${own.ids[id].doc}/#${id}`, title: own.ids[id].title } : null);

    const linkText = (node) => {
      const s = node.value, out = [];
      let last = 0;
      for (const m of s.matchAll(ID)) {
        const hit = lookup(m[1]);
        if (!hit) continue;
        if (m.index > last) out.push({ type: 'text', value: s.slice(last, m.index) });
        out.push({ type: 'element', tagName: 'a', properties: { href: hit.href, className: ['doc-ref'], title: hit.title }, children: [{ type: 'text', value: m[1] }] });
        last = m.index + m[1].length;
      }
      if (!out.length) return null;
      if (last < s.length) out.push({ type: 'text', value: s.slice(last) });
      return out;
    };

    const used = new Set();
    let inDict = false;   // inside DATA_GUIDE §7 (the statistics and the variable dictionary)
    const anchorOf = (node) => {
      // QUALITY: a paragraph opening with **L03. …**
      if (node.tagName === 'p' && fm.doc === 'quality') {
        const first = elems(node)[0];
        const m = first?.tagName === 'strong' && node.children[0] === first && text(first).match(/^(L\d{2})\./);
        if (m && own.ids[m[1]]?.doc === 'quality') return [m[1], first];
      }
      if (node.tagName !== 'tr') return null;
      const tds = elems(node);
      const t0 = tds[0] ? text(tds[0]).trim() : '';
      if (fm.doc === 'decisions' && /^D\d{2}$/.test(t0) && own.ids[t0]?.doc === 'decisions') return [t0, tds[0]];
      if (fm.dataset === 'evaluation' && fm.doc === 'criteria' && /^C\d{1,2}$/.test(t0) && C[t0]) return [t0, tds[0]];
      if (inDict && tds[1]) {
        const code = elems(tds[1])[0];
        const name = code?.tagName === 'code' ? text(code).trim() : '';
        if (own.vars[name]?.anchor === `var-${name}`) return [`var-${name}`, tds[1]];
      }
      return null;
    };
    const walk = (node, skip) => {
      if (!node.children) return;
      const a = anchorOf(node);
      if (a && !used.has(a[0])) { used.add(a[0]); node.properties.id = a[0]; skip = a[1]; }
      const kids = [];
      for (const child of node.children) {
        if (child.tagName === 'h2' && fm.doc === 'data-guide') inDict = /^7\.\s*(The statistics|Variable dictionary)/.test(text(child).trim());
        if (child === skip) { kids.push(child); continue; }
        if (child.type === 'text') { const r = linkText(child); r ? kids.push(...r) : kids.push(child); continue; }
        if (child.type !== 'element') { kids.push(child); continue; }
        if (child.tagName === 'code' && node.tagName !== 'pre' && !SKIP.has(node.tagName)) {
          const hit = own.vars[text(child).trim()];
          if (hit) {
            kids.push({ type: 'element', tagName: 'a', properties: { href: `/docs/${fm.dataset}/data-guide/#${hit.anchor}`, className: ['var-ref'], title: hit.title }, children: [child] });
            continue;
          }
        }
        if (!SKIP.has(child.tagName) && !isKatex(child)) walk(child, skip);
        kids.push(child);
      }
      node.children = kids;
    };
    walk(tree, null);
  };
}
