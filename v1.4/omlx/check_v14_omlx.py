"""no-pit-qwen4 v1.4 check: render-string assertions for the oMLX encoder variants.

Usage:
  python3 check_v14_omlx.py --dir DIR   # DIR holds encoding_qwen4.py (+ .bak-v14-raw, .v12.py, .v13.py)
"""
import argparse
import importlib.util
import os
from importlib.machinery import SourceFileLoader


class FakeTok:
    def tokenize_segment(self, text, allow_special=False):
        return [1]


def load(path, name):
    loader = SourceFileLoader(name, path)
    spec = importlib.util.spec_from_loader(name, loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


def render(enc_path, tools):
    m = load(enc_path, "enc_check")
    e = m.Qwen4ChatEncoder(FakeTok())
    kw = dict(reasoning_effort="low", enable_thinking=True)
    if tools:
        kw["tools"] = [{"type": "function", "function": {"name": "f", "parameters": {}}}]
    return e.render_string([{"role": "user", "content": "hi"}], **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    a = ap.parse_args()
    d = a.dir
    raw = render(os.path.join(d, "encoding_qwen4.py.bak-v14-raw"), True)
    v13t = render(os.path.join(d, "encoding_qwen4.v13.py"), True)
    v13n = render(os.path.join(d, "encoding_qwen4.v13.py"), False)
    v12t = render(os.path.join(d, "encoding_qwen4.v12.py"), True)
    live = render(os.path.join(d, "encoding_qwen4.py"), True)
    checks = [
        ("raw clean", "Strict output-contract rule" not in raw and "Verbatim-identifier rule" not in raw),
        ("v13 has contract", "Strict output-contract rule" in v13t),
        ("v13 tool discipline w/ tools", "at most ONE function per turn" in v13t),
        ("v13 no discipline w/o tools", "at most ONE function per turn" not in v13n),
        ("v12 has contract", "Verbatim-identifier rule" in v12t),
        ("v12 no v13 leak", "Strict output-contract rule" not in v12t),
        ("live == a known variant", live in (raw, v13t, v12t)),
    ]
    ok = True
    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    if not ok:
        raise SystemExit(1)
    print("v1.4 oMLX render checks OK")


if __name__ == "__main__":
    main()
