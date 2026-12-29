# Proposal

## Why

站点契约、内容与出口已就绪，但渲染层仍是脚手架水平：系统默认字体、GitHub 文档风配色、780px 单栏、列表只有「日期 + 标题」、笔记页没有持续可见的导航、暗色模式只是换色。用户反馈当前页面「和顶尖设计师出来的效果差太多」。本次只重做视觉与信息组织层，不动 URL、内容与出口。

## What Changes

- 建立集中式设计令牌（色彩、字阶、间距、栏宽）与三套字体栈：展示衬线、正文无衬线、代码等宽；正文 17px / 行高 1.85 / 行宽约 40em。
- 重做全站外壳：印章式 wordmark、顶部三入口导航（笔记 / 文章 / Devtools）、统一页脚、SVG favicon、明暗双主题。
- 重做首页：以排版建立作者身份（姓名、定位、实时统计、最近文章、笔记主题、写作年表）。
- 重做文章列表与文章页：按年分组、日期 / 标签 / 阅读时长、上一篇 / 下一篇。
- 重做笔记列表与笔记页：构建期生成的完整目录树侧栏、页内目录、面包屑、上一篇 / 下一篇；窄屏折叠进 `<details>`。
- 重做正文组件：代码块（明暗双主题 shiki）、行内代码、引用、表格、admonition、Tabs。
- 重做搜索页 Pagefind UI 样式与 404 页，使二者收口到同一套设计语言。
- 保持零 JS 基线（仅 `/search` 按需加载 Pagefind UI）、不新增 npm 依赖、不引外部 CDN、不改 `src/content/` 与契约脚本。

## Capabilities

### New Capabilities

- `site-visual-system`：视觉系统的可验证约束——排版度量、明暗对比度、焦点可见、三宽度无横向溢出、共享外壳导航可达、零脚本基线、笔记页构建期导航、文章页元信息与翻页、列表页分组。

### Modified Capabilities

无。URL、内容模型、出口契约与既有能力规格不变。

## Impact

受影响：`src/layouts/BaseLayout.astro`、`src/styles/`（新增）、`src/pages/**`、`src/components/**`、`astro.config.mjs`（shiki 明暗双主题）、`public/favicon.svg`（新增）。不改：`src/content/**`、`public/docs-assets/**`、`scripts/url-baseline.txt`、`scripts/verify_contract.py`、`scripts/gen_markdown_exports.py`、`package.json`、`pnpm-lock.yaml`。
