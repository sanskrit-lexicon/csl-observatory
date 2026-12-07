_Created: 07-05-2026 · Last updated: 05-09-2026_

# Contributing to csl-observatory


> Inherits the [Sanskrit Lexicon org-wide contribution standard](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CONTRIBUTING.md). This file documents anything **repo-specific** on top of it.

The csl-observatory is the **GitHub/org measurement layer** for the Cologne Digital Sanskrit Lexicon (CDSL) project. We welcome contributions from Sanskritists, software engineers, lexicographers, digital humanists, and historians of linguistics when the work starts from repositories, issues, pull requests, commits, contributors, workflows, or organization-level maintenance evidence.

New contributors should start with
[`docs/CONTRIBUTOR_ENTRY_PATH.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CONTRIBUTOR_ENTRY_PATH.md), which lists
safe setup steps, first-task areas, taxonomy labels, review expectations, and
where not to work without maintainer approval.

## Three ways to contribute

### 1. Specific open roles

The observatory has standing positions for collaborators with focused expertise. Open an issue tagged `role-application` if you want to take any of these on:

| Role | What you'd do | Skill / time |
|---|---|---|
| **Repository auditor** | Check organization-level repository metadata, README quality, license/citation presence, and stale workflow signals. | GitHub familiarity; 1-2 hours per batch |
| **Issue taxonomy reviewer** | Review issue and PR classifications against the Cologne runbooks; flag ambiguous or misclassified work. | CDSL workflow context; 30-60 min per review |
| **Contributor-identity curator** | Help consolidate split contributor identities across GitHub, CITATION.cff, and historical naming variants. | Careful metadata review; ad-hoc |
| **Dashboard developer** | Improve the Observable Framework observatory site for repo, contributor, workflow, and community metrics. | JS/D3/Plot; ad-hoc |
| **Observatory report co-author** | Co-author reports about GitHub/org evidence for digitisation work, community correction, and repository maintenance. | Academic experience; time depends on the report |

### 2. General contributions

If you don't fit a specific role but want to help:

- **Open issues** for bugs, factual errors in the dashboard, missing data sources, or methodology suggestions
- **Submit pull requests** for any of the above
- **Comment on existing issues** with corrections, examples, or domain context
- **Cite our data** in your work — the public CSV/Parquet exports under `/data/` are CC-BY-SA-4.0 licensed; please credit and link the snapshot date

### 3. Acknowledgement and authorship policy

Contributions are credited transparently:

| Contribution level | Credit |
|---|---|
| ≤2 commits / annotations / minor PRs | Listed in `data/people.yaml` and the dashboard's **Community** page |
| ≥3 commits / a non-trivial component / non-trivial annotation batch (≥50 cells) | Named in the relevant observatory report's **Acknowledgements** |
| Substantial intellectual contribution to a report's methodology, framing, or content | **Co-authorship** on that report, with ORCID and affiliation |
| Lead role on a GitHub/org measurement section or focused study | First co-authorship on the resulting report or section |

The line between "contribution" and "co-authorship" is a judgment call by the project lead (M. Gasūns) in consultation with the other named maintainers. We err on the side of crediting people; if you've done substantial work, ask.

## Process

### For data corrections / methodology fixes

1. Open an issue describing the error or improvement
2. Wait for triage (typically <1 week)
3. Submit a PR if you have a fix; we'll review

### For new analyses or charts

1. Open an issue with the proposal (one paragraph: what you'd like to compute, what chart, what insight)
2. Discuss in the issue thread
3. If accepted: implement as a script in `observatory/`, add data files to `data/`, add a page or chart to `observatory/site/src/`
4. Submit PR; reviewer (M. Gasūns or designated maintainer) merges

### For AI-assisted or automated work

Follow [`docs/AI_CONTRIBUTION_POLICY.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/AI_CONTRIBUTION_POLICY.md).
In short: keep AI-assisted work auditable but low-noise. Dictionary repos should
use ordinary project commit conventions without AI co-author trailers; tooling
and infrastructure repos may use the existing AI co-author convention. Prefer
editing existing issue comments over adding new bot comments, and reference an
issue for changes to shared pipeline code.

### For observatory-report co-authorship interest

1. Email M. Gasūns directly (gasyoun@gmail.com) with a brief paragraph about what you'd want to contribute
2. Or open an issue tagged `report-coauthor-interest`
3. We'll discuss scope, timing, division of labor

