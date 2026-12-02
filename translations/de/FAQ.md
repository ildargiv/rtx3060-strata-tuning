> Englisch (US) ist die kanonische Version: [README](../../README.md) · [FAQ](../../FAQ.md). Keine Zahl geändert.

# FAQ

**Was ist das?** Append-only Flight Log für LLM-Inferenz auf einer **ASUS RTX 3060 12 GB** (Ampere GA106, `sm_86`), Strata 0.1.54, Windows. Maintainer: [ildargiv](https://github.com/ildargiv).

**42.9 GB Modell auf 12 GB?** Ja. Experten aus RAM gestreamt; 262,144 Kontext mit `--kv q4_0 --kv-resident 32768`.

**Wichtigste Einstellung?** `STRATA_ROUTE_PRIOR=1.5` (Env-Var): Decode **44.2 → 61.0 tok/s** (+38%), Hit **61.6% → 91.6%**, PCIe-Miss **6.3% → 1.0%**. Qualitätsrisiko nicht bewertet.

**Expert-Cache?** 2,204/3.62 GiB (131K, res1200); 2,232/3.67 (131K, res1200); 2,089/3.43 (262K, res1200); 1,887/3.10 (262K, res1536).

**Unlock?** Volatil (RAM, kein Flash). GEMM **48.66/48.64/48.77 TF/s** FP16-acc. Strata Prefill **+6.8–8.9%**, Decode Rauschen. Locked GEMM `not measured`.

**engine vs client?** `engine` = Log-Timings; `client` = HTTP/SSE. Nie mischen.

**SSE-Fehler?** Früher Harness: 103.3/128.6 statt 47.8/45.5 tok/s; Dateien in `results/methodology-failures/`.

**Daten/Lizenz?** `journal/feed.jsonl`, `results/raw/*.json`, `sitemap.xml`, `llms.txt`. [MIT](../../LICENSE). V100-Geschwister: 32GB/16GB Repos.
