# v1.1 release notes: tool discipline

v1 covers the output contract; tool calls were still unruly — EXT-036 fired 2 parallel calls in one turn and ate a turn-limit, proving discipline belongs server-side too. v8's approach is "render the serial section only when tools are present"; v1.1 copies it: the encoder appends `TOOL_CONTRACT` only when the request carries tools (one call per turn, exact function names, no empty-string arguments, answer directly when data suffices).

Measured (2026-12-06, 5060): EXT-036 single rerun — finishes normally in 4 turns, no more turn-limit; discipline fixed. Content off by one field (`pending []` vs `["B"]`) is a single case, not proven systematic. Full 89-question rerun: **87/89** (v1 86 + EXT-036 discipline point; residuals V2-Q022 noise + EXT-036 one-field content gap).

## Files
- `apply_v11.py`: adds `TOOL_CONTRACT` + conditional append on top of v1 (apply v1 first, or use combined).
- `check_v11.py`: two-path render check (with/without tools).

## Checked
2026-12-06 (full score 87/89 filled).

## Limits
- Same re-apply-on-upgrade constraint as v1.
- Until the `pending` case is chased down, do not read v1.1 as a "tools always correct" guarantee.
