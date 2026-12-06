# 本專案的變更區塊說明（僅列本專案修改部分，上游原有內容不列）

每項包含：說明、中英文術語、所屬版本、實證狀態（有效／未證實／有害）。

## v1（相對於 basalt main@89c9403 的 `qwen4_encoding.py`，新增 2 塊）

1. 輸出合約常數（STRICT_CONTRACT）：v8 原文（繁中規則＋strict output-contract＋JSON contract，一字不動）寫進 `Qwen4ChatEncoder`。狀態：有效（裸考 66→86／89，5060 實測 2026-12-06）。
2. 每次 encode 固定追加（always-on injection）：effort system turn 後面固定加合約，不分任務類型。狀態：有效（同上；client 送合約 85，server 注入 86）。

## v1.1 新增 2 塊

3. 工具紀律常數（TOOL_CONTRACT）：單輪一個 tool call、函名精確、禁空參數、夠資料就直接答。狀態：有效（EXT-036 不再 turn-limit，單題重跑 2026-12-06）。
4. 條件追加（conditional append）：只在請求帶 tools 時加 tool 段，無 tools 不加（抄 v8 做法，避免污染純問答的 system 首段）。狀態：有效（雙路渲染驗證通過）。

## 不予收錄

- pack 內相容 Jinja 改寫：qwen4 在 basalt 走 encoder，Jinja 改了沒人讀。試過確認無效，不收錄（教訓見 v1 RELEASE）。
- client 側每次手動帶合約：有效但靠不住（漏帶就回到 66 分），僅作對照組，不收錄為版本。
