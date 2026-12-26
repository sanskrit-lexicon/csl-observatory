#!/usr/bin/env python3
"""Pack a finished dictionary build into one numbered, checkable package.

    pack    one archive per dictionary: web folder, download files, XML and headwords
    finish  check the package and write its contents list and checksums

`finish` stops with exit code 1 when
  - a public dictionary of data/dictionaries.json is missing, or an unknown one is there;
  - a record number of the previous package is gone, or has fewer records, and is
    not listed in data/retired_records.json. Links and citations use these numbers.

It reads the build only. See docs/DICTIONARY_PACKAGE.md.
Prior-art: NEW - 26-12-2026: the csl-orig weekly build checks XML and keeps nothing;
csl-sqlite releases hold databases only, without checksums or source versions.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import sys
import tarfile
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMAT = 1


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pack_one(code: str, build: Path, out: Path) -> None:
    base = build / code
    files = [base / "pywork" / f"{code}.xml", base / "pywork" / f"{code}hw.txt"]
    web = [p for p in (base / "web").rglob("*") if p.is_file()]
    downloads = list((base / "downloads").glob("*.zip"))
    if not web or not downloads:
        raise ValueError(f"{code}: the web folder or the download files were not built")
    files += web + downloads
    # Fixed times, owners and order: the same build gives the same bytes.
    with (out / f"{code}.tar.gz").open("wb") as raw, gzip.GzipFile("", "wb", 6, raw, mtime=0) as gz, \
            tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for p in sorted(files, key=lambda p: p.relative_to(build).as_posix()):
            data = p.read_bytes()
            info = tarfile.TarInfo(p.relative_to(build).as_posix())
            info.size, info.mode = len(data), 0o644
            tar.addfile(info, io.BytesIO(data))


def pack(args: argparse.Namespace) -> int:
    args.out.mkdir(parents=True, exist_ok=True)
    for code in args.dict:
        pack_one(code, args.build, args.out)
        print(f"{code}: {(args.out / f'{code}.tar.gz').stat().st_size / 1e6:.1f} MB")
    return 0


def record_numbers(path: Path) -> dict[str, list[str]]:
    """Record number -> its headwords, from a recording of scripts/reference_output.py.

    Four dictionaries (ABCH, ACPH, ACSJ, NMMB) use one number for several records.
    """
    numbers: dict[str, list[str]] = {}
    for line in gzip.decompress(path.read_bytes()).decode("utf-8").split("\n")[:-1]:
        number, headword, _ = line.split("\t")
        numbers.setdefault(number, []).append(headword)
    return numbers


def lost_records(previous: Path, records: Path, retired: dict[str, dict]) -> tuple[list[str], int]:
    """Problems found, and how many old records were checked."""
    problems, checked = [], 0
    old_files = sorted(previous.glob("*.records.gz"))
    if not old_files:
        return [f"the previous package has no record lists: {previous}"], 0
    for old_file in old_files:
        code = old_file.name.split(".")[0]
        old, new_file = record_numbers(old_file), records / old_file.name
        checked += sum(map(len, old.values()))
        new = record_numbers(new_file) if new_file.is_file() else {}
        lost = [n for n in old if len(new.get(n, [])) < len(old[n]) and n not in retired.get(code, {})]
        moved = [n for n in old if n not in lost and n in new and set(old[n]).isdisjoint(new[n])]
        if lost:
            problems.append(f"{code}: {len(lost)} record numbers are gone or have fewer records: "
                            + some(f"{n} ({old[n][0]})" for n in lost))
        if moved:
            print(f"NOTE  {code}: {len(moved)} record numbers have another headword: "
                  + some(f"{n} ({old[n][0]} -> {new[n][0]})" for n in moved))
    return problems, checked


def some(items: Iterable[str]) -> str:
    shown = list(items)
    return ", ".join(shown[:10]) + (", ..." if len(shown) > 10 else "")


def finish(args: argparse.Namespace) -> int:
    summary = json.loads((args.records / "summary.json").read_text(encoding="utf-8"))
    listed = json.loads(args.list.read_text(encoding="utf-8"))["dictionaries"]
    retired = json.loads(args.retired.read_text(encoding="utf-8"))["retired"]
    public = {c for c, d in listed.items() if d["public"]}
    packed = {p.name.removesuffix(".tar.gz") for p in args.package.glob("*.tar.gz")}
    problems = [f"{c}: missing from the package" for c in sorted(public - packed)]
    problems += [f"{c}: not a public dictionary in {args.list.name}" for c in sorted(packed - public)]
    problems += [f"{c}: packed but not recorded" for c in sorted(packed - summary["dictionaries"].keys())]
    checked = 0
    if args.previous:
        lost, checked = lost_records(args.previous, args.records, retired)
        problems += lost
    for p in problems:
        print(f"STOP  {p}")
    if problems:
        print(f"package {args.version} is not released: {len(problems)} problems")
        return 1
    previous = json.loads((args.previous / "package.json").read_text(encoding="utf-8"))["version"] if args.previous else None
    contents = {
        "format": FORMAT, "version": args.version, "previous": previous, "sources": summary["sources"] | dict(x.split("=", 1) for x in args.source),
        "dictionaries": {c: listed[c] | {
            "file": f"{c}.tar.gz", "bytes": (args.package / f"{c}.tar.gz").stat().st_size,
            "sha256": sha256(args.package / f"{c}.tar.gz"), "records": summary["dictionaries"][c]["records"],
        } for c in sorted(packed)},
    }
    (args.package / "package.json").write_text(
        json.dumps(contents, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for f in args.records.glob("*.records.gz"):
        (args.package / f.name).write_bytes(f.read_bytes())
    names = sorted(p.name for p in args.package.iterdir() if p.name != "SHA256SUMS")
    (args.package / "SHA256SUMS").write_text(
        "".join(f"{sha256(args.package / n)}  {n}\n" for n in names), encoding="utf-8", newline="\n")
    print(f"package {args.version}: {len(packed)} dictionaries, "
          f"{sum(d['records'] for d in contents['dictionaries'].values())} records, "
          + (f"{checked} records of {previous} are all present or retired" if previous else "first package, nothing to compare with"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    p = sub.add_parser("pack", help="write one archive per dictionary")
    p.add_argument("--build", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dict", nargs="+", required=True)
    p.set_defaults(func=pack)
    f = sub.add_parser("finish", help="check the package and write package.json and SHA256SUMS")
    f.add_argument("--version", required=True)
    f.add_argument("--package", type=Path, required=True, help="folder with the archives")
    f.add_argument("--records", type=Path, required=True, help="recording of the same build")
    f.add_argument("--previous", type=Path, help="record lists and package.json of the previous package")
    f.add_argument("--source", nargs="*", default=[], metavar="REPOSITORY=COMMIT", help="further sources")
    f.add_argument("--list", type=Path, default=ROOT / "data" / "dictionaries.json")
    f.add_argument("--retired", type=Path, default=ROOT / "data" / "retired_records.json")
    f.set_defaults(func=finish)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
