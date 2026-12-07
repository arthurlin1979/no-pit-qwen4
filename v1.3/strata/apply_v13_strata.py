"""no-pit-qwen4 v1.3 (strata): inject the output/tool contract into Qwen4's Jinja chat template.

Strata renders Qwen4 with the model's own chat_template.jinja (serve/qwen4_dialect.py), not an
encoder, so the basalt encoder patch (v1/v1.1/v1.2) does nothing here. This script edits a COPY
of the template: it never touches the model files in place unless you pass --in-place.

Usage:
  python3 apply_v13_strata.py --template PATH/chat_template.jinja --out PATH/chat_template.jinja
  python3 apply_v13_strata.py --template PATH/chat_template.jinja --in-place
  (the contract text is read from contract_v13.txt and tool_v13.txt next to this script)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "{{- '<|im_start|>system\\n' + 'Reasoning effort is set to ' + effort + '.' -}}"
NEW = (
    "{{- '<|im_start|>system\\n' + 'Reasoning effort is set to ' + effort + '.' "
    "+ '\\n\\n' + NPQ4_CONTRACT "
    "+ (('\\n\\n' + NPQ4_TOOL_CONTRACT) if tools else '') -}}"
)


def jinja_literal(text: str) -> str:
    """One double-quoted Jinja string literal that renders to exactly `text`."""
    out = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return '"' + out + '"'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True)
    ap.add_argument("--out")
    ap.add_argument("--in-place", action="store_true")
    a = ap.parse_args()

    contract = open(os.path.join(HERE, "contract_v13.txt"), encoding="utf-8").read().strip()
    tool = open(os.path.join(HERE, "tool_v13.txt"), encoding="utf-8").read().strip()

    src = open(a.template, encoding="utf-8").read()
    if "NPQ4_CONTRACT" in src:
        print("already patched (NPQ4_CONTRACT present); nothing to do")
        return 0
    if src.count(ANCHOR) != 1:
        print(f"anchor not unique/found (count={src.count(ANCHOR)}); refusing to patch", file=sys.stderr)
        return 2

    head = (
        "{#- no-pit-qwen4 v1.3 (strata): output + tool contract, injected into the system turn -#}\n"
        "{%- set NPQ4_CONTRACT = " + jinja_literal(contract) + " -%}\n"
        "{%- set NPQ4_TOOL_CONTRACT = " + jinja_literal(tool) + " -%}\n"
    )
    src = head + src.replace(ANCHOR, NEW)

    dest = a.template if a.in_place else (a.out or a.template + ".npq4")
    open(dest, "w", encoding="utf-8").write(src)
    print(f"patched -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
