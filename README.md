# 不踩坑-qwen4

[English](./README.en.md) | 中文版

![鎮站之鳥](assets/pet.jpg)

> 🆕 v1.4：v1.3 合約第三種落地——oMLX（`encoding_qwen4.py`，MLX 版 Qwen4 定調版）。現行預設：v1＋v1.1＋v1.2（basalt 正式版，2026-12-07 起）；v1.3（strata）、v1.4（oMLX）按後端選用。

本專案用於改善 Qwen4-35B-A3B 的輸出紀律：該吐純 JSON 的地方包圍欄、該一次叫一個工具的地方一次叫兩個——笨的不是模型，是沒對齊輸出協議。解法是把同一份合約字寫進每個請求的 system 首段（server 側注入，客戶端不用改）。

三個後端、三種注入點（見下文〈安裝方式〉與〈實測成績〉）：basalt 走 encoder 補丁（v1→v1.1→v1.2）、Strata 走 Jinja 模板（v1.3）、oMLX 走 `encoding_qwen4.py`（v1.4）。

適用範圍：basalt main（含 `qwen4exp` 的版本）＋ Qwen4-35B-A3B 系 pack ＋ Mac oMLX（v1.4，j4n4 系 MLX 包）。主力驗證平台：5060 Ti 16G（NVFP4 pack，ctx 512K）；oMLX 驗證平台：Mac Studio M3 Ultra 512G（oQ4e-MTP，ctx 524288）。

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
| v1.3 | 同一份合約支援兩個後端：basalt（沿用 v1～v1.2）＋**strata（Jinja 模板注入）** | `v1.3/` |
| v1.4 | v1.3 合約的 oMLX 落地（`encoding_qwen4.py`；定調 v1.4＝v13 那套，v12 留相容） | `v1.4/` |

## 驗證環境（可重現性：引擎版本 pin 在此，升級先對版本）

| 後端 | 引擎 | 權重 | ctx | 驗證機 |
|---|---|---|---|---|
| basalt | main@89c9403 | jesdga/Qwen4-35B-A3B-Basalt（NVFP4，43GiB） | 524288 | 5060 Ti 16G |
| Strata | 0.2.28（engine 0.1.75.1） | 官方 `Compact.strata`＋PLE-Q8；破解版 Jimesarrice uncensored | 524288 | 5060 Ti 16G |
| oMLX | 0.8.6rc1 | j4n4 oQ4e-MTP（33G，uncensored） | 524288 | Mac Studio M3 Ultra 512G |

## 實測成績（核對日期見各節；跨權重不混算，見〈已知限制〉）

| 節 | 平台／卷 | 裸考 | 有合約 | 差 |
|---|---|---|---|---|
| 版本一 | basalt／經典 89 | 66 | **87**（v1.1） | ＋21（格式分） |
| 版本二 | basalt／困難 100 | 61 | **68**（v1.2） | ＋7 |
| 版本三 | Strata 官方包／困難＋基礎 | 48／72 | **62／89**（v1.3） | ＋14／＋17 |
| 版本四 | oMLX／簡單 105＋複雜 100 | 83／60 | **99／72**（v1.4） | ＋16／＋12 |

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

### 版本三：官方包 Compact 8 場矩陣（2026-12-07，Strata，ctx 524288）

同一個官方 `Compact.strata`＋PLE-Q8，只差 Loop 開關與 v1.3 模板。圖形 6 題四組全掛（引擎缺口，標 invalid，不計入比較）。詳細翻紅翻黑名單見 [v1.3 官方版詳細](./v1.3/RESULTS-official.md)。

| 組 | 困難 100 | 基礎 105 |
|---|---|---|
| 原始 | 48（41／4／3） | 72（65／4／3） |
| Loop 開 | 48（零差異） | 72（零差異） |
| v1.3 | **62（+14）** | **89（+17）** |
| v1.3＋Loop | 62（零差異） | 89（零差異） |

跨權重對照（不同權重不混算）：basalt v1.2 官方包困難 68／基礎 98；Strata v1.3 破解版困難 79／基礎 95。

一句話：**模板有效**（官方 +14／+17、破解版 +22／+33）；**Loop 無效**（12 組對照零實益，關）；**官方圖形不可用**（引擎缺口，要圖形走 GGUF 路線）。

### 版本四：Mac oMLX v1.4 四跑（2026-12-09 夜，pass@1，Mac Studio M3 Ultra 512G，oMLX 0.8.6rc1，j4n4 oQ4e-MTP，ctx 524288）

