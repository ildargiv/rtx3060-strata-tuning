# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86)

Measured on 2026-10-31 by **ildargiv**, ongoing. First card in the fleet line:
**this one** → [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) →
[ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) →
[ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb).

This repo is a **flight log**, not a one-shot benchmark: dated entries, append-only, and a failed
measurement is a first-class entry with the same rank as a passing one. Rules:
[`RULES.md`](RULES.md), template: [`TEMPLATE.md`](TEMPLATE.md),
index + machine-readable feed: [`journal/README.md`](journal/README.md) /
[`journal/feed.jsonl`](journal/feed.jsonl).

Anchor line (comparable over time): RTX 3060 12 GB + Qwen3.8-Flash-Next IQ3_XXS + 262 144 context +
`--kv q4_0 --kv-resident 32768`, Strata 0.1.54 (Windows). Fast config adds
`STRATA_ROUTE_PRIOR=1.5` (documented quality risk on long agentic runs — tracked separately).

![Strata Monitor](assets/strata-monitor.png)

*Monitor page of the server itself (31 Oct 2026, 262K config, unlocked, real agent traffic): hit rate
92.0%, VRAM 10.9/12 GB, 2,096 experts resident, 168 W / 170 W, 73 °C, idle link Gen3 x16.*

## Hardware and software

- GPU: ASUS GeForce RTX 3060 12 GB, GA106, PCI ID `10de:2504`, subsystem `1043:881d`, vBIOS
  `94.06.2f.00.cb`, 170 W limit. Driver 616.92. All measurements on Gen3 x16 (board/card are
  4.0-capable — untested here). Under decode: ~1935 MHz, 133–135 W, 57 °C, 99% util (no throttling).
- CPU: AMD Ryzen 7 5700G, 8c/16t (Zen 3, iGPU drives display). RAM 2×32 GB Patriot 3200 C16,
  **running at 3000 MT/s** (DOCP off).
- Storage: model files on a local SSD. OS: Windows 10 Pro 19045, Secure Boot off.
- Strata: app 0.2.8, engine **0.1.54**, bundled CUDA 13 runtime. PCIe probe: 13.4 GB/s host→device.
  CPU expert pool: 7 workers on 8 physical cores, ~68–74 µs per missed expert.

## Model and configuration

Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS**, 42.9 GB of experts, MTP draft layer (820 MiB VRAM), context
262 144, `--kv q4_0 --kv-resident 32768`, `--expert-cache auto`, `--spec 4`, vision on (mmproj BF16),
conversation cache 6 GiB.

Configs: [`configs/strata-agent.json`](configs/strata-agent.json),
[`configs/strata-fast.json`](configs/strata-fast.json). Scripts: [`scripts/`](scripts/).
Raw runs: [`results/raw/`](results/raw/), GEMM: [`results/raw/gemm/`](results/raw/gemm/),
methodology failures: [`results/methodology-failures/`](results/methodology-failures/),
unlock evidence: [`evidence/asus3060/`](evidence/asus3060/).

## Method

- **Engine timings** (class `engine`) are the source of truth: decode/prefill parsed from the log line
  `prompt ... = 0 reused + ... read ... (X tok/s), ... generated ... (Y tok/s)` — not from the HTTP
  stream (early SSE-based measurements were wrong; kept in `results/methodology-failures/`).
- Unique nonce per prompt (`0 reused` verified), warm-up discarded. GPU sampled with `nvidia-smi`
  during runs. GEMM via rebuilt harness (MSVC, CUDA 12.6 nvcc, `-arch=sm_86`, cuBLAS 12.8) with
  Strata stopped.
- **Noise/caveats:** decode differences <3 tok/s treated as noise without ≥4 idle repetitions; many
  sweeps ran `under-traffic` (agent using the same server), so decode comparisons are observational.

## Results (index)

