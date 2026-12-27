"""Extract the cross-repo issue/PR reference graph from GitHub-evidence JSONs.

Implements Part 4.5 of ``docs/HYPOTHESIS_VIZ_STANDARDS_SPEC_2026-07.md``
(Anthology alignment Move 6): builds ``data/org_reference_graph_nodes.csv`` and
``data/org_reference_graph_edges.csv`` (mirrored to
``observatory/site/src/data/`` for the ``/network`` page) plus
``reports/org_reference_graph.md`` from committed GitHub-evidence files only
(``data/issues.json`` and ``data/commits.json``).

Boundary rule: dictionary-content citations (``<ls>...</ls>`` or ``<ls .../>``
tags) are explicitly stripped before pattern matching and never treated as
GitHub references.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_DATA_DIR = ROOT / "observatory" / "site" / "src" / "data"
REPORTS_DIR = ROOT / "reports"

ISSUES_JSON = DATA_DIR / "issues.json"
COMMITS_JSON = DATA_DIR / "commits.json"
MANIFEST_JSON = DATA_DIR / "manifest.json"
SUMMARY_JSON = DATA_DIR / "summary.json"

OUT_NODES = DATA_DIR / "org_reference_graph_nodes.csv"
OUT_EDGES = DATA_DIR / "org_reference_graph_edges.csv"
SITE_NODES = SITE_DATA_DIR / "org_reference_graph_nodes.csv"
SITE_EDGES = SITE_DATA_DIR / "org_reference_graph_edges.csv"
OUT_REPORT = REPORTS_DIR / "org_reference_graph.md"

NODE_FIELDS = [
    "node_id",
    "node_type",
    "repo",
    "ref_id",
    "title_or_summary",
    "in_degree",
    "out_degree",
]
EDGE_FIELDS = [
    "source_node",
    "source_type",
    "source_repo",
    "source_ref",
    "target_node",
    "target_repo",
    "target_number",
    "mention_form",
    "created_at",
]

# Strip <ls>...</ls> and <ls .../> dictionary-content citations before matching.
LS_BLOCK_RE = re.compile(r"<ls\b[^>]*>.*?</ls>|<ls\b[^>]*/?>", re.IGNORECASE | re.DOTALL)
URL_REF_RE = re.compile(
    r"https?://github\.com/sanskrit-lexicon/([A-Za-z0-9_.-]+)/(?:issues|pull)/(\d+)"
)
HASH_REF_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:(sanskrit-lexicon)/)?([A-Za-z0-9_.-]+)#(\d+)\b"
)


def strip_ls_tags(text: str) -> str:
    """Remove ``<ls>`` dictionary-citation markup so it is never parsed as a ref."""
    if not text:
        return ""
    return LS_BLOCK_RE.sub(" ", text)


def extract_refs_from_text(
    text: str,
    src_repo: str,
    known_repos: set[str],
) -> list[tuple[str, int, str]]:
    """Return unique ``(target_repo, target_number, mention_form)`` cross-repo refs."""
    cleaned = strip_ls_tags(text)
    if not cleaned:
        return []
    found: dict[tuple[str, int], str] = {}
    for m in URL_REF_RE.finditer(cleaned):
        repo, num = m.group(1), int(m.group(2))
        if repo in known_repos and repo != src_repo and num > 0:
            found.setdefault((repo, num), "url")
    for m in HASH_REF_RE.finditer(cleaned):
        org, repo, num = m.group(1), m.group(2), int(m.group(3))
        if repo in known_repos and repo != src_repo and num > 0:
            form = "org_repo_hash" if org else "repo_hash"
            found.setdefault((repo, num), form)
    return [(repo, num, form) for (repo, num), form in sorted(found.items())]


def _compact_summary(text: str, max_len: int = 120) -> str:
    line = " ".join((text or "").splitlines()[0].split()) if text else ""
    if len(line) <= max_len:
        return line
    return line[: max_len - 1].rstrip() + "…"


def build_graph(
    issues_by_repo: dict[str, list[dict]],
    commits_by_repo: dict[str, list[dict]],
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Derive deterministic ``(nodes, edges)`` row lists from GitHub JSON dicts."""
    known_repos = set(issues_by_repo.keys()) | set(commits_by_repo.keys())
    issue_lookup: dict[tuple[str, int], dict] = {}
    for repo, items in issues_by_repo.items():
        for it in items:
            num = it.get("number")
            if isinstance(num, int):
                issue_lookup[(repo, num)] = it

    edges_map: dict[tuple[str, str], dict[str, str]] = {}
    node_meta: dict[str, dict[str, str]] = {}

    for src_repo in sorted(issues_by_repo.keys()):
        for it in issues_by_repo[src_repo]:
            num = it.get("number")
            if not isinstance(num, int):
                continue
            refs = extract_refs_from_text(it.get("title") or "", src_repo, known_repos)
            if not refs:
                continue
            src_type = "pr" if it.get("is_pull_request") else "issue"
            src_node = f"issue:{src_repo}#{num}"
            node_meta.setdefault(
                src_node,
                {
                    "node_id": src_node,
                    "node_type": src_type,
                    "repo": src_repo,
                    "ref_id": str(num),
                    "title_or_summary": _compact_summary(it.get("title") or ""),
                },
            )
            created_at = str(it.get("created_at") or "")
            for tgt_repo, tgt_num, form in refs:
                tgt_node = f"issue:{tgt_repo}#{tgt_num}"
                tgt_it = issue_lookup.get((tgt_repo, tgt_num))
                tgt_type = (
                    ("pr" if tgt_it.get("is_pull_request") else "issue")
                    if tgt_it is not None
                    else "issue_or_pr"
                )
                node_meta.setdefault(
                    tgt_node,
                    {
                        "node_id": tgt_node,
                        "node_type": tgt_type,
                        "repo": tgt_repo,
                        "ref_id": str(tgt_num),
                        "title_or_summary": _compact_summary(
                            (tgt_it or {}).get("title") or ""
                        ),
                    },
                )
                edges_map.setdefault(
                    (src_node, tgt_node),
                    {
                        "source_node": src_node,
                        "source_type": src_type,
                        "source_repo": src_repo,
                        "source_ref": str(num),
                        "target_node": tgt_node,
                        "target_repo": tgt_repo,
                        "target_number": str(tgt_num),
                        "mention_form": form,
                        "created_at": created_at,
                    },
                )

    for src_repo in sorted(commits_by_repo.keys()):
        for cm in commits_by_repo[src_repo]:
            oid = str(cm.get("oid") or "")
            if not oid:
                continue
            msg = cm.get("message") or ""
            refs = extract_refs_from_text(msg, src_repo, known_repos)
            if not refs:
                continue
            oid7 = oid[:7]
            src_node = f"commit:{src_repo}@{oid7}"
            node_meta.setdefault(
                src_node,
                {
                    "node_id": src_node,
                    "node_type": "commit",
                    "repo": src_repo,
                    "ref_id": oid7,
                    "title_or_summary": _compact_summary(msg),
                },
            )
            created_at = str(cm.get("date") or "")
            for tgt_repo, tgt_num, form in refs:
                tgt_node = f"issue:{tgt_repo}#{tgt_num}"
                tgt_it = issue_lookup.get((tgt_repo, tgt_num))
                tgt_type = (
                    ("pr" if tgt_it.get("is_pull_request") else "issue")
                    if tgt_it is not None
                    else "issue_or_pr"
                )
                node_meta.setdefault(
                    tgt_node,
                    {
                        "node_id": tgt_node,
                        "node_type": tgt_type,
                        "repo": tgt_repo,
                        "ref_id": str(tgt_num),
                        "title_or_summary": _compact_summary(
                            (tgt_it or {}).get("title") or ""
                        ),
                    },
                )
                edges_map.setdefault(
                    (src_node, tgt_node),
                    {
                        "source_node": src_node,
                        "source_type": "commit",
                        "source_repo": src_repo,
                        "source_ref": oid7,
                        "target_node": tgt_node,
                        "target_repo": tgt_repo,
                        "target_number": str(tgt_num),
                        "mention_form": form,
                        "created_at": created_at,
                    },
                )

    edges = sorted(
        edges_map.values(),
        key=lambda r: (
            r["source_repo"],
            r["source_type"],
            r["source_ref"],
            r["target_repo"],
            int(r["target_number"]),
        ),
    )

    in_deg: Counter[str] = Counter()
    out_deg: Counter[str] = Counter()
    repo_in: Counter[str] = Counter()
    repo_out: Counter[str] = Counter()
    active_repos: set[str] = set()
    for e in edges:
        out_deg[e["source_node"]] += 1
        in_deg[e["target_node"]] += 1
        repo_out[e["source_repo"]] += 1
        repo_in[e["target_repo"]] += 1
        active_repos.add(e["source_repo"])
        active_repos.add(e["target_repo"])

    nodes: list[dict[str, str]] = []
    for repo in sorted(active_repos):
        nodes.append(
            {
                "node_id": f"repo:{repo}",
                "node_type": "repo",
                "repo": repo,
                "ref_id": "",
                "title_or_summary": "",
                "in_degree": str(repo_in[repo]),
                "out_degree": str(repo_out[repo]),
            }
        )
    for nid in sorted(node_meta.keys()):
        meta = node_meta[nid]
        nodes.append(
            {
                **meta,
                "in_degree": str(in_deg[nid]),
                "out_degree": str(out_deg[nid]),
            }
        )
    return nodes, edges