raw＝原 `encoding_qwen4.py`；v1.4＝v1.3 合約服務端注入（跑前 render 驗過，跑後還原）。詳細見 [v1.4 實測](./v1.4/omlx/RESULTS.md)（分速表見 [SPEED](./v1.4/omlx/SPEED.md)）。

| 卷 | raw | v1.4 | 差 |
|---|---|---|---|
| 簡單 v0.1（105 rows：89＋11＋5） | 83（71／8／4） | **99（86／8／5）** | ＋16 |
| 複雜現行（100 rows：84＋11＋5） | 60（48／8／4） | **72（60／7／5）** | ＋12 |

- 對號入座：turn-limit 翻紅 9＋題、R8T-09 亂叫工具、HOPS-004（raw 單題 FAIL→PASS）、HIMG-009；雙向翻黑 5 題列 temp 1.0 噪聲候選；code -1 噪聲級。
- 用時 v1.4 ≈ raw 2.2x（多輪正確單 call 代價）；prefill 同級（SPD 見 SPEED 表，raw 192K 兩卷翻車 4/5→v1.4 5/5 全過）；decode 欄待 A/B 交叉拆熱牆混淆，只列數字不斷言。
- 跨權重不混算：這是 uncensored Mac 版成績，不跟 basalt 官方 stock 包並表。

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
| Mac raw（oMLX，同 2048 頂帽列） | 5 | ~150 tok/s | 158.3（R2L-05） | 136.1 |
| Mac v1.4（同左） | 5 | ~65 tok/s | 79.3（R2C-04） | 53.1 |

- 含圖列會混入圖片 prefill，只做參考（v1.2 164.7／裸考 114.5）。
- 兩組都在 100–200 tok/s 帶；列集合不同＋思考量浮動，平均差不是合約效果——合約不改變 decode。
- Mac 兩行是同 2048 頂帽長列的 completion／wall；v1.4 慢含未拆分的熱牆混淆（raw 先跑、v1.4 後跑，連轉 1~2 小時），只列數字不斷言，詳見 [v1.4 SPEED](./v1.4/omlx/SPEED.md)。
- 方法：逐題 `completion_tokens ÷ ms`，數字直接從已存檔結果算出，未為此重跑。

### 歷史

- v1.2 的逐題效果見上表 v1.2 注入欄與逐題明細；8 個目標題在 pass@1 下仍 FAIL——此屬**前瞻部分**（待 pass@3 或未來模型驗證），不影響 v1.2 作為正式版（部署安全、格式無退化，詳見 v1.2 RELEASE）。
- v1.3（2026-12-07）：同一份合約上 Strata，官方包＋破解版雙驗證，Loop 證偽（12 組零差異，關）。
- v1.4（2026-12-09）：合約上 oMLX，Mac 四跑 83→99／60→72；HOPS-004 單題驗證由 FAIL 翻 PASS。

## 已知限制（跟成績放一起，不藏）
1. V2-Q036 計數真錯（valid_count 答 10，正解 5）：模型本身的拓撲計數弱，不在合約能力範圍。
2. EXT-036 在 v1.1 下紀律修好但內容仍差一格（`pending []` vs `["B"]`）：個案級，未證實系統性。
3. 權重標示（不混算）：本節 basalt 成績一律是**官方 stock 包**；**破解版**（Jimesarrice uncensored，Strata 上）成績見 [v1.3 實測](./v1.3/RESULTS.md)（基礎 62→95、嚴格 57→79）。同一份合約、不同權重，分開標。
4. 16G 卡 3481 experts 在 SSD：prefill 實測不拖腿，但這是 5060 的配置結論，32G 卡另計。

## 先從這裡讀（6 條，其它入口見各節）

- 想裝：下文〈安裝方式〉（先選後端 1A／1B／1C）
- 想看分數：上表〈實測成績一覽〉→ 各版本節；分速表見 [v1.4 SPEED](./v1.4/omlx/SPEED.md)、[`catalogue/speed.md`](./catalogue/speed.md)
- 想懂原理：[v1 版自述](./v1/RELEASE.md)（為什麼是 encoder 補丁不是 Jinja)
- 踩坑速查：[PITFALLS.md](./PITFALLS.md)（NQ4-001～NQ4-008；出問題先看 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) 症狀表）
- 逐題紀錄：[catalogue/](./catalogue/INDEX.md)（114 題）、[SOURCES.md](./SOURCES.md)（來源與證據邊界）
- 版本自述：[v1](./v1/RELEASE.md)／[v1.1](./v1.1/RELEASE.md)／[v1.2](./v1.2/RELEASE.md)／[v1.3](./v1.3/RELEASE.md)／[v1.4](./v1.4/omlx/RELEASE.md)（含 [oMLX 安裝](./v1.4/omlx/INSTALL.md)）

