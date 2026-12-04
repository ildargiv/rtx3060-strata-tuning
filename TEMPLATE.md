# Entry template

Append-only. Copy, fill every field, **never invent data** — write `not measured`. Rules:
[`RULES.md`](RULES.md). Terminology: [`GLOSSARY.md`](GLOSSARY.md). Next number = previous + 1
(`No. NNN`); never renumber. Corrections are new `correction` entries.

```markdown
## No. NNN · YYYY-MM-DD · engine X.Y.Z · <title: what and why was measured/tried>

**Conditions:** <card, driver, link, temperature, power limit, what else is on the server>
**Track:** <model + engine + quant + context + host; anchor or non-anchor>
**Config:** <config file / key args; where the env value lives; placeholder paths>

### What worked
- <number/observation> — <how to reproduce>

### What failed  (class: hardware|driver|engine|config|operator|harness)
- <what broke / surprised>
  - **How to recognize it:** <signal, log line, anomalous number>
  - **What to do instead:** <fix / workaround>

### Numbers (if measured; class engine|client; n=repeats)
| arm | prompt t | reused | prefill tok/s | decode tok/s | note |

### Conclusion
<what was learned today; what remains unexplained; what to measure next>
Links: results/…, evidence/…, configs/…, scripts/…, commits.
```

**Machine part.** Add one matching line to `journal/feed.jsonl` (schema in `RULES.md` rule 7).
Keep numbers identical to those in the entry. `hardware` and `engine` are full strings, not `same`.

**Language.** English (US). Quoted engine output verbatim. Units explicit. `not measured` instead
of empty or invented fields. Non-anchor entries set `anchor: false`.
