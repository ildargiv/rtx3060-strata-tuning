> 英文（US）为规范版本：[README](../../README.md) · [FAQ](../../FAQ.md)。数字未改动。

# FAQ

**这是什么？** 在 **ASUS RTX 3060 12 GB**（Ampere GA106, `sm_86`）上用 Strata 0.1.54/Windows 跑 LLM 的 append-only 飞行日志。维护者：[ildargiv](https://github.com/ildargiv)。

**12 GB 能跑 42.9 GB 模型？** 能。专家从系统 RAM 流式加载；262,144 上下文可用（`--kv q4_0 --kv-resident 32768`）。

**最重要设置？** `STRATA_ROUTE_PRIOR=1.5`（环境变量）：decode **44.2 → 61.0 tok/s**（+38%），命中 **61.6% → 91.6%**，PCIe miss **6.3% → 1.0%**。长 agentic 质量风险未评估。

**专家缓存大小？** 2,204/3.62 GiB（131K,res1200）；2,232/3.67（131K,res1200）；2,089/3.43（262K,res1200）；1,887/3.10（262K,res1536）。

**Unlock？** 易失性 RAM 事务，不写 flash。GEMM **48.66/48.64/48.77 TF/s** FP16-acc。Strata prefill **+6.8–8.9%**，decode 噪声内。Locked GEMM `not measured`。

**engine vs client？** engine = 引擎日志计时；client = HTTP/SSE。不可混用。

**早期 decode 为什么错？** SSE harness 按首个 chunk 计时：103.3/128.6 而非 47.8/45.5；错误文件保留在 `results/methodology-failures/`。

**数据/许可？** `journal/feed.jsonl`、`results/raw/*.json`、`sitemap.xml`、`llms.txt`。[MIT](../../LICENSE)。V100 兄弟仓库：32GB/16GB。
