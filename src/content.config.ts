import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const wiki = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/wiki' }),
  schema: z.object({
    title: z.string(),
    description: z.string().optional(),
    dokuwikiId: z.string(),
    section: z.string(),
    movedTo: z.string().optional(),
    hideToc: z.boolean().optional(),
    isIndex: z.boolean().optional(),
    lastModified: z.string().optional(),
  }),
});

export const collections = { wiki };
