"""no-pit-qwen4 v1.4 (oMLX): inject the v1.3 contract into Qwen4's MLX chat encoder.

v1.4 designates the v1.3 contract (output contract + tool-call discipline); the v1.2
contract (verbatim + check-before-act) is also supported via --variant v12 for
compatibility. j4n4-style MLX Qwen4 packs ship no chat_template.jinja: the template

j4n4-style MLX Qwen4 packs ship no chat_template.jinja: the template layer is the
per-model custom file encoding_qwen4.py (Qwen4ChatEncoder.encode), the same layer the
basalt v1.2 patch (serve/models/qwen4_encoding.py) and the Strata v1.3 Jinja injection
target. This script edits a COPY by default and only swaps it in with --activate.

Usage:
  python3 apply_v14_omlx.py --variant v13 --enc DIR/encoding_qwen4.py
      # writes DIR/encoding_qwen4.v13.py (or .v12.py), backs up original once
  python3 apply_v14_omlx.py --variant v13 --enc DIR/encoding_qwen4.py --activate
      # swaps the variant in; restart omlx-server afterwards (it auto-respawns)
  python3 apply_v14_omlx.py --enc DIR/encoding_qwen4.py --restore
      # restores the raw backup; restart omlx-server afterwards

Contract text is read from contract_v12.txt / contract_v13.txt / tool_v13.txt next
to this script. v13 appends the tool-call discipline only when tools are present;
v12 has no tool file and injects the verbatim contract alone.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTRACTS = {
    "v13": ("contract_v13.txt", "tool_v13.txt"),
    "v12": ("contract_v12.txt", None),
}

CONST_ANCHOR = 'THINK_O, THINK_C = "<think>", "</think>"'
CODE_ANCHOR = """        # reasoning effort instructions in system messages
        effort_instructions = self.REASONING_INSTRUCTIONS.get(reasoning_effort)
        if effort_instructions is not None:
            msgs.insert(0, {"role": "system", "content": effort_instructions})
"""
INJECT = """
        # no-pit contract injection (server-side template variant, cf. Strata v1.3 Jinja)
        if _CONTRACT_TEXT:
            _ct = _CONTRACT_TEXT + (("\\n\\n" + _TOOL_TEXT) if (tools_norm and _TOOL_TEXT) else "")
            msgs.insert(0, {"role": "system", "content": _ct})
"""


def build_variant(orig: str, contract: str, tool: str) -> str:
    assert orig.count(CONST_ANCHOR) == 1, "const anchor missing or ambiguous"
    assert orig.count(CODE_ANCHOR) == 1, "encode anchor missing or ambiguous"
    consts = '\n_CONTRACT_TEXT = """\n' + contract + '\n"""\n_TOOL_TEXT = """\n' + tool + '\n"""\n'
    out = orig.replace(CONST_ANCHOR, CONST_ANCHOR + consts, 1)
    return out.replace(CODE_ANCHOR, CODE_ANCHOR + INJECT, 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=("v12", "v13"), default="v13")
    ap.add_argument("--enc", required=True, help="path to encoding_qwen4.py")
    ap.add_argument("--activate", action="store_true")
    ap.add_argument("--restore", action="store_true")
    a = ap.parse_args()

    enc = os.path.abspath(a.enc)
    d = os.path.dirname(enc)
    bak = enc + ".bak-v14-raw"
    if not os.path.exists(bak):
        open(bak, "w").write(open(enc).read())
        print("backup:", bak)
    base = open(bak).read()

    if a.restore:
        open(enc, "w").write(base)
        print("restored raw; restart omlx-server")
        return

    cfile, tfile = CONTRACTS[a.variant]
    contract = open(os.path.join(HERE, cfile)).read().strip()
    tool = open(os.path.join(HERE, tfile)).read().strip() if tfile else ""
    variant = os.path.join(d, "encoding_qwen4.%s.py" % a.variant)
    open(variant, "w").write(build_variant(base, contract, tool))
    print("variant:", variant)
    if a.activate:
        open(enc, "w").write(open(variant).read())
        print("activated; restart omlx-server (kill omlx-server, oMLX.app respawns it)")


if __name__ == "__main__":
    main()
