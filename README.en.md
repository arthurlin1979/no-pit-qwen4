# no-pit-qwen4

[中文](./README.md) | English

![鎮站之鳥](assets/pet.jpg)

> 🆕 v1.4: third landing of the v1.3 contract — oMLX (`encoding_qwen4.py`, designated MLX build for Qwen4). Current default: v1 + v1.1 + v1.2 (basalt official, since 2026-12-07); v1.3 (strata) and v1.4 (oMLX) per backend.

This project fixes the output discipline of Qwen4-35B-A3B: fences around what should be raw JSON, two tool calls where one was asked. Frankly, the same disease as qwen3.8 in the v8.1 notes — the model isn't dumb, the output protocol was never aligned. The fix writes the same contract text into the leading system turn of every request (server-side injection; clients change nothing).

Three backends, three injection points (see 〈Installation〉 and 〈Measured results〉 below): basalt via encoder patch (v1 -> v1.1 -> v1.2), Strata via Jinja template (v1.3), oMLX via `encoding_qwen4.py` (v1.4).

Scope: basalt main (builds with `qwen4exp`) + Qwen4-35B-A3B packs + Mac oMLX (v1.4, j4n4-style MLX packs). Primary validation box: 5060 Ti 16G (NVFP4 pack, 512K ctx); oMLX validation box: Mac Studio M3 Ultra 512G (oQ4e-MTP, ctx 524288).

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
| v1.3 | one contract, two backends: basalt (v1-v1.2 as before) + **strata (Jinja template injection)** | `v1.3/` |
| v1.4 | the v1.3 contract landed on oMLX (`encoding_qwen4.py`; designated v1.4 = the v13 set, v12 kept for compatibility) | `v1.4/` |

## Pinned validation environments (reproducibility: match engine versions before upgrading)

| Backend | Engine | Weights | Ctx | Validation box |
|---|---|---|---|---|
| basalt | main@89c9403 | jesdga/Qwen4-35B-A3B-Basalt (NVFP4, 43 GiB) | 524288 | 5060 Ti 16G |
| Strata | 0.2.28 (engine 0.1.75.1) | official `Compact.strata` + PLE-Q8; uncensored Jimesarrice build | 524288 | 5060 Ti 16G |
| oMLX | 0.8.6rc1 | j4n4 oQ4e-MTP (33 GB, uncensored) | 524288 | Mac Studio M3 Ultra 512G |

## Measured results (check dates per section; never mixed across weights, see 〈Known limits〉)

