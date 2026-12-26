"""The recording must be repeatable, and every kind of change must be caught."""
from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "reference_output.py"

# Stands in for the generated display code: same class, same request variables.
FAKE_PHP = """<?php
class GetwordClass {
  public $status, $table1;
  function __construct() {
    $key = $_REQUEST['key'];
    if ($key === 'boom') { undefined_function(); }
    if ($key === 'dead') { exit(1); }
    if ($key === 'soma') { $this->status = false; $this->table1 = "<p class='errmsg'>x</p>"; return; }
    $this->status = $key !== 'lost';
    $this->table1 = "<b>$key</b> {$_REQUEST['filter']}";
  }
}
"""
KEYS = ["agni", "boom", "dead", "indra", "lost", "soma"]


def make_build(root: Path, code: str = "xyz") -> Path:
    web = root / code / "web"
    (web / "sqlite").mkdir(parents=True)
    (web / "webtc").mkdir()
    (root / code / "pywork").mkdir()
    lines = [f"<H1><h><key1>{k}</key1></h><body><s>{k}</s></body><tail><L>{n}</L></tail></H1>"
             for n, k in enumerate(KEYS, 1)]
    (root / code / "pywork" / f"{code}.xml").write_text("<xyz>\n" + "\n".join(lines) + "\n</xyz>\n", encoding="utf-8")
    (root / code / "pywork" / f"{code}hw.txt").write_text("\n".join(KEYS), encoding="utf-8")
    (web / "webtc" / "getwordClass.php").write_text(FAKE_PHP, encoding="utf-8")
    con = sqlite3.connect(web / "sqlite" / f"{code}.sqlite")
    con.execute(f"CREATE TABLE {code} (key TEXT, lnum DECIMAL(10,2), data TEXT)")
    con.executemany(f"INSERT INTO {code} VALUES (?,?,?)", [(k, n, "x") for n, k in enumerate(KEYS, 1)])  # noqa: S608 - fixed test name
    con.commit()
    con.close()
    return root


def tool(*args: object) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=120)


def record(build: Path, out: Path) -> Path:
    r = tool("snapshot", "--build", build, "--out", out)
    assert r.returncode == 0, r.stderr
    return out


pytestmark = pytest.mark.skipif(shutil.which("php") is None, reason="needs php")


@pytest.fixture
def base(tmp_path: Path) -> tuple[Path, Path]:
    build = make_build(tmp_path / "build")
    return build, record(build, tmp_path / "old")


def test_unchanged_build_is_identical(base: tuple[Path, Path], tmp_path: Path) -> None:
    build, old = base
    new = record(build, tmp_path / "new")
    assert {p.name: p.read_bytes() for p in old.iterdir()} == {p.name: p.read_bytes() for p in new.iterdir()}
    r = tool("compare", old, new)
    assert r.returncode == 0, r.stdout


def test_the_build_date_is_ignored(base: tuple[Path, Path], tmp_path: Path) -> None:
    build, _ = base
    page = build / "xyz" / "web" / "webtc" / "download.html"
    page.write_text("<p>Last modified: 12/26/2026</p>\n", encoding="utf-8")
    a = record(build, tmp_path / "a")
    page.write_text("<p>Last modified: 01/02/2027</p>\n", encoding="utf-8")
    assert tool("compare", a, record(build, tmp_path / "b")).returncode == 0
    page.write_text("<p>Last modified: 01/02/2027!</p>\n", encoding="utf-8")
    assert tool("compare", a, record(build, tmp_path / "c")).returncode == 1


def test_fatal_entries_are_recorded_and_do_not_hide_the_rest(base: tuple[Path, Path]) -> None:
    pages = json.loads((base[1] / "summary.json").read_text(encoding="utf-8"))["dictionaries"]["xyz"]["pages"]
    assert pages["status"] == {"error": 2, "fatal": 4, "not_found": 2, "ok": 4}


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def change_record(b: Path) -> None:
    edit(b / "pywork" / "xyz.xml", "<s>soma</s>", "<s>somA</s>")


def lose_record(b: Path) -> None:
    edit(b / "pywork" / "xyz.xml", "<L>4</L>", "<L>40</L>")


def change_row(b: Path) -> None:
    con = sqlite3.connect(b / "web" / "sqlite" / "xyz.sqlite")
    con.execute("UPDATE xyz SET data='y' WHERE key='agni'")
    con.commit()
    con.close()


def change_page(b: Path) -> None:
    edit(b / "web" / "webtc" / "getwordClass.php", "<b>$key</b>", "<i>$key</i>")


def add_file(b: Path) -> None:
    (b / "web" / "extra.txt").write_text("x", encoding="utf-8")


@pytest.mark.parametrize(("change", "expected"), [
    (change_record, "xyz records: 1 changed (6)"),
    (lose_record, "xyz records: 1 missing (4); 1 new (40)"),
    (change_row, "xyz database tables differ: xyz.sqlite:xyz"),
    (change_page, "xyz rendered pages: 6 changed"),
    (add_file, "xyz web files: 1 new (extra.txt)"),
])
def test_each_kind_of_change_is_caught(base: tuple[Path, Path], tmp_path: Path, change, expected: str) -> None:
    build, old = base
    change(build / "xyz")
    r = tool("compare", old, record(build, tmp_path / "new"))
    assert r.returncode == 1, r.stdout
    assert expected in r.stdout


def test_missing_dictionary_is_a_difference(tmp_path: Path) -> None:
    build = make_build(make_build(tmp_path / "build"), "abc")
    old = record(build, tmp_path / "old")
    shutil.rmtree(build / "abc")
    r = tool("compare", old, record(build, tmp_path / "new"))
    assert r.returncode == 1
    assert "abc: only in the old recording" in r.stdout


def test_merge_equals_one_recording_and_refuses_overlap(tmp_path: Path) -> None:
    whole = record(make_build(make_build(tmp_path / "build"), "abc"), tmp_path / "whole")
    parts = [record(make_build(tmp_path / f"b{c}", c), tmp_path / f"p{c}") for c in ("abc", "xyz")]
    assert tool("merge", "--out", tmp_path / "joined", *parts).returncode == 0
    assert tool("compare", whole, tmp_path / "joined").returncode == 0
    assert tool("merge", "--out", tmp_path / "bad", parts[0], parts[0]).returncode == 2


def test_empty_build_is_an_error(tmp_path: Path) -> None:
    (tmp_path / "build").mkdir()
    assert tool("snapshot", "--build", tmp_path / "build", "--out", tmp_path / "o").returncode == 2
