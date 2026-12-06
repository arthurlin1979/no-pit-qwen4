# 速度（核對日期：2026-12-06；5060 Ti 16G；NVFP4 pack；ctx 524288）

算法：`completion_tokens ÷ (total_s)` 不適用（server 計時含 prefill）；以下 prefill 速率以 `prompt_tokens ÷ 總秒數` 估（decode 佔比小，實測 decode 130–260 t/s）。

| 測試 | prompt tokens | 總秒數 | prefill（估） | 對錯 |
|---|---|---|---|---|
| Speed 32K | 32,023 | 7.7 | 5652 t/s | 三點全對 |
| Speed 64K | 64,377 | 14.6 | 5121 t/s | 三點全對 |
| Speed 128K | 129,538 | 30.4 | 4558 t/s | 三點全對 |
| Speed 200K | 202,761 | 49.3 | 4285 t/s | 三點全對 |
| 512K needle | 487,120 | 142 | ~3400 t/s | 一次找回 |

結論：SSD spill（3481 experts）下長文 prefill 照跑；不算慢（Arthur 口徑），但也別拿去跟 5090 比。

## 2026-12-06 night：LLM-Test-100 5 速（同 5060 Ti 16G，同卷同參數）

runner 直接讀 server 回的 `prompt_tokens`／總毫秒，`prefill_tps = prompt_tokens ÷ 秒數`。

| 速度 | v1.2 prompt tokens | v1.2 秒數 | v1.2 prefill | v1.2 對錯 | 裸考 prefill | 裸考對錯 |
|---|---|---|---|---|---|---|
| 32K | 32,023 | 7.6 | 4,204 t/s | 對 | 4,102 t/s | **錯（格式）** |
| 64K | 64,377 | 14.4 | 4,462 t/s | 對 | 4,336 t/s | 對 |
| 128K | 129,538 | 30.1 | 4,304 t/s | 對 | 4,320 t/s | **錯（格式）** |
| 160K | 162,102 | 37.8 | 4,293 t/s | 對 | 4,171 t/s | **錯（格式）** |
| 192K | 194,630 | 47.2 | 4,125 t/s | 對 | 4,053 t/s | 對 |

- v1.2：**5/5 全對**；裸考：2/5（錯的三題是 JSON 被包或加前言，needle 比對失敗——**吞吐沒掉，是格式掛**）。
- 有／無合約的 prefill 速率基本一致（~4.1–4.4K t/s）：合約不吃 prefill。
- 160K 是新加的檔位；200K 見上表舊數據。

## 使用限制
- 單次實測，非多次中位數；temp 1.0。
- 200K 以上只有 needle 一筆（487K），1M 未測。