| Section | Platform / paper | Naked | With contract | Delta |
|---|---|---|---|---|
| Version 1 | basalt / classic 89 | 66 | **87** (v1.1) | +21 (format points) |
| Version 2 | basalt / strict 100 | 61 | **68** (v1.2) | +7 |
| Version 3 | Strata official pack / strict + basic | 48 / 72 | **62 / 89** (v1.3) | +14 / +17 |
| Version 4 | oMLX / simple 105 + complex 100 | 83 / 60 | **99 / 72** (v1.4) | +16 / +12 |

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
Per-item table (each item's naked/v1.2 pass-fail and failure cause): [`catalogue/LLM-Test-100-compare.en.md`](./catalogue/LLM-Test-100-compare.en.md).

Reading it honestly:
- **speed 2/5 -> 5/5** is a direct format effect: without the contract the model wraps the JSON or adds preamble, so the needle three-field match fails; with the contract it returns raw JSON.
- The +7 has **17 items flipped to pass and 10 flipped to fail** (temp 1.0 noise), so +7 is not a clean signal; the gains concentrate in JSON-output items.
- Conclusion: the contract buys **format compliance**, not reasoning.

### v3: official Compact 8-group matrix (2026-12-07, Strata, ctx 524288)

Same official `Compact.strata` + PLE-Q8; only the Loop switch and the v1.3 template differ. All 6 vision items fail in all 4 groups (engine gap, marked invalid, excluded from comparison). Full red/black lists: [v1.3 official details](./v1.3/RESULTS-official.en.md).

| Group | Strict 100 | Basic 105 |
|---|---|---|
| Raw | 48 (41/4/3) | 72 (65/4/3) |
| Loop on | 48 (no change) | 72 (no change) |
| v1.3 | **62 (+14)** | **89 (+17)** |
| v1.3 + Loop | 62 (no change) | 89 (no change) |

Cross-weight reference (different weights, never mixed): basalt v1.2 official strict 68 / basic 98; Strata v1.3 uncensored strict 79 / basic 95.

In one line: **the template works** (official +14/+17, uncensored +22/+33); **Loop does nothing** (zero benefit in 12 comparisons, off); **official vision is unusable** (engine gap, use the GGUF route for images).

### v4: Mac oMLX v1.4 4-run batch (night of 2026-12-09, pass@1, Mac Studio M3 Ultra 512G, oMLX 0.8.6rc1, j4n4 oQ4e-MTP, ctx 524288)

raw = stock `encoding_qwen4.py`; v1.4 = v1.3 contract injected server-side (render-verified before each run, raw restored after). Details: [v1.4 measurements](./v1.4/omlx/RESULTS.en.md) (per-item speeds: [SPEED](./v1.4/omlx/SPEED.en.md)).

| Paper | raw | v1.4 | delta |
|---|---|---|---|
| Simple v0.1 (105 rows: 89 + 11 + 5) | 83 (71 / 8 / 4) | **99 (86 / 8 / 5)** | +16 |
| Complex current (100 rows: 84 + 11 + 5) | 60 (48 / 8 / 4) | **72 (60 / 7 / 5)** | +12 |

- Item notes: 9+ turn-limit recoveries, R8T-09 stray tool call, HOPS-004 (raw single-probe FAIL -> PASS), HIMG-009; 5 bidirectional flips as temp-1.0 noise candidates; code -1 is noise-grade.
- Wall time v1.4 ~= 2.2x raw (healthy cost of more correct single-call rounds); prefill same band (SPD table: raw 192K fails 4/5 on both papers -> v1.4 sweeps 5/5); decode column pending an A/B crossover split of the thermal confound — numbers stated, causes not claimed.
- Never mixed across weights: these are uncensored Mac scores, not tabled against the basalt official stock pack.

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
| Mac naked (oMLX, same 2048-cap rows) | 5 | ~150 tok/s | 158.3 (R2L-05) | 136.1 |
| Mac v1.4 (same rows) | 5 | ~65 tok/s | 79.3 (R2C-04) | 53.1 |

- Rows with images mix in image prefill; reference only (v1.2 164.7 / naked 114.5).
- Both sit in the 100-200 tok/s band; the row sets differ and thinking volume varies, so the average gap is not a contract effect — the contract does not change decode.
- The two Mac rows use same-2048-cap long rows, completion / wall; the v1.4 slowness carries an unsplit thermal confound (naked ran first, v1.4 later, 1-2 hours of sustained load) — numbers stated, causes not claimed; see [v1.4 SPEED](./v1.4/omlx/SPEED.en.md).
- Method: per-question `completion_tokens ÷ ms`, computed straight from the archived results, no rerun for this.

### History

- For v1.2's per-item effect, see the v1.2 column above and the per-item table; the 8 target items still fail at pass@1 — this is the **forward-looking part** (pending pass@3 or future-model validation) and does not affect v1.2's official status (safe to deploy, no format regressions; see the v1.2 release notes).
- v1.3 (2026-12-07): the same contract on Strata, verified on both official and uncensored packs; Loop falsified (zero difference in 12 comparisons, off).
- v1.4 (2026-12-09): the contract on oMLX, Mac 4-run batch 83->99 / 60->72; HOPS-004 single probe flipped from FAIL to PASS.

## Known limits (next to the scores, not hidden)
1. V2-Q036 is a real error (valid_count 10 vs 5): the model's topology-counting weakness, outside contract scope.
2. EXT-036 under v1.1: discipline fixed but content off by one field (`pending []` vs `["B"]`): single case, not proven systematic.
3. Weight labels (never mixed): basalt scores in this section are always the **official stock pack**; **uncensored** scores (Jimesarrice uncensored, on Strata) are in [v1.3 measurements](./v1.3/RESULTS.en.md) (basic 62->95, strict 57->79). Same contract, different weights, reported separately.
4. 3481 experts on SSD on the 16G card: prefill measured fine, but that conclusion belongs to the 5060 config; 32G cards differ.

## Read first (6 items; other entries live in their sections)

- To install: 〈Installation〉 below (pick a backend first: 1A / 1B / 1C)
- To see scores: the 〈Measured results〉 table above, then each version section; per-item speeds: [v1.4 SPEED](./v1.4/omlx/SPEED.en.md), [`catalogue/speed.md`](./catalogue/speed.md)
- To understand why: [v1 release notes](./v1/RELEASE.md) (why an encoder patch instead of Jinja)
- Pitfall lookup: [PITFALLS.md](./PITFALLS.md) (NQ4-001–NQ4-008; if something breaks, check the [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) symptom table first)
- Per-question records: [catalogue/](./catalogue/INDEX.md) (114 items), [SOURCES.md](./SOURCES.md) (sources and evidence boundaries)
- Release notes: [v1](./v1/RELEASE.md) / [v1.1](./v1.1/RELEASE.md) / [v1.2](./v1.2/RELEASE.md) / [v1.3](./v1.3/RELEASE.md) / [v1.4](./v1.4/omlx/RELEASE.md) (incl. [oMLX install](./v1.4/omlx/INSTALL.md))

## Installation (copy-paste ready, for humans and AI)

**Pick your backend first**: basalt uses the encoder patch; Strata uses the Jinja template; oMLX uses the `encoding_qwen4.py` injection. They do not overlap — pick the one you actually run.

- **basalt**: see 1A.
- **Strata**: see 1B.
- **oMLX**: see 1C.
- Running several? Do each one independently.

---

### 1A. basalt (encoder patch)

Prerequisites: basalt main containing `serve/models/qwen4_encoding.py` (verified on main@89c9403), Python 3, ssh access to the box. Below, `BOX` is that machine; `SVC` is its basalt service name (`basalt-8080.service` on the 5060).

**Step 0: back up (always do this)**

```bash
ssh BOX "cp ~/basalt-main/serve/models/qwen4_encoding.py ~/basalt-main/serve/models/qwen4_encoding.py.bak-$(date +%Y%m%d)"
```

**Step 1: copy files over (order matters: v1 -> v1.1 -> v1.2)**

| Local file | Destination on BOX | Purpose |
|---|---|---|
| `v1/apply.py` | `/tmp/apply.py` | inject STRICT_CONTRACT (output contract) |
| `v1/contract.txt` | `/tmp/npq4-contract.txt` | the contract text (apply.py reads it; missing file = error) |
| `v1.1/apply_v11.py` | `/tmp/apply_v11.py` | add TOOL_CONTRACT (tool discipline; **v1 must be applied first**) |
| `v1.2/apply_v12.py` | `/tmp/apply_v12.py` | add VERBATIM_CONTRACT (verbatim + check-first; **v1.1 must be applied first**) |
| `v1.2/contract_v12.txt` | `/tmp/npq4-contract-v12.txt` | v1.2 clause text |
| `v1/check.py`, `v1.1/check_v11.py`, `v1.2/check_v12.py` | `/tmp/` | verification |

```bash
scp v1/apply.py v1/check.py BOX:/tmp/
scp v1/contract.txt BOX:/tmp/npq4-contract.txt
scp v1.1/apply_v11.py v1.1/check_v11.py BOX:/tmp/
scp v1.2/apply_v12.py v1.2/contract_v12.txt v1.2/check_v12.py BOX:/tmp/
scp v1.2/contract_v12.txt BOX:/tmp/npq4-contract-v12.txt
ssh BOX "ls -la /tmp/npq4-contract*.txt /tmp/apply*.py /tmp/check*.py"
```

Note: the appliers read the fixed paths `/tmp/npq4-contract.txt` and `/tmp/npq4-contract-v12.txt`, not the `contract.txt` original names — the `scp` destinations above do the rename. Missing files give `FileNotFoundError`.

**Step 2: apply in order (`patched OK` means done)**

```bash
ssh BOX "cd ~/basalt-main && python3 /tmp/apply.py"        # expect: patched OK
ssh BOX "cd ~/basalt-main && python3 /tmp/apply_v11.py"    # expect: v1.1 patched OK
ssh BOX "cd ~/basalt-main && python3 /tmp/apply_v12.py"    # expect: v1.2 patched OK (stop at the previous line for v1.1 only)
```

If you see `AssertionError: ... anchor ...`: **stop immediately, do not hand-edit** — the basalt version does not match. Align versions first (see TROUBLESHOOTING).

**Step 3: verify (before restarting, saves a round trip)**

```bash
ssh BOX "cd ~/basalt-main && PYTHONPATH=. python3 /tmp/check_v12.py"
```

`PYTHONPATH=.` is required (without it: `ModuleNotFoundError: No module named 'serve'`).
Everything should print True except the first line `no-tools has verbatim rule`, which must be False (the conditional append is correct).

**Step 4: restart + smoke test**

```bash
ssh BOX "systemctl --user restart SVC && sleep 25 && systemctl --user is-active SVC"  # expect: active
curl -s http://BOX:8080/v1/chat/completions \
  -H 'Content-Type: application/json' -H "Authorization: Bearer $KEY" \
  -d '{"model":"5060-qwen4","messages":[{"role":"user","content":"Reply with only JSON {\"a\": 1}."}],"max_tokens":64,"temperature":0}' \
  | python3 -c "import json,sys; print(repr(json.load(sys.stdin)['choices'][0]['message']['content']))"
# expect: '{"a": 1}' (raw JSON, no fences; fences = patch not active)
```

**Rollback (one line):**

```bash
ssh BOX "cp ~/basalt-main/serve/models/qwen4_encoding.py.bak-YYYYMMDD ~/basalt-main/serve/models/qwen4_encoding.py && systemctl --user restart SVC"
```

**Summary for AI:**
- Target: `<basalt-main>/serve/models/qwen4_encoding.py` (Qwen4ChatEncoder; Jinja is ignored, do not touch templates).
- Order: v1 -> v1.1 -> v1.2; each step asserts `count==1`, stop on failure.
- External inputs (fixed paths): `/tmp/npq4-contract.txt`, `/tmp/npq4-contract-v12.txt`.
- Acceptance: `check_v12.py` all True except `no-tools has verbatim rule == False`; smoke returns `'{"a": 1}'`.
- Restart required; re-apply after basalt upgrades.

---

### 1B. Strata (Jinja template patch)

Prerequisites: Strata 0.2.26+, ssh access to the box running Qwen4, and `python3` + `jinja2` there (Strata's bundled Python has it).

**Why a template**: Strata renders with the model's own `chat_template.jinja` (`serve/qwen4_dialect.py`); it never reads the encoder, so the basalt patch does nothing here.

**Step 0: find the template**

It lives in the model's tokenizer directory, e.g.:

```bash
# official pack (.strata): read the run config's "tokenizer" value
# custom pack: <MODEL>/strata/tokenizer/chat_template.jinja
ssh BOX "ls -l <TOKENIZER_DIR>/chat_template.jinja"
```

**Step 1: copy it, never edit the original**

```bash
ssh BOX "cp -r <TOKENIZER_DIR> <TOKENIZER_DIR>-npq4"
```

**Step 2: copy the patch files**

| Local file | Destination on BOX | Purpose |
|---|---|---|
| `v1.3/strata/apply_v13_strata.py` | `/tmp/` | apply the template patch |
| `v1.3/strata/check_v13_strata.py` | `/tmp/` | render check (6 assertions) |
| `v1.3/strata/contract_v13.txt` | `/tmp/` | output contract text |
| `v1.3/strata/tool_v13.txt` | `/tmp/` | tool discipline text |

```bash
scp v1.3/strata/apply_v13_strata.py v1.3/strata/check_v13_strata.py \
    v1.3/strata/contract_v13.txt v1.3/strata/tool_v13.txt BOX:/tmp/
```

**Step 3: apply**

```bash
ssh BOX "python3 /tmp/apply_v13_strata.py --template <TOKENIZER_DIR>-npq4/chat_template.jinja --in-place"
# expect: patched -> .../chat_template.jinja
```

- Without `--in-place` it writes `*.npq4.jinja` and leaves the original alone (use this to preview).
- The script requires a unique anchor and refuses otherwise (exit 2) instead of forcing a bad edit.

**Step 4: verify (all 6 must PASS)**

```bash
ssh BOX "python3 /tmp/check_v13_strata.py <TOKENIZER_DIR>-npq4/chat_template.jinja"
```

Expected:
```
PASS  system header still first
PASS  contract in no-tools prompt
PASS  tool clause absent without tools
PASS  tool clause present with tools
PASS  contract still in tools prompt
PASS  effort line preserved
```

(With Strata's bundled Python: `/path/to/control/python/bin/python3`, since the system Python may lack jinja2.)

**Step 5: point the run config at the new tokenizer, restart**

```bash
ssh BOX "python3 - <<'PY'
import json
p='<RUN_CONFIG>.json'
c=json.load(open(p)); c['tokenizer']='<TOKENIZER_DIR>-npq4'
json.dump(c,open(p,'w'),indent=2); print(c['tokenizer'])
PY"
# restart Strata the way you normally do (systemd / nohup script / launcher)
```

**Step 6: smoke test**

```bash
curl -s http://BOX:8090/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"<MODEL_ID>","messages":[{"role":"user","content":"Reply with only JSON {\"a\": 1}."}],"max_tokens":64,"temperature":0}' \
  | python3 -c "import json,sys; print(repr(json.load(sys.stdin)['choices'][0]['message']['content']))"
# expect: '{"a": 1}'
```

**Rollback:**

```bash
# point the run config's tokenizer back to the original directory and restart (the original template was never modified)
```

**Summary for AI:**
- Target: `<TOKENIZER_DIR>/chat_template.jinja` (copy to `-npq4` and patch the copy).
- Injection point: the end of the line `{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.' -}}`, append `NPQ4_CONTRACT`, and `NPQ4_TOOL_CONTRACT` only when `tools` is set.
- Order: copy -> apply -> check (6) -> update run config `tokenizer` -> restart -> smoke.
- Acceptance: `check_v13_strata.py` 6/6 PASS; smoke returns `'{"a": 1}'`.
- No Python change, no engine rebuild; re-apply if a pack update replaces the template.

---

### 1C. oMLX (`encoding_qwen4.py` injection, v1.4)

Prerequisites: oMLX (verified on 0.8.6rc1) + a j4n4-style MLX Qwen4 pack (no `chat_template.jinja`; renders through its own `encoding_qwen4.py`).

- Order: back up the original -> `apply_v14_omlx.py --variant v13` writes the variant -> `check_v14_omlx.py` (7 checks) -> `--activate` -> restart `omlx-server` (oMLX.app respawns it automatically) -> smoke test.
- Acceptance: 7/7 check PASS; smoke test returns a short plain-text answer.
- Note: the model's `.py` files are custom code, so enable `trust_remote_code` first or loading is refused; the failure cache only clears on restart. Full steps: [`v1.4/omlx/INSTALL.md`](./v1.4/omlx/INSTALL.md).

---

### Which backend

| Your engine | Use | Takes effect |
|---|---|---|
| basalt (`qwen4_encoding.py`) | 1A (v1 -> v1.1 -> v1.2) | restart basalt |
| Strata (`chat_template.jinja`) | 1B (v1.3) | restart Strata |
| oMLX (`encoding_qwen4.py`) | 1C (v1.4, designated = the v13 set) | restart omlx-server |
| Several | do each one | each restarts itself |

One contract, three injection points. Measured effect: [v1.3 measurements](./v1.3/RESULTS.en.md) — uncensored build on Strata went 62->95 (basic) and 57->79 (strict); [v1.4 measurements](./v1.4/omlx/RESULTS.en.md) — uncensored build on oMLX went 83->99 (simple) and 60->72 (complex).

## License
MIT. Third-party boundaries in [NOTICE](./NOTICE) and [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).

## Scope and maintenance
- Historical record (measured 2026-12-06), not a standing guarantee; re-apply the patch on every basalt upgrade (see BUILD notes per version).
- Not in this package: model weights, the pack itself, engine binaries (use upstream links).

## The no-pit family

Sibling "no-pit" open-source repos, cross-linked from every homepage:

| Repo | What it covers |
|---|---|
| [no-pit-llm-test-100](https://github.com/arthurlin1979/no-pit-llm-test-100) | LLM agent exam: hard v1.3 (100 items) + easy v0.1 (105 items), scorer and benchmark reports |
| [no-pit-qwen38](https://github.com/arthurlin1979/no-pit-qwen38) | Qwen3.8 output templates (chat template) |
| [no-pit-qwen4](https://github.com/arthurlin1979/no-pit-qwen4) (this repo) | Qwen4-35B-A3B output-discipline contract (encoder injection + tool discipline) |
| [no-pit-glm](https://github.com/arthurlin1979/no-pit-glm) | GLM-5.3-Flash three-layer defense (output discipline + OpenAI-compatible proxy) |
| [no-pit-deepseek](https://github.com/arthurlin1979/no-pit-deepseek) | DeepSeek V4.1 Flash / Maya-DS output contract, slots cache and reapply scripts |
| [no-pit-google-workspace](https://github.com/arthurlin1979/no-pit-google-workspace) | Google Workspace integration field guide for AI agents |
