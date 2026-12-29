# Design

## Context

当前分支已经由 Astro 7 构建 `src/content/`，根目录 `docs/`、`blog/`、`static/` 只保留迁移前的 Docusaurus 内容和静态资产；构建脚本、配置与页面路由不再读取它们。`.nvmrc` 仍为 Node 20，`test-deploy.yml` 读取它，而 `deploy.yml` 另写 Node 22；`package.json` 没有 `packageManager` 与 `engines`，因此 pnpm 版本只能依赖文档或环境。

## Goals / Non-Goals

**Goals:**

- 让 `.nvmrc`、`package.json`、本地命令与两个 workflow 对 Astro 7 的 Node/pnpm 要求形成单一、可检查的版本契约。
- 删除不会参与构建且会制造双份内容真相源的旧栈目录，保留从 `main` 恢复的明确锚点。
- 让架构文档、工作约定、术语表和 OpenSpec 基线规格描述当前实现，而不是迁移前的 Docusaurus/Algolia 方案。
- 不改变对外 URL、内容文件、页面路由、出口脚本、搜索索引范围和依赖锁文件。

**Non-Goals:**

- 不迁移、重写、删除或修改 `src/content/` 中的文章正文。
- 不改 `public/docs-assets/`、`scripts/url-baseline.txt`、页面实现或视觉样式。
- 不引入 Starlight、starlight-blog、新的搜索服务或任何新依赖。
- 不归档 OpenSpec change，不 push、不 merge、不操作 `gh-pages`。

## Decisions

### 1. 用 `.nvmrc` 作为 Node 版本唯一来源

将 `.nvmrc` 固定为满足 Astro 7 最低要求的 `22.23.4`，`package.json` 同时声明 `engines.node: ">=22.23.4"` 作为包管理器安装/构建时的校验入口。两个 workflow 都使用 `node-version-file: .nvmrc`，避免一个 workflow 读取旧文件、另一个 workflow 使用不完全相同的硬编码版本。`package.json` 声明 `packageManager: "pnpm@10.34.9"`，使 `pnpm/action-setup` 与本地 `npx -y pnpm@10.34.9` 对齐。

选择统一文件来源而不是两处硬编码，是为了让 Node 升级只需要修改一个版本源；保留 `engines` 是为了让不使用版本管理器的环境也能获得可执行提示。只补声明，不改 `pnpm-lock.yaml`，因为本变更不是依赖升级。

### 2. 删除旧栈目录而不是移动到仓内备份

执行 `git rm -r docs blog static`。判断依据是：三目录与 `main` 分支内容相同，当前 Astro 构建只读取 `src/content/` 与 `public/`，仓内代码与脚本没有运行时引用它们；`static/` 也只是 `public/` 的旧子集。仓内保留一份旧内容会继续制造“哪个目录是真相源”的歧义。

回滚锚点是本变更的父提交/`main` 分支：旧栈没有被改写，只从当前分支删除；如需恢复，可从 `main` 按路径取回。实施后先用仓内搜索确认没有代码引用，再用完整构建证明 Astro 不依赖这些目录。

### 3. docs 继续使用自建路由

将 `ARCHITECTURE.md` 的渲染层和实现选择改为 Astro 7 + 自建 blog + 自建 docs 路由；不把 Starlight 写成实现，也删除脱离语境的 `starlight-blog` 说明。docs 保留自建路由的理由是：当前 URL、大小写、frontmatter `url_path`、出口契约和页面路由已经验收，任务只要求文档与基线规格对齐，不应为修正文档引入组件、改变 URL 生成方式或重新迁移内容。

### 4. 规格按行为 delta 更新

`site-toolchain` 用 MODIFIED 保留版本固定和 CI 同构两条约束，并把可验证文件来源写入场景；`site-search` 用 ADDED 描述构建期本地索引和内容页范围，用 REMOVED 清除外部后端故障与凭据有效性场景；`site-content-integrity` 用 MODIFIED 把内容编译范围改为 `src/content/{docs,blog}`，保留正文 URL 的既有要求，并用 ADDED 固定 `sitemap.xml` 出口。规格不把删除目录的命令或具体脚本流程当作产品行为。

### 6. Sitemap 生成与验收

沿用 `scripts/gen_markdown_exports.py` 的 postbuild 阶段，从已经生成的 HTML 页面构造 canonical URL 并写入 `dist/sitemap.xml`，排除 `404.html` 和 `search.html`；不添加 `@astrojs/sitemap`，避免为一个静态 XML 出口引入依赖和改变现有构建链。扩展 `scripts/verify_contract.py` 的 §6.5：检查文件存在、XML 可解析、`<loc>` 非空且唯一、受保护基线全覆盖，并拒绝非根尾斜杠、`.md`、`llms.txt` 和 404 条目。

### 5. 文档日期与历史记录

`ARCHITECTURE.md` 头部修订日期更新为 `2026-11-04`，§7 增加一条迁移完成记录，说明 Astro 7、自建 blog/docs、Pagefind 与构建期契约验收已落地。这样正文已有的 §3.3、§4.6 等内容与变更记录日期一致。

## Risks / Trade-offs

- [Risk] 删除旧目录可能误删仍被人工引用的迁移源 → [Mitigation] 删除前用仓内引用搜索确认；`main` 分支保留完整回滚锚点；构建后检查受保护 URL 和出口契约。
- [Risk] 两个 workflow 改为读取 `.nvmrc` 后，未来只改 `package.json` 的 engines 仍可能造成版本漂移 → [Mitigation] 任务同时更新三个声明面，并在规格场景中要求检查 `.nvmrc`、`package.json` 与 workflow 的一致性。
- [Risk] 文档规格改写遗漏旧 Algolia 或 Starlight 表述 → [Mitigation] 对相关规格与 ARCHITECTURE/GLOSSARY 做关键词复查，并运行 `openspec validate --all --strict`。
- [Risk] 文档与规格修改掩盖产物回归 → [Mitigation] 运行 `npx -y pnpm@10.34.9 build`，确认 Pagefind、Markdown 出口和契约验收全链成功；删除旧目录后不接受只凭源码判断构建正确。
