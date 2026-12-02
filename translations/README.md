# translations/

Additional **popular-language** translations of the quality English description. **English is the
canonical source-of-truth.** Append-only originals, raw `results/`/`evidence/`/`configs/`, measured
numbers, engine output, `journal/feed.jsonl`, `RULES.md`, `TEMPLATE.md`, `GLOSSARY.md`, `SEO.md`,
and journal entries remain **canonical English**; translations are faithful renderings and **do
not change any number** or invent data. Technical terms, command flags, model/engine names, units,
and quoted engine output are kept verbatim. Where a term is localized, the English original is kept
in parentheses. `RULES`/`TEMPLATE`/`GLOSSARY` are intentionally **not** translated (append-only +
schema stability); read them in English.

**Languages (top-8 popular, ISO 639-1 / BCP-47):**
`es` Spanish · `pt` Portuguese · `fr` French · `de` German · `zh-Hans` Chinese (Simplified) ·
`hi` Hindi · `ar` Arabic · `ru` Russian.

**Per language `<lang>/`:**
- `README.md` — translated main description.
- `FAQ.md` — translated FAQ.

**Canonical:** `../README.md`, `../FAQ.md`, `../RULES.md`, `../TEMPLATE.md`, `../GLOSSARY.md`,
`../WORKING.md`, `../DEAD-ENDS.md`, `../SEO.md`, `../journal/`, `../journal/feed.jsonl`. The site
`site/` is English plus `hreflang` alternates; translated pages are generated from these files.
Machine data stays in original form. Regenerating `site/` does not regenerate `translations/`.

Report translation issues; corrections to **numbers** are canonical-English append-only `correction`
entries, not silent edits to translations.
