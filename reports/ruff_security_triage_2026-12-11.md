_Created: 11-12-2026 · Last updated: 11-12-2026_

# Ruff security triage (S-class) — 11-12-2026

_Manual triage of every remaining `flake8-bandit` finding after the 11-12-2026 lint burndown (baseline 160). Census measured with the pinned ruff 0.17.1; each site read in context. Nothing here is a blanket suppression: fixed where a fix exists, guarded where a guard is cheap, and the accepted classes stay in the documented baseline instead of being silently ignored._

## Headline

| Metric | Value |
|---|---:|
| S-class sites at triage start | **151** |
| Resolved in this pass | **19** |
| Accepted with a written rationale (kept in the baseline) | **132** |
| Baseline after the pass | **141** (was 160) |

## Per-rule verdicts

| Rule | n | Sites | Verdict | Action |
|---|---:|---|---|---|
| `S603` subprocess-without-shell | 49 | `subprocess.run([...], ...)` argv lists | **Accepted** | No `shell=True` anywhere: argv lists never reach a shell, so the injection surface the rule warns about does not exist. Fixed binaries, fixed argument shapes. |
| `S607` start-process-with-partial-path | 40 | `["git", ...]`, `["gh", ...]` | **Accepted** | PATH-resolved system tools is the intended behaviour; a hostile PATH is outside the threat model (same-user machine). |
| `S311` suspicious-non-crypto-random | 25 | sampling, shuffling, tie-breaks | **Accepted** | `random` is used for reproducible sampling and ordering only — never for tokens, keys or security boundaries. |
| `S101` assert | 18 | invariants inside CLI scripts | **Accepted** | Intentional data invariants in scripts run without `-O`; a stripped assert would be a programming error, not a security boundary. |
| `S324` insecure-hash | 5 | `sha1`/`md5` for cache keys, stable ids, dup detection | **Fixed** | `usedforsecurity=False` written out at each site: the flag states the intent to the interpreter and the auditor. |
| `S310` url-open | 7 | `urlopen` on http(s) URLs | **Fixed + guarded** | Scheme guard (`urlparse(url).scheme in ("http", "https")`) added before every open; the residual `# noqa: S310` records that the guard is the audit. |
| `S110` try-except-pass | 4 | 2 × telemetry, 1 × stream reconfigure, 1 × gh-output parse | **Fixed/justified** | The gh-output parse now logs a warning instead of swallowing; the stream reconfigure narrows `Exception` to `(AttributeError, OSError)`; the two telemetry sites carry `# noqa: S110` with the never-break-the-guard reason. |
| `S112` try-except-continue | 1 | transliteration reference failure | **Fixed** | Failures are counted (`skipped` in the output JSON) instead of vanishing. |
| `S314` xml-parse | 1 | `encoding_xml_guard.py` | **Justified** | The guard's job is parsing arbitrary XML; stdlib ElementTree resolves no external entities. `# noqa` with that reason. |
| `S608` sql-expression | 1 | `token_penalty_h6049.py` | **Justified** | Only `?` placeholders are interpolated; values stay bound parameters. Rewritten to a concatenation so the `# noqa` sits outside the SQL string. |

## What the accepted classes are not

They are **debt with a documented verdict**, not suppressed noise: they remain counted in `.ruff-baseline`, the gate still fails if the number grows, and a future pass re-opening any class starts from this table. Converting them to `# noqa` would lower the number without lowering the risk, so the baseline keeps them visible.

## Reproducing

```sh
ruff check --select S . --statistics          # pinned 0.17.1
ruff check --select S --output-format concise # per-site view
```
