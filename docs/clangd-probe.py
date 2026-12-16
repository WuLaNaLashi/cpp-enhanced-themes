#!/usr/bin/env python3
"""Probe clangd-21 semantic tokens via LSP over stdio. Pure stdlib."""
import argparse, atexit, json, os, queue, subprocess, sys, threading, time
from collections import Counter

CLANGD = "/usr/bin/clangd-21"
LOG = str(__import__("pathlib").Path(__file__).resolve().parent / "clangd-probe.log")

# standard LSP client legend, like a real editor sends
LSP_TOKEN_TYPES = ["namespace", "type", "class", "enum", "interface", "struct",
                   "typeParameter", "parameter", "variable", "enumMember", "event",
                   "function", "method", "macro", "keyword", "modifier", "comment",
                   "string", "number", "regexp", "operator", "decorator"]
LSP_TOKEN_MODS = ["declaration", "definition", "readonly", "static", "deprecated",
                  "abstract", "async", "modification", "documentation", "defaultLibrary"]

LANG_BY_EXT = {"cpp": "cpp", "cc": "cpp", "cxx": "cpp", "c": "c", "h": "cpp",
               "hh": "cpp", "hpp": "cpp", "hxx": "cpp", "ipp": "cpp"}


class Clangd:
    def __init__(self, args):
        self.proc = subprocess.Popen([CLANGD] + args, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE,
                                     stderr=open(LOG, "ab"))
        self.q = queue.Queue()
        self.next_id = 1
        atexit.register(self._hard_kill)
        threading.Thread(target=self._read_loop, daemon=True).start()

    def _hard_kill(self):
        try:
            self.proc.kill()
        except Exception:
            pass

    def _read_loop(self):
        f = self.proc.stdout
        try:
            while True:
                headers = {}
                while True:
                    line = f.readline()
                    if not line:
                        self.q.put(None)
                        return
                    s = line.strip()
                    if not s:
                        if headers:
                            break
                        continue
                    if b":" in s:
                        k, _, v = s.partition(b":")
                        headers[k.strip().lower()] = v.strip()
                n = int(headers.get(b"content-length", b"0"))
                body = b""
                while len(body) < n:
                    chunk = f.read(n - len(body))
                    if not chunk:
                        self.q.put(None)
                        return
                    body += chunk
                self.q.put(json.loads(body))
        except Exception:
            self.q.put(None)

    def _send(self, obj):
        body = json.dumps(obj).encode()
        self.proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
        self.proc.stdin.flush()

    def request(self, method, params, timeout, collect=None):
        rid = self.next_id
        self.next_id += 1
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                m = self.q.get(timeout=max(0.05, deadline - time.time()))
            except queue.Empty:
                return None
            if m is None:
                return None
            if m.get("id") == rid and ("result" in m or "error" in m):
                return m
            if collect is not None:
                collect.append(m)
        return None

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def close(self):
        try:
            self.request("shutdown", None, 15)
            self.notify("exit")
            try:
                self.proc.wait(timeout=5)
            except Exception:
                self.proc.kill()
        except Exception:
            self._hard_kill()


