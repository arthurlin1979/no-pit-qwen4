# 來源（核對日期：2026-12-06）

## 本次實測（第一手）
- mini-114（ability 89＋code 11＋speed 4＋512K needle）：2026-12-06，5060 Ti 16G，basalt main@89c9403，官方 NVFP4 pack，results 檔 `/tmp/bench114-*.json`（本機暫存，不進 repo；數字已抄入 README）。
- encoder 原始碼：basalt-main `serve/models/qwen4_encoding.py`（622 行，2026-12-06 版）。

## 上游與社群佐證
| 來源 | 用途 | 使用方式 |
|---|---|---|
| [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache-2.0） | 模型架構（40 層／256 experts／1M ctx） | 自行整理，不宣稱已測完 |
| [jesdga/Qwen4-35B-A3B-Basalt](https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt)（Apache-2.0） | pack 規格（NVFP4 43GiB／DFlash2／5060Ti 124t/s） | 原文摘錄＋本機驗證（512K／needle） |
| [jesdga95/basalt docs/models/qwen4-35b-a3b.md](https://github.com/jesdga95/basalt/blob/main/docs/models/qwen4-35b-a3b.md) | encoder 不讀 Jinja 的官方說法 | 原文摘錄（rather than the compatibility Jinja template） |
| [no-pit-qwen38 v8/v8.1](https://github.com/arthurlin1979/no-pit-qwen38) | 合約原文＋裸考 59→85 的前例 | 同文沿用，授權 MIT（自家文字） |
| OB 報告 `2026-11-05-mini-114-benchmark` | 基準分 93／100（qwen3.8） | 自行整理 |

## 證據邊界
- 分數只屬於「2026-12-06／5060／該 pack／該 engine commit」組合；換任一條件請重跑。
- uncensored（OpenUncensored）相關：下載中，未轉 pack，未測——本 repo 不含任何相關宣稱。
- 第三方授權細節見 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。

## 尚未核實與未收錄的內容
- v1.1 完整 89 題分數（重跑中）。
- V2-Q036 計數弱項是否系統性（只追了一題）。
- 32G 卡上的表現（本 repo 只有 16G 數據）。
