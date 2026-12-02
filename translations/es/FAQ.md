> El inglés (US) es la versión canónica: [README](../../README.md) · [FAQ](../../FAQ.md). Esta es una traducción fiel; ninguna cifra se ha modificado.

# Preguntas frecuentes

**¿Qué es AI Flight Log — RTX 3060 12 GB?**
Una bitácora abierta, append-only y basada en medición de inferencia LLM en una sola **ASUS GeForce RTX 3060 12 GB** (Ampere GA106, `sm_86`). Registra benchmarks con fecha de **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB de expertos) en el motor **Strata** bajo Windows, con evidencia en bruto y feed legible por máquina. MIT. Mantenedor: [ildargiv](https://github.com/ildargiv).

**¿Puede una RTX 3060 12 GB ejecutar un modelo de 42.9 GB?**
Sí. El modelo se transmite desde la RAM del sistema; 12 GB de VRAM contienen la caché de expertos, KV streaming, pesos de atención y el drafter MTP. El contexto completo **262,144** funciona con `--kv q4_0 --kv-resident 32768` en Strata 0.1.54 / Windows 10.

**¿Cuál es el ajuste más importante?**
`STRATA_ROUTE_PRIOR=1.5` (variable de entorno, no argumento de lanzamiento). Decode **44.2 → 61.0 tok/s** (+38%), hit de expertos **61.6% → 91.6%**, fallos PCIe **6.3% → 1.0%**. Strata documenta riesgo de calidad en corridas agénticas largas; aquí **no se evaluó**.

**¿Qué es la caché de expertos y qué tamaño tiene en 12 GB?**
Caché VRAM de expertos MoE (`--expert-cache auto`). Medido: **2,204 / 3.62 GiB** y **2,232 / 3.67 GiB** a 131K (reserve 1200); **2,089 / 3.43 GiB** a 262K (reserve 1200); **1,887 / 3.10 GiB** a 262K (reserve 1536). El tamaño depende de contexto **y** reserva.

**¿Qué driver y OS?**
NVIDIA driver **616.92** en **Windows 10 Pro 19045**, Secure Boot off. El motor incluye runtime CUDA 13. Todas las mediciones en PCIe **Gen3 x16**.

**¿Qué modelo y cuantización?**
Qwen3.8-Flash-Next GSQ-RCO **IQ3_XXS**, GGUF, 2 shards, **42.9 GB** de expertos, pack `iq3_xxs`, MTP 820 MiB, contexto **262,144**, `--kv q4_0 --kv-resident 32768`.

**¿Qué significan las clases "engine" y "client"?**
`engine` = tiempos internos del motor desde la línea de log. `client` = TTFT + tok/s por HTTP/SSE. Nunca se mezclan; client prefill < engine prefill.

**¿Por qué los primeros números de decode estaban mal?**
El primer harness midió decode por el tiempo hasta el primer chunk SSE; el servidor emite en oleadas, produciendo **103.3 / 128.6 tok/s** en vez de **47.8 / 45.5** del log del motor. Los archivos erróneos se conservan en `results/methodology-failures/`.

**¿Ayuda el unlock?**
A nivel hardware: GEMM **48.66 / 48.64 / 48.77 TF/s** FP16-acc (techo GA106, limitado por 170 W). En Strata: prefill **+6.8 / +8.9 / +8.7 / +7.6%**, decode dentro del ruido. El estado es **volátil en RAM** y no sobrevive al apagado.

**¿El unlock es permanente/seguro?**
No es permanente: es una transacción pre-boot en RAM, no se escribe en la flash; se pierde al apagar o reinicializar. La entrada 006 registra las puertas y la sesión limpia RUN10.

**¿Por qué el GEMM en estado locked es `not measured`?**
La tarjeta se desbloqueó antes de tomar una línea base locked, y el estado no sobrevive al apagado. Se registra como hueco, no se estima.

**¿Puedo reproducirlo?**
Usa `configs/strata-agent.json` o `configs/strata-fast.json`, lee decode/prefill del log del motor. Raw en `results/`, `configs/`, `scripts/`.

**¿Hay datos legibles por máquina?**
`journal/feed.jsonl`, `results/raw/*.json`, `sitemap.xml`, `llms.txt`, JSON-LD.

**¿Dónde están las versiones V100?**
Hermanos [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) (32 GB) y [`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb) (16 GB).

**¿Licencia?** [MIT](../../LICENSE) © 2026 Ildar Gaisin.
