# Cpp-Enhanced-Themes

C++ 语义增强主题集合。收录的主题均由原版主题修改而来：原版面向所有语言，C++ 的语义信息利用率低——所有变量一个颜色、命名空间没有标记、宏混在函数里。本集合在原版基础上**只增不改**（UI 与原有 TextMate 规则全部保留），补上一套面向 C++ 的语义槽位配色，让 clangd 已经分析出的代码结构直接体现在颜色上。

## 通过颜色能区分的 C++ 语法特征

| 语法特征 | 语义槽位 | 区分意义 |
|---|---|---|
| 函数/方法的声明与定义点 | `function.declaration` `method.declaration` | 实现 vs 调用，一眼定位 |
| 构造/析构函数 | `class.constructorOrDestructor` | 保持函数色（clangd 将其归入 class 槽，不修会与类名撞色） |
| 成员变量 | `property` | `this->x` 的属性感，与局部变量分离 |
| 函数形参 | `parameter` | 签名与函数体之间可追踪 |
| 局部变量 | `variable` | 变量的基准色 |
| auto 推导 | `type.deduced` | 「类型是推导出来的」显性化 |
| 模板参数 | `typeParameter` | `vector<T>` 里的 T 不混入正文 |
| 命名空间 | `namespace` | 所有 `std::`、项目限定名成为结构标记 |
| 宏 | `macro` | 与函数分离——宏有坑，值得被看见 |
| 枚举成员 / 枚举类型名 | `enumMember` / `enum` | 常量语义显性化 |
| 运算符（弱化） | `operator` + TextMate `keyword.operator` | `== && +=` 退灰，视觉重量还给关键字 |
| 内建类型关键字（视原主题） | TextMate `storage.type` 兜底 | clangd 不发内建关键字的语义 token |

**有意不区分的**（实测后的设计决定）：

- 全局/局部/静态成员变量同槽同色——clangd 图例中三者同名 `variable`，且真实代码中可变全局极少
- `label` 槽不设色——不给罕见 token 类型设高饱和专属色，避免意外命中时满屏刺眼

## 收录的主题

| 主题 | 底座 | 增强说明 |
|---|---|---|
| Nord C++ Enhanced / **Italic** 变体 | [Nord for VS Code](https://github.com/nordtheme/visual-studio-code) 0.19.0 | [docs/nord.md](docs/nord.md) |
| Visual Assist Dark C++ Enhanced | [Visual Assist Dark](https://github.com/septag/vscode-visual-assist-dark) 1.0.0 | [docs/visual-assist-dark.md](docs/visual-assist-dark.md) |

## 安装

在 VS Code 扩展市场搜索 **Cpp-Enhanced-Themes**，或从 Releases 安装 `.vsix`。

语义槽位需要 clangd（或 cpptools）提供语义 token 才能完整呈现；无语义覆盖的部分（字面量、注释、预处理指令等）由 TextMate 规则兜底。

## 验证配色

命令面板 →「检查编辑器标记和作用域」（Inspect Editor Tokens and Scopes），点任意 token 可查看其实际语义类型与颜色。仓库内附 LSP 探针 [`docs/clangd-probe.py`](docs/clangd-probe.py)，可直接向 clangd 查询某个文件的语义 token 图例，用于核对槽位设计。
