"""Tests for scripts/org_reference_graph.py (Part 4.5 cross-repo reference graph)."""
from __future__ import annotations

import sys

from conftest import REPO_ROOT

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import org_reference_graph as org  # noqa: E402


def test_ls_tags_are_explicitly_skipped():
    text = (
        'Fix <ls>MWS#12</ls> and <ls n="PWG#99">citation</ls> '
        "plus <ls ref='PWK#5'/> in entry; see real ref csl-apidev#42."
    )
    refs = org.extract_refs_from_text(text, "csl-orig", {"csl-orig", "MWS", "PWG", "PWK", "csl-apidev"})
    assert refs == [("csl-apidev", 42, "repo_hash")]


def test_extracts_url_and_hash_forms_excluding_self_and_unknown():
    text = (
        "See https://github.com/sanskrit-lexicon/PWG/issues/251, "
        "https://github.com/sanskrit-lexicon/csl-orig/pull/10, "
        "sanskrit-lexicon/PWK#104, MWS#61, and unknown-repo#7."
    )
    known = {"csl-orig", "PWG", "PWK", "MWS"}
    refs = org.extract_refs_from_text(text, "csl-orig", known)
    assert refs == [
        ("MWS", 61, "repo_hash"),
        ("PWG", 251, "url"),
        ("PWK", 104, "org_repo_hash"),
    ]


def test_build_graph_degrees_and_deduplication():
    issues = {
        "csl-apidev": [
            {
                "number": 93,
                "is_pull_request": True,
                "title": "fix(servepdf): COLOGNE#153 and https://github.com/sanskrit-lexicon/COLOGNE/issues/153",
                "created_at": "2026-07-01T00:00:00Z",
            }
        ],
        "COLOGNE": [
            {
                "number": 153,
                "is_pull_request": False,
                "title": "PDF link issue",
                "created_at": "2025-01-01T00:00:00Z",
            }
        ],
    }
    commits = {
        "csl-orig": [
            {
                "oid": "abcdef1234567",
                "date": "2026-08-01T00:00:00Z",
                "message": "Update per COLOGNE#153 and PWG#999",
            }
        ],
        "PWG": [],
    }
    nodes, edges = org.build_graph(issues, commits)
    assert len(edges) == 3
    by_id = {n["node_id"]: n for n in nodes}
    assert by_id["repo:COLOGNE"]["in_degree"] == "2"
    assert by_id["repo:COLOGNE"]["out_degree"] == "0"
    assert by_id["repo:csl-apidev"]["out_degree"] == "1"
    assert by_id["repo:csl-orig"]["out_degree"] == "2"
    assert by_id["issue:COLOGNE#153"]["node_type"] == "issue"
    assert by_id["issue:COLOGNE#153"]["in_degree"] == "2"
    assert by_id["issue:PWG#999"]["node_type"] == "issue_or_pr"


def test_committed_csvs_match_check():
    assert org.main(["--check"]) == 0
