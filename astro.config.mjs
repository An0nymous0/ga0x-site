import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { fileURLToPath } from 'node:url';
import remarkDirective from 'remark-directive';
import remarkAdmonitions from './plugins/remark-admonitions.mjs';

// 站点：https://www.ga0x.com
// 契约见 ARCHITECTURE.md —— 任何改动都必须保持 §1(URL) / §2(内容) / §3(出口) 不变。
//
// build.format='file' 产出 /docs/intro.html 而非 /docs/intro/index.html
// 与 GitHub Pages 的 "X.html 优先" 判定一致，避免尾斜杠 404。(ARCHITECTURE §1.4)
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
    // 明暗双主题：Astro 输出 --shiki-light / --shiki-dark 变量，global.css 按配色切换
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
    // Docusaurus admonition (:::tip 等) -> callout，ARCHITECTURE §2.3
    remarkPlugins: [remarkDirective, remarkAdmonitions],
  },
});