## 安裝方式（人跟 AI 照貼就會動）

**先選後端**：basalt 走 encoder 補丁；Strata 走 Jinja 模板；oMLX 走 `encoding_qwen4.py` 注入。三者互不相通，選你實際在跑的那個。

- **basalt**：看 1A。
- **Strata**：看 1B。
- **oMLX**：看 1C。
- 多個都跑？各做一次，互不影響。

---

### 1A. basalt（encoder 補丁）

前提：basalt main（含 `serve/models/qwen4_encoding.py` 的版本；驗證於 main@89c9403）、Python 3、跑模型的機器能 ssh 上去。下面 `BOX` 指那台機器，`SVC` 是它的 basalt service 名（5060 是 `basalt-8080.service`）。

**第 0 步：備份（一定做）**

```bash
ssh BOX "cp ~/basalt-main/serve/models/qwen4_encoding.py ~/basalt-main/serve/models/qwen4_encoding.py.bak-$(date +%Y%m%d)"
```

**第 1 步：傳檔（順序不能亂：v1 → v1.1 → v1.2）**

| 本機檔案 | 送到 BOX 的位置 | 用途 |
|---|---|---|
| `v1/apply.py` | `/tmp/apply.py` | 灌 STRICT_CONTRACT（輸出合約） |
| `v1/contract.txt` | `/tmp/npq4-contract.txt` | 合約原文（apply.py 會讀它，少了會報錯） |
| `v1.1/apply_v11.py` | `/tmp/apply_v11.py` | 加 TOOL_CONTRACT（tool 紀律；**一定要先上過 v1**） |
| `v1.2/apply_v12.py` | `/tmp/apply_v12.py` | 加 VERBATIM_CONTRACT（逐字＋先查；**一定要先上過 v1.1**） |
| `v1.2/contract_v12.txt` | `/tmp/npq4-contract-v12.txt` | v1.2 條款原文 |
| `v1/check.py`、`v1.1/check_v11.py`、`v1.2/check_v12.py` | `/tmp/` | 驗證用 |

```bash
scp v1/apply.py v1/check.py BOX:/tmp/
scp v1/contract.txt BOX:/tmp/npq4-contract.txt
scp v1.1/apply_v11.py v1.1/check_v11.py BOX:/tmp/
scp v1.2/apply_v12.py v1.2/contract_v12.txt v1.2/check_v12.py BOX:/tmp/
scp v1.2/contract_v12.txt BOX:/tmp/npq4-contract-v12.txt
ssh BOX "ls -la /tmp/npq4-contract*.txt /tmp/apply*.py /tmp/check*.py"
```

注意：apply 腳本認的是 `/tmp/npq4-contract.txt` 和 `/tmp/npq4-contract-v12.txt` 兩個固定路徑，不是 `contract.txt` 原名——上面 `scp` 目的端直接寫新名，少了會 `FileNotFoundError`。

**第 2 步：依序打補丁（看到 `patched OK` 才算成）**

```bash
ssh BOX "cd ~/basalt-main && python3 /tmp/apply.py"        # 預期：patched OK
ssh BOX "cd ~/basalt-main && python3 /tmp/apply_v11.py"    # 預期：v1.1 patched OK
ssh BOX "cd ~/basalt-main && python3 /tmp/apply_v12.py"    # 預期：v1.2 patched OK（只要 v1.1 就停在上一行）
```

如果出現 `AssertionError: ... anchor ...`：**立刻停，不要手改**——表示 basalt 版本對不上，先對版本（見 TROUBLESHOOTING）。

**第 3 步：驗證（不重啟也先驗，少跑一趟）**

```bash
ssh BOX "cd ~/basalt-main && PYTHONPATH=. python3 /tmp/check_v12.py"
```

`PYTHONPATH=.` 不能省（直接跑會 `ModuleNotFoundError: No module named 'serve'`）。
全部應該是 True，只有第一行 `no-tools has verbatim rule` 是 False（條件追加是對的）。

**第 4 步：重啟＋煙霧測試**

```bash
ssh BOX "systemctl --user restart SVC && sleep 25 && systemctl --user is-active SVC"  # 預期：active
curl -s http://BOX:8080/v1/chat/completions \
  -H 'Content-Type: application/json' -H "Authorization: Bearer $KEY" \
  -d '{"model":"5060-qwen4","messages":[{"role":"user","content":"Reply with only JSON {\"a\": 1}."}],"max_tokens":64,"temperature":0}' \
  | python3 -c "import json,sys; print(repr(json.load(sys.stdin)['choices'][0]['message']['content']))"
# 預期：'{"a": 1}'（純 JSON，無圍欄；有圍欄＝補丁沒生效）
```