## Coding standard and checks

The pipeline is stdlib-only Python 3.12; the dashboard is Observable Framework
(Node ≥ 20). Run these before opening a pull request — they are exactly what CI
runs:

```sh
pip install -r requirements-dev.txt
pre-commit run --all-files            # yaml, eof, trailing whitespace, merge conflicts, line endings, ruff E9,F63,F7,F8
python scripts/ruff_baseline_gate.py  # fails when the live ruff count exceeds .ruff-baseline
python -m pytest tests/ -v            # smoke, fixture, gate-regression and headline-claim modules
```

- **Style.** ruff is the authority. The pre-commit hook selects `E9,F63,F7,F8`;
  the full-repository count is pinned in `.ruff-baseline` and documented in
  [`docs/RUFF_BASELINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/RUFF_BASELINE.md).
  A fix that lowers the count re-pins the baseline in the **same commit**
  (`ruff_baseline_gate.py --refresh`), and a bump of the pinned ruff version
  moves the baseline in that commit too — never one without the other.
- **Undefined names.** `.github/workflows/f821-gate.yml` runs
  `ruff --select F821` on every pull request and push, on its own pinned ruff
  version, independent of this repository's lint scope.
- **Tests come with the change.** Any fix that closes a defect class, and any
  change that publishes a number, ships a test that re-derives it. See
  `tests/test_bughunt_19_10_fix_lane.py` and `tests/test_headline_claims.py`
  for the shape; one module per defect class in `tests/`.
- **Published numbers re-derive offline.** A chart's source CSV is committed and
  a chart may not read the network at build time.
- **Interface changes update the interface page.** If you add, rename or retire a
  command-line flag, update
  [`docs/CLI_INTERFACE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CLI_INTERFACE.md)
  in the same pull request.

Commit messages use `<type>(<scope>): <summary>` and reference the issue or
handoff ID.

## What we DON'T accept

- Contributions that misrepresent the state of CDSL or any individual dictionary
- Removal of contributor credits without their consent
- Changes to license terms (CC-BY-SA-4.0 for data, GPL-3.0 for code) without organisational approval
- Speculation presented as empirical fact (mark hypotheses clearly)

## Data and code licenses

- **Data** (CSV, Parquet, JSON, snapshots): **CC-BY-SA-4.0**
- **Code** (Python, JS, scripts): **GPL-3.0**
- **Reports or papers** (drafts and published versions): **CC-BY-4.0** unless the publishing venue requires otherwise

## Reproducibility & archival policy

Every published analysis is reproducible from public artifacts:

- Source data: GitHub API (live) + monthly snapshots in `observatory/snapshots/`
- Transformer code: `observatory/transform.py` and related scripts
- Analysis code: in `observatory/` (one script per major output)
- Data exports: in `data/` (CSV + Parquet)
- Annual snapshots will be deposited to **Zenodo** with DOI mint (auto via GitHub-Zenodo integration on release tags)
- Code preserved at **Software Heritage** (auto-saved via SWH's GitHub crawler)
- Formal reports or papers may receive **Crossref DOIs** at publication

## Code of Conduct

Adheres to the [Contributor Covenant 2.1](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/CODE_OF_CONDUCT.md). Be respectful, inclusive, and professional. The CDSL community spans many countries, languages, and academic traditions; treat that diversity as a strength.

## Recognising existing contributors

Major credit to the foundational CDSL maintainers and contributors whose work this observatory is built on:
- **Jim Funderburk** (funderburkjim) — the project's longest-serving engineer
- **Dr Dhaval Patel** (drdhaval2785) — author of the headword normalisation framework + many tools
- **Mārcis Gasūns** (gasyoun) — project lead
- All named contributors in [`data/people.yaml`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/people.yaml)

---

For full project plans, see:
- [`docs/OBSERVATORY_DESIGN.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/OBSERVATORY_DESIGN.md) — overall architecture
- [`docs/OBSERVATORY_ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/OBSERVATORY_ROADMAP.md) — GitHub/org measurement roadmap
- [`docs/PAPER_1_OUTLINE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/PAPER_1_OUTLINE.md) — boundary-safe observatory report outline

Dictionary-structure plans now live in `csl-atlas`; standards/export work lives
in `csl-standards`; DCS/corpus work lives in `VisualDCS` or a future
grammar/corpus repository.

Welcome aboard.

_Dr. Mārcis Gasūns_
