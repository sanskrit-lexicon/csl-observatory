"""Enforce the shared subprocess contract in scripts/_common.py (H7360).

New git/GitHub subprocess wrappers in scripts/ must delegate to
scripts/_common.py rather than defining private git()/gh()/gh_api()/gh_cli_retry()
helpers. Genuinely different semantics belong in _common.py's docstring as
documented local exceptions.
"""
from __future__ import annotations

import ast
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
FORBIDDEN_WRAPPERS = {"git", "gh", "gh_api", "gh_cli_retry"}

# Documented local exceptions in scripts/_common.py docstring + legacy allowlist.
ALLOWED_EXCEPTIONS = {
    "_common.py",
    "envelope_check.py",
    "pre_push_stale_base_check.py",
    "g17_historical_check.py",
}


def test_no_new_private_git_gh_wrappers() -> None:
    violations: list[str] = []
    for py_file in sorted(SCRIPTS_DIR.glob("*.py")):
        if py_file.name in ALLOWED_EXCEPTIONS:
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name in FORBIDDEN_WRAPPERS:
                violations.append(f"{py_file.name}:{node.lineno}: def {node.name}()")
    assert not violations, (
        "Private git/gh wrappers found outside scripts/_common.py "
        "(delegate to scripts/_common.py or document exception in _common.py):\n"
        + "\n".join(violations)
    )
