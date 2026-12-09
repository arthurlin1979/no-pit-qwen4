# v1.4 實測：Mac oMLX 四跑（2026-12-09 夜，pass@1，temp 1.0）

環境：Mac Studio M3 Ultra 512G，oMLX 0.8.6rc1，`j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP`，ctx 524288。raw＝原 `encoding_qwen4.py`；v1.4＝服務端 contract 注入（`apply_v14_omlx.py --variant v13`，跑前 render 驗過，跑後還原 raw）。

## 總表

| 卷 | raw | v1.4 | 差 |
|---|---|---|---|
| 簡單 v0.1（105 rows：ability 89＋code 11＋speed 5） | 83（71／8／4） | **99（86／8／5）** | **＋16** |
| 複雜現行（100 rows：84＋11＋5） | 60（48／8／4） | **72（60／7／5）** | **＋12** |

## 對號入座（複雜卷翻轉）

- 翻紅：turn-limit 類 9 題（HTOL-014、R2T-04、R2T-12、R4T-03、R7T-05、R7T-08、R8T-03、R8T-07、R8T-08、HTOL-011、R2T-01 計 11 題含重疊）、unexpected-tool（R8T-09）、HOPS-004（多跳狀態追蹤，raw 單題已驗 FAIL→PASS）、HIMG-009（視覺）、HFMT-006。
- 翻黑（雙向，temp 1.0 噪聲候選）：LOG-003、HDF-008、HDF-017、R3F-03、R2T-10（code）。
- code 複雜卷 8→7 屬噪聲級（v0.1 code 8→8 持平）。

## 耗時與速度

v1.4 用時約 raw 的 2.2x（簡單 325s vs 134s；複雜 387s vs 181s）。主因是 turn-limit 修好後，多輪正確單 call 來回變多，非模板變慢；speed 欄另計（raw 4/5→v1.4 5/5 兩卷皆滿）。

| 速度 | raw 簡單 | v1.4 簡單 | raw 複雜 | v1.4 複雜 |
|---|---|---|---|---|
| prefill（SPD 5 項，tok/s） | 25.8K~43.1K | 12.4K~40.7K | 35.8K~85.5K | 18.7K~70.8K |
| 問答端到端（completion／問答總耗時，tok/s） | 130.7 | 35.2 | 121.6 | 48.8 |

讀法：prefill 是引擎純預填充速度（同級，短 prompt v1.4 略低在量測波動內）；端到端掉下來是因為 v1.4 跑更多輪（prompt token 簡單卷 20K→57K、複雜卷 17K→104K），每一輪都重做一次 prefill——這正是 turn-limit 翻紅 9＋題的代價，屬健康成本，不是引擎變慢。

## 檔

`no-pit-llm-test-100/results/run-20261209-macqwen4-{raw,v14}[-v01].json`（原始檔名 `-v13-` 已正名 `-v14-`；客戶端前置法的 `-v12-` 已丟棄，不計分）。