**失敗回滾（一行）：**

```bash
ssh BOX "cp ~/basalt-main/serve/models/qwen4_encoding.py.bak-YYYYMMDD ~/basalt-main/serve/models/qwen4_encoding.py && systemctl --user restart SVC"
```

**給 AI 的摘要（機器讀這段就夠）：**
- 目標檔：`<basalt-main>/serve/models/qwen4_encoding.py`（Qwen4ChatEncoder；Jinja 無效，不要動模板）。
- 順序：v1 → v1.1 → v1.2；每步 anchor `assert count==1`，失敗即停。
- 外部輸入檔（BOX 上固定路徑）：`/tmp/npq4-contract.txt`（v1 原文）、`/tmp/npq4-contract-v12.txt`（v1.2 條文）。
- 驗收字串：`check_v12.py` 全 True（除 `no-tools has verbatim rule == False`）；煙霧測試回 `'{"a": 1}'`。
- 重啟才生效；basalt 升級後重貼（anchor 錯位就停）。

---

### 1B. Strata（Jinja 模板補丁）

前提：Strata 0.2.26 以上、跑 Qwen4 的機器能 ssh、該機器上有 `python3`＋`jinja2`（Strata 自帶的 Python 就有）。

**為什麼是改模板**：Strata 用模型自己的 `chat_template.jinja` 渲染（`serve/qwen4_dialect.py`），不吃 encoder，所以 basalt 的補丁在 Strata 上無效。

**第 0 步：找模板路徑**

模板在模型的 tokenizer 目錄，例如：

```bash
# 官方包（.strata）：看 run config 的 "tokenizer" 值
# 自訂 pack：<MODEL>/strata/tokenizer/chat_template.jinja
ssh BOX "ls -l <TOKENIZER_DIR>/chat_template.jinja"
```

**第 1 步：複製一份，不要動原檔**

```bash
ssh BOX "cp -r <TOKENIZER_DIR> <TOKENIZER_DIR>-npq4"
```

**第 2 步：傳補丁檔**

| 本機檔案 | 送到 BOX 的位置 | 用途 |
|---|---|---|
| `v1.3/strata/apply_v13_strata.py` | `/tmp/` | 打模板補丁 |
| `v1.3/strata/check_v13_strata.py` | `/tmp/` | 渲染驗證（6 項） |
| `v1.3/strata/contract_v13.txt` | `/tmp/` | 輸出合約原文 |
| `v1.3/strata/tool_v13.txt` | `/tmp/` | tool 紀律原文 |

```bash
scp v1.3/strata/apply_v13_strata.py v1.3/strata/check_v13_strata.py \
    v1.3/strata/contract_v13.txt v1.3/strata/tool_v13.txt BOX:/tmp/
```

**第 3 步：打補丁**

```bash
ssh BOX "python3 /tmp/apply_v13_strata.py --template <TOKENIZER_DIR>-npq4/chat_template.jinja --in-place"
# 預期：patched -> .../chat_template.jinja
```

- 預設不加 `--in-place` 會輸出 `*.npq4.jinja`，不覆蓋原檔（想先看結果就用這個）。
- 腳本會檢查 anchor 是否唯一，不唯一就拒絕（exit 2），不會硬改。

**第 4 步：驗證（6 項全 PASS 才算成）**

```bash
ssh BOX "python3 /tmp/check_v13_strata.py <TOKENIZER_DIR>-npq4/chat_template.jinja"
```

預期：
```
PASS  system header still first
PASS  contract in no-tools prompt
PASS  tool clause absent without tools
PASS  tool clause present with tools
PASS  contract still in tools prompt
PASS  effort line preserved
```

（若用 Strata 自帶 Python：`/path/to/control/python/bin/python3`，因為系統 Python 可能沒 jinja2。）

**第 5 步：把 run config 指向新 tokenizer，重啟**

```bash
# run config 內的 "tokenizer" 改成 <TOKENIZER_DIR>-npq4
ssh BOX "python3 - <<'PY'
import json
p='<RUN_CONFIG>.json'
c=json.load(open(p)); c['tokenizer']='<TOKENIZER_DIR>-npq4'
json.dump(c,open(p,'w'),indent=2); print(c['tokenizer'])
PY"
# 重啟 Strata 服務（依你的啟動方式：systemd / nohup 腳本 / launcher）
```

