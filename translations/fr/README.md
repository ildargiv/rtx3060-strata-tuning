> L'anglais (US) est la version canonique : [README](../../README.md) · [FAQ](../../FAQ.md). Ceci est une traduction fidèle ; aucun chiffre n'a été modifié.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86) : Qwen3.8-Flash-Next IQ3_XXS sur Strata

> **Un journal de bord ouvert, append-only, orienté mesures, pour l'inférence LLM sur un GPU grand public 12 GB.**
> Benchmarks datés de **Qwen3.8-Flash-Next IQ3_XXS** — un modèle Mixture-of-Experts de 42.9 GB avec cache d'experts en VRAM — sur le moteur **Strata** sous Windows. Chaque chiffre renvoie aux données brutes. Les échecs sont des entrées de première classe. MIT.

**Réponse courte :** une ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) fait tourner Qwen3.8-Flash-Next IQ3_XXS au contexte complet **262,144** avec `--kv q4_0 --kv-resident 32768`. Decode **44.2 tok/s** à 262K et **47.8 tok/s** à 131K ; le plus gros gain : `STRATA_ROUTE_PRIOR=1.5`, qui fait passer le decode **44.2 → 61.0 tok/s** (+38%), le hit rate **61.6% → 91.6%**, les miss PCIe **6.3% → 1.0%**. `--prefill 7168` fixe : **+6.8% / +4.3%** sur prompts longs. Un unlock volatile en RAM a atteint **48.66 / 48.64 / 48.77 TF/s** FP16-acc (plafond GA106) et donné **+6.8–8.9%** de prefill Strata ; decode dans le bruit.

- **Quoi :** flight log, pas un benchmark ponctuel — entrées datées, append-only, données brutes.
- **Ligne ancre :** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows).
- **Règles :** [`RULES.md`](../../RULES.md) · **Modèle :** [`TEMPLATE.md`](../../TEMPLATE.md) · **Glossaire :** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ :** [`FAQ.md`](FAQ.md)
- **Réglages prouvés :** [`WORKING.md`](../../WORKING.md) · **Impasse :** [`DEAD-ENDS.md`](../../DEAD-ENDS.md)
- **Index/feed :** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)

**Dernière mise à jour :** 2026-12-02 · **Dernière entrée :** [008](../../journal/entries/008.md) · **Entrées :** 8

## Points clés

1. **12 GB tient un MoE 42.9 GB à 262K.** Contexte complet **262,144**.
2. **Le routage, pas la spéculation.** `STRATA_ROUTE_PRIOR=1.5` : decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, miss PCIe **6.3% → 1.0%**.
3. **Prefill fixe sur prompts longs.** `--prefill 7168` : **+6.8%** (34.8k) / **+4.3%** (138.9k).
4. **Le log moteur est la vérité.** Harness SSE a rapporté **103.3 / 128.6** au lieu de **47.8 / 45.5** tok/s.
5. **Unlock réel mais volatil.** GEMM **48.66 / 48.64 / 48.77 TF/s** FP16-acc ; l'état ne survit pas à la mise hors tension.
6. **L'unlock achète du prefill, pas du decode.** Prefill **+6.8–8.9%** ; decode dans le bruit.

## Matériel / Modèle

| Composant | Détail |
| --- | --- |
| **GPU** | ASUS RTX 3060 12 GB, GA106, `10de:2504`, vBIOS `94.06.2f.00.cb`, 170 W, driver 616.92, PCIe Gen3 x16 |
| **CPU/RAM** | Ryzen 7 5700G, 2×32 GB 3000 MT/s, Windows 10 Pro 19045 |
| **Modèle** | Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS, 42.9 GB, MTP 820 MiB, 262,144 contexte, `--kv q4_0 --kv-resident 32768` |
| **Moteur** | Strata app 0.2.8, engine 0.1.54, CUDA 13 |

## Résultats

| Cas | Prefill tok/s | Decode tok/s | Note |
| --- | ---: | ---: | --- |
| 131K baseline | 692.3 | 47.8 | No. 001 |
| 262K baseline | 617.1 | 44.2 | No. 002 |
| 262K + `STRATA_ROUTE_PRIOR=1.5` | 619 | 61.0 | No. 003, +38% |
| 262K + `--prefill 7168` (34.8k) | 684.7 | — | No. 004, +6.8% |
| 262K + `--prefill 7168` (138.9k) | 668.7 | — | No. 004, +4.3% |

**Unlock (non-ancre, volatile) :** GEMM FP16-acc **48.66/48.64/48.77 TF/s** ; prefill **+6.8–8.9%** ; decode bruit.

## Lignée de la flotte

[rtx3060-strata-tuning](https://github.com/ildargiv/rtx3060-strata-tuning) (12 GB) → [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) → [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) / [ai-flight-log-v100-16gb](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

## Licence / Traductions / Contribuer

[MIT](../../LICENSE). Traductions : [ES](../es/README.md) · [PT](../pt/README.md) · [FR](README.md) · [DE](../de/README.md) · [ZH](../zh-Hans/README.md) · [HI](../hi/README.md) · [AR](../ar/README.md) · [RU](../ru/README.md). Contribuer via [`RULES.md`](../../RULES.md) + [`TEMPLATE.md`](../../TEMPLATE.md).
