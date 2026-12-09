# v1.4 oMLX 安裝方式（Mac，Apple Silicon）

> 對應版本：v1.4 ＝ v1.3 合約落 oMLX。以下把「模型上架＋v1.4 生效」一次寫完，實測環境 oMLX 0.8.6rc1、Mac Studio M3 Ultra 512G。

## 1. 拿權重（33G）

```bash
hf download j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP \
  --local-dir ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP
```

驗檔：7 個 `model-*.safetensors` 分片＋`model.safetensors.index.json`（3260 tensors、35.2G）。

## 2. 重啟 oMLX server（自動掃到新模型）

```bash
kill $(pgrep -f "^omlx-server")   # oMLX.app 會自動重生它
```

在模型清單確認 `Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP` 出現。直打煙霧：

```bash
curl -s http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' -H "Authorization: Bearer YOUR_KEY" \
  -d '{"model":"Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP",
       "messages":[{"role":"user","content":"hi"}],"max_tokens":32}'
```

## 3. 開 trust_remote_code（必做）

這顆包帶自定義代碼（`encoding_qwen4.py` 切段器、`processing_qwen4.py`），oMLX 預設拒載。`~/.omlx/model_settings.json` 該模型項：

```json
"trust_remote_code": true
```

改完再重啟一次 server（清掉「load failure」緩存）。

## 4. 參數對照（建議抄 Qwen3.8 uncensored 那組）

`max_context_window: 524288`、`max_tokens: 65535`、`enable_thinking: true`（budget 2048）、turboquant KV 開 8bit、temp 1.0／top_p 0.95／top_k 20、repetition 1.0、min_p 0.0、`max_tool_result_tokens` 8192、mtp_adaptive 4。`model_alias` 取自己的短名。

## 5. 上 v1.4（本目錄腳本）

```bash
cd v1.4/omlx
python3 apply_v14_omlx.py --variant v13 --enc ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP/encoding_qwen4.py
python3 check_v14_omlx.py --dir ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP
# 7/7 過了再換上：
python3 apply_v14_omlx.py --variant v13 --enc ~/.omlx/models/j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP/encoding_qwen4.py --activate
kill $(pgrep -f "^omlx-server")
```

回滾：`--restore`＋重啟 server。

## 6. 記憶體參考

- 權重 35G＋N-gram 表常駐，524288 ctx 的 KV 另計；512G 統一記憶體實測無壓力。64G 以下的 Mac 建議 ctx 降到 262144，並考慮開 `qwen4_ple_ssd_offload`。
- evaluator 跑分另見 `RESULTS*.md`（出爐後補）。
