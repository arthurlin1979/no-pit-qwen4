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

## 使用限制
- 單次實測，非多次中位數；temp 1.0。
- 200K 以上只有 needle 一筆（487K），1M 未測。
