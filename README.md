# Cpp-Enhanced-Themes

一组针对 C++ 开发优化的 VS Code 配色主题。

以现有优秀主题为底座，在完整保留原主题 UI 风格与 TextMate 配置的基础上，利用 clangd 提供的 Semantic Tokens 增强 C++ 代码的语义辨识度：函数声明与调用点、成员变量、局部变量、函数形参、auto 推导、模板参数、命名空间、宏、枚举成员……各自拥有独立的视觉身份。

**不改变原主题的整体视觉风格，只增强 C++ 代码的语义表达。**

## 效果展示

同一份 C++ 样例（[`docs/acceptance.cpp`](docs/acceptance.cpp)），左：原版主题，右：C++ Enhanced。VS Code + clangd-21 真实渲染，自动截图。

**Cpp-Enhanced-Nord**

![Nord 原版 vs 增强](docs/images/compare-nord.png)

**Cpp-Enhanced-VA-Dark**

![VA Dark 原版 vs 增强](docs/images/compare-va-dark.png)

**Cpp-Enhanced-Solarized**

![Solarized Osaka 原版 vs 增强](docs/images/compare-solarized.png)

**Cpp-Enhanced-Everforest**（加深背景 `#272e33`）

![Everforest 原版 vs 增强](docs/images/compare-everforest.png)

**Cpp-Enhanced-Light**（亮色）

官方的浅色是个人用过最舒服的浅色——本项目在其基础上叠加 C++ 语义增强。

![Light 原版 vs 增强](docs/images/compare-light.png)

## 设计原则

- **语义优先**：颜色表达代码角色，不追求 token 类型的穷举区分
- **风格继承**：槽位颜色全部取自底座主题自身色系（同饱和度、同亮度家族内派生），不引入外来色系
- **强度分级**：
  | 级别 | 对象 | 目的 |
  |---|---|---|
  | 一级·重点 | 函数、类型、宏、枚举成员 | 快速识别核心元素 |
  | 二级·辅助 | 成员变量、局部变量、形参、模板参数 | 辅助追踪数据流与类型关系 |
  | 三级·弱化 | 命名空间、运算符 | 结构提示，不干扰主体 |
- **克制增强**：只有显著改善阅读的语义差异才值得独立配色；实测依据统一记录在 [`tools/slots.json`](tools/slots.json)

## C++ 语义增强映射

| 语法特征 | 语义槽位 | 区分意义 |
|---|---|---|
| 构造/析构函数 | `class.constructorOrDestructor` | 保持函数色（clangd 将其归入 class 槽，不修会与类名撞色） |
| 成员变量 | `property` | `this->x` 的属性感，与局部变量分离 |
| 函数形参 | `parameter` | 签名与函数体之间可追踪 |
| const 局部 / const 成员 | `variable.readonly` `property.readonly` | 常量同色相降档明度 |
| 局部变量 | `variable` | 变量的基准色 |
| auto 推导 | `type.deduced` | 「类型是推导出来的」显性化 |
| typedef / using 别名 | `type` | 归入类型家族 |
| 模板参数 | `typeParameter` | `vector<T>` 里的 T 不混入正文 |
| concept | `concept` | C++20 类型约束（预留） |
| 命名空间 | `namespace` | 所有 `std::`、项目限定名成为结构标记 |
| 宏 | `macro` | 与函数分离——宏有坑，值得被看见 |
| 枚举成员 / 枚举类型名 | `enumMember` / `enum` | 常量语义显性化 |
| 运算符（弱化） | `operator` + TextMate `keyword.operator` | 语义层管 clangd 发出的运算符，TextMate 层兜住其余 |
| 废弃 API | `*.deprecated` | 灰化 + 删除线：一眼可见「别再调这个」 |
| 按可变引用传递的形参 | `parameter.usedAsMutableReference` | 暖色变体：该函数可能修改实参 |

**有意不区分的**（实测后的设计决定，详见 [`tools/slots.json`](tools/slots.json)）：

- 全局/局部/静态成员变量同槽同色——clangd 图例中三者同名 `variable`，且真实代码中可变全局极少
- `label` 槽不设色——不给罕见 token 类型设高饱和专属色，避免意外命中时满屏刺眼

## 收录的主题

| 主题 | 底座 | 增强说明 |
|---|---|---|
| Cpp-Enhanced-Nord / **Italic** 变体 | [Nord for VS Code](https://github.com/nordtheme/visual-studio-code) 0.19.0 | [docs/nord.md](docs/nord.md) |
| Cpp-Enhanced-VA-Dark | [Visual Assist Dark](https://github.com/septag/vscode-visual-assist-dark) 1.0.0 | [docs/visual-assist-dark.md](docs/visual-assist-dark.md) |
| Cpp-Enhanced-Solarized | [Solarized Osaka](https://github.com/sherloach/solarized-osaka) 0.1.1 | [docs/solarized-osaka.md](docs/solarized-osaka.md) |
| Cpp-Enhanced-Everforest | [Everforest](https://github.com/sainnhe/everforest-vscode) 0.3.0 | [docs/everforest.md](docs/everforest.md) |
| Cpp-Enhanced-Light（亮色） | VS Code 内置 Light+ / Light Modern | [docs/light-plus.md](docs/light-plus.md) |

主题文件由 `tools/build.py` 从底座源文件（`sources/`）与色板（`tools/palettes/`）生成，不手工编辑；接入新底座的流程见 [`docs/adding-a-theme.md`](docs/adding-a-theme.md)。

## 安装

在 VS Code 扩展市场搜索 **Cpp-Enhanced-Themes**，或从 Releases 安装 `.vsix`。

语义槽位由 **clangd** 提供语义 token（其他语言服务器的语义支持未验证）；无语义覆盖的部分（字面量、注释、预处理指令等）由 TextMate 规则兜底。

## 语义支持与工作原理

- clangd 分析代码后按 LSP Semantic Tokens 协议为每个标识符标注语义类型与修饰符
- 主题的 `semanticTokenColors` 将这些类型映射为颜色：语义覆盖到的位置按语义规则渲染，未覆盖的位置完全回退原版 TextMate 规则
- 槽位规范是**主题侧的视觉映射规范**，不绑定任何语言服务器的分类体系——当前按 clangd-21 实测校准（个别 clangd 间歇行为已记录在 slots.json），接入其他语言服务器需重新校准

## 验证

- **LSP 层（自动）**：`python3 tools/verify.py` —— 探针向 clangd 查询 [`docs/acceptance.cpp`](docs/acceptance.cpp) 的语义 token，逐行断言与期望槽位相符
- **颜色层（人工）**：命令面板 →「检查编辑器标记和作用域」（Inspect Editor Tokens and Scopes），点任意 token 查看实际语义类型与颜色

## 开发与构建

```
sources/               底座原版主题（vendored，登记来源与版本）
tools/slots.json       语义槽位规范（单一事实源）
tools/palettes/        每底座一份色板
tools/build.py         生成器：底座 + 槽位 + 色板 → themes/*.json（含键集合校验）
```

构建：`python3 tools/build.py`。发布：`git tag v0.2.x && git push origin v0.2.x`（GitHub Actions 自动打包发布）。
