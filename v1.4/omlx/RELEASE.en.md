# v1.4 README: oMLX landing = the v1.3 contract (designated 2026-12-09)

## In one line

**v1.4 = the v1.3 contract (output contract + tool-call discipline), landed on oMLX.** The v1.2 contract also runs on oMLX (kept here for compatibility), but v1.4 designates the v13 set.

## Why v1.4 exists

j4n4-style MLX Qwen4 packs ship no `chat_template.jinja`: the template layer is the model's own `Qwen4ChatEncoder.encode()` (custom code, requires `trust_remote_code`). Verified on oMLX 0.8.6rc1: the server auto-discovers a new model dir at startup; `oMLX.app` respawns `omlx-server`; editing the file + restarting the server swaps the template.

## Method (same trick as v1.2)

- Anchored asserts: the `THINK_O, THINK_C` constant line and the effort-instructions insert block, each `count == 1`, otherwise refuse to write.
- Insert one more contract system turn ahead of the effort system turn (v13 appends the tool-call discipline line only when tools are present; v12 injects the contract alone).
- The original is backed up once (`.bak-v14-raw`, never overwritten by re-runs); by default only `encoding_qwen4.v{12,v13}.py` is written, `--activate` swaps it in, `--restore` rolls back. Restart `omlx-server` after swapping.
- The three texts (`contract_v12.txt` / `contract_v13.txt` / `tool_v13.txt`) live in this dir, byte-identical to the v1.2/v1.3 sources.

## Verified (claimable)

- 7/7 render checks: raw clean / v13 has contract + discipline (tools only) / v12 has contract, no v13 leak / live file is always one of the three (`check_v14_omlx.py`).
- Script-generated variants are **byte-identical** to the two files live-tested on the Mac.
- Mac single-question smoke: `mac-qwen4-ok` (direct / 10100 / litellm-slow, all stop).

## Forward-looking (unverified, no efficacy claimed)

- HOPS-004 FAILS raw on a single probe (multi-hop state tracking drops a toggle) — whether v13/v12 recover it awaits the full 100-question runs.
- 524288 ctx on Qwen4 + oMLX has no large-context stress test; `qwen4_ple_ssd_offload` stays off.
- The full 4-run batch (raw / v1.4 x simple v0.1 / complex current) started the night of 2026-12-09; before scores land in `RESULTS`, one probe: HOPS-004 FAILS raw (multi-hop state tracking drops a toggle) — whether v1.4 recovers it awaits the full runs.
