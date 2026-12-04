#!/usr/bin/env python3
"""Static site generator for the AI Flight Log. SEO + GEO optimized. No JS required.

Source of truth: repo Markdown. Output: site/. Requires Python-Markdown (`pip install markdown`).
Usage: python tools/build_site.py [--out site] [--base URL]
Env: SITE_BASE_URL (default https://ildargiv.github.io/rtx3060-strata-tuning)
"""
import html
import json
import os
import posixpath
import re
import shutil
import sys
from datetime import date

try:
    import markdown
except ImportError:
    sys.exit("Python-Markdown required: pip install markdown")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/ildargiv/rtx3060-strata-tuning"
GH_BLOB = REPO_URL + "/blob/main/"
DEFAULT_BASE = "https://ildargiv.github.io/rtx3060-strata-tuning"

SITE_NAME = "AI Flight Log ? RTX 3060 12 GB (Ampere, GA106, sm_86): multi-model journal"
SHORT_NAME = "AI Flight Log RTX 3060"
AUTHOR = "Ildar Gaisin"
AUTHOR_GH = "https://github.com/ildargiv"
LICENSE_URL = REPO_URL + "/blob/main/LICENSE"
TAGLINE = "Append-only, measurement-first LLM-inference flight log for different models on a 12 GB ASUS RTX 3060 (Ampere GA106, sm_86): Strata and Basalt tracks, raw evidence, failures included."
KEYWORDS = ("RTX 3060 12GB LLM inference, ASUS RTX 3060 12GB, Ampere GA106, sm_86, Qwen4-35B-A3B, Basalt inference engine, "
            "Qwen3.8-Flash-Next IQ3_XXS, 42.9GB MoE model on 12GB VRAM, Mixture-of-Experts, expert cache, "
            "Strata engine, Strata 0.1.54, STRATA_ROUTE_PRIOR, prefill 7168, kv q4_0, kv-resident 32768, "
            "262144 context, speculative decoding, MTP drafter, GA106 in-RAM UEFI unlock, GEMM TF/s FP16, "
            "Windows 10 LLM inference, PCIe Gen3 x16, Ryzen 7 5700G, 170 W power limit, "
            "append-only flight log, engine class, client class, GPU inference 12GB VRAM, consumer GPU LLM")

TODAY = date.today().isoformat()

MD = markdown.Markdown(extensions=["extra", "toc", "sane_lists", "md_in_html"], output_format="html5")

CSS = ""  # loaded from assets/style.css (written separately)

# known site pages for link rewriting: source path (repo-rel) -> (site rel, label)
SITE_PAGES = {
    "README.md": "index.html",
    "RULES.md": "rules.html",
    "TEMPLATE.md": "template.html",
    "WORKING.md": "working.html",
    "DEAD-ENDS.md": "dead-ends.html",
    "GLOSSARY.md": "glossary.html",
    "FAQ.md": "faq.html",
    "SEO.md": "seo.html",
    "journal/README.md": "journal/index.html",
    "journal/feed.jsonl": "data/feed.jsonl",
}


def md_to_html(text):
    MD.reset()
    return MD.convert(text)


def norm(path):
    return path.replace("\\", "/").lstrip("./")


def map_url(url, cur_dir, out_dir):
    """Rewrite a repo-relative Markdown link to a site link or GitHub raw."""
    if not url or url.startswith(("#", "http://", "https://", "mailto:", "tel:")):
        return url
    anchor = ""
    if "#" in url:
        url, anchor = url.split("#", 1)
        anchor = "#" + anchor
    if url == "":
        return anchor or url
    # resolve relative to source file's directory (repo-relative), producing a repo-relative target
    target = norm(os.path.normpath(os.path.join(cur_dir, url)))
    # site page?
    if target in SITE_PAGES:
        dest = SITE_PAGES[target]
    elif re.fullmatch(r"journal/entries/(\d{3})\.md", target):
        dest = "journal/" + re.fullmatch(r"journal/entries/(\d{3})\.md", target).group(1) + ".html"
    elif re.fullmatch(r"(\d{3})\.md", target) and cur_dir == "journal/entries":
        dest = "journal/" + re.fullmatch(r"(\d{3})\.md", target).group(1) + ".html"
    elif target.endswith(".md"):
        # other markdown -> github
        return GH_BLOB + target + anchor
    elif target.endswith(("LICENSE",)) or target.startswith(("results/", "logs/", "configs/", "tools/", "journal/")):
        return GH_BLOB + target + anchor
    else:
        return GH_BLOB + target + anchor
    # relative path from generated page's directory (out_dir) to dest within site
    rel = posixpath.relpath(dest, out_dir or ".")
    return rel + anchor


