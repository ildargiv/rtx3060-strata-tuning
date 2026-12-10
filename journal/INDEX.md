# Compact index

One line per entry. Full prose: [`README.md`](README.md). Machine feed: [`feed.jsonl`](feed.jsonl).
Append-only; corrections are new entries (see [No. 008](entries/008.md)). Primary anchor:
[`../README.md#anchor-configuration`](../README.md#anchor-configuration). Tracks:
[Strata/Qwen3.8](../README.md#model-tracks) ? [Basalt/Qwen4-35B-A3B](../README.md#model-tracks).

| No. | Date | Kind | Anchor | Engine | Summary |
| --- | --- | --- | --- | --- | --- |
| [001](entries/001.md) | 2026-10-31 | mixed | true | 0.1.54 (app 0.2.8) | 131K baseline: 692.3 prefill / 47.8 decode tok/s; SSE decode 103.3 / 128.6 was wrong. |
| [002](entries/002.md) | 2026-10-31 | neutral | true | 0.1.54 | 262K: 617.1 prefill, ~44.2 decode; smaller expert cache; cause not isolated. |
| [003](entries/003.md) | 2026-10-31 | mixed | true | 0.1.54 | Route prior 1.5: decode 44.2 → 61.0; hit 61.6% → 91.6%; PCIe miss 6.3% → 1.0%. |
| [004](entries/004.md) | 2026-10-31 | mixed | true | 0.1.54 | `--prefill 7168`: +6.8% / +4.3% long-prompt prefill; decode not attributed. |
| [005](entries/005.md) | 2026-10-31 | neutral | true | 0.1.54 | Measurement and operator failures; engine log is the source of truth. |
| [006](entries/006.md) | 2026-10-31 | mixed | false | pre-boot (GA106) | UEFI in-RAM unlock: preflight, transaction #1, gate refusals, RUN10 success (volatile). |
| [007](entries/007.md) | 2026-10-31 | mixed | false | 0.1.54 (RUN10) | Unlocked GEMM 48.66–48.77 TF/s; Strata prefill +6.8–8.9%; decode noise. |
| [008](entries/008.md) | 2026-12-02 | correction | false | n/a | Corrects 002 slot attribution and 004 prefill cell; no number changed. |
| [009](entries/009.md) | 2026-12-04 | mixed | false | Basalt 0.6.2 (sm_86) | Qwen4-35B-A3B Q4_K_M on 1x3060: 43.9-51.9 decode, 1177/2165 prefill tok/s; 39% VRAM / 61% RAM / 0% SSD; MTP built, not measured. |
| [010](entries/010.md) | 2026-12-04 | mixed | false | Basalt 0.6.2 (sm_86) | MTP spec sweep: spec 2 best (56.1 / 83.6 / 61.3 tok/s); spec 4 hurts conv (32.3); pp16384 2183. |
| [011](entries/011.md) | 2026-12-08 | mixed | false | llama.cpp b13054 | GSQ-RCO IQ3_S on 1x3060 (64GB, -ngl 32, MTP): 7.47 / 10.14 / 5.86 tok/s wall-clock; Basalt cannot run mixed-IQ GGUF. |
| [012](entries/012.md) | 2026-12-11 | mixed | false | nv-uefi-unlocker v2.2.1 | GA106 tensor unlock confirmed (Linux, Boot0004): FP16 46.69 / BF16 47.94 / TF32 23.60 / FP32-ctl 9.30 TFLOPS (n=1, no locked baseline). |
