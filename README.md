# 不踩坑-qwen4

[English](./README.en.md) | 中文版

![鎮站之鳥](assets/pet.jpg)

> 🆕 v1.1：tool 紀律補上（單輪只許一個 tool call）；v1.2：verbatim＋check-before-act。v1＋v1.1＋v1.2＝現行預設（2026-12-07 起 v1.2 為正式版；其中行為改善屬前瞻，見 v1.2 RELEASE 的已驗證／前瞻區分）。
> v1（2026-12-06）：qwen4 不讀 Jinja，走 encoder——合約改由 server 側注入，裸考 66→86／89。

本專案用於改善 Qwen4-35B-A3B 在 basalt 上的輸出紀律。Qwen4 是 Qwen 開源模型的第四代（ hybrid DeltaNet＋稀疏注意力、原生 1M context、預設會 thinking），模型很聰明，但**輸出很不受控**：該吐純 JSON 的地方包圍欄、該一次叫一個工具的地方一次叫兩個。說白了，跟 v8.1 自述裡的 qwen3.8 同一個毛病——笨的不是模型，是沒對齊輸出協議。

跟 qwen3.8 最大的不同：qwen4 在 basalt 走 `qwen4 encoder` 渲染，**Jinja 模板塞了也沒人讀**。所以這一包沒有 `.jinja`，是一支 encoder 補丁（`apply.py`）：把 v8 同款合約字直接寫進每個請求的 system 首段。裸考 66／89 → 86／89，多出來的 20 分全是格式分。

適用範圍：basalt main（含 `qwen4exp` 的版本）＋ Qwen4-35B-A3B 系 pack。主力驗證平台：5060 Ti 16G（NVFP4 pack，ctx 512K）。

## 上游出處（upstream）