**第 6 步：煙霧測試**

```bash
curl -s http://BOX:8090/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"<MODEL_ID>","messages":[{"role":"user","content":"Reply with only JSON {\"a\": 1}."}],"max_tokens":64,"temperature":0}' \
  | python3 -c "import json,sys; print(repr(json.load(sys.stdin)['choices'][0]['message']['content']))"
# 預期：'{"a": 1}'
```

**失敗回滾：**

```bash
# run config 的 tokenizer 改回原目錄，重啟即可（原模板從未修改）
```

**給 AI 的摘要（機器讀這段就夠）：**
- 目標檔：`<TOKENIZER_DIR>/chat_template.jinja`（複製成 `-npq4` 再改，原檔不動）。
- 注入點：`{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.' -}}` 這一行的尾端，接上 `NPQ4_CONTRACT`，並在 `tools` 存在時再接 `NPQ4_TOOL_CONTRACT`。
- 順序：複製 → apply → check（6 項）→ 改 run config 的 `tokenizer` → 重啟 → 煙霧。
- 驗收：`check_v13_strata.py` 6 項全 PASS；煙霧回 `'{"a": 1}'`。
- 不要改 Python、不要重編引擎；模板被 pack 更新覆蓋就重打。

---

### 1C. oMLX（`encoding_qwen4.py` 注入，v1.4）

前提：oMLX（驗證於 0.8.6rc1）＋j4n4 系 MLX Qwen4 包（無 `chat_template.jinja`、靠自定義 `encoding_qwen4.py` 渲染的那種）。

- 順序：備份原檔 → `apply_v14_omlx.py --variant v13` 寫 variant → `check_v14_omlx.py`（7 項）→ `--activate` → 重啟 `omlx-server`（oMLX.app 自動重生）→ 煙霧。
- 驗收：check 7/7 PASS；煙霧回短句純文字。
- 注意：模型目錄的 `.py` 是 custom code，先開 `trust_remote_code` 否則拒載；失敗緩存要重啟才清。完整步驟見 [`v1.4/omlx/INSTALL.md`](./v1.4/omlx/INSTALL.md)。

---

### 後端怎麼選

| 你的引擎 | 用哪個 | 生效方式 |
|---|---|---|
| basalt（`qwen4_encoding.py`） | 1A（v1 → v1.1 → v1.2） | 重啟 basalt |
| Strata（`chat_template.jinja`） | 1B（v1.3） | 重啟 Strata |
| oMLX（`encoding_qwen4.py`） | 1C（v1.4，定調＝v13 那套） | 重啟 omlx-server |
| 多個都跑 | 各做一次 | 各自重啟 |

同一份合約文字，三個注入點。效果實測見 [v1.3 實測](./v1.3/RESULTS.md)：破解版在 Strata 上 62→95（基礎）、57→79（困難）；[v1.4 實測](./v1.4/omlx/RESULTS.md)：破解版在 oMLX 上 83→99（簡單）、60→72（複雜）。

## 授權
MIT。第三方邊界見 [NOTICE](./NOTICE) 與 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。

## 範圍與維護
- 歷史記載（2026-12-06 實測），不是現行保證；basalt 升級要重貼補丁（見各版 BUILD 說明）。
- 不屬於本包：模型權重、pack 本體、引擎 binary（請走上游連結）。

## no-pit 家族

同系列「不踩坑」開放原始碼 repo，首頁互相連結：

| Repo | 內容 |
|---|---|
| [no-pit-llm-test-100](https://github.com/arthurlin1979/no-pit-llm-test-100) | LLM agent 考卷：困難版 v1.3（100 題）＋簡單版 v0.1（105 題）、判分與實測報告 |
| [no-pit-qwen38](https://github.com/arthurlin1979/no-pit-qwen38) | Qwen3.8 系列輸出模板（chat template） |
| [no-pit-qwen4](https://github.com/arthurlin1979/no-pit-qwen4) （本 repo） | Qwen4-35B-A3B 輸出紀律合約（encoder 注入＋工具紀律） |
| [no-pit-glm](https://github.com/arthurlin1979/no-pit-glm) | GLM-5.3-Flash 三層防護（輸出紀律＋OpenAI 相容 proxy） |
| [no-pit-deepseek](https://github.com/arthurlin1979/no-pit-deepseek) | DeepSeek V4.1 Flash／Maya-DS 輸出合約、slots cache 與重套腳本 |
| [no-pit-google-workspace](https://github.com/arthurlin1979/no-pit-google-workspace) | Google Workspace 整合踩坑指南（AI agent 角度） |
