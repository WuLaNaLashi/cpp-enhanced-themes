# C++ Enhanced Themes

C++ 语义增强主题集合（规划中，当前收录两个底座）。每个主题基于原主题**只增不改**：UI 与全部 TextMate 规则原样保留，新增同一套语义槽位结构（semanticTokenColors）和少量 C++ TextMate 兜底规则——函数声明/成员变量/形参/auto/模板参数/命名空间/宏/枚举成员/运算符各自成槽。

- **Nord C++ Enhanced** / **Nord C++ Enhanced Italic** — 基于 [Nord for VS Code](https://github.com/nordtheme/visual-studio-code) 0.19.0，色值取 Nord 16 色 + 6 个派生间色；Italic 变体斜体范围抄 Zenrized Osaka（`storage.type` + `keyword.control.flow`）
- **Visual Assist Dark C++ Enhanced** — 基于 [Visual Assist Dark](https://github.com/septag/vscode-visual-assist-dark) 1.0.0，色值取 VA Dark 自身色系（函数橙 `#ff8000` / 类型金 `#FFD700` / 卡其 `#BDB76B`）；内建类型官方已与关键字天然区分（金 vs 紫），无需额外规则；已补 `semanticHighlighting: true`（原主题缺失该开关，语义高亮整体不生效）

## 语义槽位（以 Nord 为例，VA 同构）

| 槽位 | 颜色 | 来源 |
|---|---|---|
| 函数调用点 | `#88C0D0` nord8 | 官方，不变 |
| 函数/方法声明定义点 | `#BAD7E2` | 派生 |
| 成员变量 | `#BAC8DB` | 派生 |
| 形参 | `#A2B5CD` | 派生 |
| 局部变量 | `#D8DEE9` nord4 | 官方，不变 |
| 内建类型关键字（TextMate） | `#6F91B6` | 派生 |
| auto | `#8FBCBB` nord7 | 官方色 |
| 类/结构体/枚举类型 | `#8FBCBB` nord7 | 官方，不变 |
| 模板参数 | `#7FA8A4` | 派生 |
| 命名空间 | `#5E81AC` nord10 | 官方色 |
| 宏 | `#D08770` nord12 | 官方色 |
| 枚举成员 | `#EBCB8B` nord13 | 官方色 |
| 运算符 | `#677C96` | 派生 |

另补（两个主题同构）：`editorInlayHint.parameterForeground/typeForeground`（原主题缺键会导致参数提示回退默认红色）；构造/析构函数用 `class.constructorOrDestructor` 钉回函数色（clangd-21 实测把构造函数发成 class 槽）。

### Visual Assist Dark 变体的槽位值

| 槽位 | 颜色 | 说明 |
|---|---|---|
| 函数调用点 | `#FF8000` | 官方橙，不变 |
| 函数/方法声明定义点 | `#E9A969` | 派生（橙+白） |
| 成员变量 | `#9A955A` | 派生（卡其加深） |
| 形参 | `#C9C9A7` | 派生（卡其提灰） |
| 局部变量 | `#BDB76B` | 官方卡其，不变 |
| auto / 类 / 枚举类型 | `#FFD700` | 官方金，语义钉色 |
| 模板参数 | `#C4B03E` | 派生（金降饱和） |
| 命名空间 | `#8A8A8A` | 官方 section 灰 |
| 宏 | `#BD63C5` | 预处理紫（VS 传统） |
| 枚举成员 | `#9CDCFE` | 官方 css 段浅蓝 |
| 运算符 | `#687687` | 官方 js 段灰 |

## 安装

```sh
code --install-extension nord-cpp-enhanced-0.2.0.vsix
```

需要 clangd（或 cpptools）提供语义 token 才能呈现完整效果；无语义覆盖的部分由 TextMate 兜底。

## 设计依据

语义槽位划分基于 clangd-21 实测（5 个文件约 2600 个 token 的图例探测）：内建类型关键字/字面量/注释/this clangd 不发 token，故走 TextMate；全局/局部/静态成员变量在 clangd 图例中同名 `variable`，按名映射后同色。详见 `docs/preview-v1.html`（v1 审批预览页）。

发布：publisher 已注册为 **HX**。待办：仓库推送到 GitHub 后补 `package.json` 的 `repository` 字段（推送前发布用 `--allow-missing-repository`）；可选补 `icon.png`（无则用默认灰图）。发布命令：`npx @vscode/vsce publish -p <PAT>`（首次先在 marketplace.visualstudio.com/manage 创建 publisher `HX`，PAT 需勾选 Marketplace → Manage 权限）。
