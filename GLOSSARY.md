# GLOSSARY.md — ga0x-site 术语与既定决策

agent 开工前先查本表。**表内已拍板的决策不要再反问用户。**

格式：场景 → 决策 → 来源。

## 工具链

| 场景 | 决策 | 来源 |
|---|---|---|
| 用哪个包管理器 | pnpm `10.34.9`，CI 里 `pnpm install --frozen-lockfile` | 2026-10-29 用户拍板 |
| 能否用 npm / yarn | 不能。仓里只有 pnpm-lock.yaml，会产生第二份锁文件 | 同上 |
| Node 版本 | **>=22.23.4**（Astro 7 engines 硬约束）。`.nvmrc` 固定为 `22.23.4`，`package.json` 声明 `engines.node`，两个 workflow 都读取 `.nvmrc` | 2026-12-29 工具链对齐 |
| 构建命令 | `npx -y pnpm@10.34.9 build`。链式：astro build → gen_markdown_exports（含 sitemap.xml）→ pagefind → verify_contract | 仓内现状 |
| 框架 | Astro 7（`^7.4.5`）。本分支只保留 `src/content/` 与 `public/` 的 Astro 实现，根目录旧 Docusaurus 目录已删除；需要回滚时从 `main` 恢复 | 2026-12-29 工具链对齐 |

## 内容

| 场景 | 决策 | 来源 |
|---|---|---|
| URL 由什么决定 | frontmatter 的 `url_path` 字段。**不是文件路径，不是 entry.id** | ARCHITECTURE §1.3 |
| 为什么不能用 entry.id 拼 URL | Astro glob loader 会把 entry id 全转小写，`/docs/Java/JAVA-17` 会变成 `/docs/java/java-17`，丢 25 页收录 | 2026-11-04 实测（ids.json.ts 探针） |
| 新增内容要写什么 frontmatter | `url_path`（必填，对外 URL）、`title`、`date`（blog）、`tags`（blog） | `src/content.config.ts` |
| 正文里写 URL | 显式链接 `[http://host:port](http://host:port)`，不要裸 URL | 旧仓 MDX 时代教训，沿用 |
| 图片路径 | `/docs-assets/...` 绝对路径，文件在 `public/docs-assets/`。**不要相对路径** | 2026-11-04 迁移，目录多一层导致 12 处断链 |
| admonition 语法 | `:::tip[标题]` / `:::info` / `:::warning[标题]` / `:::danger[标题]`。**标题必须在方括号里** | 2026-11-04 实测 remark-directive v4 只认方括号 |
| 转载/失效文章怎么处理 | 不删、不下线，顶部加 `:::warning` 或 `:::danger` 声明 + 原文链接 | 2026-10-29 用户拍板，见表下 |
| 要下线一篇文章 | 用 frontmatter，绝不用 `rm` | 同上 |

### 存量内容处置（2026-10-29 用户拍板，已迁入本分支）

**总原则：不删、不下线，加声明把问题说清。**

| 篇目 | 问题 | 已采取措施 |
|---|---|---|
| `src/content/blog/rest-api-design` | 转载，第一人称却是他人所写 | 顶部 `:::warning[转载声明]` + 原文链接 |
| `src/content/blog/jetbrains-crack` | 破解教程，外链把本站域名当 source 传给激活服务器 | 顶部 `:::danger[内容已失效，且不建议照做]` + 官方渠道 |
| `src/content/blog/register-openai` | 方法早已失效 | 顶部 `:::warning[时效性提示]` |
| `src/content/blog/claude-2` | Claude 2.0 时代内容 | 顶部 `:::warning[时效性提示]` |

## 搜索

| 场景 | 决策 | 来源 |
|---|---|---|
| 搜索用什么 | **Pagefind 1.6.0（Extended 版）**，构建期生成静态索引，浏览器端 WASM 检索。**不用 Algolia** | 2026-11-04 用户拍板「自建+Pagefind」 |
| 为什么不用 Algolia | appId/index 绑在旧 Docusaurus 站上，换框架要重新申请；Pagefind 零外部依赖、无服务端、中文可搜 | 2026-11-04 |
| 为什么必须是 Extended 版 | **普通版不支持中文分词**。构建日志出现 `Running Pagefind v1.6.0 (Extended)` 才对 | pagefind 官方文档 + 实测 |
| 一次搜索多少流量 | 首次约 498 KB（UI 132KB + 引擎 88KB + WASM 54KB + 索引 218KB），之后索引在内存 | 2026-11-04 实测 |
| `.pf_index` 要不要服务器 gzip | **不要**。它本身已压缩，gzip 后反而变大（100%）。官方明说「no server gzip support is required」 | 官方 hosting 文档 + 实测 |
| 搜索索引该包含哪些页 | **只有内容页**（43 篇）。首页/列表页/搜索页都不进 | ARCHITECTURE §3.3 |
| 怎么控制索引范围 | 正文容器 `data-pagefind-body`，导航和页脚 `data-pagefind-ignore`，导航页传 `indexable={false}` | 同上 |
| 不控制会怎样 | Pagefind 默认索引整个 `<body>`，搜「笔记」（导航栏文字）返回 27 条噪音 | 2026-11-04 实测 |

