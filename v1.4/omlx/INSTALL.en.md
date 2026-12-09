# v1.4 oMLX install (Mac, Apple Silicon)

> v1.4 = the v1.3 contract on oMLX. Model setup + v1.4 activation in one pass. Tested on oMLX 0.8.6rc1, Mac Studio M3 Ultra 512 GB.

## 1. Weights (33 GB)

```bash
hf download j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP \
  --local-dir ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP
```

Verify: 7 `model-*.safetensors` shards + `model.safetensors.index.json` (3260 tensors, 35.2 GB).

## 2. Restart the oMLX server (auto-discovers the model)

```bash
kill $(pgrep -f "^omlx-server")   # oMLX.app respawns it automatically
```

Confirm `Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP` appears in the model list, then smoke-test it (see the `curl` in INSTALL.md).

## 3. Enable trust_remote_code (required)

This pack ships custom code (the `encoding_qwen4.py` segmenter, `processing_qwen4.py`); oMLX refuses to load it by default. In `~/.omlx/model_settings.json`, set for this model:

```json
"trust_remote_code": true
```

Restart the server once more (clears the "load failure" cache).

## 4. Parameters (mirror a Qwen3.8 uncensored entry)

`max_context_window: 524288`, `max_tokens: 65535`, `enable_thinking: true` (budget 2048), turboquant KV on, 8-bit, temp 1.0 / top_p 0.95 / top_k 20, repetition 1.0, min_p 0.0, `max_tool_result_tokens` 8192, mtp_adaptive 4. Pick your own short `model_alias`.

## 5. Activate v1.4 (scripts in this dir)

```bash
cd v1.4/omlx
python3 apply_v14_omlx.py --variant v13 --enc ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP/encoding_qwen4.py
python3 check_v14_omlx.py --dir ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP
# after 7/7 passes, swap it in:
python3 apply_v14_omlx.py --variant v13 --enc ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP/encoding_qwen4.py --activate
kill $(pgrep -f "^omlx-server")
```

Roll back with `--restore` + server restart.

## 6. Memory notes

- 35 GB weights + resident N-gram table, plus KV for 524288 ctx; no pressure on 512 GB unified memory. On Macs below 64 GB, drop ctx to 262144 and consider `qwen4_ple_ssd_offload`.
- Benchmark scores land in `RESULTS*.md` when ready.
