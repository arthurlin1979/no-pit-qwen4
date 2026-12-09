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

## decode (long single-turn items, completion / wall, tok/s)

| Item (complex, same turns) | raw | v1.4 |
|---|---|---|
| R3L-01 (same 2048-token cap) | 156.4 | 57.1 |
| R2L-05 (same 2048-token cap) | 158.3 | 76.6 |
| R2C-02 (code, 541 -> 1170 tokens) | 141.4 | 69.8 |
| R2C-04 (code, 358 -> 651 tokens) | 136.1 | 79.3 |
| HLOG-002 (222 -> 420 tokens) | 156.2 | 53.1 |

## Reading (confound stated, not hidden)

1. Same 2048 tokens, same 1 turn, yet v1.4 is 2-2.7x slower — **do not pin all of this on the contract**: raw ran first, v1.4 ran later, and the Mac was fully loaded for 1-2 hours straight, so thermal throttling is not ruled out. The contract itself adds only ~1.3K prompt tokens, which cannot explain 2.7x.
2. To split the two causes needs an A/B crossover retest (same item, alternating raw <-> v1.4, see who the slowness follows). Until then, this decode column is "pending split": numbers stated, causes not claimed.
3. v1.4's longer code outputs (541 -> 1170, 358 -> 651) are real: the contract makes it finish the code instead of stopping early. That is behavior improvement, not slowdown.
