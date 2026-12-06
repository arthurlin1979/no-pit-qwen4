"""no-pit-qwen4 v1.1 applier: add TOOL_CONTRACT (serial tool rule) when tools present."""
ENC = "/home/arthur/basalt-main/serve/models/qwen4_encoding.py"

TOOL_CONTRACT = """Tool-call discipline: call at most ONE function per turn. Emit exactly one tool call, then stop and wait for the tool result before doing anything else. NEVER emit two or more tool calls in a single response. The function name MUST match a declared tool name EXACTLY, character for character: use the bare name as listed. Every required function parameter MUST have a non-empty value; NEVER emit empty-string arguments. If you have all necessary data, provide your final answer directly to the user without any tool call."""

src = open(ENC).read()

anchor1 = "    STRICT_CONTRACT = "
assert src.count(anchor1) == 1, "v1 anchor missing"
const_block = "    TOOL_CONTRACT = " + '"""\n' + TOOL_CONTRACT + '\n    """\n' + anchor1
src = src.replace(anchor1, const_block, 1)

anchor2 = '                {"role": "system", "content": effort_instructions + "\\n\\n" + self.STRICT_CONTRACT},'
assert src.count(anchor2) == 1, "v1 insert anchor missing"
src = src.replace(
    anchor2,
    '                {\n'
    '                    "role": "system",\n'
    '                    "content": effort_instructions + "\\n\\n" + self.STRICT_CONTRACT\n'
    '                    + ("\\n\\n" + self.TOOL_CONTRACT if tools else ""),\n'
    '                },',
    1,
)

open(ENC, "w").write(src)
print("v1.1 patched OK")
