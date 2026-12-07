# v1.3 版自述：同一份合約，兩個後端（basalt＋strata）

## 一句話

v1.3 不是新的合約內容，而是**同一套合約文字，支援兩個引擎**：
- **basalt**：照舊用 v1／v1.1／v1.2 的 encoder 注入（不變）。
- **strata**：新增 Jinja 模板注入（本版重點），因為 Strata 讀模板、不讀 encoder。

## 為什麼需要 strata 分支

basalt 的 qwen4 走 `serve/models/qwen4_encoding.py`，Jinja 沒人讀，所以 v1～v1.2 是 Python 補丁。
Strata 相反：`serve/qwen4_dialect.py` 明寫「the template is … chat_template.jinja」，走 Jinja。

實測驗證：把 v1.2 的 encoder 補丁留在 basalt 上、Strata 完全沒注入合約時，同一顆 uncensored 模型的 100 題是 **57/100**，其中 **22 個失敗是 turn-limit（一輪多個 tool call）**——正是 TOOL_CONTRACT 要修的病。

## strata 的注入點

Qwen4 模板第 120 行（每個 prompt 的開頭）：

```jinja
{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.' -}}
{%- if tools -%}
```

v1.3 改成：

```jinja
{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.'
    + '\n\n' + NPQ4_CONTRACT
    + (('\n\n' + NPQ4_TOOL_CONTRACT) if tools else '') -}}
```

- 合約永遠注入（等於 v1 的 STRICT_CONTRACT）
- tool 紀律只在請求帶 tools 時注入（等於 v1.1 的條件追加）
- 純 Jinja，不改 Python、不重編引擎、重啟即生效

## 檔案

| 檔案 | 用途 |
|---|---|
| `strata/apply_v13_strata.py` | 打模板補丁（預設輸出 `*.npq4.jinja`，加 `--in-place` 才覆蓋原檔） |
| `strata/check_v13_strata.py` | 渲染驗證（6 項：系統首段、合約在、tool 條款條件出現） |
| `strata/contract_v13.txt` | 輸出合約原文（與 v1 同文） |
| `strata/tool_v13.txt` | tool 紀律原文（與 v1.1 同文） |

basalt 端沿用 `v1/apply.py`＋`v1.1/apply_v11.py`＋`v1.2/apply_v12.py`，本版不重複。

## 用法（strata）

```bash
# 1. 複製一份 tokenizer（不要動官方 pack）
cp -r MODEL/strata/tokenizer MODEL/strata/tokenizer-npq4

# 2. 打補丁
python3 apply_v13_strata.py --template MODEL/strata/tokenizer-npq4/chat_template.jinja --in-place

# 3. 驗證（6 項全 PASS 才算）
python3 check_v13_strata.py MODEL/strata/tokenizer-npq4/chat_template.jinja

# 4. run config 的 "tokenizer" 指向 tokenizer-npq4，重啟 serve
```

## 實測

- 模板渲染驗證：6/6 PASS（`check_v13_strata.py`）
- 分數（2026-12-07 實測，uncensored IQ4_XS，Loop 關）：**79/100**（ability 66/84＋code 8/11＋speed 5/5），對照無合約 **57/100**（45/84＋8/11＋4/5）→ **+22**。
- **turn-limit 從 22 降到 1**（唯一殘留 R4T-03）。24 題翻紅、2 題翻黑（HDF-002、R2T-10）。
- 速度：prefill 2,859–3,196 t/s、decode 平均 114.4 tok/s，與無合約（3.0–3.2K／126）幾乎無差。

## 已知限制

- 只涵蓋 Qwen4 的 Jinja 模板；其他模型家族的模板不同，不要套用。
- 模板若被 pack 更新覆蓋，補丁要重打（`check_v13_strata.py` 會抓）。
- Strata 的 `{%- generation -%}` 是 HuggingFace 擴充，驗證腳本會把它剝掉再渲染。

## 核對日期

2026-12-07。
