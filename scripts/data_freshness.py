#!/usr/bin/env python3
"""Fail when the committed data is older than the allowed number of days.

Two pipelines commit data, and each writes its own time stamp:

- `data/manifest.json` (`transformed_at`) by refresh-observatory.yml
- `data/summary.json` (`fetched_at`) by refresh.yml

A refresh can run green and still not reach `main`. This check reads only what
is committed, so it notices that. No network. A missing or unreadable time
stamp counts as a failure.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from _common import force_utf8_stdio, repo_root

SOURCES = (("data/manifest.json", "transformed_at"), ("data/summary.json", "fetched_at"))


def age_days(root: Path, name: str, key: str, now: datetime) -> float:
    stamp = json.loads((root / name).read_text(encoding="utf-8"))[key]
    then = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if then.tzinfo is None:  # transform.py writes runner time, which is UTC
        then = then.replace(tzinfo=timezone.utc)
    return (now - then).total_seconds() / 86400


def check(root: Path, max_days: float, now: datetime) -> list[tuple[bool, str]]:
    results = []
    for name, key in SOURCES:
        try:
            age = age_days(root, name, key, now)
        except (OSError, ValueError, KeyError, AttributeError, TypeError) as error:
            results.append((False, f"{name}: no readable {key} ({type(error).__name__})"))
            continue
        results.append((age <= max_days, f"{name}: {age:.1f} days old, limit {max_days:g}"))
    return results


def main(argv: list[str] | None = None) -> int:
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-days", type=float, default=14)
    args = parser.parse_args(argv)
    results = check(repo_root(), args.max_days, datetime.now(timezone.utc))
    for ok, message in results:
        print(("OK: " if ok else "::error::The committed data is stale. ") + message)
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
