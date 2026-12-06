# no-pit-qwen4

[中文](./README.md) | English

![鎮站之鳥](assets/pet.jpg)

> 🆕 v1.1: tool discipline added (one tool call per turn); v1.2: verbatim + check-before-act. v1 + v1.1 + v1.2 = current default (v1.2 official since 2026-12-06; behavioral gains are forward-looking, see the validated vs forward-looking split in the v1.2 release notes).
> v1 (2026-12-06): qwen4 does not read Jinja — it renders through an encoder. The contract is injected server-side instead. Naked-run score 66/89 → 86/89.

This project fixes the output discipline of Qwen4-35B-A3B on basalt. Qwen4 is the 4th generation of Qwen open models (hybrid DeltaNet + sparse attention, native 1M context, thinks by default). The model is smart, but its output is unruly: fences around what should be raw JSON, two tool calls where one was asked. Frankly, the same disease as qwen3.8 in the v8.1 notes — the model isn't dumb, the output protocol was never aligned.

The big difference from qwen3.8: on basalt, qwen4 renders via the `qwen4 encoder`, and **a Jinja template is never read**. So there is no `.jinja` in this package — it is an encoder patch (`apply.py`) that writes the v8 contract text into the leading system turn of every request. Naked 66/89 → 86/89; all 20 recovered points are format points.

Scope: basalt main (builds with `qwen4exp`) + Qwen4-35B-A3B packs. Primary validation box: 5060 Ti 16G (NVFP4 pack, 512K ctx).

## Upstream

