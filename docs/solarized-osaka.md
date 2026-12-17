# Cpp-Enhanced-Solarized

基于 [Solarized Osaka](https://github.com/sherloach/solarized-osaka) 0.1.1 修改：保留原版全部 UI、TextMate 配置与其自带语义层，按本集合的标准 18 槽规范叠加/覆盖。

底座特性：这是收录主题中唯一自带语义层（12 条 `semanticTokenColors` + `semanticHighlighting` 开关）的底座——变量浅灰 `#9EACAD`、property 蓝 `#268BD2`、类黄 `#B58900` 的官方取向被保留，我们只补齐集合标准的其余槽位。

色值约束：全部取自 Solarized Osaka 自身色系（Solarized 八色 accent + Osaka 自定义灰青），派生色为家族内插值。

## 语义槽位色值

| 槽位 | 颜色 | 来源 |
|---|---|---|
| 函数（调用/声明/定义） | `#268BD2` 蓝 | 官方，不变 |
| 构造/析构函数 | `#268BD2` 蓝 | 钉回函数色 |
| 成员变量 | `#268BD2` 蓝 | 官方语义即蓝，保留 |
| const 成员 | `#1E74A8` | 派生（蓝降档） |
| 局部变量 | `#9EACAD` | 官方语义，保留 |
| const 局部 | `#899597` | 派生（灰青降档） |
| 形参 | `#CB4B16` 橙 | 官方 TextMate 参数橙，语义钉色 |
| 按可变引用传递的形参 | `#D33E27` | 派生（橙→红） |
| auto / typedef / 类 / 枚举类型名 | `#B58900` 黄 | 官方类型黄，语义钉色 |
| 模板参数 / concept | `#6C71C4` 紫罗兰 | Solarized violet，regexp 场景外的闲置色 |
| 命名空间 | `#586E75` | 官方注释灰，L3 弱化 |
| 宏 | `#D33682` 品红 | Solarized 唯一闲置 accent；红色保留给错误/异常语义，正常代码不用红 |
| 枚举成员 | `#859900` 绿 | 官方语义，保留 |
| 运算符 | `#586E75` | 弱化（原版与关键字同绿） |
| 废弃 API | `#586E75` + 删除线 | 统一弱化 |
| 内建类型关键字 | 不修改 | 官方 storage.type 黄已与关键字绿区分 |

## 预览

全槽位原版 vs 增强对比：[`compare-solarized.png`](images/compare-solarized.png)（真实渲染截图）。
