"""Correction-event projection materializer (LFS dedup).

Only `correction_events_release.csv` is tracked; the five pipeline-stage
tables are generated projections of it via
`scripts/materialize_correction_events.py`. These tests pin the projection
semantics (column drops, source-layer filters, pre-attribution evidence
levels, the 136-row lcode sidecar) on a synthetic release, plus the repo
hygiene contract (release is the only LFS-tracked correction CSV; the
projections are gitignored).
"""
from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "materialize_correction_events.py"
spec = importlib.util.spec_from_file_location("materialize_correction_events", SCRIPT)
mat = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mat)

PROJECTION_FILES = [
    "correction_events.csv",
    "correction_events_git.csv",
    "correction_events_all.csv",
    "correction_events_typed.csv",
    "correction_events_final.csv",
]


def _row(**overrides: str) -> dict[str, str]:
    row = dict.fromkeys(mat.RELEASE_FIELDS, "")
    row.update(
        {
            "event_id": "obst:v1:form:skd:abc",
            "date": "2018-01-01",
            "source_layer": "form",
            "dict": "skd",
            "lcode": "5590",
            "headword_iast": "testa",
            "old_iast": "testa",
            "new_iast": "testā",
            "evidence_level": "inferred",
            "error_component": "sense",
            "textcrit_class": "substitution",
            "ocr_class": "substitution",
            "errant_type": "R:VOWEL",
            "edit_type": "diacritic",
            "attribution_route": "segment_exact",
        }
    )
    row.update(overrides)
    if "split" not in overrides:
        row["split"] = mat.split_of(row["date"])
    return row


def _write_release(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=mat.RELEASE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def _write_overrides(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=mat.OVERRIDE_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


@pytest.fixture()
def synthetic(tmp_path: Path):
    rows = [
        _row(),
        _row(
            event_id="obst:v1:git:pwg:def", date="2026-01-01", source_layer="git",
            dict="pwg", lcode="12", evidence_level="derived",
        ),
        _row(
            event_id="obst:v1:form:mw:ghi", date="2024-06-01", dict="mw", lcode="77",
        ),
    ]
    release = tmp_path / "correction_events_release.csv"
    overrides = tmp_path / "overrides.csv"
    _write_release(release, rows)
    _write_overrides(
        overrides,
        [
            {
                "release_row": "0",
                "event_id": rows[0]["event_id"],
                "source_layer": "form",
                "release_lcode": "5590",
                "original_lcode": "[L=5590] [p= 1-299]",
            }
        ],
    )
    return release, overrides, tmp_path / "out"


def test_projections_from_synthetic_release(synthetic):
    release, overrides, out = synthetic
    counts = mat.materialize(release, overrides, out)
    assert counts == {"base": 2, "git": 1, "all": 3, "typed": 3, "final": 3}

    fields, final = _read(out / "correction_events_final.csv")
    assert fields == mat.FINAL_FIELDS
    assert "split" not in fields
    assert final[0]["lcode"] == "5590"  # typed/final keep the normalized lcode
    assert final[0]["evidence_level"] == "inferred"

    fields, typed = _read(out / "correction_events_typed.csv")
    assert fields == mat.TYPED_FIELDS
    for dropped in ("textcrit_class", "ocr_class", "errant_type", "edit_type"):
        assert dropped not in fields

    fields, base = _read(out / "correction_events.csv")
    assert fields == mat.BASE_FIELDS
    assert [row["source_layer"] for row in base] == ["form", "form"]
    assert base[0]["lcode"] == "[L=5590] [p= 1-299]"  # sidecar restores the original
    assert base[0]["evidence_level"] == "derived"  # pre-attribution level

    _, git_rows = _read(out / "correction_events_git.csv")
    assert [row["source_layer"] for row in git_rows] == ["git"]
    assert git_rows[0]["evidence_level"] == "observed"

    _, all_rows = _read(out / "correction_events_all.csv")
    assert [row["evidence_level"] for row in all_rows] == ["derived", "observed", "derived"]
    assert all_rows[0]["lcode"] == "[L=5590] [p= 1-299]"


def test_split_mismatch_is_rejected(synthetic):
    release, overrides, out = synthetic
    rows = [_row(split="test")]  # date 2018 => train, not test
    _write_release(release, rows)
    _write_overrides(overrides, [])
    with pytest.raises(ValueError, match="split"):
        mat.materialize(release, overrides, out)


def test_stale_override_is_rejected(synthetic):
    release, overrides, out = synthetic
    _write_overrides(
        overrides,
        [
            {
                "release_row": "99",
                "event_id": "obst:v1:form:skd:abc",
                "source_layer": "form",
                "release_lcode": "5590",
                "original_lcode": "[L=5590] [p= 1-299]",
            }
        ],
    )
    with pytest.raises(ValueError, match="past the end"):
        mat.materialize(release, overrides, out)


def test_lfs_pointer_release_is_rejected(tmp_path: Path):
    release = tmp_path / "correction_events_release.csv"
    release.write_bytes(b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 1\n")
    overrides = tmp_path / "overrides.csv"
    _write_overrides(overrides, [])
    with pytest.raises(ValueError, match="LFS pointer"):
        mat.materialize(release, overrides, tmp_path / "out")


def test_only_the_release_is_lfs_tracked_and_projections_are_ignored():
    attributes = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "correction_events_release.csv filter=lfs" in attributes
    assert "correction_events*.csv" not in attributes
    ignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for name in PROJECTION_FILES:
        assert f"observatory/site/src/data/{name}" in ignore
