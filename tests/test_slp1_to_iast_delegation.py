"""SLP1->IAST parity for the OBS-T git-layer converter (H9383).

`reconstruct_git_events.slp1_to_iast` used to carry a private 60-entry SLP1
alphabet table. It now delegates the SLP1 letters to the shared org package
`sanskrit-util` (`from_slp1`, SHARED_CODE.md §1-2) and keeps only the corpus-side
extras (accent markers / editorial punctuation). These golden vectors are the
OLD private-table outputs, so the delegation must stay byte-identical to them.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import reconstruct_git_events as rge  # noqa: E402

# The canonical SLP1 alphabet + the extras the local table handled.
_GOLDEN = {
    "rAma": "rāma",
    "saMskftam": "saṃskṛtam",
    "kfzRa": "kṛṣṇa",
    "jYAna": "jñāna",
    "a~gA": "am̐gā",
    "so'ham": "so’ham",
    "—/^+|&": "-",
    "LḷXx": "ḻḷḹḷ",
    "agnimILe": "agnimīḻe",
    "prakfti": "prakṛti",
    "AIMHfFxXeEoO": "āīṃḥṛṝḷḹeaioau",
}


def test_slp1_to_iast_golden_vectors_match_legacy_table():
    for slp1, expected in _GOLDEN.items():
        assert rge.slp1_to_iast(slp1) == expected, slp1


def test_slp1_to_iast_delegates_alphabet_to_sanskrit_util():
    assert hasattr(rge.SU, "from_slp1")
    # pure SLP1 alphabet string: output must be exactly the canonical package's
    assert rge.slp1_to_iast("saMskftam") == rge.SU.from_slp1("saMskftam")
