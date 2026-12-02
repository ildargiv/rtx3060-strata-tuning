> Английский (US) — каноническая версия: [README](../../README.md) · [FAQ](../../FAQ.md). Это точный перевод; ни одна цифра не изменена.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS на Strata

> **Открытый, append-only, ориентированный на измерения бортовой журнал инференса LLM на потребительской GPU 12 GB.**
> Датированные бенчмарки **Qwen3.8-Flash-Next IQ3_XXS** — MoE-модели на 42.9 GB экспертов с VRAM-кэшем экспертов — на движке **Strata** под Windows. Каждое число ссылается на raw-доказательства. Неудачи — полноправные записи. MIT.

**Коротко:** ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) тянет Qwen3.8-Flash-Next IQ3_XXS на полном контексте **262,144** с `--kv q4_0 --kv-resident 32768`. Decode **44.2 tok/s** на 262K и **47.8 tok/s** на 131K. Главный выигрыш: `STRATA_ROUTE_PRIOR=1.5` (env-переменная) → decode **44.2 → 61.0 tok/s** (+38%), hit rate **61.6% → 91.6%**, PCIe miss **6.3% → 1.0%**. Фиксированный `--prefill 7168`: **+6.8% / +4.3%** на длинных промптах. Вольтатильный RAM-unlock дал потолок GA106 GEMM **48.66/48.64/48.77 TF/s** FP16-acc и **+6.8–8.9%** prefill в Strata; decode в шуме.

- **Что это:** flight log, не разовый бенчмарк — датированные записи, append-only, сырые результаты/логи/конфиги.
- **Якорная линия:** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows).
- **Правила:** [`RULES.md`](../../RULES.md) · **Шаблон:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Глоссарий:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Индекс + feed:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Рабочие настройки:** [`WORKING.md`](../../WORKING.md) · **Тупики:** [`DEAD-ENDS.md`](../../DEAD-ENDS.md)

**Последнее обновление:** 2026-12-02 · **Последняя запись:** [008](../../journal/entries/008.md) (2026-12-02, correction) · **Записей:** 8

## Ключевые находки

1. **12 GB держат MoE 42.9 GB на 262K.** Полный контекст **262,144** работает.
2. **Бутылочное горлышко — routing, не speculation.** `STRATA_ROUTE_PRIOR=1.5`: decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, PCIe miss **6.3% → 1.0%**.
3. **Фиксированный prefill помогает на длинных промптах.** `--prefill 7168`: **+6.8%** (34.8k) / **+4.3%** (138.9k).
4. **Лог движка — единственный источник правды.** Ранний SSE-харнес показал **103.3 / 128.6** вместо **47.8 / 45.5** tok/s.
5. **Unlock реален, но вольтатилен.** GEMM **48.66/48.64/48.77 TF/s** FP16-acc; состояние не переживает power-off.
6. **Разблокированный кремний покупает prefill, не decode.** Prefill **+6.8–8.9%**; decode в шуме.

## Железо / модель

| Компонент | Детали |
| --- | --- |
| **GPU** | ASUS RTX 3060 12 GB, GA106, `10de:2504`, vBIOS `94.06.2f.00.cb`, 170 W, driver 616.92, PCIe Gen3 x16 |
| **CPU/RAM** | Ryzen 7 5700G, 2×32 GB 3000 MT/s, Windows 10 Pro 19045 |
| **Модель** | Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS, 42.9 GB, MTP 820 MiB, 262,144 контекста, `--kv q4_0 --kv-resident 32768` |
| **Движок** | Strata app 0.2.8, engine 0.1.54, CUDA 13 |

## Результаты

| Кейс | Prefill tok/s | Decode tok/s | Примечание |
| --- | ---: | ---: | --- |
| 131K baseline | 692.3 | 47.8 | No. 001 |
| 262K baseline | 617.1 | 44.2 | No. 002 |
| 262K + `STRATA_ROUTE_PRIOR=1.5` | 619 | 61.0 | No. 003, +38% |
| 262K + `--prefill 7168` (34.8k) | 684.7 | — | No. 004, +6.8% |
| 262K + `--prefill 7168` (138.9k) | 668.7 | — | No. 004, +4.3% |

**Unlock (non-anchor, вольтатилен):** GEMM FP16-acc **48.66/48.64/48.77 TF/s**; prefill **+6.8–8.9%**; decode в шуме.

## Линия флота

[rtx3060-strata-tuning](https://github.com/ildargiv/rtx3060-strata-tuning) (12 GB) → [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) → [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) / [ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

## Лицензия / Переводы / Участие

[MIT](../../LICENSE). Переводы: [ES](../es/README.md) · [PT](../pt/README.md) · [FR](../fr/README.md) · [DE](../de/README.md) · [ZH](../zh-Hans/README.md) · [HI](../hi/README.md) · [AR](../ar/README.md) · [RU](README.md). Английский каноничен. Участие — по [`RULES.md`](../../RULES.md) + [`TEMPLATE.md`](../../TEMPLATE.md).
