// /robots.txt: every crawler, AI crawlers included, may read everything (owner's decision, Phase 5).
import { url } from '../server/ai';
export const GET = () => new Response(`# NTL4Bolivia: open data (CC BY 4.0). All crawlers welcome, AI crawlers included.
User-agent: *
Allow: /

Sitemap: ${url('sitemap.xml')}
# For AI tools: ${url('llms.txt')} (summary and rules) and ${url('llms-full.txt')} (everything in one file)
`, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
