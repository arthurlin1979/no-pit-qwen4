import serve.models.qwen4_encoding as e

enc = e.Qwen4ChatEncoder()
s1 = enc.render_string([{"role": "user", "content": "hi"}], reasoning_effort="low")
s2 = enc.render_string(
    [{"role": "user", "content": "hi"}],
    tools=[{"type": "function", "function": {"name": "f", "description": "d", "parameters": {"type": "object"}}}],
    reasoning_effort="low",
)
print("no-tools has tool rule:", "at most ONE function" in s1)
print("tools has tool rule:", "at most ONE function" in s2)
print("contract still in:", "Markdown code fences" in s2)
