# CLAUDE.md

_Created: 15-05-2026 · Last updated: 13-11-2026 (YCP agent-docs SLA refresh: run commands + scripts re-verified, CI list gains the f821/deployed-copy-drift/changelog-lint/scorecard gates — H7360 contract unchanged)_

`csl-observatory` is the **build-meta / org-observability** repo for the
Cologne Digital Sanskrit Lexicon: it measures the `sanskrit-lexicon` GitHub
organisation (repos, issues, PRs, commits, workflows, OBS-T correction
typology) and publishes a live dashboard. It is not a dictionary and not a
corpus site.

Org conventions live in [`../CLAUDE.md`](https://github.com/gasyoun/github-spine/blob/main/CLAUDE.md).
Before encodings or corpus data, read the
[Sanskrit context primer](https://github.com/gasyoun/github-spine/blob/main/SANSKRIT_CONTEXT_PRIMER.md).
Tooling-repo category conventions:
[cologne-tooling-runbook](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/runbook/cologne-tooling-runbook.md).

## How to run

```powershell
python scripts/check_workspace.py
python scripts/pwg_citation_count_provenance.py --check
cd observatory\site; npm ci; npm run build
```

Offline findings read committed CSVs in
[`observatory/site/src/data/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/observatory/site/src/data)
— no live API. Reports index:
[`reports/README.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/README.md).
Reviewer path:
[`docs/REVIEWER_REPRODUCIBILITY.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/REVIEWER_REPRODUCIBILITY.md).
Live dashboard: [sanskrit-lexicon.github.io/csl-observatory](https://sanskrit-lexicon.github.io/csl-observatory/).

## PWG citation counts — irreducible hazard

When changing the tracker snapshot, re-run `pwg_citation_count_provenance.py`
*before* `pwg_scan_index.py` in the same PR. Never regenerate
`pwg_ls_counts_2024-09-11.tsv` (`--recount` writes `_current` only).
(Contract enforced by `tests/test_pwg_citation_count_provenance.py`.)

## Do not touch

- Dictionary-structure research — [`csl-atlas`](https://github.com/sanskrit-lexicon/csl-atlas).
- TEI / OntoLex / standards — [`csl-standards`](https://github.com/sanskrit-lexicon/csl-standards).
- DCS / corpus dashboards — [`VisualDCS`](https://github.com/gasyoun/VisualDCS).
- Frozen `pwg_ls_counts_2024-09-11.tsv`.
- `csl-orig` — never commit or push dictionary source.

Issues use the Cologne tooling taxonomy — see
[`/cologne-issue-runbook`](https://github.com/gasyoun/claude-config/blob/main/commands/cologne-issue-runbook.md)
and the [Tooling Roadmap](https://github.com/orgs/sanskrit-lexicon/projects/9).
Do not recopy type/severity/milestone tables into this file.

Start-of-session map:
[`docs/AGENT_ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/AGENT_ROADMAP.md).
Boundary:
[`docs/BOUNDARY_RULES.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/BOUNDARY_RULES.md).

Danger facts:
[Uprava DANGER_FACTS.md](https://github.com/gasyoun/Uprava/blob/main/DANGER_FACTS.md)
and the generated block of
[AGENTS.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/AGENTS.md).

## Memory store

This repo keeps a committed memory store at [`.claude/projects/csl-observatory/memory/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/.claude/projects/csl-observatory/memory) per the org Memory-routing rule ([`/danger-memory`](https://github.com/gasyoun/claude-config/blob/main/commands/danger-memory.md)) — write dangerous/durable facts there and index each in its `MEMORY.md` (H4547).

_Dr. Mārcis Gasūns_
