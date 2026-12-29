# Tasks

## 1. OpenSpec 制品

- [x] 1.1 新建 `redesign-visual-identity`，写 proposal / design / tasks 与 `site-visual-system` spec delta，运行 `openspec validate redesign-visual-identity --strict` 通过

## 2. 设计令牌与全局样式

- [x] 2.1 新建 `src/styles/global.css`：明暗两套颜色令牌、三套字体栈、字阶、间距、栏宽；在 `BaseLayout.astro` 导入
- [x] 2.2 用脚本计算浅色 / 深色 token 对比度，确认正文、次要文字、链接均 ≥ 4.5:1（正文 ≥ 7:1），不达标就调令牌
- [x] 2.3 全局 `:focus-visible` 规则（outline ≥ 2px）、链接、正文排版（段落、标题、列表、引用、表格、行内代码、图片）样式

## 3. 全站外壳

- [x] 3.1 重写 `BaseLayout.astro`：印章 wordmark、三入口导航（当前栏目 `aria-current="page"`）、页脚（年份 + 备案号 + llms.txt）、`noindex` / `wide` 属性；保留 `data-pagefind-body` / `data-pagefind-ignore`
- [x] 3.2 新增 `public/favicon.svg` 印章图标并在 head 引用，保留 `.ico` 回退
- [x] 3.3 `404.astro` 改用 `BaseLayout`，与全站共享外壳

## 4. 首页

- [x] 4.1 重做 `src/pages/index.astro`：刊头身份（姓名、拉丁名、定位、实时统计）、最近在写、笔记主题（计数）、写作年表、给 AI 读者说明

## 5. 文章列表与文章页

- [x] 5.1 重做 `/blog`：年份倒序分组、条目含日期 / 标题 / 标签
- [x] 5.2 重做文章页：眉题、标题、日期 / 阅读时长 / 全部标签、正文、上一篇 / 下一篇（边界只有一侧）

## 6. 笔记列表与笔记页

- [x] 6.1 重做 `/docs`：按一级主题分组、显示每组条目数与路径尾巴
- [x] 6.2 重做笔记页：≥1080px 三栏（目录树 + 正文 + 页内目录），<1080px 折叠进 `<details>`；当前项 `aria-current="page"`；面包屑由 `url_path` 生成；上一篇 / 下一篇按字典序

## 7. 正文组件

- [x] 7.1 `astro.config.mjs` 改为 shiki 明暗双主题并补充暗色变量切换 CSS，构建后 grep `--shiki-dark` 确认
- [x] 7.2 重做 admonition（含无标题时的类型标签）、引用、表格（窄屏不撑破页面）、行内代码、Tabs/TabItem 样式

## 8. 搜索页

- [x] 8.1 重做 `/search` 的 Pagefind UI 样式，使输入框、结果、分页与全站令牌一致，保留按需加载脚本

## 9. 构建与契约验证

- [x] 9.1 `npx -y pnpm@10.34.9 build` 退出码 0，契约验收 §6.1–§6.5 全绿，Pagefind `Indexed 43 pages`
- [x] 9.2 产物断言：除 `search.html` 外 HTML 无 `<script>`；404 含页头与页脚；笔记页侧栏条目 = 25 且当前项 `aria-current`；TOC 锚点均存在；文章标签与翻页正确；`/blog` 年份倒序；`/docs` 分组计数正确
- [x] 9.3 运行 `python3 scripts/ghpages_sim.py dist <port>` 验证路由

## 10. 视觉自检

- [x] 10.1 真实浏览器在 1440 / 768 / 390 渲染首页、`/blog`、文章页、`/docs`、笔记页、`/search`、404，浅色与深色，检查无横向溢出、正文度量、对比度、焦点 outline，并保存截图
- [x] 10.2 复核截图，修掉发现的问题后重跑 9.1–10.1

## 11. 提交

- [x] 11.1 勾完 tasks，`openspec validate --all --strict` 通过；显式路径提交，不 push / merge / 归档；确认 `git status --short` 干净
