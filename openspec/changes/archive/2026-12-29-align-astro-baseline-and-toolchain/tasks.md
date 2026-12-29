# Tasks

## 1. 工具链声明对齐

- [x] 1.1 将 `.nvmrc` 更新为 `22.23.4`，在 `package.json` 增加 `packageManager: "pnpm@10.34.9"` 与 `engines.node: ">=22.23.4"`，并确认 `pnpm-lock.yaml` 字节不变
- [x] 1.2 让 `.github/workflows/deploy.yml` 与 `.github/workflows/test-deploy.yml` 都通过 `node-version-file: .nvmrc` 取得 Node 版本，并保留冻结安装与构建步骤；用检索确认两者不存在分叉的 `node-version` 写法
- [x] 1.3 同步 `CLAUDE.md` 与 `GLOSSARY.md` 的安装/构建命令、Node 版本来源和 pnpm 版本；用检索确认文档不再声称 CI 绕过 `.nvmrc`

## 2. 删除旧栈残留

- [x] 2.1 在删除前搜索 `src/`、`plugins/`、`astro.config.mjs`、`scripts/` 与工作流对根目录 `docs/`、`blog/`、`static/` 的引用，并记录结果；删除后确认 `git ls-files docs blog static` 不再返回文件
- [x] 2.2 保留 `scripts/migrate_content.py` 作为一次性迁移工具，并确认内容真相源仍为 `src/content/{docs,blog}`、静态资产仍为 `public/`

## 3. 架构契约文档对齐

- [x] 3.1 将 `ARCHITECTURE.md` §5 分层图与 §5.1 实现选择改为 Astro 7 + 自建 blog/docs 路由，移除失去语境的 Starlight 表述；用检索确认实现说明不再宣称 docs 使用 Starlight
- [x] 3.2 将 `ARCHITECTURE.md` 头部最后修订日期更新为 `2026-11-04`，并在 §7 增加 Astro 迁移、Pagefind 与构建期契约验收记录；确认原有 URL/内容/出口条款未被改写

## 4. 仓级说明同步

- [x] 4.1 更新 `CLAUDE.md` 的命令节与结构节，反映 pnpm 版本声明、Astro 自建 docs 路由和删除的根目录旧栈；用检索确认结构树不再列 `docs/`、`blog/`、`static/`
- [x] 4.2 更新 `GLOSSARY.md` 工具链与框架行，明确 `.nvmrc`、`package.json` engines、两个 workflow 的共同 Node 来源以及 Astro 分支不存在旧栈目录；用检索确认旧的“CI 写死 node-version、不用 .nvmrc”表述消失

## 5. 规格校验与交付验证

- [x] 5.1 运行 `openspec validate --all --strict`，确认 proposal、三个 spec delta、design、tasks 全部通过且 change 不归档
- [x] 5.2 运行 `npx -y pnpm@10.34.9 build`，确认 Astro 构建、`gen_markdown_exports`、Pagefind 与 `verify_contract.py` 全链成功，且契约验收五项全绿、索引页数等于 43
- [x] 5.3 对构建产物执行必要的 `grep dist/` 断言并运行 `python3 scripts/ghpages_sim.py dist <port>`，确认旧目录删除未影响受保护 URL、页面内容和 Pages 路由
- [x] 5.4 使用显式路径提交必要文件，提交前确认 `git status --short` 仅包含本 change 与本轮实现文件、无 `pnpm-lock.yaml` 改动、无工具缓存；不 push、不 merge、不归档

## 6. Sitemap 出口修复

- [x] 6.1 在现有 postbuild 脚本中生成 `dist/sitemap.xml`，从 HTML 产物生成规范 URL，排除 404 和搜索页；验证 `<loc>` 数量与受保护 URL 覆盖情况
- [x] 6.2 扩展 `scripts/verify_contract.py` 的 §6.5，检查 sitemap 存在、XML 可解析、非空、唯一、覆盖受保护 URL，且拒绝非根尾斜杠、`.md`、`llms.txt` 和 404 条目；运行契约验收验证通过
- [x] 6.3 做反向验证：临时删除 `dist/sitemap.xml` 后运行契约验收必须非零，再恢复文件并确认验收转绿
- [x] 6.4 更新 `site-content-integrity` delta、`proposal.md`、`design.md`、`ARCHITECTURE.md` §6、`CLAUDE.md`、`GLOSSARY.md`，并用 `openspec validate --all --strict` 验证规格仍通过
- [x] 6.5 运行完整 `npx -y pnpm@10.34.9 build`，检查 sitemap 产物和 GitHub Pages 模拟器路由，再以显式路径提交；确认 `git status --short` 干净

## Workflow follow-up

- 变更合入主分支后再按仓库流程归档该 OpenSpec change。
