# Flight log / Бортовой журнал

Index of dated entries. Language policy: root README is EN-first with a RU summary; entries are
written in the operator's language with an EN one-liner here. Append-only — corrections are new
entries, see [`../RULES.md`](../RULES.md).

Machine feed: [`feed.jsonl`](feed.jsonl). Raw runs: [`../results/`](../results/), evidence:
[`../evidence/`](../evidence/).

| № | Date | Engine | Class | EN one-liner | RU |
| --- | --- | --- | --- | --- | --- |
| [001](entries/001.md) | 2026-10-31 | 0.1.54 (app 0.2.8) | baseline + harness failure | starting point at 131K: 692 tok/s prefill, 47.8 tok/s decode; first SSE-based benchmark was wrong (103–129 vs 45–48 engine) | старт 131K: 692/47.8; первый бенч по стриму завысил decode вдвое |
| [002](entries/002.md) | 2026-10-31 | 0.1.54 | config/engine (unexplained) | 262K context works but decode drops 47.8 → 44.2 and expert cache shrinks; cause not isolated | переход на 262K: decode −3–4 tok/s, кэш меньше; причина не изолирована |
| [003](entries/003.md) | 2026-10-31 | 0.1.54 | tuning/success + config/operator | `STRATA_ROUTE_PRIOR=1.5` lifts decode 44.2 → 61.0 (hit 61.6%→91.6%); spec-min-p and reserve changes were noise or misattributed | прорыв: prior 1.5 дал 61 tok/s и 91.6% hit; остальное — шум/ошибки атрибуции |
| [004](entries/004.md) | 2026-10-31 | 0.1.54 | tuning/success + harness | fixed `--prefill 7168` improves long-prompt prefill by +4–7%; decode effect not claimed under traffic | фиксированный chunk: +6.8%/+4.3% prefill на длинных промптах |
| [005](entries/005.md) | 2026-10-31 | 0.1.54 | harness/operator/methodology | log-based timing, nonce prompts, port-race/vision/PS5.1 pitfalls, and why under-traffic decode is not comparable | методология: лог — истина, гонки портов, vision-флаг, шум и трафик |
| [006](entries/006.md) | 2026-10-31 | pre-boot (GA106) | hardware/success + failure | preflight, two in-RAM unlock transactions, SS0 bit-30 gate variance, refusals; RUN10 yields a valid unlocked session (volatile) | preflight и 2 транзакции: RUN10 успешен, состояние волатильно, отказы по гейту объяснены |
| [007](entries/007.md) | 2026-10-31 | 0.1.54 (RUN10) | hardware/success + harness | unlocked GEMM at full GA106 rate (~48.7 TF/s FP16-acc); Strata prefill +7–9% vs baseline, decode within noise; mem OC and power cap noted | GEMM 48.7 TF/s; prefill Strata +7–9%, decode — шум; лимит 170 Вт и OC учтены |
