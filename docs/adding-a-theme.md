# 接入新底座主题

三步接入一个新的底座配色：

1. **vendored 底座**：把官方主题 JSON 放进 `sources/`（文件名带版本号，`sources/README.md` 登记来源 URL 与版本），需要时清除 `/* */` 注释以通过 JSON 解析
2. **色板**：新建 `tools/palettes/<底座名>.json`——复制任一现有色板，改 `base` 指向新底座，按新主题自身色系逐槽定色（约束见 README 设计原则：槽位键集合必须与 `tools/slots.json` 完全一致，多槽少槽 `build.py` 直接报错）。**接入前必查**：grep 底座源文件的 `editorInlayHint` 键——若底座定义了 `typeBackground` / `parameterBackground` 等**按键**背景，它们会压过通用的 `editorInlayHint.background`（Everforest 即此坑），色板的 `colorsExtra` 必须逐键覆盖
3. **构建与接线**：`python3 tools/build.py` 生成 `themes/*.json`；在 `package.json` 的 `contributes.themes` 里登记输出的文件与标签

验证顺序：`tools/verify.py`（LSP 层自动核对）→ 本机安装切换主题 → Inspect Editor Tokens 逐槽过一眼 → 视觉确认后才提交。
