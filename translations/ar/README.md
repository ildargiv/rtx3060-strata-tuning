> الإنجليزية (US) هي النسخة المعتمدة: [README](../../README.md) · [FAQ](../../FAQ.md). ترجمة دقيقة؛ لم تتغير أي أرقام.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS على Strata

> **سجل طيران مفتوح، append-only، قائم على القياس لاستدلال LLM على GPU استهلاكية 12 GB.**
> معايير مؤرخة لـ **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB خبراء، ذاكرة خبراء في VRAM) على محرك **Strata** تحت Windows. كل رقم مرتبط بالبيانات الخام. الإخفاقات مدخلات من الدرجة الأولى. MIT.

**باختصار:** ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) تشغّل السياق الكامل **262,144** مع `--kv q4_0 --kv-resident 32768`. Decode **44.2 tok/s** عند 262K و **47.8 tok/s** عند 131K. أكبر ربح: `STRATA_ROUTE_PRIOR=1.5` (متغير بيئة) → decode **44.2 → 61.0 tok/s** (+38%)، hit **61.6% → 91.6%**، PCIe miss **6.3% → 1.0%**. `--prefill 7168`: **+6.8% / +4.3%** للمطالبات الطويلة. فتح مؤقت في RAM: GEMM **48.66/48.64/48.77 TF/s** FP16-acc، prefill Strata **+6.8–8.9%**، decode ضمن الضوضاء.

**خط المرجع:** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows). راجع [`RULES.md`](../../RULES.md)، [`WORKING.md`](../../WORKING.md)، [`DEAD-ENDS.md`](../../DEAD-ENDS.md)، [`journal/README.md`](../../journal/README.md).

**نتائج رئيسية:** 131K 692.3/47.8 (No.001)؛ 262K 617.1/44.2 (No.002)؛ +Route Prior 619/61.0 (No.003)؛ prefill 7168 +6.8%/+4.3% (No.004)؛ unlock prefill +6.8–8.9% (No.006/007).

**الترخيص:** [MIT](../../LICENSE). الترجمات: ES/PT/FR/DE/ZH/HI/AR/RU. الإنجليزية معتمدة.