def uri_of(path):
    return "file://" + path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--mode", choices=["dump", "stats"], default="dump")
    p.add_argument("--timeout", type=float, default=300)
    p.add_argument("--compile-commands-dir", default=None)
    p.add_argument("--root", default=None)
    p.add_argument("--json", default=None)
    a = p.parse_args()

    path = os.path.abspath(a.file)
    text = open(path, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    lang = LANG_BY_EXT.get(ext, "cpp")
    root = a.root or os.path.dirname(path)

    args = ["--background-index=0"]
    if a.compile_commands_dir:
        args.append("--compile-commands-dir=" + a.compile_commands_dir)
    cd = Clangd(args)
    try:
        notes = []
        init = cd.request("initialize", {
            "processId": os.getpid(),
            "rootUri": uri_of(root),
            "workspaceFolders": [{"uri": uri_of(root), "name": os.path.basename(root)}],
            "capabilities": {"textDocument": {"semanticTokens": {
                "tokenTypes": LSP_TOKEN_TYPES, "tokenModifiers": LSP_TOKEN_MODS,
                "requests": {"full": True}, "formats": ["relative"],
                "multilineTokenSupport": False, "overlappingTokenSupport": False}}},
        }, 60, notes)
        if not init or "error" in init or "result" not in init:
            print("FATAL initialize:", init)
            sys.exit(2)
        prov = init["result"]["capabilities"].get("semanticTokensProvider")
        if not prov:
            print("FATAL: server capabilities have no semanticTokensProvider")
            sys.exit(2)
        types = prov["legend"]["tokenTypes"]
        mods = prov["legend"]["tokenModifiers"]

        print("=== LEGEND (server, from initialize result) ===")
        print("tokenTypes (%d):" % len(types))
        for i, t in enumerate(types):
            print("  %2d %s" % (i, t))
        print("tokenModifiers (%d):" % len(mods))
        for i, m in enumerate(mods):
            print("  bit %d: %s" % (i, m))
        print()

        cd.notify("initialized", {})
        cd.notify("textDocument/didOpen", {"textDocument": {
            "uri": uri_of(path), "languageId": lang, "text": text, "version": 1}})

        resp = cd.request("textDocument/semanticTokens/full",
                          {"textDocument": {"uri": uri_of(path)}}, a.timeout, notes)
        if resp is None:
            print("FATAL: no semanticTokens/full response within %.0fs" % a.timeout)
            sys.exit(3)
        if "error" in resp:
            print("semanticTokens/full error:", resp["error"])
            sys.exit(3)
        data = (resp.get("result") or {}).get("data")

        diags = []
        for m in notes:
            if m.get("method") == "textDocument/publishDiagnostics":
                if m["params"].get("uri") == uri_of(path):
                    diags.extend(m["params"].get("diagnostics", []))
        nerr = sum(1 for d in diags if d.get("severity") == 1)
        print("=== DIAGNOSTICS for opened file: %d total, %d errors ===" % (len(diags), nerr))
        for d in [x for x in diags if x.get("severity") == 1][:5]:
            print("  L%d: %s" % (d.get("range", {}).get("start", {}).get("line", 0) + 1,
                                 d.get("message", "")[:120]))
        print()
    finally:
        cd.close()

    if data is None:
        print("result.data is null")
        sys.exit(0)

    toks = []
    line = 0
    char = 0
    for i in range(0, len(data), 5):
        dl, dc, ln, tt, tm = data[i:i + 5]
        line += dl
        char = dc if dl else char + dc
        tname = types[tt] if 0 <= tt < len(types) else "<idx %d?>" % tt
        tmods = [mods[b] for b in range(len(mods)) if tm & (1 << b)]
        try:
            txt = lines[line][char:char + ln]
        except Exception:
            txt = "<out-of-range>"
        toks.append({"line": line + 1, "col": char + 1, "len": ln, "typeIdx": tt,
                     "type": tname, "mods": tmods, "text": txt})

    print("=== %d semantic tokens ===" % len(toks))
    if a.json:
        json.dump({"file": path, "tokenTypes": types, "tokenModifiers": mods,
                   "diagnostic_errors": nerr, "tokens": toks},
                  open(a.json, "w"), ensure_ascii=False, indent=1)
        print("(full tokens written to %s)" % a.json)

    if a.mode == "dump":
        for t in toks:
            ms = ",".join(t["mods"])
            print("L%3d:C%-3d T%-2d %-18s %s %r" % (t["line"], t["col"], t["typeIdx"],
                                                     t["type"],
                                                     ("[+" + ms + "]") if ms else "",
                                                     t["text"]))
    else:
        bytype = Counter((t["typeIdx"], t["type"]) for t in toks)
        print("--- token type counts (idx / name) ---")
        for (idx, name), cnt in bytype.most_common():
            print("%6d  T%-2d %s" % (cnt, idx, name))
        print()
        print("--- per type: modifier combos + up to 3 examples ---")
        for (idx, name), cnt in bytype.most_common(20):
            print("[T%d %s] x%d" % (idx, name, cnt))
            combos = Counter(tuple(t["mods"]) for t in toks if t["typeIdx"] == idx)
            for combo, ccnt in combos.most_common():
                print("    mods={%s} x%d" % (",".join(combo) or "-", ccnt))
            for t in [t for t in toks if t["typeIdx"] == idx][:3]:
                print("    e.g. L%d:C%d %r mods={%s}" % (t["line"], t["col"], t["text"],
                                                         ",".join(t["mods"]) or "-"))
            print()


main()
