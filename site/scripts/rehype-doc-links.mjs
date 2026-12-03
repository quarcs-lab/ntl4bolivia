// NTL4Bolivia — cross-links inside the rendered pipeline docs.
//
// scripts/docs_sync.mjs writes src/content/techdocs/_links.json: for each series, which document
// defines each ID (QUALITY L-codes, DECISIONS D-codes, CLAIMS ids such as VAL-01) and where the
// DATA_GUIDE dictionary defines each variable. This plugin then:
//   - gives each defining table row an anchor (id="L03", id="var-ntl_pw_mean");
//   - links every other mention of a known ID, with the row's headline as a tooltip;
//   - links inline `code` that names a variable to its dictionary row.
// Mentions in code blocks, headings, links and math are left alone. In one series' docs, an ID
// written right after the other series' name ("VIIRS-like D29") links to that series' docs.
// Links are root-relative (/docs/…); rehypeBaseLinks adds the base path afterwards.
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

const ID = /\b(L\d{2}|D\d{2}|[A-Z]{2,6}-\d{2}[a-z]?)\b/g;
const NAME = { 'viirs-like': 'VIIRS-like', 'dmsp-like': 'DMSP-like' };
const SKIP = new Set(['a', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'svg', 'math']);
const text = (n) => (n.type === 'text' ? n.value : (n.children || []).map(text).join(''));
const isKatex = (n) => [].concat(n.properties?.className || []).some((c) => String(c).startsWith('katex'));

export default function rehypeDocLinks() {
  return (tree, file) => {
    const fm = file.data?.astro?.frontmatter;
    const reg = registry();
    // a reharmonized package's docs cite the published package they start from (its QUALITY L-codes,
    // DECISIONS D-codes, variables): those mentions link to that package's docs
    const ds = fm?.dataset?.replace(/-reharmonized$/, '');
    if (!reg || !ds || !fm?.doc || !reg[ds]) return;
    const rh = ds !== fm.dataset;
    const other = ds === 'viirs-like' ? 'dmsp-like' : 'viirs-like';
    const href = (d, doc, hash) => `/docs/${d}/${doc}/#${hash}`;

    // which series does an ID at position i of this string belong to?
    const seriesAt = (s, i) => {
      const before = s.slice(Math.max(0, i - 60), i).split(/[.;]\s/).pop();
      const o = before.lastIndexOf(NAME[other]), own = before.lastIndexOf(NAME[ds]);
      return o >= 0 && o > own ? other : ds;
    };

    const linkText = (node) => {
      const s = node.value;
      const out = [];
      let last = 0;
      for (const m of s.matchAll(ID)) {
        const d = seriesAt(s, m.index);
        const hit = reg[d].ids[m[1]];
        if (!hit) continue;
        if (m.index > last) out.push({ type: 'text', value: s.slice(last, m.index) });
        out.push({
          type: 'element', tagName: 'a',
          properties: { href: href(d, hit.doc, m[1]), className: ['doc-ref'], title: d === ds ? hit.title : `${NAME[d]}: ${hit.title}` },
          children: [{ type: 'text', value: m[1] }],
        });
        last = m.index + m[1].length;
      }
      if (!out.length) return null;
      if (last < s.length) out.push({ type: 'text', value: s.slice(last) });
      return out;
    };

    const used = new Set();
    let inDict = false; // inside DATA_GUIDE §7, the variable dictionary
    const walk = (node, skipCell) => {
      if (!node.children) return;
      // a defining row: its first cell is an ID this document owns, or a dictionary variable
      if (node.tagName === 'tr') {
        const first = node.children.find((c) => c.type === 'element');
        const t = first ? text(first).trim() : '';
        const own = reg[ds].ids[t];
        const names = first ? [...t.matchAll(/[a-z][a-z0-9_]*/g)].map((m) => m[0]) : [];
        const v = inDict && names.length && reg[ds].vars[names[0]];
        const anchor = rh ? null : own && own.doc === fm.doc ? t : v && v.anchor === `var-${names[0]}` && first.children?.some((c) => c.tagName === 'code') ? v.anchor : null;
        if (anchor && !used.has(anchor)) { used.add(anchor); node.properties.id = anchor; skipCell = first; }
      }
      const kids = [];
      for (const child of node.children) {
        if (child.tagName === 'h2' && fm.doc === 'data-guide') inDict = /^7\.\s*Variable dictionary/.test(text(child).trim());
        if (child === skipCell) { kids.push(child); continue; }
        if (child.type === 'text') { const r = linkText(child); r ? kids.push(...r) : kids.push(child); continue; }
        if (child.type !== 'element') { kids.push(child); continue; }
        // inline code naming a variable → its dictionary row
        if (child.tagName === 'code' && node.tagName !== 'pre' && !SKIP.has(node.tagName)) {
          const name = text(child).trim();
          const hit = reg[ds].vars[name];
          if (hit) {
            kids.push({ type: 'element', tagName: 'a', properties: { href: href(ds, 'data-guide', hit.anchor), className: ['var-ref'], title: hit.title }, children: [child] });
            continue;
          }
        }
        if (!SKIP.has(child.tagName) && !isKatex(child)) walk(child, skipCell);
        kids.push(child);
      }
      node.children = kids;
    };
    walk(tree, null);
  };
}
