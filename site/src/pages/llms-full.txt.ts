// /llms-full.txt: the findings, the recommendation, the scorecard and every dataset's README and caveats in one file.
import { llmsFull } from '../server/ai';
export const GET = async () => new Response(await llmsFull(), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
