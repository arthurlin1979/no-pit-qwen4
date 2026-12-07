"""no-pit-qwen4 v1.3 (strata) check: render the patched template and prove the contract lands
in the system turn, with the tool clause only when tools are present.

Usage: python3 check_v13_strata.py PATH/chat_template.jinja
Exit 0 = pass. Needs jinja2 (Strata's bundled Python has it).

Qwen4's template uses the HuggingFace `{%- generation -%}` extension and `raise_exception`,
which plain Jinja2 does not know; both are stubbed here so the render matches the real one
for the parts we assert on.
"""
import re
import sys

try:
    import jinja2
except ImportError:
    sys.exit("jinja2 not available; run with Strata's bundled Python")

path = sys.argv[1] if len(sys.argv) > 1 else "chat_template.jinja"
src = open(path, encoding="utf-8").read()
src = re.sub(r"\{%-?\s*generation\s*-?%\}.*?\{%-?\s*endgeneration\s*-?%\}", "", src, flags=re.S)


def raise_exception(msg):
    raise ValueError(msg)


env = jinja2.Environment(undefined=jinja2.ChainableUndefined)
env.globals["raise_exception"] = raise_exception
tpl = env.from_string(src)

msgs = [{"role": "user", "content": "hi"}]
tools = [{"type": "function", "function": {
    "name": "f", "description": "d",
    "parameters": {"type": "object", "properties": {}}}}]

kw = dict(reasoning_effort="low", add_generation_prompt=True, preserve_thinking=True)
no_tools = tpl.render(messages=msgs, tools=None, **kw)
with_tools = tpl.render(messages=msgs, tools=tools, **kw)

checks = [
    ("system header still first", no_tools.lstrip().startswith("<|im_start|>system")),
    ("contract in no-tools prompt", "Markdown code fences" in no_tools),
    ("tool clause absent without tools", "at most ONE function" not in no_tools),
    ("tool clause present with tools", "at most ONE function" in with_tools),
    ("contract still in tools prompt", "Markdown code fences" in with_tools),
    ("effort line preserved", "Reasoning effort is set to low." in no_tools),
]
ok = True
for name, val in checks:
    print(("PASS  " if val else "FAIL  ") + name)
    ok = ok and val
print("\n--- first 260 chars (no tools) ---")
print(repr(no_tools[:260]))
sys.exit(0 if ok else 1)