* 模型：[Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Qwen 團隊，Apache-2.0）
* Pack：[jesdga/Qwen4-35B-A3B-Basalt](https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt)（NVFP4，43GiB）
* 引擎：[jesdga95/basalt](https://github.com/jesdga95/basalt) main@89c9403（MIT）
* 合約文字：本系列 [`no-pit-qwen38`](https://github.com/arthurlin1979/no-pit-qwen38) v8（同文）
* 本專案為獨立衍生作品，非 fork；授權鏈見 [NOTICE](./NOTICE)。

## 版本說明

| 版本 | 內容概要 | 位置 |
|---|---|---|
| v1 | 輸出合約注入（v8 原文：繁中＋no-fence＋JSON contract），server 側每次請求固定帶 | `v1/` |
| v1.1 | v1＋tool 紀律（單輪一個 tool call；有 tools 才追加） | `v1.1/` |
| v1.2 | v1.1＋verbatim／check-before-act（**正式版**；行為改善屬前瞻，見 v1.2 RELEASE） | `v1.2/` |

## 實測成績（核對日期：2026-12-06，5060 Ti 16G，basalt main@89c9403，NVFP4 pack，ctx 524288）

### 版本一：經典版（Ability 89＋Code 11＋Speed 4）前後比對

| 考卷 | 未注入（裸考） | 有注入 | 備註 |
|---|---|---|---|
| Ability strict 89 | 66／89 | **87／89**（v1.1） | 19 題 fence 冤死→救回（v1 行）；殘留 V2-Q022（浮動）＋EXT-036 內容差一格 |
| Code 11（docker 判分） | 9／11 | 9／11（未重跑，判分側本來就容圍欄） | 掛 EXT-047 1/6、EXT-048 8/9 |
| Tools 11（含在 ability） | — | **10／11** | 只掛 EXT-036 |
| Speed 32K／64K／128K／200K | — | **4／4 全對** | prefill 5652／5121／4558／4285 t/s |
| 512K needle | — | 487,120 tokens 一次找回，142 秒 | prefill ~3400 t/s，SSD spill 照跑 |

合計：**96/100**（Ability 87＋Code 9；基準 93）。
client 送合約對照組：85／89（server 注入 86，反而多 1 分，證明位置正確）。

2026-12-06 用凍結 v0.1 重跑經典卷（同 5060-qwen4＋v1.2，pass@1）：**98/105 rows**（ability 85/89＋code 9/11＋speed 4/5）。
結果檔在考卷 repo `no-pit-llm-test-100/v0.1/results/`。裸考對照沿用 66／89（上表）；v1 vs v1.2 在經典卷上差 −2（87→85，temp 1.0 噪聲級，不算退步）。

### 版本二：新版 LLM-Test-100（95 內容＋5 速度＝100 rows）前後比對

| 狀態 | 分數 | 子集 |
|---|---|---|
| 裸考（無合約） | **61／100** | ability 51／84、code 8／11、speed 2／5 |
| v1.2 注入 | **68／100** | ability 55／84、code 8／11、speed 5／5 |
| 差異 | **+7** | ability +4、speed +3、code 0 |

考卷：LLM-Test-100-v2hard（95 內容＋5 速度），同卷同參數（temp 1.0、top_p 0.95、seed 42）。
逐題明細（含每題裸考／v1.2 過掛與失敗原因）：[`catalogue/LLM-Test-100-compare.md`](./catalogue/LLM-Test-100-compare.md)。

判讀（不灌水）：
- **speed 2／5→5／5** 是格式紀律的直接效果：沒有合約時，模型把 JSON 包了東西或加前言，needle 三欄位比對直接掛；有合約就回純 JSON。
- +7 有 **17 題翻紅、10 題翻黑**（temp 1.0 噪聲），所以 +7 不是乾淨訊號；翻紅集中在 JSON 輸出題。
- 結論：合約買到的是**格式合規**，不是推理能力。

### 5060 Ti 16G 本輪速度（LLM-Test-100 5 速）

| 速度 | v1.2 prefill | v1.2 對錯 | 裸考 prefill | 裸考對錯 |
|---|---|---|---|---|
| 32K | 4,204 t/s | 對 | 4,102 t/s | 錯（格式） |
| 64K | 4,462 t/s | 對 | 4,336 t/s | 對 |
| 128K | 4,304 t/s | 對 | 4,320 t/s | 錯（格式） |
| 160K | 4,293 t/s | 對 | 4,171 t/s | 錯（格式） |
| 192K | 4,125 t/s | 對 | 4,053 t/s | 對 |

v1.2 **5/5 全對**，裸考 2/5；有／無合約吞吐一致（~4.1–4.4K t/s），合約不吃 prefill。明細見 [`catalogue/speed.md`](./catalogue/speed.md)。

### 解碼（同卷推估，未重跑）

從兩份結果 JSON 的單輪長輸出列推估（completion ≥200 token、prompt 短可忽略；思考 token 計在 completion 內）：

| | 列數 | 平均 | 最快 | 最慢 |
|---|---|---|---|---|
| v1.2（純文字列） | 10 | 132.9 tok/s | 185.0（R3L-01） | 114.2 |
| 裸考（純文字列） | 16 | 157.1 tok/s | 201.2（HLOG-009） | 104.3 |

- 含圖列會混入圖片 prefill，只做參考（v1.2 164.7／裸考 114.5）。
- 兩組都在 100–200 tok/s 帶；列集合不同＋思考量浮動，平均差不是合約效果——合約不改變 decode。
- 方法：逐題 `completion_tokens ÷ ms`，數字直接從已存檔結果算出，未為此重跑。

### 歷史

- v1.2 的逐題效果見上表 v1.2 注入欄與逐題明細；8 個目標題在 pass@1 下仍 FAIL——此屬**前瞻部分**（待 pass@3 或未來模型驗證），不影響 v1.2 作為正式版（部署安全、格式無退化，詳見 v1.2 RELEASE）。

## 已知限制（跟成績放一起，不藏）
1. V2-Q036 計數真錯（valid_count 答 10，正解 5）：模型本身的拓撲計數弱，不在合約能力範圍。
2. EXT-036 在 v1.1 下紀律修好但內容仍差一格（`pending []` vs `["B"]`）：個案級，未證實系統性。
3. uncensored 版（OpenUncensored）尚未轉 pack 验证：本成績全部是官方 stock 包，脫獄是否掉分未測。
4. 16G 卡 3481 experts 在 SSD：prefill 實測不拖腿，但這是 5060 的配置結論，32G 卡另計。

## 先從這裡讀
- [v1 版自述](./v1/RELEASE.md)：為什麼是 encoder 補丁不是 Jinja
- [v1.1 版自述](./v1.1/RELEASE.md)：tool 紀律
- [v1.2 版自述](./v1.2/RELEASE.md)：verbatim＋check-before-act（正式版；已驗證／前瞻分開標示）
- [100 題逐題對照](./catalogue/LLM-Test-100-compare.md)：裸考 vs v1.2，每題過掛與失敗原因
- [BLOCKS.md](./BLOCKS.md)：改了什麼（只列本專案修改）
- [PITFALLS.md](./PITFALLS.md)：坑速查
- [catalogue/](./catalogue/INDEX.md)：114 題逐條紀錄
- [SOURCES.md](./SOURCES.md)：來源與證據邊界

## 最小操作方式
1. 把 `v1.1/apply_v11.py` 送上跑 basalt 的機器（需先上過 v1，或直接用 v1.1 版——v1.1 含 v1 全部內容）。
2. `python3 apply_v11.py`（相對 basalt-main 目錄，見檔頭說明）。
3. `systemctl --user restart basalt-8080.service`（純 Python，不用重編引擎）。
4. 驗：裸打 V2-Q003（轉 JSON 保前導零）應該回純 JSON 無圍欄；再跑 mini-114 對分數。

## 授權
MIT。第三方邊界見 [NOTICE](./NOTICE) 與 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。

## 範圍與維護
- 歷史記載（2026-12-06 實測），不是現行保證；basalt 升級要重貼補丁（見各版 BUILD 說明）。
- 不屬於本包：模型權重、pack 本體、引擎 binary（請走上游連結）。
- 同系列：[`no-pit-qwen38`](https://github.com/arthurlin1979/no-pit-qwen38)（qwen3.8 Jinja 模板）／[`no-pit-glm`](https://github.com/arthurlin1979/no-pit-glm)／[`no-pit-google-workspace`](https://github.com/arthurlin1979/no-pit-google-workspace)。
