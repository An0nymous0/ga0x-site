import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { fileURLToPath } from 'node:url';

// 迁移实验：真实还原 ga0x.com 的 URL 结构
// build.format='file' 产出 /docs/intro.html 而非 /docs/intro/index.html
// 与 GitHub Pages 的 "X.html 优先" 判定一致，避免尾斜杠 404
export default defineConfig({
  integrations: [mdx()],
  vite: {
    resolve: {
      alias: {
        '@components': fileURLToPath(new URL('./src/components', import.meta.url)),
      },
    },
  },
  site: 'https://www.ga0x.com',
  build: { format: 'file' },
  markdown: {
    shikiConfig: { theme: 'github-dark' },
  },
});
