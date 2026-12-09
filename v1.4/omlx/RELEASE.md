# v1.4 版自述：oMLX 落地＝v1.3 合約（2026-12-09 起定調）

## 一句話

**v1.4 ＝ v1.3 的 contract（output contract＋tool-call discipline），oMLX 落地。** v1.2 的 contract 在 oMLX 亦可跑（本目錄保留作相容），但 v1.4 指的就是 v13 那套。

## 為什麼有 v1.4

j4n4 系 MLX Qwen4 包沒有 `chat_template.jinja`：模板層是模型自帶的 `Qwen4ChatEncoder.encode()`（custom code，`trust_remote_code` 才能載入）。oMLX 0.8.6rc1 實測：server 啟動自動掃到新模型目錄；`omlx-server` 由 `oMLX.app` 自動重生；改檔後重啟 server 即換模板。

## 改法（跟 v1.2 同一招）

- 錨點斷言：`THINK_O, THINK_C` 常量行＋effort-instructions 插入塊，各 `count == 1`，否則拒絕寫入。
- 在 effort system turn 之前再插一段 contract system turn（v13 有 tool 時附 tool discipline 行，無 tool 不附；v12 只有 contract）。
- 原檔備份一次（`.bak-v14-raw`，重複跑不覆蓋）；預設只寫 `encoding_qwen4.v{12,v13}.py`，`--activate` 才換上，`--restore` 回滾。改完重啟 `omlx-server`。
- 本目錄自帶三份文本（`contract_v12.txt`／`contract_v13.txt`／`tool_v13.txt`），與 v1.2／v1.3 同字節來源。

## 已驗證（可宣稱）

- 渲染層 7/7：raw 乾淨／v13 有 contract＋discipline（僅有 tool 時）／v12 有 contract 無 v13 洩漏／live 必為三者之一（`check_v14_omlx.py`）。
- 腳本生成的 variant 與 Mac 上線實測的兩檔**位元組一致**。
- Mac 單題煙霧：`mac-qwen4-ok`（直連／10100／litellm slow 三路 stop）。

## 前瞻（未驗證，不宣稱療效）

- HOPS-004 raw 單題 FAIL（多跳狀態追蹤丟了一個 toggle）——v13/v12 能否撿回來，等 100 題全量。
- 524288 ctx 在 Qwen4＋oMLX 未做大 context 壓測；`qwen4_ple_ssd_offload` 保持關。
- 全量四跑（raw／v1.4 × 簡單 v0.1／複雜現行卷）2026-12-09 夜開跑；分數進 `RESULTS` 前先看單題：HOPS-004 raw FAIL（多跳狀態追蹤丟 toggle），v1.4 能否撿回等全量。
