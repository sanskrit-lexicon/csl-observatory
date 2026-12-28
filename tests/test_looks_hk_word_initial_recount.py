"""Issue #121's cohort rule, and the committed 113-row recount (H9318).

The cohort is one clause: the Harvard-Kyoto decode is a `<k1>` of the cell's own
dictionary. The issue's second clause could never fire against a capitalised raw
cell; lower-cased, it separates the strict rows from those with a twin.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import looks_hk_word_initial_recount as rc  # noqa: E402

V1_0 = [
    {"dict": "pw", "event_id": "e1", "headword_iast": "Adeya"},
    {"dict": "pw", "event_id": "e2", "headword_iast": "Adura"},
    {"dict": "pw", "event_id": "e3", "headword_iast": "Tear"},
    {"dict": "mw", "event_id": "e4", "headword_iast": "ziva"},
]
INV = {"pw": {"ādeya", "adeya", "ādura"}, "mw": set()}
# The per-dictionary split that issue #121 reports for its 113.
ISSUE = {"pw": 81, "bur": 6, "ap90": 4, "ben": 4, "gra": 4, "ap": 3, "mw": 3,
         "cae": 2, "ccs": 1, "inm": 1, "mwe": 1, "pe": 1, "vei": 1, "wil": 1}


def now(*headwords):
    return [{"headword_iast": h} for h in headwords]


def test_the_pool_skips_what_looks_hk_already_takes():
    # `ziva` carries the HK letter z, so the letter rule took it: not a candidate.
    assert [r["event_id"] for _, r in rc.candidates(V1_0)] == ["e1", "e2", "e3"]


def test_cohort_is_the_decoded_form_and_the_second_clause_needs_lower_casing():
    cohort = rc.classify(rc.candidates(V1_0), INV, now("ādeya", "ādura", "Tear", "śiva"),
                         {0: "same_in_both", 1: "dictionary"})
    # `Tear` decodes to ṭear, which pw does not have: outside the cohort.
    assert [t["raw"] for t in cohort] == ["Adeya", "Adura"]
    adeya, adura = cohort
    assert adeya["outcome"] == "decoded" and adeya["evidence"] == "same_in_both"
    # Capitalised, the raw cell is in no lower-case inventory: the clause is vacuous.
    assert "Adeya" not in INV["pw"] and rc.norm("Adeya") in INV["pw"]
    assert (adeya["strict"], adeya["twin_attested"]) == ("false", "true")
    assert (adura["strict"], adura["twin_attested"]) == ("true", "false")


def test_kept_and_other_are_told_apart_from_decoded():
    rows = rc.classify(rc.candidates(V1_0), INV, now("Adeya", "x", "Tear", "śiva"), {})
    assert [t["outcome"] for t in rows] == ["kept", "other"]


def test_committed_table_is_the_113_of_the_issue():
    with open(rc.OUT_CSV, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert reader.fieldnames == rc.FIELDS
    assert len(rows) == 113
    assert Counter(t["dict"] for t in rows) == ISSUE
    # Every row is strict or has a twin, never both and never neither.
    assert {t["strict"] != t["twin_attested"] for t in rows} == {True}
    assert sum(t["strict"] == "true" for t in rows) == 55


def test_committed_report_carries_the_same_rows():
    with open(rc.OUT_MD, encoding="utf-8", newline="") as f:
        md = f.read()
    assert md.count("\n| ") == 114  # one header row and 113 data rows
    assert "```" not in md and "\r" not in md
