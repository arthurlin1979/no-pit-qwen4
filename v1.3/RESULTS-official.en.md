# Official Compact 8-group matrix (details): v1.3 +14/+17, Loop zero effect

Date: 2026-12-07 | Model: official `Qwen4-35B-A3B-Compact.strata` + PLE-Q8_0 + MTP |
Engine: Strata 0.2.28 / engine 0.1.75.1 cuda | Hardware: RTX 5060 Ti 16G (GPU 0 only) |
ctx 524288, kv int8 + kv-resident 20480 | Params: temp 1.0, top_p 0.95, seed 42 (pass@1)

> The 8 runs differ only in the Loop switch and the v1.3 template; same model, same papers, same params.

## 1. Totals

| Group | Strict 100 (ability/code/speed) | Basic 105 (ability/code/speed) |
|---|---|---|
| 1. Raw (Loop off) | 48 (41/4/3) | 72 (65/4/3) |
| 2. Loop on | 48 (41/4/3) | 72 (65/4/3) |
| 3. **v1.3 template (Loop off)** | **62 (55/2/5)** | **89 (80/4/5)** |
| 4. v1.3 + Loop | 62 (55/2/5) | 89 (80/4/5) |

## 2. v1.3 effect (3 vs 1)

- Strict: **+14** (22 red, 8 black); ability 41->55, speed 3/5->5/5, code 4->2
- Basic: **+17** (23 red, 6 black); ability 65->80, speed 3/5->5/5, code flat at 4
- Speed is the direct format-discipline effect; ability gains concentrate on JSON-output items
- Code strict 4->2 (HCOD-001, R7C-01 flipped black): temp-1.0 noise level, pending pass@3, not a regression

Strict red (22): R2T-12, R4T-01, R5T-05, R7T-05, R7T-06, R8T-03, R8T-07, R8T-08, HTOL-011, R5L-01, R7T-08, R3L-03, R4T-08, R2T-01, R2T-10, R3T-02, FMT-001, HLOG-001, HLOG-008, R8T-01, SPD-160000, SPD-192000

Strict black (8): HOPS-004, R3T-04, HDF-002, HFMT-006, R9F-01, R9M-01, HCOD-001, R7C-01

Basic red (23): EXT-001, EXT-011, EXT-015, EXT-022, EXT-027, EXT-036, EXT-045, EXT-050, V2-Q003, V2-Q004, V2-Q007, V2-Q008, V2-Q010, V2-Q015, V2-Q020, V2-Q024, V2-Q029, V2-Q034, V2-Q040, V2-Q041, V2-Q046, SPD-160000, SPD-192000

Basic black (6): V2-Q036, EXT-019, EXT-034, EXT-039, EXT-037, EXT-043

## 3. Loop: zero effect in all 4 comparisons (2 vs 1, 4 vs 3)

| Comparison | Red | Black | Wall time |
|---|---|---|---|
| Strict: raw vs Loop | 0 | 0 | 677->651 s (noise) |
| Basic: raw vs Loop | 0 | 0 | 536->510 s (noise) |
| Strict: v1.3 vs v13loop | 0 | 0 | 641->641 s |
| Basic: v1.3 vs v13loop | 0 | 0 | 490->490 s |

**Conclusion: Loop stays off.** (Same for the uncensored build: strict +2 noise, basic tied, speed -33%.)

## 4. Vision items (invalid, excluded)

All 6 (HIMG-009, R6I-01, IMG-006, IMG-008, R2I-03, R9I-01) fail in all 4 groups with the same
`400 expected: GEN <max_new> [key=value ...] <ids>`.
Root cause is a known upstream limit (Strata #8036: `strata-q4-lite` has no image path for `.strata` on CUDA,
`STRATA_BUILD_FLAG_READY["vision"]=False`), not the template or the weights.
Vision ability is measured on the GGUF route (same card, uncensored GGUF + mmproj: 4/6 pass).

## 5. Cross-weight / cross-backend reference (different weights, never mixed)

| | Strict 100 | Basic 105 |
|---|---|---|
| basalt v1.2 (official stock, NVFP4) | 68 | 98 |
| Strata v1.3 (uncensored) | 79 | 95 |
| Strata v1.3 (official Compact, this file) | 62 | 89 |

## 6. Evidence

- Result JSONs (paper repo `no-pit-llm-test-100`):
  `results/run-20261207-official-{raw,loop,v13,v13loop}-strict.json`,
  `v0.1/results/run-20261207-official-{raw,loop,v13,v13loop}-basic.json`
- Serve config: `strata-qwen4-35b-a3b-custom-official-compact.json` (v1.3 uses `tokenizer-npq4`)

Single runs, temp 1.0; official numbers are pass@3.
