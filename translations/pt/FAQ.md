> O inglês (US) é a versão canônica: [README](../../README.md) · [FAQ](../../FAQ.md). Esta é uma tradução fiel; nenhum número foi alterado.

# Perguntas frequentes

**O que é AI Flight Log — RTX 3060 12 GB?**
Um diário de voo aberto, append-only e baseado em medição de inferência LLM em uma única **ASUS GeForce RTX 3060 12 GB** (Ampere GA106, `sm_86`). Registra benchmarks datados de **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB de experts) no motor **Strata** no Windows. MIT. Mantenedor: [ildargiv](https://github.com/ildargiv).

**Uma RTX 3060 12 GB pode rodar um modelo de 42.9 GB?**
Sim. O modelo é transmitido da RAM do sistema; 12 GB de VRAM guardam cache de experts, KV streaming, pesos de atenção e drafter MTP. Contexto completo **262,144** funciona com `--kv q4_0 --kv-resident 32768` no Strata 0.1.54 / Windows 10.

**Qual é o ajuste mais importante?**
`STRATA_ROUTE_PRIOR=1.5` (variável de ambiente). Decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, misses PCIe **6.3% → 1.0%**. Risco de qualidade em runs agênticos longos documentado pelo Strata; **não avaliado** aqui.

**Qual o tamanho da cache de experts em 12 GB?**
**2,204 / 3.62 GiB** e **2,232 / 3.67 GiB** em 131K (reserve 1200); **2,089 / 3.43 GiB** em 262K (reserve 1200); **1,887 / 3.10 GiB** em 262K (reserve 1536). Depende de contexto **e** reserva.

**Driver e OS?**
NVIDIA **616.92**, Windows 10 Pro 19045, Secure Boot off, CUDA 13 embutido. Todas as medições em PCIe **Gen3 x16**.

**Modelo e quantização?**
Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS**, GGUF, 2 shards, **42.9 GB** experts, pack `iq3_xxs`, MTP 820 MiB, contexto **262,144**, `--kv q4_0 --kv-resident 32768`.

**"engine" vs "client"?**
`engine` = tempos internos do log do motor. `client` = TTFT + tok/s via HTTP/SSE. Nunca misturar.

**Por que os primeiros números de decode estavam errados?**
Harness SSE mediu pelo tempo até o primeiro chunk; servidor emite em ondas, gerando **103.3 / 128.6 tok/s** em vez de **47.8 / 45.5**. Arquivos errados mantidos em `results/methodology-failures/`.

**O unlock ajuda?**
Hardware: GEMM **48.66 / 48.64 / 48.77 TF/s** FP16-acc (teto GA106, limitado a 170 W). Strata: prefill **+6.8 / +8.9 / +8.7 / +7.6%**, decode dentro do ruído. Estado **volátil em RAM**, não sobrevive ao desligamento.

**Unlock é permanente?**
Não. Transação pre-boot em RAM, nada gravado na flash; perdido ao desligar/reinicializar.

**Por que GEMM locked é `not measured`?**
Placa foi desbloqueada antes de baseline locked; estado não sobrevive ao desligamento. Registrado como lacuna.

**Posso reproduzir?**
Use `configs/strata-agent.json` ou `configs/strata-fast.json`; leia do log do motor. Raw em `results/`, `configs/`, `scripts/`.

**Dados legíveis por máquina?**
`journal/feed.jsonl`, `results/raw/*.json`, `sitemap.xml`, `llms.txt`, JSON-LD.

**Versões V100?** [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) e [`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

**Licença?** [MIT](../../LICENSE) © 2026 Ildar Gaisin.
