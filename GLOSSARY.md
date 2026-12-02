# Glossary — terminology & common data (English)

Standardized vocabulary used across `README.md`, `RULES.md`, `TEMPLATE.md`, `journal/`,
`feed.jsonl`, and the website. Use these exact spellings for **common data** and SEO/GEO consistency.

## Core entity

| Term | Definition |
| --- | --- |
| **AI Flight Log** | This append-only, measurement-first engineering journal. |
| **flight log** | Dated append-only record; failures first-class; raw evidence; corrections are new entries. |
| **entry** | One dated journal record `journal/entries/NNN.md` + one `feed.jsonl` line. |
| **No. NNN** | Entry number, zero-padded 3 digits, append-only, never renumbered. (`№` is not used.) |
| **anchor** | The fixed comparison line (RULES #4); `anchor: true`. |
| **non-anchor** | Experimental variant not on the anchor line; `anchor: false`. |
| **correction** | `kind: correction` entry that fixes a prior entry without changing measured numbers. |

## Hardware

| Term | Definition |
| --- | --- |
| **ASUS RTX 3060 12 GB** | NVIDIA Ampere GPU, GA106, 12 GB GDDR6, PCI ID `10de:2504`, subsystem `1043:881d`. |
| **RTX 3060 12GB** | Canonical short name. (`3060 12 GB`, `3060-12GB`.) |
| **Ampere** | GPU architecture; `sm_86`. Not Volta (`sm_70`), not Ada (`sm_89`). |
| **`sm_86`** | CUDA compute capability; engine/GEMM kernels must include `sm_86`. |
| **GA106** | Ampere die used by the RTX 3060 12 GB. |
| **170 W** | Board power limit; reason bit `0x4` = power cap. |
| **PCIe Gen3 x16** | Host link in every measurement; board/card are 4.0-capable, Gen4 untested. |
| **vBIOS `94.06.2f.00.cb`** | Card firmware as recorded. |
| **driver 616.92** | NVIDIA driver as recorded. |
| **Secure Boot off** | UEFI setting during the unlock work. |

## Software / engine

| Term | Definition |
| --- | --- |
| **Strata** | Inference engine. app **0.2.8**, engine **0.1.54**, bundled CUDA 13 runtime. |
| **engine `class`** | Number class `engine`: engine-internal timings. |
| **`STRATA_ROUTE_PRIOR`** | Routing prior; **1.5** in the fast config; an env variable, not a launch arg. |
| **MTP** | Multi-token prediction draft layer; **820 MiB** VRAM. |
| **CUDA 13** | Bundled runtime of Strata 0.1.54 on this host. |
| **Windows 10 Pro 19045** | OS used for every measurement. |

## Model

| Term | Definition |
| --- | --- |
| **Qwen3.8-Flash-Next** | MoE LLM; GSQ-RCO pack. |
| **IQ3_XXS** | Quantization; pack `iq3_xxs`; GGUF, 2 shards. |
| **42.9 GB** | Size of the expert weights as recorded. |
| **MoE** | Mixture-of-Experts; experts streamed from RAM through a VRAM cache. |
| **native context** | **262,144** tokens. |
| **MTP draft** | Speculative draft layer, **820 MiB** VRAM. |

## Runtime knobs

| Term | Definition |
| --- | --- |
| **expert cache** | VRAM cache of MoE experts; `--expert-cache auto`; **slots** + **GiB**. |
| **expert cache slot** | One cached expert slot; 2,089 at 262K with reserve 1200 (measured). |
| **expert hit rate** | % of expert accesses served from VRAM; 61.6% baseline → **91.6%** with prior 1.5. |
| **PCIe miss** | Expert read over PCIe instead of from VRAM; 6.3% → **1.0%** with prior 1.5. |
| **KV cache** | Key/value cache; `--kv q4_0` here. |
| **`--kv q4_0`** | 4-bit KV cache (anchor). |
| **`--kv-resident`** | Cells kept KV-resident; **32768**. |
| **`--expert-cache auto`** | Engine sizes the expert cache to free VRAM. |
| **`--max-context`** | **262144**. |
| **`--prefill`** | Prefill chunk; `auto` (engine picked 6,400–6,144) or fixed **7168**. |
| **`--spec` / speculative** | Speculative decoding; `--spec 4`. |
| **`--spec-min-p`** | Draft acceptance threshold; **0.70** baseline, **0.50** fast. |
| **`--vram-reserve-mib`** | VRAM reserved for non-cache; **1200** baseline, **1536** for stability, **1408** tested with prior. |
| **`--conversation-cache-mib`** | Conversation cache; **6144**. |
| **`--vision`** | Vision tower on (mmproj BF16); the config's `vision` block re-adds the flag. |

## Measurement

| Term | Definition |
| --- | --- |
| **prefill** | Prompt processing; **prefill tok/s**. |
| **decode** | Token generation; **decode tok/s**. |
| **TTFT** | Time to first token (client). |
| **`client` class** | TTFT + tok/s over HTTP streaming; includes TTFT + stream overhead; lower prefill than `engine`. |
| **`engine` class** | Engine-internal timing; not client TTFT. |
| **reused / read** | `prompt … = N reused + M read`; cached prefix vs freshly read tokens. |
| **n** | Repeats; **n=4** minimum for a conclusion; n=1 = observation. |
| **within noise** | Difference **< 3 tok/s**. |
| **`under-traffic`** | Run while agent traffic is present. |
| **warmup** | Pre-series warmup run (excluded). |
| **idle server** | No other load; required for clean n=4. |
| **GEMM** | Separate matrix-multiply harness (MSVC, CUDA 12.6, `sm_86`, cuBLAS 12.8); 4096×4096. |
| **TF/GHz** | Tensor throughput normalized by SM clock; 25.0–25.4 unlocked FP16-acc. |

## Failure

| Term | Definition |
| --- | --- |
| **failure class** | `hardware` / `driver` / `engine` / `config` / `operator` / `harness`. |
| **`hardware`** | Card/host fault or gate behavior. |
| **`driver`** | GPU driver. |
| **`engine`** | Inference engine. |
| **`config`** | Wrong settings. |
| **`operator`** | Human action error. |
| **`harness`** | Measurement-tool error. |
| **gate refusal** | UEFI cold-state check did not match the profile; nothing is written. |
| **SS0 / SS1** | Selector registers in the unlock transaction; `SS0=0x88888888`, `SS1=0x8` after RUN10. |
| **`not measured`** | Required value when not measured; never invent. |

## Units

`MiB`/`GiB` (memory; 12,288 MiB), `GB` (model size on disk), `MHz` (SM/memory clock),
`W`, `°C`, `tok/s`, `s`, `ms`, `tokens`, `GB/s`, `TF/s`, `n=`. Context `262144`. Percent `%`.
