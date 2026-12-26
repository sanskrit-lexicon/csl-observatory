"""A disagreement between dictionary lists must fail the check, and so must an outdated exception."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dictionary_list as dl

# One small sample per list, in that list's own format, for the dictionaries aa and bb.
SAMPLES = {
    "csl-orig/v02": json.dumps({"tree": [{"path": p} for p in ("aa", "aa/aa.txt", "bb/bb.txt", "stats/readme.txt")]}),
    "csl-orig/.github/workflows/generate-dict.yml": "        options:\n          - aa\n          - bb\n\njobs:\n  - cc\n",
    "csl-pywork/v02/dictparms.py": ''' "aa": {
  "dictup":"AA",
  "dictlo":"aa",
  "dictname":"First",
 },
 "bb": {
  "dictup":"BB",
  "dictlo":"bb",
  "dictname":"Second",
 },''',
    "csl-pywork/v02/redo_cologne_all.sh": "sh generate_dict.sh aa  ../../AAScan/2020/\nsh generate_dict.sh bb ../../BBScan/2026/\n",
    "csl-pywork/v02/redo_xampp_all.sh": "sh generate_dict.sh aa  ../../aa\nsh generate_dict.sh bb  ../../bb\n",
    "csl-websanlexicon/v02/dictparms.py": ''' "aa": {
  "dictlo":"aa",
  "dictname":"First",
  "dictversion":"02",
  "dictyear":"2020",
  "dictaccent":True,
 },
 "bb": {
  "dictlo":"bb",
  "dictname":"Second",
  "dictversion":"02",
  "dictyear":"2026",
  "dictaccent":False,
 },''',
    "csl-apidev/dictinfo.php": '$dictyear=\n array("AA"=>"2020" , "BB"=>"2026");\n$dictyear_older=\n array("AA"=>"2014");',
    "csl-apidev/app/dictmeta.php": " 'aa' => array('First', '2020', null),\n 'bb' => array('It\\'s second', '2026', null),\n",
    "csl-apidev/lookup/dictmeta.js": "  ['AA', 'First', '2020', null],\n  ['BB', 'Second', '2026', null],\n",
    "csl-apidev/og_meta.php": "  'aa' => array('kind' => 'dict', 'name' => 'First'),\n  'bb' => array('kind' => 'dict'),\n",
    "csl-homepage/indexdirs.xml": "<entry><pfx>AA</pfx></entry><entry><pfx>BB</pfx></entry>",
    "csl-sqlite/scripts/dictionary_overlay.json": json.dumps({"dictionaries": {
        "aa": {"group": "G", "hasAccent": True}, "bb": {"group": "G", "hasAccent": False, "englishHeadwords": True}}}),
    "hwnorm2/dictlist.txt": "aa\n",
    "cologne-stardict/dictdata.py": "\t'aa': ['first', 'sa-en'],\n\t'bb': ['second', 'en-sa'],\n",
    "csl-devanagari/scripts/redo_all.sh": "dicts=(aa bb)\nfor dict in x; do\n",
}
WANTED = {
    "aa": {"name": "First", "group": "G", "headwords": "sanskrit", "accent": True, "folder_year": "2020"},
    "bb": {"name": "Second", "group": "G", "headwords": "english", "accent": False, "folder_year": "2026"},
}
KNOWN = {"list": "hwnorm2/dictlist.txt", "what": "missing", "dictionaries": ["bb"], "status": "intended", "reason": "r"}


def run(tmp_path: Path, samples: dict[str, str], differences: list[dict]) -> int:
    for name, text in samples.items():
        (tmp_path / name.replace("/", "__")).write_text(text, encoding="utf-8")
    listed = tmp_path / "list.json"
    listed.write_text(json.dumps({"dictionaries": WANTED, "differences": differences}), encoding="utf-8")
    return dl.check(tmp_path, listed)


def test_there_is_a_sample_for_every_list() -> None:
    assert SAMPLES.keys() == dl.LISTS.keys()


def test_recorded_differences_pass(tmp_path: Path) -> None:
    assert run(tmp_path, SAMPLES, [KNOWN]) == 0


def test_an_unrecorded_difference_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(tmp_path, SAMPLES, []) == 1
    assert "NEW     hwnorm2/dictlist.txt: bb: missing" in capsys.readouterr().out


def test_a_recorded_difference_that_is_gone_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(tmp_path, SAMPLES | {"hwnorm2/dictlist.txt": "aa\nbb\n"}, [KNOWN]) == 1
    assert "FIXED   hwnorm2/dictlist.txt: bb" in capsys.readouterr().out


@pytest.mark.parametrize("name", list(dl.LISTS))
def test_losing_a_dictionary_is_caught_in_every_list(name: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    changed = SAMPLES[name].replace("aa", "zz").replace("AA", "ZZ")
    assert run(tmp_path, SAMPLES | {name: changed}, [KNOWN]) == 1
    out = capsys.readouterr().out
    assert f"NEW     {name}: aa: missing" in out
    assert f"NEW     {name}: zz: extra" in out


def test_a_different_year_is_caught(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    name = "csl-apidev/dictinfo.php"
    assert run(tmp_path, SAMPLES | {name: SAMPLES[name].replace("2026", "2025")}, [KNOWN]) == 1
    assert f"NEW     {name}: bb: folder_year '2025', expected '2026'" in capsys.readouterr().out


@pytest.mark.parametrize("name", list(dl.LISTS))
def test_an_unreadable_list_is_an_error_not_a_pass(name: str, tmp_path: Path) -> None:
    assert run(tmp_path, SAMPLES | {name: "new format"}, [KNOWN]) == 2


def test_the_committed_list_is_complete() -> None:
    data = json.loads(dl.LIST.read_text(encoding="utf-8"))
    codes = list(data["dictionaries"])
    assert codes == sorted(codes)
    for entry in data["dictionaries"].values():
        assert entry.keys() == {"name", "group", "headwords", "accent", "folder_year", "public"}
    for d in data["differences"]:
        assert d["status"] in ("open", "intended")
        assert d["reason"]
        assert set(d["dictionaries"]) <= set(codes) or d["what"] == "extra"
