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
// The Learn tab's geometrics articles (one MDX file per slug of scripts/geometrics_articles.json; their numbers, tables
// and figures come from src/data/geometrics/ and public/geometrics/, written by scripts/build_geometrics.py).
const geometrics = defineCollection({
  loader: glob({ pattern: '*.mdx', base: './src/content/geometrics' }),
  schema: z.object({ description: z.string() }),
});
export const collections = { techdocs, geometrics };
