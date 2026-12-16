"""验收核对：用 docs/clangd-probe.py 向 clangd 查询 acceptance.cpp 的语义 token，
断言每行行尾 `// expect: <type>[+modifier]` 注解与实际发射相符。

LSP 层自动核对；颜色正确性仍以 Inspect 面板人工验收为准。
用法：python3 tools/verify.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN = re.compile(r"L\s*(\d+):C\s*\d+\s+T\s*\d+\s+(\S+)(?:\s+\[\+([^\]]*)\])?\s+'")
EXPECT = re.compile(r'//\s*expect:\s*([A-Za-z][\w.+]*)\s*$')


def main() -> int:
    sample = ROOT / 'docs/acceptance.cpp'
    out = subprocess.run(
        [sys.executable, str(ROOT / 'docs/clangd-probe.py'), str(sample), '--mode', 'dump'],
        capture_output=True, text=True)
    if out.returncode != 0:
        print(out.stdout[-1500:], out.stderr[-1500:], sep='\n')
        sys.exit('probe 调用失败')

    lines: dict[int, list[tuple[str, set[str]]]] = {}
    for m in TOKEN.finditer(out.stdout):
        mods = set(m.group(3).split(',')) if m.group(3) else set()
        lines.setdefault(int(m.group(1)), []).append((m.group(2), mods))

    fails = []
    src = sample.read_text().splitlines()
    checked = 0
    for i, text in enumerate(src, 1):
        m = EXPECT.search(text)
        if not m:
            continue
        checked += 1
        want = m.group(1)
        name, _, mod = want.partition('+')
        need = {mod} if mod else set()
        got = lines.get(i, [])
        ok = any(n == name and need <= mods for n, mods in got)
        if not ok:
            fails.append((i, want, [n for n, _ in got]))
        print(f"L{i:3}  expect {want:32} {'ok' if ok else 'FAIL  got=' + str([n for n, _ in got])}")

    print(f"\n{checked} 项核对，{len(fails)} 失败")
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