## 部署

| 场景 | 决策 | 来源 |
|---|---|---|
| 怎么发布 | push `main` → CI 构建 → 推 `gh-pages`。不手工碰 gh-pages / dist | 仓内现状 |
| 线上验证 | 加随机 query 参数穿透 Cloudflare 缓存再 grep | CF 前置会缓存 |
| CNAME 能改吗 | 不能删，内容 `www.ga0x.com` | 仓内现状 |
| `.nojekyll` 能删吗 | **不能**。Astro 产物在 `_astro/`，Jekyll 忽略下划线目录，删了全站无样式 | 2026-11-04 迁移 |
| 验证路由行为用什么 | `python3 scripts/ghpages_sim.py dist <port>`。**`astro preview` 和 `python -m http.server` 都不行** | 2026-10-30 事故，见下 |
| 带尾斜杠的 URL 是规范 URL 吗 | 不是。规范形式不带斜杠，`url_path` 也不含斜杠 | ARCHITECTURE §1.4 |
| 能不能改 `trailingSlash` | 不能。会变更全部已收录 URL，明确红线 | CLAUDE.md |
| 客户端跳转要注意什么 | 必须带循环保护。不是所有目录都有对应 `X.html` | 2026-10-30 事故 |

### 尾斜杠跳转事故记录（2026-10-30，Docusaurus 时代）

第一版修复直接上线，`/docs/` 出现无限重定向（CDP 实测循环 14+ 次）：

```
/docs → GH Pages 301 → /docs/ → 脚本跳回 → /docs → 301 → ... 死循环
```

**两条教训：**

1. **本地验证手段选错会得出反向结论。** `pnpm serve` 说 `/blog/` 是 301，`python -m http.server` 说 200，线上是 404 —— 两个都不对。为此写了 `scripts/ghpages_sim.py`。
2. **跳转类改动必须用真实浏览器验证，不能只看 HTTP 码。** curl 只看得到第一跳，看不到 JS 执行后的落点。要用 CDP 追 `Page.frameNavigated` 序列。

Astro 版已通过模拟器验证：`/docs/` 和 `/blog/` 直接 404，无循环。

## 工程流程

| 场景 | 决策 | 来源 |
|---|---|---|
| 要改多个文件/涉及架构时先做什么 | 先走 OpenSpec：`openspec new change <kebab-name>` → proposal → specs → design → tasks → 再实现 | 2026-10-29 用户要求 spec-driven |
| 提案要写到什么程度 | 4 个制品齐 + `openspec validate --strict` 通过才能进实现 | OpenSpec 契约 |
| `validate` 通过等于实现正确吗 | **不等于**。`validate` 只查文档结构，完全不读代码。写「系统 MUST 在天上飞」也照样 valid | skill 实测 |
| 真正的验证是什么 | 回归测试。写 spec 时逐条自问「这条约束哪个测试能证伪它」，答不上来就别写 | 同上 |
| 实现方自报的结果可信吗 | 不可信。所有断言以独立 `git diff` + 亲跑命令为准 | 用户方法论 |
| worktree 里为什么看不到未提交文件 | worktree 只继承 git 管理文件。所以 harness 必须提交进仓 | 2026-10-29 |
| 改契约（ARCHITECTURE.md）要配套什么 | 同步改 `scripts/verify_contract.py` 并重跑基线，否则契约变成纸面承诺 | ARCHITECTURE §6 |

## 变更记录

| 日期 | 变更 | 说明 |
|---|---|---|
| 2026-10-30 | CI 加 `paths-ignore` | 工程文件改动不再触发构建部署 |
| 2026-11-04 | 框架 Docusaurus → Astro 7（实验分支） | 45/45 URL 零丢失，体积 107–557× 缩减，零 JS |
| 2026-11-04 | 搜索 Algolia → Pagefind | 中文检索实测通过，无服务端依赖 |
| 2026-11-04 | 契约落地 `ARCHITECTURE.md` + `verify_contract.py` | 5 项验收挂进 build 链，不过即阻断 |
