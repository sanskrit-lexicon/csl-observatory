#!/usr/bin/env python3
"""Check every hand-kept dictionary list against data/dictionaries.json.

The Cologne repositories each keep their own list of dictionaries. A dictionary
that is missing from one of them is unknown to that part of the site. This
script reads those lists from GitHub and compares them with the one list here.

Exit codes: 0 all differences are recorded, 1 a difference is new or a recorded
one is gone, 2 a list could not be read.

It reads the Cologne repositories only. See docs/DICTIONARY_LIST.md.
Prior-art: PARTIAL - csl-sqlite scripts/make_manifest.py (26-12-2026) builds a
list from the published databases; gap: it does not check the other lists.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ORG = "sanskrit-lexicon"
LIST = Path(__file__).resolve().parents[1] / "data" / "dictionaries.json"
Entries = dict[str, dict]


def rows(pattern: str, *fields: str, start: str = "", end: str = "") -> Callable[[str], Entries]:
    """Reader for one entry per match: the code first, then the named fields.

    `start` and `end` limit the search to the part of the file between them.
    """
    def read(text: str) -> Entries:
        if start:
            _, found, text = text.partition(start)
            if not found:
                raise ValueError(f"marker not found: {start}")
        if end:
            text, found, _ = text.partition(end)
            if not found:
                raise ValueError(f"marker not found: {end}")
        out: Entries = {}
        for m in re.finditer(pattern, text, re.MULTILINE | re.DOTALL):
            code, *values = m.groups()
            out[code.lower()] = dict(zip(fields, values, strict=True))
        return out
    return read


def xml_list(text: str) -> Entries:
    return {c.lower(): {} for c in re.findall(r"<pfx>\s*(\w+)\s*</pfx>", text)}


def overlay(text: str) -> Entries:
    return {c: {"accent": d["hasAccent"], "headwords": "english" if d.get("englishHeadwords") else "sanskrit",
                "group": d["group"]}
            for c, d in json.loads(text)["dictionaries"].items()}


def source_tree(text: str) -> Entries:
    paths = {t["path"] for t in json.loads(text)["tree"]}
    return {c: {} for c in (p.split("/")[0] for p in paths) if f"{c}/{c}.txt" in paths}


def web_parameters(text: str) -> Entries:
    out = rows(r'"dictlo"\s*:\s*"(\w+)",\s*"dictname"\s*:\s*"([^"]*)".*?"dictyear"\s*:\s*"(\d+)",'
               r'\s*"dictaccent"\s*:\s*(True|False)', "name", "folder_year", "accent")(text)
    return {c: d | {"accent": d["accent"] == "True"} for c, d in out.items()}


PHP_YEAR = r'"([A-Z0-9]+)"\s*=>\s*"(\d{4})"'
BUILD_CALL = r"^sh generate_\w+\.sh (\w+)\s+\S*?Scan/(\d{4})"

# Each list, and how to read it. A field that a reader returns is compared too.
LISTS: dict[str, Callable[[str], Entries]] = {
    "csl-orig/v02": source_tree,
    "csl-orig/.github/workflows/generate-dict.yml": rows(r"^\s+- (\w+)\s*?$", start="options:", end="jobs:"),
    "csl-pywork/v02/dictparms.py": rows(r'"dictlo"\s*:\s*"(\w+)",\s*"dictname"\s*:\s*"([^"]*)"', "name"),
    "csl-pywork/v02/redo_cologne_all.sh": rows(BUILD_CALL, "folder_year"),
    "csl-pywork/v02/redo_xampp_all.sh": rows(r"^sh generate_dict\.sh (\w+)"),
    "csl-websanlexicon/v02/dictparms.py": web_parameters,
    "csl-apidev/dictinfo.php": rows(PHP_YEAR, "folder_year", start="$dictyear=", end="$dictyear_older"),
    "csl-apidev/app/dictmeta.php": rows(r"^\s*'(\w+)' => array\('(?:[^'\\]|\\.)*', '(\d{4})'", "folder_year"),
    "csl-apidev/lookup/dictmeta.js": rows(r"^\s*\['([A-Z0-9]+)', '(?:[^'\\]|\\.)*', '(\d{4})'", "folder_year"),
    "csl-apidev/og_meta.php": rows(r"^\s*'(\w+)' => array\('kind' => 'dict'"),
    "csl-homepage/indexdirs.xml": xml_list,
    "csl-sqlite/scripts/dictionary_overlay.json": overlay,
    "hwnorm2/dictlist.txt": rows(r"^(\w+)\s*$"),
    "cologne-stardict/dictdata.py": rows(r"^\s*'(\w+)': \["),
    "csl-devanagari/scripts/redo_all.sh": rows(r"(\w+)", start="dicts=(", end=")"),
}


def fetch(name: str) -> str:
    repo, _, path = name.partition("/")
    url, headers = f"https://raw.githubusercontent.com/{ORG}/{repo}/HEAD/{path}", {"User-Agent": "dictionary-list"}
    if name == "csl-orig/v02":  # a folder, so ask for its file names
        url = f"https://api.github.com/repos/{ORG}/{repo}/git/trees/HEAD:{path}?recursive=1"
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:  # noqa: S310 - fixed https hosts
                return r.read().decode("utf-8-sig")
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
    raise AssertionError


def compare(name: str, listed: Entries, wanted: Entries) -> set[tuple[str, str, str]]:
    """Differences as (list, what, dictionary)."""
    out = {(name, "missing", c) for c in wanted.keys() - listed.keys()}
    out |= {(name, "extra", c) for c in listed.keys() - wanted.keys()}
    out |= {(name, field, c) for c in listed.keys() & wanted.keys()
            for field, value in listed[c].items() if value != wanted[c][field]}
    return out


def recorded(differences: Iterable[dict]) -> dict[tuple[str, str, str], dict]:
    return {(d["list"], d["what"], c): d for d in differences for c in d["dictionaries"]}


def check(folder: Path | None, path: Path = LIST) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    wanted, known = data["dictionaries"], recorded(data["differences"])
    unknown = {k[0] for k in known} - LISTS.keys()
    if unknown:
        print(f"ERROR: differences are recorded for lists that are not read: {sorted(unknown)}")
        return 2

    def read(name: str) -> str | Entries:
        try:
            text = (folder / name.replace("/", "__")).read_text(encoding="utf-8-sig") if folder else fetch(name)
            entries = LISTS[name](text)
        except (OSError, ValueError, KeyError, TimeoutError) as e:
            return f"{type(e).__name__}: {e}"
        return entries or "no dictionaries found; the file format may have changed"

    with ThreadPoolExecutor(8) as pool:
        lists = dict(zip(LISTS, pool.map(read, LISTS), strict=True))
    unread = {n: e for n, e in lists.items() if isinstance(e, str)}
    found: set[tuple[str, str, str]] = set()
    for name, entries in lists.items():
        if not isinstance(entries, str):
            found |= compare(name, entries, wanted)
    gone = {k for k in known.keys() - found if k[0] not in unread}
    for name, error in unread.items():
        print(f"UNREAD  {name}: {error}")
    for name, what, code in sorted(found - known.keys()):
        extra = "" if what in ("missing", "extra") else f" {lists[name][code][what]!r}, expected {wanted[code][what]!r}"
        print(f"NEW     {name}: {code}: {what}{extra}")
    for name, what, code in sorted(gone):
        print(f"FIXED   {name}: {code}: {what} (remove it from the differences in {path.name})")
    still_open = sorted(k for k in found & known.keys() if known[k]["status"] == "open")
    for name, what, code in still_open:
        print(f"open    {name}: {code}: {what}")
    print(f"{len(lists) - len(unread)} of {len(lists)} lists read, {len(wanted)} dictionaries: "
          f"{len(found - known.keys())} new differences, {len(gone)} fixed, {len(still_open)} open, "
          f"{len(found & known.keys()) - len(still_open)} intended")
    if unread:
        return 2
    return 1 if found - known.keys() or gone else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--folder", type=Path, help="read saved copies (repo__path) instead of GitHub")
    ap.add_argument("--list", type=Path, default=LIST)
    args = ap.parse_args()
    return check(args.folder, args.list)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
