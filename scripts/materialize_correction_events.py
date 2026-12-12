#!/usr/bin/env python3
"""Materialize the derived OBS-T correction-event projections from the release.

`correction_events_release.csv` is the ONE tracked copy of the corpus (the
public, SHA-pinned E32 table). The five pipeline-stage tables it was cut from
-- base (`correction_events.csv`), git layer (`correction_events_git.csv`),
union (`correction_events_all.csv`), typed (`correction_events_typed.csv`) and
final (`correction_events_final.csv`) -- are exact projections of it:

* final  = release minus the `split` column
* typed  = final minus the Phase-4 crosswalk columns
  (`textcrit_class`, `ocr_class`, `errant_type`, `edit_type`)
* base / git / all = the 24-column pre-attribution schema, filtered by
  `source_layer` (base = form rows, git = git rows, all = every row), with the
  pre-attribution `evidence_level` restored (form rows `derived`, git rows
  `observed` -- Phase 3 overwrites this column in typed/final/release).

One cell class cannot be reconstructed from the release alone: Phase 3
normalizes 136 form-row `lcode` cells (`[L=5590] [p= 1-299]` -> `5590`). Those
original values are preserved in the 8 KB sidecar
`correction_events_base_lcode_overrides.csv` (keyed by 0-based release row,
validated against event_id/source_layer/release_lcode on every run), so the
materialized base/all tables are byte-identical to the historical ones.

The projections are local pipeline artifacts: they are gitignored, and this
script regenerates them on demand (the Phase 1-4 builders also still write
them when the corpus is rebuilt from sources).

Usage:
    python scripts/materialize_correction_events.py
    python scripts/materialize_correction_events.py --only final typed
    python scripts/materialize_correction_events.py --check
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "observatory" / "site" / "src" / "data"
RELEASE_CSV = DATA / "correction_events_release.csv"
OVERRIDES_CSV = DATA / "correction_events_base_lcode_overrides.csv"
csv.field_size_limit(10_000_000)

BASE_FIELDS = [
    "event_id", "date", "source_layer", "dict", "lcode", "headword_iast",
    "old_iast", "new_iast", "old_raw", "new_raw", "inline_comment",
    "edit_ops", "edit_distance", "script_old", "script_new", "comment_raw",
    "source_path", "commit_sha", "edit_space", "error_type_empirical",
    "corrector", "corrector_name", "latency_days", "evidence_level",
]
FINAL_FIELDS = BASE_FIELDS[:-1] + [
    "error_component", "textcrit_class", "ocr_class", "errant_type",
    "edit_type", "attribution_route", "evidence_level",
]
TYPED_FIELDS = BASE_FIELDS[:-1] + [
    "error_component", "attribution_route", "evidence_level",
]
RELEASE_FIELDS = FINAL_FIELDS + ["split"]

PROJECTIONS = {
    "base": ("correction_events.csv", BASE_FIELDS),
    "git": ("correction_events_git.csv", BASE_FIELDS),
    "all": ("correction_events_all.csv", BASE_FIELDS),
    "typed": ("correction_events_typed.csv", TYPED_FIELDS),
    "final": ("correction_events_final.csv", FINAL_FIELDS),
}

OVERRIDE_FIELDS = [
    "release_row", "event_id", "source_layer", "release_lcode", "original_lcode",
]

# Temporal split policy, mirrored from scripts/obs_t_release.py (kept local so
# this module stays importable without the scripts/ directory on sys.path).
TEST_FROM = 2025
DEV_FROM = 2023

LFS_MAGIC = b"version https://git-lfs.github.com/spec/v1"


def split_of(date: str) -> str:
    if not date:
        return "train"
    year = int(date[:4])
    if year >= TEST_FROM:
        return "test"
    if year >= DEV_FROM:
        return "dev"
    return "train"


def _guard_not_lfs_pointer(path: Path) -> None:
    with path.open("rb") as handle:
        if handle.read(64).startswith(LFS_MAGIC):
            raise ValueError(
                f"{path} is an un-smudged Git LFS pointer; run `git lfs pull` first"
            )


def load_overrides(path: Path) -> dict[int, dict[str, str]]:
    overrides: dict[int, dict[str, str]] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != OVERRIDE_FIELDS:
            raise ValueError(f"{path}: unexpected header {reader.fieldnames}")
        for row in reader:
            index = int(row["release_row"])
            if index in overrides:
                raise ValueError(f"{path}: duplicate release_row {index}")
            overrides[index] = row
    return overrides


def _project(
    row: dict[str, str],
    fields: list[str],
    *,
    evidence_level: str | None = None,
    lcode: str | None = None,
) -> dict[str, str]:
    projected = {field: row[field] for field in fields}
    if lcode is not None and "lcode" in projected:
        projected["lcode"] = lcode
    if evidence_level is not None and "evidence_level" in projected:
        projected["evidence_level"] = evidence_level
    return projected


def materialize(
    release_path: Path = RELEASE_CSV,
    overrides_path: Path = OVERRIDES_CSV,
    output_dir: Path = DATA,
    only: list[str] | None = None,
) -> dict[str, int]:
    """Write the selected projections of `release_path` into `output_dir`."""
    _guard_not_lfs_pointer(release_path)
    overrides = load_overrides(overrides_path)
    selected = only or list(PROJECTIONS)
    unknown = [name for name in selected if name not in PROJECTIONS]
    if unknown:
        raise ValueError(f"unknown projection(s): {', '.join(unknown)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    handles = {}
    writers = {}
    counts = dict.fromkeys(selected, 0)
    seen_overrides: set[int] = set()
    try:
        for name in selected:
            filename, fields = PROJECTIONS[name]
            handle = (output_dir / filename).open("w", newline="", encoding="utf-8")
            handles[name] = handle
            writers[name] = csv.DictWriter(handle, fieldnames=fields)
            writers[name].writeheader()

        with release_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != RELEASE_FIELDS:
                raise ValueError(
                    f"{release_path}: unexpected header {reader.fieldnames}"
                )
            for index, row in enumerate(reader):
                if row["split"] != split_of(row["date"]):
                    raise ValueError(
                        f"{release_path}: row {index} split {row['split']!r} "
                        f"disagrees with date {row['date']!r}"
                    )
                override = overrides.get(index)
                original_lcode = None
                if override is not None:
                    seen_overrides.add(index)
                    for field in ("event_id", "source_layer"):
                        if row[field] != override[field]:
                            raise ValueError(
                                f"{overrides_path}: row {index} {field} "
                                f"{override[field]!r} != release {row[field]!r}"
                            )
                    if row["lcode"] != override["release_lcode"]:
                        raise ValueError(
                            f"{overrides_path}: row {index} release_lcode "
                            f"{override['release_lcode']!r} != release {row['lcode']!r}"
                        )
                    original_lcode = override["original_lcode"]

                pre_evidence = (
                    "derived" if row["source_layer"] == "form" else "observed"
                )
                if "final" in writers:
                    writers["final"].writerow(_project(row, FINAL_FIELDS))
                    counts["final"] += 1
                if "typed" in writers:
                    writers["typed"].writerow(_project(row, TYPED_FIELDS))
                    counts["typed"] += 1
                if "all" in writers:
                    writers["all"].writerow(
                        _project(
                            row, BASE_FIELDS,
                            evidence_level=pre_evidence, lcode=original_lcode,
                        )
                    )
                    counts["all"] += 1
                if row["source_layer"] == "form" and "base" in writers:
                    writers["base"].writerow(
                        _project(
                            row, BASE_FIELDS,
                            evidence_level=pre_evidence, lcode=original_lcode,
                        )
                    )
                    counts["base"] += 1
                if row["source_layer"] == "git" and "git" in writers:
                    writers["git"].writerow(
                        _project(
                            row, BASE_FIELDS,
                            evidence_level=pre_evidence, lcode=original_lcode,
                        )
                    )
                    counts["git"] += 1
    finally:
        for handle in handles.values():
            handle.close()

    stale = sorted(set(overrides) - seen_overrides)
    if stale:
        raise ValueError(
            f"{overrides_path}: {len(stale)} override row(s) past the end of "
            f"{release_path} (first: {stale[0]}); regenerate the sidecar"
        )
    return counts


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check(
    release_path: Path = RELEASE_CSV,
    overrides_path: Path = OVERRIDES_CSV,
    output_dir: Path = DATA,
    only: list[str] | None = None,
) -> int:
    """Regenerate into a temp dir and byte-compare against `output_dir`."""
    selected = only or list(PROJECTIONS)
    with tempfile.TemporaryDirectory() as tmp:
        counts = materialize(release_path, overrides_path, Path(tmp), only=selected)
        drift = []
        for name in selected:
            filename = PROJECTIONS[name][0]
            existing = output_dir / filename
            if not existing.is_file():
                drift.append(f"{filename}: missing (run without --check)")
            elif _sha256(existing) != _sha256(Path(tmp) / filename):
                drift.append(f"{filename}: bytes differ from the release projection")
    if drift:
        raise SystemExit("correction-event projection drift: " + "; ".join(drift))
    total = sum(counts.values())
    print(f"OK: {len(counts)} projection(s), {total} rows regenerate byte-identically")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--release", type=Path, default=RELEASE_CSV)
    parser.add_argument("--overrides", type=Path, default=OVERRIDES_CSV)
    parser.add_argument("--output-dir", type=Path, default=DATA)
    parser.add_argument(
        "--only", nargs="+", choices=sorted(PROJECTIONS),
        help="only materialize these projections (default: all five)",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="regenerate into a temp dir and byte-compare with --output-dir",
    )
    args = parser.parse_args(argv)
    try:
        if args.check:
            return check(args.release, args.overrides, args.output_dir, args.only)
        counts = materialize(args.release, args.overrides, args.output_dir, args.only)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for name, count in counts.items():
        print(f"wrote {args.output_dir / PROJECTIONS[name][0]}  ({count} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
