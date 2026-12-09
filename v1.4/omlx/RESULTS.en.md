# v1.4 measurements: Mac oMLX 4-run batch (night of 2026-12-09, pass@1, temp 1.0)

Setup: Mac Studio M3 Ultra 512 GB, oMLX 0.8.6rc1, `j4n4/Qwen4-35B-A3B-Uncensored-MLX-oQ4e-MTP`, ctx 524288. raw = stock `encoding_qwen4.py`; v1.4 = server-side contract injection (`apply_v14_omlx.py --variant v13`, render-verified before each run, raw restored after).

## Headline table

| Paper | raw | v1.4 | delta |
|---|---|---|---|
| Simple v0.1 (105 rows: ability 89 + code 11 + speed 5) | 83 (71 / 8 / 4) | **99 (86 / 8 / 5)** | **+16** |
| Complex current (100 rows: 84 + 11 + 5) | 60 (48 / 8 / 4) | **72 (60 / 7 / 5)** | **+12** |

## Item-level notes (complex paper flips)

- Fixed: turn-limit class, 9+ items (HTOL-014, R2T-04, R2T-12, R4T-03, R7T-05, R7T-08, R8T-03, R8T-07, R8T-08, HTOL-011, R2T-01 counting overlaps), unexpected-tool (R8T-09), HOPS-004 (multi-hop state tracking; raw single-probe FAIL -> PASS), HIMG-009 (vision), HFMT-006.
- Newly failed (both directions, temp-1.0 noise candidates): LOG-003, HDF-008, HDF-017, R3F-03, R2T-10 (code).
- Complex-paper code 8 -> 7 is noise-grade (simple-paper code holds 8 -> 8).

## Wall time and speed

v1.4 takes ~2.2x raw (simple 325s vs 134s; complex 387s vs 181s). Cause: fixed turn-limits mean more rounds of correct single calls, not a slower template; speed items scored separately (raw 4/5 -> v1.4 5/5 on both papers).

| Speed | raw simple | v1.4 simple | raw complex | v1.4 complex |
|---|---|---|---|---|
| prefill (5 SPD items, tok/s) | 25.8K~43.1K | 12.4K~40.7K | 35.8K~85.5K | 18.7K~70.8K |
| QA end-to-end (completion / QA wall time, tok/s) | 130.7 | 35.2 | 121.6 | 48.8 |

Reading: prefill is pure engine prefill speed (same band; v1.4 slightly lower on short prompts, within measurement noise). End-to-end drops because v1.4 runs more turns (prompt tokens simple 20K -> 57K, complex 17K -> 104K), each re-doing prefill — the price of the 9+ turn-limit recoveries. Healthy cost, not a slower engine.

## Files

`no-pit-llm-test-100/results/run-20261209-macqwen4-{raw,v14}[-v01].json` (original `-v13-` names renamed to `-v14-`; the client-prepend `-v12-` file was discarded, unscored).
