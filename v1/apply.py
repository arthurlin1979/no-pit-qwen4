"""no-pit-qwen4 v1 applier: inject STRICT_CONTRACT into Qwen4ChatEncoder."""
import sys

ENC = "/home/arthur/basalt-main/serve/models/qwen4_encoding.py"
CONTRACT_FILE = "/tmp/npq4-contract.txt"

contract = open(CONTRACT_FILE).read().strip()
src = open(ENC).read()

anchor1 = '    DEFAULT_TOOL_SYSTEM = ""  # default empty message\n    SUPPORTED_ROLES = ("system", "user", "assistant", "tool")'
assert src.count(anchor1) == 1, "anchor1 not unique/found"
const_block = (
    '    DEFAULT_TOOL_SYSTEM = ""  # default empty message\n'
    '    # no-pit-qwen4 v1: strict output contract injected into every request.\n'
    '    STRICT_CONTRACT = """\n' + contract + '\n    """\n'
    '    SUPPORTED_ROLES = ("system", "user", "assistant", "tool")'
)
src = src.replace(anchor1, const_block)

anchor2 = '            msgs.insert(0, {"role": "system", "content": effort_instructions})'
assert src.count(anchor2) == 1, "anchor2 not unique/found"
src = src.replace(
    anchor2,
    '            msgs.insert(\n'
    '                0,\n'
    '                {"role": "system", "content": effort_instructions + "\\n\\n" + self.STRICT_CONTRACT},\n'
    '            )',
)

open(ENC, "w").write(src)
print("patched OK")
