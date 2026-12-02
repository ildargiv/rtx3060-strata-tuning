> Английский (US) — каноническая версия: [README](../../README.md) · [FAQ](../../FAQ.md). Ни одна цифра не изменена.

# FAQ

**Что это?** Append-only flight log инференса LLM на **ASUS RTX 3060 12 GB** (Ampere GA106, `sm_86`), Strata 0.1.54, Windows. [ildargiv](https://github.com/ildargiv).

**42.9 GB модель на 12 GB?** Да. Эксперты стримятся из RAM; 262,144 контекста с `--kv q4_0 --kv-resident 32768`.

**Главная настройка?** `STRATA_ROUTE_PRIOR=1.5` (env): decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, PCIe miss **6.3% → 1.0%**. Риск качества на длинных agentic-прогонах не оценён.

**Кэш экспертов?** 2,204/3.62 GiB (131K,res1200); 2,232/3.67 (131K,res1200); 2,089/3.43 (262K,res1200); 1,887/3.10 (262K,res1536).

**Unlock?** Вольтатильный, в RAM, без записи во flash. GEMM **48.66/48.64/48.77 TF/s** FP16-acc. Strata prefill **+6.8–8.9%**, decode в шуме. Locked GEMM `not measured`.

**engine vs client?** engine = тайминги лога движка; client = HTTP/SSE. Не смешивать.

**Почему ранний decode был неверным?** SSE-харнес мерил до первого чанка: 103.3/128.6 вместо 47.8/45.5; файлы в `results/methodology-failures/`.

**Данные/лицензия?** `journal/feed.jsonl`, `results/raw/*.json`, [MIT](../../LICENSE). V100-сиблинги: 32GB/16GB.