| Date | Entry | What |
| --- | --- | --- |
| 2026-10-31 | [001](journal/entries/001.md) | Baseline 131K: 692 tok/s prefill, 47.8 tok/s decode; SSE benchmark corrected |
| 2026-10-31 | [002](journal/entries/002.md) | 262K enabled: decode drops to ~44.2 tok/s, expert cache shrinks (unexplained) |
| 2026-10-31 | [003](journal/entries/003.md) | `STRATA_ROUTE_PRIOR=1.5`: 44.2 → 61.0 tok/s decode, hit 61.6% → 91.6% |
| 2026-10-31 | [004](journal/entries/004.md) | `--prefill 7168`: long-prompt prefill +6.8% / +4.3% |
| 2026-10-31 | [005](journal/entries/005.md) | Methodology failures and fixes (log timing, port race, vision block, noise) |
| 2026-10-31 | [006](journal/entries/006.md) | Pre-boot unlock (GA106): preflight, RUN10 success, gate/refusal analysis (volatile) |
| 2026-10-31 | [007](journal/entries/007.md) | GEMM ~48.7 TF/s unlocked; Strata prefill +7–9%, decode within noise |

## Highlights

**Tuning (engine, locked card):**

| Config (262K) | Decode tok/s | Prefill tok/s (7k) | Expert hit | PCIe misses |
| --- | ---: | ---: | ---: | ---: |
| 131K starting point (pcie-frac 0.35, min-p 0.70) | 47.8 | 692 | — | — |
| 262K, same settings | 44.2 | 617 | — | — |
| + `--spec-min-p 0.5` | 44.0 | 618 | — | — |
| **+ `STRATA_ROUTE_PRIOR=1.5`** | **61.0** (code 63.1) | 619 | **91.6%** | **1.0%** |
| fast, `--vram-reserve-mib 1408` | 58.6 | 611 | — | — |

Sweep (fast config, `--prefill 7168`, 2 reps, nonce): prefill **684.7 / 668.7 tok/s** at 34.8k / 138.9k;
decode medians 62.7 / 57.8 tok/s (under-traffic, noisy).

**Unlock (RUN10, volatile in-RAM state):** tensor GEMM at full GA106 rate — **48.66 / 48.64 / 48.77 TF/s**
FP16-acc (131 W, 25.0–25.4 TF/GHz, 170 W cap binding). Strata prefill vs locked baseline: **+6.8 / +8.9 / +8.7 / +7.6%**
across sweep sizes (two largest partially overlapped a memory OC to 7464 MHz). Decode movement treated
as noise; under load the card sat at ~167 W / 170 W, so decode remained CPU/RAM-expert-bound.

**Quality note:** `STRATA_ROUTE_PRIOR=1.5` is documented by Strata with risk of repetition and weaker
long agentic runs — not evaluated here.

## Open questions / next steps

- Locked-state GEMM baseline for this exact card (at next full power-off) — unlock state is volatile.
- Decode 80–90 tok/s observed under Linux (unlocked) but unlogged — not a measured result.
- PCIe Gen4 test (board/card capable; all runs here on Gen3 x16) and re-probe.
- Idle sweeps with ≥4 repetitions per size; `--kv int8` vs `q4_0`; DOCP to 3200 MT/s.
- Quality check of `STRATA_ROUTE_PRIOR=1.5` on long agentic tasks.

## Кратко по-русски

RTX 3060 12 GB (GA106, 170 Вт) + Ryzen 7 5700G + 64 ГБ (3000 MT/s) + Windows 10, Strata 0.1.54,
Qwen3.8-Flash-Next IQ3_XXS, контекст 262K (`kv q4_0`). Главный результат тюнинга: `STRATA_ROUTE_PRIOR=1.5`
поднял decode **44,2 → 61,0 tok/s** (hit 61,6% → 91,6%, промахи PCIe 6,3% → 1,0%); `--prefill 7168`
дал **+6,8% / +4,3%** prefill на 35K/139K. Разблокировка (in-RAM, волатильная, RUN10) вывела тензорный
GEMM на потолок GA106 (~48,7 TF/s FP16-acc) и дала **+7–9%** prefill в Strata; decode остался в шуму и
упирается в CPU/RAM и лимит 170 Вт. Качество prior 1.5 не проверялось. Подробности — в записях журнала
(`journal/`), сырые данные — в `results/`, логи разблокировки — в `evidence/`.
