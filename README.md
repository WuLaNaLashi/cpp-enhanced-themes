# Nord C++ Enhanced

Nord 主题的 C++ 语义增强版。基于官方 [Nord for Visual Studio Code](https://github.com/nordtheme/visual-studio-code) 0.19.0 **只增不改**：UI 与全部 TextMate 规则原样保留，新增语义 token 配色（semanticTokenColors）和少量 C++ TextMate 兜底规则。

色值全部来自 Nord 官方 16 色 + 6 个 Nord 风格派生间色，无外来色系。

## 语义槽位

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

另补：`editorInlayHint.parameterForeground/typeForeground`（官方 Nord 0.19 缺这两个键，会导致参数提示回退默认红色）；构造/析构函数用 `class.constructorOrDestructor` 钉回函数蓝（clangd-21 实测把构造函数发成 class 槽）。

## 安装

```sh
code --install-extension nord-cpp-enhanced-0.1.0.vsix
```

需要 clangd（或 cpptools）提供语义 token 才能呈现完整效果；无语义覆盖的部分由 TextMate 兜底。

## 设计依据

语义槽位划分基于 clangd-21 实测（5 个文件约 2600 个 token 的图例探测）：内建类型关键字/字面量/注释/this clangd 不发 token，故走 TextMate；全局/局部/静态成员变量在 clangd 图例中同名 `variable`，按名映射后同色。详见 `docs/preview-v1.html`（v1 审批预览页）。

发布前待办：`package.json` 的 `publisher` 与 `repository` 为占位符，需替换为真实值，另需补 icon 与 LICENSE 文本。
