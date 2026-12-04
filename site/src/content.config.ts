import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// The datasets' Markdown documents and the project's (shared, evaluation, findings), copied by
// scripts/docs_sync.mjs (never edited here). `dataset` is a dataset id, or 'shared', 'evaluation', 'project'.
const techdocs = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/techdocs' }),
  schema: z.object({
    title: z.string(), title_es: z.string(), dataset: z.string(), doc: z.string(),
    group: z.enum(['core', 'teaching', 'audit']), order: z.number(), source: z.string(), source_url: z.string(), sha256: z.string(),
  }),
});
export const collections = { techdocs };
