#!/usr/bin/env bash
# 自动截图：在 Xvfb 虚拟显示中启动隔离 VS Code 实例，对每个主题截取真实渲染
# 产出：docs/images/compare-nord.png / compare-va-dark.png（原版 | 增强 并排）
# 前置：根目录有 cpp-enhanced-themes-*.vsix；npm 可联网
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W=/tmp/cppet-shoot
DISPLAY_NUM=99
PORT=9222

echo '== 0. 重建主题并打包新 vsix（杜绝旧 vsix 截图陷阱）=='
python3 "$ROOT/tools/build.py" >/dev/null
python3 "$ROOT/tools/make-vsix.py"
VSIX=$(ls "$ROOT"/cpp-enhanced-themes-*.vsix | head -1)
echo "VSIX=$VSIX"

rm -rf "$W"
# 清理上次失败运行遗留的孤儿实例（否则新安装/启动会被旧实例劫持卡死）
pkill -f "$W/profile" 2>/dev/null || true
sleep 2
pkill -9 -f "$W/profile" 2>/dev/null || true
mkdir -p "$W/profile/User" "$W/ext" "$W/ws" "$W/shooter" "$ROOT/docs/images"
# 清残留：旧 Xvfb/锁文件会让新显示起不来
pkill -f "Xvfb :$DISPLAY_NUM" 2>/dev/null || true
rm -f /tmp/.X"$DISPLAY_NUM"-lock /tmp/.X11-unix/X"$DISPLAY_NUM" 2>/dev/null || true
sleep 1
sed -E 's@//.*$@@; s@[[:space:]]+$@@' "$ROOT/docs/acceptance.cpp" | head -60 > "$W/ws/sample.cpp"

VSIX=$(ls "$ROOT"/cpp-enhanced-themes-*.vsix | head -1)
CODE=$(which code)

echo '== 1. 隔离实例装扩展（我们的 vsix 走正规注册，其余手拷+登记）=='
# 底座扩展若已从本机消失（如 everforest 被卸载），用 vendored 源文件现打极简原版包
mkdir -p "$W/ef-base/themes"
cp "$ROOT/sources/everforest-dark-0.3.0.json" "$W/ef-base/themes/everforest-dark.json"
python3 - "$W/ef-base" <<'PY'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
theme = {'label': 'Everforest Dark', 'uiTheme': 'vs-dark', 'path': './themes/everforest-dark.json'}
pkg = {'name': 'everforest-dark-base', 'publisher': 'base-themes', 'version': '0.3.0',
       'engines': {'vscode': '^1.70.0'},
       'contributes': {'themes': [theme]}}
(d / 'package.json').write_text(json.dumps(pkg, indent=2))
PY
python3 - "$W/ef-base" <<'PY'
import json, sys, zipfile
from pathlib import Path
w = Path(sys.argv[1])
with zipfile.ZipFile(w / 'ef-base.vsix', 'w', zipfile.ZIP_DEFLATED) as z:
    manifest = '''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="everforest-dark-base" Version="0.3.0" Publisher="base-themes"/>
    <DisplayName>Everforest Dark</DisplayName>
    <Categories>Themes</Categories>
  </Metadata>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
  </Assets>
</PackageManifest>'''
    z.writestr('extension.vsixmanifest', manifest)
    z.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011"><Default Extension="json" ContentType="application/json"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>')
    for p in sorted(w.rglob('*')):
        if p.is_file() and p.name != 'ef-base.vsix':
            z.write(p, f'extension/{p.relative_to(w)}')
PY
"$CODE" --user-data-dir="$W/profile" --extensions-dir="$W/ext" --install-extension="$W/ef-base/ef-base.vsix"
"$CODE" --user-data-dir="$W/profile" --extensions-dir="$W/ext" --install-extension="$VSIX"
ls "$W/ext"
cp -r ~/.vscode/extensions/llvm-vs-code-extensions.vscode-clangd-0.6.0 "$W/ext/" 2>/dev/null || true
cp -r ~/.vscode/extensions/arcticicestudio.nord-visual-studio-code-0.19.0 "$W/ext/" 2>/dev/null || true
cp -r ~/.vscode/extensions/septag.visual-assist-dark-1.0.0 "$W/ext/" 2>/dev/null || true
cp -r ~/.vscode/extensions/sherloach.solarized-osaka-0.1.1 "$W/ext/" 2>/dev/null || true
cp -r ~/.vscode/extensions/sainnhe.everforest-0.3.0 "$W/ext/" 2>/dev/null || true
python3 - "$W/ext" <<'PY'
import json, sys
from pathlib import Path
ext = Path(sys.argv[1])
reg_path = ext / 'extensions.json'
reg = json.loads(reg_path.read_text()) if reg_path.exists() else []
have = {e['identifier']['id'].lower() for e in reg}
for d in ext.iterdir():
    if not d.is_dir() or d.name.startswith('.'):
        continue
    pj = d / 'package.json'
    if not pj.exists():
        continue
    m = json.loads(pj.read_text(), strict=False)
    eid = m.get('publisher', '') + '.' + m['name']
    if eid.lower() in have:
        continue
    reg.append({
        'identifier': {'id': eid},
        'version': m.get('version', '0.0.0'),
        'location': {'$mid': 1, 'path': str(d.resolve()), 'scheme': 'file'},
        'relativeLocation': d.name,
    })
    have.add(eid)
