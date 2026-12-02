> O inglês (US) é a versão canônica: [README](../../README.md) · [FAQ](../../FAQ.md). Esta é uma tradução fiel; nenhum número foi alterado.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS no Strata

> **Um diário de voo aberto, append-only e baseado em medição para inferência de LLM em uma GPU de consumo de 12 GB.**
> Benchmarks datados de **Qwen3.8-Flash-Next IQ3_XXS** — um modelo Mixture-of-Experts de 42.9 GB com cache de experts em VRAM — rodando no motor **Strata** no Windows.
> Cada número aponta para evidência bruta. Falhas são entradas de primeira classe. Licença MIT.

**Resposta curta:** uma ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) roda Qwen3.8-Flash-Next IQ3_XXS no contexto completo de **262,144** tokens com `--kv q4_0 --kv-resident 32768`. Decode fica em **44.2 tok/s** em 262K e **47.8 tok/s** em 131K; o maior ganho de tuning foi `STRATA_ROUTE_PRIOR=1.5`, que elevou decode **44.2 → 61.0 tok/s** (+38%), hit da cache de experts **61.6% → 91.6%** e reduziu misses PCIe **6.3% → 1.0%**. `--prefill 7168` fixo deu **+6.8% / +4.3%** em prompts longos. Um unlock volátil em RAM levou o GEMM tensorial ao teto GA106 (**48.66 / 48.64 / 48.77 TF/s** FP16-acc) e deu **+6.8–8.9%** de prefill no Strata, enquanto decode ficou dentro do ruído.

- **O que é:** flight log, não benchmark pontual — entradas datadas, append-only, resultados/logs/configs brutos.
- **Linha âncora:** uma ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows).
- **Regras:** [`RULES.md`](../../RULES.md) · **Modelo:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Glossário:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Índice + feed:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Configurações comprovadas:** [`WORKING.md`](../../WORKING.md) · **Becos sem saída:** [`DEAD-ENDS.md`](../../DEAD-ENDS.md)
- **Mantenedor:** [ildargiv](https://github.com/ildargiv) · **Licença:** [MIT](../../LICENSE)

**Última atualização:** 2026-12-02 · **Última entrada:** [008](../../journal/entries/008.md) (2026-12-02, correction) · **Entradas:** 8

## TL;DR — principais achados

1. **12 GB sustenta um modelo MoE de 42.9 GB em 262K.** Contexto completo **262,144** funciona.
2. **Roteamento, não especulação, era o gargalo.** `STRATA_ROUTE_PRIOR=1.5` elevou decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, misses PCIe **6.3% → 1.0%**.
3. **Prefill fixo ajuda prompts longos.** `--prefill 7168`: **+6.8%** em 34.8k e **+4.3%** em 138.9k tokens.
4. **O log do motor é a única fonte de verdade.** Harness SSE inicial reportou **103.3 / 128.6 tok/s** em vez de **47.8 / 45.5**.
5. **Unlock é real mas volátil.** GEMM **48.66 / 48.64 / 48.77 TF/s** FP16-acc; estado não sobrevive ao desligamento.
6. **Silício desbloqueado compra prefill, não decode.** Prefill **+6.8 / +8.9 / +8.7 / +7.6%**; decode dentro do ruído.
7. **Duas classes de números nunca se misturam.** `engine` vs `client`.

## Hardware e software

| Componente | Detalhe |
| --- | --- |
| **GPU** | ASUS GeForce **RTX 3060 12 GB**, GA106, PCI `10de:2504`, vBIOS `94.06.2f.00.cb`, **170 W**, driver **616.92**. |
| **PCIe** | **Gen3 x16** em todas as medições. |
| **CPU** | AMD **Ryzen 7 5700G**, 8c/16t. Pool de experts CPU: **7 workers em 8 núcleos físicos**, ~**68–74 µs** por expert perdido. |
| **RAM** | 2×32 GB Patriot 3200 C16 a **3000 MT/s**. |
| **OS / Motor** | Windows 10 Pro 19045, Secure Boot off. Strata app **0.2.8**, engine **0.1.54**, CUDA 13. |

## Modelo e configuração

| Campo | Valor |
| --- | --- |
| **Modelo** | Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS** |
| **Formato** | GGUF, 2 shards, **42.9 GB** de experts, pack `iq3_xxs` |
| **Drafter** | MTP, **820 MiB** em VRAM |
| **Contexto** | **262,144** tokens |
| **KV** | `--kv q4_0 --kv-resident 32768` |
| **Cache de experts** | `--expert-cache auto` → 2,204 / 3.62 GiB (131K), 2,232 / 3.67 GiB (131K, reserve 1200), 2,089 / 3.43 GiB (262K, reserve 1200), 1,887 / 3.10 GiB (262K, reserve 1536) |

## Resultados destacados

| Caso | Prefill tok/s | Decode tok/s | Nota |
| --- | ---: | ---: | --- |
| 131K baseline (7,063 t) | 692.3 | 47.8 | No. 001 |
| 262K baseline (7,063 t) | 617.1 | 44.2 | No. 002 |
| 262K + `STRATA_ROUTE_PRIOR=1.5` | 619 | 61.0 | No. 003, +38% |
| 262K + `--prefill 7168` (34.8k) | 684.7 | — | No. 004, +6.8% |
| 262K + `--prefill 7168` (138.9k) | 668.7 | — | No. 004, +4.3% |

**Unlock (non-anchor, volátil):** GEMM FP16-acc **48.66 / 48.64 / 48.77 TF/s**; prefill Strata **+6.8–8.9%**; decode dentro do ruído. Estado não sobrevive ao desligamento.

## Linhagem da frota

[rtx3060-strata-tuning](https://github.com/ildargiv/rtx3060-strata-tuning) (12 GB) → [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) → [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) / [ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

## Licença

Texto, scripts, configs, resultados: [MIT](../../LICENSE). Pesos do modelo e componentes NVIDIA mantêm suas licenças.

## Traduções

[Español](../es/README.md) · [Português](README.md) · [Français](../fr/README.md) · [Deutsch](../de/README.md) · [简体中文](../zh-Hans/README.md) · [हिन्दी](../hi/README.md) · [العربية](../ar/README.md) · [Русский](../ru/README.md). O inglês é canônico; os números são idênticos.

## Contribuindo

Siga [`RULES.md`](../../RULES.md) e [`TEMPLATE.md`](../../TEMPLATE.md): capture raw primeiro, nunca invente números, escreva `not measured`, cada falha precisa *como reconhecer* + *o que fazer em vez disso* + classe, append-only, uma linha em `feed.jsonl`.
