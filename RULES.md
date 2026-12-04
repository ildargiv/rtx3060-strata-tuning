# Flight-log rules

English-only. Append-only measurement log. These rules keep entries comparable and honest. The
machine-readable schema in rule 7 must match `journal/feed.jsonl`. See `TEMPLATE.md` for the entry
shape and `GLOSSARY.md` for terminology.

1. **Append-only.** Entries are never edited retroactively. If a number was wrong, add a new
   **correction** entry (`kind: correction`, title `Correction to No. NNN`). The old entry stays
   as-is: the value of a flight log is seeing *what was known, and when*. Translating an entry into
   English does not change measured numbers. **Append-only concerns facts, not byte-identity:** this
   English rendering reformats, fixes stale metadata, and normalizes schema without changing any
   measured number; the original-language originals remain in version control; raw `results/`,
   `evidence/`, `configs/`, and `scripts/` are untouched. A corrected number always arrives as a
   new `correction` entry (see No. 008).
2. **Failure is a first-class entry, same rank as success.** Every failed or aborted measurement
   requires two fields: **how to recognize it** (signal / log line / anomalous number) and
   **what to do instead** (fix / workaround). Otherwise it is a complaint, not data. Never invent
   data; write `not measured`.
3. **Failure class** — one of: `hardware` / `driver` / `engine` / `config` / `operator` (my own
   action error) / `harness` (measurement error). `operator` = the human ran it wrong; `harness`
   = the measuring tool was wrong; `engine` = the inference engine; `hardware` = the card/host;
   `driver` = GPU driver; `config` = wrong settings. Classifying failures shows where the system
   breaks most often. (An entry may also carry topic `class` tags — see rule 7; failure class is
   separate.)
4. **Anchor.** Each model/engine track defines one comparison line, re-measured at every stable
   engine release. The **primary anchor** for this repo is:
   **RTX 3060 12 GB (GA106, 170 W) + Qwen3.8-Flash-Next IQ3_XXS + 262,144 context +
   `--kv q4_0 --kv-resident 32768` + Strata 0.1.54 (Windows).** The **fast configuration** adds
   `STRATA_ROUTE_PRIOR=1.5`; Strata documents a quality risk for long agentic runs, so that risk is
   tracked separately from the speed anchor and is **not evaluated here**. Additional tracks (other
   models/engines) must state their own anchor line in the entry and in `WORKING.md`. Experimental
   branches (unlock, memory overclock, other toggles) are separate, **non-anchor** entries and do
   not move an anchor. Never merge different tracks/architectures in one table.
5. **Noise.** Decode without **n=4 repeats on an idle server** is an observation, not a conclusion.
   Differences **< 3 tok/s** are recorded as **"within noise"**. Runs under agent traffic are
   tagged **`under-traffic`**.
6. **Two number classes are never mixed.** **`engine`** = engine timings (the log line
   `prompt … = … reused + … read … generated … (X tok/s)`); **`client`** = harness measurements
   over HTTP/SSE (`scripts/bench_3060.py` early mode: time to first chunk, total time, tok/s).
   `client` prefill is lower because it includes TTFT and stream overhead. Tables always state the
   class. The early client decode numbers in this repo were wrong (103.3 / 128.6 tok/s versus
   47.8 / 45.5 engine) and are kept in `results/methodology-failures/`.
7. **Machine-readable part.** Every entry is duplicated as one line in `journal/feed.jsonl`.
   Fields:
   - `id` (string, `"NNN"`, append-only, no renumbering),
   - `date` (ISO `YYYY-MM-DD`),
   - `kind` ∈ **`success` | `failure` | `neutral` | `mixed` | `correction`**,
   - `class` (array of topic tags, e.g. `hardware`, `driver`, `engine`, `config`, `operator`,
     `harness`, `baseline`, `tuning`, `bench`, `probe`, `ops`, `unlock`, `non-anchor`; distinct
     from the failure class in rule 3),
   - `anchor` (boolean; `true` only for the anchor line; default `false`),
   - `hardware` and `engine` (non-empty strings with the real card/engine, never `same`/`null`),
   - `summary` (one line),
   - `numbers` (object; `{}` if none; **no new numbers here that aren't in the entry**),
   - `links` (array of repo-relative paths and/or URLs).
   Failure `kind` entries also carry `failure_class`. (Feed lines are append-only too.)
8. **Links to raw.** `results/raw/` = JSON/CSV per run; `results/methodology-failures/` = wrong
   measurements kept on purpose; `evidence/` = UEFI preflight/transaction logs; `configs/` =
   launch configs; `scripts/` = measurement scripts. **No secrets** are published. Host paths are
   replaced with `<STRATA>` / `<DATA>` placeholders in the configs. Original-language fragments in
   raw logs are preserved verbatim; measured numbers are authoritative.
9. **Publish only after raw.** No run file → no entry. Nothing is published without evidence.
10. **English, standardized data.** Entries, rules, template, index, and feed are English (US).
    Units are explicit (`MiB`/`GiB`, `MHz`, `W`, `°C`, `tok/s`, `s`, `ms`, `tokens`, `GB/s`,
    `TF/s`, `n=`). Numbers use standard form; no thousands ambiguity. Quoted engine output is
    verbatim (it may contain original-language text or placeholder paths).
11. **Env-proof rule.** An environment-only setting is not a setting until you can show it reached
    the engine. `STRATA_ROUTE_PRIOR=1.5` lives in the `env` block of
    [`configs/strata-fast.json`](configs/strata-fast.json) and is evidenced by the engine's own
    cache lines (hit rate 61.6% → 91.6%, PCIe misses 6.3% → 1.0%) — not by the launch arguments,
    where it does not appear. If a value cannot be shown in the config **and** in engine output,
    record it as `not measured`. Never claim a toggle works because it was typed somewhere.
12. **Scope.** This log covers **one 12 GB Ampere GA106 (RTX 3060 12 GB)** host. Different
    models/engines are allowed as separate tracks, but numbers from different models, engines,
    architectures, memory sizes, KV dtypes, or operating systems are never presented as one
    series. Volta/Tesla results belong to
    [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) and
    [`ai-flight-log-v100-16gb`](https://github.com/ildargiv/ai-flight-log-v100-16gb); the CMP 90HX
    line belongs to [`cmp90hx-strata-tuning`](https://github.com/ildargiv/cmp90hx-strata-tuning).
13. **Corrections to translations.** Translations under `translations/` are faithful renderings of
    the English canonical. A wrong **number** is corrected by a new English `correction` entry and
    the translation is updated to match it; a translation is never the place where a number
    changes.
