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


# --- timeout ratchet -------------------------------------------------------
# Every direct subprocess call in scripts/ must pass timeout=. The seam modules
# own subprocess on purpose, and the counts below are the measured remainder at
# ratchet time (2026-12-11, after the subprocess migrations) --
# a baseline that may only move DOWN. Migrating a file to _common.run()/git()/
# gh() lowers its number here; never raise one, fix the call instead.
SEAM_FILES = {"_common.py", "git_ops.py", "_gh.py"}
NO_TIMEOUT_BASELINE = {
    "eol_census.py": 1,
    "g17_historical_check.py": 1,
    "pre_push_stale_base_check.py": 2,
    "pwg_ls_counts.py": 1,
    "pyfloor.py": 1,
    "reconstruct_git_events.py": 1,
}


def _is_subprocess_call(node: ast.AST) -> bool:
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "subprocess")


def _no_timeout_calls(py_file: Path) -> int:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    return sum(
        1 for node in ast.walk(tree)
        if _is_subprocess_call(node)
        and not any(kw.arg == "timeout" for kw in node.keywords)
    )


def test_subprocess_calls_carry_a_timeout_ratchet() -> None:
    violations: list[str] = []
    for py_file in sorted(SCRIPTS_DIR.glob("*.py")):
        if py_file.name in SEAM_FILES:
            continue
        actual = _no_timeout_calls(py_file)
        allowed = NO_TIMEOUT_BASELINE.get(py_file.name, 0)
        if actual > allowed:
            violations.append(f"{py_file.name}: {actual} call(s) without timeout= (baseline {allowed})")
    assert not violations, (
        "A direct subprocess call was added without timeout= (or a file regrew one). "
        "Route it through scripts/_common.py run()/git()/gh(), or pass timeout=:\n"
        + "\n".join(violations)
    )


# --- observatory/ gh adapters ----------------------------------------------
# observatory/fetch.py, build_people.py and enrich_citations.py keep a local
# gh() name because their callers expect tuple shapes (stdout, ok[, stderr]),
# but the subprocess itself must go through the scripts/_common.py seam.
OBSERVATORY_DIR = Path(__file__).resolve().parent.parent / "observatory"
OBSERVATORY_ADAPTERS = {"fetch.py", "build_people.py", "enrich_citations.py"}


def test_observatory_gh_wrappers_delegate_to_common() -> None:
    violations: list[str] = []
    for py_file in sorted(OBSERVATORY_DIR.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name in FORBIDDEN_WRAPPERS:
                if py_file.name not in OBSERVATORY_ADAPTERS:
                    violations.append(f"{py_file.name}:{node.lineno}: def {node.name}()")
    for name in OBSERVATORY_ADAPTERS:
        text = (OBSERVATORY_DIR / name).read_text(encoding="utf-8")
        if "from _common import gh" not in text:
            violations.append(f"{name}: gh() does not delegate to scripts/_common.py")
        if "subprocess.run" in text or "subprocess.Popen" in text:
            violations.append(f"{name}: direct subprocess call bypasses scripts/_common.py")
    assert not violations, (
        "Observatory gh wrappers must delegate to scripts/_common.py gh():\n"
        + "\n".join(violations)
    )
