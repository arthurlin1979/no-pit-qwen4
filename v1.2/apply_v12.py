"""no-pit-qwen4 v1.2 applier (DRAFT, NOT applied): add VERBATIM_CONTRACT next to TOOL_CONTRACT."""
ENC = "/home/arthur/basalt-main/serve/models/qwen4_encoding.py"
CONTRACT_FILE = "/tmp/npq4-contract-v12.txt"

verbatim = open(CONTRACT_FILE).read().strip()
src = open(ENC).read()

anchor1 = '    TOOL_CONTRACT = """\n'
assert src.count(anchor1) == 1, "v1.1 anchor missing"
const_block = (
    '    VERBATIM_CONTRACT = """\n' + verbatim + '\n    """\n' + anchor1
)
src = src.replace(anchor1, const_block, 1)

anchor2 = '                    + ("\\n\\n" + self.TOOL_CONTRACT if tools else ""),'
assert src.count(anchor2) == 1, "v1.1 insert anchor missing"
src = src.replace(
    anchor2,
    '                    + ("\\n\\n" + self.TOOL_CONTRACT + "\\n\\n" + self.VERBATIM_CONTRACT if tools else ""),',
    1,
)

open(ENC, "w").write(src)
print("v1.2 patched OK")
