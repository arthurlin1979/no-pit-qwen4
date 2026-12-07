# v1.3 實測：破解版（uncensored abliterated）在 Strata 上

日期：2026-12-07
模型：**破解版** `Qwen4-35B-A3B-Uncensored-AD-IQ4_XS`（Jimesarrice 重打包，35GB，Heretic abliterated）
引擎：Strata 0.2.28／engine 0.1.75.1 cuda
硬體：RTX 5060 Ti 16G（僅 GPU 0），ctx 524288，int8 KV，MTP 開
參數：temp 1.0、top_p 0.95、top_k 20、seed 42、reasoning_effort low

> 三組設定都跑同一份卷、同一組參數，只差「有沒有合約」與「有沒有開 Loop」。

## 一、基礎試題（v0.1：ability 89＋code 11＋speed 5＝105）

| 設定 | 總分 | ability | code | speed |
|---|---|---|---|---|
| ① 原始（無合約、Loop 關） | 62／105 | 52／89 | 6／11 | 4／5 |
| ② 開 Loop（無合約） | 62／105 | 52／89 | 6／11 | 4／5 |
| ③ **v1.3 模板（Loop 關）** | **95／105** | **85／89** | 6／11 | 4／5 |

- v1.3 相對原始：**+33 分**，翻紅 36 題、翻黑 3 題
- 失敗數：43 → 10（語意錯 39 → 7）

## 二、嚴格試題（v1.2：95 內容＋5 速度＝100）

| 設定 | 總分 | ability | code | speed |
|---|---|---|---|---|
| ① 原始（無合約、Loop 關） | 57／100 | 45／84 | 8／11 | 4／5 |
| ② 開 Loop（無合約） | 59／100 | 47／84 | 7／11 | 5／5 |
| ③ **v1.3 模板（Loop 關）** | **79／100** | **66／84** | 8／11 | 5／5 |

- v1.3 相對原始：**+22 分**，翻紅 24 題、翻黑 2 題
- 失敗數：43 → 21，其中 **turn-limit（一輪多個 tool call）從 22 降到 1**

## 三、速度（v1.3 模板，Loop 關）

| 檔位 | 基礎試題 | 嚴格試題 |
|---|---|---|
| prefill 32K | 2,980 t/s | 3,012 t/s |
| prefill 64K | 3,162 t/s | 3,196 t/s |
| prefill 128K | 3,035 t/s | 2,980 t/s |
| prefill 160K | 2,928 t/s | 2,908 t/s |
| prefill 192K | 2,843 t/s | 2,859 t/s |
| decode（單輪長輸出） | ~125 tok/s | 114.4 tok/s |
| 整場耗時 | 324 s | 411 s |

**合約幾乎不吃速度**：與無合約相比，prefill 相同、耗時 +7% 以內。

## 四、Loop 對破解版沒有用

| | 分數 | prefill | decode | 耗時 |
|---|---|---|---|---|
| Loop 關 | 62／105、57／100 | 3.17–3.20K | 125–126 | 352／383 s |
| Loop 開 | 62／105、59／100 | 1.93–2.21K | 83–87 | 485／562 s |

- **分數**：基礎試題完全同分；嚴格試題 +2（翻紅 9／翻黑 7，噪聲）
- **速度**：prefill −34%、decode −33%、耗時 +38～47%
- **原因**：`Qwen4-35B-A3B-Loop.safetensors` 是對**官方模型**訓練的 recurrent-depth adapter；破解版有 34 個投影矩陣被 Heretic 改過，多跑一遍只是把偏移再算一遍。

**結論：破解版開 Loop 不會變聰明，只會變慢。保持關閉。**

## 五、與 basalt 的對照（不同模型，僅供參考）

| | basalt v1.2（官方 stock 包） | Strata v1.3（破解版） |
|---|---|---|
| 嚴格試題 100 | 68／100（ability 55／84） | **79／100（ability 66／84）** |
| 基礎試題 105 | 98／105（ability 85／89） | **95／105（ability 85／89）** |

- 嚴格卷：破解版＋v1.3 反而贏官方包 11 分
- 基礎卷：ability 打平（85／89），總分差在 code（6 vs 9）

## 六、怎麼重現

```bash
# 1. 複製 tokenizer，打模板補丁
cp -r MODEL/strata/tokenizer MODEL/strata/tokenizer-npq4
python3 strata/apply_v13_strata.py --template MODEL/strata/tokenizer-npq4/chat_template.jinja --in-place
python3 strata/check_v13_strata.py MODEL/strata/tokenizer-npq4/chat_template.jinja

# 2. run config 的 "tokenizer" 指向 tokenizer-npq4，重啟 serve

# 3. 跑考卷（考卷在 no-pit-llm-test-100）
node runner/run.mjs --base http://HOST:8090 --model <model> --out out.json
```

## 七、證據

- 結果 JSON：`no-pit-llm-test-100/results/run-20261207-v12-strata-unc{,-loop,-v13}.json`、`no-pit-llm-test-100/v0.1/results/run-20261207-v01-strata-unc{,-loop,-v13}.json`
- 報告：`2026-12-07-uncensored-strata-observation.md`（OpenClaw/Reports）

單次跑、temp 1.0；官方口徑 pass@3。
