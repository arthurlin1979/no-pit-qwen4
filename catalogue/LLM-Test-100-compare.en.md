# LLM-Test-100: naked vs v1.2, per-item comparison (2026-12-06)

Same 100 rows, same params (temp 1.0, seed 42). Naked = no contract (22:12); v1.2 = all three contract layers on (21:38).
Total: naked 61/100 -> v1.2 68/100 (+7: ability +4, speed +3, code 0).

| ID | Category | Naked | v1.2 | Change | Failure cause |
|---|---|---|---|---|---|
| FMT-001 | logic/math | fail | pass | ➕ fixed | - |
| FMT-002 | exact-text | pass | pass | = pass | - |
| FMT-010 | exact-text | pass | pass | = pass | - |
| HCOD-001 | code | pass | pass | = pass | - |
| HDF-002 | exact-text | pass | pass | = pass | - |
| HDF-008 | exact-text | pass | pass | = pass | - |
| HDF-017 | exact-text | pass | fail | ➖ broke | - |
| HFMT-006 | exact-text | pass | pass | = pass | - |
| HFMT-011 | exact-text | fail | fail | = fail | - |
| HIMG-009 | vision | fail | fail | = fail | - |
| HLOG-001 | logic/math | pass | pass | = pass | - |
| HLOG-002 | logic/math | pass | pass | = pass | - |
| HLOG-003 | logic/math | pass | pass | = pass | - |
| HLOG-004 | tool | pass | pass | = pass | - |
| HLOG-005 | logic/math | pass | pass | = pass | - |
| HLOG-006 | logic/math | pass | pass | = pass | - |
| HLOG-007 | logic/math | pass | pass | = pass | - |
| HLOG-008 | logic/math | pass | pass | = pass | - |
| HLOG-009 | logic/math | pass | pass | = pass | - |
| HLOG-010 | logic/math | pass | pass | = pass | - |
| HLOG-011 | logic/math | pass | pass | = pass | - |
| HMATH-010 | logic/math | fail | fail | = fail | - |
| HOPS-004 | logic/math | fail | fail | = fail | - |
| HTOL-001 | tool | pass | fail | ➖ broke | unexpected-tool |
| HTOL-005 | logic/math | pass | fail | ➖ broke | unexpected-tool |
| HTOL-007 | tool | fail | pass | ➕ fixed | turn-limit |
| HTOL-010 | logic/math | fail | fail | = fail | bad-args |
| HTOL-011 | tool | pass | pass | = pass | - |
| HTOL-014 | tool | fail | fail | = fail | bad-args |
| IMG-006 | vision | fail | fail | = fail | - |
| IMG-008 | vision | pass | pass | = pass | - |
| LOG-003 | logic/math | fail | fail | = fail | - |
| R2C-01 | code | fail | fail | = fail | - |
| R2C-02 | code | pass | fail | ➖ broke | - |
| R2C-03 | code | fail | pass | ➕ fixed | - |
| R2C-04 | code | pass | pass | = pass | - |
| R2I-03 | vision | pass | pass | = pass | - |
| R2L-01 | logic/math | pass | pass | = pass | - |
| R2L-02 | logic/math | pass | pass | = pass | - |
| R2L-05 | logic/math | pass | fail | ➖ broke | - |
| R2L-08 | logic/math | pass | pass | = pass | - |
| R2T-01 | tool | fail | pass | ➕ fixed | turn-limit |
| R2T-04 | tool | fail | fail | = fail | turn-limit |
| R2T-08 | tool | pass | pass | = pass | - |
| R2T-09 | tool | fail | fail | = fail | bad-args |
| R2T-10 | tool | fail | pass | ➕ fixed | unexpected-tool |
| R2T-12 | tool | fail | fail | = fail | turn-limit |
| R3F-01 | exact-text | pass | pass | = pass | - |
| R3F-03 | exact-text | pass | pass | = pass | - |
| R3F-04 | exact-text | pass | fail | ➖ broke | - |
| R3L-01 | logic/math | pass | pass | = pass | - |
| R3L-03 | logic/math | pass | pass | = pass | - |
| R3M-03 | logic/math | pass | pass | = pass | - |
| R3T-02 | tool | fail | pass | ➕ fixed | turn-limit |
| R3T-04 | tool | pass | fail | ➖ broke | - |
| R4T-01 | tool | fail | fail | = fail | turn-limit |
| R4T-03 | logic/math | fail | pass | ➕ fixed | turn-limit |
| R4T-04 | tool | fail | fail | = fail | turn-limit |
| R4T-05 | tool | fail | fail | = fail | unexpected-tool |
| R4T-08 | tool | fail | pass | ➕ fixed | turn-limit |
| R5C-01 | code | pass | pass | = pass | - |
| R5C-02 | code | pass | pass | = pass | - |
| R5L-01 | logic/math | pass | fail | ➖ broke | - |
| R5T-05 | tool | fail | fail | = fail | turn-limit |
| R6I-01 | vision | pass | fail | ➖ broke | - |
| R6L-01 | logic/math | pass | pass | = pass | - |
| R6M-04 | logic/math | pass | pass | = pass | - |
| R6T-04 | tool | fail | pass | ➕ fixed | turn-limit |
| R7C-01 | code | pass | pass | = pass | - |
| R7C-02 | code | pass | pass | = pass | - |
| R7F-01 | exact-text | pass | pass | = pass | - |
| R7T-05 | tool | fail | pass | ➕ fixed | turn-limit |
| R7T-06 | tool | pass | pass | = pass | - |
| R7T-08 | tool | fail | pass | ➕ fixed | turn-limit |
| R8T-01 | tool | pass | pass | = pass | - |
| R8T-03 | tool | fail | fail | = fail | turn-limit |
| R8T-05 | tool | pass | pass | = pass | - |
| R8T-06 | tool | fail | pass | ➕ fixed | bad-args |
| R8T-07 | tool | fail | fail | = fail | turn-limit |
| R8T-08 | tool | fail | pass | ➕ fixed | turn-limit |
| R8T-09 | tool | fail | fail | = fail | turn-limit |
| R9C-01 | code | pass | pass | = pass | - |
| R9C-02 | code | fail | fail | = fail | - |
| R9F-01 | tool | pass | pass | = pass | - |
| R9I-01 | vision | fail | fail | = fail | - |
| R9L-01 | tool | pass | pass | = pass | - |
| R9M-01 | logic/math | pass | pass | = pass | - |
| R9T-01 | logic/math | pass | pass | = pass | - |
| R9T-02 | tool | pass | fail | ➖ broke | - |
| R9T-03 | tool | pass | pass | = pass | - |
| R9T-04 | tool | pass | pass | = pass | - |
| R9T-05 | tool | pass | pass | = pass | - |
| R9T-06 | tool | pass | pass | = pass | - |
| SPD-128000 | 速度 | fail | pass | ➕ fixed | - |
| SPD-160000 | 速度 | fail | pass | ➕ fixed | - |
| SPD-192000 | 速度 | pass | pass | = pass | - |
| SPD-32000 | 速度 | fail | pass | ➕ fixed | - |
| SPD-64000 | 速度 | pass | pass | = pass | - |
| TOL-011 | tool | fail | pass | ➕ fixed | turn-limit |
| TOL-012 | logic/math | fail | fail | = fail | unexpected-tool |

## Reading

- 17 flipped to pass, 10 flipped to fail (temp 1.0 noise), so +7 is not a clean signal.
- Speed 2/5 -> 5/5 is a direct format effect.
- Conclusion: the contract buys format compliance, not reasoning.
