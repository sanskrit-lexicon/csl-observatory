"""Form-era words are read as typed (issue #415), and release 1.1 stays rebuildable.

Half of the cases are cells the rule must leave alone: citations, abbreviations,
German and English words, real Harvard-Kyoto.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import form_cell_text as ft  # noqa: E402
import headword_spelling as hs  # noqa: E402
import word_pair_spelling as wp  # noqa: E402

RELEASE = Path(hs.RELEASE)
IS_POINTER = RELEASE.read_bytes()[:40].startswith(b"version https://git-lfs")


@pytest.fixture(scope="module")
def dictionaries():
    return wp.Dictionaries({"mw": ["BAratI", "viSva", "oza", "aSva"], "pw": ["zaRqa"],
                            "bor": ["Dam"]})


def row(old, new, dct="mw", date="2016-04-01", **more):
    return {"dct": dct, "dict": dct, "date": date, "old_raw": old, "new_raw": new, **more}


def decide(r, dictionaries, typed="", settled=None, record=None):
    reading, evidence, words = wp.decide(r, typed, settled, record, dictionaries)
    wp.apply_reading(r, reading, words)
    return reading, evidence, r["old_iast"], r["new_iast"]


@pytest.mark.parametrize(
    ("old", "new", "more", "want"),
    [
        ("BarAtI", "BAratI", {"record": ("BAratI", "")}, ("slp1", "own_record", "bharātī", "bhāratī")),
        ("viSvA", "viSva", {}, ("slp1", "dictionary", "viśvā", "viśva")),
        ("zaRqA", "zaRqa", {}, ("slp1", "any_dictionary", "ṣaṇḍā", "ṣaṇḍa")),
        ("pfTvI", "pfTivI", {}, ("slp1", "letters", "pṛthvī", "pṛthivī")),
        ("kaRa", "kARa", {}, ("slp1", "period", "kaṇa", "kāṇa")),
        ("rAma", "rama", {}, ("either", "", "rāma", "rama")),
        # A word that is Harvard-Kyoto stays Harvard-Kyoto.
        ("vizvA", "vizva", {}, ("harvard_kyoto", "dictionary", "viśvā", "viśva")),
        ("vizvA", "vizvAs", {"typed": "vizvA", "settled": "harvard_kyoto"},
         ("harvard_kyoto", "row_headword", "viśvā", "viśvās")),
        # A word of the dictionary's own language is no Sanskrit.
        ("Kunst.", "Gunst.", {}, ("as_typed", "", "Kunst.", "Gunst.")),
        ("Schlng", "Schlag", {"record": ("GAta", " {#GAta#} m. Schlag")},
         ("as_typed", "own_text", "Schlng", "Schlag")),
        ("axala", "axata", {}, ("as_typed", "by_hand", "axala", "axata")),
        # Citations and remarks keep every letter.
        ("¯BURNELL.T.", "¯BURNELL,T.", {}, ("as_typed", "", "¯BURNELL.T.", "¯BURNELL,T.")),
        ("viSva", "viSva is no headword", {"typed": "viSva"},
         ("as_typed", "", "viSva", "viSva is no headword")),
        # Only the Sanskrit of a phrase or of marked text is converted.
        ("cf. viSvA HARIV.", "cf. viSva HARIV.", {"typed": "viSvA"},
         ("phrase_slp1", "", "cf. viśvā HARIV.", "cf. viśva HARIV.")),
        ("{#ajaTa#}¦ MBH.", "{#ajaWa#}¦ MBH.", {}, ("marked", "", "{#ajatha#}¦ MBH.", "{#ajaṭha#}¦ MBH.")),
        ("{#ajaTa#}", "{%ajaTa%}", {}, ("as_typed", "", "{#ajaTa#}", "{%ajaTa%}")),
        ("कथ", "कथा", {}, ("devanagari", "", "katha", "kathā")),
    ],
)
def test_reading_of_a_pair(old, new, more, want, dictionaries):
    if new == "cf. viSva HARIV.":
        dictionaries.any.add("viśvā")
    assert decide(row(old, new), dictionaries, **more) == want


def test_a_word_without_evidence_from_the_mixed_months_stops_the_run(dictionaries):
    with pytest.raises(SystemExit, match="BY_HAND"):
        decide(row("kaRa", "kARa", date="2014-10-01"), dictionaries)


@pytest.mark.parametrize(
    ("old", "new", "reading", "space", "edit_type"),
    [
        ("Bava", "bava", "slp1", "iast", "spelling"),            # bh > b, not a capital
        ("¯SPR.", "¯Spr.", "as_typed", "slp1_raw", "source-raw"),
        ("<ab>N.</ab>", "<ab>n.</ab>", "as_typed", "markup_raw", "source-raw"),
        ("a.b", "a,b", "as_typed", "slp1_raw", "punctuation"),
    ],
)
def test_letters_of_citations_are_not_sanskrit_letters(old, new, reading, space, edit_type):
    r = row(old, new)
    wp.apply_reading(r, reading)
    assert (r["edit_space"], r["edit_type"]) == (space, edit_type)


def test_a_headword_that_is_the_old_word_gets_its_reading():
    r = row("jeza", "jeSa")
    assert wp.headword_of("jeśa", "jeza", r, "slp1") == "jeṣa"
    assert wp.headword_of("other", "aSva", r, "slp1") == "other"
    assert wp.headword_of("jeśa", "jeza", r, "as_typed") == "jeśa"


def test_restore_refuses_a_release_that_moved():
    r = {**row("Bava", "Bavat"), "event_id": "e1"}
    wp.apply_reading(r, "slp1")
    decision = {"release_row": "0", "event_id": "e1",
                **{f"{c}_v1_1": f"old {c}" for c in wp.KEPT}}
    with pytest.raises(SystemExit, match="disagree"):
        wp.restore_v1_1([dict(r)], [{**decision, "event_id": "e2"}])
    restored, = wp.restore_v1_1([r], [decision])
    assert (restored["old_iast"], restored["headword_iast"]) == ("Bava", "old headword_iast")


def test_decisions_table():
    decisions, fields = hs.read_table(wp.DECISIONS)
    assert fields == wp.FIELDS
    assert len({d["release_row"] for d in decisions}) == len(decisions) == 24441
    readings = {}
    for d in decisions:
        assert readings.setdefault(d["event_id"], (d["reading"], d["words"])) == (d["reading"], d["words"])
        assert bool(d["words"]) == d["reading"].startswith("phrase"), d
        assert d["evidence"] or d["reading"] not in {"slp1", "harvard_kyoto"}, d


@pytest.mark.skipif(IS_POINTER, reason="the release is a Git LFS pointer in this checkout")
def test_release_1_1_rebuilds_and_cells_left_as_typed_equal_the_typed_cells(tmp_path):
    assert wp.write_v1_1(tmp_path / "v1.1.csv") == wp.V1_1_SHA256
    now, _ = ft.v1_2_rows()
    before, _ = hs.read_table(tmp_path / "v1.1.csv")
    assert [r["event_id"] for r in now] == [r["event_id"] for r in before]
    assert all(a == b for a, b in zip(now, before, strict=True) if a["source_layer"] == "git")
    for d in hs.read_table(wp.DECISIONS)[0]:
        r = now[int(d["release_row"])]
        assert (r["edit_space"] == "iast") == (d["reading"] != "as_typed")
        if d["reading"] == "as_typed":
            assert (r["old_iast"], r["new_iast"]) == wp.cells_of(r)
