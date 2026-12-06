# v1.2: verbatim + check-before-act (experimental, no measurable effect)

## One line

Adds two disciplines on top of v1.1 (copy identifiers verbatim; check before acting). **It is deployed on the 5060 and has run the full exam, but shows no measurable effect.** Kept as an experimental branch; not recommended as the default.

## Why it exists

After v1.1, LLM-Test-100-v2hard first run was 61/95. Triaging the 12 tool failures (temp 1.0 x 2 seeds, comparing actual arguments) gave three classes:

1. **Bench-side casing** (fixed; not a contract issue): R4T-05 and R8T-03 mocks used `ann/bo` while prompts said `Ann/Bo` — the same class as 16 earlier fixes.
2. **Model normalizes identifiers** (clause 1 targets this): R8T-03 `cart` -> `carts` (2/2 seeds), R2T-09 used id `7` instead of the name `Ann`.
3. **Model skips required checks** (clause 2 targets this): R2T-04 ordered without checking price, R8T-06 (temp1) sent without lookup, R4T-05 transferred without checking balances.

Out of contract scope (honest list): HTOL-001 hallucinated table name, R4T-01 wrong tool, R2T-06 skipping a redundant step, vision counting, code sampling noise.

## Clauses

- **Verbatim-identifier**: copy user names, SKUs, table names and any text you send or echo exactly as written in the prompt or tool result. Do not change case, singular/plural, paraphrase, or substitute an id for a name (unless the prompt says so).
- **Check-before-act**: when the prompt says "check X, then do Y", issue the check first and act only after seeing the result. Never act on a price/stock/balance you have not observed.

## Measurements (deployed, 2026-12-06)

- Deployed on 5060: `VERBATIM_CONTRACT` at line 67, conditional injection at line 233; `check_v12.py` passes both render paths after restart.
- **Same-metric ability-85**: v1.1-era 78/85 -> v1.2 79/85 (HOLD; +1 is noise).
- **Full LLM-Test-100** (2026-12-06 21:38): 68/100 (ability 55/84 + code 8/11 + speed 5/5). Of the +12 nominal gain, 3 came from bench fixes and the rest from categories the contract cannot touch.
- **Same-paper naked control** (2026-12-06 22:12, no contract): 61/100 (ability 51/84 + code 8/11 + speed 2/5). With-vs-without delta **+7**; speed 2/5 -> 5/5 is a direct format effect, but 17 items flipped to pass and 10 to fail (temp 1.0 noise), so +7 is not a clean signal.
- **All 8 target items still FAIL**: R2T-04, R2T-09, R8T-03, R8T-06, R4T-05, R6T-04, TOL-012, HTOL-010.
- Verdict: **no measurable effect**. The gain is sampling noise, not the clauses.

## Files

- `contract_v12.txt`: the two clauses.
- `apply_v12.py`: adds `VERBATIM_CONTRACT` on top of v1.1 with a conditional append (anchor assertions, stop on failure).
- `check_v12.py`: render checks with and without tools.

## Recommendation

- Not recommended as the default; v1.1 remains the recommended version.
- To roll back: restore `qwen4_encoding.py.bak-pre-v12` and restart, or re-apply v1.1's `apply_v11.py` on a clean file.
- The remaining issues (singular/plural, id-for-name, skipped steps) are model-side; system-prompt returns are diminishing. Next levers: scorer leniency, grammar constraints, or model-side changes.

## Checked

2026-12-06 (deployed and measured; verdict: experimental, no measurable effect).
