# v1 release notes: the contract moves into the encoder

qwen4 on basalt does not read Jinja — credit to whoever made `/props` report `qwen4 encoder`, which saved us a detour. The original plan was the v8.1 route (patch the template into the pack); reading the source showed the server never looks at that Jinja (`serve/models/qwen4.py`: `Qwen4Template.render` calls the encoder directly).

So v1 has no `.jinja`. It is a 40-line Python patch: the v8 contract text (verbatim) becomes the class constant `STRICT_CONTRACT` on `Qwen4ChatEncoder`, appended after the effort system turn on every `encode()`. Restart takes effect; no engine rebuild (pure serve layer).

Measured (2026-12-06, 5060, dual-runner naked): 66/89 → **86/89**. Hand-sent client contract scores 85; server injection adds one more — right position, right score. Residuals: V2-Q022 is noise (passes on rerun), V2-Q036 is a real counting error (outside contract scope), EXT-036 goes to v1.1 (tool discipline).

## Files
- `contract.txt`: v8 text verbatim.
- `apply.py`: idempotent injection script (anchor assertions, fail-fast).
- `check.py`: render check (is the contract in the prompt).

## Checked
2026-12-06.

## Limits
- Tied to basalt main with qwen4exp (verified at main@89c9403). Re-apply on upgrade; hand-merge on offset drift.
- Historical measurement, not a standing guarantee; rerun mini-114 after pack/card changes.
