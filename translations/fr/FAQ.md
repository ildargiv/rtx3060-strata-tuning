> L'anglais (US) est la version canonique : [README](../../README.md) · [FAQ](../../FAQ.md). Ceci est une traduction fidèle ; aucun chiffre n'a été modifié.

# FAQ

**Qu'est-ce que AI Flight Log — RTX 3060 12 GB ?**
Un journal ouvert, append-only, orienté mesures, pour l'inférence LLM sur une **ASUS GeForce RTX 3060 12 GB** (Ampere GA106, `sm_86`). Benchmarks datés de **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB d'experts) sur **Strata** sous Windows. MIT. Mainteneur : [ildargiv](https://github.com/ildargiv).

**Une RTX 3060 12 GB peut-elle faire tourner un modèle de 42.9 GB ?**
Oui. Modèle streamé depuis la RAM ; 12 GB VRAM pour cache d'experts, KV streaming, attention, drafter MTP. Contexte complet **262,144** avec `--kv q4_0 --kv-resident 32768` sur Strata 0.1.54 / Windows 10.

**Le réglage le plus important ?**
`STRATA_ROUTE_PRIOR=1.5` (variable d'environnement). Decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, miss PCIe **6.3% → 1.0%**. Risque qualité long agentic documenté par Strata ; **non évalué** ici.

**Taille du cache d'experts ?**
**2,204/3.62 GiB** et **2,232/3.67 GiB** à 131K (reserve 1200) ; **2,089/3.43 GiB** à 262K (reserve 1200) ; **1,887/3.10 GiB** à 262K (reserve 1536).

**Driver / OS ?** NVIDIA **616.92**, Windows 10 Pro 19045, Secure Boot off, CUDA 13 bundlé, PCIe Gen3 x16.

**Modèle / quant ?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS**, GGUF, 2 shards, **42.9 GB**, `iq3_xxs`, MTP 820 MiB, 262,144, `--kv q4_0 --kv-resident 32768`.

**engine vs client ?** `engine` = timings log moteur ; `client` = TTFT + tok/s HTTP/SSE. Jamais mélangés.

**Pourquoi les premiers chiffres decode étaient faux ?** Harness SSE mesurait au premier chunk ; **103.3/128.6** au lieu de **47.8/45.5**. Fichiers conservés dans `results/methodology-failures/`.

**L'unlock aide ?** GEMM **48.66/48.64/48.77 TF/s** FP16-acc (plafond GA106, 170 W). Strata prefill **+6.8–8.9%**, decode bruit. État **volatil en RAM**, perdu à la mise hors tension.

**Unlock permanent ?** Non. Transaction pre-boot en RAM, rien écrit en flash.

**GEMM locked `not measured` ?** Carte débloquée avant baseline locked ; état non persistant. Lacune consignée.

**Reproduire ?** `configs/strata-agent.json` ou `configs/strata-fast.json`, lire le log moteur.

**Données machine ?** `journal/feed.jsonl`, `results/raw/*.json`, `sitemap.xml`, `llms.txt`, JSON-LD.

**V100 ?** [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) (32 GB), [`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

**Licence ?** [MIT](../../LICENSE) © 2026 Ildar Gaisin.