* Model: [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Qwen team, Apache-2.0)
* Pack: [jesdga/Qwen4-35B-A3B-Basalt](https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt) (NVFP4, 43GiB)
* Engine: [jesdga95/basalt](https://github.com/jesdga95/basalt) main@89c9403 (MIT)
* Contract text: this series' [`no-pit-qwen38`](https://github.com/arthurlin1979/no-pit-qwen38) v8 (same words)
* Independent derivative, not a fork; license chain in [NOTICE](./NOTICE).

## Versions

| Version | What | Where |
|---|---|---|
| v1 | Output-contract injection (v8 text verbatim), server-side, every request | `v1/` |
| v1.1 | v1 + tool discipline (one tool call per turn; appended only when tools present) | `v1.1/` |
| v1.2 | v1.1 + verbatim / check-before-act (**official**; behavioral gains are forward-looking, see the v1.2 release notes) | `v1.2/` |

## Measured results (checked 2026-12-06; 5060 Ti 16G; basalt main@89c9403; NVFP4 pack; ctx 524288)

### Version 1: classic (Ability 89 + Code 11 + Speed 4), before/after

| Suite | No injection (naked) | Injected | Notes |
|---|---|---|---|
| Ability strict 89 | 66/89 | **87/89** (v1.1) | 19 fence deaths recovered (v1); residuals V2-Q022 (noise), EXT-036 one-field content gap |
| Code 11 (docker graded) | 9/11 | 9/11 (not rerun; grader already fence-tolerant) | EXT-047 1/6, EXT-048 8/9 fail |
| Tools 11 (inside ability) | — | **10/11** | only EXT-036 fails |
| Speed 32K/64K/128K/200K | — | **4/4 correct** | prefill 5652/5121/4558/4285 tok/s |
| 512K needle | — | 487,120 tokens found first try, 142s | prefill ~3400 tok/s despite SSD-spilled experts |

Total: **96/100** (ability 87 + code 9; baseline 93).
Client-sent-contract control: 85/89 (server injection scores 86 — the position is right).

2026-12-06 rerun of the frozen v0.1 classic paper (same 5060-qwen4 + v1.2, pass@1): **98/105 rows** (ability 85/89 + code 9/11 + speed 4/5).
Results file in the exam repo `no-pit-llm-test-100/v0.1/results/`. Naked control stays 66/89 (table above); v1 vs v1.2 on the classic paper differs by −2 (87 -> 85, temp 1.0 noise, not a regression).

### Version 2: new LLM-Test-100 (95 content + 5 speed = 100 rows), before/after

| State | Score | Subsets |
|---|---|---|
| Naked (no contract) | **61/100** | ability 51/84, code 8/11, speed 2/5 |
| v1.2 injected | **68/100** | ability 55/84, code 8/11, speed 5/5 |
| Delta | **+7** | ability +4, speed +3, code 0 |

Paper: LLM-Test-100-v2hard (95 content + 5 speed), same paper and params (temp 1.0, top_p 0.95, seed 42).
Per-item table (each item's naked/v1.2 pass-fail and failure cause): [`catalogue/LLM-Test-100-compare.md`](./catalogue/LLM-Test-100-compare.md).

Reading it honestly:
- **speed 2/5 -> 5/5** is a direct format effect: without the contract the model wraps the JSON or adds preamble, so the needle three-field match fails; with the contract it returns raw JSON.
- The +7 has **17 items flipped to pass and 10 flipped to fail** (temp 1.0 noise), so +7 is not a clean signal; the gains concentrate in JSON-output items.
- Conclusion: the contract buys **format compliance**, not reasoning.

### 5060 Ti 16G speeds this round (LLM-Test-100, 5 lengths)

| Length | v1.2 prefill | v1.2 | Naked prefill | Naked |
|---|---|---|---|---|
| 32K | 4,204 tok/s | pass | 4,102 tok/s | fail (format) |
| 64K | 4,462 tok/s | pass | 4,336 tok/s | pass |
| 128K | 4,304 tok/s | pass | 4,320 tok/s | fail (format) |
| 160K | 4,293 tok/s | pass | 4,171 tok/s | fail (format) |
| 192K | 4,125 tok/s | pass | 4,053 tok/s | pass |

v1.2 **5/5 pass**, naked 2/5; throughput is the same with and without the contract (~4.1-4.4K tok/s) — the contract costs no prefill. Details: [`catalogue/speed.md`](./catalogue/speed.md).

### Decode (estimated from the same runs, no rerun)

Estimated from single-turn long-output rows in both archived result files (completion >= 200 tokens, short prompts so prefill is negligible; thinking tokens count inside completion):

| | Rows | Avg | Fastest | Slowest |
|---|---|---|---|---|
| v1.2 (text-only) | 10 | 132.9 tok/s | 185.0 (R3L-01) | 114.2 |
| Naked (text-only) | 16 | 157.1 tok/s | 201.2 (HLOG-009) | 104.3 |

- Rows with images mix in image prefill; reference only (v1.2 164.7 / naked 114.5).
- Both sit in the 100-200 tok/s band; the row sets differ and thinking volume varies, so the average gap is not a contract effect — the contract does not change decode.
- Method: per-question `completion_tokens ÷ ms`, computed straight from the archived results, no rerun for this.

### History

- For v1.2's per-item effect, see the v1.2 column above and the per-item table; the 8 target items still fail at pass@1 — this is the **forward-looking part** (pending pass@3 or future-model validation) and does not affect v1.2's official status (safe to deploy, no format regressions; see the v1.2 release notes).

## Known limits (next to the scores, not hidden)
1. V2-Q036 is a real error (valid_count 10 vs 5): the model's topology-counting weakness, outside contract scope.
2. EXT-036 under v1.1: discipline fixed but content off by one field (`pending []` vs `["B"]`): single case, not proven systematic.
3. Uncensored build (OpenUncensored) not yet converted: all scores are the official stock pack; whether the uncensored build loses points is untested.
4. 3481 experts on SSD on the 16G card: prefill measured fine, but that conclusion belongs to the 5060 config; 32G cards differ.

## Read first
- [v1 release notes](./v1/RELEASE.md): why an encoder patch instead of Jinja
- [v1.1 release notes](./v1.1/RELEASE.md): tool discipline
- [v1.2 release notes](./v1.2/RELEASE.md): verbatim + check-before-act (official; validated vs forward-looking split)
- [100-item per-question comparison](./catalogue/LLM-Test-100-compare.md): naked vs v1.2, each item's pass/fail and failure cause
- [BLOCKS.md](./BLOCKS.md): what was changed (project changes only)
- [PITFALLS.md](./PITFALLS.md): pitfall lookup
- [catalogue/](./catalogue/INDEX.md): per-question records of the 114
- [SOURCES.md](./SOURCES.md): sources and evidence boundaries

## Minimal operation
1. Copy `v1.1/apply_v11.py` to the basalt box (v1.1 includes all of v1).
2. `python3 apply_v11.py` (relative to basalt-main; see header).
3. `systemctl --user restart basalt-8080.service` (pure Python; no engine rebuild).
4. Verify: naked V2-Q003 (JSON with leading-zero preservation) should return pure JSON with no fences; then rerun mini-114 for the score.

## License
MIT. Third-party boundaries in [NOTICE](./NOTICE) and [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).

## Scope and maintenance
- Historical record (measured 2026-12-06), not a standing guarantee; re-apply the patch on every basalt upgrade (see BUILD notes per version).
- Not in this package: model weights, the pack itself, engine binaries (use upstream links).
- Siblings: [`no-pit-qwen38`](https://github.com/arthurlin1979/no-pit-qwen38) (qwen3.8 Jinja templates) / [`no-pit-glm`](https://github.com/arthurlin1979/no-pit-glm) / [`no-pit-google-workspace`](https://github.com/arthurlin1979/no-pit-google-workspace).
