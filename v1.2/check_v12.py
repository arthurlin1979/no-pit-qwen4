import serve.models.qwen4_encoding as e

enc = e.Qwen4ChatEncoder()
s1 = enc.render_string([{"role": "user", "content": "hi"}], reasoning_effort="low")
s2 = enc.render_string(
    [{"role": "user", "content": "hi"}],
    tools=[{"type": "function", "function": {"name": "f", "description": "d", "parameters": {"type": "object"}}}],
    reasoning_effort="low",
)
print("no-tools has verbatim rule:", "Verbatim-identifier rule" in s1)
print("tools has verbatim rule:", "Verbatim-identifier rule" in s2)
print("tools has check-before-act:", "Check-before-act rule" in s2)
print("contract still in:", "Markdown code fences" in s2)
print("tool rule still in:", "at most ONE function" in s2)
