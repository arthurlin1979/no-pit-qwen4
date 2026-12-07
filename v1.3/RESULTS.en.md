# v1.3 measurements: uncensored (abliterated) build on Strata

Date: 2026-12-07
Model: **uncensored** `Qwen4-35B-A3B-Uncensored-AD-IQ4_XS` (Jimesarrice repack, 35GB, Heretic abliterated)
Engine: Strata 0.2.28 / engine 0.1.75.1 cuda
Hardware: RTX 5060 Ti 16G (GPU 0 only), ctx 524288, int8 KV, MTP on
Params: temp 1.0, top_p 0.95, top_k 20, seed 42, reasoning_effort low

> All three configurations run the same paper with the same params; the only differences are the contract and Loop.

## 1. Basic paper (v0.1: ability 89 + code 11 + speed 5 = 105)

| Config | Total | ability | code | speed |
|---|---|---|---|---|
| (1) Raw (no contract, Loop off) | 62/105 | 52/89 | 6/11 | 4/5 |
| (2) Loop on (no contract) | 62/105 | 52/89 | 6/11 | 4/5 |
| (3) **v1.3 template (Loop off)** | **95/105** | **85/89** | 6/11 | 4/5 |

- v1.3 vs raw: **+33**, 36 items fixed, 3 broke
- Failures: 43 -> 10 (semantic 39 -> 7)

## 2. Strict paper (v1.2: 95 content + 5 speed = 100)

| Config | Total | ability | code | speed |
|---|---|---|---|---|
| (1) Raw (no contract, Loop off) | 57/100 | 45/84 | 8/11 | 4/5 |
| (2) Loop on (no contract) | 59/100 | 47/84 | 7/11 | 5/5 |
| (3) **v1.3 template (Loop off)** | **79/100** | **66/84** | 8/11 | 5/5 |

- v1.3 vs raw: **+22**, 24 items fixed, 2 broke
- Failures: 43 -> 21; **turn-limit (multiple tool calls per turn) fell from 22 to 1**

## 3. Speed (v1.3 template, Loop off)

| Length | Basic paper | Strict paper |
|---|---|---|
| prefill 32K | 2,980 tok/s | 3,012 tok/s |
| prefill 64K | 3,162 tok/s | 3,196 tok/s |
| prefill 128K | 3,035 tok/s | 2,980 tok/s |
| prefill 160K | 2,928 tok/s | 2,908 tok/s |
| prefill 192K | 2,843 tok/s | 2,859 tok/s |
| decode (single-turn long) | ~125 tok/s | 114.4 tok/s |
| Wall time | 324 s | 411 s |

**The contract costs almost no speed**: same prefill, wall time within +7%.

## 4. Loop does nothing for the uncensored build

| | Score | prefill | decode | Wall time |
|---|---|---|---|---|
| Loop off | 62/105, 57/100 | 3.17-3.20K | 125-126 | 352/383 s |
| Loop on | 62/105, 59/100 | 1.93-2.21K | 83-87 | 485/562 s |

- **Score**: identical on the basic paper; +2 on the strict paper (9 fixed / 7 broke = noise)
- **Speed**: prefill -34%, decode -33%, wall time +38-47%
- **Why**: `Qwen4-35B-A3B-Loop.safetensors` is a recurrent-depth adapter trained on the **official** model; the uncensored build has 34 projection matrices rewritten by Heretic, so a second pass just re-computes the drift.

**Conclusion: Loop does not make the uncensored build smarter, only slower. Keep it off.**

## 5. Cross-engine reference (different models, indicative only)

| | basalt v1.2 (official stock pack) | Strata v1.3 (uncensored) |
|---|---|---|
| Strict paper 100 | 68/100 (ability 55/84) | **79/100 (ability 66/84)** |
| Basic paper 105 | 98/105 (ability 85/89) | **95/105 (ability 85/89)** |

## 6. Reproduce

```bash
cp -r MODEL/strata/tokenizer MODEL/strata/tokenizer-npq4
python3 strata/apply_v13_strata.py --template MODEL/strata/tokenizer-npq4/chat_template.jinja --in-place
python3 strata/check_v13_strata.py MODEL/strata/tokenizer-npq4/chat_template.jinja
# point the run config's "tokenizer" at tokenizer-npq4, restart serve
node runner/run.mjs --base http://HOST:8090 --model <model> --out out.json
```

## 7. Evidence

- Result JSONs: `no-pit-llm-test-100/results/run-20261207-v12-strata-unc{,-loop,-v13}.json`, `no-pit-llm-test-100/v0.1/results/run-20261207-v01-strata-unc{,-loop,-v13}.json`
- Report: `2026-12-07-uncensored-strata-observation.md`

Single run, temp 1.0; official metric is pass@3.
