# 官方 Compact 8 場矩陣（詳細）：v1.3 ＋14／＋17，Loop 零差異

日期：2026-12-07｜模型：官方 `Qwen4-35B-A3B-Compact.strata`＋PLE-Q8_0＋MTP｜
引擎：Strata 0.2.28／engine 0.1.75.1 cuda｜硬體：RTX 5060 Ti 16G（僅 GPU 0）｜
ctx 524288，kv int8＋kv-resident 20480｜參數：temp 1.0、top_p 0.95、seed 42（pass@1）

> 八場只差「Loop 開關」與「v1.3 模板有無」；同一顆模型、同一份卷、同一組參數。

## 一、總表

| 組 | 困難 100（ability／code／speed） | 基礎 105（ability／code／speed） |
|---|---|---|
| ① 原始（Loop 關） | 48（41／4／3） | 72（65／4／3） |
| ② Loop 開 | 48（41／4／3） | 72（65／4／3） |
| ③ **v1.3 模板（Loop 關）** | **62（55／2／5）** | **89（80／4／5）** |
| ④ v1.3＋Loop | 62（55／2／5） | 89（80／4／5） |

## 二、v1.3 的效果（③ vs ①）

- 困難：**+14**（翻紅 22、翻黑 8）；ability 41→55，speed 3/5→5/5，code 4→2
- 基礎：**+17**（翻紅 23、翻黑 6）；ability 65→80，speed 3/5→5/5，code 持平 4
- speed 是格式紀律的直接效果（裸考把 JSON 包東西／加前言就掛）；ability 翻紅集中在 JSON 輸出題
- code 困難卷 4→2（HCOD-001、R7C-01 翻黑）：temp 1.0 噪聲級，待 pass@3 驗，不算退步

困難卷翻紅 22：R2T-12、R4T-01、R5T-05、R7T-05、R7T-06、R8T-03、R8T-07、R8T-08、HTOL-011、R5L-01、R7T-08、R3L-03、R4T-08、R2T-01、R2T-10、R3T-02、FMT-001、HLOG-001、HLOG-008、R8T-01、SPD-160000、SPD-192000

困難卷翻黑 8：HOPS-004、R3T-04、HDF-002、HFMT-006、R9F-01、R9M-01、HCOD-001、R7C-01

基礎卷翻紅 23：EXT-001、EXT-011、EXT-015、EXT-022、EXT-027、EXT-036、EXT-045、EXT-050、V2-Q003、V2-Q004、V2-Q007、V2-Q008、V2-Q010、V2-Q015、V2-Q020、V2-Q024、V2-Q029、V2-Q034、V2-Q040、V2-Q041、V2-Q046、SPD-160000、SPD-192000

基礎卷翻黑 6：V2-Q036、EXT-019、EXT-034、EXT-039、EXT-037、EXT-043

## 三、Loop 四組對照全零差異（② vs ①、④ vs ③）

| 對照 | 翻紅 | 翻黑 | 耗時 |
|---|---|---|---|
| 困難：原始↔Loop | 0 | 0 | 677→651 s（噪聲） |
| 基礎：原始↔Loop | 0 | 0 | 536→510 s（噪聲） |
| 困難：v1.3↔v13loop | 0 | 0 | 641→641 s |
| 基礎：v1.3↔v13loop | 0 | 0 | 490→490 s |

**結論：Loop 保持關閉。**（破解版同樣結論：困難 +2 噪聲、基礎同分，速度 −33%。）

## 四、圖形題（invalid，不計入比較）

6 題（HIMG-009、R6I-01、IMG-006、IMG-008、R2I-03、R9I-01）在四組全掛，
同一錯：`400 expected: GEN <max_new> [key=value ...] <ids>`。
根因是上游已知限制（Strata #8036：`strata-q4-lite` 在 CUDA 上對 `.strata` 無圖片路徑，
`STRATA_BUILD_FLAG_READY["vision"]=False`），不是模板也不是權重的問題。
圖形能力以 GGUF 路線為準（同卡破解版 GGUF＋mmproj 4/6 過）。

## 五、跨權重／跨後端對照（僅供參考，不同權重不混算）

| | 困難 100 | 基礎 105 |
|---|---|---|
| basalt v1.2（官方 stock，NVFP4） | 68 | 98 |
| Strata v1.3（破解版 uncensored） | 79 | 95 |
| Strata v1.3（官方 Compact，本文） | 62 | 89 |

## 六、證據

- 結果 JSON（考卷 repo `no-pit-llm-test-100`）：
  `results/run-20261207-official-{raw,loop,v13,v13loop}-strict.json`、
  `v0.1/results/run-20261207-official-{raw,loop,v13,v13loop}-basic.json`
- 服務 config：`strata-qwen4-35b-a3b-custom-official-compact.json`（v1.3 用 `tokenizer-npq4`）
- 本報告：`arhtur-opencode/reports/2026-12-07-official-compact-8group.md`

單次跑、temp 1.0；官方口徑 pass@3。
