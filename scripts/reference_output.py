#!/usr/bin/env python3
"""Record what the dictionary build produces, and compare two recordings.

The weekly build checks that every dictionary's XML is valid. It does not notice
when valid output changes. This script records the output of a build so that a
code change can be tested against it.

    snapshot  read a finished build and write a recording
    compare   compare two recordings; exit 1 when anything differs

For each dictionary a recording holds a hash of the XML and headword file, one
hash per record, the rows of every SQLite database, every other web file, and
the rendered HTML of a fixed sample of entries.

It reads the build only. It never writes to csl-orig or to the generated tree.
See docs/REFERENCE_OUTPUT.md.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sqlite3
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from _common import run

FORMAT = 1
RENDERER = Path(__file__).resolve().parent / "reference_render.php"
RECORD_RE = re.compile(r"<key1>(.*?)</key1>.*<L>(.*?)</L>")
TAG_RE = re.compile(r"<([A-Za-z][\w.-]*)((?:\s+[\w:.-]+=\"[^\"]*\")*)")
ATTR_RE = re.compile(r"([\w:.-]+)=")
VIEWS = (("roman", "yes"), ("deva", "no"))
RANDOM_KEYS, LONGEST_KEYS, KEYS_PER_TAG = 100, 10, 2
# Entries that have failed on the live site stay in the sample for good.
ALWAYS = {
    "pwg": ["kim", "vart", "tAra"],
    "skd": ["agniH"],
    "gra": ["A", "Bf", "pra", "vfD", "aBi", "pari", "upa"],
}
# The builder writes the day of the build into download.html.
BUILD_DATE_RE = re.compile(rb"(Last modified: )\d\d/\d\d/\d{4}")
TEXT_SUFFIXES = {".php", ".js", ".css", ".html", ".htm", ".txt", ".xml", ".json", ".sh", ".py", ""}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def text_bytes(path: Path) -> bytes:
    """File bytes. Text files are normalised for line endings and the build date."""
    data = path.read_bytes()
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return data
    return BUILD_DATE_RE.sub(rb"\1DATE", data.replace(b"\r\n", b"\n"))


def read_records(xml: Path) -> list[tuple[str, str, str]]:
    """Every record as (L number, headword, whole line)."""
    out = []
    with xml.open(encoding="utf-8", newline="\n") as f:
        for line in f:
            if line.startswith("<H"):
                line = line.rstrip("\r\n")
                m = RECORD_RE.search(line)
                if not m:
                    raise ValueError(f"{xml}: record without key1 or L: {line[:120]}")
                out.append((m[2], m[1], line))
    return out


def database_tables(path: Path) -> dict[str, dict]:
    """Row count and content hash per table. File bytes are not comparable."""
    con = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        out = {}
        for name, sql in con.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
            h, rows = hashlib.sha256(" ".join(sql.split()).encode()), 0
            # A table name cannot be a bound parameter; this one comes from the database itself.
            for row in con.execute(f'SELECT * FROM "{name}" ORDER BY rowid'):  # noqa: S608
                h.update(repr(row).encode("utf-8", "surrogatepass"))
                rows += 1
            out[f"{path.name}:{name}"] = {"rows": rows, "sha256": h.hexdigest()}
        return out
    finally:
        con.close()


def sample_keys(code: str, records: list[tuple[str, str, str]]) -> list[str]:
    """A stable sample: hash-chosen, longest, and some entries per kind of markup.

    Choosing by hash keeps the sample the same when unrelated entries are added.
    """
    order = {k: sha(f"{code}/{k}".encode()) for _, k, _ in records}
    keys = set(sorted(order, key=order.__getitem__)[:RANDOM_KEYS])
    length: Counter[str] = Counter()
    by_tag: dict[str, set[str]] = {}
    for _, key, line in records:
        length[key] += len(line)
        for tag, attrs in set(TAG_RE.findall(line)):
            kind = f"{tag} {' '.join(ATTR_RE.findall(attrs))}"
            best = by_tag.setdefault(kind, set())
            best.add(key)
            if len(best) > KEYS_PER_TAG:
                best.remove(max(best, key=order.__getitem__))
    keys.update(sorted(length, key=lambda k: (-length[k], k))[:LONGEST_KEYS])
    keys.update(*by_tag.values())
    keys.update(k for k in ALWAYS.get(code, []) if k in order)
    return sorted(keys)


def render(web: Path, keys: list[str], php: str) -> list[dict]:
    requests = [{"key": k, "filter": f, "accent": a} for k in keys for f, a in VIEWS]
    results: list[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        todo, out = Path(tmp) / "requests.jsonl", Path(tmp) / "out.jsonl"
        while len(results) < len(requests):
            todo.write_text("".join(json.dumps(r) + "\n" for r in requests[len(results):]),
                            encoding="utf-8")
            out.write_bytes(b"")
            proc = run([php, str(RENDERER), str(web), str(todo), str(out)], timeout=900)
            got = [json.loads(x) for x in out.read_text(encoding="utf-8").split("\n") if x]
            if not got:
                raise RuntimeError(f"{web}: renderer produced nothing: {proc.stderr[:400]}")
            results += got
    return results


def write_lines(path: Path, lines: list[str]) -> None:
    # mtime=0 and no file name, so identical content gives identical bytes.
    with path.open("wb") as raw, gzip.GzipFile("", "wb", 9, raw, mtime=0) as f:
        f.write("".join(x + "\n" for x in lines).encode("utf-8"))


def read_lines(path: Path) -> list[str]:
    return gzip.decompress(path.read_bytes()).decode("utf-8").split("\n")[:-1]


def snapshot_one(code: str, build: Path, out: Path, php: str) -> dict:
    base = build / code
    xml, hw, web = (base / "pywork" / f"{code}.xml", base / "pywork" / f"{code}hw.txt", base / "web")
    records = read_records(xml)
    if not records:
        raise ValueError(f"{xml}: no records")
    write_lines(out / f"{code}.records.gz",
                [f"{n}\t{k}\t{sha(line.encode())[:16]}" for n, k, line in records])
    databases: dict[str, dict] = {}
    for db in sorted((web / "sqlite").glob("*.sqlite")):
        databases |= database_tables(db)
    files = sorted(
        f"{p.relative_to(web).as_posix()}\t{sha(text_bytes(p))}"
        for p in web.rglob("*") if p.is_file() and p.suffix != ".sqlite")
    write_lines(out / f"{code}.files.gz", files)
    pages = render(web, sample_keys(code, records), php)
    page_lines = [json.dumps(p, ensure_ascii=False, sort_keys=True) for p in pages]
    write_lines(out / f"{code}.pages.gz", page_lines)
    return {
        "records": len(records),
        "xml": sha(text_bytes(xml)),
        "headwords": sha(text_bytes(hw)),
        "databases": databases,
        "web_files": {"count": len(files), "sha256": sha("\n".join(files).encode())},
        "pages": {"count": len(pages), "sha256": sha("\n".join(page_lines).encode()),
                  "status": dict(sorted(Counter(p["status"] for p in pages).items()))},
    }


def snapshot(args: argparse.Namespace) -> int:
    build, out = Path(args.build).resolve(), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    codes = args.dict or sorted(
        p.name for p in build.iterdir() if (p / "pywork" / f"{p.name}.xml").is_file())
    if not codes:
        print(f"ERROR: no built dictionaries in {build}", file=sys.stderr)
        return 2
    with ThreadPoolExecutor(args.jobs) as pool:
        done = list(pool.map(lambda c: snapshot_one(c, build, out, args.php), codes))
    summary = {"format": FORMAT, "sources": dict(s.split("=", 1) for s in args.source),
               "dictionaries": dict(zip(codes, done, strict=True))}
    write_summary(out, summary)
    for code, d in summary["dictionaries"].items():
        print(f"{code}: {d['records']} records, {d['pages']['count']} pages {d['pages']['status']}")
    return 0


def write_summary(out: Path, summary: dict) -> None:
    (out / "summary.json").write_text(
        json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def merge(args: argparse.Namespace) -> int:
    """Join the summaries of a build that was split over several machines."""
    out = Path(args.out)
    parts = [json.loads((Path(p) / "summary.json").read_text(encoding="utf-8")) for p in args.parts]
    if any((p["format"], p["sources"]) != (parts[0]["format"], parts[0]["sources"]) for p in parts):
        print("ERROR: the parts were built from different sources", file=sys.stderr)
        return 2
    codes = [c for p in parts for c in p["dictionaries"]]
    if len(codes) != len(set(codes)):
        print("ERROR: a dictionary occurs in two parts", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for part in args.parts:
        for f in Path(part).glob("*.gz"):
            (out / f.name).write_bytes(f.read_bytes())
    write_summary(out, parts[0] | {"dictionaries": {c: d for p in parts for c, d in p["dictionaries"].items()}})
    print(f"merged {len(codes)} dictionaries")
    return 0


def keyed(lines: list[str], kind: str) -> dict[str, str]:
    """Lines by identity. Repeated record numbers get a running suffix."""
    out: dict[str, str] = {}
    seen: Counter[str] = Counter()
    for line in lines:
        if kind == "pages":
            p = json.loads(line)
            ident, value = f"{p['key']} ({p['filter']})", p["status"] + p["html"]
        else:
            ident, _, value = line.partition("\t")
        seen[ident] += 1
        out[ident if seen[ident] == 1 else f"{ident}#{seen[ident]}"] = value
    return out


def explain(code: str, kind: str, old: Path, new: Path, limit: int) -> str:
    a, b = old / f"{code}.{kind}.gz", new / f"{code}.{kind}.gz"
    if not (a.is_file() and b.is_file()):
        return "details not available (summary only)"
    x, y = (keyed(read_lines(p), kind) for p in (a, b))
    groups = {"changed": [k for k in x if k in y and x[k] != y[k]],
              "missing": [k for k in x if k not in y], "new": [k for k in y if k not in x]}
    found = [f"{len(v)} {name} ({', '.join(v[:limit])}{', ...' if len(v) > limit else ''})"
             for name, v in groups.items() if v]
    return "; ".join(found) or "same content in a different order"


def compare(args: argparse.Namespace) -> int:
    old, new = Path(args.old), Path(args.new)
    a, b = (json.loads((p / "summary.json").read_text(encoding="utf-8")) for p in (old, new))
    if a["format"] != b["format"]:
        print("ERROR: the recordings use different formats", file=sys.stderr)
        return 2
    x, y = a["dictionaries"], b["dictionaries"]
    wanted = args.dict or sorted(x.keys() | y.keys())
    if not wanted:
        print("ERROR: nothing to compare", file=sys.stderr)
        return 2
    problems: list[str] = []
    for code in wanted:
        if code not in x or code not in y:
            problems.append(f"{code}: only in the {'new' if code in y else 'old'} recording"
                            if code in x or code in y else f"{code}: in neither recording")
            continue
        d, e = x[code], y[code]
        if d["xml"] != e["xml"]:
            problems.append(f"{code} records: {explain(code, 'records', old, new, args.limit)}")
        if d["headwords"] != e["headwords"]:
            problems.append(f"{code} headword file differs")
        tables = [t for t in sorted(d["databases"].keys() | e["databases"].keys())
                  if d["databases"].get(t) != e["databases"].get(t)]
        if tables:
            problems.append(f"{code} database tables differ: {', '.join(tables)}")
        if d["web_files"] != e["web_files"]:
            # The per-file hashes decide, not the listing order: an order-only
            # shuffle (same files, same content) is not a change in what the
            # dictionaries show, so it must not redden the compare (nightly
            # 27-12: stc flapped on exactly this).
            why = explain(code, "files", old, new, args.limit)
            if why != "same content in a different order":
                problems.append(f"{code} web files: {why}")
        if d["pages"] != e["pages"]:
            problems.append(f"{code} rendered pages: {explain(code, 'pages', old, new, args.limit)}")
    for p in problems:
        print(f"DIFFERENT  {p}")
    print(f"{len(wanted)} dictionaries compared, {len(problems)} differences")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    s = sub.add_parser("snapshot", help="record a finished build")
    s.add_argument("--build", required=True, help="folder that holds one generated folder per dictionary")
    s.add_argument("--out", required=True)
    s.add_argument("--dict", nargs="*", help="dictionary codes (default: every one that was built)")
    s.add_argument("--source", nargs="*", default=[], metavar="REPO=COMMIT")
    s.add_argument("--php", default="php")
    s.add_argument("--jobs", type=int, default=4)
    s.set_defaults(func=snapshot)
    m = sub.add_parser("merge", help="join recordings of different dictionaries")
    m.add_argument("--out", required=True)
    m.add_argument("parts", nargs="+")
    m.set_defaults(func=merge)
    c = sub.add_parser("compare", help="compare two recordings")
    c.add_argument("old")
    c.add_argument("new")
    c.add_argument("--dict", nargs="*")
    c.add_argument("--limit", type=int, default=5, help="examples to print per difference")
    c.set_defaults(func=compare)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
