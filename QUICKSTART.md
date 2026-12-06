# 快速上手（核對日期：2026-12-06）

## 你需要什麼
- 跑 basalt 的 Blackwell 卡一台（驗證於 5060 Ti 16G；32G 卡另測）。
- basalt main（含 `qwen4exp`，驗證於 main@89c9403）＋ Qwen4 pack 已在跑。
- 本包 `v1.1/apply_v11.py`（v1.1 含 v1 全部內容，一次到位）。

## 三步
1. `scp v1.1/apply_v11.py <box>:/tmp/`，在 basalt-main 目錄跑 `python3 /tmp/apply_v11.py`（anchor 失敗即停，不要手改）。
2. `systemctl --user restart basalt-8080.service`（或你的 serve 啟動方式；純 Python，不用重編）。
3. 驗：`python3 v1/check.py`（PYTHONPATH 指 basalt-main），再裸打一題 JSON（見 v1 RELEASE）。

## 驗收標準
- 裸考 mini-114 ability ≥85／89（本機 86／89）。
- 升級 basalt 後先重貼補丁再驗分數，順序不可反。

## 使用限制
- 歷史實測記載（2026-12-06），不是現行保證。
- uncensored pack 另測，本包數字全部是官方 stock 包。
