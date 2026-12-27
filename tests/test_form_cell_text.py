"""The correction in a form cell is kept, the remark behind it is cut (issue #421).

Half of the cases are remarks the rule must still cut off.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import form_cell_text as ft  # noqa: E402
import headword_spelling as hs  # noqa: E402
import reconstruct_git_events as rg  # noqa: E402
from attribute_components import norm  # noqa: E402
from attribute_crosswalks import edit_type_of  # noqa: E402

RELEASE = Path(hs.RELEASE)
IS_POINTER = RELEASE.read_bytes()[:40].startswith(b"version https://git-lfs")
NO_ROW = -1


@pytest.mark.parametrize(
    ("old", "new", "want"),
    [
        # Dictionary text: the change must stay visible.
        ("{#nivi(bi) qa#}", "{#nivi(bi)qa#}", ("both_cells", "", "")),
        ("putAdin", "putrA(ttrA)din", ("part_of_word", "", "")),
        ("uccA", "uccA ->  NOT A HEADWORD under 'kf'", ("note", "", "")),
        ("anfangen. Mit vi", "anfangen.  LB — Mit vi", ("joined", "", "")),
        # Remarks: cut off as before.
        ("koza", "koSa (slp1)", ("remark", "", " (slp1)")),
        ("rAma", "rama - print error", ("remark", "", " - print error")),
        ("rAma", "rama  see scan", ("remark", "", "  see scan")),
        ("rAma", "rama", ("", "", "")),
    ],
)
def test_what_is_a_remark(old, new, want):
    assert ft.remarks_of(NO_ROW, old, new) == want


def test_rows_settled_by_reading_come_before_the_rule():
    old, new = "sTErya", "sTEryye  (KE is the headword)"
    assert ft.remarks_of(NO_ROW, old, new)[0] == "remark"
    number = min(ft.LAST_BRACKET)
    assert ft.remarks_of(number, old, new) == ("by_hand", "", "  (KE is the headword)")
    assert ft.remarks_of(min(ft.TEXT), old, new) == ("by_hand", "", "")
    groups = [ft.TEXT, ft.REMARK, ft.LAST_BRACKET, set(ft.MIXED)]
    assert len(set().union(*groups)) == sum(map(len, groups))


def test_without_refuses_a_remark_the_cell_does_not_end_in():
    assert ft.without("koSa (slp1)", " (slp1)") == "koSa"
    with pytest.raises(SystemExit, match="does not end"):
        ft.without("koSa", " (slp1)")


@pytest.mark.parametrize(
    ("cell", "reading", "want"),
    [
        ("titau", "slp1", "titaü"),
        ("titO", "slp1", "titau"),
        ("prEz", "slp1", "praiṣ"),
        ("praiz", "slp1", "praïṣ"),
        ("prauga", "either", "praüga"),
        ("{#titau#} Haus", "marked", "{#titaü#} Haus"),
        # No SLP1, no hiatus mark.
        ("Haus", "as_typed", "Haus"),
        ("vaizya", "harvard_kyoto", "vaiśya"),
    ],
)
def test_vowels_in_hiatus_are_not_a_diphthong(cell, reading, want):
    assert ft.render(cell, reading) == want


def test_hiatus_in_git_lines():
    old, new = "<k1>titO<k2>titO", "<k1>titau<k2>titau"
    assert rg.git_edit_payload(old, new)[:2] == ("titau", "titaü")
    before = rg.git_edit_payload(old, new, hiatus=False)
    assert before[:3] == ("titau", "titau", [])
    # Text outside the Sanskrit keeps its letters.
    assert rg.git_edit_payload("<ab>Haus</ab> a", "<ab>Haus</ab> b")[:2] == (
        "<ab>Haus</ab> a", "<ab>Haus</ab> b")
    assert len(rg.mark_hiatus("titau a/i")) == len("titau a/i")
    # Headwords are compared without the mark.
    assert norm("Titaü ") == norm("titau")


@pytest.mark.parametrize(
    ("a", "b", "want"), [("#", "}", "source-raw"), ("a", "b", "transposition")])
def test_swapped_markup_signs_are_no_transposition(a, b, want):
    ops = [{"op": "transpose", "from": a + b, "to": b + a, "unit": "markup"},
           {"op": "replace", "from": "x", "to": "y", "unit": "markup"}]
    assert edit_type_of(ops, "slp1_raw") == want


def test_restore_refuses_a_release_that_moved():
    row = {"event_id": "e1", "source_layer": "git", "old_raw": "a", "new_raw": "b"}
    with pytest.raises(SystemExit, match="disagree"):
        ft.restore_v1_2([row], [{"release_row": "0", "event_id": "e2"}])


def test_decisions_table():
    decisions, fields = hs.read_table(ft.DECISIONS)
    assert fields == ft.FIELDS
    assert len({d["release_row"] for d in decisions}) == len(decisions) == 1340
    for d in decisions:
        assert bool(d["rule"]) != bool(d["hiatus"]), d
        assert not (d["old_remark"] or d["new_remark"]) or d["rule"] == "by_hand" or d["hiatus"], d
    by_hand = {int(d["release_row"]) for d in decisions if d["rule"] == "by_hand"}
    assert by_hand <= ft.TEXT | ft.REMARK | ft.LAST_BRACKET | set(ft.MIXED)


@pytest.mark.skipif(IS_POINTER, reason="the release is a Git LFS pointer in this checkout")
def test_release_1_2_rebuilds_and_every_change_has_a_decision(tmp_path):
    assert ft.write_v1_2(tmp_path / "v1.2.csv") == ft.V1_2_SHA256
    now, _ = hs.read_table(hs.RELEASE)
    before, _ = hs.read_table(tmp_path / "v1.2.csv")
    decided = {int(d["release_row"]) for d in hs.read_table(ft.DECISIONS)[0]}
    assert {i for i, (a, b) in enumerate(zip(now, before, strict=True)) if a != b} <= decided
    same = {"event_id", "date", "source_layer", "dict", "lcode", "headword_iast", "old_raw",
            "new_raw", "comment_raw", "corrector", "split"}
    assert all(a[c] == b[c] for a, b in zip(now, before, strict=True) for c in same)
    # What is left differs only in ways IAST does not write.
    blind = [r for r in now if r["source_layer"] == "form"
             and r["old_iast"] == r["new_iast"] and r["old_raw"].strip() != r["new_raw"].strip()]
    assert len(blind) == 14
