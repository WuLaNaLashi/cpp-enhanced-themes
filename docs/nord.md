# Nord C++ Enhanced / Nord C++ Enhanced Italic

基于 [Nord for Visual Studio Code](https://github.com/nordtheme/visual-studio-code) 0.19.0 修改：保留原版全部 UI 与 TextMate 配置，仅叠加 C++ 语义增强层。

色值约束：全部取自 Nord 官方 16 色 + 6 个 Nord 风格派生间色（同饱和度、同亮度家族内插值），不引入外来色系。

## 语义槽位色值

| 槽位 | 颜色 | 来源 |
|---|---|---|
| 函数调用点 | `#88C0D0` nord8 | 官方，不变 |
| 函数/方法声明定义点 | `#BAD7E2` | 派生（nord8→nord6） |
| 成员变量 | `#BAC8DB` | 派生 |
| 形参 | `#A2B5CD` | 派生 |
| 局部变量 | `#D8DEE9` nord4 | 官方，不变 |
| 内建类型关键字（TextMate） | `#6F91B6` | 派生（nord9 加深） |
| auto | `#8FBCBB` nord7 | 官方色 |
| typedef/using 别名 | `#8FBCBB` nord7 | 官方色 |
| 类/结构体/枚举类型名 | `#8FBCBB` nord7 | 官方，不变 |
| concept | `#8FBCBB` nord7 | 官方色（C++20 预留） |
| 模板参数 | `#7FA8A4` | 派生 |
| 命名空间 | `#5E81AC` nord10 | 官方色 |
| 宏 | `#D08770` nord12 | 官方色（全主题唯一橙，高频日志宏刻意醒目） |
| 枚举成员 | `#EBCB8B` nord13 | 官方色 |
| 运算符 | `#677C96` | 派生 |

## 原主题缺陷修复

- **补 `editorInlayHint.parameterForeground` / `typeForeground`**：原版缺这两个键，参数/类型内联提示会回退到默认红色
- **内建类型 TextMate 规则**：clangd 不给 `int`/`double` 等关键字发语义 token，原版里内建类型与控制关键字同为 nord9 蓝；本版拆为独立的暗蓝 `#6F91B6`（作用域限定 `source.cpp` / `source.c`）
- **构造/析构函数钉回函数色**：clangd-21 实测把构造函数发成 `class` 槽，用 `class.constructorOrDestructor` 规则恢复函数蓝

## Italic 变体

在基础版之上为 `storage.type`（类型关键字）与 `keyword.control.flow`（控制流关键字）增加斜体，仅 `fontStyle`，不改任何颜色。斜体范围参照 Zenrized Osaka 1.0.3。

## 预览

全槽位原版 vs 增强对比页：[`compare-nord.html`](compare-nord.html)（v1 审批历史页：[`preview-v1.html`](preview-v1.html)）。
