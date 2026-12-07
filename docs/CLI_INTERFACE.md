_Created: 07-12-2026 · Last updated: 07-12-2026_

# CLI and data interface

This is the reference for the external interface of the observatory: every
documented command, what it takes, and what it writes. It answers the OpenSSF
Best Practices criterion `documentation_interface`
(<https://www.bestpractices.dev/en/projects/16942/passing>) and is the map to
read before writing against any generated file.

Two rules apply to everything below:

- **The pipeline is stdlib-only.** `observatory/*.py` and `scripts/*.py` run on
  a plain CPython 3.12 with no third-party imports, with the single documented
  exception in `scripts/requirements-validation.txt`. `requirements-dev.txt`
  is CI/dev only (pytest, ruff, matplotlib, pillow, GitPython,
  indic-transliteration, the org `sanskrit-util` package).
- **Live phases talk to GitHub through the authenticated `gh` CLI**, not through
  a token in the environment (`scripts/_gh.py` wraps `gh api` with an on-disk
  cache and bounded retry). Offline phases read what is already committed.

## 1. Refresh pipeline — `scripts/refresh_observatory.py`

The one command that regenerates every published number and rebuilds the site.
Run it from the repository root.

| Flag | Effect |
|---|---|
| `--list-phases` | Print the phase names and exit (no writes) |
| `--dry-run` | Print the phases that would run, without running them |
| `--check-only` | Read-only checks plus the site build (what CI/`G17` re-verifies) |
| `--phase NAME` | Run one named phase; repeatable |
| `--stop-after NAME` | Stop once the named phase has run |
| `--keep-going` | Continue after a failed phase instead of stopping |
| `--offline-metadata` | Write `repo_metadata.csv` in placeholder/unknown mode (no network) |
| `--offline-workflows` | Write `workflow_health.csv` without live-only workflow detail |
| `--skip-site-build` | Skip `npm run build` |
| `--manifest PATH` | JSON manifest (default `reports/refresh_observatory_manifest.json`) |
| `--summary PATH` | Markdown summary (default `reports/refresh_observatory_summary.md`) |

Phases, in order (`--list-phases`, verified 07-12-2026):
`bus-factor`, `repo-health`, `taxonomy-adoption`, `velocity-timeline`,
`contributor-identity`, `repo-metadata`, `workflow-health`, `data-index`,
`repo-metadata-check`, `workflow-health-check`, `data-index-check`,
`repo-health-regression`, `obs-t-regression`, `site-visualization-smoke`,
`site-build`.

Example — the read-only re-verification that must stay green:

```sh
python scripts/refresh_observatory.py --check-only
```

## 2. Data acquisition — `observatory/fetch.py`

Writes raw GitHub snapshots for one month, one directory per topic, under
`observatory/snapshots/YYYY-MM/`. This is the only phase that mutates the raw
layer.

| Flag | Effect |
|---|---|
| `--repos LIST` | Comma-separated repository list (default: the whole org) |
| `--since DATE` | Earliest date, `YYYY-MM-DD` (default `2014-01-01`) |
| `--skip-existing` | Keep already-fetched topics instead of overwriting them |

Requires an authenticated `gh` CLI (`gh auth status`) with organisation read
access.

```sh
python observatory/fetch.py --repos csl-orig,pw --since 2014-01-01
```

## 3. Transformation — `observatory/transform.py`

Reads the newest `observatory/snapshots/YYYY-MM/` and writes the analysis layer
to `data/`: one CSV per dataset plus `data/manifest.json` (dataset name, row
count, source snapshot). No flags; the snapshot month is taken from the clock,
so a re-run in a later month with no new snapshot fails loudly rather than
silently mixing months.

```sh
python observatory/transform.py
```

Sibling modules, each also flagless and run from the repository root:
`observatory/build_people.py` (contributor identity resolution),
`observatory/enrich_citations.py` (citation sweep enrichment),
`observatory/contributor_specialisation.py` (per-contributor specialisation
scores). All three write into `data/`.

## 4. Coverage audit — `observatory/check_coverage.py`

Non-zero exit when the snapshot is missing datasets or a file is under the size
floor — the gate that stops a partial snapshot from being published.

| Flag | Effect |
|---|---|
| `--snapshot YYYY-MM` | Snapshot month to audit (default: current month) |
| `--min-size-kb N` | Repositories at or above this size (KB) that show zero commits fail the run (default `1000`, i.e. 1 MB) |

```sh
python observatory/check_coverage.py --snapshot 2026-12 --min-size-kb 1
```

## 5. Gates

| Command | Gate |
|---|---|
| `python -m pytest tests/ -v` | Test suite (smoke, fixture, gate-regression, headline-claim modules) |
| `python scripts/ruff_baseline_gate.py` | Fails when the live ruff count exceeds `.ruff-baseline`; `--refresh` re-pins it downward in the same commit as the fix |
| `python scripts/agent_lane.py --selftest` | Self-test of the agent-lane attribution rule and metric arithmetic on fixtures |
| `python scripts/agent_lane.py --check` | Re-derives every published agent-lane number from the committed `pulls.csv` snapshot |
| `python -m ruff check --select F821 .` | Undefined-name gate, pinned ruff version (`.github/workflows/f821-gate.yml`) |

## 6. Published outputs

| Path | Content | Consumer |
|---|---|---|
| `observatory/snapshots/YYYY-MM/<topic>/` | Raw GitHub JSON per topic, written by `fetch.py` | `transform.py` |
| `data/*.csv`, `data/*.json` | Analysis layer, one file per dataset, plus `data/manifest.json` | reports, downstream scripts |
| `observatory/site/src/data/*.csv` | The datasets the dashboard reads, one CSV per chart | Observable Framework site |
| `observatory/site/dist/` | Built static site | GitHub Pages via `deploy.yml` |
| `reports/refresh_observatory_manifest.json`, `reports/refresh_observatory_summary.md` | What ran, what it wrote, what failed | operators, CI |

Every chart's source CSV is committed, so a published figure can be re-derived
offline without network access — the rule that the headline-claims gate
(`tests/test_headline_claims.py`) enforces.

## 7. Site

```sh
cd observatory/site
npm ci
npm run build     # observable build + scripts/postbuild.mjs
npm run dev       # local preview
```

Node ≥ 20 (`observatory/site/package.json` `engines`). `deploy.yml` publishes
`dist/` to GitHub Pages on every push to `main`.
