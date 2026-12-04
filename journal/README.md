# Flight log

Index of dated entries for the RTX 3060 12 GB flight log. This journal is **multi-model**: each
entry belongs to a model/engine track (see [`../README.md#model-tracks`](../README.md#model-tracks)).
**Language policy:** English-only (US); quoted engine output is verbatim; raw logs may contain
original-language fragments preserved as evidence. **Append-only** ? corrections are new `correction`
entries, see [`../RULES.md`](../RULES.md). Primary anchor: see
[`../README.md`](../README.md#anchor-configuration).

**Machine feed:** [`feed.jsonl`](feed.jsonl) (schema in `RULES.md` #7). **Compact index:**
[`INDEX.md`](INDEX.md). **Raw runs:** [`../results/`](../results/). **Evidence:**
[`../evidence/`](../evidence/). **Terminology:** [`../GLOSSARY.md`](../GLOSSARY.md).

| No. | Date | Engine | Kind / class | Anchor | Summary (EN) |
| --- | --- | --- | --- | --- | --- |
| [001](entries/001.md) | 2026-10-31 | 0.1.54 (app 0.2.8) | mixed / baseline + harness | yes | Starting point at 131K: prefill 692.3 tok/s @ 7,063 t, decode 47.8 tok/s; the early SSE benchmark wrongly reported 103.3 / 128.6 tok/s. |
| [002](entries/002.md) | 2026-10-31 | 0.1.54 | neutral / config + engine | yes | 262K context enabled: prefill 617.1 tok/s @ 7,063 t, decode dropped to ~44.2 tok/s (44.4–46.0 in other runs); expert cache shrank (2,232 → 1,887 slots in the compared runs); cause not isolated. Corrected by 008. |
| [003](entries/003.md) | 2026-10-31 | 0.1.54 | mixed / tuning + config + operator | yes | `STRATA_ROUTE_PRIOR=1.5` raised decode 44.2 → 61.0 tok/s (code 63.1), hit 61.6% → 91.6%, PCIe misses 6.3% → 1.0%; `--spec-min-p` and the reserve attribution gave no real gain. |
| [004](entries/004.md) | 2026-10-31 | 0.1.54 | mixed / tuning + harness | yes | Fixed `--prefill 7168`: long-prompt prefill +6.8% (34.8k) and +4.3% (138.9k); decode movement under traffic not attributed. One table cell corrected by 008. |
| [005](entries/005.md) | 2026-10-31 | 0.1.54 | neutral / harness + operator + methodology | yes | Methodology corrections: engine-log timing instead of SSE, nonce prompts, restart/port/`n_ctx` checks, the vision block, and `under-traffic` decode treated as noise. |
| [006](entries/006.md) | 2026-10-31 | pre-boot (GA106) | mixed / hardware + unlock | no | Preflight passed; transaction #1 completed but the state did not survive later boots; SS0 bit-30 gate variance; RUN10 completed with `SS0=0x88888888` / `SS1=0x8` after FLR (volatile). |
| [007](entries/007.md) | 2026-10-31 | 0.1.54 (RUN10) | mixed / hardware + harness | no | Unlocked GEMM 48.66 / 48.64 / 48.77 TF/s FP16-acc (25.0–25.4 TF/GHz, power-capped); Strata prefill +6.8–8.9% vs the locked baseline; decode within noise; memory OC overlapped the large sizes. |
| [008](entries/008.md) | 2026-12-02 | n/a (correction) | correction / harness + operator | no | Correction to 002 and 004: the 262K expert-cache slot attribution and one 4,392-token prefill cell; no measured number changed. |
| [009](entries/009.md) | 2026-12-04 | Basalt 0.6.2 (sm_86 fork) | mixed / engine + bench | no | Qwen4-35B-A3B Q4_K_M on 1x RTX 3060 (32GB RAM, no AVX-512): decode 43.9 conv / 51.9 struct / 51.5 prose tok/s, prefill 1176.6 @ 4191 t / 2165 @ 16676 t; experts 39% VRAM / 61% RAM / 0% SSD; 32K prefill hit RAM guard; MTP built, not measured (n=1). |
| [010](entries/010.md) | 2026-12-04 | Basalt 0.6.2 (sm_86 fork) | mixed / engine + bench + tuning | no | MTP spec sweep (n=1): spec 2 sweet spot 56.1 conv / 83.6 struct / 61.3 prose tok/s, pp16384 2183; spec 4 over-drafts conv (32.3). |

**Headline:** `STRATA_ROUTE_PRIOR=1.5` lifted decode **44.2 → 61.0 tok/s** (+38%) on the locked
card, with expert hit **61.6% → 91.6%** and PCIe misses **6.3% → 1.0%**. See
[`../README.md`](../README.md#headline-results).

**Corrections:** [008](entries/008.md) corrects [002](entries/002.md) and [004](entries/004.md)
without changing any measured number. Entries are never renumbered.
