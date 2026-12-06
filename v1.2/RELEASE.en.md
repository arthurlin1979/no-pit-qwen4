# v1.2 release notes: verbatim + check-before-act (official since 2026-12-07)

## One line

Adds two disciplines on top of v1.1 (copy identifiers verbatim; check before acting). **Official since 2026-12-07** (v1 + v1.1 + v1.2 is the current default). Behavioral gains are forward-looking, split out below.

## Why it exists

After v1.1, LLM-Test-100-v2hard first run was 61/95. Triaging the 12 tool failures (temp 1.0 x 2 seeds, comparing actual arguments) gave three classes:

1. **Bench-side casing** (fixed; not a contract issue): R4T-05 and R8T-03 mocks used `ann/bo` while prompts said `Ann/Bo` — the same class as 16 earlier fixes.
2. **Model normalizes identifiers** (clause 1 targets this): R8T-03 `cart` -> `carts` (2/2 seeds), R2T-09 used id `7` instead of the name `Ann`.
3. **Model skips required checks** (clause 2 targets this): R2T-04 ordered without checking price, R8T-06 (temp1) sent without lookup, R4T-05 transferred without checking balances.

Out of contract scope (honest list): HTOL-001 hallucinated table name, R4T-01 wrong tool, R2T-06 skipping a redundant step, vision counting, code sampling noise.

## Clauses

- **Verbatim-identifier**: copy user names, SKUs, table names and any text you send or echo exactly as written in the prompt or tool result. Do not change case, singular/plural, paraphrase, or substitute an id for a name (unless the prompt says so).
- **Check-before-act**: when the prompt says "check X, then do Y", issue the check first and act only after seeing the result. Never act on a price/stock/balance you have not observed.

## Validated (may claim)

- Safe to deploy: anchor assertions passed first try; `check_v12.py` passes both render paths after restart; raw-JSON naked probe normal; canonical ability-89 same-metric 78/85 -> 79/85 (no drop, rollback line not reached).
- No format regressions: LLM-Test-100 speed 5/5; format items flipped to pass; v1/v1.1 fence and single-call discipline fully retained.
- Full comparison: same-paper naked 61/100 vs v1.2 68/100; per-item table in `catalogue/LLM-Test-100-compare.md`.

## Forward-looking (unverified, no efficacy claimed)

- All 8 target items (R2T-04, R2T-09, R8T-03, R8T-06, R4T-05, R6T-04, TOL-012, HTOL-010) still fail at pass@1.
- Hypothesis: under a pass@3 metric, or future models / longer thinking, the two clauses may converge these errors. Current evidence: zero; listed as pending validation only.
- If falsified (no difference under multi-round pass@3), demote the two clauses back to experimental or remove them; v1/v1.1 unaffected.

## Files

- `contract_v12.txt`: the two clauses.
- `apply_v12.py`: adds `VERBATIM_CONTRACT` on top of v1.1 with a conditional append (anchor assertions, stop on failure).
- `check_v12.py`: render checks with and without tools.

## Recommendation

- v1.2 is the current default; new deployments take v1 + v1.1 + v1.2.
- To roll back: restore `qwen4_encoding.py.bak-pre-v12` and restart, or re-apply v1.1's `apply_v11.py` on a clean file.

## Checked

2026-12-07 (promoted; behavioral gains listed as forward-looking).
