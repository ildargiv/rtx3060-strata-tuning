> अंग्रेज़ी (US) मानक संस्करण है: [README](../../README.md) · [FAQ](../../FAQ.md)। निष्ठावान अनुवाद; कोई संख्या बदली नहीं।

# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86): Strata पर Qwen3.8-Flash-Next IQ3_XXS

> **12 GB उपभोक्ता GPU पर LLM इन्फ़रेंस का खुला, append-only, मापन-प्रथम फ़्लाइट लॉग।**
> **Qwen3.8-Flash-Next IQ3_XXS** (42.9 GB experts, VRAM expert cache) को Windows पर **Strata** इंजन में चलाने के दिनांकित बेंचमार्क। कच्चा साक्ष्य लिंक। विफलताएँ प्रथम श्रेणी प्रविष्टियाँ। MIT।

**संक्षेप:** ASUS RTX 3060 12 GB (GA106, `sm_86`, 170 W) पर पूर्ण **262,144** संदर्भ (`--kv q4_0 --kv-resident 32768`) चलता है। Decode 262K पर **44.2 tok/s**, 131K पर **47.8 tok/s**। सबसे बड़ा लाभ: `STRATA_ROUTE_PRIOR=1.5` (env var) → decode **44.2 → 61.0 tok/s** (+38%), hit **61.6% → 91.6%**, PCIe miss **6.3% → 1.0%**। `--prefill 7168`: लंबे prompt पर **+6.8% / +4.3%**। अस्थायी RAM unlock: GEMM **48.66/48.64/48.77 TF/s** FP16-acc, Strata prefill **+6.8–8.9%**, decode शोर में।

**एंकर:** ASUS RTX 3060 12 GB · Qwen3.8-Flash-Next IQ3_XXS · 262,144 · `--kv q4_0 --kv-resident 32768` · Strata 0.1.54 (Windows)। देखें [`RULES.md`](../../RULES.md), [`WORKING.md`](../../WORKING.md), [`DEAD-ENDS.md`](../../DEAD-ENDS.md), [`journal/README.md`](../../journal/README.md)।

**मुख्य परिणाम:** 131K 692.3/47.8 (No.001); 262K 617.1/44.2 (No.002); +Route Prior 619/61.0 (No.003); prefill 7168 +6.8%/+4.3% (No.004); unlock prefill +6.8–8.9% (No.006/007)।

**लाइसेंस:** [MIT](../../LICENSE)। अनुवाद: ES/PT/FR/DE/ZH/HI/AR/RU। अंग्रेज़ी मानक।
