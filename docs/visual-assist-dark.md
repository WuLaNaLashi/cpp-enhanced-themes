# Visual Assist Dark C++ Enhanced

基于 [Visual Assist Dark](https://github.com/septag/vscode-visual-assist-dark) 1.0.0 修改：保留原版全部 UI 与 TextMate 配置，仅叠加 C++ 语义增强层（含补 `semanticHighlighting` 开关）。

色值约束：全部取自 VA Dark 自身色系（函数橙 `#FF8000`、类型金 `#FFD700`、正文卡其 `#BDB76B`），派生色为家族内插值。

## 关键修复

- **补 `semanticHighlighting: true`**：原主题缺失该开关，在「由主题配置」模式下语义高亮整体不生效——不补则一切语义槽位无效。这是本变体最重要的一处修改。

## 语义槽位色值

| 槽位 | 颜色 | 来源 |
|---|---|---|
| 函数调用点 / 声明 / 定义 | `#FF8000` | 官方橙，不变（声明区分已移除：语法形状已可见，见 slots.json） |
| 成员变量 | `#9A955A` | 派生（卡其加深） |
| 形参 | `#C9C9A7` | 派生（卡其提灰） |
| 局部变量 | `#BDB76B` | 官方卡其，不变 |
| auto / 类 / 枚举类型名 | `#FFD700` | 官方金，语义钉色 |
| typedef/using 别名 / concept | `#FFD700` | 官方金 |
| 模板参数 | `#C4B03E` | 派生（金降饱和） |
| 命名空间 | `#8A8A8A` | 官方 section 灰 |
| 宏 | `#BD63C5` | 预处理紫（VS 传统，宏与指令同族） |
| 枚举成员 | `#9CDCFE` | 官方 css 段浅蓝 |
| 运算符 | `#687687` | 官方 js 段灰 |
| 内建类型关键字 | 不修改 | 官方已与关键字天然区分（storage.type 金 vs keyword 紫） |

## 预览

全槽位原版 vs 增强对比页：[`compare-va-dark.html`](compare-va-dark.html)。 |

## 与 Nord 变体的结构差异

- **内建类型**：VA 官方已区分类型与关键字，无需 TextMate 规则；Nord 版则需要
- **运算符弱化**：官方对 `==` `=` `+` 设有更具体的亮灰规则，覆盖时必须显式列出这些子作用域
- **宏**：沿用预处理紫而非独立新色，遵循 VS 家族「宏与预处理指令同色」的传统
