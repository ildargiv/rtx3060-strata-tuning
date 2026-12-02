# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS on Strata

> **An open, append-only flight log of LLM inference on a 12 GB consumer GPU.**
> Dated, measurement-first benchmarks of **Qwen3.8-Flash-Next IQ3_XXS** — a 42.9 GB Mixture-of-Experts
> model with an expert cache in VRAM — running on the **Strata** inference engine on Windows.
> Every number links to raw evidence. Failures are first-class entries. MIT licensed.

**Short answer:** a 12 GB ASUS RTX 3060 (GA106, `sm_86`, 170 W) runs Qwen3.8-Flash-Next IQ3_XXS at
the full **262,144-token** context with `--kv q4_0 --kv-resident 32768`. Decode lands at **44.2 tok/s**
at 262K and **47.8 tok/s** at 131K; the single biggest tuning win was `STRATA_ROUTE_PRIOR=1.5`,
which lifted decode **44.2 → 61.0 tok/s** (+38%) by raising the expert-cache hit rate **61.6% → 91.6%**
and cutting PCIe misses **6.3% → 1.0%**. A fixed `--prefill 7168` added **+6.8% / +4.3%** prefill on
long prompts. A volatile in-RAM unlock took tensor GEMM to the full GA106 rate
(**48.66 / 48.64 / 48.77 TF/s** FP16-acc) and gave **+6.8–8.9%** Strata prefill, while decode stayed
within noise and remained CPU/RAM-expert-bound.

