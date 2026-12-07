# v1.3: one contract, two backends (basalt + strata)

## One line

v1.3 adds no new contract text. It makes **the same contract work on two engines**:
- **basalt**: unchanged, still the encoder injection from v1 / v1.1 / v1.2.
- **strata**: new Jinja-template injection (the point of this release), because Strata reads the template, not the encoder.

## Why a strata branch

On basalt, qwen4 renders through `serve/models/qwen4_encoding.py`; a Jinja template is never read, so v1–v1.2 are Python patches.
Strata is the opposite: `serve/qwen4_dialect.py` states "the template is … chat_template.jinja", so it renders Jinja.

Measured: with the v1.2 encoder patch still applied on basalt but **no contract on Strata**, the same uncensored model scored **57/100** on the 100-item paper, with **22 failures being `turn-limit` (multiple tool calls in one turn)** — exactly what TOOL_CONTRACT fixes.

## The strata injection point

Qwen4's template, line 120 (the start of every prompt):

```jinja
{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.' -}}
{%- if tools -%}
```

v1.3 changes it to:

```jinja
{{- '<|im_start|>system\n' + 'Reasoning effort is set to ' + effort + '.'
    + '\n\n' + NPQ4_CONTRACT
    + (('\n\n' + NPQ4_TOOL_CONTRACT) if tools else '') -}}
```

- The contract is always injected (equivalent to v1's STRICT_CONTRACT).
- The tool clause is injected only when the request carries tools (equivalent to v1.1's conditional append).
- Pure Jinja: no Python change, no engine rebuild, effective on restart.

## Files

| File | Purpose |
|---|---|
| `strata/apply_v13_strata.py` | patches the template (writes `*.npq4.jinja` by default; `--in-place` to overwrite) |
| `strata/check_v13_strata.py` | render check (6 assertions: system header first, contract present, tool clause conditional) |
| `strata/contract_v13.txt` | the output contract (same text as v1) |
| `strata/tool_v13.txt` | the tool discipline text (same as v1.1) |

The basalt side keeps using `v1/apply.py` + `v1.1/apply_v11.py` + `v1.2/apply_v12.py`; this release does not duplicate them.

## Usage (strata)

```bash
# 1. copy the tokenizer (never touch the official pack)
cp -r MODEL/strata/tokenizer MODEL/strata/tokenizer-npq4

# 2. patch
python3 apply_v13_strata.py --template MODEL/strata/tokenizer-npq4/chat_template.jinja --in-place

# 3. verify (all 6 must PASS)
python3 check_v13_strata.py MODEL/strata/tokenizer-npq4/chat_template.jinja

# 4. point the run config's "tokenizer" at tokenizer-npq4 and restart serve
```

## Measurements

- Template render check: 6/6 PASS.
- Score: pending (run the same 100-item paper after deployment, compare with 57/100).

## Known limits

- Covers Qwen4's Jinja template only; other families have different templates — do not reuse blindly.
- If a pack update replaces the template, re-apply (the check script catches it).
- Strata's `{%- generation -%}` is a HuggingFace extension; the check script strips it before rendering.

## Checked

2026-12-07.
