import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// 注意：glob pattern 不支持 {md,mdx} 大括号展开，必须用两个 loader 或 **/*
// 这里用 **/* 收全部，再靠 schema 校验
const blog = defineCollection({
  loader: glob({ pattern: '**/index.*', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()).default([]),
    // 保留原始 URL（glob loader 会把 id 转小写，不能直接当路径用）
    url_path: z.string(),
    authors: z.any().optional(),
    keywords: z.any().optional(),
    slug: z.string().optional(),
  }),
});

const docs = defineCollection({
  loader: glob({ pattern: '**/index.*', base: './src/content/docs' }),
  schema: z.object({
    title: z.string(),
    url_path: z.string(),
    sidebar_position: z.number().optional(),
    sidebar_label: z.string().optional(),
  }),
});

export const collections = { blog, docs };
