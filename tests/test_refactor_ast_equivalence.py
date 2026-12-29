"""Practice corpus for syntax-only bulk refactors (H8866).

A syntax-only transformation — the E702/E701 split of csl-observatory PR #359 —
must leave the AST untouched. This module is the mechanical judge for the corpus
in ``tests/fixtures/refactor_practice/``:

* positive control — each accepted ``<case>.before.txt`` / ``<case>.after.txt``
  pair has an identical ``ast.dump``, an identical execution trace (recorded
  here by hand, never read off the fixtures), the recorded ``E70x`` findings
  before and none after;
* negative control — ``05_indentation_mutant.txt`` is lint-clean and still
  rejected, by the AST judge and by the trace judge;
* pin — the ruff that ran is the version pinned in ``requirements-dev.txt``,
  that version reproduces ``.ruff-baseline`` on this tree, and the pinned PR
  sources re-derive to the recorded AST verdicts.

Fixtures carry a ``.txt`` suffix on purpose: ``ruff check .`` does not count
them, while a file named on the command line is linted whatever its suffix.
Guide: docs/REFACTOR_PRACTICE_GUIDE.md.
"""
from __future__ import annotations

import ast
import collections
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = REPO_ROOT / "tests" / "fixtures" / "refactor_practice"
PYTHON = sys.executable
GIT = shutil.which("git")

# Hand-derived from reading each BEFORE fixture. Both sides of a pair are
# compared against this, never before against after alone.
EXPECTED_TRACES = {
    "01_strings": [(1, 2, "a;b: c"), "p; q", "ok=True; done", 12],
    "02_comments": [(1, 2), 3],
    "03_nested_blocks": [(1, "odd"), (2, "even"), (3, "odd"), (4, "even"), ("n", 4)],
    "04_semicolon_suite": [6, "six", True, (1, 2)],
}
# Findings of each BEFORE fixture under the pinned ruff, by rule code.
EXPECTED_BEFORE_CODES = {
    "01_strings": {"E702": 2},
    "02_comments": {"E702": 2},
    "03_nested_blocks": {"E701": 2, "E702": 3},
    "04_semicolon_suite": {"E701": 1, "E702": 6, "E703": 1},
}
CASES = sorted(EXPECTED_TRACES)
MUTANT = "05_indentation_mutant"  # 03_nested_blocks.after, one suite line dedented
MUTANT_TRACE = [(1, "odd"), (2, "even"), (2, "even"), (3, "odd"), (4, "even"), (4, "even"),
                ("n", 6)]

# Pinned sources: PR -> (merge SHA, files, AST-equal, AST-differs), re-derived
# 2026-12-27 from the merge SHAs with CPython 3.12.14 and 3.13.15 (same verdicts).
PINNED_PRS = {
    "#358": ("ec0b39cd1496ecbee9221dbdb87e61d00c675ace", 69, 7, 62),
    "#359": ("a4d22548a69df0732646010c1742a102853420fb", 43, 43, 0),
    "#360": ("ebf9edcb52592966553166ce3dd9ed1780e26326", 31, 0, 31),
    "#362": ("db410b50723515a0532080d244956c74d0bd65ba", 5, 0, 5),
}


def _source(name: str) -> str:
    return (FIXTURE_DIR / f"{name}.txt").read_text(encoding="utf-8")


def _fingerprint(source: str) -> str:
    return ast.dump(ast.parse(source), include_attributes=False)


def _trace(name: str) -> list:
    """Run one fixture in its own interpreter and return its TRACE."""
    probe = "import runpy, sys; print(repr(runpy.run_path(sys.argv[1])['TRACE']))"
    proc = subprocess.run(
        [PYTHON, "-c", probe, str(FIXTURE_DIR / f"{name}.txt")],
        capture_output=True, text=True, timeout=60, check=False,
    )
    assert proc.returncode == 0, f"{name} did not run:\n{proc.stderr[-800:]}"
    return ast.literal_eval(proc.stdout.strip().splitlines()[-1])


def _pinned_ruff_version() -> str:
    for line in (REPO_ROOT / "requirements-dev.txt").read_text(encoding="utf-8").splitlines():
        if match := re.fullmatch(r"ruff==(\S+)", line.strip()):
            return match.group(1)
    raise AssertionError("requirements-dev.txt no longer pins ruff==")


def _find_ruff() -> str | None:
    """The ruff the corpus can be judged with, or None.

    Looked for in order: an explicit ``RUFF_BIN``, ``PATH``, then the project
    venv that ``pip install -r requirements-dev.txt`` fills. That venv has two
    layouts — ``bin/ruff`` on POSIX, ``Scripts/ruff.exe`` on Windows — and a
    judge that knows only the first skips itself on a Windows box where the
    pin is installed (found on the 2026-12-29 Windows rerun).
    """
    candidates = (
        os.environ.get("RUFF_BIN"),
        shutil.which("ruff"),
        str(REPO_ROOT / ".venv" / "bin" / "ruff"),
        str(REPO_ROOT / ".venv" / "Scripts" / "ruff.exe"),
    )
    return next(
        (candidate for candidate in candidates if candidate and Path(candidate).exists()), None
    )


