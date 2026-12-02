# WORKING — proven settings for an RTX 3060 12 GB (copy as-is)

Verified launch configurations: **card → model/quant → memory → numbers → where the evidence is**.
Every row is backed by a journal entry and raw data in `results/`. Nothing is picked "by eye": if a
setting is here, it was measured with the engine's own log line or an A/B with evidence.

Scope: **one ASUS RTX 3060 12 GB (GA106, `sm_86`), Windows 10, 170 W.** For Volta see the sibling
logs [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) and
[`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

---

## Anchor: RTX 3060 12 GB + Qwen3.8-Flash-Next IQ3_XXS, 262,144 context

Evidence: [No. 002](journal/entries/002.md) (262K), [No. 003](journal/entries/003.md) (prior),
[No. 007](journal/entries/007.md) (unlocked comparison), raw:
[`results/raw/`](results/raw/), config: [`configs/strata-agent.json`](configs/strata-agent.json).

Conditions: driver 616.92, PCIe Gen3 x16, 170 W limit, Ryzen 7 5700G, 2×32 GB at 3000 MT/s,
Windows 10 Pro 19045.

Engine arguments (baseline):

```json
{
  "args": [
    "--max-context", "262144",
    "--kv", "q4_0",
    "--kv-resident", "32768",
    "--expert-cache", "auto",
    "--prefill", "auto",
    "--spec", "4",
    "--spec-min-p", "0.70",
    "--pcie-frac", "0.35",
    "--vram-reserve-mib", "1200",
    "--conversation-cache-mib", "6144",
    "--conversation-cache-min-tokens", "2048",
    "--conversation-cache-park-gain", "256",
    "--vision"
  ]
}
```

What you get (engine timings, 262K, 7,063-token probe, `0 reused`):

| Measurement | Value |
|---|---|
| prefill | **617.1** tok/s |
| decode | **44.2** tok/s (44.4–46.0 in other 262K runs) |
| expert cache | **2,089 slots / 3.43 GiB** at reserve 1200 |
| KV streaming | 32,768 of 262,144 cells in VRAM, K/V ~**1.69 GiB** pinned |
| conversation cache | parks long sessions (e.g. 38,009 tokens in 344 ms) |

> The slot count moves with context **and** reserve: 2,232 / 3.67 GiB at 131K reserve 1200;
> 2,089 / 3.43 GiB at 262K reserve 1200; 1,887 / 3.10 GiB at 262K reserve 1536. Do not compare slot
> counts across different reserves (No. 002, corrected by No. 008).

---

## Fast config: add `STRATA_ROUTE_PRIOR=1.5` + `--prefill 7168`

Evidence: [No. 003](journal/entries/003.md), [No. 004](journal/entries/004.md), config:
[`configs/strata-fast.json`](configs/strata-fast.json), raw:
[`results/raw/bench-3060-262k-prior15.json`](results/raw/bench-3060-262k-prior15.json),
[`results/raw/bench-3060-262k-prefill7168.json`](results/raw/bench-3060-262k-prefill7168.json).

Changes from the anchor: `STRATA_ROUTE_PRIOR=1.5` in the config's **`env` block** (not in `args`),
`--spec-min-p 0.5`, `--prefill 7168`.

| Measurement | Baseline | Fast | Δ |
|---|---:|---:|---:|
| decode, 7k probe | 44.2 | **61.0** | **+38%** |
| decode, code task | — | **63.1** | — |
| prefill, 7k probe | 617.1 | 619 | ~0% |
| expert hit rate | 61.6% | **91.6%** | +30.0 pp |
| PCIe misses | 6.3% | **1.0%** | −5.3 pp |
| prefill, 34.8k | 640.9 | **684.7** | **+6.8%** |
| prefill, 138.9k | 641.0 | **668.7** | **+4.3%** |
| prefill, 4.4k | 539.1 | 534.4 | −0.9% |
| prefill, 1.2k | 233.8 | 228.6 | −2.2% |

Sweep on the fast config (256 generated tokens, unique nonce, 2 repeats, min–max): decode **62.2**
(59.9–64.6) at 1.2k · **69.7** (65.9–73.5) at 4.4k · **56.1** (55.5–56.7) at 34.8k · **60.9**
(59.8–62.0) at 138.9k tok/s.

**Verify the env value reached the engine** (RULES #11). `STRATA_ROUTE_PRIOR` is an environment
variable; it does not appear in the launch arguments. Evidence is the engine's own cache lines:

```text
strata serve: decode expert cache hit rate: 91.6% ...
```

If the hit-rate line still reads ~61%, the prior did not reach the process.

> **Quality risk.** Strata documents repetition and weaker long agentic runs for the routing prior.
> Quality was **not evaluated** here. Treat the fast config as a speed branch until a quality check
> exists.

---

## Safer VRAM variant: `--vram-reserve-mib 1408`

Evidence: [No. 003](journal/entries/003.md), raw:
[`results/raw/bench-3060-262k-prior15-res1408.json`](results/raw/bench-3060-262k-prior15-res1408.json).

With the prior on, reserve 1408 gives decode **58.6 tok/s** and prefill **611 tok/s** — below 61.0
but above the 44 baseline, with a larger VRAM margin. Use it if the 1200 MiB reserve produces
low-VRAM warnings.

---

## 131,072-context variant

Evidence: [No. 001](journal/entries/001.md), raw:
[`results/raw/`](results/raw/).

| Measurement | Value |
|---|---|
| prefill, 7,063 t | **692.3** tok/s |
| decode, 256 gen | **47.8** tok/s |
| expert cache | **2,204 slots / 3.62 GiB** (one run); **2,232 / 3.67 GiB** (reserve 1200) |
| KV streaming | 32,768 of 131,072 cells, K/V ~**0.84 GiB** pinned |

131K is ~3–4 tok/s faster in decode than 262K in these measurements. The direction is consistent,
but the cause was not isolated (No. 002).

---

## Unlock (non-anchor, volatile)

Evidence: [No. 006](journal/entries/006.md), [No. 007](journal/entries/007.md), raw:
[`results/raw/gemm/`](results/raw/gemm/),
[`results/raw/bench-3060-262k-post-run10-unlocked.json`](results/raw/bench-3060-262k-post-run10-unlocked.json).

A pre-boot, in-RAM UEFI transaction on the GA106. **Nothing is written to flash; the state does not
survive power-off.** In the one clean session (RUN10), Strata prefill rose **+6.8 / +8.9 / +8.7 /
+7.6%** over the locked baseline; decode stayed within noise.

| GEMM (unlocked, TF/s) | Avg power | SM MHz (med) |
|---|---:|---:|
| FP16×FP32-acc: **48.66 / 48.64 / 48.77** | 131 W | 1942–1950 |
| BF16×FP32-acc: 50.57 / 50.44 / 50.50 | 147 W | 1980–1995 |
| FP16×FP16: 47.93 / 47.81 / 47.82 | 122 W | 1792–1800 |
| FP32: 8.31 / 8.31 / 8.29 | 138 W | 1815–1822 |

**25.0–25.4 TF/GHz** FP16-acc, the GA106 ceiling with the 170 W cap binding (reason bit `0x4`).

The two largest sweep sizes partially overlapped a memory OC to **7464 MHz** (from 7301 MHz), so
their gain contains both factors. Under decode load the card held a median **167 W of 170 W** over
45 min (1,318 samples, 73 °C, SM 1957 MHz, bit `0x4` in 871/1,318 samples).

**Locked-state GEMM on this exact card is `not measured`.** Take it at the next full power-off,
before any unlock.

---

## What is NOT a setting in these files

- Numbers from the HTTP stream — the journal requires engine timings ([`RULES.md`](RULES.md) #6).
- Decode without 4 repeats on an idle server — observation, not a conclusion (#5).
- A difference <3 tok/s — noise (#5).
- `--spec-min-p 0.5` as a speed lever — it doubled drafts (106 → 221) but decode did not move
  (No. 003).
- Slot counts compared across different `--vram-reserve-mib` values (No. 002 / No. 008).
- A claimed unlock effect from a Windows session with refused boots in between (No. 006).
