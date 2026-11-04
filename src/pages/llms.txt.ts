// AI 出口 3：llms.txt —— 站点全量内容索引
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

export const GET = (async ({ site }) => {
  const base = (site?.toString() ?? 'https://www.ga0x.com').replace(/\/$/, '');
  const posts = await getCollection('blog');
  const docs = await getCollection('docs');

  posts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());

  const lines = [
    '# Maxgao',
    '',
    '> 高旭的技术笔记：Kubernetes、Java、Linux 运维实践与架构决策记录。',
    '',
    '每篇文章都有对应的 Markdown 原文，路径为页面 URL 加 `.md` 后缀。',
    '',
    '## 博客',
    '',
    ...posts.map((p) => {
      const u = `${base}/blog/${p.data.url_path}`;
      return `- [${p.data.title}](${u}): Markdown ${u}.md`;
    }),
    '',
    '## 文档',
    '',
    ...docs.map((d) => {
      const u = `${base}/docs/${d.data.url_path}`;
      return `- [${d.data.title}](${u}): Markdown ${u}.md`;
    }),
    '',
  ];
  return new Response(lines.join('\n'), {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
}) satisfies APIRoute;
