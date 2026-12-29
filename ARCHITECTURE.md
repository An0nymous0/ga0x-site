# 站点架构契约

> 本文件定义 ga0x.com 的**框架无关契约**。任何渲染实现（Docusaurus / Astro / 未来其他）都必须满足本文件。
> 修改本文件 = 修改对外契约，需同步更新验收脚本并重跑基线对比。

**最后修订**：2026-11-04

---

## 0. 定位

本站有两个负载，必须区别对待：

| 负载 | 内容 | 核心诉求 |
|---|---|---|
| **个人优质内容** | `blog/`（18 篇） | 叙事节奏、视觉质量、署名与时间线 |
| **长期演进的知识库** | `docs/`（25 篇） | 结构化、可检索、可交叉引用、可持续演进 |

两者共用同一套 URL 与出口契约，但**渲染实现可以不同**（见 §5）。

---

## 1. URL 契约（硬约束）

URL 一旦发布即视为**永久契约**。任何变更必须走 301 重定向，不得直接改。

### 1.1 blog

规范形式：`/blog/{YYYY}/{MM}/{DD}/{slug}`

- `YYYY/MM/DD` 取自 frontmatter `date`，**UTC 解释**，月日补零
- `slug` 默认取目录名去掉 `YYYY-MM-DD-` 前缀
- frontmatter 显式 `slug` **覆盖**上述规则，此时 URL 为 `/blog/{slug}`（不带日期）

实例：
- `blog/2020-07-27-consistent-hash/` → `/blog/2020/07/27/consistent-hash`
- 同文件含 `slug: consistent-hash` → **实际 URL `/blog/consistent-hash`**

### 1.2 docs

规范形式：`/docs/{相对于 docs/ 的路径，去掉扩展名}`

- **大小写敏感，必须原样保留**（`/docs/Java/JAVA-17` ≠ `/docs/java/java-17`）
- 不支持 `slug` 覆盖

### 1.3 大小写铁律

**这条曾经导致 25 个页面全部丢失收录。**

Astro 的 `glob()` loader 会把 collection entry id **全部转小写**。因此：

> **禁止**用 `entry.id` 直接拼 URL。
> **必须**在 frontmatter 显式存 `url_path`，由它承担 URL 生成。

### 1.4 尾斜杠

- 规范 URL **不带**尾斜杠
- 带尾斜杠的请求：**返回 404 可接受**，不做 JS 跳转
- 理由：GitHub Pages 是纯静态托管，`/docs/` 这类路径的 301 与客户端跳转曾互相成环（详见 GLOSSARY 事故记录）。不跳 = 无环。

### 1.5 自动生成页（可选，非契约）

以下由框架生成，**不在 URL 契约保护范围内**，允许随实现变化：
`/blog/tags/*`、`/blog/archive`、`/blog/authors`、`/docs/tags/*`、`/search`

---

## 2. 内容模型契约

### 2.1 blog frontmatter

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `title` | string | ✅ | 文章标题 |
| `date` | string (YYYY-MM-DD) | ✅ | 发布日期，决定 URL |
| `url_path` | string | ✅ | **URL 真相源**，见 §1.3 |
| `tags` | string[] | — | 默认 `[]` |
| `authors` | string | — | 作者标识，当前恒为 `gaoxu` |
| `keywords` | string[] | — | SEO 关键词 |
| `slug` | string | — | 仅用于生成 `url_path`，运行时不读 |

### 2.2 docs frontmatter

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `title` | string | ✅ | 页面标题 |
| `url_path` | string | ✅ | **URL 真相源**，见 §1.3 |
| `sidebar_position` | number | — | 排序 |
| `sidebar_label` | string | — | 侧边栏显示名 |

### 2.3 需要识别的 Markdown 扩展

| 语法 | 来源 | 处理要求 |
|---|---|---|
| `:::tip/note/info/warning/danger/caution` | Docusaurus admonition | 渲染为 callout |
| `<!--truncate-->` | Docusaurus 摘要标记 | 可忽略或用于摘要 |
| `<Tabs>` / `<TabItem>` | Docusaurus 组件 | 需提供等价实现 |
| 相对图片路径 | `../../assets/...` | **迁移时必失效**，见 §4.2 |

### 2.4 校验要求

内容 schema 必须以 **Zod** 定义，构建期强校验。任一文件违规 → **构建失败**，不允许静默降级。

---

## 3. 出口契约

站点必须同时提供以下出口。**这是"适配 AI"的实质内容。**

| 出口 | 路径 | 格式 | 必需 |
|---|---|---|---|
| HTML | 见 §1 | 完整页面 | ✅ |
| Markdown 原文 | `{页面 URL}.md` | 原始 markdown + frontmatter | ✅ |
| 站点索引 | `/llms.txt` | llms.txt 规范 | ✅ |
| Sitemap | `/sitemap.xml` | 全部规范 URL，**不含尾斜杠** | ✅ |
| `robots.txt` | `/robots.txt` | 含 `Sitemap:` 指向 | ✅ |

### 3.1 Markdown 出口要求

- 每个 HTML 页面**必须有**对应 `.md`，路径为页面 URL 加 `.md`
- 内容为**原始 Markdown**，不是渲染后 HTML 的转换
- 保留 frontmatter（`title`/`date`/`tags` 至少三项）
- Content-Type: `text/markdown; charset=utf-8`

