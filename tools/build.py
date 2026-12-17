"""主题生成器：sources/ 底座 + tools/slots.json 槽位规范 + tools/palettes/ 色板 → themes/*.json

只负责合并与校验，不决定颜色。用法：python3 tools/build.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def merge_theme(dst: dict, src: dict) -> dict:
    """VS Code include 语义：tokenColors 数组追加（后者覆盖前者），dict 类深合并，其余覆盖。"""
    out = json.loads(json.dumps(dst))  # 深拷贝
    for k, v in src.items():
        if k in ('colors', 'semanticTokenColors') and isinstance(v, dict):
            out[k] = {**out.get(k, {}), **v}
        elif k == 'tokenColors' and isinstance(v, list):
            out[k] = out.get(k, []) + v
        else:
            out[k] = v
    return out


def load_jsonc(path: Path):
    s = path.read_text()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)      # 块注释
        s = re.sub(r'(?<!:)//[^\n]*', '', s)             # 行注释（lookbehind 保护 https://）
        return json.loads(s)


def main() -> int:
    spec = load_jsonc(ROOT / 'tools/slots.json')
    styled_keys = {s['key'] for s in spec['styled']}
    errors = []

    for pf in sorted((ROOT / 'tools/palettes').glob('*.json')):
        p = load_jsonc(pf)
        have = set(p['slots'])
        if have != styled_keys:
            errors.append(f"{pf.name}: 槽位键集合不符 缺失={sorted(styled_keys - have)} 多余={sorted(have - styled_keys)}")
            continue
        if 'baseChain' in p:
            # include 链底座（如 Light Modern → Light+ → Light VS）：按顺序叠加合并，后者覆盖前者
            base = {}
            for bf in p['baseChain']:
                base = merge_theme(base, load_jsonc(ROOT / 'sources' / bf))
            base.pop('include', None)  # 链已在构建期解析，防止 VS Code 找不到被 include 的文件
        else:
            base = load_jsonc(ROOT / 'sources' / p['base'])
        for out in p['outputs']:
            d = json.loads(json.dumps(base))
            d['name'] = out['themeName']
            if 'semanticHighlighting' in p:
                d['semanticHighlighting'] = p['semanticHighlighting']
            d.setdefault('semanticTokenColors', {}).update(p['slots'])
            d.setdefault('colors', {}).update(p.get('colorsExtra', {}))
            d['tokenColors'] = d.get('tokenColors', []) + p.get('textMateExtra', []) + out.get('tokenExtra', [])
            # 校验：语义规则值 = hex 色字符串，或 {foreground?, 删除线/斜体等样式} 对象；
            # 斜体附加规则不得带 foreground（避免压平类型色）
            def bad_color(v):
                if isinstance(v, str):
                    return not re.fullmatch(r'#[0-9A-Fa-f]{6}', v)
                if isinstance(v, dict):
                    f = v.get('foreground')
                    ok_keys = all(k in ('foreground', 'bold', 'italic', 'underline', 'strikethrough') for k in v)
                    ok_hex = f is None or bool(re.fullmatch(r'#[0-9A-Fa-f]{6}', f))
                    return not (ok_keys and ok_hex)
                return True
            for k, v in d['semanticTokenColors'].items():
                if bad_color(v):
                    errors.append(f"{out['themeName']}: {k} 非法色值 {v}")
            for r in out.get('tokenExtra', []):
                if 'foreground' in r.get('settings', {}):
                    errors.append(f"{out['themeName']}: 变体附加规则 {r['name']} 带 foreground，会压平类型色")
            if errors:
                continue
            target = ROOT / out['file']
            target.write_text(json.dumps(d, indent=4, ensure_ascii=False) + '\n')
            print(f"built {out['file']}: {len(d['semanticTokenColors'])} slots, "
                  f"{len(d['tokenColors'])} tokenColors, {len(d['colors'])} colors")

    if errors:
        for e in errors:
            print('ERROR:', e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
