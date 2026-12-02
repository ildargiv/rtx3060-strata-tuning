> Englisch (US) ist die kanonische Version: [README](../../README.md) · [FAQ](../../FAQ.md). Getreue Übersetzung; keine Zahl geändert.

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Qwen3.8-Flash-Next IQ3_XXS auf Strata

> **Offenes, append-only, messungsorientiertes Flight Log für LLM-Inferenz auf einer Consumer-GPU (12 GB).**
> Datierte Benchmarks von **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB Experten, VRAM-Expert-Cache) auf **Strata** unter Windows. Rohdaten verlinkt. Misserfolge sind Einträge erster Klasse. MIT.

**Kurz:** ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W), voller Kontext **262,144** mit `--kv q4_0 --kv-resident 32768`. Decode **44.2 tok/s** (262K), **47.8 tok/s** (131K). Größter Gewinn: `STRATA_ROUTE_PRIOR=1.5` → Decode **44.2 → 61.0 tok/s** (+38%), Hit **61.6% → 91.6%**, PCIe-Miss **6.3% → 1.0%**. `--prefill 7168`: **+6.8% / +4.3%** bei langen Prompts. Volatiler RAM-Unlock erreichte **48.66/48.64/48.77 TF/s** FP16-acc (GA106-Limit) und **+6.8–8.9%** Prefill; Decode im Rauschen.

**Ankerlinie:** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows). Regeln: [`RULES.md`](../../RULES.md), Vorlage: [`TEMPLATE.md`](../../TEMPLATE.md), Arbeitskonfigurationen: [`WORKING.md`](../../WORKING.md), Sackgassen: [`DEAD-ENDS.md`](../../DEAD-ENDS.md). Index: [`journal/INDEX.md`](../../journal/INDEX.md), Feed: [`journal/feed.jsonl`](../../journal/feed.jsonl).

**Wichtigste Ergebnisse:** 131K Prefill 692.3/Decode 47.8 (No.001); 262K 617.1/44.2 (No.002); +Route Prior 1.5 619/61.0 (No.003); Prefill 7168 +6.8%/+4.3% (No.004). Unlock (nicht-Anker, volatil): Prefill +6.8–8.9%, Decode Rauschen (No.006/007).

**Lizenz:** [MIT](../../LICENSE). Übersetzungen in `../es`, `../pt`, `../fr`, `../de`, `../zh-Hans`, `../hi`, `../ar`, `../ru`. Englisch ist kanonisch.
