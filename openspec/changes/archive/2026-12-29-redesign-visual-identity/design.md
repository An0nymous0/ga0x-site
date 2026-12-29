# Design

## Context

站点由 Astro 7 构建，所有页面共享 `src/layouts/BaseLayout.astro` 里的全局样式；页面路由为自建 `index` / `blog` / `docs` / `search` / `404`。`ARCHITECTURE.md` 锁定了 URL、内容模型与出口契约；本轮只改渲染层。当前视觉问题是「脚手架水平」：默认字体、GitHub 文档风蓝、780px 单栏、笔记页没有持续导航、列表信息密度低、暗色模式只是换色。

## Goals / Non-Goals

**Goals:**

- 用系统字体栈与集中式设计令牌建立「手册本 / 编辑排版」气质的个人技术博客：展示衬线、正文无衬线、代码等宽三套字体；暖纸浅色与暖墨深色两套配色，单一朱砂强调色。
- 阅读优先：正文 17px / 1.85 行高 / 约 40em 行宽；笔记页三栏（目录树 + 正文 + 页内目录），1080px 以下折叠进 `<details>`。
- 首页用排版建立作者身份，全部数字实时计算，不编造。
- 列表、文章页、搜索页、404、页脚收口到同一设计语言。
- 可访问性：明暗两套 token 对比度均 ≥ 4.5:1，`:focus-visible` 明显，键盘可达。
- 不破零 JS 基线、不加依赖、不改内容与契约。

**Non-Goals:**

- 不改任何 URL、frontmatter、正文内容、`.md` 出口、`llms.txt`、`sitemap.xml`、搜索索引范围。
- 不引入 Tailwind / UI 库 / 图标库 / 字体包 / 外部 CDN。
- 不做客户端交互脚本（无主题切换按钮、无复制按钮、无滚动监听）；暗色跟随系统。
- 不做评论系统、不新增页面路由。

## Decisions

### 1. 设计令牌集中在一份全局样式表

新建 `src/styles/global.css`，在 `BaseLayout` 导入。所有颜色、字阶、间距、栏宽以 `:root` 自定义属性定义，组件样式只引用变量；`@media (prefers-color-scheme: dark)` 只重定义颜色令牌。这样明暗模式一致性与对比度可以用脚本从令牌直接计算验证。

### 2. 配色：暖纸 / 暖墨 + 单一朱砂强调色

浅色：纸面 `#fbfaf7`、墨字 `#1c1b19`、次要 `#5c5a55`、强调（朱砂）`#a33b26`。深色：底 `#161513`、字 `#e8e4dc`、次要 `#a8a296`、强调 `#e08a73`。全部通过对比度计算（≥4.5:1，正文 ≥ 7:1）。不用紫蓝渐变、玻璃拟态、阴影堆叠。

### 3. 字体：三套系统字体栈

- 展示：`"Iowan Old Style", "Palatino Linotype", Georgia, "Songti SC", "Noto Serif CJK SC", "Source Han Serif SC", "STSong", "SimSun", serif`
- 正文：`-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif`
- 代码：`"JetBrains Mono", "SF Mono", ui-monospace, Menlo, Consolas, "Liberation Mono", monospace`

不下载字体文件：系统栈在 macOS / Windows 上都有可用中文字形，零体积、零外部请求、无许可问题。中英文混排用 `text-autospace: normal`（支持的浏览器渐进生效）与合理的字距，不写 JS。

### 4. 外壳：页头 + 页脚 + 印章 favicon

页头为非粘性单行（宽屏 72rem 壳，窄屏自适应），左为朱砂印章「高」+ 站名「高旭」，右为三入口导航；当前栏目用 `aria-current="page"` + 强调色下划线。页脚保留版权年份、备案号链接与 `llms.txt` 链接，上沿一条细分隔线。新增 `public/favicon.svg`（朱砂方印 + 白色「高」），保留 `.ico` 作为回退。`BaseLayout` 增加 `noindex` 与 `wide` 属性，404 也复用该布局。

