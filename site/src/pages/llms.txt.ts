// /llms.txt (llmstxt.org): what NTL4Bolivia is, the rules an AI assistant must follow, and where everything is.
import { llmsTxt } from '../server/ai';
export const GET = () => new Response(llmsTxt(), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
