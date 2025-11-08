# 公众号自动排版工具（Markdown → 微信文章 HTML）

一个将 Markdown 文档一键转换为适配微信公众号文章的 HTML 的工具，包含图形界面（PyQt）与命令行脚本两种使用方式。支持目录生成、标题样式化、代码高亮、图片处理，以及在 96微信编辑器页面中的自动粘贴与预览。

## 项目概述
- 目标：提升从 Markdown 到微信富文本的排版效率与一致性，减少手工复制和样式调整。
- 特色：内置可编辑的完整 HTML 模板、标题图片可配置、自动生成目录、支持代码块与图片识别、一键粘贴到 96微信编辑器。
- 形态：
  - GUI：`md转换文章脚本GUI_PyQt.py`
  - CLI：`md转换文章脚本.py`

## 系统架构
```mermaid
flowchart LR
  U[用户] -->|选择 MD/点击转换| GUI[PyQt GUI]
  GUI -->|后台线程| CT[ConvertThread]
  CT -->|调用子进程| CS[md转换文章脚本.py]
  CS -->|确保存在| Tmpl[./html/模版.html\nensure_html_template]
  CS --> Out[./html/<name>.md.html]
  GUI --> Prev[QWebEngineView 预览]
  GUI --> WX[加载 bj.96weixin.com]
  WX --> Paste[JS 注入\nUEditor/iframe/contenteditable]
```

## 功能模块

| 模块 | 说明 | 入口/类 | 关键方法/点 | 输出/作用 |
|---|---|---|---|---|
| 模板保障 | 首次运行自动创建 `./html/模版.html` 与目录 | `ensure_html_template` | 写入默认模板及 CSS 引用 | 统一排版基础结构 |
| 目录生成 | 从 MD 标题生成目录段落并写入 `output.html` | `writeTitle` | 识别 `##`（中文序号/数字） | 目录占位与导航 |
| 内容提取 | 按章节范围提取内容片段 | `getContent` | 正则定位 start/end；再分类代码/图片/文本 | 结构化内容 Section |
| 标题样式 | 生成 1/2/3 级标题样式段 | `soupTitleHtml`/`soupTitle2Html`/`soupTitle3Html` | 使用图片 + CSS 样式 | 微信风格标题 |
| 内容样式 | 文本段样式化（缩进/字号/行距） | `soupContentHtml` | 包装为 `_editor` Section | 统一阅读体验 |
| 代码高亮 | 将代码块转为高亮 HTML | `format_code_to_html` | `pygments` + `HtmlFormatter` | 贴近微信编辑器的代码显示 |
| 最终整合 | 将所有片段插入模板并输出最终 HTML | `writeHtml` | 在 `_editor` 区域插入内容 | `./html/<name>.md.html` |
| GUI 转换 | 后台线程执行脚本，展示日志与预览 | `MdToHtmlConverter`/`ConvertThread` | 信号：日志/完成/显示HTML | 便捷交互与可视化 |
| 自动粘贴 | 将 HTML 注入 96微信编辑器 | `_paste_html_to_96weixin_with_retry` | 支持 UEditor/iframe/contenteditable | 减少手工粘贴错误 |
| 设置中心 | 编辑完整模板与标题图片 | `SettingsDialog` | 自动预览，保存回模板/脚本 | 自定义品牌与样式 |

## 转换流程
```mermaid
flowchart TD
  A[选择/复制 MD 文件到 ./html] --> B[解析目录标题]
  B --> C[writeTitle 写入目录到 output.html]
  C --> D[遍历章节: 计算 start/end]
  D --> E[getContent 分类提取]
  E --> F[生成 Section: 标题/文本/代码/图片]
  F --> G[writeHtml 插入模板]
  G --> H[输出 ./html/<name>.md.html]
  H --> I[GUI 展示源代码与渲染预览]
  I --> J[自动粘贴到 96微信编辑器]
```

## 查询流程说明（内容识别与匹配）
- 目录标题识别：
  - 使用正则匹配 `##` 开头的行，支持两类标题：
    - 中文序号格式：`## ... 一、...` `## ... 二、...`
    - 数字小节格式：`## 1.x`、`## 2.x` 等
  - 生成用于目录写入的 `titleList`；同时生成 `matchTitleList` 作为章节边界。
