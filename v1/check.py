import serve.models.qwen4_encoding as e

print("contract len:", len(e.Qwen4ChatEncoder.STRICT_CONTRACT))
enc = e.Qwen4ChatEncoder()
s = enc.render_string([{"role": "user", "content": "hi"}], reasoning_effort="low")
print("renders:", len(s) > 0)
print("contract in prompt:", "Markdown code fences" in s)