### 3.3 搜索索引范围

搜索索引**只含内容页**（blog 18 + docs 25 = 43 页）。

- 正文容器必须带 `data-pagefind-body`
- 导航 `<header>` 与页脚 `<footer>` 必须带 `data-pagefind-ignore`
- 首页 `/`、列表页 `/blog` `/docs`、搜索页 `/search` 一律 `indexable={false}`，不进索引
- 依据：Pagefind 默认索引整个 `<body>`，不设限会把导航词（如"笔记"）和页脚词（如备案号）索引进去，导致搜索结果里出现所有页面的噪音

验收口径：构建日志中 `Indexed N pages` 的 N 必须等于内容页总数（当前 43）。

### 3.2 llms.txt 要求

- 一级标题站点名 + 一句描述
- 按 blog / docs 分节，每条含标题、页面 URL、Markdown URL
- 文章按日期倒序

---

## 4. 已知陷阱（血泪清单）

### 4.1 glob loader 小写化
见 §1.3。**这是本项目最高危的坑。**

### 4.2 相对图片路径失效
Docusaurus 中 `docs/Java/base/oop.md` 引用 `../../assets/java/base/oop-1.png`，
迁移为 `src/content/docs/Java/base/oop/index.md` 后目录深了一层，**所有相对路径失效**。

处理：图片统一放 `public/docs-assets/`，markdown 内改写为绝对路径 `/docs-assets/...`。
注意源文件存在 **URL 编码**形式（`..%2Fassets%2F...`），正则必须覆盖。

### 4.3 `.md` 出口不要用框架 endpoint 做
Astro 的 `[path].md.ts` 双扩展名会被 markdown 插件/Vite 拦截，实测报
`Unexpected token` 或 `Missing parameter`，四种写法均不稳定。

处理：**构建后脚本生成**（`scripts/gen_markdown_exports.py`），确定性最高，且能校验一一对应。

### 4.4 `.ts` 文件首行不能是 `---`
会被当作 markdown frontmatter 分隔符，导致整个文件被按 Markdown 解析。

### 4.5 GitHub Pages 必需文件
缺一不可：
- `.nojekyll` —— **不加则 `_astro/` 被 Jekyll 忽略，样式全丢**
- `CNAME` —— 自定义域名
- `404.html`

### 4.6 搜索
**不使用 Algolia**。Algolia DocSearch 索引绑定原站点，迁移需重新申请且有资格门槛。
统一使用 **Pagefind**（构建期生成本地索引，零外部依赖）。

---

## 5. 实现分层

```
┌─ 契约层（本文件）────────────── 框架无关，长期稳定
│
├─ 内容层  src/content/{blog,docs}    Markdown + frontmatter，真相源
│
├─ 模型层  src/content.config.ts      Zod schema，§2 的代码化
│
├─ 出口层  自建路由 + postbuild 脚本   §1/§3 的实现
│
└─ 渲染层  Astro 7 + 自建 blog / 自建 docs 路由
```

**分层原则**：契约层不依赖任何框架。换渲染层时，契约层与内容层不动。

### 5.1 实现选择（2026-11-04 决策）

| 部分 | 选型 | 理由 |
|---|---|---|
| 渲染 | Astro 7 | 零 JS、content collections 类型安全、endpoints 可自定义 |
| blog | **自建路由** | 个人内容的视觉与叙事需要完全控制权，不交给社区插件 |
| docs | **自建路由** | URL、大小写、frontmatter `url_path` 与页面结构需要严格服从本站契约 |
| 搜索 | Pagefind | 零配置、本地索引、无第三方依赖 |
| AI 出口 | 自建 endpoint + postbuild | 见 §3 |

---

## 6. 验收标准

任何渲染实现替换，必须全部通过：

1. **URL 基线零丢失** —— 从线上 `sitemap.xml` 取全部规范 URL，逐条比对产物，`missing == 0`
2. **大小写严格一致** —— 逐条比对原 URL 与产物 URL 的大小写
3. **`.md` 出口一一对应** —— 每个**内容页**都有 `.md`，反之亦然。导航页（首页 `/`、列表页 `/blog`、`/docs`）不要求有 `.md`
4. **`llms.txt` 覆盖全量** —— 条目数 == blog + docs **内容页**总数（不含导航页）
5. **Pages 必需文件齐备** —— `.nojekyll` / `CNAME` / `404.html` / `robots.txt` / `sitemap.xml`；sitemap 必须可解析、非空、覆盖受保护 URL 且 `loc` 不带尾斜杠（根 URL 除外）
6. **路由模拟验证** —— 用 `ghpages_sim.py` 验证，**不得用 `http.server` 或框架 serve**（二者路由语义与 GH Pages 不同，会得出相反结论）

验收脚本：`scripts/verify_contract.py`

---

## 7. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-10-29 | 初版。确立 URL 契约、内容模型、出口契约、陷阱清单、验收标准 |
| 2026-11-04 | 完成 Docusaurus → Astro 7 迁移，blog/docs 使用自建路由；采用 Pagefind 本地搜索，并将契约验收挂入构建链 |
