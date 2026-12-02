> 英文（US）为规范版本：[README](../../README.md) · [FAQ](../../FAQ.md)。忠实翻译；所有数字未改动。

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86)：Strata 上的 Qwen3.8-Flash-Next IQ3_XXS

> **面向 12 GB 消费级 GPU 的开放、append-only、以测量为先的 LLM 推理飞行日志。**
> 记录 **Qwen3.8-Flash-Next IQ3_XXS**（42.9 GB 专家，VRAM 专家缓存）在 Windows 上通过 **Strata** 引擎运行的带日期基准。每个数字可追溯到原始证据。失败也是一等条目。MIT。

**简要：** ASUS RTX 3060 12 GB（GA106, `sm_86`, 170 W）可在完整 **262,144** 上下文运行 Qwen3.8-Flash-Next IQ3_XXS（`--kv q4_0 --kv-resident 32768`）。262K decode **44.2 tok/s**，131K **47.8 tok/s**。最大收益：`STRATA_ROUTE_PRIOR=1.5`（环境变量）使 decode **44.2 → 61.0 tok/s**（+38%），专家命中 **61.6% → 91.6%**，PCIe miss **6.3% → 1.0%**。固定 `--prefill 7168` 在长 prompt 上带来 **+6.8% / +4.3%** prefill。易失性 RAM unlock 达到 GA106 GEMM 上限 **48.66/48.64/48.77 TF/s** FP16-acc，Strata prefill **+6.8–8.9%**，decode 在噪声内。

**锚定线：** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows)。规则 [`RULES.md`](../../RULES.md)，模板 [`TEMPLATE.md`](../../TEMPLATE.md)，配置 [`WORKING.md`](../../WORKING.md)，死胡同 [`DEAD-ENDS.md`](../../DEAD-ENDS.md)，索引 [`journal/README.md`](../../journal/README.md)。

**关键结果：** 131K 692.3/47.8（No.001）；262K 617.1/44.2（No.002）；+Route Prior 619/61.0（No.003）；prefill 7168 +6.8%/+4.3%（No.004）。Unlock（非锚定、易失）：prefill +6.8–8.9%，decode 噪声内（No.006/007）。

**许可：** [MIT](../../LICENSE)。翻译：ES/PT/FR/DE/ZH/HI/AR/RU。英文规范。
