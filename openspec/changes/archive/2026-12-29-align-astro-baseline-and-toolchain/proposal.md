# Proposal

## Why

Astro 7 已成为 `astro-migration` 分支的实际构建栈，但仓库仍保留旧 Docusaurus 根目录、过时的架构说明与 Algolia 时代的 OpenSpec 规格。工具链声明也不完整：`.nvmrc` 会让 PR 使用 Node 20，而 Astro 7 要求 Node `>=22.23.4`，两个 workflow 的 Node 来源还不一致，导致本地、PR 与部署环境无法可靠同构。

## What Changes

- 对齐工具链声明：`.nvmrc`、`package.json`、两个 workflow 与文档统一到 Node `>=22.23.4` 和 pnpm `10.34.9`，不改锁文件、不新增依赖。
- 删除已不再参与 Astro 构建的根目录旧栈 `docs/`、`blog/`、`static/`；保留 `src/content/` 作为内容真相源，旧内容可从 `main` 分支回滚。
- 更新 `ARCHITECTURE.md` 的实现分层、实现选择、修订日期与变更记录，明确 docs 使用自建路由，不将 Starlight 写成实际实现。
- 同步 `CLAUDE.md` 与 `GLOSSARY.md` 的命令、目录结构、Node/包管理器和旧栈状态说明。
- 更新 `site-toolchain`、`site-search`、`site-content-integrity` 的规格 delta，使其描述当前工具链、Pagefind 本地索引、Astro content collections + Zod 校验和必需的 `sitemap.xml` 出口。
- **BREAKING（仓库内部路径）**：根目录旧栈目录不再存在；对外 URL、内容模型、Markdown 出口和页面路由保持不变。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `site-toolchain`：修正 Node 与 pnpm 的显式版本声明，以及本地与两个 CI workflow 的同构要求。
- `site-search`：将搜索实现与验收从外部 Algolia 服务改为构建期 Pagefind 静态索引，删除后端不可用和凭据有效性要求。
- `site-content-integrity`：将内容编译范围从根目录 `docs/`、`blog/` 改为 `src/content/docs/`、`src/content/blog/`，并以 Astro content collections + Zod 构建期校验为约束。

## Impact

受影响文件包括 `.nvmrc`、`package.json`、`.github/workflows/deploy.yml`、`.github/workflows/test-deploy.yml`、`ARCHITECTURE.md`、`CLAUDE.md`、`GLOSSARY.md`、`openspec/specs/` 下三个能力规格，以及根目录旧栈文件。不会改动 `src/content/`、`public/docs-assets/`、URL 基线、页面路由、出口脚本或依赖锁文件。验证以 `openspec validate --strict` 和完整 `npx -y pnpm@10.34.9 build` 为准。
