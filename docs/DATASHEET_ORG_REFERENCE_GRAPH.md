# Datasheet — CDSL Cross-Repo Reference Graph (`csl-obs/org-reference-graph@1.0.0`)

_Created: 02-12-2026 · Last updated: 02-12-2026_

Describes the released resource [`data/org_reference_graph_nodes.csv`](../data/org_reference_graph_nodes.csv) and [`data/org_reference_graph_edges.csv`](../data/org_reference_graph_edges.csv) (mirrored into `observatory/site/src/data/` for the `/network` dashboard page) and its derivation. Snapshot: `2026-11` (`data/issues.json` and `data/commits.json`). Regenerate with the pipeline in *Maintenance and Reproduction* below.

## Motivation

- **Purpose.** Capture the internal cross-repository referential structure of the `sanskrit-lexicon` GitHub organisation (which repositories' commits, issues, and PRs cite issues or PRs in other repositories), turning the community's referential behaviour into a reproducible network resource (Part 4.5 of `docs/HYPOTHESIS_VIZ_STANDARDS_SPEC_2026-07.md`).
- **Created by.** `csl-observatory` (`scripts/org_reference_graph.py`), maintained by the Cologne Digital Sanskrit Lexicon / Dr. Mārcis Gasūns observatory tooling.
- **Funding / sponsor.** None.

## Composition

- **Instances** at the first build, 02-12-2026. The graph is rebuilt every week; current counts are in [`data/manifest.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/manifest.json).
  - `org_reference_graph_nodes.csv`: **1,536 nodes** (47 connected repository nodes + participating issue/PR and commit nodes).
  - `org_reference_graph_edges.csv`: **989 directed cross-repo reference edges** (`source_node -> target_node` where `source_repo != target_repo`).
- **Layers / provenance mix.**
  - Commit messages (`data/commits.json`): 971 edges.
  - Issue and PR titles (`data/issues.json`): 18 edges.
- **Coverage.** 87 repositories scanned in `data/issues.json` and `data/commits.json` (snapshot `2026-11`), yielding 47 connected repositories (13 bridge repositories with both `in_degree > 0` and `out_degree > 0`).
- **Source edition + page range.** Not applicable — derived from GitHub repository metadata (commit messages and issue/PR titles), not printed editions.
- **Fields.**
  - Nodes (`org_reference_graph_nodes.csv`): `node_id` (unique prefixed ID `repo:<repo>`, `issue:<repo>#<N>`, or `commit:<repo>@<oid7>`), `node_type` (`repo`, `issue`, `pr`, `issue_or_pr`, `commit`), `repo`, `ref_id` (issue/PR number, 7-char commit OID, or empty for repo nodes), `title_or_summary` (first line, compacted to ≤120 chars), `in_degree`, `out_degree`.
  - Edges (`org_reference_graph_edges.csv`): `source_node`, `source_type` (`commit`, `issue`, `pr`), `source_repo`, `source_ref`, `target_node`, `target_repo`, `target_number`, `mention_form` (`url`, `repo_hash`, `org_repo_hash`), `created_at` (ISO-8601 timestamp).
- **Labels.** All `node_type`, `source_type`, and `mention_form` values are mechanically derived from GitHub metadata fields and regex match patterns.
- **Sampling.** Full population of cross-repo references recoverable from `data/issues.json` titles and `data/commits.json` messages under the deterministic regex extractor.
- **Sensitive data.** No personal emails or private credentials are included; only public repository names, issue/PR numbers, short commit OIDs, titles/first-line summaries, and timestamps.

## Encoding & Transliteration Regime

- **Character encoding.** UTF-8 (NFC), LF line endings, no BOM.
- **Script / romanization scheme(s) in use.** ASCII/UTF-8 GitHub identifiers and titles (some titles/summaries may contain IAST or SLP1 tokens as written by maintainers).
- **Conversion provenance.** No transliteration is performed. Dictionary-content `<ls>...</ls>` / `<ls .../>` tags are stripped prior to extraction so lexical citations are never misclassified as GitHub references.

## Collection Process

- **How.** Extracted offline by `scripts/org_reference_graph.py` from `data/issues.json` and `data/commits.json` using compiled regexes for `https://github.com/sanskrit-lexicon/<repo>/(issues|pull)/<N>` and `(sanskrit-lexicon/)?<repo>#<N>` against the set of known organisation repository names.
- **Who.** Automated extraction script (`scripts/org_reference_graph.py`) over the committed `2026-11` snapshot.
- **Timeframe.** Snapshot `2026-11`, covering organisation history captured in `data/issues.json` and `data/commits.json`.

## Preprocessing, Cleaning, and Labeling

- `<ls>...</ls>` and `<ls .../>` dictionary-citation blocks are stripped via `strip_ls_tags()` before matching.
- Self-references (`target_repo == source_repo`) and unknown repository names are excluded.
- Multiple mentions of the same `(source_node, target_node)` pair in a single commit message or issue title are deduplicated into one directed edge.
- Target nodes absent from `data/issues.json` (e.g. outside the captured issue window) are typed `issue_or_pr` with an empty `title_or_summary`.

## Known Gaps & Label-Quality State

- **Evaluation harness.** Deterministic regression check via `python3 scripts/org_reference_graph.py --check` and unit tests in `tests/test_org_reference_graph.py`.
- **Cohen's κ.** Not applicable — extraction is deterministic pattern matching over structured GitHub identifiers rather than subjective annotation.
- **Per-class P/R/F1.** Not applicable (deterministic parser).
- **Evidence-level split.** 100% mechanically derived.
- **Known gaps.** `data/issues.json` stores issue/PR titles (`title`) without issue bodies (`body`) or comment threads (`comments` is an integer count). Cross-repo references occurring only inside issue bodies or comments are therefore not captured in this offline snapshot; `data/commits.json` messages carry the vast majority of extracted edges (971 of 989 at the first build).

## Uses

- **Intended.** Studying cross-repository coordination, identifying bridge repositories (`csl-orig`, `csl-corrections`, `csl-devanagari`, `csl-apidev`, `csl-pywork`), and complementing the contributor–repo network on `/network`.
- **Caveats.** Edge counts reflect references in commit messages and issue/PR titles only; absence of an edge does not imply absence of a mention inside an uncaptured issue body.
- **Discouraged.** Do not treat `csl-orig -> <dict>` commit-reference counts as dictionary error rates or lexical citation counts.

## Distribution

- **Where.** Committed in `csl-observatory` (`data/org_reference_graph_nodes.csv`, `data/org_reference_graph_edges.csv`, and `observatory/site/src/data/`); dataset ID `csl-obs/org-reference-graph@1.0.0` in `data/manifest.json`.
- **Data license.** CC-BY-4.0 (see `DATA_LICENSE.md`).
- **Code license.** GPL-3.0 (see `LICENSE` and `CITATION.cff`).
- **Splits.** None (single full-graph snapshot).

## Maintenance and Reproduction

- **Maintainer.** `csl-observatory` maintainers.
- **Updates.** Re-run whenever `data/issues.json` or `data/commits.json` is refreshed.
- **Automated pipeline.**

```bash
python3 scripts/org_reference_graph.py
python3 scripts/org_reference_graph.py --check
```

- **Human-gated validation.** None.

_Dr. Mārcis Gasūns_