### 5. 首页：排版式刊头，不写假数据

刊头大号衬线「高旭」+ 拉丁名 `Maxgao` + 定位句（沿用现有 description）；统计行「18 篇文章 · 25 篇笔记 · 2020 年起」全部由 `getCollection` 计算。其下是「最近在写」六篇列表（日期 + 标题 + 标签）、笔记主题（带计数）、按年份的写作年表、给 AI 读者的出口说明。无图标卡片墙、无 emoji。

### 6. 文章页与列表页

- `/blog`：年份为大号衬线标题，条目为「月-日 · 标题 · 标签」，hover 强调色 + 下划线，focus-visible 明显。
- 文章页：眉题（栏目 + 年份）、大号衬线标题、元信息行（日期、阅读时长、标签），正文，底部上一篇 / 下一篇（按日期，边界只有一侧）。阅读时长由构建期按正文字符数估算（约 400 字/分钟），不可得则不显示。
- `/docs`：按一级主题分组，每组显示条目数，条目显示标题与路径尾巴。

### 7. 笔记页三栏与纯 CSS 折叠

≥1080px：左侧 14rem 目录树（全部 25 篇，按一级主题分组，当前项 `aria-current="page"`）+ 中间正文 + 右侧 12rem 页内目录（sticky，≤3 级标题）。<1080px：目录树与页内目录各渲染为 `<details>` 置于正文之前，零 JS。面包屑由 `url_path` 分段生成，能对上已有笔记路径的段渲染为链接。上一篇 / 下一篇按 `url_path` 字典序，边界只有一侧。

### 8. 代码块明暗双主题

`astro.config.mjs` 的 `shikiConfig` 改为 `themes: { light: 'github-light', dark: 'github-dark' }`，Astro 会输出 `--shiki-light` / `--shiki-dark` 变量；全局样式用 `prefers-color-scheme: dark` 切换变量。行内代码、引用、表格、admonition、Tabs 全部用令牌重做；表格外层无法加 wrapper 时用 `display:block; overflow-x:auto` 防止窄屏溢出。admonition 无标题时由 CSS `::before` 按类型给出「提示 / 注意 / 警告 / 危险」标签。

### 9. 验证方式

- 构建链：`npx -y pnpm@10.34.9 build`（含契约验收 §6.1–§6.5 与 Pagefind 43 页）。
- 路由：`python3 scripts/ghpages_sim.py dist <port>` + curl。
- 产物断言：脚本扫描 `dist/**/*.html` 检查零脚本（除 search）、外壳导航/备案号、笔记侧栏与 TOC 锚点、文章标签与翻页、列表分组。
- 视觉自检：用本机 Chrome（CDP / headless）在 1440 / 768 / 390 三个宽度、明暗两种配色下渲染首页、`/blog`、文章页、`/docs`、笔记页、`/search`、404，检查 `scrollWidth <= innerWidth`、计算样式度量与对比度、焦点 outline，并保存截图人工复核。

## Risks / Trade-offs

- [Risk] 自定义样式覆盖 Pagefind UI 的 Shadow/全局样式可能因版本差异失效 → [Mitigation] 在真实浏览器渲染搜索页截图复核，必要时补充 `:global` 选择器。
- [Risk] 笔记页三栏在 1080px 附近可能挤压正文 → [Mitigation] 只在 ≥1080px 启用网格，以下改为 `<details>` 折叠，并在 768 与 390 实测。
- [Risk] shiki 双主题依赖 Astro 输出变量 → [Mitigation] 构建后 grep `--shiki-dark` 确认，若未输出则回退为单主题加自定义配色。
- [Risk] 样式重构可能意外改变 Pagefind 索引范围或契约 → [Mitigation] 保持 `data-pagefind-body` / `data-pagefind-ignore` 属性不变，构建链末尾契约验收阻断。