- 章节范围查询：
  - 对于每个章节，确定 `start_pattern` 与 `end_pattern`，用 `re.DOTALL` 在全文中查找范围内容。
- 片段分类匹配：
  - 代码块：匹配三引号 ``` 包裹的内容，调用 `format_code_to_html` 转为高亮 HTML。
  - 图片：识别 Markdown 图片 `![]()` 与原生 `<img>` 标签，统一纳入 Section。
  - 文本：剩余纯文本使用 `soupContentHtml` 包装为具有行距、缩进的段落。
- 标题层级判断：
  - 含 `、` 的视为大标题（一级）使用 `soupTitleHtml`。
  - 含 `.` 的按层级区分二级/三级，分别使用 `soupTitle2Html`/`soupTitle3Html`。

## 技术栈
- 语言与运行时：`Python 3.9+`
- GUI：`PyQt5`、`QtWebEngine`（`QWebEngineView`）
- HTML 解析与构造：`BeautifulSoup4`
- Markdown/代码：`markdown-it-py`（表格解析兜底）、`Pygments`（代码高亮）
- 样式与模板：项目内置 `模版.html` 引用 `index.css`/`mp_content.css`
- 其他：`subprocess`（子进程调用）、`QThread`（后台转换）、`urllib.request`（图片预览）

## 目录结构
- `md转换文章脚本.py`：核心转换流程与模板保障、目录/内容生成。
- `md转换文章脚本GUI_PyQt.py`：图形界面，文件选择、日志、HTML 预览、网站集成与设置中心。
- `html/`：输出目录与模板所在位置（`模版.html`、最终 `*.md.html`）。
- `.gitignore`：忽略大多数 `*.html`，保留 `模版.html`。

## 安装与运行
- 安装依赖：
  - `pip install PyQt5 PyQtWebEngine beautifulsoup4 markdown-it-py pygments yapf`
- GUI 运行：
  - `python md转换文章脚本GUI_PyQt.py`
- CLI 运行：
  - 将待转换的 Markdown 文件复制/选择后，执行：
  - `python md转换文章脚本.py <your.md>`（GUI 已自动将 MD 复制到 `./html/` 并调用此脚本）

## 使用指南（GUI）
- 文件选择：点击“浏览…”，选择本地 Markdown 文件。
- 开始转换：点击“开始转换”，后台线程执行并输出日志。
- HTML 预览：
  - 左侧显示 HTML 源码，右侧使用 `QWebEngineView` 渲染预览。
- 自动粘贴：
  - 下方内嵌打开 `https://bj.96weixin.com/`，完成转换后自动尝试注入 HTML 内容（兼容 UEditor/iframe/contenteditable）。
- 复制与打开：
  - “复制HTML内容”将结果放入剪贴板；“打开输出目录”直达 `./html/`。
- 设置中心：
  - 点击“设置”，可编辑完整模板 HTML、配置二/三级标题图片与底部引导图片；支持自动预览与保存。

## 配置说明
- 模板文件：`./html/模版.html`
  - 作为最终内容的基础骨架，可直接在设置中心中编辑。
- 标题图片：
  - 设置中心会从 `md转换文章脚本.py` 中读取并可回写二/三级标题图片 URL。
- 底部引导图片：
  - 从模板中定位特定 `<img>` 标签并替换其 `src`。

## 输出说明
- 最终文件：`./html/<name>.md.html`
- 中间文件：`./html/output.html`（目录写入阶段使用）

## Markdown 写作建议
- 章节标题：建议使用 `##` 作为章节层级，配合中文序号或数字序号。
- 代码块：使用三引号 ``` 包裹，并可注明语言以提升高亮效果。
- 图片：优先使用标准 Markdown 图片语法 `![]()`，也兼容原生 `<img>`。

## 常见问题
- 预览图片无法显示：检查图片 URL 是否有效，且 `QWebEngineView.setHtml` 的 base URL 指向 `./html/`。
- 自动粘贴失败：可能因站点未就绪，已内置重试（默认 5 次，延迟 800ms）；可手动点击编辑器或使用“复制HTML内容”。
- 输出路径：GUI 固定输出目录为 `./html/`，CLI 也基于该目录。

## 后续计划
- 更健壮的表格解析与样式化（已提供 `parse_md_table` 兜底）。
- 配置持久化与多模板管理。
- 标题样式预设切换与可视化选择。