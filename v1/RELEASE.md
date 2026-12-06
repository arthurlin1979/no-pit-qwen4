# v1 版自述：合約進 encoder

qwen4 在 basalt 不讀 Jinja，這一版要先謝把它挖出來的人——是 `/props` 回的那行 `qwen4 encoder` 讓我們少走了彎路。本來想照 v8.1 把模板打進 pack，原始碼一翻才發現 server 根本不看那份 Jinja（`serve/models/qwen4.py`：`Qwen4Template.render` 直接調 encoder）。

所以 v1 沒有 `.jinja`，是一個 40 行的 Python 補丁：把 v8 合約原文（一字不動）寫進 `Qwen4ChatEncoder` 的類常數 `STRICT_CONTRACT`，每次 `encode()` 在 effort system turn 後面固定追加。重啟就生效，不用重編引擎（純 serve 層）。

實測（2026-12-06，5060，dual runner 裸考）：66／89 → **86／89**。client 手動送合約是 85，server 注入多 1 分——位置對了，分數就對了。殘留三題：V2-Q022 是雜訊（重跑過）、V2-Q036 計數真錯（合約管不著）、EXT-036 留給 v1.1（tool 紀律）。

## 檔案
- `contract.txt`：v8 原文。
- `apply.py`：冪等注入腳本（anchor 斷言＋失敗即停）。
- `check.py`：渲染驗證（合約字串是否進 prompt）。

## 核對日期
2026-12-06。

## 使用限制
- 綁 basalt main（含 qwen4exp；驗證於 main@89c9403）。升級即重貼，offset 錯位就手動合。
- 歷史實測記載，不是現行保證；換 pack／換卡請重跑 mini-114 對分數。
