> الإنجليزية (US) هي النسخة المعتمدة: [README](../../README.md) · [FAQ](../../FAQ.md). لا تغيير في الأرقام.

# FAQ

**ما هذا؟** سجل طيران append-only لاستدلال LLM على **ASUS RTX 3060 12 GB** (Ampere GA106, `sm_86`) مع Strata 0.1.54/Windows. [ildargiv](https://github.com/ildargiv).

**42.9 GB على 12 GB؟** نعم. بث الخبراء من RAM؛ سياق 262,144 مع `--kv q4_0 --kv-resident 32768`.

**أهم إعداد؟** `STRATA_ROUTE_PRIOR=1.5`: decode **44.2 → 61.0 tok/s** (+38%)، hit **61.6% → 91.6%**، PCIe miss **6.3% → 1.0%**.

**ذاكرة الخبراء؟** 2,204/3.62 GiB (131K,res1200)؛ 2,232/3.67 (131K,res1200)؛ 2,089/3.43 (262K,res1200)؛ 1,887/3.10 (262K,res1536).

**Unlock؟** مؤقت في RAM، لا يُكتب على flash. GEMM **48.66/48.64/48.77 TF/s** FP16-acc. Strata prefill **+6.8–8.9%**، decode ضمن الضوضاء. Locked GEMM `not measured`.

**engine vs client؟** engine = توقيتات السجل؛ client = HTTP/SSE. لا تخلط.

**بيانات/ترخيص؟** `journal/feed.jsonl`, `results/raw/*.json`, [MIT](../../LICENSE). أشقاء V100: 32GB/16GB.