def _to_csv_text(rows: list[dict[str, str]], fieldnames: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def render_report(
    nodes: list[dict[str, str]],
    edges: list[dict[str, str]],
    snapshot_date: str,
) -> str:
    """Render ``reports/org_reference_graph.md`` from derived graph rows."""
    repo_nodes = [n for n in nodes if n["node_type"] == "repo"]
    src_counts = Counter(e["source_type"] for e in edges)
    form_counts = Counter(e["mention_form"] for e in edges)
    pair_counts: Counter[tuple[str, str]] = Counter(
        (e["source_repo"], e["target_repo"]) for e in edges
    )

    by_total = sorted(
        repo_nodes,
        key=lambda n: (-(int(n["in_degree"]) + int(n["out_degree"])), n["repo"]),
    )
    bridge_repos = [
        n for n in by_total if int(n["in_degree"]) > 0 and int(n["out_degree"]) > 0
    ]

    lines = [
        f"_Generated from `data/issues.json` + `data/commits.json` (snapshot {snapshot_date})_",
        "",
        "# Cross-Repo Reference Graph (Part 4.5)",
        "",
        "Cross-repository `org/repo#N` and GitHub issue/PR URL mentions extracted from "
        "committed GitHub-evidence files (`data/issues.json` titles and `data/commits.json` "
        "messages). Dictionary-content citations (`<ls>` tags) are explicitly stripped and "
        "excluded.",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Connected repositories | {len(repo_nodes)} |",
        f"| Bridge repositories (in > 0 and out > 0) | {len(bridge_repos)} |",
        f"| Total graph nodes (repos + issues/PRs + commits) | {len(nodes)} |",
        f"| Cross-repo reference edges | {len(edges)} |",
        f"| From commit messages | {src_counts.get('commit', 0)} |",
        f"| From issue/PR titles | {src_counts.get('issue', 0) + src_counts.get('pr', 0)} |",
        f"| Mention form: full GitHub URL | {form_counts.get('url', 0)} |",
        f"| Mention form: `repo#N` / `sanskrit-lexicon/repo#N` | {form_counts.get('repo_hash', 0) + form_counts.get('org_repo_hash', 0)} |",
        "",
        "## Top Repositories by Cross-Repo Degree",
        "",
        "| Repository | In-degree (cited) | Out-degree (citing) | Total |",
        "|---|---:|---:|---:|",
    ]
    for n in by_total[:15]:
        ind = int(n["in_degree"])
        outd = int(n["out_degree"])
        lines.append(f"| `{n['repo']}` | {ind} | {outd} | {ind + outd} |")

    lines.extend(
        [
            "",
            "## Top Cross-Repo Reference Pairs",
            "",
            "| Source repository | Target repository | Edges |",
            "|---|---|---:|",
        ]
    )
    for (src, tgt), cnt in pair_counts.most_common(15):
        lines.append(f"| `{src}` | `{tgt}` | {cnt} |")

    lines.extend(
        [
            "",
            "## Artifacts",
            "",
            "- [`data/org_reference_graph_nodes.csv`](../data/org_reference_graph_nodes.csv)",
            "- [`data/org_reference_graph_edges.csv`](../data/org_reference_graph_edges.csv)",
            "- Datasheet: [`docs/DATASHEET_ORG_REFERENCE_GRAPH.md`](../docs/DATASHEET_ORG_REFERENCE_GRAPH.md)",
            "- Dataset ID: `csl-obs/org-reference-graph@1.0.0` in [`data/manifest.json`](../data/manifest.json)",
            "",
        ]
    )
    return "\n".join(lines)


def _snapshot_date() -> str:
    """Date of the live snapshot: that pipeline writes both JSON inputs, not manifest.json's."""
    if SUMMARY_JSON.exists():
        data = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
        if data.get("snapshot_date"):
            return str(data["snapshot_date"])
    return "unknown"


def _register_counts(nodes: int, edges: int) -> None:
    """Keep the dataset's registration in manifest.json in step with its CSVs."""
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    manifest["dataset_ids"]["org-reference-graph"].update(nodes=nodes, edges=edges)
    # Same layout as observatory/transform.py, which owns the rest of the file.
    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build or check the cross-repo issue/PR reference graph (Part 4.5)."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify committed CSVs match the JSON inputs without writing.",
    )
    args = parser.parse_args(argv)

    issues_by_repo = json.loads(ISSUES_JSON.read_text(encoding="utf-8"))
    commits_by_repo = json.loads(COMMITS_JSON.read_text(encoding="utf-8"))
    nodes, edges = build_graph(issues_by_repo, commits_by_repo)
    nodes_csv = _to_csv_text(nodes, NODE_FIELDS)
    edges_csv = _to_csv_text(edges, EDGE_FIELDS)

    if args.check:
        mismatches: list[str] = []
        for path, expected in (
            (OUT_NODES, nodes_csv),
            (SITE_NODES, nodes_csv),
            (OUT_EDGES, edges_csv),
            (SITE_EDGES, edges_csv),
        ):
            if not path.exists():
                mismatches.append(f"missing: {path.relative_to(ROOT)}")
            elif path.read_text(encoding="utf-8") != expected:
                mismatches.append(f"drifted: {path.relative_to(ROOT)}")
        if mismatches:
            sys.stderr.write(
                "org_reference_graph --check FAILED:\n  " + "\n  ".join(mismatches) + "\n"
            )
            return 1
        print(
            f"check OK: {len(nodes)} nodes, {len(edges)} edges match committed CSVs"
        )
        return 0

    for path, content in (
        (OUT_NODES, nodes_csv),
        (SITE_NODES, nodes_csv),
        (OUT_EDGES, edges_csv),
        (SITE_EDGES, edges_csv),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    OUT_REPORT.write_text(
        render_report(nodes, edges, _snapshot_date()),
        encoding="utf-8",
        newline="\n",
    )
    _register_counts(len(nodes), len(edges))
    print(f"wrote {len(nodes)} nodes, {len(edges)} edges, and {OUT_REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