- **What:** flight log, not a one-shot benchmark — dated entries, append-only, raw results + logs + configs.
- **Anchor line (comparable over time):** one ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 context · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows).
- **Rules:** [`RULES.md`](RULES.md) · **Entry template:** [`TEMPLATE.md`](TEMPLATE.md) · **Terminology:** [`GLOSSARY.md`](GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Index + machine-readable feed:** [`journal/README.md`](journal/README.md) · [`journal/feed.jsonl`](journal/feed.jsonl)
- **Proven settings:** [`WORKING.md`](WORKING.md) · **Dead ends:** [`DEAD-ENDS.md`](DEAD-ENDS.md)
- **Maintainer:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **License:** [MIT](LICENSE)
- **Language:** English (US). Numbers are standardized; units are explicit. Original-language fragments in raw logs are preserved verbatim as evidence.

**Last updated:** 2026-12-02 · **Last journal entry:** [008](journal/entries/008.md) (2026-12-02, correction) · **Started:** 2026-10-31 · **Entries:** 8 · **Last correction:** [008](journal/entries/008.md)

---

## Table of contents

- [What this is](#what-this-is)
- [TL;DR — key findings](#tldr--key-findings)
- [Hardware and software](#hardware-and-software)
- [Model and configuration](#model-and-configuration)
- [Method](#method)
- [Anchor configuration](#anchor-configuration)
- [Results index](#results-index)
- [Headline results](#headline-results)
- [Unlock (non-anchor)](#unlock-non-anchor)
- [Fleet lineage](#fleet-lineage)
- [Repository layout](#repository-layout)
- [Frequently asked questions](#frequently-asked-questions)
- [Contributing / adding an entry](#contributing--adding-an-entry)
- [Machine-readable data](#machine-readable-data)
- [Citation](#citation)
- [License](#license)

---

## What this is

`rtx3060-strata-tuning` is a **measurement-first engineering journal** for running a large
**Mixture-of-Experts (MoE)** language model on a **single 12 GB consumer GPU** — the ASUS GeForce
RTX 3060 12 GB, Ampere GA106, compute capability `sm_86`.

The model does not fit in VRAM: 42.9 GB of experts are streamed from system RAM through a VRAM
**expert cache**, with the KV cache partly resident. The interesting questions are therefore not
"does it fit?" but *which knob actually moves throughput*, *how large the cache can be at a given
context*, and *what the card's tensor ceiling looks like once the artificial half-rate path is gone*.

This repo answers with a **flight log**: dated, append-only entries; a fixed anchor line for
comparability; two clearly separated classes of numbers; raw artifacts; and a machine-readable feed.
A **failed measurement is a first-class entry** with the same rank as a passing one.

It is **not** a marketing benchmark, a leaderboard, or a one-shot test. It is a running record of
what was tried, what worked, what failed, why, and how to reproduce it.

---

## TL;DR — key findings

1. **12 GB holds a 42.9 GB MoE model at 262K.** Qwen3.8-Flash-Next IQ3_XXS streams from RAM;
   VRAM is spent on a ~2.1K-slot expert cache, KV streaming, attention weights, and the MTP drafter.
   Full **262,144** context works. ([001](journal/entries/001.md), [002](journal/entries/002.md)).
2. **Routing, not speculation, was the bottleneck.** `STRATA_ROUTE_PRIOR=1.5` raised decode
   **44.2 → 61.0 tok/s** (+38%), expert hit **61.6% → 91.6%**, PCIe misses **6.3% → 1.0%**
   ([003](journal/entries/003.md)).
3. **A fixed prefill chunk helps long prompts.** `--prefill 7168` instead of auto: **+6.8%** at
   34.8k and **+4.3%** at 138.9k prompt tokens; short prompts within noise ([004](journal/entries/004.md)).
4. **The engine log is the only source of truth.** An early SSE-based harness reported
   **103.3 / 128.6 tok/s** where the engine logged **47.8 / 45.5**; the wrong files are kept on
   purpose ([005](journal/entries/005.md), `results/methodology-failures/`).
5. **The unlock is real but volatile.** The in-RAM UEFI transaction reached the full GA106 tensor
   rate — **48.66 / 48.64 / 48.77 TF/s** FP16-acc — but the state does not survive power-off
   ([006](journal/entries/006.md), [007](journal/entries/007.md)).
6. **Unlocked silicon buys prefill, not decode.** Strata prefill rose **+6.8 / +8.9 / +8.7 / +7.6%**
   against the locked baseline; decode movement was inside noise and the card sat at ~167 W of 170 W
   under decode load ([007](journal/entries/007.md)).
7. **Two kinds of numbers are never mixed.** `engine` (engine's own timings) vs `client` (TTFT +
   tok/s over HTTP at the client). See [Method](#method).

---

## Hardware and software

| Component | Detail (as recorded) |
| --- | --- |
| **GPU** | ASUS GeForce **RTX 3060 12 GB**, GA106, PCI ID `10de:2504`, subsystem `1043:881d`, vBIOS `94.06.2f.00.cb`, **170 W** limit, driver **616.92**. |
| **PCIe link** | **Gen3 x16** in every measurement (board and card are 4.0-capable; Gen4 not tested here). Engine probe: **13.4 GB/s** host→device. |
| **Clocks under decode** | ~**1935 MHz**, **133–135 W**, **57 °C**, 99% util — no throttling. |
| **CPU** | AMD **Ryzen 7 5700G**, 8c/16t (Zen 3, iGPU drives the display). CPU expert pool: **7 workers on 8 physical cores**, ~**68–74 µs** per missed expert. |
| **RAM** | 2×32 GB Patriot 3200 C16, **running at 3000 MT/s** (DOCP off). |
| **Storage / OS** | Model on a local SSD. **Windows 10 Pro 19045**, Secure Boot off. |
| **Engine** | Strata app **0.2.8**, engine **0.1.54**, bundled **CUDA 13** runtime. |

> **Ampere note.** GA106 is `sm_86`, not Volta and not Hopper. The RTX 3060 12 GB has a 170 W board
> limit and 12 GB of GDDR6; the 8 GB variant of the same name is a different card and is not covered.

---

## Model and configuration

| Field | Value |
| --- | --- |
| **Model** | Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS** |
| **Format** | GGUF, 2 shards, **42.9 GB** of experts, pack `iq3_xxs` |
| **Drafter** | MTP draft layer, **820 MiB** in VRAM |
| **Native context** | **262,144** tokens |
| **KV** | `--kv q4_0 --kv-resident 32768` (32,768 of 131,072 / 262,144 cells resident) |
| **Expert cache** | `--expert-cache auto` → **2,204 slots / 3.62 GiB** (131K, one run); **2,232 / 3.67 GiB** (131K, reserve 1200); **2,089 / 3.43 GiB** (262K, reserve 1200); **1,887 / 3.10 GiB** (262K, reserve 1536) |
| **Speculative** | `--spec 4`, `--spec-min-p 0.70` (baseline) / `0.50` (fast) |
| **Conversation cache** | 6 GiB, `--conversation-cache-min-tokens 2048`, `--conversation-cache-park-gain 256` |
| **Vision** | On, mmproj BF16 (the config's `vision` block re-adds `--vision`) |

Ready-made launch configs: [`configs/strata-agent.json`](configs/strata-agent.json) (baseline) and
[`configs/strata-fast.json`](configs/strata-fast.json) (final fast config, `STRATA_ROUTE_PRIOR=1.5`,
`--prefill 7168`). Host paths are replaced with `<STRATA>` / `<DATA>` placeholders; no secrets.

The whole model does **not** fit in 12 GB of VRAM — and does not need to. **42.9 GB in 12 GB means
the expert cache is the product.** VRAM is allocated to expert cache, KV streaming, attention
weights, and the MTP drafter; the rest is streamed from system RAM over PCIe.

---

## Method

Two clearly labelled layers of numbers; **never mixed** (RULES #6):

| Class | Source | Measures |
| --- | --- | --- |
| **`engine`** | Engine log line `prompt … = … reused + … read … (X tok/s), … generated … (Y tok/s)`; parsed by `scripts/bench_3060.py` / `scripts/engine_log_table.py` | Engine-internal timings. |
| **`client`** | Harness over HTTP/SSE (`scripts/bench_3060.py` early mode) | **TTFT** + tok/s at the client; prefill includes TTFT and stream overhead, so **client prefill < engine prefill**. |

**Comparability rules.** Anchor line is fixed. Decode without **n=4 repeats** on an idle server is
an observation, not a conclusion. Differences **< 3 tok/s** are "within noise". Runs under agent
traffic are tagged `under-traffic`. Comparisons with the V100 cards link to the sibling repos, never
merged in one table. See [`RULES.md`](RULES.md).

**Reproducibility.** Every entry cites raw `results/`, `configs/`, `scripts/`. Nothing is published
without raw data. No secrets are published; host paths are placeholders. Measured numbers are
authoritative; corrections are **new entries**, never silent edits (append-only).

**GEMM harness.** Separate from Strata: MSVC (VS 2022), CUDA 12.6 `nvcc`, `-arch=sm_86`,
cuBLAS 12.8, 4096×4096, 15 s per run, 3 runs, NVML sampling every 200 ms, Strata server stopped.

---

## Anchor configuration

The single comparable line, re-measured at every stable engine release (RULES #4):

```
GPU:      one ASUS RTX 3060 12 GB (GA106, sm_86), PCIe Gen3 x16, 170 W
Engine:   Strata 0.1.54 (app 0.2.8), bundled CUDA 13, Windows 10 Pro 19045
Model:    Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS (42.9 GB experts, MTP 820 MiB)
Context:  --max-context 262144
KV:       --kv q4_0 --kv-resident 32768
Experts:  --expert-cache auto          (→ ~2,089 slots / 3.43 GiB at reserve 1200)
Spec:     --spec 4 --spec-min-p 0.70
Cache:    --conversation-cache-mib 6144
```

The **fast configuration** adds `STRATA_ROUTE_PRIOR=1.5` and `--prefill 7168`
([`configs/strata-fast.json`](configs/strata-fast.json)). Strata documents a quality risk
(repetition, weaker long agentic runs) for the routing prior; that risk is tracked separately and is
**not evaluated here**. The unlock and the memory overclock are **non-anchor** branches.

---

## Results index

Anchor entries (class `engine`/`client` labelled inside; full detail in each entry):

| Date | Entry | Engine | What |
| --- | --- | --- | --- |
| 2026-10-31 | [001](journal/entries/001.md) | 0.1.54 (app 0.2.8) | **Baseline 131K.** prefill **692.3 tok/s** @ 7,063 t, decode **47.8 tok/s**; expert cache 2,204–2,232 slots; the early SSE benchmark wrongly reported 103.3 / 128.6 tok/s. |
| 2026-10-31 | [002](journal/entries/002.md) | 0.1.54 | **262K enabled.** prefill **617.1 tok/s**, decode **~44.2 tok/s** (44.4–46.0 in other runs); expert cache smaller (2,232 → 1,887 slots in the compared runs); cause not isolated. |
| 2026-10-31 | [003](journal/entries/003.md) | 0.1.54 | **Route prior.** `STRATA_ROUTE_PRIOR=1.5`: decode **44.2 → 61.0 tok/s** (code 63.1), hit **61.6% → 91.6%**, PCIe misses **6.3% → 1.0%**; `--spec-min-p` and the reserve attribution gave no real gain. |
| 2026-10-31 | [004](journal/entries/004.md) | 0.1.54 | **Fixed prefill chunk.** `--prefill 7168`: long-prompt prefill **+6.8%** (34.8k) and **+4.3%** (138.9k); decode movement under traffic not attributed. |
| 2026-10-31 | [005](journal/entries/005.md) | 0.1.54 | **Methodology.** Engine-log timing instead of SSE, nonce prompts, restart/port/`n_ctx` checks, the vision block, `under-traffic` decode treated as noise. |
| 2026-10-31 | [006](journal/entries/006.md) | pre-boot (GA106) | **Unlock.** Preflight passed; transaction #1 completed but did not survive later boots; SS0 bit-30 gate variance; RUN10 completed with `SS0=0x88888888` / `SS1=0x8` after FLR (volatile). |
| 2026-10-31 | [007](journal/entries/007.md) | 0.1.54 (RUN10) | **Unlocked GEMM + Strata.** GEMM **48.66 / 48.64 / 48.77 TF/s** FP16-acc (25.0–25.4 TF/GHz, power-capped); Strata prefill **+6.8–8.9%**; decode within noise; memory OC overlapped the large sizes. |
| 2026-12-02 | [008](journal/entries/008.md) | n/a (correction) | **Correction to 002 and 004.** 262K expert-cache slot attribution and one 4,392-token prefill cell; no measured number changed. |

Machine-readable index: [`journal/feed.jsonl`](journal/feed.jsonl). Compact index:
[`journal/INDEX.md`](journal/INDEX.md). Full human index: [`journal/README.md`](journal/README.md).

---

## Headline results

**Tuning on the locked card (class `engine`, 262K unless noted):**

| Config | Decode tok/s | Prefill tok/s (7k) | Expert hit | PCIe misses |
| --- | ---: | ---: | ---: | ---: |
| 131K starting point (pcie-frac 0.35, min-p 0.70) | 47.8 | 692 | — | — |
| 262K, same settings | 44.2 | 617 | — | — |
| + `--spec-min-p 0.5` | 44.0 | 618 | — | — |
| **+ `STRATA_ROUTE_PRIOR=1.5`** | **61.0** (code 63.1) | 619 | **91.6%** | **1.0%** |
| fast, `--vram-reserve-mib 1408` | 58.6 | 611 | — | — |

Sweep on the fast config (256 generated tokens, unique nonce, 2 repeats, min–max): decode
**62.2** (59.9–64.6) at 1.2k · **69.7** (65.9–73.5) at 4.4k · **56.1** (55.5–56.7) at 34.8k ·
**60.9** (59.8–62.0) at 138.9k tok/s; prefill **233.8 / 539.1 / 640.9 / 641.0 tok/s**.

**Prefill with a fixed chunk (class `engine`, 2 repeats per size, `0 reused`):**

| prompt t | prefill auto | prefill 7168 | Δ |
| ---: | ---: | ---: | ---: |
| 1 152 | 233.8 | 228.6 | −2.2% |
| 4 392 | 539.1 | 534.4 | −0.9% |
| 34 759 | 640.9 | **684.7** | **+6.8%** |
| 138 853 | 641.0 | **668.7** | **+4.3%** |

**Quality note:** `STRATA_ROUTE_PRIOR=1.5` is documented by Strata with risk of repetition and
weaker long agentic runs — not evaluated here. Treat the fast config as a speed branch until a
quality check exists.

---

## Unlock (non-anchor)

Entry [006](journal/entries/006.md) records a pre-boot, in-RAM UEFI transaction on the GA106 card:
nothing was written to flash, and the state does **not** survive a full power-off. Entry
[007](journal/entries/007.md) measures what that state does.

| GEMM (unlocked, TF/s, run1/2/3) | Avg power | SM MHz (med) |
| --- | ---: | ---: |
| FP16×FP32-acc: **48.66 / 48.64 / 48.77** | 131 W | 1942–1950 |
| BF16×FP32-acc: 50.57 / 50.44 / 50.50 | 147 W | 1980–1995 |
| FP16×FP16: 47.93 / 47.81 / 47.82 | 122 W | 1792–1800 |
| FP32: 8.31 / 8.31 / 8.29 | 138 W | 1815–1822 |

**25.0–25.4 TF/GHz** FP16-acc — the GA106 ceiling, with the 170 W limit binding (reason bit `0x4`).
In Strata the unlocked state showed up as prefill **+6.8 / +8.9 / +8.7 / +7.6%** across the sweep
sizes (the two largest partially overlapped a memory OC to 7464 MHz). Decode movement stayed within
noise; under decode load the card held a median **167 W of 170 W** over 45 min (1,318 samples,
73 °C, SM 1957 MHz, bit `0x4` in 871/1,318 samples), so decode remained CPU/RAM-expert-bound.

**Locked-state GEMM on this exact card is `not measured`.** The next full power-off is the clean
opportunity to take it before any unlock.

---

## Fleet lineage

This is the **first card** in a measurement series by the same maintainer:

1. **rtx3060-strata-tuning** — **ASUS RTX 3060 12 GB** (this repo)
2. [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) — CMP 90HX
3. [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) — **Tesla V100 32 GB**
4. [ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb) — **Tesla V100 16 GB**

**Sibling repos** cover Volta at 32 GB and 16 GB. Numbers from different architectures, memory
sizes, KV dtypes, or operating systems are never presented as one series (RULES #12). The
interesting cross-card question — *what changes when the card has 12 GB, a 170 W cap, and a
half-rate tensor path?* — is answered here and only here.

---

## Repository layout

```
README.md              This overview (English).
RULES.md               Flight-log rules: append-only, failure classes, noise, anchor, schema.
TEMPLATE.md            Canonical entry template.
GLOSSARY.md            Terminology / common-data dictionary (English).
FAQ.md                 Frequently asked questions.
WORKING.md             Proven settings for this card (copy as-is).
DEAD-ENDS.md           Already-proven dead ends (do not repeat).
SEO.md                 SEO + GEO notes.
LICENSE                MIT.
journal/
  README.md            Human-readable index of all entries.
  INDEX.md             Compact one-line index.
  feed.jsonl           Machine-readable feed: one JSON object per entry.
  entries/NNN.md       Dated entries (append-only), 001…008.
configs/               Launch configs: strata-agent.json, strata-fast.json.
results/
  raw/                 Per-run JSON (bench sweeps, GEMM, power logs).
  methodology-failures/ Wrong measurements kept on purpose.
  engine-log-excerpts.txt
evidence/asus3060/     UEFI preflight / transaction / refusal logs.
scripts/               Measurement scripts (bench_3060.py, bench_sweep.py, engine_log_table.py).
assets/                Strata Monitor screenshot.
tools/
  build_site.py        Static-site generator for site/.
  site_style.css       Site stylesheet.
site/                  Generated static website (SEO + GEO), see site/README.md.
docs/                  GitHub Pages copy of site/.
translations/          README + FAQ in 8 languages (es, pt, fr, de, zh-Hans, hi, ar, ru).
```

---

## Frequently asked questions

**Can a 12 GB RTX 3060 run a 42.9 GB model?**
Yes. Qwen3.8-Flash-Next IQ3_XXS streams from system RAM; 12 GB of VRAM holds the expert cache, KV
streaming, attention weights, and the MTP drafter. Full **262,144** context works on Windows with
Strata 0.1.54.

**What is the single best setting?**
`STRATA_ROUTE_PRIOR=1.5`. Decode **44.2 → 61.0 tok/s** (+38%), expert hit **61.6% → 91.6%**, PCIe
misses **6.3% → 1.0%**. It is an environment variable, not a launch argument — see
[`configs/strata-fast.json`](configs/strata-fast.json). Quality on long agentic runs was not
evaluated.

**Does the unlock help Strata?**
Yes for prefill: **+6.8 / +8.9 / +8.7 / +7.6%** over the locked baseline. Decode stayed within
noise and is bound by the CPU/RAM expert pool and the 170 W cap. The unlock is volatile in-RAM state
and does not survive power-off.

**What do "engine" and "client" mean?**
`engine` = engine-internal timings from the log line; `client` = TTFT + tok/s over HTTP. Never mix;
client prefill < engine prefill. Numbers without n=4 on an idle server are observations; <3 tok/s is
within noise.

**Is this a benchmark or a flight log?**
A **flight log**: append-only dated entries, raw evidence, failures first-class, corrections are new
entries, a fixed anchor for comparability.

**Why is locked-state GEMM `not measured`?**
The card was unlocked before a locked GEMM baseline was taken, and the unlock state does not survive
power-off. It is recorded as a gap, not estimated.

> Full list: [`FAQ.md`](FAQ.md).

---

## Translations

Full README + FAQ translations: [Español](translations/es/README.md) ·
[Português](translations/pt/README.md) · [Français](translations/fr/README.md) ·
[Deutsch](translations/de/README.md) · [简体中文](translations/zh-Hans/README.md) ·
[हिन्दी](translations/hi/README.md) · [العربية](translations/ar/README.md) ·
[Русский](translations/ru/README.md). English is canonical; numbers are identical in every language.

## Contributing / adding an entry

1. Read [`RULES.md`](RULES.md) and copy [`TEMPLATE.md`](TEMPLATE.md).
2. **Capture raw first:** put run output in `results/`, evidence in `evidence/`, configs in
   `configs/`. *No raw file → no entry.*
3. Fill every field; **never invent data** — write `not measured`. A failed measurement is a full
   entry (include *how to recognize it* + *what to do instead* + a `class`).
4. Keep the **anchor** clean; experimental branches are separate, non-anchor entries.
5. **Append-only:** next number `NNN+1`; never renumber or rewrite history; corrections are new
   `correction` entries.
6. Add one `journal/feed.jsonl` line matching the schema in `RULES.md`.
7. English. Standardized numbers/units. See [`GLOSSARY.md`](GLOSSARY.md). Site: <https://ildargiv.github.io/rtx3060-strata-tuning/>.

---

## Machine-readable data

- [`journal/feed.jsonl`](journal/feed.jsonl) — one JSON object per entry (`id`, `date`, `kind`,
  `class`, `anchor`, `hardware`, `engine`, `summary`, `numbers`, `links`).
- `results/raw/*.json` — raw sweep, GEMM, and power-log output.
- `results/methodology-failures/*.json` — wrong measurements kept as evidence.
- `evidence/asus3060/*.txt` — UEFI preflight and transaction logs.
- Site copy: `site/data/feed.jsonl`; generated `site/sitemap.xml`, `site/robots.txt`,
  `site/llms.txt`, `site/llms-full.txt`, JSON-LD in HTML. See [`SEO.md`](SEO.md).

---

## Citation

```bibtex
@misc{gaisin2026aiflightlogrtx3060,
  title  = {AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm\_86): Qwen3.8-Flash-Next IQ3\_XXS on Strata},
  author = {Gaisin, Ildar},
  year   = {2026},
  month  = dec,
  url    = {https://github.com/ildargiv/rtx3060-strata-tuning},
  note   = {Append-only LLM-inference flight log; last updated 2026-12-02; MIT License},
  license= {MIT}
}
```

---

## License

[MIT](LICENSE) © 2026 Ildar Gaisin. Raw logs may contain verbatim original-language fragments
preserved as evidence; the English rendering is a faithful translation and does not alter measured
numbers.

<!-- SEO/GEO keywords (natural, non-stuffed):
RTX 3060 12GB LLM inference, ASUS RTX 3060 12GB, Ampere GA106, sm_86, Qwen3.8-Flash-Next IQ3_XXS,
42.9GB MoE model on 12GB VRAM, Mixture-of-Experts, expert cache, Strata engine Strata 0.1.54,
STRATA_ROUTE_PRIOR, --prefill 7168, kv q4_0 kv-resident 32768, 262144 context, speculative decoding,
GPU unlock GA106 in-RAM UEFI, GEMM TF/s FP16 accumulate, Windows 10 LLM inference, PCIe Gen3 x16,
LLM flight log, append-only benchmark, engine-class client-class, Ryzen 7 5700G, 170 W power limit. -->
