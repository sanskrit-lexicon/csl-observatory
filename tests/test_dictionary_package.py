"""A package must be repeatable, complete, and must not lose a record number."""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "dictionary_package.py"


def tool(*args: object) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


def make_records(folder: Path, numbers: list[str]) -> Path:
    folder.mkdir(exist_ok=True)
    (folder / "xyz.records.gz").write_bytes(gzip.compress("".join(f"{n}\tkey{n}\thash\n" for n in numbers).encode()))
    (folder / "summary.json").write_text(json.dumps(
        {"sources": {"csl-orig": "abc"}, "dictionaries": {"xyz": {"records": len(numbers)}}}), encoding="utf-8")
    return folder


@pytest.fixture
def work(tmp_path: Path) -> Path:
    web = tmp_path / "build" / "xyz" / "web" / "webtc"
    web.mkdir(parents=True)
    (web / "getword.php").write_text("<?php", encoding="utf-8")
    downloads = tmp_path / "build" / "xyz" / "downloads"
    downloads.mkdir()
    for name in ("xyzxml.zip", "redo_xml.sh"):
        (downloads / name).write_text(name, encoding="utf-8")
    pywork = tmp_path / "build" / "xyz" / "pywork"
    pywork.mkdir()
    for name in ("xyz.xml", "xyzhw.txt", "make_xml.py"):
        (pywork / name).write_text(name, encoding="utf-8")
    (tmp_path / "list.json").write_text(json.dumps(
        {"dictionaries": {"xyz": {"name": "X", "public": True}, "pd": {"name": "P", "public": False}}}), encoding="utf-8")
    (tmp_path / "retired.json").write_text(json.dumps({"retired": {}}), encoding="utf-8")
    make_records(tmp_path / "records", ["1", "2", "2.1"])
    r = tool("pack", "--build", tmp_path / "build", "--out", tmp_path / "package", "--dict", "xyz")
    assert r.returncode == 0, r.stderr
    return tmp_path


def finish(work: Path, *extra: object) -> subprocess.CompletedProcess:
    return tool("finish", "--version", "v2", "--package", work / "package", "--records", work / "records",
                "--list", work / "list.json", "--retired", work / "retired.json", *extra)


def previous(work: Path, numbers: list[str]) -> Path:
    old = make_records(work / "old", numbers)
    (old / "package.json").write_text(json.dumps({"version": "v1"}), encoding="utf-8")
    return old


def test_archive_is_repeatable_and_holds_only_what_the_site_needs(work: Path) -> None:
    tool("pack", "--build", work / "build", "--out", work / "again", "--dict", "xyz")
    first = work / "package" / "xyz.tar.gz"
    assert first.read_bytes() == (work / "again" / "xyz.tar.gz").read_bytes()
    with tarfile.open(first) as tar:
        assert tar.getnames() == [
            "xyz/downloads/xyzxml.zip", "xyz/pywork/xyz.xml", "xyz/pywork/xyzhw.txt", "xyz/web/webtc/getword.php"]


def test_contents_and_checksums(work: Path) -> None:
    r = finish(work, "--source", "csl-homepage=def", "--previous", previous(work, ["1", "2"]))
    assert r.returncode == 0, r.stdout + r.stderr
    contents = json.loads((work / "package" / "package.json").read_text(encoding="utf-8"))
    assert (contents["version"], contents["previous"], contents["sources"]) == (
        "v2", "v1", {"csl-orig": "abc", "csl-homepage": "def"})
    assert contents["dictionaries"]["xyz"]["records"] == 3
    sums = dict(reversed(x.split("  ")) for x in (work / "package" / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
    assert sums.keys() == {"package.json", "xyz.records.gz", "xyz.tar.gz"}
    for name, value in sums.items():
        assert hashlib.sha256((work / "package" / name).read_bytes()).hexdigest() == value


def test_a_lost_record_number_stops_the_package(work: Path) -> None:
    r = finish(work, "--previous", previous(work, ["1", "2", "7"]))
    assert r.returncode == 1
    assert "xyz: 1 record numbers are gone or have fewer records: 7 (key7)" in r.stdout
    assert not (work / "package" / "package.json").exists()


def test_losing_one_of_several_records_with_the_same_number_is_a_loss(work: Path) -> None:
    r = finish(work, "--previous", previous(work, ["1", "2", "2"]))
    assert r.returncode == 1
    assert "2 (key2)" in r.stdout


def test_a_number_that_now_has_another_headword_is_reported(work: Path) -> None:
    old = previous(work, ["1"])
    (old / "xyz.records.gz").write_bytes(gzip.compress(b"1\told\thash\n"))
    r = finish(work, "--previous", old)
    assert r.returncode == 0
    assert "NOTE  xyz: 1 record numbers have another headword: 1 (old -> key1)" in r.stdout


def test_a_retired_record_number_is_accepted(work: Path) -> None:
    (work / "retired.json").write_text(json.dumps({"retired": {"xyz": {"7": "joined with 2"}}}), encoding="utf-8")
    assert finish(work, "--previous", previous(work, ["1", "2", "7"])).returncode == 0


def test_an_empty_previous_package_is_not_a_pass(work: Path) -> None:
    (work / "nothing").mkdir()
    assert finish(work, "--previous", work / "nothing").returncode == 1


@pytest.mark.parametrize("codes", [{"xyz": True, "new": True}, {"xyz": False}])
def test_the_package_must_match_the_dictionary_list(work: Path, codes: dict[str, bool]) -> None:
    (work / "list.json").write_text(json.dumps(
        {"dictionaries": {c: {"public": p} for c, p in codes.items()}}), encoding="utf-8")
    assert finish(work).returncode == 1
