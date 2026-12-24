_Created: 07-05-2026 · Last updated: 14-12-2026_

# Changelog

All notable changes to this repository are documented here, following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
<!-- entries land in changelog_queue/ -- appended via tools/changelog_queue_consume.py, consumed by cut_release.py at release-cut (H3355); direct bullets here are hook-blocked -->

## [1.15.9] - 2026-12-14

- **docs(index): register Part 4.5 graph CSVs in `data_index.py`, update `reports/README.md` + `.ai_state.md`, and add `scripts/README.md` inventory**
  Registers `org_reference_graph_nodes.csv` and `org_reference_graph_edges.csv` in [`scripts/data_index.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/data_index.py) (regenerating [`observatory/site/src/data/data_index.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/data_index.csv) to 77 rows so `--check` passes), adds the `org_reference_graph.md` row to [`reports/README.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/README.md), reconciles [`H7123`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/agent_lane.py)/[`H7124`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obst_bench.py)/Part 4.5 status in [`.ai_state.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ai_state.md), and documents the 105-script inventory, shared contracts, and scientific-value map in [`scripts/README.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/README.md).
- **feat(network): cross-repo issue/PR reference graph — 1,536 nodes, 989 edges, datasheet, and `/network` section (Part 4.5 / Anthology Move 6)**
  [`scripts/org_reference_graph.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/org_reference_graph.py) extracts directed cross-repository `org/repo#N` and GitHub issue/PR URL mentions from [`data/issues.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/issues.json) titles (18 edges) and [`data/commits.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/commits.json) messages (971 edges), explicitly stripping `<ls>` dictionary-citation tags before matching, and emits [`data/org_reference_graph_nodes.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/org_reference_graph_nodes.csv), [`data/org_reference_graph_edges.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/org_reference_graph_edges.csv), their site mirrors, and [`reports/org_reference_graph.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/org_reference_graph.md) (47 connected repositories, 13 bridge repositories). Registered as `csl-obs/org-reference-graph@1.0.0` in [`data/manifest.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/manifest.json) with [`docs/DATASHEET_ORG_REFERENCE_GRAPH.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET_ORG_REFERENCE_GRAPH.md), rendered in a new *Cross-repo reference graph (Part 4.5)* section on [`/network`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/network.md), and covered by `--check` + [`tests/test_org_reference_graph.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tests/test_org_reference_graph.py).
