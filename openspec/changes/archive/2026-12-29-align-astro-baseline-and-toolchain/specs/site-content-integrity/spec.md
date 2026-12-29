# Spec Delta

## MODIFIED Requirements

### Requirement: 全部内容文件编译通过

构建过程 MUST 让 `src/content/docs/` 与 `src/content/blog/` 下所有 Markdown/MDX 内容通过内容集合校验并成功编译，不得因单篇内容导致整站构建失败。

#### Scenario: 全量内容构建
- **WHEN** 执行站点生产构建
- **THEN** `src/content/docs/` 与 `src/content/blog/` 下的全部内容被加载、校验并编译，构建结束状态为成功

#### Scenario: 内容改动前先做兼容性探测
- **WHEN** 升级内容编译链或调整站点配置
- **THEN** 先覆盖 `src/content/docs/` 与 `src/content/blog/` 的全部内容执行兼容性检查，再执行完整构建；任一内容 schema 或编译错误都使构建失败

## ADDED Requirements

### Requirement: Sitemap 是必需的规范 URL 出口

生产构建 MUST 生成可解析的 `sitemap.xml`，列出所有受保护的规范 URL；除根 URL 外，`loc` 不得带尾斜杠，也不得列出错误页或 Markdown 出口。

#### Scenario: 构建生成完整 sitemap
- **WHEN** 执行生产构建并完成 postbuild 阶段
- **THEN** `dist/sitemap.xml` 非空且可解析，所有 `scripts/url-baseline.txt` 中的受保护 URL 都能在 `<loc>` 列表中找到

#### Scenario: sitemap 内容保持规范
- **WHEN** 契约验收读取 `dist/sitemap.xml`
- **THEN** 每个 `<loc>` 唯一、无尾斜杠（根 URL 除外），不包含 404、`.md` 或 `llms.txt` 出口

#### Scenario: sitemap 缺失会阻断构建
- **WHEN** `dist/sitemap.xml` 被删除后执行契约验收
- **THEN** §6.5 失败且脚本返回非零退出码
