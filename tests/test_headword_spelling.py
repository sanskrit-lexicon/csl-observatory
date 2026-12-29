"""Form-era headwords are SLP1 (issue #121), and release 1.0 stays rebuildable.

The rule must correct real SLP1 cells and leave real Harvard-Kyoto and English
ones alone, so half of the cases below are words it must not touch.
"""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import headword_spelling as hs  # noqa: E402
import word_pair_spelling as wps  # noqa: E402
from headword_sequence import SoundSequence  # noqa: E402

RELEASE = Path(hs.RELEASE)
IS_POINTER = RELEASE.read_bytes()[:40].startswith(b"version https://git-lfs")


def row(headword, dct="mw", lcode="1", old="", new=""):
    return {"dict": dct, "lcode": lcode, "headword_iast": headword, "old_raw": old, "new_raw": new}


@pytest.mark.parametrize(
    ("raw", "v1_0", "own", "attested", "want"),
    [
        ("BAratI", "Bāratī", "BAratI", set(), ("bhāratī", "own_record")),
        # Word-initial capital only (issue #121): the v1.0 defect read tok[1:], so
        # a token whose sole capital is word-initial was never seen as SLP1/HK.
        ("Adeya", "Adeya", None, {"ādeya"}, ("ādeya", "same_in_both")),
        ("viSva", "viṣva", None, {"viśva"}, ("viśva", "dictionary")),
        ("prakfti", "prakfti", None, set(), ("prakṛti", "letters")),
        ("viSvaM", "viṣvaṃ", "viSva", set(), ("viśvaṃ", "near_record")),
        # Real Harvard-Kyoto: only that reading is a headword.
        ("ziva", "śiva", None, {"śiva"}, ("śiva", "harvard_kyoto")),
        # Both readings are words, or neither is: nothing is changed.
        ("viS", "viṣ", None, {"viś", "viṣ"}, ("viṣ", "both_words")),
        ("viSa", "viṣa", None, set(), ("viṣa", "undecided")),
        # The same in both spellings: nothing to decide.
        ("nara", "nara", None, {"nara"}, ("nara", "")),
    ],
)
def test_reading_needs_evidence(raw, v1_0, own, attested, want):
    assert hs.decide(row(v1_0), raw, own, attested) == want


def test_a_corrected_headword_is_evidence_for_the_wrong_one():
    fixed = row("Ṣri", old="Sri", new="SrI")
    assert hs.decide(fixed, "Sri", None, {"śrī"}) == ("śri", "own_correction")
    assert hs.decide(fixed, "Sri", None, {"śrī", "ṣrī"})[1] != "own_correction"


@pytest.mark.parametrize("word", ["Dam", "Sac", "Tear", "R"])
@pytest.mark.parametrize("dct", sorted(hs.ENGLISH))
def test_english_headwords_are_never_read_as_sanskrit(word, dct):
    assert hs.decide(row(word, dct), word, word, {"dham"}) == (word, "")


def test_sequence_prefers_the_likelier_word():
    model = SoundSequence(["bhārata", "bhūmi", "bhava", "śiva", "aśva", "viśva", "naṣṭa"])
    assert model.margin("bhāva", "bāva") > 0
    assert model.margin("bāva", "bhāva") < 0


def synthetic():
    now = {"event_id": "e1", "headword_iast": "bhāratī", "error_component": "headword",
           "attribution_route": "segment_exact", "evidence_level": "derived"}
    decision = {"release_row": "1", "event_id": "e1", "headword_v1_1": "bhāratī",
                "headword_v1_0": "Bāratī", "error_component_v1_0": "unattributed",
                "attribution_route_v1_0": "unattributed", "evidence_level_v1_0": "inferred"}
    return [{**now, "event_id": "e0"}, now], decision


def test_restore_puts_back_every_changed_column():
    rows, decision = synthetic()
    untouched = dict(rows[0])
    assert hs.restore_v1_0(rows, [decision]) == [untouched, {
        "event_id": "e1", "headword_iast": "Bāratī", "error_component": "unattributed",
        "attribution_route": "unattributed", "evidence_level": "inferred"}]


@pytest.mark.parametrize("column", ["event_id", "headword_iast"])
def test_restore_refuses_a_release_that_moved(column):
    rows, decision = synthetic()
    rows[1][column] = "other"
    with pytest.raises(SystemExit, match="disagree"):
        hs.restore_v1_0(rows, [decision])


def test_write_v1_0_refuses_wrong_bytes(tmp_path, monkeypatch):
    rows, decision = synthetic()
    release, decisions = tmp_path / "release.csv", tmp_path / "decisions.csv"
    hs.write_table(release, rows, list(rows[0]))
    hs.write_table(decisions, [{**dict.fromkeys(hs.FIELDS, ""), **decision}], hs.FIELDS)
    monkeypatch.setattr(wps, "v1_1_rows", lambda: hs.read_table(release))
    monkeypatch.setattr(hs, "load_decisions", lambda: hs.read_table(decisions)[0])
    with pytest.raises(SystemExit, match="does not rebuild"):
        hs.write_v1_0(tmp_path / "v1.0.csv")


def test_decisions_table():
    decisions = hs.load_decisions()
    assert len({d["release_row"] for d in decisions}) == len(decisions) == 15225
    kept = {"undecided", "harvard_kyoto", "both_words"}
    for d in decisions:
        assert (d["headword_v1_0"] == d["headword_v1_1"]) == (d["evidence"] in kept), d
    assert sum(d["evidence"] not in kept for d in decisions) == 14750


def test_publication_folder_names_this_release():
    folder = ROOT / "data/publication/e32-correction-events-release-1.3-2026-12-27"
    sums = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS").read_text().splitlines())
    release = "observatory/site/src/data/correction_events_release.csv"
    if IS_POINTER:
        assert f"oid sha256:{sums[release]}" in RELEASE.read_text()
    else:
        assert hs.sha256(RELEASE) == sums[release]
    for name, want in sums.items():
        if name != release:
            data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            assert hashlib.sha256(data).hexdigest() == want, name


@pytest.mark.skipif(IS_POINTER, reason="the release is a Git LFS pointer in this checkout")
def test_release_1_0_rebuilds_byte_for_byte():
    with hs.v1_0_table() as path:
        assert hs.sha256(path) == hs.V1_0_SHA256
        with open(path, encoding="utf-8", newline="") as handle:
            assert sum(1 for _ in csv.reader(handle)) == 52498 + 1