- **feat(compliance): OpenSSF Best Practices badge answer sheet + the five evidence gaps behind it (H8840)**
  **Project [16942](https://www.bestpractices.dev/projects/16942) sat at 13/67 = 19 % since its 20-11-2026 registration: only the thirteen criteria BadgeApp auto-detects were green, and the 54 human rows had never been answered.** The badge is a *self*-certification, so the work splits in two: the agent composes evidence and proposals, the owner reviews and saves. Everything on the agent side now lives in git — [`.bestpractices.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.bestpractices.json) is the answer sheet BadgeApp reads from the default branch and proposes from (`?` rows ignored, so the file copies between repositories safely), and `Uprava/tools/bestpractices_badge.py` reports drift between that sheet and the public record (`audit`), checks the repository for the artefact behind each automatable row (`probe`), refuses an incomplete sheet and prints the per-section `as=edit` proposal URLs (`emit`), and exits 0 only at `badge_level=passing` (`verify`), with a `selftest` whose negative controls prove the reporting logic fires. Sheet content, measured in this pass: **56 Met · 10 N/A · 1 Unmet** (`test_most`, SUGGESTED and honestly unmet — no coverage instrumentation) — every MUST is covered by evidence, not by assertion.
  **Five gaps were real artefacts or settings, not paperwork.** [`docs/CLI_INTERFACE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CLI_INTERFACE.md) documents every entry point, flag and output (`documentation_interface`); the README gains an *Install, feedback, contribute* block with the obtain/feedback/contribute paths and a use-it-securely note (`interact`, `description_good`); [CONTRIBUTING.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/CONTRIBUTING.md#coding-standard-and-checks) states the coding standard, the required checks and the test-comes-with-the-change policy (`contribution_requirements`, `test_policy`, `tests_documented_added`); GitHub **private vulnerability reporting** was `{"enabled": false}` and is now on, with [SECURITY.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/SECURITY.md) naming both channels (`vulnerability_report_private`); and **secret scanning + push protection** were disabled — the `no_leaked_credentials` claim had no evidence — now enabled with zero open alerts. `.github/workflows/smoke-tests.yml` runs pytest under `PYTHONDEVMODE=1`, which is the interpreter's runtime-check mode and the actual dynamic analysis behind `dynamic_analysis`, `dynamic_analysis_unsafe` and `dynamic_analysis_enable_assertions`. **Residual: the owner opens the `emit` URLs (or pushes the sheet and uses *Save (and continue) 🤖*) and clicks Save — the badge flips to passing only then, and `verify --project 16942` is the gate.** Two side findings: the code-scanning tab's 14 "open alerts" are OpenSSF Scorecard check results (`TokenPermissionsID`, `PinnedDependenciesID`, `FuzzingID`, `SASTID`, `VulnerabilitiesID`, `CIIBestPracticesID`), not CodeQL code findings; and GitHub now answers `NOASSERTION` for this repository's licence because the GPL text is preceded by a scope notice — flagged for a licence-presentation decision, not changed here.
- **test(contracts): pin the PWG citation-count provenance check and the shared subprocess contract**
  `tests/test_pwg_citation_count_provenance.py` runs `scripts/pwg_citation_count_provenance.py --check`, so a tracker snapshot that breaks the safe-count/denominator contract fails in CI instead of in review. `tests/test_subprocess_contract.py` fails when a new private `git`/`gh`/`gh_api`/`gh_cli_retry` wrapper appears under `scripts/` outside `scripts/_common.py` or the documented legacy allowlist (H7360). Both rules were already stated in CLAUDE.md; the tests were rescued from the 2026-12-08 main-tree quarantine.
- **chore(lint): drain the next ratchet rows onto `_common`, re-pin baseline 115 → 105**
  Five direct `subprocess` call sites moved onto [`scripts/_common.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/_common.py) `git()`/`run()`: [`reconstruct_git_events.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/reconstruct_git_events.py) (the `git log` read; the streaming `Popen` diff stays raw by design, bounded memory), [`g17_delta_audit.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/g17_delta_audit.py) (`cat-file -s`, `config core.autocrlf`) and [`obs_q_correction.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_q_correction.py) (`git log`, the paginated latency fetch whose retry loop now treats a timeout as a failed attempt). The timeout ratchet in [`tests/test_subprocess_contract.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tests/test_subprocess_contract.py) drops the two emptied files and lowers `reconstruct_git_events.py` 2 → 1. pytest green; gate re-run with the pinned ruff → `live=105 baseline=105` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 115 → 105.
- **chore(lint): drain four more subprocess sites onto `_common`, re-pin baseline 105 → 98**
  Four direct subprocess call sites moved onto [`scripts/_common.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/_common.py): [`check_workspace.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/check_workspace.py) (`run_git` delegates to `git()`), [`validate_mermaid.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/validate_mermaid.py) (the `gh api markdown` render check), [`refresh_observatory.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/refresh_observatory.py) (`run_text` keeps the combined stdout+stderr shape, gains a 900 s timeout and a timeout exit code) and [`refresh_repo_licenses.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/refresh_repo_licenses.py) (`gh_state`, timeout treated as a transient attempt). [`eol_census.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/eol_census.py) keeps its raw calls on purpose: the `cat-file --batch` pipe is streaming and the `git grep` reads NUL-separated bytes with surrogateescape, which text-mode `_common.run()` would corrupt. The timeout ratchet drops all four files. pytest green; gate re-run with the pinned ruff → `live=98 baseline=98` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 105 → 98.
- **chore(lint): drain five more subprocess sites onto `_common`, re-pin baseline 98 → 91**
  Five direct subprocess call sites moved onto [`scripts/_common.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/_common.py): [`build_article_snapshot.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/build_article_snapshot.py) (`rev-parse origin/main`), [`nws_halle_intersections.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/nws_halle_intersections.py) (`rev-parse --short HEAD`), [`obs_t_gold_rekey.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold_rekey.py) (`git log`), [`pwg_kosa_ocr_probe.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pwg_kosa_ocr_probe.py) (tesseract, 600 s timeout) and [`recapture_mutation_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/recapture_mutation_check.py) (selftest runner, 600 s). [`pyfloor.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pyfloor.py) keeps its raw `check_output` on purpose — portable stdlib-only floor probe, no `_common` dependency — but now passes `timeout=60`. The timeout ratchet drops all six files. pytest green; gate re-run with the pinned ruff → `live=91 baseline=91` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 98 → 91.
- **chore(lint): migrate rh1/rh3 subprocess sites onto `_common`, add the timeout ratchet, re-pin baseline 127 → 115**
  Six direct `subprocess.run` calls in the GitHub-content scripts now delegate to [`scripts/_common.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/_common.py) `run()` with `input_text=`: [`rh1_put_file.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/rh1_put_file.py), [`rh1_apply_dual.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/rh1_apply_dual.py), [`rh1_delete_file.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/rh1_delete_file.py), [`rh3_archive.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/rh3_archive.py), [`rh1_apply_license.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/rh1_apply_license.py) (2). Every retry loop now catches `subprocess.TimeoutExpired` as a transient failure instead of blocking forever. [`tests/test_subprocess_contract.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tests/test_subprocess_contract.py) gains a timeout ratchet: each direct subprocess call in `scripts/` must pass `timeout=`, checked against a per-file baseline that may only move down (seam modules `_common.py`/`git_ops.py`/`_gh.py` own subprocess and are exempt). pytest green; gate re-run with the pinned ruff → `live=115 baseline=115` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 127 → 115. The two changelog guards migrated in #362 are reverted to their self-contained form: they are deployed copies (`changelog-dupe-guard`) and `csl-guides` ships no `_common.py`, so canonical must stay generation-compatible with the deployed generation (the drift gate flagged both as DIVERGED after #362).
- **chore(lint): burn down B905/B007/E741 — 58 violations across 22 files, baseline re-pinned 218 → 160**
  The mechanical judgment-lite rung: `B905` zip-without-strict (15) got an explicit `strict=False`, which is exactly the pre-existing behaviour; `B007` unused loop variables (19; ruff's unsafe fix handled 22 sites, 12 were renamed by hand to `_name`) and `E741` ambiguous `l` (24) were renamed to contextual names (`line`, `label`, `lang`, `loc`, …). pytest green; [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 218 → 160 with the pinned 0.17.1. What remains is the judgment-carrying security set (`S603` 49, `S607` 40, `S311` 25, `S101` 18, `S310` 7, `S324` 5, `S110` 4).
- **chore(lint): split every E702/E701 one-liner — 290 statements across 43 files, baseline re-pinned 508 → 218**
  The 248 `E702` semicolon statements and 42 `E701` inline blocks left behind by the same day's safe-fix sweep are now split onto their own lines. ruff offers **no autofix** for these rules (not even under `--unsafe-fixes`), so the split was done by a tokenize-based transformer that acts only on depth-0 `;` and compound-header `:` and **refuses any file whose `ast.dump` changes** (43/43 files passed, 0 refused); pytest green after. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 508 → 218; the remaining top classes are the judgment-carrying security ones (`S603` 49, `S607` 40, `S311` 25, `E741` 24, `B007` 19, `S101` 18, `B905` 15).
- **chore(lint): ruff safe-fix sweep — 169 violations fixed across 69 files, baseline re-pinned 690 → 508**
  One `ruff check . --fix` pass with the pinned 0.17.1 empties every auto-fixable class in the documented baseline: `I001` unsorted imports, `F541` f-string without placeholders, `E401` multiple imports on one line, `F401` unused imports, `C420`. Only ruff's *safe* fixes were applied; `--unsafe-fixes` stays off because the 248 `E702` / 42 `E701` semicolon-and-colon splits need review, not a blind rewrite. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) carry the re-record with the reason; pytest green before the refresh, gate re-run with 0.17.1 on PATH (PASS at `live=508 baseline=690`, then `--refresh` → 508). A trap worth knowing: the gate resolves `ruff` from PATH, and an ambient 0.16.5 counts 509 on the swept tree where the pinned 0.17.1 counts 508, so the refresh was made with the pinned binary.
- **chore(security): S-class triage — 151 bandit sites classified, 19 resolved, baseline re-pinned 160 → 141**
  Every remaining `flake8-bandit` finding was read in context and given a verdict in [`reports/ruff_security_triage_2026-12-11.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/ruff_security_triage_2026-12-11.md). Resolved: `S324` ×5 (`usedforsecurity=False` on cache-key/stable-id hashes), `S310` ×7 (http/https scheme guard before every `urlopen`, residual `# noqa` recording that the guard is the audit), `S110` ×4 (the gh-output parse now logs a warning, the stream reconfigure narrowed to `(AttributeError, OSError)`, two telemetry sites justified), `S112` ×1 (transliteration skips are counted in the output JSON), `S314`/`S608` ×2 justified with reasons. Accepted with rationale and kept visible in the baseline: `S603` 49 (argv lists, no shell), `S607` 40 (PATH-resolved tools), `S311` 25 (non-crypto sampling), `S101` 18 (script invariants). [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 160 → 141.
- **chore(lint): S311 triage — 25 seeded sampling RNGs justified per line, re-pin baseline 91 → 66**
  Every `S311` finding was read in context: all 25 are `random.Random(<seed>)` used for reproducible sampling/bootstrap in statistical scripts (`attribute_components.py`, `lowm_estimators.py`, `obs_hypotheses_phase3.py`, `obs_t_*`, `recapture_sensitivity.py`, `validation/`, two `data/publication/` scripts). None produces a token, key or nonce, so each line carries `# noqa: S311 -- seeded sampling RNG, not crypto` instead of a pointless `secrets` swap. pytest green; gate re-run with the pinned ruff → `live=66 baseline=66` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 91 → 66.
- **chore(lint): migrate 12 subprocess call sites onto `_common`, re-pin baseline 141 → 127**
  Twelve direct `subprocess.run` calls in five scripts now delegate to the shared [`scripts/_common.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/_common.py) contract (`git()` / `gh()` / `run()`): [`changelog_duplicate_bullets.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/changelog_duplicate_bullets.py) (2, `git show` / `rev-parse`), [`changelog_released_headings.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/changelog_released_headings.py) (3, + `merge-base`), [`monitor_deltas.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/monitor_deltas.py) (1, `git show`), [`pwg_ls_counts.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pwg_ls_counts.py) (1, `rev-parse`), [`contributor_stats.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/contributor_stats.py) (5, two paginated `gh api` harvests, `git log --numstat`, shallow probe, `git clone` with a 600 s timeout). Every migrated site gains the mandatory timeout; the two changelog scripts drop their now-redundant `# noqa: S603, S607`. pytest green; gate re-run with the pinned ruff → `live=127 baseline=127` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 141 → 127.
- **chore(lint): tail drain to the deployed-copy floor — baseline 66 → 30**
  Two moves. Judgment-lite tail fixed or justified: `C416` ×1 (`obs_t_typology.py`), `C408` ×2 (`token_penalty_h6049.py`, `tools/gen_consumed_by.py`), `C401` ×1 (`recapture_sensitivity.py`), `E731` ×1 (same file, lambda → def), `E402` ×2 (`pwg_kosa_hocr_ingest.py`, `reconstruct_git_events.py`). The remaining local `S603`/`S607` sites were read and justified per line: argv-list CLI calls with no shell and intentional PATH lookup (`observatory/build_people.py`, `enrich_citations.py`, `fetch.py`, `scripts/_gh.py`, `external_reach.py`, `g17_historical_check.py`, `reconstruct_git_events.py`) plus the documented bytes-mode/sandbox exceptions (`envelope_check.py`, `obs_t_gold_roundtrip_check.py`); 16 `S101` script invariants justified per line. The remaining **30 are all in deployed copies** (`.githooks/token_size_gate.py`, `scripts/_common.py`, `eol_census.py`, `git_ops.py`, `pyfloor.py`, `pre_push_stale_base_check.py`, `changelog_duplicate_bullets.py`) and belong in their Uprava canonicals, not consumer-side. pytest green; gate re-run with the pinned ruff → `live=30 baseline=30` PASS, then `--refresh`. [`.ruff-baseline`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ruff-baseline) and [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md) re-pinned 66 → 30.
- **data(lfs): dedup the OBS-T correction-event exports — one tracked release, five generated projections**
  Six git-LFS correction-event CSVs (~301 MB) are now one: only [`correction_events_release.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_release.csv) (the public, SHA-pinned E32 table) stays tracked. The five pipeline-stage tables (`correction_events.csv`, `correction_events_git.csv`, `correction_events_all.csv`, `correction_events_typed.csv`, `correction_events_final.csv`) are exact projections of it — final drops `split`, typed also drops the Phase-4 crosswalk columns, base/git/all restore the pre-attribution `evidence_level` and filter by `source_layer` — and are regenerated byte-identically by [`scripts/materialize_correction_events.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/materialize_correction_events.py) (`--check` verified locally: 209,992 projection rows). The one non-reconstructible cell class — 136 form-row `lcode` values Phase 3 normalized — is preserved in the 8 KB [`correction_events_base_lcode_overrides.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_base_lcode_overrides.csv) sidecar, validated on every materialize. Projections are gitignored; `.gitattributes` now LFS-tracks only the release; `data_index.py` excludes the generated five from the public catalog (entries removed, overrides cataloged) and `data/manifest`/`org_metrics_dataset.json` regenerated. Tests: `tests/test_correction_events_materialize.py` (projection semantics, split/sidecar/LFS-pointer rejection) + the materializer in the CLI help smoke. Envelope check 8/8 PASS and `obs_t_regression.py` green against the unchanged release bytes.
- **chore(lint): drain the leftover private subprocess wrappers — contract test now covers `observatory/`**
  The last private `git()`/`gh()` definitions outside the seam are gone or pinned: [`g17_historical_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/g17_historical_check.py) drops its local `git()` shorthand (it already delegated to `_common.git`) and leaves the contract allowlist; [`envelope_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/envelope_check.py) (bytes-mode git) and [`obs_t_gold_roundtrip_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold_roundtrip_check.py) (sandbox runner) gain `timeout=` and drop off the ratchet baseline. The three `observatory/` `gh()` adapters ([`fetch.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/fetch.py), [`build_people.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/build_people.py), [`enrich_citations.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/enrich_citations.py)) keep their tuple return shapes but now delegate the subprocess itself to `_common.gh`. [`tests/test_subprocess_contract.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tests/test_subprocess_contract.py) pins all of it (allowlist shrinks, ratchet drops two rows, new observatory delegation test). The roundtrip harness also materializes `correction_events_final.csv` when missing — a fresh-clone breakage the LFS dedup exposed, now fixed. `pre_push_stale_base_check.py` is untouched on purpose: it is a deployed copy (prepush-guard) and belongs to its Uprava canonical. pytest green; ruff gate PASS at the unchanged floor of 30 (all remaining findings live in deployed copies).
## [1.15.6] - 2026-11-30

- **feat(chandas): first metrical pass over DCS — guru/laghu meter detector, 272-stanza validation, corpus meter distribution by text and epoch (H6257)**
  **First metrical work in the estate.** [`scripts/chandas_meter.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/chandas_meter.py) syllabifies the DCS CoNLL-U `# text` lines (IAST, digraph-aware phoneme clusters, `ai`/`au` diphthongs), marks each syllable guru/laghu by the classical rules (long/diphthong and closed syllables guru, `e`/`o` bha-guru, single medial onset laghu), groups lines into DCS `sent_counter` stanzas, and classifies by syllable-count signature against a pinned vṛtta table (24 gāyatrī, 30 uṣṇih-class, 32 anuṣṭubh/śloka, 44 triṣṭubh, 52 jagatī, 68 17×4 mandākrānta/indravajrā). Validated on **272 hand-sourced labelled stanzas** (`--validate`, text-level weak labels: Meghadūta = mandākrānta, Rāmāyaṇa = anuṣṭubh): precision 1.000 on both classes, recall 0.918/0.947, F1 0.957/0.973, zero cross-class confusions — all 18 errors are ±1 scanner residuals falling to `unclassified`. Canary: 20 stanzas labelled by hand in [`data/chandas_canary_manual_2026-11-16.tsv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/chandas_canary_manual_2026-11-16.tsv), detector agrees 19/20 (gate ≥18; the miss is a DCS 1.5-verse grouping anomaly). Corpus run (`--corpus`) over all 270 DCS texts (16 s): **94 poetic-layer texts (≥50 stanzas, ≥50% classified), 199,470 classified stanzas** — 95.6% anuṣṭubh/śloka, 3.8% triṣṭubh, 0.9% everything else — dataset at [`data/chandas_meter_distribution_2026-11-16.tsv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/chandas_meter_distribution_2026-11-16.tsv) with a hand-encoded conventional-dating epoch map ([`data/chandas_text_epochs_2026-11-16.tsv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/chandas_text_epochs_2026-11-16.tsv); triṣṭubh and the 17-syllable kāvya metres concentrate in the classical bucket, the medieval bucket is śloka-dominated purāṇa/nighaṇṭu verse). Full method, validation table and limits in [`reports/chandas_corpus_profile_2026-11-16.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/chandas_corpus_profile_2026-11-16.md). Declared limits (filed as GTD residuals): pattern-level disambiguation (mandākrānta vs indravajrā at 68, triṣṭubh variants) and the āryā mātrā-chandas family are v2; Vedic texts without `sent_counter` are line-level and undercounted. Offline test `tests/test_chandas_meter.py` pins the scanner selftest + prose negative control; ruff clean at baseline; `--selftest` PASS (7 checks), `--validate`/`--canary`/`--corpus` all exit 0.
- **feat(data): citable org-metrics dataset companion for A15 — `csl-obs/org-metrics@1.0.0`, 38 digest-pinned distributions, 37 documented exclusions (H8443)**
  **The A15 org-metrics corpus is now citable as a dataset, not only as a dashboard.** [`data/org_metrics_dataset.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/org_metrics_dataset.json) is a Croissant-style Dataset description: 38 distributions over the offline snapshot `csl-obs/org@1.0.0` (as of 2026-11-16T10:39:19Z), each with `contentUrl`, byte size and a SHA-256 over the committed bytes, plus 37 exclusions that each name a reason (the OBS-T correction corpus is a separate data release with its own concept DOI). [`scripts/org_metrics_dataset.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/org_metrics_dataset.py) derives all of it deterministically from `data_index.csv` and `data/manifest.json` — no live API call, no re-cut — and `--check` refuses when the JSON no longer re-derives from the committed files. [`docs/DATASET_ORG_METRICS.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASET_ORG_METRICS.md) carries the datasheet, citation guidance and limitations. No new DOI is minted: a dataset-specific DOI stays a human decision, and `sameAs` points at the existing Zenodo analysis-inputs concept DOI. Landed 18-11-2026 (Hy4 flash Free, `opencode/hy4-flash-free`). Follow-up 28-11-2026 (GLM 5.4, `zai-coding-plan/glm-5.4`): the datasheet and the script docstring said `--check` runs in CI; no workflow invoked it, so both now say it is not wired and name what wiring requires.
- **feat(obs-t): pre-registered external-validity instrument for A12 — 400-row stratified sample over the pinned E32 cut, frozen seed, honest channel labels (H8444)**
  **The OBS-T error-incidence question now has a frozen instrument, not an answer.** [`scripts/obs_t_external_validity.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_external_validity.py) draws a 400-row sample (7 error-component strata, proportional with a floor of 20, `random.Random(20261118)`) from the SHA-256-pinned E32 release CSV into [`validation/external_validity_sample.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/external_validity_sample.csv); the three `human_*` annotation columns are empty by construction and never model-generated ([`validation/external_validity_manifest.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/external_validity_manifest.json)). [`reports/obs_t_external_validity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_external_validity.md) registers the verdict rule (a 95% Wilson interval per stratum against the released correction share) before any labels exist, labels every comparison channel honestly (model × model is never reported as human × human) and states the unvalidated-instrument caveat. Human adjudication is an open gate: the sample carries 0 annotated rows. The report also records that E32 `event_id` is not a primary key (52,498 rows, 44,550 distinct values, 1,935 repeating, max 912), so the instrument keys on `event_id#row-ordinal`. Landed as #332 on 2026-11-18 without a changelog entry; this file adds it.
## [1.15.5] - 2026-11-18

- **fix(refresh): the legacy live-API snapshot lane runs again — pull_data call shapes, org-project PAT, protected-main commit flow, and a write half that covers every registered live claim (H7879)**
  **Every scheduled `refresh.yml` run since 2026-10-12 died before committing, so `data/summary.json` (the `csl-obs/org-live@1.0.0` snapshot that README/STATUS headline numbers and `reports/dashboard.md` quote) stayed pinned at 2026-09-28 while the offline transform moved on monthly.** Three stacked defects, one per layer: (1) the 28-10-2026 subprocess-contract refactor (H7360, #292) aliased pull_data's private varargs wrapper onto `_common.gh_api_harvest` without updating the call sites — `fetch_repos`' 4 positional args fit the 1–4 parameter signature so `args` became the string `--paginate` and subprocess unpacked its characters (`gh api: accepts 1 arg(s), received 10`), while `fetch_project_fields`' 5 args raised `TypeError` outright (import probes stayed green because a shape mismatch only fires at runtime); all four call sites now pass ONE list argument, pinned by `tests/test_pull_data_call_shapes.py` (green on the fix, red on the pre-fix code — proven by stash-control) plus a source-level "no `gh(*` may return" pin. (2) The default `GITHUB_TOKEN` cannot read org-level projectV2 items ("Resource not accessible by integration"), silently zeroing `total_project_board_items` in every snapshot since 2026-09-24 while the board actually carries 353 items; the pull step now runs on the `TOOLING_AUDIT_TOKEN` PAT (same `read:project` + `repo` contract as tooling-audit.yml) with a fail-loud empty-token guard. (3) main became protected around 12-10-2026, so the bare `git push` got GH006; the commit step now ships through the bot branch + auto-merge PR flow proven green by refresh-observatory.yml since 2026-11-08 (#309), with `pull-requests: write` added to the workflow permissions. **The first post-fix dispatch (run 44324129545) then exposed the fourth defect: the write half of the headline machinery stopped at README/STATUS, so the H7122 `--check` gate refused the commit with 16 findings** — 13 genuine live-claim staleness on `docs/ANTHOLOGY_ALIGNMENT_2026Q4.md:90` and `reports/snapshot_divergence.md:23` (surfaces past cycles synced by hand: #310, 51b13b7 — a sync PR whose own commits move the live counts again, so it can never catch up) plus 3 token-collision false-positives the refresh itself created. Fixed structurally: `update_headline_numbers.py` gains `requote_live_claims()` — the write twin of `headline_claims.check()` — which re-quotes every registered LIVE claim's groups in place (finditer, span-spliced), moves the as-of date inside a live claim's span with the snapshot, recomputes the divergence report's delta line (derived by definition, value-gated so a current tree is byte-untouched), and leaves pinned-only claims alone; `alignment.quoted.live_split` is extended to cover ANTHOLOGY's parenthetical "(snapshot <date>: N repos, …)" restatement so the whole sentence stays fresh; and the three collisions are registered with their true provenance as pinned claims (`readme.agent_roadmap_repos` 68 — hand-written prose count, not a snapshot metric; `corrector_recapture.mw_form_estimate` ~12,106 — a Chapman recapture estimate from the offline corpus that happened to equal the new total_commits; `article.a15.single_departure_repos` 65 — a frozen hist-2026-06 sentence the new live contributors count collided with), with metric names deliberately outside COUNT_METRICS so the pins never become sweep tokens. Pinned by `tests/test_update_requote.py`: clean-tree no-op idempotence (the first delta implementation reflowed a current sentence and is the negative control), stale live-claim/parenthetical/row+date restoration, delta recompute, and the three collision pins holding the gate. Ruff baseline gate PASS at 688 ≤ 690 (the two E401/I001 hits on `pull_data.py` line 22 are pre-existing); full pytest suite green; the registry re-verifies at 63 claims across 18 surfaces. **The second dispatch (run 44332506715, after #334) went fully green end-to-end — the requote pass auto-synced all live surfaces, `--check` passed 63/18 in-run, and bot PR #335 landed the November snapshot (89 repos, 8,779 issues + 3,008 PRs, 12,507 commits, 64 contributors, `data/summary.json` snapshot_date 2026-11-18).** But #335 exposed the last two wrinkles, both fixed same-day: the commit step's `git add` list predated the requote pass, so the requoted `docs/ANTHOLOGY_ALIGNMENT_2026Q4.md` stayed uncommitted — the in-run check saw the runner's working tree (green) while the PR-side check saw the committed subset (red, 8 stale-live findings) — and because the PR was created and merged by `GITHUB_TOKEN`, whose events never trigger `push` workflows, main's own gates never ran on the merge. The commit step now ships `docs/ANTHOLOGY_ALIGNMENT_2026Q4.md` too and fails loudly on any unshipped tracked change (`git diff --quiet` guard after `git add`), the landed stale ANTHOLOGY row is requoted to the November snapshot in the same PR, and two test controls that hardcoded 09-28-vintage values (`test_unregistered_number_is_refused`, `test_check_cli_exit_codes`) plus this lane's own first-draft anchors are re-derived from the committed snapshots — the literal-anchor rot class, documented by `test_mutated_number_is_refused_and_named` since the 2026-11-08 refresh, now eliminated across the suite. Residual (recorded, not changed): bot PRs need a one-click workflow approval before their checks run (`action_required` — GITHUB_TOKEN PR events), and main's protection does not require the headline/smoke checks to pass before merge; both are org-policy calls, not code.
## [1.15.4] - 2026-11-18

- **CLLG page parity gate — CI enforcement + dated re-snapshot cadence (H8430)**
  **The derived public comparison page can no longer drift from its canonical internal doc unnoticed.** [`.github/workflows/cllg-page-parity.yml`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.github/workflows/cllg-page-parity.yml) runs `scripts/gen_cllg_comparison_page.py --selftest` (four seeded positive/negative controls: redaction fires, mixed evidence keeps only the public half, missing markers fail closed, ragged table fails closed) and `--check` (byte-for-byte parity of `observatory/site/src/cllg-comparison.md` against `docs/CLLG_VS_SANSKRIT_ESTATE_18-11-2026.md`) on every push to main, every PR and by dispatch — stdlib Python only, no network, no data refresh. This closes the enforcement gap H8426 explicitly deferred to this adoption move. [`docs/CLLG_RE-SNAPSHOT_CADENCE_18-11-2026.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CLLG_RE-SNAPSHOT_CADENCE_18-11-2026.md) records the refresh procedure: the frozen snapshot is never edited in place, a refresh is a new dated document with a re-snapshot note, the generator's pinned source/target/date literals move in the same PR, and the CI gate must be green before merge. Verified locally: `--selftest` 4/4 PASS, `--check` OK (8,254 bytes).
## [1.15.3] - 2026-11-18

- **CLLG vs the open-Sanskrit estate — dated strategy scorecard + derived public page (H8426)**
  **The observatory now carries a frozen (18-11-2026) positioning comparison against CLLG (Corpus Liberatum Linguae Graecae) and the proprietary TLG across eight axes: corpus scale, OCR/HTR, encoding/interoperability, openness, tooling, team/funding, publications, and pedagogy/product.** The canonical internal doc `docs/CLLG_VS_SANSKRIT_ESTATE_18-11-2026.md` uses a fixed verdict scale (LEADS / PARITY / TRAILS / NO COMPARABLE DATA) with checkable evidence in every cell; the three structural caveats are stated up front — closest-analogue mappings are interpretive, TLG's proprietary cells are genuinely NO COMPARABLE DATA, and the estate scope deliberately includes internal ops tooling. A new `CONTEXT.md` defines the five terms the comparison introduces (structural peer, open classical corpus, closest-analogue mapping, verdict scale, adoption move, snapshot). The public page `observatory/site/src/cllg-comparison.md` is **derived, not hand-written**: `scripts/gen_cllg_comparison_page.py --emit/--check` parses the marked blocks of the internal doc, drops the `Internal evidence` column and substitutes a generic label, so internal-only source paths are omitted from the derived page (the source document itself is public and still carries them); `--selftest` carries four offline positive/negative controls (redaction fires, mixed evidence keeps only the public half, missing markers fail closed, ragged table fails closed). The page is wired into the Observable config (`/cllg-comparison`) with its own meta description. Four adoption moves derived from the scorecard (OCR char-error benchmark, TEI/DTS export profile, offline-first Sanskrit scanner pattern, reusable positioning page) are minted as one handoff each. Verdicts: estate LEADS on corpus scale, tooling, publications and pedagogy; PARITY on openness; TRAILS on HTR/accuracy, TEI-first encoding and institutional funding; the OCR gap is the clearest actionable deficit.
## [1.15.2] - 2026-11-17

- **project-sync gains the tooling half — the Tooling Roadmap axis gets its own additions-only repair step**
  **The project-sync lane now repairs BOTH audits' project axes: the dict milestone→board half (unchanged) plus a new tooling half that adds every open, non-exempt tooling issue that is missing from the Tooling Roadmap (org board #9, `PVT_kwDOAGGnOc4BXy9n`), additions-only.** The 26-10-2026 Tooling Roadmap audit (run 40293832612) measured 12 repos MISS on board #9 — 24 triageable open issues that live in their repos but not on the board (`csl-pywork` −4, `csl-orig` −4, `csl-corrections` −4, `csl-apidev` −3, `csl-atlas` −2, and −1 each in `csl-observatory`, `csl-inflect`, `csl-app`, `csl-westergaard`, `csl-kale`, `csl-whitroot`, `csl-websanlexicon`) — and unlike the dict side, which got its repair lane in H6381 (PR #267), the tooling axis had no membership repair at all, so the gate could only stay red. The new step mirrors `scripts/tooling_runbook.py`'s own audit contract exactly: triageable = OPEN, PR-free, minus the `daily-corrections` exempt label (kept in lockstep with the script's `EXEMPT_LABELS`); membership is checked against the board's pinned node ID on the issue side (`projectItems(first:20){project{id …}}`), not by project number, so an unrelated gasyoun user board with a colliding number can never satisfy the check. Same dispatch-only shape (`workflow_dispatch`), same `TOOLING_AUDIT_TOKEN` PAT, same never-remove rule — board pruning stays a human action. Dict-side state as of the 30-10-2026 dispatch (run 41096367935): clean — `added=0 already-members=254`, the one MWS gap the 26-10 taxonomy audit saw did not survive to the next sync. After merge: one dispatch, then the Monday `Tooling Roadmap audit` should read `mismatches: 0` for the membership axis.
- **README progress visuals — per-dictionary correction bars for dictionary repos (H7720)**
  **[`tools/render_readme_visuals.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/tools/render_readme_visuals.py) renders a compact per-dictionary progress card as a committed static SVG from the OBS-T snapshot alone — `data/manifest.json` for the org snapshot date, `observatory/site/src/data/obs_t_dict.csv` for per-dictionary events/entries, `obs_t_summary.json` for the event date range — with no network, no fonts (ASCII labels), and no timestamps, so the same committed inputs regenerate a byte-identical SVG (`--dict mw` for one card, `--all` for every key, `--out` to vendor the card into a dictionary repo). The bar scale is the snapshot's most-corrected dictionary, and every number on the card cites the snapshot in its caption (readme-truth-pass). Committed output: `assets/readme/mw-progress.svg` (1,473 bytes), the canonical copy vendored byte-identical into [MWS](https://github.com/sanskrit-lexicon/MWS) `docs/assets/progress-mw.svg` as the enthusiast-README pilot of H7720; refresh rides the monthly correction-batch PR. Registered in the CLI --help smoke list; ruff clean at the 690 baseline.**
- **csl-observatory gains its code-release DOI on every citation surface, and stops claiming it has none**
  **The repository now carries the Zenodo code-release DOI `10.5281/zenodo.24055368` (concept; first archived version `10.5281/zenodo.24055369`, code v1.15.0, 2026-10-29) where readers look for it: a README badge, a Quick-links bullet, the Citation section, and two `CITATION.cff` identifier rows.** Until this change the README's Citation block said plainly "no Zenodo DOI minted yet" — written before the archive existed, and stale the moment it did; the record is live on Zenodo (`resource_type: software`, GPL-3.0, creator + project contributors, `isSupplementTo` the repo), and resolves through `https://doi.org/10.5281/zenodo.24055368`. The data DOIs are untouched and keep their own scope: OBS-T concept `10.5281/zenodo.21346705`, A15 inputs concept `10.5281/zenodo.22853817` / version `10.5281/zenodo.22853818`; the Citation block now names the code DOI for software and the OBS-T concept DOI for data, so the "cite this" answer stops depending on which paragraph a reader lands in.
  **`.zenodo.json` deliberately stays a dataset descriptor.** The file already describes the OBS-T deposit (`upload_type: dataset`); repurposing it for the software record would either mislabel the next data archive or silently stop archiving OBS-T. csl-atlas can point its `.zenodo.json` at software because it has no dataset deposit of its own — observatory has two releases with different scopes, so the software DOI is carried by `CITATION.cff` + README and the dataset descriptor keeps its job. Placement rule recorded in the Uprava standing policy (H7887): a repo with both a code record and a dataset record names both, each on its own surface.
## [1.15.1] - 2026-11-09

- H7947: OBS-T gold sample first-annotator column re-based onto the location axis. The 254/390 `gold_component` rows labelled `encoding` (x149) / `orthography` (x105) are re-based onto the Phase-8 8-value location axis using the committed H1385 pass-A labels in `validation/component_passA.json` (Opus blind, kappa=0.906) - the adoption path `obs_t_gold.py --score` already names. The 136 already-on-axis rows are preserved verbatim (31 of them disagree with pass A and are kept as first-annotator judgment, audited in the mapping); the hybrid provenance is documented in `validation/gold_component_rebase_2026-11-09.md` with the machine companion `validation/gold_component_rebase_mapping_2026-11-09.csv` (390 rows, old/new/rule). The 4 pre-H5312 `gold_component_2` legacy stragglers are cleared (values archived in the note), so `validation/gold_metrics.json` now reports `firstAnnotatorColumn.status = ok`, `iaa.pairs = 0` and `cohen_kappa = null` / `krippendorff_alpha_nominal = null` - kappa stays None with the "no 2nd annotator yet" reason until MG supplies a real decisions file (no second-annotator value invented). The H5312 sandbox canary now asserts 0 filled `gold_component_2` rows on the real sheet and still round-trips the synthetic fixture to a kappa; repair for the H5313 verifier FAIL (precondition + retired-label findings).
## [1.15.0] - 2026-10-29

- feat(nws): reproducible NWS×Cologne intersection evidence script (H5939) — `scripts/nws_halle_intersections.py` ports the H5932 session measurement (`tar` filename-stem keys × `<L>`-line `<k1>` sets over csl-orig @ f4c08c5) into a stdlib-only, deterministic script: prints the pinned table (NWS∩PWG 20,268 · NWS∩PW 26,508 · NWS∩MW 23,144 · outside PWG∪PW∪MW 140,316 (83.5%) · outside +SCH+ACC+PWKVN 138,976 (82.7%), union 243,157), `--selftest` fails on any drift from the pinned numbers or the tar sha256 (054b05da…), `--json` emits machine-readable results so the H5938 fuzzy-normalization pass can diff its delta against this exact-match baseline. Method caveat documented in the docstring: NWS keys are tar member filename stems, NOT the JSON `key1` field (a key1-based comparison gives ~90% overlap and is not the pinned vintage). Evidence run: `reports/nws_halle_intersections_h5932_2026-10-05.txt`; consumed by A61 `NWS_HALLE_ANALYSIS_2026-10-04.md` («Воспроизведение» row replaces «в истории сессии»).
- analysis: H6049 Devanagari token penalty on our corpora — replication of arXiv:2609.12960's scheme-penalty methodology (penalty vs SLP1, bootstrap 95% CIs B=2000 + paired sign-flip permutation B=10000, char-ratio × tokens-per-char factorisation) on MW dictionary articles (Sanskrit layer, n=9,438 stride-sampled from 160,444 eligible entries, read from local csl-orig, not committed) and DCS 2026 prose sentences (n=1,961, five kathā/prose texts, restricted sqlite — only aggregates committed). Five tokenizer arms: GPT o200k (200,019 ids), GPT cl100k (100,277), LLaMA-3 (128,000, unsloth/llama-3.2-3b-instruct), GLM-4 (151,329, zai-org/glm-4-9b-chat-hf), ByT5 (byte-level), plus the derived TransLIST-style transliterate-then-tokenize arm. Headline: Devanagari costs 1.07–1.08× under o200k but 1.97–2.18× under cl100k and GLM-4 — GLM-4, the family this harness rides on, is the worst; o200k inverts the story (IAST 1.11–1.12 is its worst scheme); HK is near-free everywhere (1.02–1.04); every cell p<10⁻⁴. Deliverables: reports/devanagari_token_penalty.md, scripts/token_penalty_h6049.py + token_penalty_report_h6049.py (deterministic, fixed seeds), data/token_penalty_h6049/ (per-unit counts TSV.gz, penalty_matrix.csv, run_meta.json). Independent recheck: full-range 400-entry subsample reproduced o200k 1.096 / GLM-4 2.028 vs committed 1.082 / 1.995.
- feat(obs-t): H6384 — the gold sample's 177 unresolvable git-layer event_ids are re-keyed with per-row verdicts, closing the H5312 "full re-keying needs its own repair unit" follow-up. Root cause measured: the sheet was drawn at Phase 7 under the ORIGINAL git recipe `sha1('git|'+sha12+'|'+dict+'|'+lcode+'|'+old+'|'+new)[:16]` (no source_path, no change_kind — [`scripts/reconstruct_git_events.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/reconstruct_git_events.py) at 9bef109), while the H1494 crosswalk was built from the post-refresh union file whose git rows already carried both extra fields, so not one of the 177 sheet ids could ever appear in it. New [`scripts/obs_t_gold_rekey.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold_rekey.py) (stdlib-only, `--selftest` ground-truthed against the crosswalk's own old→new pairs at 200/200) re-derives each sheet id and verdicts every row into [`validation/event_id_rekey_register.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/event_id_rekey_register.csv): **164 `rehash_exact`** (sheet id reproduced byte-for-byte from a current `correction_events_final.csv` row's own fields — same commit, same content; the ids were resolvable all along, only the crosswalk never covered them), **5 `sha_proven_no_current_row`** (original commit proven in csl-orig by widened date-scoped brute-force over the lcode space, but the pair is absent from the current corpus), **8 `unresolved_no_candidate`** (no current row and no commit in the current csl-orig v02 history reproduces the id — upstream history rewritten/refetched since the sheet draw). [`scripts/obs_t_gold.py --score`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold.py) consumes the register after the crosswalk (verdict-graded: only proof-bearing verdicts join; `?` bucket and per-verdict counts reported in `gold_metrics.json.eventIdJoin.rekeyRegister`), so the auto-join goes 213/390 → **377/390** and accuracy/evidence stop being partial with the 13 non-joins counted, never silently promoted. Re-measured over the full join: accuracy 0.221 (derived 0.450, n=191 / inferred 0.000, n=186 / unjoined 13) — the newly-joined git rows are all inferred-evidence and disagree with the human gold completely, which is exactly what the derived/inferred split exists to expose. H5312 round-trip canary still green; census report [`reports/obs_t_gold_rekey_2026-10-11.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_gold_rekey_2026-10-11.md)
- fix(bughunt): 19-10-2026 hunt — seventeen defects, three HIGH, three fixed here. (1) The ruff baseline gate had **never passed**: `.ruff-baseline` (685) was recorded before the `ruff.toml` shipped in the same bootstrap commit, so the workflow's own first run already measured 716 and today's `main` measures 731 — now `ruff==0.17.1` is pinned (the count is version-sensitive: at `844046a` 0.16.5 counts 694 where the doc recorded 685 under 0.16.10) and the baseline is re-recorded at 731 with the reasoning in [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md). (2) The shared-main-tree commit guard compared against a hard-coded `C:/Users/user/...` path, so on every other clone — including the shared macOS checkout it exists to protect — it silently allowed the H214/H685-close intermix it names; the path now derives from `$HOME` (overridable), verified BLOCKED in the main tree and permissive in a worktree. (3) `obs_t_gold.py --score` called `round()` on a helper documented to return `None`, so a degenerate second-annotator sheet (one location value across the sample) raised `TypeError` before `gold_metrics.json`/`obs_t_validation.md` were written, losing the whole run. Fourteen reported-only findings (MEDIUM/LOW) are catalogued with file:line + live reproduction in [`BUGHUNT-FINDINGS-csl-observatory-19.10.2026.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/BUGHUNT-FINDINGS-csl-observatory-19.10.2026.md), including: gold accuracy published over the unresolved population while the artifact's caveat claims the resolved subset (0.221 = 86/390 vs 0.228 = 86/377); `krippendorff_alpha_nominal` computing Scott's π rather than Krippendorff's α (0.8935 vs the 0.743 its canonical example should yield — no published 3-dp value changes at 2-rater n≈10³); two fail-open κ-driver paths that publish a statistic at exit 0 after a batch or flip-run file went missing; `workflow_health.py` overwriting the published CSV with a header on an unknown `--repo`; and the OBS-Q headline counting 2,067 all-commits where 1,413 are correction-classified. What did **not** turn out broken is recorded with its evidence: κ = 0.906 [0.872–0.938] re-derived twice, the blind sample rebuilding byte-identically, and `data_index.py`'s post-#127 LFS-pointer guard genuinely fail-closed
- feat(snapshot): H7122 headline-claims gate — the repo published two organisation snapshots as one truth (live-API pipeline `data/summary.json` vs the offline transform `data/manifest.json` + site CSVs) and no surface said which it quoted, so a reviewer following `reports/README.md`'s "no live API calls" promise re-derived different numbers from the front page. Now: (1) [`docs/SNAPSHOT_AUTHORITY.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/SNAPSHOT_AUTHORITY.md) names, per public surface, the snapshot (`csl-obs/org-live@1.0.0`, `csl-obs/org@1.0.0`, or a pinned `csl-obs/org@hist-YYYY-MM-DD` vintage), its as-of date and its dataset ID; README/STATUS/dashboard now carry an explicit snapshot + as-of suffix on every generated headline number. (2) `scripts/headline_claims.py` + [`data/headline_claims.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/headline_claims.json) register 60 claims across 17 surfaces — README, STATUS, `reports/*.md`, `docs/OBSERVATORY_ROADMAP.md`, `article/*.md` — each re-derived from its own snapshot (offline counts come from the committed CSVs; contributor counts from `bus_factor.py`'s bot-override logic, not a second implementation). `python scripts/update_headline_numbers.py --check` verifies instead of writing, naming the claim id, file:line and both values on failure, and also refuses an unregistered headline number on a swept surface, a rotted claim pattern, and a stale exemption (`--check` never writes; the refresh pipeline now runs it after the write). (3) `.github/workflows/headline-claims.yml` runs it on every push/PR plus a self-test suite that seeds each refusal path (`tests/test_headline_claims.py`). (4) [`reports/snapshot_divergence.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/snapshot_divergence.md) states the divergence itself — why the two pipelines disagree, what it cost, and the residuals (reconcile the pipelines, one "no licence" method, one contributor definition, commit the live pipeline's raw API captures) — and the stale 2026-06 vintage figures in `reports/README.md`, `reports/synthesis.md` and the roadmap completion log are refreshed or explicitly relabelled as historical rather than silently replaced. Ruff baseline unchanged at 731.
- fix(integrity): H7108 — eight deterministic findings from the 19-10-2026 bughunt are fixed, each with a regression pin that fails on the pre-fix code (`tests/test_bughunt_19_10_fix_lane.py`). §5 `krippendorff_alpha_nominal` is now Krippendorff's alpha, not Scott's-pi-shaped: the coincidence matrix carries the per-unit `1/(m_u-1)` normalisation and `D_o` is divided by `n`, so Krippendorff's published worked example (12 units, 2–4 coders) reads 0.743 instead of 0.8935, in both the `obs_t_baselines.py` and `obs_t_gold.py` copies; the self-test's "two-rater alpha == pi" identity is replaced by the exact finite-sample relation `alpha = 1 - (n-1)/n (1-pi)` plus an asymptotic-style check. No published 3-dp statistic moved: regenerating `obs_t_baselines_field_metrics.*` from the committed release CSV leaves the α row at 0.041 / 0.464 (all diff lines are timestamps). §6 `workflow_health.py` refuses an unknown `--repo` and an empty row set instead of overwriting the published CSV with a header and exiting 0. §8 the κ driver stops on a non-empty `set(a) ^ set(b)` unless `--allow-partial`, and then records `n_missing` + `missing_row_ids` in `component_kappa_stats.json`. §9 a missing flip-run file raises instead of writing the filename into a numeric 0..1 field. §13 the duplicate-`row_id` guard normalises once and asserts on the int, so a string-id export can no longer walk past it. §14 the blind-batch builder unlinks `batch_*.json` before writing (leaving `gap_*.json`), so a smaller re-draw cannot leave stale batches. §15 the CRLF round-trip test carries a bare `\n` and asserts raw bytes, plus a `mock.patch("io.open")` pin for the `newline=` kwarg, so the contract is testable on POSIX too. §17 was already fixed upstream (PR #279, grandfathering by HEAD blob size); this lane pins it end-to-end — an edit to a pre-existing oversized file passes, a new 20 001-byte file still refuses. The three reporting-contract findings (§4 §7 §10) are untouched owner decisions. Ruff gate PASS at 731; the two changelog scripts carrying the 8 pre-existing S603/S607 violations that had reddened `main` after #283–#286 (739 vs 731) get targeted `noqa`s so the baseline does not have to move.
- feat(obs-t): H7124 — E32 stops being a described corpus and becomes an enterable benchmark: [`obst-bench/v1/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/obst-bench/v1) freezes a **view** over the pinned release (SHA-256 `a27fec9e…faaf`, 52,498 rows) — no E32 byte re-cut — into explicit split files with per-file digests in `SPLITS.json` (detection 14,670 train / 3,144 dev / 3,127 test pairs; location 15,788 train / 9,729 test rows), the test set committed as inputs + **scoring-only** gold digests, and a contamination caveat that says plainly the source is public git history so a score is not a clean generalisation estimate. New [`scripts/obst_bench.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obst_bench.py) (stdlib, `build|baselines|score|check|selftest`) documents the prediction TSV format and emits per-class P/R/F0.5, FPR and Krippendorff's α with stated denominators; both reference baselines re-run on the frozen split and reproduce the H6388 field metrics exactly — pairwise char-LM detection **P 0.521 / R 0.515 / F0.5 0.519 / FPR 0.474 / α 0.041** (TP 1,609 · FP 1,482 · FN 1,518 · TN 1,645) and the trivial majority/prior location baseline at **accuracy 0.402** (= its own majority 0.402, macro-F1 0.096). `selftest` (also accepted as `--selftest`, matching `obs_t_baselines.py`) is green on 28 metric fixtures; `check` rebuilds the split in a scratch dir and matches every digest, so "a rebuild reproduces the published numbers" is a command, not a claim. The test inputs deliberately publish no release `event_id` (a one-step join to the gold) and per-split id prefixes (`DTR`/`DDV`/`DTE`, `LTR`/`LTE`), and the README states the residual honour code: the corpus is public, so the gold stays derivable and a v1 score is comparable only under a no-lookup rule. Discoverability: a datasheet per `docs/DATASHEET_TEMPLATE.md` ([`docs/DATASHEET_OBST_BENCH.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET_OBST_BENCH.md)), a `/data` page row beside the corpus (`obst_bench_v1.json` + `data_index.py` entry), and a one-paragraph note pointing the A73 ISCLS-9 submission at the benchmark rather than at a new experiment. Also caught up two pre-existing `/data` catalog gaps that had `data_index.py --check` RED on main (`pulls.csv` and `pulls.meta.json` had no `CATALOG` entry) plus the stale `manifest.json` byte count; the gate is green at 75 files
- fix(hygiene): the three bug-class lint rules from the bootstrap census are emptied and the private-subprocess-helper stock shrinks by the only true duplicates. `E722` bare except ×6 (`observatory/build_people.py`, `observatory/enrich_citations.py`, `observatory/fetch.py` ×4) narrowed to `json.JSONDecodeError`/`OSError`, with a stderr warning where jq output was silently swallowed as empty results; `B023` loop-variable binding ×6 — the two same-iteration `pq()` closures in `scripts/lowm_estimators.py` now bind `ratios`/`pooled` via default args (behaviour identical, intent explicit); `F841` unused locals ×8 removed (`annual_authors`/`final_ids`/`spdx` look like unfinished intents — noted, not guessed at). The four byte-identical `gh api` retry helpers in `rh1_put_file`/`rh1_apply_dual`/`rh1_infra_probe`/`rh1_mixed_probe` now delegate to the new `scripts/_common.py::gh_api()` (one retry core, 404-terminal, linear backoff); the 15 remaining private `gh`/`git`/`run` wrappers are semantic variants with distinct retry/rate-limit/return contracts and stay local by design. `_common.py` docstrings no longer claim to be Uprava tooling. Ruff baseline re-recorded 731 → 702 with the pinned 0.17.1 (`.ruff-baseline`, `docs/RUFF_BASELINE.md`); gate PASS, agent-lane selftest/check PASS, pytest smoke suite green.
- refactor(hygiene): the gh() dedup finishes — every private `def gh(` is gone. The eight remaining wrapper scripts now call the shared `_common` contract at their call sites: `dict_runbook` (gh_cli_retry), `rh1_delete_file` / `rh1_infra_probe` / `rh1_mixed_probe` / `rh3_archive` (gh_api with their native err_max=80/120), `rh1_inspect_noassertion` (one-shot via run), `tooling_runbook` (shared gh, list call sites splatted), and `rh1_state`'s bool/404-edge reshape moves verbatim into the new `_common.gh_api_state()`. `def gh(` is now defined once, in `scripts/_common.py`; the three documented LOCAL exceptions are untouched. No call site changes behaviour: proofs are the pre/post grep census, ruff gate 690=690 on pinned 0.17.1 (one transient F841 fixed in passing), pytest 159 passed / 3 skipped / 1 pre-existing matplotlib env gap (reproduces on pristine main), and a live canary — `rh1_state.py` run end-to-end before and after, byte-identical output.
- refactor(hygiene): the private subprocess wrappers collapse onto one shared contract. `scripts/_common.py` gains `gh_cli_retry()` (fast no-sleep `gh` CLI retries returning the last CompletedProcess) and `gh_api_harvest()` (bulk-harvest `gh api` with pull_data's rate-limit semantics moved verbatim — capped reset waits, own retry budget, exponential 5xx backoff, stdout-or-None), and twelve private wrappers become delegates: `rh3_archive` (gh_api, err_max=120), `rh1_delete_file` (3-tuple view over gh_api), `rh1_state` (bool view; a plain-text "404" stderr now retries instead of terminating — diagnostic-output edge, outcome unchanged), `rh1_inspect_noassertion` (one-shot via run), `dict_runbook` (gh_cli_retry), `pull_data` (gh_api_harvest alias, private helper deleted), `retry_via_clone` and `propagate_templates` (run delegates; propagate gains a 60s cap on template git ops), `clone_org` (list call sites; clone/fetch --unshallow pinned at 600s instead of hanging forever), `g17_historical_check` and `tooling_runbook` (git/gh delegates), `contributor_stats` (shared gh). Three wrappers stay LOCAL as documented exceptions named in the `_common` docstring: the obs_t_gold_roundtrip sandbox harness, pre_push_stale_base_check's stdout-only git pair, envelope_check's bytes-mode git. No call site changes behaviour: proofs are per-wrapper body diffs, 12/12 import probes, F821/F401 probes, the ruff baseline re-recorded 702 → 690 with the pinned 0.17.1 (S603 −9, S607 −2, F401 −1; `docs/RUFF_BASELINE.md` re-record section), gate PASS, agent-lane OK, pytest smoke green.
- docs(articles): H6390 companion artifacts for A48/A15/A12 — (1) venue-ready A48 capture–recapture methods note ([`article/A48_recapture_methods_note.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/article/A48_recapture_methods_note.md)) authored from the two completed designs (linkage ladder, Chapman tables, calibrated floor, within-era corrector design, negative result; numbers are restatements, nothing newly derived); (2) [`docs/DATASHEET.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET.md) upgraded from skeleton to the full Bender & Friedman-style data statement (all B&F sections present, honest N/A where inapplicable, Zenodo concept DOI wired); (3) LREC-COLING reproducibility checklist for the A12 OBS-T manuscript + the MG-ruled 29-07-2026 Scopus pre-submission check ([`docs/A12_REPRODUCIBILITY_CHECKLIST_LREC_COLING.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/A12_REPRODUCIBILITY_CHECKLIST_LREC_COLING.md)) — verdict: GO on publisher-attested Scopus coverage of the LREC proceedings series (incl. LREC-COLING 2024 and the 2026 edition; ELRA statement live-verified 11-10-2026), one-time direct Scopus source-ID lookup filed as a dated residual

## [1.14.1] - 2026-10-11

- feat(obs-t): H6388 — field-standard metrics for the OBS-T baselines (acl-uplift shape 2): new [`reports/obs_t_baselines_field_metrics.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines_field_metrics.md) + `observatory/site/src/data/obs_t_baselines_field_metrics.json` emitted by [`scripts/obs_t_baselines.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_baselines.py) — per-class detection precision/recall/F0.5 (erroneous 0.521/0.515/0.519), FPR 0.474, Krippendorff's α (nominal; 0.041 detection, 0.464 location classification) alongside the kept Cohen's κ (0.041/0.473), every number with a stated denominator and a 9-check `--selftest` (α verified against closed forms incl. the two-rater Scott's-π identity). Two-gates (H825): the canonical `obs_t_baselines.json`/`.md` are byte-untouched — the JSON is SHA256-pinned by the E32 release canary, which re-runs ALL PASS (25 corpus + 65 pins) — and `scripts/obs_t_gold.py --score` now also emits Krippendorff's α beside the existing Cohen's κ (proven via the H5312 sandbox round-trip; committed gold artifacts deliberately left at their pinned state pending the H5312 sheet re-basing). The regeneration also surfaces a pre-existing staleness: the H1494 event-ID re-keying (27-07-2026) moved the form-layer anchors 0.516→0.515 / 0.059→0.058 on the current release (reproduces with the unchanged script); the anchor table states both the E32 pins and the recomputation, and paper A12 §6 gains the field-metrics paragraph + drift disclosure
## [1.14.0] - 2026-10-06

- docs: H3487 audit census disposition crosswalk — all 71 silent-failure findings dispositioned at the 06-09-2026 tips: 45 fixed / 3 in open PRs (apidev#168 A1+A15, orig#2896 O1, pywork#88 P8) / 20 open-partial (websan twins of allowlisted-drift fixes W3b/W5/W7/W8/W13, dal.php exception surfacing W3a/A2/A3/A4, never-spec'd A16/A21/P6/P7/P12/P13/P16/P17/P19/P20/P21, O7) / 2 parked (D5 CDN, W14=D6 upstream-verify) / 2 unverified-with-check. Corrects H4227's «9 of 11» count (G2–G11 = 10 of 11 shipped; only G1 partial). Carries the Cologne activation ledger: merge → apidev pull → websan pull + regeneration (pull alone is not enough — production serves generated PHP)
- feat(release-envelope): adopt release-envelope-v1 for the OBS-T correction-event corpus — [`data/manifest/envelopes/v1.13.3.envelope.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/manifest/envelopes/v1.13.3.envelope.json) pins `correction_events_release.csv`/`.meta.json` (git-lfs oid digests) and the `correction_events_final.csv` source input by commit self-pin, per Uprava `docs/SPEC_RELEASE_ENVELOPE_V6_PORTFOLIO_2026.md` (kosha `data-v0.5.0` reference implementation). [`scripts/envelope_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/envelope_check.py) re-derives every declared digest from bytes on disk (LFS-pointer-aware) and exits 0 only on all-pass — 8/8 PASS against the current `v1.13.3` tree, and the pre-existing `scripts/obs_t_regression.py` release gate still passes independently. Additive only: no canonical store touched, one release adapted (H4257)
- fix(reach): the `/reach` Zenodo tier reports record-verified state instead of hardcoded BLOCKED boilerplate — `external_reach.py` flips the CSV tier (`blocked`→`measured`), section heading, headline reading and closing bullet on the verified record 21965649 (concept `10.5281/zenodo.21346705`, minted 2026-08-16, logged-out 200 re-check 19-09-2026, downloads 10 / views 70, cache `2026-09/`); `/reach` heading made status-conditional the same way; generator now emits the dated `_Created · Last updated` header and writes the CSV with LF endings per `.gitattributes` (H5164)
- data(A15): mint the GitHub-maintenance-ecosystem analysis-inputs dataset on Zenodo (H5170) — 67 files = the full `data_index.csv` catalog (76-repo snapshot, issue/commit ledgers, 52,498-event `correction_events_release.csv`), legacy deposit API, all uploads MD5-verified, published and live-verified logged-out. Concept DOI [10.5281/zenodo.22853817](https://doi.org/10.5281/zenodo.22853817), version DOI [10.5281/zenodo.22853818](https://doi.org/10.5281/zenodo.22853818) (v1.0.0, 2026-09-20). Wired into `CITATION.cff` (identifiers incl. OBS-T concept), `README.md` (data section), and the A15 manuscript's *Data and code availability* (the JOHD blocking item).
- analysis(recapture): H5072 — bound the recapture conclusions under dependent correction sources. New [`scripts/recapture_sensitivity.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/recapture_sensitivity.py) + [`reports/recapture_sensitivity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity.md), preregistered ahead of its own numbers in [`reports/recapture_sensitivity_prereg.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity_prereg.md) (separate earlier commit, so the ordering is checkable in history). Every violation of the *independence between the two eras* enters the Chapman estimate as ONE dependence factor γ — closure and linkage error explicitly do NOT, and are outside this envelope — and a two-list table cannot identify γ: all three observed counts are spent on (N, p1, p2), the fit is exact at every γ (residual 1.8e-12) and the likelihood discriminates by 0.15 log-units across a fourfold range of N̂, far below the conventional 2-unit threshold (a weak monotone slope, not exact flatness; exact non-identification holds for the unseen cell under the conditional formulations). Consequences, all exact inversions rather than simulations: a **12.8% departure from independence exhausts pw's entire 95% CI**; the **pw/mw ordering by remaining error sites reverses at γ = 0.590**, and control C puts the sequential-removal mechanism at γ = 0.583 when sites average 1.5 errors — the flip is reachable by a mechanism `error_recapture.md` already concedes, not by a hypothetical. 76/76 controls PASS (independent-source recovery: bias −1.4%, coverage 93.5% against a now two-sided gate; heterogeneity: γ = 1 + CV² reproduced to machine precision by two mixing families whose cells are built by integration rather than by substituting the identity, nominal-95% coverage collapsing to 20% at CV = 0.50; sequential removal sized for the first time, γ 0.98 → 0.58, and exactly 0 in the one-error-per-site corner where the design cannot estimate at all; and a new control E showing the two mechanisms' γ values must NOT be multiplied — the product can invert the sign of the net bias). Sampling is exact (Beta-recursion binomial, validated against numpy at five parameter settings), stdlib-only per repo convention. §6 reports a bounded negative result: per-site correction counts are **more dispersed than any zero-truncated Poisson–Gamma of that mean can be** (up to 4.0× over that family's variance ceiling, 7 of 8 era-dictionary cells), so no latent Gamma CV can be fitted — but a bounded two-point Poisson mixture does match those moments, and clustered events reproduce them with γ = 1, so the counts leave homogeneous catchability untested rather than refuted. Zero-recapture non-identification preserved unchanged (26 dictionaries). An independent Codex Astra (`gpt-6-astra`) logic critic reviewed this study TWICE and returned FAIL both times — ten defects against the first version, and against the repairs a further set headed by a demonstration that a joint model corrupted by 20% still passed all 76 controls, because control E validated it against a simulation drawn from the very cells under test. The joint model is now pinned by an independent Poisson-splitting closed form that agrees to 7e−16 and provably rejects that corruption; all defects of both rounds are fixed, each with its own `--selftest` invariant (36), and §9a records all twelve deviations from the preregistration — including the one that changes a published verdict (the fragility rule, restored to its literal form, now flags cae). No published estimate is altered: [`reports/error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md) gains one cross-reference paragraph and nothing else, and the two new CSVs are registered in `data_index.py`
- test(recapture): H5221 — generative acceptance test for the recapture control suite. `--selftest` in [`scripts/recapture_sensitivity.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/recapture_sensitivity.py) gains four checks that test the analytic path against the mechanism's *definition* rather than against itself: an event-by-event simulation (4 settings × 200,000 sites, per-error find-and-fix in era 1, survivors found in era 2) that the joint, closed-form and sequential cells must match within 4 SE (worst 1.39), with a power check that rejects a no-removal survival model at ≥ 39.7 SE; textbook-Chapman quartiles from site-by-site capture that `run_cells` must reproduce (worst 1.83 SE); and exp(log-likelihood) against the simulated frequency of the observed table (worst 0.91 SE). New [`scripts/recapture_mutation_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/recapture_mutation_check.py) re-applies the three review-3 survivors named in [`reports/recapture_sensitivity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity.md) §9 item 6 (era-2 survival exponent in both derivations, Petersen for Chapman, negated log-likelihood) plus two companions: all five now FAIL the selftest; before this change the three named ones passed. No published estimate, CSV row or §9a disclosure changed; §9 item 6 records the new test and says plainly that the other seven survivors are unnamed and not re-tested
- feat(obs-t): H5312 — blind second-annotator sheet + decisions ingest so the gold sample's κ can finally flow through the harness. [`validation/second_annotator_sheet.html`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/second_annotator_sheet.html) (390/390 gold rows, built by new [`scripts/obs_t_second_sheet.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_second_sheet.py) from the pre-registered blind input `validation/gold_sample_blind.json`) presents each correction with BOTH typology axes as annotation targets — axis A location (8 chips, fills `gold_component_2`), axis B edit-type (9 chips, recorded) — with localStorage persistence, filter bar and a decisions.json download; the first annotator's labels are physically absent from the payload (leak-checked: no annotation column, no pre-selected chip, zero retired-axis label values in the rendered HTML). [`scripts/obs_t_gold.py --ingest`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold.py) applies such a decisions file fail-closed (schema/sheet_id/vocabulary/row-id validation, clobber guard on existing `gold_component_2`, `--sheet` redirect for sandbox runs, never touches `gold_component`/`notes`); `--score` now resolves the sheet's pre-migration hex event_ids through the H1494 `event_id_crosswalk_v1.csv` (213/390 recovered — previously the auto-join returned `?` for every row and accuracy read 0.0 by construction) and reports the unresolved count instead of hiding it. Own-data canary [`scripts/obs_t_gold_roundtrip_check.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold_roundtrip_check.py) round-trips [`validation/fixtures/second_annotator_fixture.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/fixtures/second_annotator_fixture.json) (marked fixture:true) sheet → decisions → ingest → κ in a throwaway sandbox with four negative controls (bad label, unknown row_id, clobber-without-force, missing sheet) all refusing for the right reason, and asserts the real instrument is untouched. Two pre-existing defects surfaced, NOT fixed here (tracked follow-ups): the sheet's `gold_component` column still carries the retired one-axis labels (`encoding`×184, `orthography`×87 — H1385's pass-A location labels live only in `validation/component_passA.json`), so `--score` now flags loudly that any κ against it is not interpretable until that column is re-based (a human decision); and 177/390 sheet event_ids resolve by neither crosswalk nor unique tuple-join, so full re-keying needs its own repair unit
- fix(H5424): restore the removed weekly cron on [`.github/workflows/refresh.yml`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.github/workflows/refresh.yml) (Mondays 06:00 UTC, 3h offset from `refresh-observatory.yml`'s 03:00 slot, still sharing the `observatory-data` concurrency group so the two pipelines queue rather than race) — MG ruling: "I don't know why the cron was removed, bring it back, is still show it, no need to freeze". No removal commit was found in git history (the schedule block was dropped outside a tracked commit sometime between the 2026-05-07 bootstrap and the 2026-06-01 snapshot). Ran the pipeline once via `workflow_dispatch` to produce a fresh `data/summary.json`. New [`scripts/update_headline_numbers.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/update_headline_numbers.py), wired as the pipeline's last step, regenerates the README.md summary line and STATUS.md headline table from `data/summary.json` + `data/contributors.json` (human, non-bot count) + `data/manifest.json`/`correction_events_release.csv` (OBS-T corpus) — replacing hand-typed numbers that had drifted from the committed snapshot (76 vs 78 repos, 5,413 vs 5,482 issues+PRs, 16 vs 48 contributors, 50,953 vs 52,498 OBS-T events)
- fix: [`.github/workflows/refresh-observatory.yml`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.github/workflows/refresh-observatory.yml)'s scheduled run had failed every Monday since 2026-09-07 at the "Validate data catalog" step (`python scripts/data_index.py --check` exiting 1 with `missing catalog entries: error_recapture_calibrated.csv, error_recapture_lowm.csv`). Root cause: PR [#207](https://github.com/sanskrit-lexicon/csl-observatory/pull/207) (H3986) committed both CSVs from [`scripts/lowm_estimators.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/lowm_estimators.py) but never added their `CATALOG` entries to [`scripts/data_index.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/data_index.py) — the files were never renamed or dropped, the catalog manifest was simply never told about them. Added the two missing `Entry` rows and regenerated [`observatory/site/src/data/data_index.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/data_index.csv); `--check` now passes. This unblocks the weekly refresh, which regenerates the data the README.md "Headline numbers" table's report-sourced rows (contribution concentration, most active repo, peak years, dominant work type) read from — those rows had been stuck on the stale 76-repo snapshot since the cron started failing.
- docs(roadmap): truth-pass verdict refresh on the implementation roadmap (H5360) — [`docs/OBSERVATORY_ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/OBSERVATORY_ROADMAP.md) carries a dated banner (verdict: **REFRESH**, not archived), and the live residue is rewritten as eight gated checkboxes under «What is left»: one unminted agent item (the A3 `consent` field in `data/contributors_map.json` + `scripts/contributor_identity.py`), five MG human gates each carrying a dated GTD row in Uprava (C1/A3 ORCID+consent fill · D3 Cologne credential · D4 Actions secrets/PAT · F2 validation samples · G5 `/story` text-read), and three dated future triggers (E5 2027-04-15 · F2 2027-04-30 · F3 2027-06-15). E4 is retired as already covered by the C3 page `docs/CONTRIBUTOR_ENTRY_PATH.md`; shipped items cite their merged PRs/closed handoffs (A1/A2 → H1877 #132, H1540; G1–G6 → H089–H092; G3 ext → H1477; G6 ext → H1478 #128). Per-item evidence table in the PR body
- data: Andhrabharati `<ls>` update vs CDSL pwgbib full-auto diff (H5465 inputs) — MG ruled the received `PWG-ls.txt` «is what Andhrabharati made, it's an update to CDSL» (sha256 `f44ae1bbccca1ceb508e9da0c1c389dcb93910fb570d0a4d962819cf756b5fd0`), so the diff measures the update itself: 2680 distinct values vs 2838 pwgbib codes, 2006 exact-matched, **674 added** (449 extend a known code, 10 case-only, **215 true unknowns**) and **832 removed** (86 cited in extended form, 19 case-only, **727 totally uncited**); case preserved throughout (the H2874 `S.`/`s.` caveat), NFC + whitespace collapse only. Artifacts: [`data/pwg_scan_index_tracker/andhrabharati_ls_diff/`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/pwg_scan_index_tracker/andhrabharati_ls_diff/) (REPORT.md with MG's 10 grill rulings, added/deleted/unknown TSVs, first-pass taxonomy draft) + [`scripts/andhrabharati_ls_diff.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/andhrabharati_ls_diff.py) (repo-relative paths, re-run verified byte-identical). No deletion queues are built from this diff (MG: «No hand queue, do full auto comparison»); follow-on H5465 drafts `[Cologne Addition]` entries for the 215 + the pwgissues defect issue, H5466 builds the full-set taxonomy classifier (repair first, then classify).
- data: 215 `[Cologne Addition]` pwgbib entries drafted for the true-unknown ls strings (H5465) — new ids `c.2180`–`c.2394` continue the pwgauth append block (max was `c.2179`), one record per unknown string (exact cited form, case preserved), tooltips by evidence tier: **15 confident** Western series/edition expansions (`Bull. de lʼAcad. Imp. des Sc.` → Bulletin de lʼAcadémie Impériale des Sciences de Saint-Pétersbourg etc.), **5 plausible guesses** (`= … ?`), **40 full-title identity** marks (`X = X. ?` per the `ADBHUTASĀRA` precedent), **155 `= ?`** unknowns; merged file passes upstream `check_pwbib.py` (4 fields, unique ids, zero code collisions). Artifacts: [`pwgbib_additions_215.txt` + audit TSV](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/pwg_scan_index_tracker/andhrabharati_ls_diff/) + [`scripts/pwgbib_additions_215.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pwgbib_additions_215.py) (rerunnable; refuses if the `c.*` append block moved). Upstream offer PR'd to csl-pywork; deep per-string classification stays with H5466 (repair first, then classify).
- feat(identity): consent field + needs-consent flagging in the contributor-identity chain (roadmap A3 residual) — [`scripts/contributors_map.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/contributors_map.json) gains a `consent` field on every non-bot entry (`yes` / `no` / `""` = not yet recorded; only `yes` counts — filling real values remains the human-gated C1/A3 fill, tracked in issue #20), and [`scripts/contributor_identity.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/contributor_identity.py) flags `needs-consent` in the status chain (after name/ORCID, so it catches every path to `complete`) and carries the `consent` column through the regenerated [`reports/contributor_identity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/contributor_identity.md) worksheet and `observatory/site/src/data/contributor_identity.csv`. Path note: the roadmap checkbox named `data/contributors_map.json`, but that file is the login-alias map (name→login, no per-person fields); the identity map the A3 acceptance names and the script consumes is `scripts/contributors_map.json`.
- data(a61): full sense-sequence ρ-matrix over the six-dictionary verification base (H6051) — [`data/publication/a61-sixdict-sense-seq-matrix-2026-10-04/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/data/publication/a61-sixdict-sense-seq-matrix-2026-10-04) extends the H5916 MW↔PWG measurement to all 15 unordered pairs of PWG/PW/MW/SCH/ACC/PWKVN under the identical protocol (≥3 shared `<ls>` works, Spearman ρ on first-occurrence ranks, per-pair permutation and cross-lemma nulls; deterministic, seed 20261004). H5916 anchors reproduced digit-for-digit (PWG×MW 0.90, n=4,943; PW×PWG condensation control 0.30, n=487) on csl-orig @ f4c08c5; new readings: PW×MW 0.80, supplement saturation at 1.00 (PW×PWKVN 381, PW×SCH 182, SCH×PWKVN 204), small-n pairs (≤20) flagged fragile, and ACC a structural null on all five pairs (Aufrecht's Catalogus Catalogorum carries no `<ls>` markup — reported as such, no non-comparable tokenizer invented). Sister-release pointer added to [`docs/a61-history/ARCHITECTURE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/a61-history/ARCHITECTURE.md).
- feat(observatory): research-measurements dashboard page — A61 wave auto-surfaced (H6071) — [`observatory/site/src/research-measurements.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/research-measurements.md) renders the sense-sequence ρ matrix (15 pairs, H6051/H5916 releases) through a new data loader [`a61_measurements.csv.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/a61_measurements.csv.py) that scans `data/publication/a61-*` directories directly: every future a61 release (mānadaṇḍa census, NWS coverage, WSD bench — carried as pending-register rows with **no values**, per STANDING_POLICY_PAPER_WORK_PRIVATE until their submissions clear) surfaces on the page automatically via the existing weekly refresh-observatory cron; no dashboard number is hand-typed. Nav + page-description wired in `observablehq.config.js`.
- docs(article): A69 PWG scan-index paper gains its related-work spine (H6161, acl-uplift shape 4) — new [`§2 · Related work`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/article/A69_pwg_scan_index_campaign.md) situating the campaign on the scholarly-crowdsourcing / digital-lexicography / citation-resolution canon (Oomen & Aroyo 2011; Causer & Wallace 2012; Čibej, Fišer & Kosem 2015; Krek et al. 2018; Kapp & Malten 1997; Smith 2009 — every URL/DOI live-verified 05-10-2026) + `## References` + 4 `refs.bib` entries; sections renumbered §2–§6 → §3–§7, healing three stale §6.1 cross-refs and the §5 quotes ref; dead SIGNOFF_A69 blob link (removed by the paper-priv sweep) repointed to PR #205. No measured number, data file or gate touched.
## [1.13.5] - 2026-09-06

- docs(A48): publish the five calibrated below-floor bands as a separate table — MG ruling «в таблицу» (06-09-2026). [`article/A48_error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/article/A48_error_recapture.md) gains a **Results tables** section: Table 1 restates the Chapman mark–recapture estimates (pw/mw/bur/cae), Table 2 carries `skd`/`stc`/`ae`/`mwe`/`inm` with the calibration's three-dictionary basis, its ×1.09 agreement band and its never-tested-against-a-fourth caveat in the caption rather than a footnote. Two tables deliberately, not one with a flag column: a calibrated band is arithmetic on a Chapman value, not an estimator's output (H4252)
## [1.13.4] - 2026-09-06

- feat(recapture): below-floor estimator comparison + calibrated bands — four candidate families scored against pw/mw/bur under a pre-registered rule; every strength-borrowing estimator fails (×0.35–×3.4, prevalence spans ×4.1), the m ≥ 10 floor is shown to be a precision convention rather than a boundary, and the measured median shift gives 5 dictionaries their first bounded estimate while 26 with m = 0 are ruled unreachable (`scripts/lowm_estimators.py`, `reports/error_recapture_lowm.md`, H3986)
## [1.13.3] - 2026-09-02

- docs: Cologne codebase improvement map 2026-09 — prior-art status sweep, 22 verified gaps, ranked roadmap ([#201](https://github.com/sanskrit-lexicon/csl-observatory/pull/201), H3884)
## [1.13.2] - 2026-09-01
### Fixed
- **The statistics-census register feed understated delivery on three rows, and the public
  dashboard pages rendered that** (H3793 residual, Opus 5 `claude-opus-5[1m]`, 01-09-2026).
  [`observatory/site/src/data/stats_census_register.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/stats_census_register.csv)
  is hand-curated and had not been touched since it was seeded — every one of its 59 rows was
  stamped 12–18-07-2026 — while three had since been overtaken:
  **L1 "Definition typology"** read `not_started` though the classifier had covered
  **44/44 csl-orig dicts · 1,496,157 `<L>` records** with an n=79 stratified gold of 55/79
  since 24-07-2026
  ([report](https://github.com/gasyoun/SanskritLexicography/blob/master/data/DEFINITION_TYPOLOGY_WS2_4_2026.md));
  **L2 "Paradigm-cell coverage"** read `partial` though it closed at **8,054/11,096 roots ·
  171 finite cells**; and **L3 "POS distribution per text"** read `partial` though it closed at
  **270/270 texts · 5,688,416 tokens** — both under H817 WS1.2, both with a live page since
  H1524. All three drifted the same way, so the observatory was publishing *less* progress than
  the project had made. Each row now carries its real value, its own source report as
  `source_url`, and the measurement's own date — the two H817 rows keep `2026-07-13`, because
  only the status reading was wrong, not the measurement.
- **The register now names its denominator of record.** The census is counted three ways —
  the roadmap's Part-0 prose says ~48, its Part-IV KPI table says 48, and this feed holds
  **59** — so no completion percentage was computable against any of them. The
  [`scripts/data_index.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/data_index.py)
  entry now states that this file's 59 rows are the denominator, and that two rows are
  **capped rather than pending**: sense/polysemy (only 11 of 44 dicts carry structural sense
  markers) and corpus root-class (unaccented DCS cannot split class I/VI or IV/passive).
  Neither can ever reach `done`, so neither should be read as outstanding work. Post-correction
  the register stands at **44 done · 7 partial · 8 not_started**. Rationale and the full Q1→Q2
  audit:
  [Q1_DELIVERY_AND_Q2_ANALYTICAL_LAYER_STATISTICS_CENSUS_01-09-2026.md](https://github.com/gasyoun/SanskritLexicography/blob/master/Q1_DELIVERY_AND_Q2_ANALYTICAL_LAYER_STATISTICS_CENSUS_01-09-2026.md).

## [1.13.1] - 2026-08-30
### Added
- **H3487 — adversarial audit of the Cologne tooling codebase** (OxAlpha
  `opencode/z-ai/glm-5.3-flash`, 28-08-2026). New
  [docs/CODEBASE_ADVERSARIAL_AUDIT_2026-08.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CODEBASE_ADVERSARIAL_AUDIT_2026-08.md):
  reconstructed call graphs for csl-pywork, csl-orig build scripts,
  csl-websanlexicon v02 templates, csl-apidev; 71-site silent-failure census
  (swallowed exceptions, unchecked exit codes, destroy-on-fail, blank-200,
  encoding/key1-key2 traps, unbounded scans) with file:line evidence at pinned
  commit hashes; cross-reference vs PERFORMANCE_AUDIT_2026-07 (D1-D3 verified
  fixed via websanlexicon PR #83; D4/D6 still open; apidev #45 fixed since
  23-07) and AGENT_ROADMAP; 11 ranked gap specs for future handoffs.

### Changed
- **OBS-T Zenodo DOI sweep to the genuine concept DOI `10.5281/zenodo.21346705`** (24-08-2026).
  The genuine record was minted 2026-08-16 in the org-wide Zenodo sitting (version
  `10.5281/zenodo.21965649`); the reserved draft `21159888` proved nonexistent (404).
  Authoritative citation surfaces now point at the real DOI: `CITATION.cff`, `README.md`,
  `STATUS.md`, `docs/REVIEWER_REPRODUCIBILITY.md`, `observatory/site/src/data.md`,
  `article/A48_error_recapture.md`, `paper-obs-t-error-typology.md`; `ZENODO_RECORD_ID`
  in `scripts/external_reach.py` -> 21965649; stale 2026-07 cache removed; `--fetch` re-ran
  green with live title/creator verification. The `/reach` Zenodo tier is unblocked.
  Historical entries below intentionally keep `10.5281/zenodo.15834721` - that number is
  part of the mismatch story, not a citation.

- **H2820 — CLAUDE.md truth-pass** (Grok 4.6 `grok-4.6`, 16-08-2026). Replaced
  the Cologne type/severity/milestone dump with what this repo is, how to run
  (`check_workspace.py`, dashboard `npm run build`, PWG citation `--check`),
  and do-not-touch (atlas / standards / VisualDCS / frozen `pwg_ls_counts`).
  AGENTS.md twin regenerated.

## [1.13.0] - 2026-08-16

### Added
- **PWG tracker `Citation count` — provenance recovered, and a denominator contract
  in place of the ban** (H2874, Opus 5 `claude-opus-5`). H1706 committed the column
  as having unresolved provenance and barred it from any denominator. It is the
  per-abbreviation total of
  [`pwgissues/issue74/lsextract_all.txt`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/issue74/lsextract_all.txt)
  dated 2024-09-11 (`ALL = 739,056`) — every `<ls>` element attributed to the longest
  bibliography abbreviation that prefixes it. 66 of the 67 valued rows match digit for
  digit; `NAIGH.` is carried as a near-miss, not corrected. New:
  [`scripts/pwg_ls_counts.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pwg_ls_counts.py)
  (a port of the upstream generator, held to byte-identical output by `--verify-port`),
  the two committed count tables under
  [`data/pwg_scan_index_tracker/ls_counts/`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/pwg_scan_index_tracker/ls_counts),
  the 82-row
  [`pwg_citation_count_provenance.tsv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/pwg_scan_index_tracker/pwg_citation_count_provenance.tsv),
  and
  [`reports/pwg_citation_count_provenance.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_citation_count_provenance.md).

### Changed
- **The registry consumes a provenance-checked field, not the spreadsheet cell**
  (H2874). `pwg_scan_index.tsv` gains `citation_count_safe` (the source table's own
  number, blank where provenance is unresolved), `citation_count_provenance`, and
  `citation_count_full` (regenerated against current dictionary data). Every citation
  mass in [`reports/pwg_scan_index.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_scan_index.md)
  and the summary JSON is now built from the safe field, and both carry an explicit
  `denominator` — so the scan-index page can state dictionary-wide coverage instead of
  only coverage of the tracked set. `python scripts/pwg_citation_count_provenance.py
  --check` is the gate: it rejects an unproven value, a case-insensitive join onto a
  citation-bearing case-variant group, two rows of one bibliography family both
  carrying a value, and any sum above its own denominator.

## [1.12.0] - 2026-08-07
### Fixed
- **Stripped embedded CR bytes from `commits.csv`, sanitized the CSV generator**
  (H2315, Sonnet 5 `claude-sonnet-5`): part of the org EOL census
  ([Uprava/tools/eol_census.py](https://github.com/gasyoun/Uprava/blob/main/tools/eol_census.py)).
  18 commit-subject fields carried a literal `\r` control character (not a CRLF
  line ending — `git add --renormalize` left them untouched) in both
  `data/commits.csv` and `observatory/site/src/data/commits.csv`. Fixed the
  two committed copies and `observatory/transform.py`'s `write_csv()`, which now
  strips `\r`/`\r\n` from string fields and sets `lineterminator="\n"` explicitly
  (Python's `csv.writer` defaults to `\r\n` even on Linux when the file is opened
  with `newline=""`) — so a future regeneration won't reintroduce this.
  [#147](https://github.com/sanskrit-lexicon/csl-observatory/pull/147).

## [1.11.0] - 2026-08-06

### Added
- **`D01` — the first ruled decision graduated from Uprava CONTRADICTIONS (H2250, Opus 5 `claude-opus-5[1m]`).**
  [`docs/CROSS_REPO_DECISIONS.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CROSS_REPO_DECISIONS.md)
  gains the `D##` landing surface the CONTRADICTIONS graduation contract has always
  pointed at but which never existed, plus its numbering rule (zero-padded, append-only,
  distinct from the observatory-scoped `D1`–`D4` in `DECISIONS_NEEDED.md`). `D01` rules
  that a measurement of a third-party tool is scoped to the **version** it was taken on:
  when a later run contradicts a standing truth, the deciding evidence is a knob-by-knob
  diff of the two rigs' source, not a third measurement — established on the `claude -p`
  cache-amortisation reversal between CLI v1.127.0 and v2.1.223.

## [1.10.0] - 2026-08-05

### Added
- **Story page chapter 2 — the first measured month, July 2026 (H1864, Fable 5 `claude-fable-5`).**
  [`observatory/site/src/story.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/story.md)
  gains a second chapter grounded entirely in July-committed reports: org activity in the
  thirteen-year curve (1,422 commits, month #2 of the whole record; closings 91 vs 69
  openings), the scan-index campaign committed as data
  ([`reports/pwg_scan_index.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_scan_index.md)),
  the kośa OCR NO-GO pilot
  ([`reports/pwg_kosa_etext_pilot.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_kosa_etext_pilot.md)),
  the first error-population estimates
  ([`reports/error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md),
  [`reports/corrector_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/corrector_recapture.md)),
  and the OpenAlex citation lower bound
  ([`reports/citation_sweep.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/citation_sweep.md)).
  Four new figures, each from an already-committed feed with a Chart Trust Block and an
  `Inputs.table` fallback; chapter 1's three figures retrofitted with the same trust
  blocks + CSV downloads; `story` added to `scripts/site_visualization_smoke.py` PAGES
  (now 12 pages).

## [1.9.1] - 2026-08-05
### Fixed
- **G17 `refresh_observatory.py --check-only` red fixed (H2037, Sonnet 5 `claude-sonnet-5`).**
  `repo-metadata-check` and `workflow-health-check` were failing because `repos.csv` gained
  `PUI` (Purana Index 1951) on 2026-07-31 and neither `repo_metadata.csv` nor
  `workflow_health.csv` had been re-derived since — a stale-artifact drift, not a code
  regression, exactly as the phase's own note predicted. Reran the writer phases
  (`repo_metadata_snapshot.py`, `workflow_health.py`, `data_index.py`) to add the missing
  row. Also fixed a real bug surfaced along the way: `refresh_observatory.py`'s
  `run_text()` decoded subprocess output without an explicit `encoding="utf-8"`, so any
  non-UTF-8 byte from `npm run build` on Windows (observed: a stray `0xad`) crashed the
  whole pipeline with an unhandled `UnicodeDecodeError` instead of reporting the phase as
  failed. Added `encoding="utf-8", errors="replace"`. All six data/regression `--check-only`
  phases now pass locally; `site-build` remains locally red only because `observable build`
  fetches `npm:d3@latest` from a CDN this network can't reach (`ConnectTimeoutError`) — out
  of scope per the handoff's own "CDN-only failures without local fix path" exclusion. CI's
  equivalent `npm run build` step (real network) went green on the 2026-08-03 scheduled
  [Refresh observatory run](https://github.com/sanskrit-lexicon/csl-observatory/actions/runs/30789576509).

## [1.9.0] - 2026-08-05

### Added
- **A69 paper draft: the PWG scan-index campaign (H1863, Fable 5 `claude-fable-5`).**
  [`article/A69_pwg_scan_index_campaign.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/article/A69_pwg_scan_index_campaign.md)
  — full draft (methods, results, limitations) over the committed campaign registry
  (`data/pwg_scan_index_tracker/`), the 40-issue history reconstruction, and the
  resolver wiring audit; every number traced to committed data, none newly computed.
  Records (not averages) the `scan_dirs_observed_wired: 32` (summary JSON) vs 35
  (post-H1714 report table) same-day discrepancy as a data-consistency finding.
  Registered as A69 in Uprava `ARTICLES.md`, readiness 3/5.

## [1.8.0] - 2026-08-04

### Changed
- **July cross-repo decisions re-adjudicated (H1875, Fable 5 `claude-fable-5`).**
  Every item of the 2026-07-02 edition of
  [`docs/CROSS_REPO_DECISIONS.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CROSS_REPO_DECISIONS.md)
  re-checked against live repo state via seven read-only evidence sweeps:
  14 still-correct, 10 overtaken (struck in place with superseding pointers),
  9 contradicted (evidence + ruling in place). Headline corrections: the
  Tier-1 second-annotator recruit was PARKED by M.G. on 03-07 and must not
  resurface in 2026; "A12 DOI minted" was false (H1364 scrub); MWS G5 gold
  executed in full 02–03-07; csl-atlas H4 agent-adjudicated and the Xref
  "independent witnesses" premise retracted; the SanskritKaraoke audio-TODO
  and IndologyScholars sheet counts corrected against the actual files.

## [1.7.3] - 2026-07-29

### Changed
- **Fixed stale roadmap status drift (H1877 sweep).** `docs/ROADMAP.md` RH2 (license backlog)
  flipped scheduled → done: RH1 rollout (PR #54/#55, merged 2026-06-19/20) already resolved it
  to 0/77 `NOASSERTION` and 6/77 no-license (all six are the RH3 archive candidates). In
  `docs/OBSERVATORY_ROADMAP.md`, A1 (repository inventory) flipped active → done, past its
  2026-07-15 target, since `repo_health.md` already regenerates cleanly with explicit cleanup
  flags; A3 (contributor/identity snapshot) reworded scheduled → mostly done — the script
  already flags missing name/ORCID, only the `consent` field and human ORCID-filling remain.

## [1.7.2] - 2026-07-29

### Changed
- **All seven workflows now check out with `lfs: true`, not just the one that needed it
  (follow-on to [#127](https://github.com/sanskrit-lexicon/csl-observatory/issues/127)).**
  v1.7.1 fixed the workflow that demonstrably read LFS-backed data; the other six were
  correct only *by coincidence of what those jobs run today*, not by construction — a step
  added later that touched `correction_events*.csv` would have hit the same silent-stub class,
  and outside `data_index.py` there is no guard to catch it. **The honest trade-off, stated so
  nobody has to re-derive it:** a smudged checkout pulls **301 MB** (6 files, 12–62 MB each),
  and none of these six jobs reads them today — verified, not assumed: the 18 scripts that
  read `correction_events*` all run in `refresh-observatory.yml`, no site page
  `FileAttachment`s them, and `npm run build` therefore never copies them into `dist/`. So
  this buys future-proofing at real bandwidth cost, worst on
  `dependabot-auto-merge.yml`, which fires on every Dependabot PR. If LFS bandwidth quota
  becomes a problem, **revert these six rather than `refresh-observatory.yml`** — that one is
  load-bearing, and exhausting the quota would break it, which would be the worse outcome by
  far.

## [1.7.1] - 2026-07-29

### Fixed
- **The public data catalog published Git LFS *pointer* sizes as dataset sizes — the citable
  OBS-T release table was listed as "2 rows / 133 bytes" when it is 52,498 rows / ~62 MB
  ([#127](https://github.com/sanskrit-lexicon/csl-observatory/issues/127), H1845).** Two
  mutually-concealing halves: `refresh-observatory.yml` checked out **without** `lfs: true`,
  so the weekly refresh saw ~133-byte stubs; and `data_index.py` sized whatever bytes were on
  disk — correct behaviour given a wrong input, since a pointer is a *valid, readable, 2-line
  CSV* and nothing errored. The result **oscillated**: any contributor with LFS smudged
  regenerated true values and the next CI refresh silently reverted them, with neither side
  flagged — a wrong number that keeps changing back reads as ordinary churn. `data_index.py
  --check` could not catch it either, because it validates catalog *coverage* (is every
  public file described?), not whether a described size corresponds to real data. Fixed at
  both ends: CI now checks out with `lfs: true`, and `data_index.py` **refuses to run at all**
  against un-smudged pointers (new `lfs_pointer_size()` + `guard_lfs_smudged()`), naming the
  offending files and both remedies, so removing that CI line again fails the job loudly
  instead of silently republishing stub metadata. If the guard is ever bypassed, a pointer now
  reports the size recorded *in* the pointer and an **empty** row count — the honest answer
  from a stub is *unknown*, never *2*. Verified with a two-sided control (pointer blocked
  with an actionable message; real data, and a file merely *mentioning* the LFS spec URL, both
  pass; silent on a clean checkout — 5/5). Blast radius bounded and checked: this workflow is
  the only one running `data_index.py`, no site page loads the LFS-backed CSVs, and no
  findings script reads them — catalog metadata was wrong, no published analysis was computed
  over stubs.

## [1.7.0] - 2026-07-29

### Added
- **`reports/citation_sweep.md` + `scripts/citation_sweep.py` — the systematic OpenAlex
  citation sweep that replaces Tier 4's five hand-picked citations (H1478, roadmap G6
  extension).** `reports/external_reach.md` had named its own gap for a month ("Citations are
  under-counted here by design; a systematic Scholar / OpenAlex sweep is the natural G6
  extension"); this closes it. The sweep pulls **3 citation-graph anchors** (`cites:<id>`,
  identifier-exact) plus **14 phrase probes**, deduplicates by OpenAlex work id, applies a
  46-token Indological/lexicographic domain gate, and removes the org's own Zenodo release
  records, yielding a **documented lower bound of 35 works** that demonstrably name or cite
  the Cologne *digital* lexicon (C1 confirmed 31 + C2 probable 4, snapshot 2026-07-28).
  The methodological core is what is *refused*: bare sigla are never enumerated, and their
  collision counts are published as the evidence — `"MW"` matches **2,336,225** works,
  `"PW"` 873,310, `"Monier-Williams"` 2,453 — because swapping five accurate citations for
  hundreds of thousands of noisy ones would be strictly worse for the paper than the hedge
  it replaces. A separate **228-work print-dictionary envelope (C3)** is reported beside the
  headline and never added to it: citing Monier-Williams 1899 says nothing about whether the
  Cologne digital edition was used. Recall bounds are stated, not hedged — full-text
  coverage is 15.1% of OpenAlex's corpus, siglum-only citations are invisible by design, and
  the seed-recall proxy against the five previously hand-curated citations is published as
  measured. Follows the established tier pattern: network only under `--fetch`, month-stamped
  JSON cache committed under `reports/citation_sweep_cache/`, and every count regenerates
  byte-identically offline from a fresh clone.
  > **Adversarially audited before merge, and the audit moved the number.** The published
  > figure is 35, not the 36 the first pass produced: a `"Digital Pali Dictionary"` probe had
  > been filed as name-unique-for-CDSL, but DPD is an independent Pali project, so a work
  > saying "lemmatized using the Digital Pali Dictionary" names DPD, not Cologne — reach
  > *through* a downstream consumer is a different claim from citation and cannot be summed
  > into it. Retiring that probe exposed a second defect: `classify()` read the cached probe
  > blocks rather than the probe registry, so retiring a probe changed nothing until the
  > registry became authoritative — an unsound probe could have gone on contributing from a
  > stale cache. Also fixed: `"Cologne Digital Sanskrit Dictionary"` and `"…Dictionaries"`
  > are one probe, not two (OpenAlex stems; verified byte-identical 39-work result sets), so
  > 20 C1 rows had been showing phantom double confirmation; recall bound #1 claimed
  > full-text coverage caps recall outright, which the sweep's own results refute (Zenodo and
  > CRAN records have no full text yet matched); a temporally impossible citation edge (a
  > 2012 work "citing" the 2014 record) is now dropped by a `citing_year < anchor_year`
  > guard; and the report states where C1 actually concentrates (4 of 8 name-unique probes
  > contribute nothing).
- **OpenAlex now meters keyless access by a daily dollar budget — `--fetch` is no longer a
  reproducibility path.** Measured 2026-07-29: `{"error":"Rate limit exceeded","message":
  "Insufficient budget … Resets at midnight UTC","retryAfter":80414}` after roughly fifteen
  count-only requests from one address, identical with or without a `mailto` (the script's
  "polite pool … no key" comment was written against the old behaviour). Because the old code
  treated this as a transient 429, retried three times with ≤5 s backoff against a documented
  80,414 s `retryAfter`, and then wrote whatever had landed, a throttled refresh could have
  **silently overwritten a complete cache with a truncated one and lowered the published
  citation count**. `fetch_all` is now atomic — every payload is buffered and the snapshot is
  committed in one go — and budget exhaustion raises rather than warns, leaving the previous
  cache untouched. The offline rebuild is unaffected and remains the reproducibility guarantee.

### Changed
- **`reports/external_reach.md` Tier 4 rewritten from "estimated, representative" to
  "systematic sweep, bounded" (H1478).** `scripts/external_reach.py` no longer publishes a
  hand-maintained `CITATIONS` list; it consumes the sweep's committed output and prints the
  method, the tier counts, an explicit coverage/completeness statement, and all 36 claimed
  works. The old hand-picked list survives only as `SEED_CITATIONS`, the seed set whose
  recovery the sweep measures as its recall proxy — adding a citation now means adding a
  probe or an anchor, so the addition is systematic and its recall consequence is measured.
  The site's [External Reach](https://sanskrit-lexicon.github.io/csl-observatory/reach) page
  gains the swept-works table and a C1/C2/C3-by-year distribution; `citation_sweep.csv` is
  registered in the public data catalog; `reports/README.md` now indexes both this report and
  `external_reach.md`, which had never been indexed.
- **docs/AGENT_ROADMAP.md live re-compile 2026-07-28 (H1787)** — Tier A/B rows re-verified against open issues + local csl-orig tip; open agent PRs #2865/#2867/#2872/#2874 babysit-only (csl-orig never agent-merged); close-ready / re-tier comments posted on #1537, devanagari#42, #1788, #2824, websanlexicon#60, #606. Label tallies still 2026-06-26 snapshot.

## [1.6.0] - 2026-07-28

### Added
- **`reports/pwg_kosa_hocr_cer.md` — first CER measurement for BSB's published per-page hOCR against a print e-text (H1720).** All 374 indexed pages of the `amara_dlc` (Amarakoṣa, Deslongchamps 1839, `bsb10250868`) campaign harvested via [`scripts/pwg_kosa_hocr_ingest.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/pwg_kosa_hocr_ingest.py), page offset (`-3`) derived empirically rather than assumed, and aligned to [`AMAR/amar.txt`](https://github.com/sanskrit-lexicon/AMAR) by content (token-overlap window search per kāṇḍa, never by in-page digits — the FINDINGS §480 trap). Mean CER over a 39-page depth-stratified sample: **0.719**, reported as a ceiling, not a floor — a gender-tag format mismatch between AMAR's per-word gloss list and the printed verse text inflates the figure independently of true OCR error, on top of the expected edition-variance caveat. `abch2` (Hemacandra) harvest/CER remains open follow-on work; the handoff's DoD is met by one edition.
- **`reports/record_linkage_rejected_alternatives.md` — the negative results behind the G3/A48
  linkage key, including a measurement that only existed on an unmerged branch (H1477).**
  Handoff H1477 was implemented twice concurrently; the second implementation was left
  uncommitted when its session ended and is now preserved unmerged on branch
  [`h1477-recapture-fuzzy-linkage`](https://github.com/sanskrit-lexicon/csl-observatory/tree/h1477-recapture-fuzzy-linkage).
  Its linkage proposal lost on measurement (328 recaptures against `form_key`'s 396; the union
  of both encoding repairs is worth **+1**), but three of its results are independent of that
  and are now on `main`: **64% of resolvable form-era `<L>` codes (14,403 of 22,466) no longer
  resolve to a record carrying that event's headword** — with a per-dictionary table, pw 53.9%
  valid down to cae 0.2% — so *any* join of 2014 form-era OBS-T data onto csl-orig by `<L>`
  number is unsafe outside pw and mw; the `anchored` key is documented as a change of
  population (drops 40–97% of form-era events), not a linkage choice; and edit-distance-1 is
  recorded as rejected by **two independent implementations** (63.4% false matches / 606-of-863
  pw links joining distinct lemmas), which settles the handoff's headline request. Also records,
  so it is not later mistaken for a data-integrity bug, that the SLP1 `repair` rewrites the
  occasional English cell in `headword_iast` (`work` → `ṭork`): 14 of 4,176 firings (0.3%),
  zero counted recaptures affected. `reports/README.md` now indexes all three recapture reports
  (the two from [#120](https://github.com/sanskrit-lexicon/csl-observatory/pull/120) were never
  registered).
- **`docs/DATASHEET_TEMPLATE.md` + `/data-release` wiring (H1541, roadmap Part 4.2 template
  half).** Generalized the filled OBS-T `docs/DATASHEET.md` into a blank, reusable Gebru-style
  template covering every mandatory section named in the spec (motivation, composition,
  source edition/page range where applicable, encoding + transliteration regime, collection
  process, known gaps & label-quality state, license, intended use, maintenance). The global
  `/data-release` command now points at this template in its Phase 2 FAIR pack and states the
  release gate explicitly. Zenodo DOI half of §4.2 excluded (credential-gated, deferred).
- **RH4 `.gitattributes` (`eol=lf`) line-ending policy rolled out org-wide (H1542, roadmap RH4).**
  All 34 repos in `.github/workflows/tooling-audit.yml` REPOS now carry the LF-normalization
  policy piloted in this repo (RH4-pilot): 12 already had it, 22 rolled out and merged via a new
  `gitattributes` deploy entry in [`Uprava/tools/cologne_batch_deploy.py`](https://github.com/gasyoun/Uprava/blob/main/tools/cologne_batch_deploy.py)
  (which also gained a `--repos` comma-list scope flag and transport-error retry-with-backoff on
  `gh()`, both reusable for future org-wide rollouts). `docs/DECISIONS_NEEDED.md` RH4 flipped to
  resolved; `docs/ROADMAP.md` RH4 flipped to done.
- **`scripts/pull_data.py` project-board fields + explicit rate-limit handling (H1540, roadmap A2).**
  `issues.json` entries now carry a `project_fields` object (Tooling Roadmap project #9 board
  values — `Title`/`Status`/`Category`/etc., keyed by repo+issue/PR number) fetched via the
  batched/aliased `ProjectV2` GraphQL pattern already documented in `.ai_state.md`; `summary.json`
  gained `total_project_board_items`. `gh()` now detects GitHub's primary and secondary rate-limit
  responses explicitly (separate retry budget from the existing 5xx/backoff path), reads the reset
  time off `gh api rate_limit`, sleeps (capped at 120s), and logs the wait — closing A2's full
  acceptance sentence ("One command refreshes issues, PRs, labels, milestones, and project-board
  fields with rate-limit notes"); A2 flipped to done in `docs/OBSERVATORY_ROADMAP.md`.
- **MWSA evaluation-lineage subsection (H1539, roadmap Part 4.3).** `docs/DATASHEET.md`
  gained an "Evaluation lineage" section and `paper-obs-t-error-typology.md` gained
  §4.5, both naming OBS-T label validation as an instance of the ELEXIS/GlobaLex
  Monolingual Word Sense Alignment (MWSA) shared-task family (Ahmadi et al. 2020) —
  adopting its evaluation contract (frozen gold sample, two annotators, Cohen's κ,
  per-class P/R/F1) rather than a bespoke method, and noting that any future
  cross-dictionary sense-alignment dataset routes its content to `csl-atlas`, with
  `csl-observatory` keeping only the process metrics. Reference added to the paper's
  bibliography; Part 4 acceptance checklist item 3 flipped to done in
  `docs/HYPOTHESIS_VIZ_STANDARDS_SPEC_2026-07.md`.
- **Measured record linkage + a second recapture design for G3/A48 (H1477).** The two-era
  capture-recapture estimate was joining the eras by exact headword string, which loses real
  recaptures (the form era carries ASCII fallbacks, homonym digits and 3,905 cells of raw SLP1
  residue; the git era carries clean `<k1>`) and so inflates N̂. New
  [`scripts/headword_linkage.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/headword_linkage.py)
  supplies a **ladder of linkage keys with a measured false-match rate for each** — two offline
  measurements against the dictionaries' own `<k1>` inventories: key-collision rate
  (`headword_key_collisions.csv`) and an attestation test on the pairs actually matched
  (`linkage_ladder.csv`). Result: the operating key (`form_key`, length- and
  retroflexion-preserving, over an SLP1-residue repair, plus a headword-component alias) lifts
  recaptures pw 169 → 196, mw 105 → 131, bur 23 → 44, cae 1 → 13 — **cae becomes estimable
  (4 dictionaries, was 3)** and **bur comes off the record-count cap** (~17,247 against 19,776
  records), showing the old ceiling was an artefact of the join. The naive edit-distance-1 port
  is **measured and rejected**: 606 of 863 pw links and 474 of 616 mw links join real, distinct
  lemmas. Normalization comes from the shared `sanskrit-util` package, not a re-roll. Also new:
  [`scripts/corrector_recapture.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/corrector_recapture.py)
  — the **within-era corrector-pair design** (correctors as occasions; pairwise Chapman + Chao2
  incidence with log-normal CI; identity resolution, joint cells excluded as non-independent) →
  [`reports/corrector_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/corrector_recapture.md),
  which cross-checks the two-era numbers at the same order of magnitude and gives **pwg its
  first population estimate** (~26,515), a dictionary the two-era design cannot reach.
  `dict_record_counts.csv` extends the record-count cap from 3 hand-counted dictionaries to all
  44 csl-orig v02 ones. A48 readiness 2/5 → 3/5.
- **Encoding/XML guard for dictionary-source change paths (H1496, roadmap RH5).**
  `scripts/encoding_xml_guard.py` checks no-BOM, UTF-8 validity, NFC normalization, and
  (for `.xml`) `ElementTree` parseability, CI-friendly (`violations: N` line, nonzero exit
  on any). Piloted live in this repo (`.github/workflows/encoding-guard.yml`) against
  bundled good/bad fixtures (`runbook/fixtures/encoding_guard/`) — satisfies RH5's
  "piloted on `csl-orig` or the owning tooling repo" acceptance via the owning-tooling-repo
  branch, since agents never commit to `csl-orig` directly. Fan-out template for other
  dictionary/tooling repos' actual change paths:
  `runbook/templates/encoding-xml-guard.yml` (draft, mirrors `taxonomy-drift.yml`'s
  sparse-checkout shape). Design: `docs/ENCODING_GUARD.md`. RH5 flipped `scheduled` →
  `done` in `docs/ROADMAP.md`.
- **Persistent OBS-T event-ID scheme (H1494, roadmap Part 4.1).** `event_id` in
  `data/schema/correction-event.schema.json` now carries a `pattern`
  (`^obst:v1:(form|git|printchange|batch):[a-z0-9]+:[0-9a-f]{12}$`) plus a `$comment`
  documenting the SHA-256 recipe (`event_id_v1()` in `scripts/build_correction_events.py`,
  reused by `scripts/reconstruct_git_events.py` so freshly generated rows already comply).
  One-off `scripts/migrate_event_ids_v1.py` rewrote all 52,498 rows across every
  `correction_events*.csv` to the new scheme (idempotent, schema-validated 0 errors) and
  wrote `observatory/site/src/data/event_id_crosswalk_v1.csv` so any `event_id` already
  cited in a report stays resolvable. **Known property, not a bug:** the tuple deliberately
  excludes `headword_iast`, so 7,948 of the 52,498 rows share an id with at least one other
  row (identical evidence). `data/manifest.json` gained a `dataset_ids.correction-events`
  row (`csl-obs/correction-events@1.0.0`); `observatory/transform.py` now preserves that
  key across its own regenerations instead of silently overwriting it.
- **PWG kośa e-text pilot — a measured NO-GO, and a cheaper route (H1715).** The H1706
  e-text queue ranked `amara_dlc` (Amarakoṣa, Deslongchamps 1839) and `abch2`
  (Abhidhānacintāmaṇi, Böhtlingk & Rieu 1847) at the top; H1715 proposed OCR-ing them with
  tesseract 5 `san`. Measured instead: **local tesseract scores 17.8 % valid Sanskrit tokens
  where the Bayerische Staatsbibliothek's already-published per-page hOCR scores 43.8 %** on
  the identical 12 pages — 2.5× better, word-boxed, free, and reachable from the IIIF
  manifest's `seeAlso`. An 18-configuration sweep (dpi × psm × preprocessing) tops out at
  30.5 %, and only by reading half as many tokens, so the low rate is the material and not
  the settings. The job is therefore an **ingest-and-correct**, not an OCR.
  New: `scripts/pwg_kosa_ocr_probe.py`, `reports/pwg_kosa_etext_pilot.md`,
  `data/pwg_scan_index_tracker/kosa_ocr_pilot.tsv`; the e-text queue's two top rows now carry
  the verdict so it is not re-derived.
  Page images are from the Bayerische Staatsbibliothek (`bsb10250868`, `bsb10250953`) and
  derived artifacts carry the library credit the scan repos already give. Publication of
  everything derived here was ruled open on 27-07-2026.
  Executed by Opus 5 1M (`claude-opus-5[1m]`).

### Changed
- **The two rival A12 (OBS-T) manuscripts are reconciled into one canonical draft (H1759).**
  [`paper-obs-t-error-typology.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/paper-obs-t-error-typology.md)
  (two-axis framing, released 52,498-event snapshot) is the single surviving A12
  manuscript; the one-axis 50,953-event `reports/obs_t_paper_draft.md` is retired to a
  tombstone stub. Carried across in the merge: the byline block, the cross-model IAA
  section (κ = 0.906 [0.872–0.938], stated as cross-model — not human-validated), accurate
  gold-sample provenance wording (machine first pass, no human annotation; the final
  submission wording stays an open human decision, H1272), the 0/120 error-sample
  benchmark, the related-work survey, the false-DOI warning, and 16 references. Every
  headline number was re-verified against the released snapshot and generated reports
  (verification table + full editorial ruling in
  [`docs/A12_OBS_T_MANUSCRIPT_RECONCILIATION_RULING.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/A12_OBS_T_MANUSCRIPT_RECONCILIATION_RULING.md)).
  `STATUS.md`, `docs/ERROR_TYPOLOGY_DESIGN.md` and `article/A15_github_ecosystem.md`
  repointed at the survivor.

### Fixed
- **Repaired all four red default-branch workflows found by the org CI-health sweep (H1736).**
  `pages build and deployment` was red 72.6 days on a Liquid syntax error in
  `article/01-empirical-companion.md` (`{%…%}`/`{{…}}` used repo-wide as literal CDSL tag
  notation, not templating) — added a repo-root `_config.yml` disabling Liquid rendering
  site-wide. `Refresh observatory` was already fixed on `main` by an unrelated commit
  (#120) that added `event_id_crosswalk_v1.csv`'s catalog entry after that morning's failed
  scheduled run; verified `python scripts/data_index.py --check` now passes. The two audits
  (`Dictionary taxonomy audit`, `Tooling Roadmap audit`) were working as designed — they had
  found real drift, not a code bug: added AMAR#8, BEN#34 (a newly-opened untriaged issue),
  PWG#210, MWS#242, and 8 tooling-repo issues to their missing org-project columns; and
  taught `scripts/dict_runbook.py` that a bare `handoff` label (with no taxonomy labels) marks
  an auto-created execution-tracking stub, not triageable dictionary work — MWS
  #243/#250/#254/#256 were false-flagged as drift for exactly that reason. `TOOLING_AUDIT_TOKEN`
  is set and working; the handoff's note about it being unset did not reproduce.
- **`event_id_crosswalk_v1.csv` was never registered in `scripts/data_index.py`** (it arrived
  with the persistent-event-ID migration in [#109](https://github.com/sanskrit-lexicon/csl-observatory/pull/109)),
  so `python scripts/data_index.py --check` — which `refresh-observatory.yml` runs on every
  refresh — failed on `main` with `missing catalog entries`. Found while registering the H1477
  data files; catalog now 66 files, check green.
- **`scan_target_audit.tsv` / §7 of `reports/pwg_scan_index.md` re-verified after the `rvps` mislink + TS./TBR. arity-gap fix (H1714).** `rvps` flips from `not wired at all` to `yes` (was silently mislinking Rgveda-Pratisakhya citations to an unrelated Rgveda hymn anchor); `taittiriyas`/`taittiriyabr` flip from `partial` to `yes` (3-parameter citations now resolve). `pancar` stays `partial` (2-param has no natural viewer target, confirmed not a gap) and `amara_col` stays `mis-keyed` but is now recorded as by-design (16,151 citations under bare `AK.` for the paired Deslongchamps edition, zero measured for Colebrooke under that key). Fixed in [gasyoun/SanskritLexicography#840](https://github.com/gasyoun/SanskritLexicography/pull/840); tracker counts now 35 wired / 1 partial / 1 mis-keyed / 0 unwired (was 32/3/1/1).
## [1.5.0] - 2026-07-27

### Added

- **The PWG literary-source scan-index campaign, committed as data (H1706).** The
  2025–2026 volunteer effort that page-indexed the printed editions PWG cites existed
  only as a live Google Sheet; nothing survived it being edited or unshared. Now snapshotted
  and derived under `data/pwg_scan_index_tracker/`: all four sheet tabs verbatim, an 82-row
  cross-validated registry (TSV + JSON), a ranked e-text candidate queue, and a dated audit
  of all 37 scan directories. Generator `scripts/pwg_scan_index.py` (stdlib-only offline;
  `--fetch` re-snapshots). Analysis in `reports/pwg_scan_index.md`, dashboard page at
  `/scan-index`, campaign history in `docs/PWG_SCAN_INDEX_CAMPAIGN_HISTORY_2025_2026.md`
  reconstructed from 40 PWG/PWK coordinating issues.
  **Headline:** 55 of 82 works indexed, carrying 73.7 % of the tracked citation mass across
  28,963 pages by 8 volunteers; 7 works unclaimed, 5 of them Vedic; median 12 days from
  index posted to scan public.
  **Three findings the data forced.** (1) The sheet's `Citation count` column has
  unresolved provenance — it reproduces neither the bare-string counts nor a rollup of the
  full-dictionary `<ls>` extraction, so it is used for ranking only and never as a share of
  a dictionary-wide denominator. (2) `rvps` (Ṛgveda-Prātiśākhya) is indexed but unwired, and
  worse than unwired: a Prātiśākhya citation currently resolves to an Ṛgveda *hymn* anchor.
  (3) The tracker spells one scan directory `rAjatar` where the canonical name is `rajatar`;
  GitHub Pages paths are case-sensitive, so links built from the tracker spelling 404.
  Executed by Opus 5 (`claude-opus-5`).

### Changed

- **E-text queue: `ramayanabom` re-annotated from "claimed" to "assessed and
  REJECTED".** H1705 closed the same day with a measured negative result — the
  Bombay uttarakāṇḍa has 111 sargas + 13 interpolated against the corpus's 100, and
  the corpus file carries 2,690 sa / 0 ru critical-edition text, so a Bombay
  concordance would have no consumer. The queue now says so, to stop a future
  session re-deriving a refuted conclusion.

## [1.4.0] - 2026-07-23

### Added

- **Three analytical idle-stats dashboards (H1524).** POS-by-text, paradigm-cell coverage,
  and sense polysemy were already computed (H817 TSVs + reports) but only thin census
  magnitude bars. New Observable pages at `/pos-by-text`, `/paradigm-cell-coverage`, and
  `/sense-polysemy` (each ≥5 `Plot.plot` calls, Trust Block, table + CSV download), with
  read-only TSV→CSV loaders under `observatory/site/src/data/`, nav + `PAGE_DESCRIPTIONS`,
  smoke registration, and sitemap. Executed by Grok 4.5 (`grok-4.5`) on user override of the
  Sonnet 5 intended executor.

## [1.3.0] - 2026-07-21

### Added
- **Blind cross-model IAA for the OBS-T location axis (H1385): κ = 0.906 [95 % CI 0.872–0.938], n = 390.**
  Two fresh, mutually blind LLM annotation passes — Opus 4.8 (`claude-opus-4-8`) and Sonnet 5
  (`claude-sonnet-5`) — over all 390 gold-sample rows against `validation/COMPONENT_GUIDE.md`,
  under the org's pre-registered blind-LLM second-annotator reliability protocol (gate ladder,
  seeds and models committed before either pass ran). Raw agreement 92.8 %; pre-registered
  4-group granularity κ = 0.896 [0.855–0.935]; per-annotator label flip-rates over 3 repeated
  runs 4.4 % / 5.6 % (below the 10 % instability gate). New artifacts under `validation/`:
  `build_blind_sample.py`, `gold_sample_blind.json`, `blind_batches/`, `component_passA.json`,
  `component_passB.json`, `flip_runs/`, `compute_component_kappa.py`,
  `component_kappa_stats.json`, `component_kappa_disagreements.csv` (28 rows). The draft's three
  "pending a second annotator" passages replaced with the measured result and its cross-model
  caveat. Axis finding recorded: the June `gold_component` fill follows the paper's older 9-label
  hybrid Table 1 (65 % `encoding`/`orthography`), while the codebook and the current pipeline
  `error_component` axis are location-only — the fresh passes annotate the codebook axis and are
  kept as separate artifacts.

### Fixed
- **Stale false-DOI footer line in `reports/obs_t_paper_draft.md` (H1364 residue).** The draft's
  closing footer still asserted `10.5281/zenodo.15834721` as "minted 2026-07-01"; it now states
  no DOI is minted, matching §8 and the H1364 sweep.
- **False OBS-T Zenodo DOI citation removed everywhere it was still asserted as genuine (H1364).** `10.5281/zenodo.15834721` resolves to an unrelated topology preprint (confirmed by the 03-07-2026 G6 finding, re-confirmed by a live check 20-07-2026). Corrected in `CITATION.cff`, `README.md`, `reports/obs_t_paper_draft.md`, `docs/REVIEWER_REPRODUCIBILITY.md`, `observatory/site/src/data.md`, `observatory/site/src/reproducibility.md` — all now state no DOI is minted yet instead of citing the false one. Re-minting remains an MG action; see [SanskritLexicography CONTRADICTIONS §8](https://github.com/gasyoun/SanskritLexicography/blob/master/CONTRADICTIONS.md).

## [1.2.1] - 2026-07-18

### Fixed
- **`data_index.py` measures committed content, not environment state (G17/H1223)** — recorded
  bytes are now the LF-normalized content size (what git stores under the repo-wide `eol=lf`
  policy) instead of `st_size`, killing the recurring `data-index-check` drift where a
  regeneration recorded CRLF-inflated sizes (`csv.writer`'s default `\r\n` lineterminator) that
  every fresh checkout then measured under by exactly one byte per line — confirmed 43/43
  `crlf-exact` at the poisoned `6f573f1` baseline, see
  `reports/data_index_crlf_drift_audit.md`. The 4 hand-curated `data/` files registered by #92
  are now resolved from their canonical committed home whether or not the workflow's
  "Copy data into site" step has run, so `--check` passes on a fresh clone; `data_index.csv`
  itself is written `newline="\n"`. Baseline regenerated (59 files catalogued); diagnostic
  scripts `g17_delta_audit.py` + `g17_historical_check.py` added.

## [1.2.0] - 2026-07-14

### Added
- **H817 WS1.2 — 3 new statistics census artifacts**: `scripts/pos_distribution_per_text.py`
  (UD-POS frequency per DCS text, all 270 texts) + `reports/pos_distribution_per_text.md`;
  `scripts/paradigm_cell_coverage.py` (attested finite verb cells per root, 8,054/11,096
  lemmas, 171 distinct cells) + `reports/paradigm_cell_coverage.md`; and
  `data/sense_polysemy_per_dict.tsv` + `reports/sense_polysemy_per_dict.md` (mirrors the
  csl-atlas A02 paper's per-dict senses/entry table for the 11/44 dicts where a
  sense-marking convention exists; the `<L>` decimal-suffix shortcut for the other 33 was
  tried and confirmed invalid — recorded so it isn't re-attempted). Closes 3 of 5
  descriptive rows in `ROADMAP_STATISTICS_ORG_CENSUS_2026_2027.md` Part 0; registered as
  FEATURES_INDEX E44/E45/E46.
- **Statistics census dashboard skeleton (H817 WS1.3)** — 6 new Observable
  pages (`census-overview`, `census-l1-lexicon` … `census-l5-roots`) seeding
  the org-wide [statistics census roadmap](https://github.com/gasyoun/SanskritLexicography/blob/master/ROADMAP_STATISTICS_ORG_CENSUS_2026_2027.md)'s
  Part-0 register (~60 headline statistics across 7 data layers, done/partial/
  not-started status) with a house trust block, log-scale magnitude charts,
  status breakdown, filterable full-register table, and CSV download. New
  feed: `observatory/site/src/data/stats_census_register.csv`.
- **H787 — per-family verdict table for the 5 census-flagged pipeline template
  families** (follow-up to H688): diffs each `csl-pywork` canonical against
  the census's modal deployed representative and rules direction. For
  `transcoder.py`/`updateByLine.py`/`parseheadline.py`/php, the `csl-pywork`
  template actually LEADS deployment — the census's "template lags
  deployment" flag was inverted for them (hash mismatch, not staleness
  direction). Only genuine defect was the headless `digentry.py`, fixed by a
  one-file `csl-pywork` PR. The "bimodal 75/57" `updateByLine` split resolves
  to a single stdout-reconfigure line, not a real fork.
- **H688 — code-duplication census re-run: the sanskrit-util dedup payoff,
  measured.** Committed, reproducible successor of the throwaway 2026-06-14
  SHARED_CODE census (basename + MD5 grouping, 129 canonical repos).
  Headline: `transcoder.py` 83 copies (was 62), `digentry.py` 193/5 (was
  170/5, zero new drift) — vendored counts grew by design; the payoff is in
  the app-code lane (4/19 donor sites now delegate + 5 vendored
  package copies/shims). Two defects found: `digentry.py` is headless (no
  canonical copy in `csl-pywork`); 5 families' template copy is not the modal
  deployed version.
- **A15 — skeleton to full draft**: data-layer bus factor (§3.7),
  correction-loop anatomy + the 52,498-event ledger (§4), claim→artifact
  inventory. Every number recomputed from committed artifacts; 9 fact-check
  findings fixed pre-commit. Venue stays `@DECIDE`.
- **A14 — referee pass**: every claim re-verified against committed data,
  Figure 1 generated (`scripts/article_figures.py` →
  `article/figures/contributor-gantt.png`). Corrected several headline
  numbers against their source snapshots/reports (contributor timeline,
  issue-label counts, top-10 coverage share), fixed an MW/PWG worked-example
  misattribution, repaired dangling `report (SSX.Y)` cross-refs after A13's
  IIJ pass de-numbered the report's headings, rewrote §7 limitations, and
  relicensed the data CC BY-SA → CC BY 4.0.
- **HYPOTHESIS_VIZ_STANDARDS_SPEC Phase 3** (H269 design spec → H303/H293
  builds): H4–H9 falsifiable hypotheses in the existing rigor idiom (Wilson
  CI, χ²+Cramér's V with commit-block bootstrap, Mann-Kendall+BH,
  contributor-level permutation tests, exact binomial per confusion pair);
  two new dashboard pages — `correction-anatomy.md` (confusion heatmap, H8
  asymmetry, corrector Pareto/component matrix, tenure spans) and
  `org-shape.md` (contributor×repo heatmap, specialisation entropy, family
  capture, snapshot drift); `palette.css` light/dark tokens; H9 routed to
  csl-atlas per the spec's Part 3. Build green (26 pages, 81 links).
- **A12** — OCR-post-correction literature (Faroese HMM+Viterbi, neural
  RNN+ConvNet, LLM-based post-correction benchmarks) wired into the paper's
  error-typology framing.
- **A15 skeleton** — "CDSL as a GitHub maintenance ecosystem" (~2,900-word
  draft, readiness 2/5 → 3/5): six manifest-anchored maintenance findings +
  the csl-orig 2025–2026 correction-campaign case study, with an explicit
  anti-salami boundary note vs A12–A14. Fact-checked by two independent
  agents (5 mismatches found and fixed).

### Fixed
- `obs_phase3_rigor.json` + `obs_t_corrector_component.csv` registered in the
  `data_index` CATALOG — they'd landed via the H303/H293 PRs above but were
  never cataloged, so `refresh_observatory.py --check-only` failed at the
  data-index-check phase (caught by GOALS_MANUAL.md G17).

## [1.1.1] - 2026-07-03

### Added
- **OBS-T paper** — target venue set to LREC-COLING, Zenodo DOI
  `10.5281/zenodo.15834721` minted and wired in across status/reviewer/site
  docs (draft itself shipped in the `obs-t-data-v1.0.0` slice below).
- **G1 — issue lifecycle and responsiveness track**: survival cohorts,
  backlog age pyramid, latency metrics, new `/lifecycle` page.
- **G2 — active delta monitor**: snapshot-vs-HEAD digest wired into the
  weekly refresh.
- **G3 — capture-recapture estimate of correction work remaining** (H089);
  scaffolds **A48** (capture-recapture paper skeleton).
- **G4 — contributor-repo network page** (H090): force map + adjacency
  matrix.
- **G5 — narrative story page**: "13 years in one scroll" (`/story`).
- **G6 — external reach (scholar-framed) page + OBS-T Zenodo DOI mismatch
  flag** (H092); Workstream G (G1–G6) now fully shipped.
- **Citation Coverage dashboard** (`/citation-coverage`) — PWG `<ls>` citation
  link-coverage metric (data + report), with SEO JSON-LD (Organization/
  Person/WebSite/Dataset), per-page meta descriptions, sitemap + robots.txt.
- **A13 — IIJ narrative-report fix pass** (sections A–E) + a verified
  Jachertz 1983 reference and fonts-embedded PDF; `CROSS_REPO_DECISIONS`
  re-adjudicated (12 closed, tiers re-ranked) alongside an A13 go/no-go
  review.
- **`MAINTAINER_ACTIONS.md`** — public pending-maintainer worklist; a
  Cologne page-speed audit (2026-07) with maintainer-action rows; a
  2026-06-27 maintainers-call talking-points card.
- Full org dictionary-page SEO coverage (31 pages: social cards, sitemap,
  per-page meta descriptions, canonical/OG/Twitter head tags, CDN warming
  notes).
- `verify-first OBS-T DOI sweep script` (H104 prep); Zenodo/DOI thread
  formally deferred to 17-07-2026 per MG ruling.

### Fixed
- Mixed `const`+`Plot.plot` cells split so all charts render (error-typology
  + repo-size log-scale barX `x1=1` fix).

## [obs-t-data-v1.0.0] - 2026-06-30

### Added
- **OBS-T data deposit** — Zenodo dataset snapshot of the OBS-T (observatory
  bot-triage) validation study: `reports/obs_t_paper_draft.md` (first full
  draft, ~6000 words), `reports/obs_t_validation.md` and
  `reports/obs_t_errorbench.md`, plus the underlying `validation/gold_sample.csv`
  (390-row gold annotation), `validation/error_sample.csv` (120-row error-type
  sample), and `validation/gold_metrics.json`. Zenodo metadata + `CITATION.cff`
  completed for the deposit; separate tag from the software `v*` releases so
  the dataset citation stays pinned to this exact commit.
- Maintainer-dashboard pages gain description paragraphs, "how-to-read"
  callouts, and per-chart conclusions across the board.

## [1.1.0] - 2026-06-27

### Added
- **Agent issue-automation roadmap** (`docs/AGENT_ROADMAP.md`) — living map of
  820+ open issues across 68 repos, classified Tier A–D by agent-readiness;
  moved here from Uprava and linked prominently in README.
- **Tier C P3 — `cologne-question-research` skill** — swept ~130 `question`
  issues org-wide; ~73 comments posted with concrete data; ~57 skipped.
  Findings digest: `docs/question-research-findings.md`.
- **Tier C P4 — `cologne-bug-triage` skill** — swept 84 `bug` issues across
  22 repos; ~24 comments posted; 10 new Tier A bugs surfaced; 8 confirmed
  already-fixed. Findings digest: `docs/bug-triage-findings.md`.
- **Bot-noise policy** — Phase 3.5 gate (no post without concrete data),
  `<details>` collapsible wrapper on all agent comments, per-skill digest `.md`
  files as non-GitHub finding stores. Documented in `docs/AI_CONTRIBUTION_POLICY.md`.
- **Tier A P5 — source-correction PRs** — 12 PRs opened (csl-orig ×8,
  csl-pywork ×1, csl-websanlexicon ×1, csl-apidev ×1); 2 merged same day.
  Fixes: MW ruci→Ruci, STC broken s.v. lines, INM truncated headword, LRV
  homonymy markers, SCH double spaces, MW stub entry merge, SHS k1/k2 bracket
  correction (10 metalines), CAE v. abbreviation, iOS enterkeyhint on search
  inputs, address-bar pushState for simple-search.

### Fixed
- Dependabot auto-merge now validates PRs before merge, leaves semver-major
  updates for human review, and no longer falls back to a blind direct merge.
- Observatory refresh now uses `npm ci`, commits refreshed data/report artifacts
  before Pages deployment, and fails loudly if `git push` fails.
- GitHub snapshot fetching now passes the requested `--since` date into commit
  collection and records attempted, skipped, and failed repos in the manifest.
- Refresh coverage now rejects snapshots where attempted repos would silently
  disappear from `repos.csv`.
- Contributor identity refresh now reads the current generated repo inventory
  from `data/repos.csv` instead of a stale hardcoded list.
- The public data catalog now includes `manifest.json`, restoring
  `scripts/data_index.py --check`.
- RH1 helper scripts now exit nonzero on partial batch failures and use the
  final `licenses/GPL-3.0.txt` dual-license wording.

## [1.0.0] - 2026-06-16

### Fixed
- Front-door number drift: the landing dashboard now filters bots from the
  contributor count, reports 76 repos / 13 years consistently, and reads its
  row-count table and snapshot date from `data/manifest.json` (no hand-typed
  numbers). The "last refreshed" stamp shows the data snapshot date, not the
  render date.
- OBS-T paper and datasheet: corrected the form-layer link rate (12.9% → 28.8%,
  the post-Phase-8 value computed from the released corpus).

## [0.1.0] - 2026-06-13

First tagged snapshot of the observatory: a reproducible measurement of the
sanskrit-lexicon organisation plus the OBS-T error-typology language resource.

### Added
- **Data pipeline** — `observatory/fetch.py` → `transform.py` → `build_people.py`
  fetch GitHub repo/issue/PR/commit/contributor data into versioned snapshots
  and time-series CSVs; legacy `scripts/pull_data.py` (+ `retry_via_clone.py`
  bare-clone fallback) and `compute_metrics.py` retained.
- **Five org-process findings** (offline, script → report → site page):
  contributor concentration / bus factor, repository health, issue-taxonomy
  adoption, velocity & health timeline, and a contributor-identity worksheet —
  plus [`reports/synthesis.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/synthesis.md).
- **OBS-T error-typology track** — a 50,953-event correction corpus (form
  archive + `csl-orig` git history) with a two-axis typology (location ×
  edit-type), reference baselines, a Gebru-style [`docs/DATASHEET.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET.md),
  a JSON schema, and a draft paper ([`paper-obs-t-error-typology.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/paper-obs-t-error-typology.md)).
- **Observable Framework dashboard** (`observatory/site/`) deployed to GitHub
  Pages, with monthly auto-refresh (`.github/workflows/refresh-observatory.yml`).
- **Org tooling** — issue-taxonomy runbooks, community-file templates, and
  cross-repo decision tracking (`docs/DECISIONS_NEEDED.md`).
- **Repository metadata** — `CITATION.cff`, `LICENSE` (GPL-3.0), `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, issue/PR templates, Dependabot, and CodeQL.

### Notes
- The 2026-06-04 boundary cleanup narrowed this repo to GitHub/org observability;
  dictionary-content research moved to `csl-atlas` (see `docs/BOUNDARY_RULES.md`).
- Citation DOI minted: [10.5281/zenodo.15834721](https://doi.org/10.5281/zenodo.15834721) (in CITATION.cff). Contributor ORCIDs are not yet registered.

[Unreleased]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.6.0...HEAD
[1.7.2]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.7.1...v1.7.2
[1.7.1]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.7.0...v1.7.1
[1.7.0]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.5.0...v1.6.0
[1.4.0]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.3.0...v1.4.0
[1.1.0]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/sanskrit-lexicon/csl-observatory/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/sanskrit-lexicon/csl-observatory/releases/tag/v0.1.0

_Dr. Mārcis Gasūns_