@pytest.fixture(scope="session")
def ruff_bin() -> str:
    """The ruff the corpus is judged with: the pinned one, or none."""
    found = _find_ruff()
    if found is None:
        pytest.skip("ruff is not installed: pip install -r requirements-dev.txt")
    version = subprocess.run(
        [found, "--version"], capture_output=True, text=True, timeout=60, check=False,
    ).stdout.strip()
    pinned = _pinned_ruff_version()
    if version != f"ruff {pinned}":
        pytest.fail(
            f"{version} is not the pinned ruff {pinned}, so its count is not comparable "
            "with .ruff-baseline. Install the pin (pip install -r requirements-dev.txt) "
            "or point RUFF_BIN at a pinned binary."
        )
    return found


def _lint(ruff: str, name: str) -> list[str]:
    proc = subprocess.run(
        [ruff, "check", "--config", str(REPO_ROOT / "ruff.toml"), "--output-format", "json",
         "--exit-zero", str(FIXTURE_DIR / f"{name}.txt")],
        capture_output=True, text=True, timeout=120, check=False,
    )
    assert proc.returncode == 0, f"ruff could not judge {name}:\n{proc.stderr[-800:]}"
    return [item["code"] for item in json.loads(proc.stdout or "[]")]


def _git(*args: str) -> str:
    proc = subprocess.run(
        [GIT, "-C", str(REPO_ROOT), *args],
        capture_output=True, text=True, timeout=120, check=True,
    )
    return proc.stdout


def _has_commit(sha: str) -> bool:
    proc = subprocess.run(
        [GIT, "-C", str(REPO_ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
        capture_output=True, timeout=60, check=False,
    )
    return proc.returncode == 0


# --- the judge must find the pin before it can judge ------------------------


def test_the_venv_fallback_covers_the_posix_and_the_windows_layout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no override and nothing on ``PATH``, the pin is looked up in the
    project venv in both of its layouts. Known only as ``bin/ruff`` until the
    2026-12-29 Windows rerun, where such a box skipped the judge instead."""
    monkeypatch.setattr(sys.modules[__name__], "REPO_ROOT", tmp_path)
    monkeypatch.delenv("RUFF_BIN", raising=False)
    monkeypatch.setenv("PATH", str(tmp_path))
    posix = tmp_path / ".venv" / "bin" / "ruff"
    windows = tmp_path / ".venv" / "Scripts" / "ruff.exe"
    assert _find_ruff() is None
    windows.parent.mkdir(parents=True)
    windows.touch()
    assert _find_ruff() == str(windows)
    windows.unlink()
    posix.parent.mkdir(parents=True)
    posix.touch()
    assert _find_ruff() == str(posix)


# --- positive control: accepted pairs --------------------------------------


@pytest.mark.parametrize("case", CASES)
def test_accepted_pair_keeps_the_ast(case: str) -> None:
    assert _fingerprint(_source(f"{case}.before")) == _fingerprint(_source(f"{case}.after"))


@pytest.mark.parametrize("case", CASES)
def test_accepted_pair_keeps_the_behaviour(case: str) -> None:
    expected = EXPECTED_TRACES[case]
    assert _trace(f"{case}.before") == expected
    assert _trace(f"{case}.after") == expected


@pytest.mark.parametrize("case", CASES)
def test_accepted_pair_is_the_recorded_lint_delta(case: str, ruff_bin: str) -> None:
    assert collections.Counter(_lint(ruff_bin, f"{case}.before")) == EXPECTED_BEFORE_CODES[case]
    assert _lint(ruff_bin, f"{case}.after") == []


# --- negative control: a deliberate suite-indentation mutation -------------


def test_mutant_is_lint_clean_so_lint_alone_cannot_reject_it(ruff_bin: str) -> None:
    assert _lint(ruff_bin, MUTANT) == []


def test_mutant_is_rejected_by_the_ast_judge() -> None:
    assert _fingerprint(_source(MUTANT)) != _fingerprint(_source("03_nested_blocks.after"))


def test_mutant_is_rejected_by_the_trace_judge() -> None:
    assert _trace(MUTANT) == MUTANT_TRACE
    assert MUTANT_TRACE != EXPECTED_TRACES["03_nested_blocks"]


# --- the pin: recorded tool version, recorded baseline, recorded sources ----


def test_pinned_ruff_reproduces_the_recorded_baseline(ruff_bin: str) -> None:
    proc = subprocess.run(
        [PYTHON, str(REPO_ROOT / "scripts" / "ruff_baseline_gate.py")],
        cwd=REPO_ROOT, env=os.environ | {"RUFF_BIN": ruff_bin},
        capture_output=True, text=True, timeout=600, check=False,
    )
    match = re.search(r"live=(\d+) baseline=(\d+)", proc.stdout)
    assert proc.returncode == 0 and match, proc.stdout + proc.stderr[-800:]
    # Exact on purpose: the pin moves only in the commit that lowers the count.
    assert match.group(1) == match.group(2)


@pytest.mark.parametrize("pr", sorted(PINNED_PRS))
def test_pinned_pr_sources_rederive_the_recorded_ast_verdict(pr: str) -> None:
    sha, n_files, n_equal, n_differs = PINNED_PRS[pr]
    if GIT is None or not _has_commit(sha):
        pytest.skip("history is not available (shallow clone); run on a full clone")
    changed = _git("diff", "--name-only", f"{sha}^", sha, "--", "*.py").split("\n")
    files = [name for name in changed if name]
    equal = sum(
        _fingerprint(_git("show", f"{sha}^:{name}")) == _fingerprint(_git("show", f"{sha}:{name}"))
        for name in files
    )
    assert (len(files), equal, len(files) - equal) == (n_files, n_equal, n_differs)
