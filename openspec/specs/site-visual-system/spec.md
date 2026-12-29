# site-visual-system Specification

## Purpose

定义站点的视觉与可访问性契约：排版度量、明暗主题对比度、键盘焦点、响应式无横向溢出与导航可达，确保全站视觉层改版不牺牲可读性与可访问性。

## Requirements

### Requirement: 正文排版度量与三套字体

内容页正文 MUST 使用 16–18px 字号与不小于 1.7 的行高，正文栏宽度 MUST 在 36–42em 之间；展示标题、正文与代码 MUST 使用互不相同的字体栈。

#### Scenario: 正文度量在桌面宽度成立
- **WHEN** 在 1440px 视口渲染任一内容页
- **THEN** 正文容器计算字号在 16–18px 之间、行高不小于 1.7、内容宽度不大于 42em 且不小于 36em

#### Scenario: 三套字体互不相同
- **WHEN** 读取内容页标题、正文段落与代码块的 computed font-family
- **THEN** 三者两两不同

### Requirement: 明暗主题对比度

浅色与深色主题下，正文文字、次要文字与链接颜色对其背景的对比度 MUST 不低于 4.5:1；`prefers-color-scheme: dark` 生效时页面背景 MUST 切换为深色。

#### Scenario: 浅色主题 token 对比度达标
- **WHEN** 对浅色主题的正文、次要文字、链接 token 计算相对背景的对比度
- **THEN** 每一项都不低于 4.5:1

#### Scenario: 深色主题 token 对比度达标
- **WHEN** 在 `prefers-color-scheme: dark` 下对正文、次要文字、链接 token 计算相对背景的对比度
- **THEN** 每一项都不低于 4.5:1，且页面背景亮度低于浅色主题背景

### Requirement: 键盘焦点可见

所有链接与可交互控件 MUST 在键盘聚焦时显示可见焦点样式，outline 宽度不小于 2px 且颜色与背景有区分。

#### Scenario: Tab 聚焦链接
- **WHEN** 用键盘 Tab 聚焦页头或正文中的链接
- **THEN** 计算样式的 outline-style 不为 none 且 outline-width 不小于 2px

### Requirement: 三个宽度无横向溢出

首页、`/blog`、文章页、`/docs`、笔记页、`/search` 与 404 在 1440 / 768 / 390 视口下 MUST 满足页面根元素 `scrollWidth <= innerWidth`。

#### Scenario: 三个视口宽度均无页面级横向滚动
- **WHEN** 分别以 1440、768、390 宽度渲染上述页面
- **THEN** 每个页面 `document.documentElement.scrollWidth` 不大于 `window.innerWidth`

### Requirement: 全站共享外壳与导航可达

所有已发布页面（含 404）MUST 渲染同一外壳：页头包含指向 `/docs`、`/blog` 与 `https://devtools.ga0x.com` 的链接，页脚包含当前年份版权、备案号 `京ICP备19047090号`（链接 `https://beian.miit.gov.cn/`）与 `/llms.txt` 链接；当前栏目链接带 `aria-current`。

#### Scenario: 404 页复用外壳
- **WHEN** 检查构建产物 `dist/404.html`
- **THEN** 其中存在与其它页面一致的页头导航与页脚备案号、`llms.txt` 链接

#### Scenario: 当前栏目标识
- **WHEN** 访问 `/blog` 或任一 `/blog/...` 页面
- **THEN** 页头「文章」链接带 `aria-current="page"`

### Requirement: 非搜索页零客户端脚本

除 `/search` 外所有 HTML 产物 MUST 不包含 `<script>` 标签；`/search` 只加载 Pagefind UI 相关脚本。

#### Scenario: 内容页无脚本标签
- **WHEN** 扫描 `dist/` 下除 `search.html` 外的全部 HTML 文件
- **THEN** 匹配到的 `<script` 数量为零

### Requirement: 笔记页构建期导航

笔记页 MUST 在构建产物中包含完整笔记目录树（当前项带 `aria-current="page"`）、页内目录（每个锚点目标 id 都存在于同一页面）、由 `url_path` 生成的面包屑，以及按路径字典序排列且边界只有一侧的上一篇 / 下一篇；1080px 及以下宽度时目录 MUST 折叠进 `<details>`。

#### Scenario: 页内目录锚点均有效
- **WHEN** 解析任一笔记页 HTML 的页内目录链接
- **THEN** 每个 `#id` 都能在同页找到对应 `id` 元素

#### Scenario: 侧栏覆盖全部笔记且标记当前页
- **WHEN** 解析任一笔记页 HTML 的侧栏目录
- **THEN** 条目数等于笔记总数，且当前页对应链接带 `aria-current="page"`

#### Scenario: 窄屏折叠目录
- **WHEN** 在 390px 视口渲染笔记页
- **THEN** 侧栏目录与页内目录位于 `<details>` 内，正文首屏不被目录遮挡

### Requirement: 文章页元信息与翻页

文章页 MUST 展示与 frontmatter 一致的发布日期与全部标签，并按发布日期提供上一篇（更早）与下一篇（更新），最早与最新文章只有一侧存在。

#### Scenario: 标签完整展示
- **WHEN** 检查任一文章页 HTML
- **THEN** frontmatter 中每个标签文本都出现在页面中

#### Scenario: 边界文章只有一侧翻页
- **WHEN** 检查最新文章与最早文章页面
- **THEN** 最新文章只有「上一篇」、最早文章只有「下一篇」

### Requirement: 列表页分组与实时统计

`/blog` MUST 按年份倒序分组；`/docs` MUST 按一级主题分组并显示每组条目数；首页展示的文章数、笔记数与起始年份 MUST 由内容集合实时计算，等于实际值。

#### Scenario: 首页统计等于集合数量
- **WHEN** 对比首页显示的文章数、笔记数与 `src/content` 实际内容页数
- **THEN** 两者一致（18 与 25）

#### Scenario: 文章按年份倒序
- **WHEN** 检查 `/blog` 产物的年份标题顺序
- **THEN** 年份标题按数值从大到小排列
