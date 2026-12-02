# SEO & GEO optimization

How this repo and its website are optimized for **classic search engines** (SEO) and **generative
answer engines** (GEO — being found, understood, and cited by AI). Site source: `site/`, generated
by `tools/build_site.py`. Base URL (canonical): `https://ildargiv.github.io/rtx3060-strata-tuning`
(override `SITE_BASE_URL`). **Original data only; no invented facts or images.**

## SEO (search)

- **Unique titles** (< ~60 chars) + **meta description** (~150–160 chars) per page; keyword-rich, natural.
- **Canonical URLs**; `lang="en"`; semantic HTML5 (`header/nav/main/article/section/footer`, `h1`→`h4`, tables, `code`, `blockquote`).
- **Open Graph** + **Twitter Card** metadata; `theme-color`; `viewport`; `robots`; `author`.
- **`robots.txt`** allows all crawlers (incl. AI) + `sitemap`; **`sitemap.xml`** with `lastmod`.
- **Internal linking**: TOC, cross-links README↔RULES↔TEMPLATE↔GLOSSARY↔FAQ↔WORKING↔DEAD-ENDS↔journal↔entries↔raw↔sibling.
- **Performance**: static, no JS required, minimal CSS, no external fonts/images, no trackers.
- **Accessibility**: skip link, `aria`, `scope`, `caption`, sufficient contrast, `prefers-reduced-motion`, responsive.
- **Content**: answer-first; `TL;DR`; FAQ; consistent terminology (`GLOSSARY.md`); original data; dated.
- **Structured data** (`application/ld+json`, schema.org): `Organization`, `WebSite`, `Dataset`,
  `SoftwareSourceCode`, `Article`, `BreadcrumbList`, `FAQPage`, `ItemList`.
- **Hreflang**: the home and FAQ pages declare alternates for `en`, `es`, `pt`, `fr`, `de`,
  `zh-Hans`, `hi`, `ar`, `ru`, plus `x-default`; each translated page declares its own `lang`
  (and `dir="rtl"` for Arabic).

## GEO (generative engines)

- **Answer capsules**: concise, self-contained facts; stable entity names; explicit units; dates.
- **Entity clarity**: one canonical name per thing (see `GLOSSARY.md`); aliases noted; no ambiguity
  (`ASUS RTX 3060 12 GB`, `Ampere GA106 sm_86`, `Qwen3.8-Flash-Next IQ3_XXS`, `Strata`, `anchor`,
  `non-anchor`).
- **Citable facts + raw sources**: every number links to `results/`, `evidence/`, `configs/`, entry;
  license; author; canonical.
- **Machine-readable**: `journal/feed.jsonl` (schema in `RULES.md`), `results/raw/*.json`, JSON-LD,
  sitemap.
- **`llms.txt`** + **`llms-full.txt`**: curated map + full text for LLMs (llmstxt.org style).
- **AI-crawler friendly `robots.txt`**: explicitly allow `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`,
  `Google-Extended`, `Googlebot`, `Bingbot`, `ClaudeBot`, `Claude-Web`, `PerplexityBot`, `CCBot`,
  `Applebot`, etc.
- **Freshness**: `dateModified`, "Last updated", append-only dated entries; corrections are new entries.
- **Honesty/calibration**: `engine` vs `client`, `n=4`, `within noise <3 tok/s`, `not measured`,
  `non-anchor`, uncontrolled-comparison warnings, `not evaluated`, no fabricated data.
- **FAQ + glossary** mirror likely questions; consistent keywords; no keyword stuffing (hidden block
  in README is reference only).

## Keywords (natural; includes model + engine names)

RTX 3060 12GB LLM inference · ASUS RTX 3060 12GB · NVIDIA RTX 3060 12GB · Ampere GA106 · sm_86 ·
Qwen3.8-Flash-Next IQ3_XXS · Qwen3.8-Flash-Next · GSQ-RCO · IQ3_XXS · GGUF · 42.9GB MoE model on
12GB VRAM · Mixture-of-Experts · MoE · expert cache · Strata engine · Strata 0.1.54 · Windows 10 ·
`STRATA_ROUTE_PRIOR` · `--prefill 7168` · `--kv q4_0` · `--kv-resident 32768` · 262144 context ·
speculative decoding · MTP · GA106 unlock · UEFI in-RAM unlock · GEMM TF/s · FP16 accumulate ·
170 W power limit · Ryzen 7 5700G · PCIe Gen3 x16 · LLM flight log · append-only benchmark ·
engine class · client class · n=4 · within noise · not measured.

## Build

```bash
pip install markdown
python tools/build_site.py            # outputs site/
SITE_BASE_URL=https://example.com python tools/build_site.py
```

Deploy `site/` to any static host / GitHub Pages. No build step is needed to *read* `site/`.
