# Refactor practice guide — pinned tool, AST equivalence, and when tests must do more (H8866)

_Created: 27-12-2026 · Last updated: 29-12-2026 (Windows rerun: the judge finds the pin in a Windows venv; §5 and §7 carry the second-box record)_

_Dr. Mārcis Gasūns_

A bulk lint refactor is safe only when three things are pinned and checked
separately: the **tool version**, the **syntax invariance** (the AST before
equals the AST after) and the **behaviour** (the tests). This is a bounded
practice set built from four real pull requests in this repository. It is not a
lint sweep and nothing here moves the baseline: it was 30 when this was written
(the deployed-copy floor,
[`RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md))
and 28 after the H9385 re-pin of 28-12-2026. The judge reads `.ruff-baseline`;
no number quoted in this guide is an input to it.

## 1. Pinned sources — read the later PRs first

| PR | Merge SHA | Change | Files | AST kept | AST differs | What actually proved it |
|---|---|---|---|---|---|---|
| [#358](https://github.com/sanskrit-lexicon/csl-observatory/pull/358) | `ec0b39cd1496` | `ruff --fix`, safe fixes only (`I001`, `F541`, `E401`, `F401`, `C420`) | 69 | 7 | **62** | the pytest suite; ruff's "safe" label |
| [#359](https://github.com/sanskrit-lexicon/csl-observatory/pull/359) | `a4d22548a69d` | E702/E701 one-liners split by a tokenize-based transformer | 43 | **43** | **0** | `ast.dump` per file |
| [#360](https://github.com/sanskrit-lexicon/csl-observatory/pull/360) | `ebf9edcb5259` | `B905` `strict=False`; `B007` and `E741` renames | 31 | 0 | **31** | the pytest suite; scope-local reasoning |
| [#362](https://github.com/sanskrit-lexicon/csl-observatory/pull/362) | `db410b507235` | 12 subprocess call sites moved onto `_common` | 5 | 0 | **5** | CLI smoke; the pytest suite |

Re-derived 2026-12-27 from the merge SHAs; CPython 3.12.14 and 3.13.15 give the
same verdicts. Two lessons sit in the table:

- **A "safe fix" is ruff's judgement, not an AST proof.** #358 changed the AST
  of 62 of its 69 files — an import sort reorders statements, an unused-import
  removal deletes them. It was still right, but only the test suite could say
  so.
- **A verdict is pinned to a SHA, never to `main`.** #362 is sound at
  `db410b5`, yet two of its five files are deployed copies
  (`changelog_duplicate_bullets.py`, `changelog_released_headings.py`) and were
  reverted by the deployed-copy drift gate right after. Comparing "#362 before"
  with today's tree would report a difference that is no defect.

## 2. Existing tooling — inventory before building

| Asset | What it gives | What it does not |
|---|---|---|
| [`scripts/ruff_baseline_gate.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/ruff_baseline_gate.py) | PASS/FAIL of the live count against `.ruff-baseline`; fail-closed on a dead ruff | it does not check *which* ruff version ran |
| `.ruff-baseline` + [`requirements-dev.txt`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/requirements-dev.txt) | the count (read the file — 30 on 27-12-2026, 28 on 29-12-2026) and the pin (`ruff==0.17.1`) that makes the count meaningful | — |
| [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) | the dated history of every re-pin, with its reason | — |
| [`tests/test_subprocess_contract.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tests/test_subprocess_contract.py) | AST-walking ratchets that may only move down | no AST-equivalence judge |
| the #359 transformer | nothing reusable: it was never committed and survives only as the PR description | — |
| Uprava [`REUSE_INDEX.md`](https://github.com/gasyoun/Uprava/blob/main/REUSE_INDEX.md) | checked 2026-12-27: no AST-equivalence asset is registered | — |

The gap closed here is small on purpose: a corpus and an AST-equivalence
judge, both under `tests/`. A committed transformer would be a production
change and stays out of scope.

## 3. The practice corpus

[`tests/fixtures/refactor_practice/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/tests/fixtures/refactor_practice)
holds four `<case>.before.txt` / `<case>.after.txt` pairs and one mutant.
Every fixture appends to a `TRACE` list, so behaviour is observable.

| Case | The trap | Findings before (pinned ruff) | After |
|---|---|---|---|
| `01_strings` | `;` and `:` inside a literal, a docstring, an f-string and a triple-quoted string whose own line reads `if x: a; b` | `E702` ×2 | 0 |
| `02_comments` | a trailing comment after `;` belongs to the **last** statement of the suite; `;` inside comments is prose | `E702` ×2 | 0 |
| `03_nested_blocks` | one-line `if`/`else` bodies with `;` suites inside a `for` loop: each split statement must land under its own header | `E701` ×2, `E702` ×3 | 0 |
| `04_semicolon_suite` | three statements on a line, a dangling `;` (that is `E703`, not `E702`), a `;` after a multi-line bracketed operand | `E701` ×1, `E702` ×6, `E703` ×1 | 0 |
| `05_indentation_mutant` | `03.after` with one suite line dedented out of its `else:` — runs for every value instead of odd ones only | **0 (lint-clean)** | rejected |

The fixtures carry a `.txt` suffix on purpose: `ruff check .` does not count
them (the baseline stays the baseline), while a file named on the command line
is linted whatever its suffix.

## 4. The protocol — four checks, in this order

1. **Pin the tool.** `ruff --version` must equal the pin in
   `requirements-dev.txt`. A count from another version is not comparable with
   `.ruff-baseline`.
2. **Prove the syntax invariance.** `ast.dump(ast.parse(before)) ==
   ast.dump(ast.parse(after))` per file, attributes excluded. A transform that
   claims to be syntax-only and fails this is refused, file by file.
3. **Record the lint delta.** Run the pinned ruff on both sides and record
   codes and counts, not "clean".
4. **Run the behaviour tests.** The full suite on the transformed tree, plus an
   observable trace for anything the suite does not reach.

```sh
python -m pytest tests/test_refactor_ast_equivalence.py -v
```

runs all four for the corpus. The judge refuses a wrong ruff version instead of
skipping quietly, and skips only when ruff is absent or the pinned history is
missing (a shallow clone) — a skip is never a pass.

To re-derive §1 by hand, compare each changed file at its merge SHA:

```sh
git diff --name-only a4d2254^ a4d2254 -- '*.py'
git show a4d2254^:scripts/pull_data.py | python -c "import ast,sys; print(ast.dump(ast.parse(sys.stdin.read())))"
git show a4d2254:scripts/pull_data.py  | python -c "import ast,sys; print(ast.dump(ast.parse(sys.stdin.read())))"
```

## 5. Recorded run — 2026-12-27, macOS, CPython 3.13.15, worktree off `origin/main` @ `0b2fe11`

| Command | Result | Exit |
|---|---|---|
| `ruff --version` (pinned binary) | `ruff 0.17.1` | 0 |
| `RUFF_BIN=<pinned> python scripts/ruff_baseline_gate.py` | `live=30 baseline=30` PASS | 0 |
| `python scripts/ruff_baseline_gate.py` (ambient ruff) | `live=31 baseline=30` **FAIL** | 1 |
| `RUFF_BIN=<pinned> python -m pytest tests/test_refactor_ast_equivalence.py -v` | **20 passed** | 0 |
| `python -m pytest tests/test_refactor_ast_equivalence.py` (ambient ruff) | 14 passed, **6 errors** — the version guard refuses | 1 |
| `RUFF_BIN=<pinned> python scripts/ruff_baseline_gate.py` (corpus present) | `live=30 baseline=30` PASS | 0 |
| `python -m pytest tests/` before the change | 494 passed, 3 skipped | 0 |
| `RUFF_BIN=<pinned> python -m pytest tests/` after the change | 514 passed, 3 skipped — the +20 are this module, the skips are unchanged | 0 |

### Rerun on a second box — 2026-12-29, Windows (MSYS), CPython 3.12.10, worktree off `origin/main` @ `8971fd5f`

Same commands on another box and a tree that had moved on (baseline 30 → 28).
`<pinned>` is a venv with `ruff==0.17.1`; the ambient PATH ruff is 0.16.5 again.

| Command | Result | Exit |
|---|---|---|
| `ruff --version` (pinned binary) | `ruff 0.17.1` | 0 |
| `RUFF_BIN=<pinned> python scripts/ruff_baseline_gate.py` | `live=28 baseline=28` PASS — the pin follows the file, not a number in this guide | 0 |
| `env -u RUFF_BIN python scripts/ruff_baseline_gate.py` (ambient ruff) | `live=29 baseline=28` **FAIL** — one `I001` in `scripts/pwg_citation_count_provenance.py` that 0.16.5 flags and the pin does not | 1 |
| `python scripts/ruff_baseline_gate.py` in a shell still holding `RUFF_BIN`, read as "ambient" | `live=28 baseline=28` PASS — **not an ambient run**: `RUFF_BIN` is resolved first. The first draft of this table recorded that as the ambient result; the cross-family rerun, with the variable unset, showed otherwise | 0 |
| `RUFF_BIN=<pinned> python -m pytest tests/test_refactor_ast_equivalence.py -v` | 20 passed on `main`; **21 passed** with the fix below | 0 |
| `env -u RUFF_BIN python -m pytest tests/test_refactor_ast_equivalence.py` (ambient ruff) | 15 passed, **6 errors** — the version guard refuses | 1 |
| project `.venv` holding the pin, no ruff on `PATH`, venv not activated — the judge on `main` | 14 passed, **6 skipped** ("ruff is not installed"): it looked only in `.venv/bin/` | 0 |
| the same, after the judge learned `.venv/Scripts/ruff.exe` | **21 passed**; with that one candidate removed, the new layout test fails | 0 / 1 |

## 6. Why behaviour-changing fixes need stronger tests

Checks 2 and 3 are enough for a syntax-only transform because the AST is the
whole program: same tree, same behaviour, for every input. The moment a fix
changes the AST on purpose, that proof is gone and nothing replaces it for free:

- **#360, renames (`B007`, `E741`) and `strict=False` (`B905`).** The tree
  differs in all 31 files. "Equivalent" is now an argument about scope — a
  renamed loop variable must not be read anywhere else, and `strict=False` is
  the default only where both iterables always had equal length. Such an
  argument needs a test that executes the renamed path, and a grep that the old
  name has no other reader.
- **#362 and the later drains, subprocess onto `_common`.** The call sites gain
  a mandatory timeout and a different error-decoding contract. That is a
  behaviour change by design, so it needs the timeout ratchet in
  `tests/test_subprocess_contract.py`, a CLI smoke of each migrated command, and
  — as the drift gate then proved — a check that the file is not a deployed
  copy.
- **#358, ruff's safe fixes.** "Safe" assumes an unused import has no side
  effect. Only the test suite can confirm that for this repository.

Rule of thumb: AST equality is a complete proof and costs one line. If you
cannot use it, you owe the tests that replace it — and you say so in the PR.

## 7. Traps

- **Ambient ruff.** On the authoring box (27-12) the PATH ruff 0.16.5 counted
  31 where the pin counted 30; on 29-12 that same ambient binary counted 29
  against 28. The gate failed both times — but only because each tree happened
  to carry findings the two versions disagree about (on 29-12 a single `I001`).
  The judge's version guard refuses the wrong version whether or not such a
  finding exists. That is why check 1 is the version proof and the gate is
  only the count.
- **An inherited `RUFF_BIN` is not an ambient run.** Both the gate and the
  judge resolve `RUFF_BIN` before `PATH`. An ambient control run in a shell
  where that variable is still exported quietly re-runs the pin and reports a
  PASS that is not one. The first draft of the 29-12 record in §5 did exactly
  that; the cross-family rerun, with the variable explicitly unset, showed it.
  Run the control as `env -u RUFF_BIN python scripts/ruff_baseline_gate.py`,
  or in a fresh shell.
- **A venv has two layouts.** `pip install -r requirements-dev.txt` puts the pin
  in `.venv/bin/ruff` on POSIX and in `.venv/Scripts/ruff.exe` on Windows. Until
  29-12 the judge knew only the first and, on a Windows box with no ruff on
  `PATH`, skipped its six ruff-dependent checks as "not installed" — exit 0. It
  now looks in both and carries a test for it. `scripts/ruff_baseline_gate.py`
  still knows only `.venv/bin/ruff`: on such a box it fails closed instead
  (exit 1, an unhandled `FileNotFoundError` from `subprocess`), so point
  `RUFF_BIN` at the pin.
- **`.txt` is load-bearing.** Renaming a fixture to `.py` adds its deliberate
  violations to the repo-wide count and reddens the gate.
- **Shallow clone.** The pinned-source check skips on a depth-1 checkout; the
  corpus checks do not depend on history and always run.
- **One mutant is one mutation.** The suite-indentation mutant is caught by the
  trace *and* by the AST judge; a subtler mutation on a lucky input can pass the
  trace and is still caught by the AST judge — which is why check 2 comes before
  check 4.
