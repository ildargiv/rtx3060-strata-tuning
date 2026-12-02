# DEAD ENDS — already proven not to work on an RTX 3060 12 GB (do not repeat)

Each row: **symptom → diagnosis → what to do instead**. The symptom is the exact line or observation
you see, so it can be found by search. Sources are the journal entries and raw data.

Scope: **one ASUS RTX 3060 12 GB (GA106, `sm_86`), Windows 10, 170 W.** Volta has its own
catalogues in [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) and
[`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb).

## Measurement harness

| Symptom | Diagnosis | Do instead |
|---|---|---|
| decode reads **103.3** or **128.6 tok/s**, far above the engine log | Decode measured by time to the first SSE chunk; the server emits text in waves | Parse the engine log line `… generated … (X tok/s)`; keep the wrong files in `results/methodology-failures/` (No. 001, No. 005) |
| the same 34,759-token prompt gives 57.6 and 53.1 tok/s in one run | Agent traffic on the same server | Decode only on an idle server with ≥4 repeats; tag `under-traffic`; prefill can be compared cautiously (±1%) (No. 005) |
| a 1–2 tok/s "win" disappears on the next run | Difference <3 tok/s is inside the noise floor | Do not publish it as an effect; record as "within noise" (RULES #5) |
| a benchmark number does not match the log | The stream and the engine measure different things | Engine timing is the source of truth; client timing is a separate class (RULES #6) |

## Restart / operator

| Symptom | Diagnosis | Do instead |
|---|---|---|
| restart script prints `READY` but the old server still answers on 8090 | The child process lost the port race; several restarts overlapped | After a restart check the PID on 8090, the newest `engine started` line, and `n_ctx` in `/v1/models` (No. 005) |
| PowerShell 5.1 fails to parse the restart script | Non-ASCII (Cyrillic) folder path | ASCII-only restart scripts, `$PSScriptRoot` (No. 005) |
| `--vision` is still in `engine started` after removing it from `args` | A separate `vision` block in the config re-adds the flag | Check the final command line in the log after every restart; edit the block, not only `args` (No. 003, No. 005) |

## Config and tuning

| Symptom | Diagnosis | Do instead |
|---|---|---|
| `--spec-min-p 0.5` doubles drafts (106 → 221) but decode stays at ~44 | The limit is the expert cache, not the verification window | Look at the hit-rate / PCIe-miss line; lower min-p only if verification is the bottleneck (No. 003) |
| decode loss blamed on `--vram-reserve-mib` | With the prior off, reserves 1536 and 1200 gave 44.4 and 44.2 tok/s — no reserve effect | Change one variable at a time; re-check against the old baseline set (No. 003) |
| expert-cache slot counts "at the same reserve" do not match | The runs used different reserves: 2,232 / 3.67 GiB (131K, 1200), 2,089 / 3.43 GiB (262K, 1200), 1,887 / 3.10 GiB (262K, 1536) | Treat slots as a function of context **and** reserve; compare like with like (No. 002, corrected by No. 008) |
| 262K decode is 3–4 tok/s below 131K and you want one cause | No isolated "context only" test was run | Fix every other parameter, do ≥4 repeats idle, and test expert-cache size separately (No. 002) |

## Unlock

| Symptom | Diagnosis | Do instead |
|---|---|---|
| `cold gates: … ss0=0`, `FINAL status=0x8000000000000006 stage=cold-state attempted=0` | The card was warm or the selector registers were zero; the gate correctly refused | Do not write when the gate does not match; power-cycle and re-check the cold state (No. 006) |
| cold report shows `SS0=0x13414010` instead of `0x53414010` | One bit differs (bit 30); everything else (PLM/GFW/WPR2/SS1/FB/BAR0) identical | On this GA106, SS0 bit 30 is excluded from the gate; accept both values as a valid cold state (No. 006) |
| a Windows session after transaction #1 behaves like "locked" | Four refused UEFI boots sat between the transaction and that session; each reinitialized the card | Only the session directly after a successful transaction with no refused boots in between is valid; keep a clean control (No. 006) |
| unlock "disappears" after a reboot or power-off | The state is volatile in RAM and is not written to flash | Re-run the transaction for each cold session; never treat it as permanent (No. 006, No. 007) |
| Strata prefill gain looks larger than the unlock alone | The two largest sweep sizes overlapped a memory OC to 7464 MHz | Fix clocks for the whole sweep; separate unlock from memory OC (No. 007) |
| you want a locked GEMM "before" number | It was never taken on this card; the state is gone after power-off | At the next full power-off, take locked GEMM first, then unlock and repeat (No. 007) |

## Numbers that mean nothing

| Symptom | Diagnosis | Do instead |
|---|---|---|
| decode **80–90 tok/s** under Linux (unlocked) | Observed once, logs not collected | Not a measured result; do not put it in a table (No. 007) |
| decode moved +1.2…+7 tok/s in the unlocked sweep | Runs were `under-traffic`; repeats within one size differed by 7.7 tok/s | Treat as noise; 4 repeats/size on an idle server (No. 007) |
| a spot check says 618.6 → 756.5 tok/s at 7,063 t | It combines unlock + fixed chunk + memory OC, not a clean A/B | Do not attribute it to one factor (No. 007) |
| an entry was published before the run finished | No raw file existed | Do not commit until raw files exist in `results/` (RULES #9) |

## Common operator traps (already paid for)

- Letting the SSE stream define decode speed — it lies by design (waves).
- Comparing slot counts across different reserves and calling it a context effect.
- Removing `--vision` from `args` while the config's `vision` block re-adds it.
- Treating a volatile in-RAM unlock as a permanent card modification.
- Believing a "READY" banner instead of checking the PID, the newest engine line, and `n_ctx`.
