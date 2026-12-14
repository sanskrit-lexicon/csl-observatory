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
# own subprocess on purpose, and the counts below are the measured remainder --
# a baseline that may only move DOWN. Migrating a file to _common.run()/git()/
# gh() lowers its number here; never raise one, fix the call instead.
#
# Re-pinned 2026-12-14 (H8990) 7 -> 5: g17_historical_check.py (bytes-mode git,
# now timeout=60) and pwg_ls_counts.py (do_verify_port moved onto _common.run())
# both reach 0 and leave the table. What stays, with its reason:
#   pre_push_stale_base_check.py  prepush-guard deployed copy (deferred generation)
#   eol_census.py                 prepush-guard deployed copy (deferred generation)
#   pyfloor.py                    prepush-guard deployed copy (synced)
#   reconstruct_git_events.py     streaming Popen diff, bounded memory by design
SEAM_FILES = {"_common.py", "git_ops.py", "_gh.py"}
NO_TIMEOUT_BASELINE = {
    "eol_census.py": 1,
    "pre_push_stale_base_check.py": 2,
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


# --- raw subprocess-site floor (H8990, frozen 2026-12-14) -------------------
# The timeout ratchet only sees timeout-less calls, so a justified (noqa'd) raw
# call can sit outside the seam unnoticed -- and the ruff count gate cannot see
# it either, because a noqa'd site is not counted. This floor counts EVERY
# direct subprocess call site per file, timeout or not. The rows are the
# justified stays at the H8990 freeze: a row may only move DOWN (migrate the
# site onto _common and drop it here in the same commit), never up, no new file
# may appear, and a row above the live count is a violation too (no slack).
REPO_ROOT = Path(__file__).resolve().parent.parent
SUBPROCESS_CALLS = {"run", "Popen", "check_output", "check_call", "call"}
RAW_SITE_SCAN_DIRS = (
    "scripts", "observatory", "observatory/site/scripts", "tools", "validation",
)
RAW_SITE_FLOOR = {
    # deployed copies -- canonical-owned, never edited in this repo
    # (owners and drift state: docs/RUFF_BASELINE.md, "freeze at the floor")
    "scripts/_common.py": 6,  # prepush-guard, deferred API fork: the seam itself
    "scripts/git_ops.py": 1,  # prepush-guard, deferred
    "scripts/eol_census.py": 2,  # prepush-guard, deferred: streaming batch pipe, NUL-byte grep
    "scripts/pre_push_stale_base_check.py": 3,  # prepush-guard, deferred generation gap
    "scripts/pyfloor.py": 1,  # prepush-guard, synced: stdlib-only portable probe
    "scripts/changelog_duplicate_bullets.py": 2,  # changelog-dupe-guard, synced
    "scripts/changelog_released_headings.py": 3,  # changelog-dupe-guard, synced
    # non-deployed justified stays
    "scripts/_gh.py": 1,  # shared seam: locale-strict decoding is not _common.run()'s contract
    "scripts/envelope_check.py": 1,  # bytes-mode git (documented local exception in _common.py)
    "scripts/obs_t_gold_roundtrip_check.py": 1,  # sandbox test-harness runner (documented in _common.py)
    "scripts/g17_historical_check.py": 1,  # bytes-mode git cat-file -p, timeout= since H8990
    "scripts/reconstruct_git_events.py": 1,  # streaming Popen diff, bounded memory by design
    "scripts/ruff_baseline_gate.py": 1,  # self-contained CI probe; must not import a deployed copy
}


def _raw_sites(py_file: Path) -> int:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    return sum(
        1 for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "subprocess"
        and node.func.attr in SUBPROCESS_CALLS
    )


def test_raw_subprocess_site_floor() -> None:
    violations: list[str] = []
    for scan_dir in RAW_SITE_SCAN_DIRS:
        for py_file in sorted((REPO_ROOT / scan_dir).glob("*.py")):
            rel = f"{scan_dir}/{py_file.name}"
            actual = _raw_sites(py_file)
            allowed = RAW_SITE_FLOOR.get(rel, 0)
            if actual > allowed:
                violations.append(
                    f"{rel}: {actual} direct subprocess call site(s) (floor {allowed})"
                )
            elif actual < allowed:
                violations.append(
                    f"{rel}: {actual} site(s) but the floor row says {allowed} -- "
                    "drop or lower the row (the floor only moves down)"
                )
    for rel in RAW_SITE_FLOOR:
        if not (REPO_ROOT / rel).is_file():
            violations.append(f"{rel}: floor row points at no file -- remove the row")
    assert not violations, (
        "A direct subprocess call site appeared outside the frozen floor (route it "
        "through scripts/_common.py run()/git()/gh()), or a floor row is stale:\n"
        + "\n".join(violations)
    )
