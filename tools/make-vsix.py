"""手搓 vsix 打包器：只依赖 Python 标准库，离线可复现。

用法：python3 tools/make-vsix.py [输出路径]
默认输出 cpp-enhanced-themes-<version>.vsix（版本取自 package.json）。
"""
import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
pkg = json.load(open(ROOT / 'package.json'))
VERSION = pkg['version']
OUT = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / f"cpp-enhanced-themes-{VERSION}.vsix")

EXT = 'extension'
MANIFEST = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="{pkg['name']}" Version="{VERSION}" Publisher="{pkg['publisher']}"/>
    <DisplayName>{escape(pkg['displayName'])}</DisplayName>
    <Description xml:space="preserve">{escape(pkg['description'])}</Description>
    <Tags>{' '.join(pkg.get('keywords', []))}</Tags>
    <Categories>{','.join(pkg.get('categories', []))}</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{pkg['engines']['vscode']}" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionDependencies" Value="" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionPack" Value="" />
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui,workspace" />
      <Property Id="Microsoft.VisualStudio.Code.LocalizedLanguages" Value="" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code"/>
  </Installation>
  <Dependencies/>
</PackageManifest>
'''

CONTENT_TYPES = '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Default Extension=".json" ContentType="application/json"/>
  <Default Extension=".vsixmanifest" ContentType="text/xml"/>
  <Default Extension=".png" ContentType="image/png"/>
  <Default Extension=".md" ContentType="text/markdown"/>
  <Default Extension=".txt" ContentType="text/plain"/>
</Types>
'''

INCLUDE_FILES = ['package.json', 'README.md', 'LICENSE', 'icon.png']
INCLUDE_DIRS = ['themes']

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('extension.vsixmanifest', MANIFEST)
    z.writestr('[Content_Types].xml', CONTENT_TYPES)
    for name in INCLUDE_FILES:
        p = ROOT / name
        if p.exists():
            z.write(p, f'{EXT}/{name}')
    for dname in INCLUDE_DIRS:
        for p in sorted((ROOT / dname).rglob('*')):
            if p.is_file():
                z.write(p, f'{EXT}/{p.relative_to(ROOT)}')

n = len(zipfile.ZipFile(OUT).namelist())
print(f'{OUT}: {n} files')
