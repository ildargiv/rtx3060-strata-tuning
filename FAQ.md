# Frequently asked questions

**What is AI Flight Log — RTX 3060 12 GB?**
An open, append-only, measurement-first flight log of LLM inference on a single **12 GB ASUS
GeForce RTX 3060** (Ampere GA106, `sm_86`). It records dated benchmarks of **Qwen3.8-Flash-Next
IQ3_XXS** (42.9 GB of experts) on the **Strata** engine under Windows, plus a non-anchor UEFI unlock
and a memory-overclock spot check, with raw evidence and a machine-readable feed. MIT licensed.
Maintainer: [ildargiv](https://github.com/ildargiv).

**Can a 12 GB RTX 3060 run a 42.9 GB model?**
Yes. The model streams from system RAM; 12 GB of VRAM holds the expert cache, KV streaming,
attention weights, and the MTP drafter. Full **262,144** context works with `--kv q4_0
--kv-resident 32768` on Strata 0.1.54 / Windows 10.

**What is the single best setting?**
`STRATA_ROUTE_PRIOR=1.5` (an environment variable, not a launch argument). Decode **44.2 → 61.0
tok/s** (+38%), expert hit **61.6% → 91.6%**, PCIe misses **6.3% → 1.0%**. It is evidenced by the
engine's own cache lines, not by the launch arguments. Strata documents a quality risk on long
agentic runs; that was **not evaluated** here.

**What is the expert cache, and how big is it on 12 GB?**
A VRAM cache of MoE experts (`--expert-cache auto`). Measured sizes: **2,204 slots / 3.62 GiB** and
**2,232 / 3.67 GiB** at 131,072 context with reserve 1200; **2,089 / 3.43 GiB** at 262,144 context
with reserve 1200; **1,887 / 3.10 GiB** at 262,144 with reserve 1536. Slot count is a function of
context **and** VRAM reserve, not a constant of the card.

**Which GPU driver and OS?**
NVIDIA driver **616.92** on **Windows 10 Pro 19045**, Secure Boot off. The engine bundles a CUDA 13
runtime. All measurements are on PCIe **Gen3 x16**; the board and card are 4.0-capable, but Gen4 was
not tested here.

**Which model and quantization?**
Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS**, GGUF, 2 shards, **42.9 GB** of experts, pack `iq3_xxs`,
MTP draft layer 820 MiB, context **262,144**, `--kv q4_0 --kv-resident 32768`.

**What does "engine class" vs "client class" mean?**
`engine` = engine-internal timings from the log line `prompt … = … reused + … read … (X tok/s), …
generated … (Y tok/s)`. `client` = TTFT + tok/s over HTTP/SSE. Never mixed; client prefill < engine
prefill. See `RULES.md` #6 and `GLOSSARY.md`.

**Why were the early decode numbers wrong?**
The first harness measured decode by the time to the first SSE chunk; the server emits text in
waves, producing **103.3 / 128.6 tok/s** instead of **47.8 / 45.5** from the engine log. The wrong
files are kept in `results/methodology-failures/` on purpose (entry 001 and 005).

**What is a "flight log" / "append-only"?**
Dated entries, never renumbered; a failed measurement has equal rank; nothing published without raw
data; corrections are **new** `correction` entries, never silent edits. `journal/feed.jsonl` mirrors
entries for machines. See `RULES.md`.

**What is the anchor line?**
One ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` ·
Strata 0.1.54 (Windows), re-measured at each stable engine release; experiments are non-anchor.
`RULES.md` #4.

**Does the unlock help?**
At the hardware level, yes: unlocked GEMM reached **48.66 / 48.64 / 48.77 TF/s** FP16-acc
(25.0–25.4 TF/GHz, power-capped), the full GA106 tensor ceiling. In Strata this showed as prefill
**+6.8 / +8.9 / +8.7 / +7.6%** over the locked baseline. Decode stayed within noise and is bound by
the CPU/RAM expert pool and the 170 W cap. The state is **volatile in RAM** and does not survive
power-off.

**Is the unlock safe / permanent?**
It is a pre-boot, in-RAM transaction: nothing is written to the card's flash, and the state is lost
on a full power-off or reinitialization. It is **not** a permanent modification. The journal records
the gate refusals and the one clean session (RUN10) in entry 006.

**Why is locked-state GEMM `not measured`?**
The card was unlocked before a locked GEMM baseline was taken, and the state does not survive
power-off. It is recorded as a gap, not estimated. The next full power-off is the clean opportunity.

**What about the 80–90 tok/s decode seen under Linux?**
It was observed once, unlocked, but logs were not collected. It is not a measured result and is not
in any table.

**Is there a memory overclock result?**
A small memory OC to **7464 MHz** (from 7301 MHz) overlapped the two largest unlocked sweep sizes,
so their prefill gain contains both factors. Under decode load the card held a median **167 W of
170 W** over 45 min (1,318 samples, 73 °C, SM 1957 MHz, reason bit `0x4` in 871/1,318 samples).

**Can I reproduce it?**
Use `configs/strata-agent.json` (baseline) or `configs/strata-fast.json` (fast), the anchor above,
and `scripts/bench_sweep.py`; read decode/prefill from the engine log. Raw `results/`, `configs/`,
`scripts/` are provided; no secrets; host paths are placeholders; measured numbers are authoritative.

**How do I add an entry?**
Follow `RULES.md` + `TEMPLATE.md`; capture raw first; never invent; write `not measured`; a failure
needs *how to recognize* + *what to do instead* + a `class`; append-only; add a `feed.jsonl` line;
English. `README.md` → Contributing.

**Is there machine-readable data?**
`journal/feed.jsonl`; `results/raw/*.json`; site `data/feed.jsonl`; `sitemap.xml`; `llms.txt`;
JSON-LD. See `SEO.md`.

**What license?**
[MIT](LICENSE) © 2026 Ildar Gaisin.

**Where are the V100 versions?**
Sibling [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) and
[`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB). Same
maintainer, different architecture and memory size; numbers are never merged into one series. Fleet
lineage in `README.md`.

**What's new / last updated?**
See `journal/README.md`, `journal/feed.jsonl`, entries. **Last updated 2026-12-02; last entry 008**
(a correction to 002 and 004 that changes no measured number).
