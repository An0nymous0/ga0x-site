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
