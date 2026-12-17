# Cpp-Enhanced-Everforest

基于 [Everforest](https://github.com/sainnhe/everforest-vscode) 0.3.0（Everforest Dark）修改：保留原版全部 UI、TextMate 配置与其自带语义层，按本集合的标准槽位规范叠加/覆盖。

## 与其他底座的差异

- **唯一一处对原版的修改**：应用户要求，`editor.background` 从官方 `#2d353b`（偏灰绿）加深至 **`#272e33`**（Everforest 官方 hard 档，家族内色值）；侧栏、状态栏等面板保持 `#2d353b`，形成「编辑区更深、面板略浅」的两层深度。其余三个底座均为零修改。
- **底座自带 26 条语义规则**（`semanticTokenColors`），但全部带语言限定（`:typescript` / `:python` / `:rust` 等），与 C++ 槽位零冲突——它们继续服务 TS/Python/Rust，C++ 走本集合的标准槽位。
- `semanticHighlighting` 开关官方已开，无需补。

## 语义槽位色值

| 槽位 | 颜色 | 来源 |
|---|---|---|
| 函数（调用/声明/定义） | `#a7c080` 绿 | 官方，不变 |
| 构造/析构函数 | `#a7c080` 绿 | 钉回函数色 |
| 成员变量 | `#83c092` 青 | 官方（`variable.other.member` 即青），语义钉色 |
| const 成员 | `#6FA783` | 派生（青降档） |
| 局部变量 | `#d3c6aa` | 官方，不变 |
| const 局部 | `#B5AC96` | 派生（降档） |
| 形参 | `#e69875` 橙 | 官方橙 accent，语义钉色 |
| 按可变引用传递的形参 | `#D9832F` | 派生（橙加深） |
| auto / typedef / 类 / 枚举类型名 | `#7fbbb3` 蓝 | 官方类型蓝，语义钉色 |
| 模板参数 / concept | `#6A9995` | 派生（蓝降档，与类型区分） |
| 命名空间 | `#859289` | 官方注释灰，L3 弱化 |
| 宏 | `#d699b6` 紫 | 官方预处理紫，保留 |
| 枚举成员 | `#d699b6` 紫 | 官方 constant.language 紫 |
| 运算符 | `#859289` | 弱化（原版与关键字同橙红） |
| 废弃 API | `#859289` + 删除线 | 统一弱化 |
| 内建类型关键字 | 不修改 | 官方 storage.type 蓝已与关键字红区分 |

色彩语义约定：**红色（`#e67e80`）在本主题中仅代表错误/异常语义**，正常代码元素不使用红色。

## 预览

全槽位原版 vs 增强对比：[`compare-everforest.png`](images/compare-everforest.png)（真实渲染截图，含加深背景效果）。
