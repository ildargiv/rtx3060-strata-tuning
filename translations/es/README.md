> El inglés (US) es la versión canónica: [README](../../README.md) · [FAQ](../../FAQ.md). Esta es una traducción fiel; ninguna cifra se ha modificado.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS en Strata

> **Una bitácora de vuelo abierta, append-only y basada en medición para inferencia de LLM en una GPU de consumo de 12 GB.**
> Benchmarks con fecha de **Qwen3.8-Flash-Next IQ3_XXS** — un modelo Mixture-of-Experts de 42.9 GB con caché de expertos en VRAM — ejecutándose en el motor **Strata** sobre Windows.
> Cada número enlaza a evidencia en bruto. Los fallos son entradas de primera clase. Licencia MIT.

**Respuesta corta:** una ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) ejecuta Qwen3.8-Flash-Next IQ3_XXS con el contexto completo de **262,144** tokens con `--kv q4_0 --kv-resident 32768`. El decode queda en **44.2 tok/s** a 262K y **47.8 tok/s** a 131K; la mayor mejora de tuning fue `STRATA_ROUTE_PRIOR=1.5`, que elevó el decode **44.2 → 61.0 tok/s** (+38%) al subir el hit rate de la caché de expertos **61.6% → 91.6%** y reducir los fallos por PCIe **6.3% → 1.0%**. Un `--prefill 7168` fijo añadió **+6.8% / +4.3%** de prefill en prompts largos. Un unlock volátil en RAM llevó el GEMM tensorial al techo de GA106 (**48.66 / 48.64 / 48.77 TF/s** FP16-acc) y dio **+6.8–8.9%** de prefill en Strata, mientras el decode se mantuvo dentro del ruido.

- **Qué es:** flight log, no un benchmark de una sola vez — entradas con fecha, append-only, resultados/logs/configs en bruto.
- **Línea ancla:** una ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows).
- **Reglas:** [`RULES.md`](../../RULES.md) · **Plantilla:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Glosario:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Índice + feed máquina:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Ajustes probados:** [`WORKING.md`](../../WORKING.md) · **Callejones sin salida:** [`DEAD-ENDS.md`](../../DEAD-ENDS.md)
- **Mantenedor:** [ildargiv](https://github.com/ildargiv) · **Licencia:** [MIT](../../LICENSE)

**Última actualización:** 2026-12-02 · **Última entrada:** [008](../../journal/entries/008.md) (2026-12-02, correction) · **Entradas:** 8

---

## TL;DR — hallazgos clave

1. **12 GB sostiene un modelo MoE de 42.9 GB a 262K.** Qwen3.8-Flash-Next IQ3_XXS se transmite desde RAM; VRAM se usa para ~2.1K slots de caché de expertos, KV streaming, pesos de atención y el drafter MTP. Contexto completo **262,144** funciona.
2. **El enrutamiento, no la especulación, era el cuello de botella.** `STRATA_ROUTE_PRIOR=1.5` elevó decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, misses PCIe **6.3% → 1.0%**.
3. **Un chunk de prefill fijo ayuda en prompts largos.** `--prefill 7168`: **+6.8%** a 34.8k y **+4.3%** a 138.9k tokens de prompt.
4. **El log del motor es la única fuente de verdad.** Un harness SSE temprano reportó **103.3 / 128.6 tok/s** donde el motor registró **47.8 / 45.5**.
5. **El unlock es real pero volátil.** GEMM desbloqueado llegó a **48.66 / 48.64 / 48.77 TF/s** FP16-acc, pero el estado no sobrevive al apagado.
6. **El silicio desbloqueado compra prefill, no decode.** Prefill **+6.8 / +8.9 / +8.7 / +7.6%**; decode dentro del ruido, ~167 W de 170 W.
7. **Dos clases de números nunca se mezclan.** `engine` vs `client`.

---

## Hardware y software

| Componente | Detalle |
| --- | --- |
| **GPU** | ASUS GeForce **RTX 3060 12 GB**, GA106, PCI `10de:2504`, subsistema `1043:881d`, vBIOS `94.06.2f.00.cb`, límite **170 W**, driver **616.92**. |
| **Enlace PCIe** | **Gen3 x16** en todas las mediciones (tarjeta/placa soportan 4.0; Gen4 no probado). |
| **Clocks bajo decode** | ~**1935 MHz**, **133–135 W**, **57 °C**, 99% util. |
| **CPU** | AMD **Ryzen 7 5700G**, 8c/16t. Pool de expertos CPU: **7 workers en 8 núcleos físicos**, ~**68–74 µs** por experto fallido. |
| **RAM** | 2×32 GB Patriot 3200 C16, funcionando a **3000 MT/s**. |
| **Almacenamiento / OS** | Modelo en SSD local. **Windows 10 Pro 19045**, Secure Boot off. |
| **Motor** | Strata app **0.2.8**, engine **0.1.54**, runtime **CUDA 13** incluido. |

## Modelo y configuración

| Campo | Valor |
| --- | --- |
| **Modelo** | Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS** |
| **Formato** | GGUF, 2 shards, **42.9 GB** de expertos, pack `iq3_xxs` |
| **Drafter** | MTP, **820 MiB** en VRAM |
| **Contexto nativo** | **262,144** tokens |
| **KV** | `--kv q4_0 --kv-resident 32768` |
| **Caché de expertos** | `--expert-cache auto` → 2,204 / 3.62 GiB (131K), 2,232 / 3.67 GiB (131K, reserve 1200), 2,089 / 3.43 GiB (262K, reserve 1200), 1,887 / 3.10 GiB (262K, reserve 1536) |

## Línea ancla

Una ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows). Ver [WORKING.md](../../WORKING.md) y [No. 002](../../journal/entries/002.md).

## Resultados destacados

| Caso | Prefill tok/s | Decode tok/s | Nota |
| --- | ---: | ---: | --- |
| 131K baseline (7,063 t) | 692.3 | 47.8 | No. 001 |
| 262K baseline (7,063 t) | 617.1 | 44.2 | No. 002 |
| 262K + `STRATA_ROUTE_PRIOR=1.5` | 619 | 61.0 | No. 003, +38% decode |
| 262K + `--prefill 7168` (34.8k) | 684.7 | — | No. 004, +6.8% |
| 262K + `--prefill 7168` (138.9k) | 668.7 | — | No. 004, +4.3% |

**Unlock (non-anchor, volátil):** GEMM FP16-acc **48.66 / 48.64 / 48.77 TF/s**; prefill Strata **+6.8–8.9%**; decode dentro del ruido. El estado no sobrevive al apagado (No. 006, No. 007).

## Linaje de la flota

[rtx3060-strata-tuning](https://github.com/ildargiv/rtx3060-strata-tuning) (12 GB, esta) → [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) → [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) / [ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

## Licencia

Texto, scripts, configs, resultados: [MIT](../../LICENSE). Los pesos del modelo y componentes NVIDIA mantienen sus propias licencias.

## Traducciones

[Español](README.md) · [Português](../pt/README.md) · [Français](../fr/README.md) · [Deutsch](../de/README.md) · [简体中文](../zh-Hans/README.md) · [हिन्दी](../hi/README.md) · [العربية](../ar/README.md) · [Русский](../ru/README.md). El inglés es canónico; las cifras son idénticas.

## Contribuir

Sigue [`RULES.md`](../../RULES.md) y [`TEMPLATE.md`](../../TEMPLATE.md): captura raw primero, nunca inventes números, escribe `not measured`, cada fallo necesita *cómo reconocerlo* + *qué hacer en su lugar* + clase, append-only, una línea en `feed.jsonl`.
