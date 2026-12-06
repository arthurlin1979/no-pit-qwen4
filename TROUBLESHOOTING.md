# 疑難排查（核對日期：2026-12-06）

- **補丁打完分數沒動** → 服務沒重啟。serve 讀的是磁碟上的 `.py`，重啟才生效。驗：`check.py` 印 contract len ≈1289。
  → NQ4-005
- **裸考還是 66 分上下** → 合約沒進 prompt。看 `STRICT_CONTRACT` 類常數在不在、anchor 有沒有被 basalt 升級洗掉。
  → NQ4-001、NQ4-005
- **JSON 題包圍欄回來了** → 同上；或 client 傳了 `response_format` 以外的奇怪參數覆寫。先重跑 `check.py`。
  → NQ4-003
- **tool 一次叫兩個** → v1.1 沒上（只有輸出合約沒有 tool 紀律），或請求根本沒帶 tools 欄位（條件追加不會觸發）。
  → NQ4-004
- **中文變簡體** → 合約裡的繁中規則被 client system 蓋掉或刪掉。server 注入在最前，client 後送的 system 照樣有效——兩邊都要留。
- **升級 basalt 後全掉回去** → 正常，補丁要重貼（設計如此）。先貼再驗分數。
  → NQ4-005
- **`apply*.py` 報 `AssertionError: ... anchor ...`** → basalt 版本對不上，不要手改。先 `git log --oneline -1` 對版本，或等新版補丁。
- **`check*.py` 報 `ModuleNotFoundError: No module named 'serve'`** → 忘加 `PYTHONPATH=.`（要在 basalt-main 目錄下跑）。
- **`FileNotFoundError: npq4-contract*.txt`** → contract 原文沒送到 `/tmp` 下的固定路徑；apply 腳本不認 `contract.txt` 原名。
