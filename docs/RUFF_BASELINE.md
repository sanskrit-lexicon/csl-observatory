# Ruff baseline (H5800, 2026-10-04)

csl-observatory carried 106 .py files / ~30k LOC with **no linting at all** when
H5800 bootstrapped pytest + ruff into CI. Bootstrapping with the whole legacy
surface clean was out of scope, so ruff starts from a **documented baseline
count that can only move down** — never a silent zero.

## The numbers (baseline as recorded)

| Fact | Value |
|---|---|
| Baseline violation count | **30** (machine mirror: `.ruff-baseline`) — the deployed-copy floor, frozen 2026-12-14 (H8990, see *Freeze 2026-12-14* below); was 66 before the 2026-12-11 tail drain |
| Ruleset | `ruff.toml`: `E4, E7, E9, F, I, B, S, C4` (+ per-file-ignores for `tests/**` and the gate script) |
| Ruff version | **pinned 0.17.1** (`requirements-dev.txt`); the count is version-sensitive, so the pin and the baseline move together |
| Command | `ruff check . --output-format concise` |
| Live census | 2026-10-28, worktree off `origin/main` @ `adfb8a6`, 690 violations |

### Re-record 2026-10-19 (bughunt §1)

The 685 recorded here was measured **before** this repo's own `ruff.toml` landed
(it arrived in the same commit as the baseline, `41eac8f`, PR #250), so the gate
has failed on every run it ever made — measured on that commit the count was
already 716, and 731 on today's `main`. Two lessons, both now enforced:

1. re-measure with the ruleset you ship, and
2. pin the ruff version — at `844046a` ruff 0.16.5 counts 694 where 0.16.10
   counted 685, so an unpinned runner upgrade can redden the gate with no
   commit at all (`ruff>=0.8` → `ruff==0.17.1`).

The 731 is a **re-record, not a regression budget**: the delta is the 46
violations the bootstrap window itself introduced, mostly `I001`/`E401`/`E702`
in the legacy surface. Fixing them is a separate, reviewable sweep — the gate's
job until then is to stop new ones from landing.


Top offenders at bootstrap: `I001` unsorted imports (66), `F541` f-string
without placeholders (48), `F401` unused imports (12), `S110` try-except-pass
(10), `F841` unused locals (6), `E722` bare except (6), `B023` loop-variable
binding (6). The H5800 test suite and gate script themselves ship lint-clean —
the baseline covers the legacy surface only.

### Re-record 2026-10-27 (dedup + bug-class hygiene)

731 → 702. The three bug-class rules the bootstrap census called out are
emptied: `E722` bare except (6 — narrowed to `json.JSONDecodeError`/`OSError`,
with a stderr warning where jq output was silently swallowed), `B023`
loop-variable binding (6 — the two `pq()` closures in `lowm_estimators.py` now
bind via default args, same-iteration behaviour preserved), `F841` unused
locals (8 — dead assignments removed). The other 9 of the delta (S603 ×3,
S607 ×1, S110 ×5) died with the four byte-identical `gh api` retry helpers in
`rh1_put_file`/`rh1_apply_dual`/`rh1_infra_probe`/`rh1_mixed_probe`, which now
share `scripts/_common.py::gh_api()` — the retry core lives in one place; the
15 remaining private `gh`/`git`/`run` wrappers are semantic variants, not
copies (distinct retry/rate-limit/return contracts), and stay local by design.
Measured with the pinned 0.17.1.

### Re-record 2026-10-28 (unified retry contract)

702 → 690: twelve private subprocess wrappers now delegate to the shared
`scripts/_common.py` contract (`gh_api` / new `gh_cli_retry` / new
`gh_api_harvest` with pull_data's rate-limit semantics moved verbatim / `run`
/ `git`), each migration a behaviour-preserving delegate or a
strictly-protective timeout gain; per-wrapper body diffs + import probes +
pytest smoke are the proofs. The delta is pure subprocess-call-site attrition:
S603 −9, S607 −2, F401 −1. Three wrappers stay LOCAL as documented exceptions
(obs_t_gold_roundtrip sandbox harness; pre_push_stale_base_check stdout-only
git pair; envelope_check bytes-mode git) — named in the `_common` docstring.
Measured with the pinned 0.17.1.

### Re-record 2026-12-11 (safe-fix sweep)

690 → 508: one `ruff check . --fix` pass with the pinned 0.17.1, 169 violations
fixed across 69 files. The delta is exactly the auto-fixable classes: `I001`
unsorted imports, `F541` f-string without placeholders, `E401` multiple
imports on one line, `F401` unused imports, `C420`. Only ruff's *safe* fixes
were applied (`--unsafe-fixes` left off: the 248 `E702` / 42 `E701`
semicolon-and-colon splits stay for a reviewed follow-up). pytest suite green before the refresh; gate re-run with 0.17.1 on PATH (`ruff_baseline_gate:
live=508 baseline=690` → PASS, then `--refresh` → 508).

### Re-record 2026-12-11 (E702/E701 split)

508 → 218: the 248 `E702` semicolon statements and 42 `E701` inline blocks the
safe-fix sweep deliberately left behind are split across 43 files. ruff offers
no autofix for these (not even under `--unsafe-fixes`), so the split was done by
a tokenize-based transformer that only acts on depth-0 `;`/`:` and refuses any
file whose `ast.dump` changes; all 43 files passed that check, and the pytest
suite is green after. Remaining top classes are the judgment-carrying security
ones (`S603` 49, `S607` 40, `S311` 25, `E741` 24, `B007` 19, `S101` 18, `B905` 15).

### Re-record 2026-12-11 (B905/B007/E741)

218 → 160: the mechanical judgment-lite rung. `B905` zip-without-strict (15)
got an explicit `strict=False`, which is exactly the pre-existing behaviour;
`B007` unused loop variables (19, 22 sites fixed by ruff's unsafe fix and 12
renamed by hand to `_name`) and `E741` ambiguous `l` (24) were renamed to
contextual names (`line`, `label`, `lang`, `loc`, …). pytest green; the counts
were measured with the pinned 0.17.1.

### Re-record 2026-12-11 (security triage)

160 → 141: the S-class triage ([`reports/ruff_security_triage_2026-12-11.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/ruff_security_triage_2026-12-11.md)).
19 judgment sites resolved: `S324` ×5 (`usedforsecurity=False`), `S310` ×7
(http/https scheme guard before every open, residual `# noqa` stating the guard
is the audit), `S110` ×4 (one now logs, one narrowed, two justified noqa),
`S112` ×1 (skips counted), `S314`/`S608` ×2 justified. The remaining 132
(`S603` 49, `S607` 40, `S311` 25, `S101` 18) are accepted with a written
rationale and deliberately stay counted in the baseline.

### Re-record 2026-12-11 (subprocess migration)

141 → 127: twelve direct `subprocess.run` call sites in five scripts moved onto
the shared `scripts/_common.py` contract (`git()` / `gh()` / `run()`), each
gaining the mandatory timeout. Seven of the twelve were counted by bandit
(`S603` −7, `S607` −7); the other five already carried `# noqa: S603, S607`,
which the migration makes redundant. Files: `changelog_duplicate_bullets.py`,
`changelog_released_headings.py`, `monitor_deltas.py`, `pwg_ls_counts.py`,
`contributor_stats.py`. pytest green; gate re-run with the pinned 0.17.1
(`live=127 baseline=127` → PASS, then `--refresh`).

### Re-record 2026-12-11 (rh1/rh3 migration + timeout ratchet)

127 → 115: six direct `subprocess.run` call sites in the GitHub-content scripts
moved to `_common.run()` with `input_text=`: `rh1_put_file.py`,
`rh1_apply_dual.py`, `rh1_delete_file.py`, `rh3_archive.py`,
`rh1_apply_license.py` (2). Each retry loop now catches
`subprocess.TimeoutExpired` as a transient failure instead of hanging forever.
`S603` −6, `S607` −6. The same commit adds a timeout ratchet to
`tests/test_subprocess_contract.py`: every direct subprocess call in `scripts/`
must pass `timeout=`, measured against a per-file baseline that may only move
down. pytest green; gate re-run with the pinned 0.17.1 (`live=115
baseline=115` → PASS, then `--refresh`).

The two changelog guards migrated in #362 are reverted to their self-contained
form here: they are deployed copies (`changelog-dupe-guard`) and one consumer
(`csl-guides`) ships no `_common.py`, so the canonical copy must stay
generation-compatible with the deployed generation. The drift gate caught the
post-#362 divergence (`changelog_duplicate_bullets.py DIVERGED`,
`changelog_released_headings.py DIVERGED`).

### Re-record 2026-12-11 (drain-2)

115 → 105: five more direct `subprocess` call sites moved onto
`_common.git()`/`run()`: `reconstruct_git_events.py` (1 of 2 — the `git log`
read; the streaming `Popen` diff stays raw by design, bounded memory), and both
calls each in `g17_delta_audit.py` (`cat-file -s`, `config core.autocrlf`) and
`obs_q_correction.py` (`git log`, the paginated latency fetch, whose retry loop
now treats a timeout as a failed attempt). `S603` −5, `S607` −5. The timeout
ratchet baseline drops the two emptied files and `reconstruct_git_events.py`
2 → 1. pytest green; gate re-run with the pinned 0.17.1 (`live=105
baseline=105` → PASS, then `--refresh`).

### Re-record 2026-12-11 (drain-3)

105 → 98: four more direct subprocess call sites moved onto
`_common.git()`/`gh()`/`run()`: `check_workspace.py` (`run_git` now delegates to
`git()`), `validate_mermaid.py` (the `gh api markdown` render check),
`refresh_observatory.py` (`run_text` keeps the combined stdout+stderr shape but
gains a 900 s timeout and a timeout exit code), `refresh_repo_licenses.py`
(`gh_state`, a timeout treated as a transient attempt). `eol_census.py` keeps
its two raw calls on purpose: the `cat-file --batch` pipe is streaming, and the
`git grep` reads NUL-separated bytes with surrogateescape, which text-mode
`_common.run()` would corrupt. `S603` −4, `S607` −3 (the `run_text` call takes
its argv from a variable, so bandit sees no partial path). The ratchet baseline
drops all four files. pytest green; gate re-run with the pinned 0.17.1
(`live=98 baseline=98` → PASS, then `--refresh`).

### Re-record 2026-12-11 (drain-4)

98 → 91: five more direct subprocess call sites moved onto
`_common.git()`/`run()`: `build_article_snapshot.py` (`rev-parse origin/main`),
`nws_halle_intersections.py` (`rev-parse --short HEAD`),
`obs_t_gold_rekey.py` (`git log`), `pwg_kosa_ocr_probe.py` (tesseract with a
600 s timeout), `recapture_mutation_check.py` (the selftest runner, 600 s).
`pyfloor.py` keeps its raw `check_output` on purpose -- it is a portable
stdlib-only floor probe that must not depend on `_common` -- and the one-line
`timeout=60` added to it in drain-4 was reverted: `pyfloor.py` is itself a
deployed copy (prepush-guard ships it from `Uprava/tools/pyfloor.py`), so a
consumer-side edit makes it DIVERGED. It stays at the canonical generation
(no timeout) and its ratchet row stays 1; the timeout belongs upstream in
the Uprava canonical if ever wanted. `S603` −3, `S607` −4. The ratchet
baseline drops the five migrated files. pytest green; gate re-run with the
pinned 0.17.1 (`live=91 baseline=91` →
PASS, then `--refresh`).

### Re-record 2026-12-11 (S311 triage)

91 → 66: all 25 `S311` sites read in context and justified per line with
`# noqa: S311 -- seeded sampling RNG, not crypto`. Every one is
`random.Random(<seed>)` for reproducible sampling/bootstrap in statistical
scripts (attribute_components, lowm_estimators, obs_hypotheses_phase3,
obs_t_*, recapture_sensitivity, validation/, two data/publication scripts) --
none produces a token, key, or nonce, so `secrets` would be wrong, not safer.
pytest green; gate re-run with the pinned 0.17.1 (`live=66 baseline=66` →
PASS, then `--refresh`). The same PR reverts the drain-4 `pyfloor.py` timeout
edit: `pyfloor.py` is a deployed copy (prepush-guard ships it from
`Uprava/tools/pyfloor.py`), so the consumer-side edit made it DIVERGED; it is
restored to the canonical generation and its ratchet row stays 1 (the
upstream Uprava PR for the timeout was closed, not merged).

### Re-record 2026-12-11 (tail drain → the deployed-copy floor)

66 → 30. Two moves. First, the judgment-lite tail: `C416` ×1
(`obs_t_typology.py`), `C408` ×2 (`token_penalty_h6049.py`,
`tools/gen_consumed_by.py`), `C401` ×1 (`recapture_sensitivity.py`), `E731` ×1
(same file, lambda → def) and `E402` ×2 (sys.path/stdio-bootstrap imports in
`pwg_kosa_hocr_ingest.py`, `reconstruct_git_events.py`) fixed or justified.
Second, the remaining local `S603`/`S607` sites were read and justified per
line as argv-list CLI calls (no shell) with intentional PATH lookup
(`observatory/build_people.py`, `enrich_citations.py`, `fetch.py`,
`scripts/_gh.py`, `scripts/external_reach.py`, `scripts/g17_historical_check.py`,
`scripts/reconstruct_git_events.py`) or as the documented bytes-mode/sandbox
exceptions (`envelope_check.py`, `obs_t_gold_roundtrip_check.py`); 16 `S101`
script invariants justified per line as "abort loudly on violation".

The remaining **30 are all in deployed copies** and cannot be edited
consumer-side without tripping the deployed-copy drift gate: `.githooks/
token_size_gate.py` (6 `S603`/`S607` + 2 `S101`), `scripts/_common.py`,
`scripts/eol_census.py`, `scripts/git_ops.py`, `scripts/pyfloor.py`,
`scripts/pre_push_stale_base_check.py` (prepush-guard) and
`scripts/changelog_duplicate_bullets.py` (changelog-dupe-guard). Fixing those
belongs in their Uprava canonicals + a deploy, not in this repo. This is the
floor: `S603` 15, `S607` 11, `S101` 2, `C401` 2.

pytest green; gate re-run with the pinned 0.17.1 (`live=30 baseline=30` →
PASS, then `--refresh`).

### Freeze 2026-12-14 (H8990 — floor verified; 30 stays 30)

No ruff re-pin: measured with the pinned 0.17.1 the live count is 30 and all
30 findings sit in deployed copies, so nothing consumer-side can lower it. Every
row below was checked against its canonical on 2026-12-14 (LF-normalised byte
compare against the Uprava / github-spine checkouts on the authoring box, plus
the ship lists in `Uprava/tools/cologne_batch_deploy.py`):

| File (findings) | Canonical / unit | Drift state | Why it stays |
|---|---|---|---|
| `.githooks/token_size_gate.py` (S603 ×3, S607 ×3, S101 ×2) | Uprava `tools/token_size_gate/token_size_gate.py` | synced (identical) | any edit here diverges the hook from its canonical |
| `scripts/pyfloor.py` (S603 ×1) | Uprava `tools/pyfloor.py` / prepush-guard | synced (identical) | stdlib-only portable probe; consumer edits made it DIVERGE on 2026-12-11 (drain-4) |
| `scripts/changelog_duplicate_bullets.py` (C401 ×2) | github-spine `changelog_guard/` / changelog-dupe-guard | synced (identical) | the drift gate caught exactly this consumer-side edit after #362 |
| `scripts/pre_push_stale_base_check.py` (S603 ×3, S607 ×1) | Uprava `scripts/pre_push_stale_base_check.py` / prepush-guard | deferred | generation gap (canonical 4088 lines vs consumer ~2064), MG ruling 10-11-2026 |
| `scripts/eol_census.py` (S603 ×2, S607 ×2) | Uprava `tools/eol_census.py` / prepush-guard | deferred | canonical imports `_msk`, which the unit does not ship to consumers |
| `scripts/git_ops.py` (S603 ×1) | Uprava `tools/git_ops.py` / prepush-guard | deferred | canonical delegates to `_cli`, not shipped to consumers |
| `scripts/_common.py` (S603 ×5, S607 ×5) | Uprava `tools/_common.py` / prepush-guard | deferred | true API fork (consumer 11 defs incl. run/gh); the seam itself |

The floor is the floor by rule, not by fatigue (O-F2): a synced copy cannot be
edited without tripping the drift gate, and a deferred copy is reserved to the
`csl-pyutil` extraction. `.ruff-baseline` moves down only when a canonical fix
plus a deploy lowers a copy — re-pin in that same PR, never consumer-side.
Zero is not the target.

**What was still outside the 30** and drained in the same pass — sites the
count never saw because they were noqa'd or unflagged:

- `scripts/external_reach.py::_gh_json` → `_common.run()` (identical captured
  utf-8/replace call, cwd and 60 s timeout preserved; two noqa lines dropped).
- `scripts/pwg_ls_counts.py::do_verify_port` → `_common.run()` with a 600 s
  timeout (was: no timeout; a hung upstream script blocked `--verify-port`
  forever; a timeout now exits 2). One more difference, disclosed rather than
  waved through: captured-output decoding moves with the shared contract from
  strict to `errors="replace"` (an undecodable byte used to raise
  `UnicodeDecodeError`; only stderr's head is printed, on failure).
- `scripts/g17_historical_check.py` keeps its bytes-mode `git cat-file -p` but
  gains `timeout=60`.

Re-pins, both down and both by migration: the timeout ratchet in
`tests/test_subprocess_contract.py` 7 → 5 (`g17_historical_check.py` and
`pwg_ls_counts.py` reach 0 and leave), and a new **raw subprocess-site floor**
in the same file, 26 → 24, frozen exact (a row may only drop; a stale high row
is a violation too). Ruff gate: `live=30 baseline=30` PASS, unchanged.

Non-deployed sites that stay, each with its reason (also recorded beside the
floor rows in the contract test): `scripts/_gh.py::run_gh` (shared seam; its
locale-strict decoding is not `_common.run()`'s utf-8/replace contract — folding
it in is a behaviour change on non-UTF-8 boxes, so it is a report item, not a
migration); `scripts/envelope_check.py::git` (bytes-mode) and
`scripts/obs_t_gold_roundtrip_check.py::run` (sandbox harness), both documented
in the `_common.py` docstring; `scripts/reconstruct_git_events.py::parse_show`
(streaming `Popen` diff, bounded memory by design); `scripts/ruff_baseline_gate.py`
(self-contained CI probe that must not import a deployed copy).

## The gate

`scripts/ruff_baseline_gate.py` (wired into `.github/workflows/smoke-tests.yml`):

- **PASS** when live count `<=` `.ruff-baseline`.
- **FAIL** when live count `>` baseline, with refresh instructions.
- **FAIL (fail-closed)** when ruff produces no parsable output (dead/missing
  ruff must never read as a clean repo — negative-controlled locally).

## Refreshing the baseline

Only after review, and only downward in spirit:

```sh
python scripts/ruff_baseline_gate.py --refresh
```

…then update this doc's table and say WHY the count moved (fixes, new files,
ruleset change) in the commit message. A count that grows because new code was
added is a normal event — bump the baseline and keep the delta visible here.
