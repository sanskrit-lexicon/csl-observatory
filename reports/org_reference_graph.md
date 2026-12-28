_Generated from `data/issues.json` + `data/commits.json` (snapshot 2026-12-28)_

# Cross-Repo Reference Graph (Part 4.5)

Cross-repository `org/repo#N` and GitHub issue/PR URL mentions extracted from committed GitHub-evidence files (`data/issues.json` titles and `data/commits.json` messages). Dictionary-content citations (`<ls>` tags) are explicitly stripped and excluded.

## Summary

| Metric | Value |
|---|---:|
| Connected repositories | 48 |
| Bridge repositories (in > 0 and out > 0) | 12 |
| Total graph nodes (repos + issues/PRs + commits) | 1571 |
| Cross-repo reference edges | 1014 |
| From commit messages | 990 |
| From issue/PR titles | 24 |
| Mention form: full GitHub URL | 962 |
| Mention form: `repo#N` / `sanskrit-lexicon/repo#N` | 52 |

## Top Repositories by Cross-Repo Degree

| Repository | In-degree (cited) | Out-degree (citing) | Total |
|---|---:|---:|---:|
| `csl-orig` | 24 | 900 | 924 |
| `csl-corrections` | 309 | 23 | 332 |
| `MWS` | 111 | 4 | 115 |
| `PWG` | 109 | 1 | 110 |
| `PWK` | 68 | 1 | 69 |
| `BEN` | 63 | 0 | 63 |
| `AP` | 62 | 0 | 62 |
| `csl-devanagari` | 48 | 11 | 59 |
| `COLOGNE` | 43 | 0 | 43 |
| `AP90` | 34 | 0 | 34 |
| `csl-apidev` | 5 | 25 | 30 |
| `CORRECTIONS` | 9 | 11 | 20 |
| `csl-pywork` | 3 | 13 | 16 |
| `MD` | 15 | 0 | 15 |
| `INM` | 14 | 0 | 14 |

## Top Cross-Repo Reference Pairs

| Source repository | Target repository | Edges |
|---|---|---:|
| `csl-orig` | `csl-corrections` | 297 |
| `csl-orig` | `PWG` | 103 |
| `csl-orig` | `MWS` | 101 |
| `csl-orig` | `PWK` | 63 |
| `csl-orig` | `AP` | 62 |
| `csl-orig` | `BEN` | 54 |
| `csl-orig` | `csl-devanagari` | 48 |
| `csl-orig` | `AP90` | 34 |
| `csl-orig` | `COLOGNE` | 24 |
| `csl-orig` | `MD` | 15 |
| `csl-orig` | `INM` | 14 |
| `csl-apidev` | `COLOGNE` | 13 |
| `csl-corrections` | `csl-orig` | 13 |
| `csl-orig` | `BUR` | 10 |
| `CORRECTIONS` | `csl-corrections` | 9 |

## Artifacts

- [`data/org_reference_graph_nodes.csv`](../data/org_reference_graph_nodes.csv)
- [`data/org_reference_graph_edges.csv`](../data/org_reference_graph_edges.csv)
- Datasheet: [`docs/DATASHEET_ORG_REFERENCE_GRAPH.md`](../docs/DATASHEET_ORG_REFERENCE_GRAPH.md)
- Dataset ID: `csl-obs/org-reference-graph@1.0.0` in [`data/manifest.json`](../data/manifest.json)
