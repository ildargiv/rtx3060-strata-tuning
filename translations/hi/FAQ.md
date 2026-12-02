> अंग्रेज़ी (US) मानक संस्करण: [README](../../README.md) · [FAQ](../../FAQ.md)। संख्या बदली नहीं।

# FAQ

**यह क्या है?** **ASUS RTX 3060 12 GB** (Ampere GA106, `sm_86`) पर Strata 0.1.54/Windows LLM इन्फ़रेंस का append-only फ़्लाइट लॉग। [ildargiv](https://github.com/ildargiv).

**12 GB पर 42.9 GB मॉडल?** हाँ। experts RAM से stream; 262,144 संदर्भ `--kv q4_0 --kv-resident 32768` के साथ।

**मुख्य सेटिंग?** `STRATA_ROUTE_PRIOR=1.5`: decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, PCIe miss **6.3% → 1.0%**।

**Expert cache?** 2,204/3.62 GiB (131K,res1200); 2,232/3.67 (131K,res1200); 2,089/3.43 (262K,res1200); 1,887/3.10 (262K,res1536)。

**Unlock?** अस्थायी RAM, flash नहीं। GEMM **48.66/48.64/48.77 TF/s** FP16-acc। Strata prefill **+6.8–8.9%**, decode शोर। Locked GEMM `not measured`।

**engine vs client?** engine = लॉग टाइमिंग; client = HTTP/SSE। न मिलाएँ।

**डेटा/लाइसेंस?** `journal/feed.jsonl`, `results/raw/*.json`, [MIT](../../LICENSE)। V100: 32GB/16GB repos।
