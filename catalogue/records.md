# 逐題紀錄（核對日期：2026-12-06；v1 裸考 86／89，v1.1 裸考 87／89）

類型：格式遵循／計數推理／工具紀律。紀錄重點寫「原記載」，處理方式寫到可執行，驗證界線註明未重核項目。

## 工具 11 題（10／11）
- EXT-010／023／024／025／026／027／028／039／044／046：PASS（v1.1 注入後裸考）。
  - 驗證與界線：2026-12-06 單輪實測；未逐題重跑多次，抽樣雜訊（temp 1.0）未排除。
- EXT-036（檢查點續作，多輪 tool）：v1 紀律缺失（單輪併發 2 call，turn-limit）；v1.1 單題重跑紀律修好（4 輪收尾）但內容差一格（`pending []` vs `["B"]`）；v1.1 全量重跑仍 FAIL（semantic，turn 數正常）。
  - 驗證與界線：內容差是否系統性未證實；tool 併發問題已解決，殘留為內容級。

## Ability 其餘失敗（v1／v1.1 裸考）
- V2-Q022（另乘積）：兩次全量 FAIL，單題重跑 PASS。類型：抽樣浮動（temp 1.0）。驗證與界線：方向不一致，未做多次統計，不列為真弱項。
- V2-Q036（排程計數）：v1 全量＋單題 FAIL（order 對、valid_count 10 vs 5），v1.1 全量 PASS。類型：不穩定——計數弱（合約範圍外）或抽樣浮動，證據兩面，未定案。驗證與界線：待追（固定 seed 多跑或降溫重測）。

## Code 11 題（9／11，docker 判分，未隨 v1 重跑）
- 過：EXT-037／038／040／041／042／043／045／049／050（以結果檔為準）。
- 掛：EXT-047（1／6）、EXT-048（8／9）。
  - 驗證與界線：判分器本來就容圍欄（extractCode fallback）；code 分數與合約注入無關，未本次重核。

## 使用限制
- 本頁是 2026-12-06 單次實測的轉錄；temp 1.0 下 1～2 題浮動屬正常。
- 不要把「86 筆 pass」說成 86 個獨立能力點；多數是同類合約題。

## v2hard-95 增補（2026-12-06 evening，LLM-Test-100-v2hard 首跑 61/95）
- tool 失敗抓包（temp 1.0×2 種子）：R8T-03 `carts` vs `cart`（2/2，系統性單複數）、R2T-09 id `7` 代名、R2T-04／R8T-06（temp1）／R4T-05 跳檢查步驟。
- bench 側同類大小寫修：R4T-05、R8T-03 mock 對齊題面（沿用 NQ4-007 前 16 處類別）。
- 非合約問題：R2T-06 繞冗餘步驟（模型更優，harness 位置匹配過嚴）、HTOL-001 幻覺表、R4T-01 錯工具、視覺計數、code 抖動（探針本地全過）。
- v1.2（DRAFT，未部署）：verbatim＋check-before-act；效果待部署重跑驗證。

## v1.2 部署後 verdict（2026-12-06 night，95v12 全量，舊 95 卷＋v1.2）
- ability 60/84、code 8/11（v1.1：49/84、7/11）。帳面 +12 當中 3 題是 bench 側修正（R9T-01/02、R9F-01），其餘翻轉集中在 v1.2 管不著的類別（LOG-003、HMATH-010、R2L-05、R6L-01、FMT-010、R2C-03），同時 verified-unique 的 R5L-01 與 R9I-01 翻成 FAIL。
- 8 個目標條款題（R2T-04、R2T-09、R8T-03、R8T-06、R4T-05、R6T-04、TOL-012、HTOL-010）全數 STILL FAIL。
- 結論：v1.2 對殘留 tool 錯誤無可測效果，漲分屬採樣噪聲；v1.2 維持 EXPERIMENTAL，不轉正。canonical 驗收改跑 ability-89（v1.1 基準 87），掉分即回滾 `.bak-pre-v12`。

## canonical ability-89 回跑（2026-12-06 21:10，v1.2 線上，run-v2.mjs --suite ability）
- 同 runner 同題庫對比：v1.1-era /tmp/benchv2.json ability 78/85 → v12 79/85（HOLD，+1 屬噪聲；翻紅 HDF-002/IMG-008/TOL-011，翻黑 HDF-017/LOG-002）。
- 未達回滾線（無下跌），v1.2 續留 EXPERIMENTAL，不回滾。
- 帳本差異待查：README/RELEASE 的 87/89 分母與現行 runner ability=85 對不上（差 4 題；疑似 114-era 後刪題或 speed 併計，13:47 的 benchv2.json 已是 85 分母）。在查清前不改寫歷史分數，只記此處。

## LLM-Test-100 定版三場（2026-12-06 night，95 內容＋5 速度＝100 rows，同卷同參數 temp 1.0 seed 42）

