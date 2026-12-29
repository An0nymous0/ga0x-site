# CLAUDE.md — ga0x-site

个人技术博客站，Astro 7 构建，部署在 GitHub Pages + Cloudflare 前置，域名 `www.ga0x.com`。

**站点契约在 `ARCHITECTURE.md`，改任何 URL / 内容模型 / 出口前必须先读它。** 本文只讲怎么跑、怎么验。

## 命令

```bash
# 安装（必须 pnpm，与 CI 同一版本）
npx -y pnpm@10.34.9 install --frozen-lockfile

# 本地开发（热重载，:4321）
npx -y pnpm@10.34.9 dev

# 生产构建 —— 提交前必须跑通
# 链式：astro build → 生成 .md 出口 → Pagefind 索引 → 契约验收
npx -y pnpm@10.34.9 build

# 预览构建产物（注意：不能用来验证路由，见下）
npx -y pnpm@10.34.9 preview

# 验证路由行为（GitHub Pages 行为模拟器）—— 路由类改动必跑
python3 scripts/ghpages_sim.py dist 8101
```

**不要用 `npm install` / `yarn install`。** 仓里只有 `pnpm-lock.yaml`。

**不要改 `pnpm-lock.yaml`**，除非本次变更目的就是升依赖。

Node 要求 **>=22.23.4**（Astro 7 engines 约束），根目录 `.nvmrc` 固定为 `22.23.4`，`package.json` 通过 `engines.node` 声明最低版本；本地与两个 CI workflow 均以 `.nvmrc` 为版本来源。

## 结构

```
ARCHITECTURE.md          站点契约（URL/内容/出口三层 + 陷阱清单 + 验收标准）—— 改站先读
astro.config.mjs         站点配置（site/build.format/alias/remark 插件）
src/content.config.ts    内容集合定义（blog/docs，url_path 必填）
src/content/blog/        文章，叶目录含 index.md 或 index.mdx，日期与 URL 在 frontmatter
src/content/docs/        笔记，目录层级 = 技术域/主题，叶目录含 index.md 或 index.mdx
src/pages/              自建路由：index / blog/[...path] / docs/[...path] / search / 404
src/layouts/BaseLayout.astro  共享布局：导航 + 页脚 + 全局样式 + 搜索入口
src/components/          Tabs / TabItem 等内容兼容组件
plugins/                 remark 插件（admonition 渲染）
scripts/                 gen_markdown_exports.py（postbuild 生成 .md）、verify_contract.py（契约验收）、
                         migrate_content.py（一次性迁移工具）
public/                  原样拷贝到站点根：CNAME / .nojekyll / robots.txt / docs-assets/ / img/
dist/                    构建产物（gitignored）

根目录旧 Docusaurus 的 docs/、blog/、static/ 已删除；当前内容真相源是 src/content/，静态资产真相源是 public/。
```

**路由由 frontmatter 的 `url_path` 决定，不由文件路径决定。** 详见 ARCHITECTURE §1.3。

## 编码与内容约定

- 站点语言简体中文（`<html lang="zh-Hans">`）。正文、导航、页脚一律中文（代码标识符除外）。
- **内容 frontmatter 必须含 `url_path`**，值就是对外 URL（不含前导斜杠）。它是对外契约的一部分，改了等于破坏已收录 URL。
- **`url_path` 大小写必须原样保留**（`Java/JAVA-17` 不能变 `java/java-17`）。glob loader 会把 entry id 小写化，所以禁止用 entry.id 拼 URL。
- 正文里写 URL 用显式链接 `[http://host:port](http://host:port)`，不要裸 URL。
- admonition 用 `:::tip[标题]` / `:::info` / `:::warning[标题]` / `:::danger[标题]`。**标题必须写在方括号里**——Docusaurus 的 `:::tip 标题` 变体已被内容层归一掉，新内容直接写方括号形式。
- 图片放 `public/docs-assets/`，正文里用 `/docs-assets/...` 绝对路径。**不要用相对路径**——目录层级一变就断。
- 新增依赖前先确认非它不可；静态站，体积和构建时间是硬成本。
- 正文风格：结论优先，讲清代价与权衡，不写「AI 能写」的命令级备忘。

## 验收标准

改动必须满足全部条件，缺一不可：

1. **`pnpm build` 退出码 0。** build 链末尾已挂契约验收，任一项不过即非零退出——这是唯一有效判据。
2. **契约验收 5 项全绿**（build 输出末尾）：
   - §6.1 URL 基线零丢失
   - §6.2 大小写严格一致
   - §6.3 `.md` 出口一一对应
   - §6.4 `llms.txt` 覆盖全量
   - §6.5 Pages 必需文件齐全（含 `sitemap.xml`，且覆盖受保护 URL）
3. **产物断言**：涉及页面/布局改动，必须 `grep dist/` 确认渲染结果，不能只看源码写了什么。
4. **`git status` 干净**：`dist/`、`.astro/`、`node_modules/` 已 gitignore。
5. **路由类改动必须过模拟器**：`python3 scripts/ghpages_sim.py dist <port>`。**不能用 `astro preview` 或 `python -m http.server` 代替** —— 两者行为都与 GitHub Pages 不符，会给出反向结论（见 GLOSSARY）。
6. **搜索索引页数必须等于内容页数**：build 日志 `Indexed N pages` 的 N 应等于 `src/content/**/index.*` 的文件数（当前 43）。多了说明导航页被索引进去了。

**本地构建绿灯不等于部署成功。** 走 PR 时 CI 必须真跑通。

### 视觉类改动额外要求

改布局/样式/新增页面时：

- 用真实浏览器在 **1440 / 768 / 390** 三个宽度看，不是只看一个。
- 检查：首屏标题清晰、左右外边距相等、没有半屏以上的空白段、正文不是浅灰、每个区块有标题。
- 零 JS 是本站的基线。**引入客户端 JS 必须有理由**（当前的唯一例外是搜索页的 Pagefind UI，按需加载）。

## 部署

`main` 分支 push → `deploy.yml` → 构建 → `peaceiris/actions-gh-pages@v3` 推 `gh-pages` → Pages 服务该分支。

- 源分支 `main`，发布分支 `gh-pages`（自动生成，不要手改）。
- `public/CNAME` = `www.ga0x.com`，删了自定义域名失效。
- **`public/.nojekyll` 不能删**：Astro 产物在 `_astro/`，Jekyll 会无视下划线目录，删了整个站没样式。
- Cloudflare 前置在 DNS/缓存层，不在本仓。
- 线上验证加随机 query 参数穿透 CF 缓存。
- `.github/workflows/deploy.yml` 的 `paths-ignore` 保持不动：工程文件改动不该触发站点部署。

## 不要做的事

- 不要手工编辑 `gh-pages` 分支或 `dist/`。
- 不要在配置文件里提交真实密钥。
- **不要用 `astro preview` 或 `python -m http.server` 验证路由**：前者自带一套路径处理，后者会 301 到目录并在无 index 时列文件，两者都与 GitHub Pages 实际行为不符。用 `scripts/ghpages_sim.py`。
- **不要改 `url_path` 的大小写或路径结构**，除非同时给出 301 方案。已收录 URL 是对外承诺。
- **不要用 `[path].md.ts` 之类 endpoint 生成 `.md` 出口**：Astro 7.4.x 下双扩展名不稳定，实测四种写法全败。用 `scripts/gen_markdown_exports.py` postbuild。
- **不要在 `.ts` 端点文件首行写 `---`**：会被当 frontmatter 解析，整文件报语法错。
- 不要在客户端跳转里省掉循环保护（历史事故见 GLOSSARY）。