reg_path.write_text(json.dumps(reg))
print(f'{len(reg)} 个扩展已登记')
PY

echo '== 2. 启动 Xvfb + 安装 playwright-core =='
Xvfb :$DISPLAY_NUM -screen 0 1920x1400x24 &
XVFB_PID=$!
sleep 2
cd "$W/shooter" && npm init -y >/dev/null 2>&1 && npm i playwright-core --no-audit --no-fund >/dev/null 2>&1
export PWCORE="$W/shooter/node_modules"

shoot() {  # $1=主题标签  $2=输出文件  $3=调试端口  $4=探针标识符期望色  $5=探针标识符
  local THEME="$1" OUT="$2" PORT="$3" KIDLE="$4" PROBE="${5:-Idle}"
  # 上一实例必须死透再起（端口/单例锁都会打架）
  pkill -f "$W/profile" 2>/dev/null || true
  for i in $(seq 1 20); do pgrep -f "$W/profile" >/dev/null || break; sleep 1; done
  pkill -9 -f "$W/profile" 2>/dev/null || true
  sleep 2
  cat > "$W/profile/User/settings.json" <<EOF
{
  "workbench.colorTheme": "$THEME",
  "workbench.startupEditor": "none",
  "window.newWindowDimensions": "maximized",
  "update.mode": "none",
  "extensions.autoUpdate": false,
  "extensions.autoCheckUpdates": false,
  "telemetry.telemetryLevel": "off",
  "editor.fontFamily": "'Cascadia Mono', 'Cascadia Code', monospace",
  "editor.fontSize": 16,
  "editor.lineHeight": 1.45,
  "editor.minimap.enabled": false,
  "chat.disableAIFeatures": true,
  "chat.commandCenter.enabled": false,
  "editor.semanticHighlighting.enabled": "configuredByTheme",
  "clangd.path": "/usr/bin/clangd-21"
}
EOF
  # 后台启动：新 profile 下 code 主进程会前台驻留，必须显式 &，否则整个脚本卡死在启动行
  DISPLAY=:$DISPLAY_NUM "$CODE" --user-data-dir="$W/profile" --extensions-dir="$W/ext" \
    --disable-workspace-trust --disable-gpu --new-window \
    --remote-debugging-port=$PORT "$W/ws" "$W/ws/sample.cpp" >/dev/null 2>&1 &
  sleep 10
  NODE_PATH="$W/shooter/node_modules" node "$ROOT/tools/cdp-shot.js" \
    "http://127.0.0.1:$PORT" "$OUT" 15000 "$KIDLE" "$PROBE"
  # 裁掉右侧残留的空编辑器组/副边栏（约 1440→1148）
  convert "$OUT" -crop 1148x900+0+0 +repage "$OUT" 2>/dev/null || true
  sleep 2
}

echo '== 3. 四次截图 =='
shoot "Nord"                             "$W/shot-nord-orig.png" 9222 '' Idle
shoot "Cpp-Enhanced-Nord"                "$W/shot-nord-enh.png"  9223 'rgb(235, 203, 139)' Idle
shoot "Visual Assist Dark Theme"         "$W/shot-va-orig.png"   9224 '' Idle
shoot "Cpp-Enhanced-VA-Dark"  "$W/shot-va-enh.png"    9225 'rgb(156, 220, 254)' Idle
shoot "Solarized Osaka"                  "$W/shot-sol-orig.png"  9226 'rgb(133, 153, 0)' Idle
shoot "Cpp-Enhanced-Solarized"               "$W/shot-sol-enh.png"   9227 'rgb(88, 110, 117)' example
shoot "Everforest Dark"                  "$W/shot-ef-orig.png"   9228 ''
shoot "Cpp-Enhanced-Everforest"              "$W/shot-ef-enh.png"    9229 'rgb(214, 153, 182)' Idle
shoot "Light Modern"                         "$W/shot-light-orig.png" 9230 'rgb(0, 112, 193)' Idle
shoot "Cpp-Enhanced-Light"                   "$W/shot-light-enh.png"  9231 'rgb(4, 81, 165)' MAX_COUNT

kill $XVFB_PID 2>/dev/null || true
rm -f /tmp/.X"$DISPLAY_NUM"-lock 2>/dev/null || true

echo '== 4. 并排合成 =='
convert "$W/shot-nord-orig.png" "$W/shot-nord-enh.png" -resize x800 +append "$ROOT/docs/images/compare-nord.png"
convert "$W/shot-va-orig.png"   "$W/shot-va-enh.png"   -resize x800 +append "$ROOT/docs/images/compare-va-dark.png"
convert "$W/shot-sol-orig.png"  "$W/shot-sol-enh.png"  -resize x800 +append "$ROOT/docs/images/compare-solarized.png"
convert "$W/shot-ef-orig.png"   "$W/shot-ef-enh.png"   -resize x800 +append "$ROOT/docs/images/compare-everforest.png"
convert "$W/shot-light-orig.png" "$W/shot-light-enh.png" -resize x800 +append "$ROOT/docs/images/compare-light.png"
ls -la "$ROOT/docs/images/"
echo DONE