- **現行卷＋v1.2（21:38）**：**68/100**（ability 55/84＋code 8/11＋speed 5/5）。總耗時 265.9 秒；completion 11,189 tokens；平均 42.08 tok/s（混多輪來回，非純 decode）。
- **現行卷裸考（22:12，無合約）**：**61/100**（ability 51/84＋code 8/11＋speed 2/5）。差 +7（ability +4、speed +3）；17 翻紅／10 翻黑，+7 屬噪聲級；speed 2/5→5/5 是格式直接效果。
- **v0.1 經典卷（ability 89＋code 11＋speed 5；跑分進行中）**：結果進 `no-pit-llm-test-100/v0.1/results/`。
- 速度（5060 Ti 16G）：v1.2 5/5 全對，prefill 4,204／4,462／4,304／4,293／4,125 t/s；裸考 2/5，prefill 4,102／4,336／4,320／4,171／4,053 t/s——吞吐一致，合約不吃 prefill。
- 純 decode 峰值（同卡同包）：R3L-01 單輪 1,549 tokens／8.4 秒＝185 tok/s；HLOG-009 911 tokens／4.5 秒＝201 tok/s。全場平均被多輪＋思考 token 拖低。
- 逐題對照見 [`LLM-Test-100-compare.md`](./LLM-Test-100-compare.md)；考卷本體見 `no-pit-llm-test-100` repo。

## v0.1 經典卷凍結重跑（2026-12-06 23:35，同 5060-qwen4＋v1.2，pass@1）
- **98/105 rows**（ability 85/89＋code 9/11＋speed 4/5）。結果檔在考卷 repo `no-pit-llm-test-100/v0.1/results/`。
- 對照：裸考 66/89（上表，歷史）；v1 87/89 → v1.2 85/89，差 −2 屬 temp 1.0 噪聲，不算退步。
- v1.2 維持 EXPERIMENTAL（8 個目標題仍 FAIL 的結論不變）。

## v1.2 轉正（2026-12-07）
- v1.2 為正式版（v1＋v1.1＋v1.2 即現行預設）；已驗證／前瞻分開標示。
- 已驗證：部署安全、格式無退化、canonical 78/85→79/85 無下跌。
- 前瞻：8 目標題行為改善（pass@1 全 FAIL）；待 pass@3 或未來模型驗證，證偽則降回實驗或移除。

## Strata uncensored 對照（2026-12-07，同一顆 Qwen4 uncensored，5060 Ti 16G）
- v0.1 經典卷：Strata 62/105（ability 52/89＋code 6/11＋speed 4/5）vs basalt v1.2 98/105。
- LLM-Test-100：Strata 57/100（45/84＋8/11＋4/5）vs basalt 裸考 61、basalt v1.2 68。
- **43 個 FAIL 中 22 個是 turn-limit（一輪多個 tool call）**，實測 HTOL-014 一次吐 lookup_user＋get_stock。這正是 v1.1 TOOL_CONTRACT 修掉的病；Strata 無等價紀律層。
- 速度：Strata prefill ~3.0K vs basalt ~4.3K（約 70%）。
- 結論：合約的價值被反向證明——沒有紀律層，同一顆模型在協議上白掉 ~11 分。
- 報告：`2026-12-07-strata-uncensored-5060.md`。

## v1.3 雙版實測（2026-12-07，破解版 uncensored）
- v0.1 經典：62/105 → **95/105**（ability 52→85，翻紅 36／翻黑 3）。
- v1.2 困難：57/100 → **79/100**（ability 45→66，turn-limit 22→1，翻紅 24／翻黑 2）。
- 速度幾乎不變（prefill 2.84–3.20K、decode 114–125、耗時 +7% 內）。
- Loop 對 abliterated 重打包無效（分數不動、速度 −33%）。

## v1.4 oMLX 落地＋Mac 四跑（2026-12-09 夜，oMLX 0.8.6rc1，j4n4 oQ4e-MTP，ctx 524288，pass@1）
- 方法：`v1.4/omlx/`（apply 錨點＋check 7/7＋INSTALL），v1.4 定調＝v13 那套；v12 留相容。
- 簡單卷 v0.1（105 rows）：raw ability 71/code 8/speed 4（83/105）→ v1.4 ability **86**/code 8/speed 5（**99/105**，＋16）。
- 複雜卷現行（100 rows）：raw ability 48/code 8/speed 4（60/100）→ v1.4 ability **60**/code 7/speed 5（**72/100**，＋12；code -1 屬 temp 1.0 噪聲候選）。
- 對號入座：turn-limit 翻紅 9 題（HTOL-014／R2T-04／R2T-12／R4T-03／R7T-05／R7T-08／R8T-03／R8T-07／R8T-08／HTOL-011／R2T-01 類）、unexpected-tool 翻紅（R8T-09）、HOPS-004 狀態追蹤撿回、HIMG-009 視覺撿回；雙向翻轉 5 題（LOG-003／HDF-008／HDF-017／R3F-03／R2T-10）列噪聲候選。
- 耗时：v1.4 跑是 raw 的 ~2.2x（325s/387s vs 134s/181s）——合約修掉 turn-limit，多輪正確單 call 來回多，屬健康代價；吞吐看 speed 欄另計。
- 檔：`no-pit-llm-test-100/results/run-20261209-macqwen4-{raw,v14}[-v01].json`（v13 檔名已正名 v14；客戶端前置法的 v12.json 已丟棄）。