def rewrite_md_links(text, cur_dir, out_dir):
    pattern = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    def repl(m):
        bang, label, url = m.group(1), m.group(2), m.group(3)
        if bang:  # image: leave; no images in source
            return m.group(0)
        return f"[{label}]({map_url(url, cur_dir, out_dir)})"
    return pattern.sub(repl, text)


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def breadcrumb(base, items):
    els = []
    for i, (name, url) in enumerate(items, 1):
        els.append({"@type": "ListItem", "position": i, "name": name, "item": base + url})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}


def layout(base, *, title, description, canonical_path, body, jsonld_blocks, keywords=KEYWORDS,
           og_type="website", extra_head="", body_class="", active=""):
    canonical = base + canonical_path
    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="keywords" content="{html.escape(keywords)}">
<meta name="author" content="{html.escape(AUTHOR)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="theme-color" content="#0b3d91">
<meta name="color-scheme" content="light dark">
<meta name="generator" content="build_site.py">
<link rel="canonical" href="{html.escape(canonical)}">
<link rel="stylesheet" href="{_rel_to_root(canonical_path)}assets/style.css">
<link rel="alternate" type="application/feed+json" title="Flight-log JSONL feed" href="{_rel_to_root(canonical_path)}data/feed.jsonl">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{html.escape(SHORT_NAME)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
{extra_head}
{''.join(jsonld(b) if isinstance(b, dict) else b for b in jsonld_blocks)}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{_rel_to_root(canonical_path)}index.html">{html.escape(SHORT_NAME)}</a>
  <nav aria-label="Primary">
    <a href="{_rel_to_root(canonical_path)}index.html" {'aria-current="page"' if active=='home' else ''}>Home</a>
    <a href="{_rel_to_root(canonical_path)}journal/index.html" {'aria-current="page"' if active=='journal' else ''}>Journal</a>
    <a href="{_rel_to_root(canonical_path)}rules.html" {'aria-current="page"' if active=='rules' else ''}>Rules</a>
    <a href="{_rel_to_root(canonical_path)}glossary.html" {'aria-current="page"' if active=='glossary' else ''}>Glossary</a>
    <a href="{_rel_to_root(canonical_path)}faq.html" {'aria-current="page"' if active=='faq' else ''}>FAQ</a>
    <a href="{REPO_URL}">GitHub</a>
    <a href="{_rel_to_root(canonical_path)}data/feed.jsonl">JSONL feed</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p><strong>{html.escape(SHORT_NAME)}</strong> · {html.escape(TAGLINE)}</p>
  <p>Author: <a href="{AUTHOR_GH}">{html.escape(AUTHOR)}</a> ·
     Source: <a href="{REPO_URL}">GitHub repo</a> ·
     License: <a href="{LICENSE_URL}">MIT</a> ·
     Raw data: <a href="{REPO_URL}/tree/main/results">results</a> · <a href="{REPO_URL}/tree/main/logs">logs</a> · <a href="{REPO_URL}/tree/main/configs">configs</a> ·
     <a href="{_rel_to_root(canonical_path)}data/feed.jsonl">feed.jsonl</a></p>
  <p>English-only · measured numbers preserved · append-only · <strong>last updated {TODAY}</strong> · last journal entry 2026-12-02 (No. 012); last correction 2026-11-29 (No. 010) ·
     <a href="{_rel_to_root(canonical_path)}seo.html">SEO/GEO</a> · <a href="{_rel_to_root(canonical_path)}llms.txt">llms.txt</a> · <a href="{_rel_to_root(canonical_path)}sitemap.xml">sitemap</a></p>
</footer>
</body>
</html>
"""
    return head


def _rel_to_root(canonical_path):
    depth = canonical_path.strip("/").count("/")
    return "" if depth == 0 else "../" * depth


def render_md_page(src_rel, out_rel, *, title, description, base, cur_dir, active="", extra_jsonld=None,
                   keywords=KEYWORDS, og_type="website"):
    src = os.path.join(ROOT, src_rel)
    text = open(src, encoding="utf-8").read()
    out_dir = norm(posixpath.dirname(out_rel))
    text = rewrite_md_links(text, cur_dir, out_dir)
    body = md_to_html(text)
    blocks = list(extra_jsonld or [])
    page = layout(base, title=title, description=description, canonical_path="/" + out_rel,
                  body=body, jsonld_blocks=blocks, keywords=keywords, og_type=og_type, active=active)
    out = os.path.join(ROOT, "site", out_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    return out_rel


def plain(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("**", "").replace("__", "").replace("`", "").replace("*", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def faq_pairs(md_path):
    text = open(md_path, encoding="utf-8").read()
    pairs = []
    # questions are **...?** lines; answer = following lines until next question or EOF
    blocks = re.split(r"(?m)^(?=\*\*.+\?\*\*\s*$)", text)
    for block in blocks:
        m = re.match(r"\*\*(.+?\?)\*\*\s*\n(.*)", block, re.S)
        if not m:
            continue
        q = plain(m.group(1))
        a = plain(m.group(2))
        a = re.sub(r"(?m)^#.*$", "", a).strip()
        if q:
            pairs.append((q, a))
    return pairs


def main():
    base = os.environ.get("SITE_BASE_URL", DEFAULT_BASE).rstrip("/")
    out_dir = os.path.join(ROOT, "site")
    os.makedirs(os.path.join(out_dir, "assets"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "journal"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "data"), exist_ok=True)

    # CSS
    shutil.copyfile(os.path.join(ROOT, "tools", "site_style.css"), os.path.join(out_dir, "assets", "style.css"))

    org = {"@context": "https://schema.org", "@type": "Organization", "@id": base + "/#org",
           "name": AUTHOR, "alternateName": "ildargiv", "url": AUTHOR_GH, "sameAs": [AUTHOR_GH, REPO_URL]}
    website = {"@context": "https://schema.org", "@type": "WebSite", "@id": base + "/#website",
               "name": SITE_NAME, "alternateName": SHORT_NAME, "url": base + "/", "inLanguage": "en",
               "description": TAGLINE, "publisher": {"@id": base + "/#org"}, "license": LICENSE_URL}
    dataset = {"@context": "https://schema.org", "@type": "Dataset", "@id": base + "/#dataset",
               "name": SITE_NAME, "alternateName": SHORT_NAME, "description": TAGLINE, "url": base + "/",
               "license": LICENSE_URL, "creator": {"@id": base + "/#org"}, "author": {"@id": base + "/#org"},
               "inLanguage": "en", "dateCreated": "2026-10-31", "dateModified": TODAY,
               "keywords": KEYWORDS.split(", "),
               "isBasedOn": REPO_URL,
               "distribution": [
                   {"@type": "DataDownload", "encodingFormat": "application/x-ndjson", "contentUrl": base + "/data/feed.jsonl"},
                   {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": REPO_URL + "/tree/main/results"},
               ],
               "citation": base + "/#citation"}
    software = {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": "ab_bench.py + ab_table.py",
                "description": "Client-side A/B LLM benchmark harness (class client; TTFT + tok/s over HTTP).",
                "codeRepository": REPO_URL, "programmingLanguage": "Python", "license": LICENSE_URL,
                "author": {"@id": base + "/#org"}, "runtimePlatform": "Python 3"}

    pages = []  # for sitemap

    # HOME
    home_jsonld = [org, website, dataset, software,
                   jsonld({"@context": "https://schema.org", "@type": "FAQPage",
                           "mainEntity": [{"@type": "Question", "name": q,
                                           "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                                          for q, a in faq_pairs(os.path.join(ROOT, "FAQ.md"))]}),
                   jsonld(breadcrumb(base, [("Home", "/")]))]
    render_md_page("README.md", "index.html",
                   title=SITE_NAME + " — append-only LLM benchmark on 12 GB RTX 3060",
                   description="Open append-only flight log: Qwen3.8-Flash-Next IQ3_XXS (42.9 GB MoE) on one ASUS RTX 3060 12 GB (Ampere GA106, sm_86), Strata 0.1.54 on Windows. Route prior 1.5: decode 44.2->61.0 tok/s; 262,144 context. Raw data + machine feed. MIT.",
                   base=base, cur_dir="", active="home", extra_jsonld=home_jsonld)
    pages.append(("/index.html", TODAY, "1.0"))

    # RULES
    render_md_page("RULES.md", "rules.html", title="Flight-log rules — append-only, English, schema",
                   description="Rules for the append-only English measurement log: failure classes, noise, anchor line, engine-vs-client number classes, machine-readable feed.jsonl schema.",
                   base=base, cur_dir="", active="rules",
                   extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Rules", "/rules.html")]))])
    pages.append(("/rules.html", TODAY, "0.6"))

    # TEMPLATE
    render_md_page("TEMPLATE.md", "template.html", title="Entry template — flight-log format",
                   description="Canonical append-only entry template: conditions, config, what worked, what failed (class), numbers (engine/client, n=), conclusion, links, machine line.",
                   base=base, cur_dir="", active="", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Template", "/template.html")]))])
    pages.append(("/template.html", TODAY, "0.5"))

    # WORKING
    render_md_page("WORKING.md", "working.html", title="Working settings — RTX 3060 12 GB (copy-ready)",
                   description="Verified Strata configs for ASUS RTX 3060 12 GB: anchor 262K, route-prior fast config, prefill 7168, 131K variant, unlock notes. Every row backed by raw evidence.",
                   base=base, cur_dir="", active="working", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Working", "/working.html")]))])
    pages.append(("/working.html", TODAY, "0.7"))

    # DEAD-ENDS
    render_md_page("DEAD-ENDS.md", "dead-ends.html", title="Dead ends — RTX 3060 12 GB (do not repeat)",
                   description="Proven wrong approaches on RTX 3060 12 GB: SSE decode harness, traffic contamination, spec-min-p without hit-rate gain, unlock gotchas, slot/reserve confusion. Symptom, diagnosis, do instead.",
                   base=base, cur_dir="", active="dead-ends", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Dead ends", "/dead-ends.html")]))])
    pages.append(("/dead-ends.html", TODAY, "0.7"))

    # GLOSSARY
    render_md_page("GLOSSARY.md", "glossary.html", title="Glossary — terminology & common data (English)",
                   description="Standardized vocabulary for ASUS RTX 3060 12GB, Ampere GA106 sm_86, Qwen3.8-Flash-Next IQ3_XXS, Strata, expert cache, route prior, unlock, engine/client, failure classes, units.",
                   base=base, cur_dir="", active="glossary", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Glossary", "/glossary.html")]))])
    pages.append(("/glossary.html", TODAY, "0.6"))

    # FAQ
    faq_jsonld = [jsonld({"@context": "https://schema.org", "@type": "FAQPage",
                          "mainEntity": [{"@type": "Question", "name": q,
                                          "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                                         for q, a in faq_pairs(os.path.join(ROOT, "FAQ.md"))]}),
                  jsonld(breadcrumb(base, [("Home", "/"), ("FAQ", "/faq.html")]))]
    render_md_page("FAQ.md", "faq.html", title="FAQ — RTX 3060 12 GB LLM inference",
                   description="Answers: can 12 GB RTX 3060 run a 42.9 GB model? route prior? expert cache size? unlock? GEMM TF/s? engine vs client? feed schema? reproduce?",
                   base=base, cur_dir="", active="faq", extra_jsonld=faq_jsonld)
    pages.append(("/faq.html", TODAY, "0.7"))

    # SEO
    render_md_page("SEO.md", "seo.html", title="SEO & GEO optimization notes",
                   description="How this site is optimized for search (SEO) and generative answer engines (GEO): schema.org JSON-LD, llms.txt, sitemap, robots, canonical, entity clarity, citable raw data.",
                   base=base, cur_dir="", active="", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("SEO & GEO", "/seo.html")]))])
    pages.append(("/seo.html", TODAY, "0.4"))

    # JOURNAL index
    render_md_page("journal/README.md", "journal/index.html", title="Flight-log journal — all entries (English)",
                   description="Index of append-only dated entries on RTX 3060 12 GB LLM inference; kind/class; machine feed.jsonl; raw results.",
                   base=base, cur_dir="journal", active="journal",
                   extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Journal", "/journal/index.html")]))])
    pages.append(("/journal/index.html", TODAY, "0.8"))

    # JOURNAL entries
    entries_dir = os.path.join(ROOT, "journal", "entries")
    for name in sorted(os.listdir(entries_dir)):
        if not name.endswith(".md"):
            continue
        num = name[:-3]
        src_rel = "journal/entries/" + name
        text = open(os.path.join(entries_dir, name), encoding="utf-8").read()
        # title from first heading
        m = re.search(r"^##\s+(.+)$", text, re.M)
        h1 = m.group(1).strip() if m else ("No. " + num)
        # date
        dm = re.search(r"(\d{4}-\d{2}-\d{2})", text)
        edate = dm.group(1) if dm else TODAY
        title = h1.replace("**", "")
        desc = re.sub(r"\s+", " ", re.sub(r"[#*`>_\[\]()]", "", text)).strip()
        desc = (desc[:155] + "…") if len(desc) > 158 else desc
        article = {"@context": "https://schema.org", "@type": "Article",
                   "headline": title, "name": title, "datePublished": edate, "dateModified": edate,
                   "inLanguage": "en", "author": {"@id": base + "/#org"}, "publisher": {"@id": base + "/#org"},
                   "isPartOf": {"@id": base + "/#dataset"}, "license": LICENSE_URL,
                   "url": base + "/journal/" + num + ".html",
                   "isBasedOn": GH_BLOB + src_rel,
                   "keywords": KEYWORDS.split(", "),
                   "articleSection": "Flight log"}
        render_md_page(src_rel, "journal/" + num + ".html", title=title, description=desc, base=base,
                       cur_dir="journal/entries", active="journal", og_type="article",
                       extra_jsonld=[jsonld(article),
                                     jsonld(breadcrumb(base, [("Home", "/"), ("Journal", "/journal/index.html"),
                                                              ("No. " + num, "/journal/" + num + ".html")]))])
        pages.append(("/journal/" + num + ".html", edate, "0.7"))

    # feed copy
    shutil.copyfile(os.path.join(ROOT, "journal", "feed.jsonl"), os.path.join(out_dir, "data", "feed.jsonl"))
    # also keep site copy named feed.jsonl
    shutil.copyfile(os.path.join(ROOT, "journal", "feed.jsonl"), os.path.join(out_dir, "feed.jsonl"))

    # robots.txt
    ai_bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "Google-Extended", "Googlebot", "Bingbot",
               "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot", "Perplexity-User", "CCBot",
               "Applebot", "Applebot-Extended", "Amazonbot", "Bytespider", "cohere-ai", "Diffbot",
               "Meta-ExternalAgent", "FacebookBot", "Google-InspectionTool", "DuckDuckBot", "YandexBot"]
    robots = ["User-agent: *", "Allow: /", ""]
    for b in ai_bots:
        robots += [f"User-agent: {b}", "Allow: /", ""]
    robots += [f"Sitemap: {base}/sitemap.xml", ""]
    open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8").write("\n".join(robots))

    # sitemap.xml
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, prio in pages:
        sm.append(f"  <url><loc>{base}{loc}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))

    # llms.txt + llms-full.txt
    llms = build_llms(base)
    open(os.path.join(out_dir, "llms.txt"), "w", encoding="utf-8").write(llms)
    full = build_llms_full(base)
    open(os.path.join(out_dir, "llms-full.txt"), "w", encoding="utf-8").write(full)

    # 404
    notfound = layout(base, title="404 — not found", description="Page not found.", canonical_path="/404.html",
                      body="<h1>404 — page not found</h1><p>Try <a href=\"index.html\">Home</a>, "
                           "<a href=\"journal/index.html\">Journal</a>, or <a href=\"faq.html\">FAQ</a>.</p>",
                      jsonld_blocks=[], active="")
    open(os.path.join(out_dir, "404.html"), "w", encoding="utf-8").write(notfound)

    print(f"site built -> {out_dir}  ({len(pages)} pages, base={base})")


def build_llms(base):
    lines = [
        "# AI Flight Log — RTX 3060 12 GB (Ampere, GA106, sm_86)",
        "",
        f"> {TAGLINE}",
        "",
        "## Key facts",
        "- GPU: ASUS GeForce RTX 3060 12 GB, GA106, 12 GB GDDR6, PCIe Gen3 x16, 170 W, `sm_86`, vBIOS 94.06.2f.00.cb, driver 616.92. Compute card in a desktop.",
        "- CPU/RAM/OS: AMD Ryzen 7 5700G (8c/16t), 2x32 GB Patriot 3200 C16 at 3000 MT/s, Windows 10 Pro 19045, Secure Boot off. Model on local SSD.",
        "- Model (anchor): Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS, GGUF, 2 shards, 42.9 GB experts, pack `iq3_xxs`, MTP draft 820 MiB, native context 262,144. `--kv q4_0 --kv-resident 32768`.",
        "- Engine (anchor): Strata app 0.2.8, engine 0.1.54, bundled CUDA 13 runtime (Windows). `--expert-cache auto`, `--spec 4`, `--spec-min-p 0.70` baseline / 0.50 fast, `STRATA_ROUTE_PRIOR=1.5` in fast config.",
        "- Headline: 262K context works on 12 GB. Decode 44.2 tok/s baseline; route prior 1.5 gives 61.0 tok/s (+38%), hit 61.6%->91.6%, PCIe miss 6.3%->1.0%. Fixed `--prefill 7168`: +6.8% / +4.3% on long prompts.",
        "- Anchor line: ASUS RTX 3060 12 GB + Qwen3.8-Flash-Next IQ3_XXS + 262,144 + `--kv q4_0 --kv-resident 32768` + Strata 0.1.54 (Windows).",
        "- Unlock (non-anchor, volatile): in-RAM UEFI transaction, GA106 tensor ceiling 48.66/48.64/48.77 TF/s FP16-acc (25.0-25.4 TF/GHz, 170 W cap). Strata prefill +6.8-8.9%; decode within noise. State does not survive power-off.",
        "- Number classes: `engine` vs `client`; never mixed; client prefill < engine; n=4 min; `within noise` <3 tok/s; `not measured`; `non-anchor`.",
        "- Flight log: append-only; failure first-class; correction = new entry; raw `results/`+`evidence/`+`configs/`; no publish without raw; English.",
        "- Feed: `journal/feed.jsonl` (`id,date,kind,class,anchor,hardware,engine,summary,numbers,links`).",
        "- License MIT; author Ildar Gaisin (ildargiv); repo " + REPO_URL,
        "",
        "## Pages",
        f"- [Home]({base}/index.html): overview, key findings, anchor, results index.",
        f"- [Journal]({base}/journal/index.html): append-only entries (001-008).",
        f"- [Rules]({base}/rules.html): append-only, failure classes, noise, anchor, schema.",
        f"- [Template]({base}/template.html): entry format.",
        f"- [Working]({base}/working.html): copy-ready configs and proven settings.",
        f"- [Dead ends]({base}/dead-ends.html): proven wrong approaches.",
        f"- [Glossary]({base}/glossary.html): terminology / common data.",
        f"- [FAQ]({base}/faq.html): common questions.",
        f"- [SEO & GEO]({base}/seo.html): optimization notes.",
        f"- [Machine feed]({base}/data/feed.jsonl): JSONL.",
        f"- [Raw repo]({REPO_URL}): results, logs, configs, tools.",
        "",
        "## Optional",
        f"- [llms-full.txt]({base}/llms-full.txt): full concatenated text.",
        f"- [sitemap.xml]({base}/sitemap.xml).",
        f"- [sibling V100 32GB repo](https://github.com/ildargiv/ai-flight-log-v100).",
        f"- [sibling V100 16GB repo](https://github.com/ildargiv/ai-flight-log-v100-16gb).",
    ]
    return "\n".join(lines) + "\n"


def build_llms_full(base):
    parts = [build_llms(base), "\n---\n"]
    for rel in ["README.md", "RULES.md", "TEMPLATE.md", "WORKING.md", "DEAD-ENDS.md", "GLOSSARY.md", "FAQ.md", "SEO.md", "journal/README.md"]:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            parts.append(f"\n\n===== {rel} =====\n\n" + open(p, encoding="utf-8").read())
    ed = os.path.join(ROOT, "journal", "entries")
    for name in sorted(os.listdir(ed)):
        if name.endswith(".md"):
            parts.append(f"\n\n===== journal/entries/{name} =====\n\n" + open(os.path.join(ed, name), encoding="utf-8").read())
    return "\n".join(parts)


if __name__ == "__main__":
    main()
