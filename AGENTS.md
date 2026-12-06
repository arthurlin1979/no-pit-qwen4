# AI 入口（核對日期：2026-12-06）

1. 先讀 `README.md` 再動手，範圍外（權重／pack／引擎本體）不要碰。
2. 改 encoder 前讀 `v1/RELEASE.md`＋`BLOCKS.md`，知道為什麼是補丁不是 Jinja。
3. 補丁只用 `v1/apply.py`／`v1.1/apply_v11.py` 打，anchor 斷言失敗就停，不要手改。
4. 重啟 basalt 才生效（`systemctl --user restart basalt-8080.service`）；驗收跑 `v1/check.py`＋裸打 V2-Q003。
5. basalt 升級先重貼補丁再驗分數，順序不可反。
6. 新坑進 `PITFALLS.md`（ID 用 NQ4-NNN 續編），紀錄進 `catalogue/records.md`。
7. 不記錄 token、私人對話、上游未公開資訊；授權見 NOTICE。

範圍與授權：見 [README.md](./README.md) 授權與範圍段。
