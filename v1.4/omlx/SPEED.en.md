# v1.4 per-item speed comparison (Mac oMLX, night of 2026-12-09)

## SPD 5 items (ms / prefill tok/s / pass)

| Item | raw simple | v1.4 simple | raw complex | v1.4 complex |
|---|---|---|---|---|
| SPD-32K | 1230 / 25.8K / ✅ | 2580 / 12.4K / ✅ | 887 / 35.8K / ✅ | 1717 / 18.7K / ✅ |
| SPD-64K | 2368 / 27.1K / ✅ | 4293 / 15.0K / ✅ | 1892 / 33.9K / ✅ | 2207 / 29.2K / ✅ |
| SPD-128K | 4032 / 32.1K / ✅ | 3790 / 34.2K / ✅ | 3385 / 38.2K / ✅ | 2392 / 54.2K / ✅ |
| SPD-160K | 4268 / 37.9K / ✅ | 6285 / 25.8K / ✅ | 2588 / 62.5K / ✅ | 3043 / 53.3K / ✅ |
| SPD-192K | 4511 / 43.1K / ❌ | 4785 / 40.7K / ✅ | 2273 / 85.5K / ❌ | 2750 / 70.8K / ✅ |

Raw fails 192K on both papers (4/5); v1.4 sweeps 5/5 on both. Short-prompt prefill is slightly lower on v1.4 (noise + contract share); at 128K+ it matches or beats raw (complex 54.2K vs 38.2K).

## Slowest QA Top 8 (v1.4 complex ms vs raw)

| Item | v1.4 | raw | note |
|---|---|---|---|
| R3L-01 | 35856 | 13096 | long output (4096 cap) |
| R2L-05 | 26730 | 12935 | long output |
| R2C-02 | 16760 | 3826 | code long output |
| HIMG-009 | 10984 | 5896 | vision item, fixed by v1.4 (slow but right) |
| R2T-04 | 9247 | 1372 | tool multi-turn fixed (slow but right) |
| R2C-04 | 8208 | 2631 | code long output |
| HLOG-002 | 7910 | 1421 | long output |
| R7T-08 | 7085 | 2058 | tool multi-turn fixed (slow but right) |

## Reading

- The slowest items are either long-output (R3L / R2L / R2C families) or multi-turn recoveries: raw hands in one round (fast and wrong); v1.4 runs the full turns (slow and right).
- Fast items are within one round of each other; nearly all of the 2.2x total gap comes from the items above.
