# Spec Delta

## MODIFIED Requirements

### Requirement: 工具链版本固定

仓库 MUST 在版本控制中显式声明 Node 最低版本范围与包管理器精确版本，任何开发者或 CI 环境读取仓库后无需口头约定即可得到相同版本。

#### Scenario: 新环境读取版本约束
- **WHEN** 开发者克隆仓库并检查 `.nvmrc` 与 `package.json`
- **THEN** `.nvmrc` 给出满足构建要求的 Node 版本，`package.json` 给出 `engines.node >=22.23.4` 与精确的 `packageManager: pnpm@10.34.9`

#### Scenario: 版本不符合时给出可执行提示
- **WHEN** 使用的 Node 版本低于仓库声明的最低版本
- **THEN** 安装或构建过程失败并提示所需版本，而不是静默产出不一致的产物

### Requirement: CI 与本地环境同构

CI 的所有构建 workflow MUST 与本地使用相同的包管理器、Node 版本来源与安装方式。

#### Scenario: PR 触发构建检查
- **WHEN** 向主干分支提交 PR
- **THEN** `test-deploy.yml` 从 `.nvmrc` 读取 Node 版本，使用仓库声明的 pnpm 版本执行冻结安装并跑通构建

#### Scenario: 推送主干触发部署
- **WHEN** 提交合入主干分支
- **THEN** `deploy.yml` 从 `.nvmrc` 读取与 PR 相同的 Node 版本，使用仓库声明的 pnpm 版本完成构建并将产物发布到站点分支
