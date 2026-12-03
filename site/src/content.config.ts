import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// The pipelines' Markdown, copied by scripts/docs_sync.mjs (never edited here).
const techdocs = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/techdocs' }),
  schema: z.object({
    title: z.string(), title_es: z.string(), dataset: z.enum(['viirs-like', 'dmsp-like', 'viirs-like-reharmonized', 'dmsp-like-reharmonized']), doc: z.string(),
    group: z.enum(['core', 'teaching', 'audit']), order: z.number(), source: z.string(), source_url: z.string(), sha256: z.string(),
  }),
});
export const collections = { techdocs };
