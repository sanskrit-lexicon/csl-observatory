"""Verify PWG citation count provenance and denominator contract."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_pwg_citation_count_provenance_check() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "pwg_citation_count_provenance.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"pwg_citation_count_provenance.py --check failed:\n{result.stdout}\n{result.stderr}"
