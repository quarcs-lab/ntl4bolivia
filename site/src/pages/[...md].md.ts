// <page>/index.md: a Markdown copy of every English page, advertised in its head (rel="alternate"
// type="text/markdown"). Built from the documents, the web data and the JSON API (src/server/ai.ts).
import type { APIRoute } from 'astro';
import { markdownPages } from '../server/ai';

export async function getStaticPaths() {
  const pages = await markdownPages();
  return Object.entries(pages).map(([route, body]) => ({ params: { md: `${route}index` }, props: { body } }));
}
export const GET: APIRoute = ({ props }) => new Response(props.body as string, { headers: { 'Content-Type': 'text/markdown; charset=utf-8' } });
