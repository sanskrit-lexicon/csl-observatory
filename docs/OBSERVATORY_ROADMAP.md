# csl-observatory Implementation Roadmap

_Created: 16-05-2026 · Last updated: 27-12-2026_

> **Truth-pass 24-09-2026** (OxAlpha, GLM 5.3 Flash `opencode/z-ai/glm-5.3-flash`, [H5360](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H5360-OxAlpha_csl-observatory_rm-verdict-observatory-roadmap_24.09.26.md)). **Verdict: REFRESH — the file stays alive, not archived.** Read end to end against repo state: Workstreams A/B/D/E tables are shipped or carried by standing scripts (A1/A2 closed by H1877 PR #132 and H1540; B1–B4, D1/D2/D5, E1–E3/E6 verified on disk); Workstream G is fully shipped (G1–G6 on 2026-07-03, H089–H092; G3 extended by H1477; G6 extension by H1478, PR #128). Live residue is exactly: one ungated agent item (A3 `consent` field — the only unminted prose work, so the verdict is refresh, not archive), five human gates (C1/A3 ORCID+consent fill · D3 Cologne credential · D4 Actions secrets/PAT · F2 annotation · G5 `/story` text-read), and three dated future triggers (E5 2027-04-15 · F2 2027-04-30 · F3 2027-06-15) — all rewritten as gated checkboxes in [What is left](#what-is-left-truth-pass-24-09-2026-h5360) below. E4 is already covered by the C3 page ([CONTRIBUTOR_ENTRY_PATH.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CONTRIBUTOR_ENTRY_PATH.md)). Each human gate carries a dated GTD row in [Uprava/GTD_NEXT_ACTIONS.md](https://github.com/gasyoun/Uprava/blob/main/GTD_NEXT_ACTIONS.md); the item-by-item unminted-prose table lives in the H5360 PR body.

Horizon: 2026-06 to 2027-06. Goals and dates for 2027–2031 are in
[`ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP.md), which wins if the two files disagree.
Primary audience: maintainer. Secondary audiences, added later in the year:
future contributors and paper/release reviewers.
Phase-2 audience decision (MG, 2026-07-03): scholars first, some of whom may
become future contributors — no funder-facing work. See Workstream G.

This document is the implementation plan for the observatory itself. The
maintainer-facing priority order lives in [`ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP.md).

## Boundary Rule

Every active observatory item must start from repository, issue, pull request,
commit, contributor, workflow, project-board, repository metadata, release, or
organization-maintenance evidence.

Do not move dictionary structure, TEI/OntoLex, DCS/corpus, lookup analytics, or
broad publication planning back into this roadmap. Link to sibling projects or
archived docs instead.

## Current Evidence Base

| Finding | Current signal | Source |
|---|---|---|
| Repository health | *(historical vintage `csl-obs/org@hist-2026-06-17`)* 41/76 repos have no license; 21 have unrecognized license files; 46 default to `master`; 6 cleanup candidates remain live. The current, independently reproducible figures differ — see `reports/repo_health.md` and `reports/snapshot_divergence.md`. | `reports/repo_health.md` |
| Sustainability | *(historical vintage `csl-obs/org@hist-2026-07-18`)* 67/76 repos have bus factor 1; core trio accounts for 98.0% of contributions; SC3 has an action plan. Current figures: `reports/bus_factor.md`. | `reports/bus_factor.md`, `docs/BUS_FACTOR_ACTION_PLAN.md` |
| Contributor identity | 0 registered ORCIDs in the contributor map; 7 confirmed names need ORCIDs; 9 identities need triage. | `reports/contributor_identity.md` |
| Issue taxonomy | Taxonomy is useful but still needs rollout/maintenance across repos and Org Project #9. | `reports/taxonomy_adoption.md`, `docs/RUNBOOK_NOTES.md` |
| Workflow reliability | 28/76 active repos have workflows; 11 have scheduled workflows; 13 have artifact/deploy/refresh workflows; 18 have Dependabot; 8 have CodeQL; 1 has releases. | `reports/workflow_health.md`, `/workflow-health` |
| Maintainer dashboards | Seven operational pages now provide the control surface for repo risk, B3 metadata, workflow health, taxonomy triage, continuity, and OBS-T maintenance. | `/ops-command`, `/repository-risk`, `/metadata-readiness`, `/workflow-health`, `/taxonomy-triage`, `/community-continuity`, `/obs-t-maintenance` |
| OBS-T | Post-review corpus is rebuilt and regression-gated; it should not drive the next roadmap phase. | `reports/obs_t_*.md`, `scripts/obs_t_regression.py` |

## Workstream A: Snapshot And Data Backbone

Goal: make every observatory report refresh from reproducible, dated snapshots.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| A1 | Repository inventory with type, archival state, default branch, license, metadata, and cleanup flags. | Codex | done | 2026-07-15 | `repos.csv` and `repo_health.md` regenerate without manual edits; cleanup candidates are explicit. Confirmed against `reports/repo_health.md` (script-generated, 2026-07-28): headline table exposes an explicit "Live cleanup candidates" count (2) and full license/branch/description flags; no manual edits involved. |
| A2 | Issue/PR/project snapshot refresh command. | Codex | done | 2026-08-15 | One command refreshes issues, PRs, labels, milestones, and project-board fields with rate-limit notes. |
| A3 | Contributor and identity snapshot refresh. | Codex | mostly done | 2026-09-15 | Contributor reports regenerate from `contributors_map.json` and flag missing consent/ORCID fields. `scripts/contributor_identity.py` already regenerates `reports/contributor_identity.md` + `contributor_identity.csv` from `contributors_map.json`, flagging `needs-orcid`/`needs-name-and-orcid` per contributor. Remaining gap: no `consent` field exists yet in the map/script, and filling real ORCIDs is a human-gated step (only Gasūns' ORCID is registered so far) — not fully done until those two land. |
| A4 | Workflow/release metadata snapshot. | Codex | done | 2026-06-13 | `repo_metadata.csv` and `workflow_health.csv` expose workflow/release/dependabot/codeql status for active repos. |
| A5 | Snapshot manifest. | Codex | active | 2026-12-15 | `scripts/refresh_observatory.py` writes JSON and Markdown refresh summaries; extend coverage as live snapshot automation expands. |

## Workstream B: Repository Health Dashboard

Goal: turn repo health into a maintainable cleanup queue, not just a report.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| B1 | License backlog dashboard. | Codex | done | 2026-07-31 | Repo Health page separates no-license, unrecognized-license, and recognized-SPDX repos with linked issues/decisions. |
| B2 | Cleanup-candidate dashboard. | Codex | done | 2026-07-31 | Repo Health page lists `temp_*`, `test_*`, and legacy repos with archive/retain blockers. |
| B3 | Metadata completeness dashboard. | Codex | done | 2026-06-13 | Repo Metadata page, cached live fetcher, and complete live `repo_metadata.csv` exist with 76 rows, 0 fetch warnings, and 0 unknown live fields. |
| B4 | Repository health regression check. | Codex | done | 2026-09-15 | `scripts/repo_health_regression.py` fails when generated health schema/report columns drift unexpectedly. |

## Workstream C: Sustainability And Contributor Metrics

Goal: measure continuity risk and make it actionable for the maintainer.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| C1 | Maintainer identity update loop. | MG | scheduled | 2026-09-15 | `contributors_map.json` has reviewed names/ORCIDs where possible; unknowns are explicitly marked. |
| C2 | Bus-factor action table. | Codex | done | 2026-10-15 | `docs/BUS_FACTOR_ACTION_PLAN.md` links each high-risk class to mitigation: runbook, owner backup, automation, or accepted risk. |
| C3 | Onboarding surface. | MG + Codex | done | 2026-11-15 | A contributor-facing page lists safe tasks, setup, labels, review expectations, and AI contribution policy. |
| C4 | Maintainer review packet. | Codex | done | 2026-06-13 | Monthly checklist exists and the live maintainer dashboards summarize repo health, B3 metadata, bus factor, open taxonomy work, and next actions. |

## Workstream D: Workflow And Refresh Reliability

Goal: reduce single-machine and single-maintainer operational risk.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| D1 | Local workspace checker. | Codex | done | 2026-09-30 | Script verifies sibling repos, history depth, clean/dirty state, and required paths. |
| D2 | Refresh script modernization plan. | Codex | done | 2026-10-15 | `docs/REFRESH_SCRIPT_MODERNIZATION_PLAN.md` covers Python 3, parameters, dry-run, manifests, and dependencies. |
| D3 | Refresh script implementation. | Codex | scheduled | 2026-10-31 | Modernized script runs outside the Cologne server assumptions or documents remaining blockers. |
| D4 | Monthly refresh automation. | Codex | active | 2026-11-30 | Reports and site data can be refreshed locally with one command and a generated summary; scheduled workflow/credential hardening remains. |
| D5 | Workflow health report. | Codex | done | 2026-06-13 | `reports/workflow_health.md` and `/workflow-health` show CI, scheduled, release, artifact-refresh/deploy, Dependabot, CodeQL, and row-level fetch-warning state. |

## Workstream E: Public Site And Release Surfaces

Goal: make the observatory useful to the maintainer first, then understandable to
contributors and reviewers.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| E1 | Dashboard information architecture refresh. | Codex | done | 2026-06-13 | Pages mirror the active maintainer findings: operations, repository risk, metadata readiness, workflow health, taxonomy triage, community continuity, and OBS-T maintenance light. |
| E2 | Downloadable data index. | Codex | done | 2026-06-13 | `scripts/data_index.py` and `/data` list every public CSV/JSON with description, source script, generated date, caveat, and download link. |
| E3 | Reviewer reproducibility page. | MG + Codex | done | 2026-06-13 | `docs/REVIEWER_REPRODUCIBILITY.md` and `/reproducibility` document report refresh, credentials, dashboard build, OBS-T checks, human-gated steps, and citation inputs. |
| E4 | Contributor guide page. | MG + Codex | scheduled | 2027-03-31 | Future contributors see setup, safe issues, taxonomy, AI policy, and boundaries. |
| E5 | Annual snapshot release. | MG + Codex | scheduled | 2027-04-15 | Tag/release includes generated reports, data snapshot, manifest, and known caveats. |
| E6 | Site SEO + discoverability foundation. | Codex | done | 2026-06-30 | `observablehq.config.js` injects a per-page `<head>` (canonical, meta description, Open Graph, Twitter `summary_large_image`) for origin `https://sanskrit-lexicon.github.io/csl-observatory/`. Distinct per-page descriptions via a `PAGE_DESCRIPTIONS` route map (Framework drops non-whitelisted front-matter keys). 1200×630 social card (`scripts/make_social_card.py`), `sitemap.xml` (`scripts/make_sitemap.py`), and `robots.txt` emitted into `dist/` by `scripts/postbuild.mjs` (npm `postbuild`). Build clean (19 pages, 58 links); tags + statics verified in `dist/`. |

## Workstream F: OBS-T Maintenance And Paper Package

Goal: keep OBS-T healthy, but do not let it displace repository-health and
sustainability work.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| F1 | Keep OBS-T regression green. | Codex | active | ongoing | `scripts/obs_t_regression.py` passes after refreshes. |
| F2 | Human validation samples. | MG | dropped 26-12-2026: nobody labels them | — | Gold/error samples are made, annotated, scored, or explicitly deferred. |
| F3 | Paper reviewer artifact. | MG + Codex | scheduled | 2027-06-15 | Frozen corpus, reports, datasheet, license, and reproduction instructions are ready. |

The completed OBS-T post-review implementation tracker is archived at
[`archive/OBS_T_FIX_PLAN_2026-06-12.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/archive/OBS_T_FIX_PLAN_2026-06-12.md).

## Workstream G: Phase-2 Research Tracks (2026-07-03 Rethink)

Goal: open genuinely new measurement axes beyond retrospective-descriptive
audit. MG decisions (2026-07-03): audience = scholars (→ future contributors);
measurement priority = lifecycle ≈ predictive/risk > external impact > network;
visual forms = all four (networks, calendar/small-multiples, survival/Sankey,
narrative story page); mode = **active monitor**, not passive dashboard.

| ID | Deliverable | Owner | Status | Target | Acceptance |
|---|---|---|---|---|---|
| G1 | Issue lifecycle & responsiveness track. | Codex | **shipped 2026-07-03** | 2026-07-31 | Commit `869c313`: [`scripts/issue_lifecycle.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/issue_lifecycle.py) → [`reports/issue_lifecycle.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/issue_lifecycle.md) + 4 CSVs + `/lifecycle` page (survival heatmap, backlog age pyramid, latency band, per-repo dots). Headlines: median close 6 d / p90 349 d; 23% still open at 1 year; 620/913 open issues 4+ years old; 178 silent. Time-to-first-response remains an API-gated extension (no comment timestamps offline). |
| G2 | Active delta monitor. | Codex | **shipped 2026-07-03** | 2026-07-31 | Commit `1fcc41d`: [`scripts/monitor_deltas.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/monitor_deltas.py) compares the fresh snapshot vs HEAD (backlog/silent/stale/repos/contributors/bus-factor/conformance) → [`reports/monitor_digest.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/monitor_digest.md) + Actions run summary; wired into `refresh-observatory.yml` before the refresh commit; alert path tested with a mutated snapshot. |
| G3 | Capture–recapture estimate of errors remaining per dictionary. | Codex + MG | **shipped 2026-07-03** | 2026-09-30 | Commit `acd8687`: [`scripts/error_recapture.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/error_recapture.py) → [`reports/error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md) + `/error-typology` section. Chapman two-occasion (form era vs git era); Chao heterogeneity scenario + sensitivities. Paper scaffolded as **A48** ([`article/A48_error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/article/A48_error_recapture.md)). **Extended 2026-07-27 (H1477, Opus 5 1M `claude-opus-5[1m]`):** the exact-string join was losing real recaptures, so a measured record-linkage ladder now carries it ([`scripts/headword_linkage.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/headword_linkage.py) — false-match rate per level; the edit-distance-1 port measured and **rejected** at 70–98% false links). Estimates move to pw ~67,866 (~16% done) / mw ~60,997 (~11%) / bur ~17,247 (~10%, **off the record-count cap**) / **cae newly estimable** ~40,069 (~5%); record-count denominators now cover all 44 csl-orig v02 dictionaries. Second, independent design shipped: [`scripts/corrector_recapture.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/corrector_recapture.py) → [`reports/corrector_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/corrector_recapture.md) (within-era correctors as capture occasions, Chapman + Chao2), which cross-checks the two-era figures and gives **pwg** its first population estimate (~26,515). A48 readiness 3/5. **Restated 27-12-2026 on release 1.3** (headwords and corrected words, [#121](https://github.com/sanskrit-lexicon/csl-observatory/issues/121), [#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415), [#421](https://github.com/sanskrit-lexicon/csl-observatory/issues/421)): pw ~37,023 (~29% done) / mw ~51,038 (~14%) / bur ~12,505 (~14%) / cae ~30,409 (~8%) / ben newly estimable, capped at 17,310 (~7%). |
| G4 | Contributor–repo network page. | Codex | **shipped 2026-07-03** | 2026-08-31 | Commit `e9de36d`: `/network` — deterministic D3 force map (11 humans × 76 repos — vintage `csl-obs/org@hist-2026-07-03`; 196 edges; bus-factor coloring; **zero repos at bus factor ≥ 3**) + Plot.cell adjacency-matrix accessible view. Cross-repo issue-reference graph stays API-gated (snapshot carries no issue bodies). |
| G5 | Narrative story page. | Codex + MG | **shipped 2026-07-03** | 2026-09-30 | `observatory/site/src/story.md` (`/story`) — one scroll-through 13-year org history with annotated turning points (2014–16 cfr era → 2019 git era → 2021 volume peak → 2025 correction wave → 2026 taxonomy) + the four standing findings woven as narrative turns; every figure computed live from committed CSV/JSON (light-weight `obs_t_timeline.csv`, 42 kB payload). Registered first in nav + `PAGE_DESCRIPTIONS`, linked from home; build clean, sitemap refreshed. **MG text-read gate open** (GTD @DO). |
| G6 | External impact & reach (scholar-framed). | Codex | **shipped 2026-07-03** | 2026-10-31 | [`scripts/external_reach.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/external_reach.py) (API tiers behind `--fetch`, committed JSON cache under `observatory/snapshots/2026-07/external_reach/`, regenerates offline) → [`reports/external_reach.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/external_reach.md) + `external_reach.csv` + new `/reach` page. **Four measured/estimated tiers**, provenance per line: stars/forks (103 stars total, 49/76 zero-star — a finding) · 14-day traffic (**6,923 clones** across the core sample vs 103 stars = the headline) · downstream dependents (10 curated consumers — PyCDSL, Ambuda, DPD, StarDict-Sanskrit, Ashtadhyayi.com … + 17 code-search repos, each URL-cited) · representative citations (5, no completeness claim). Traffic API needed no token — the agent's `gh` session (gasyoun, push) served it directly. **Zenodo tier RESOLVED 2026-08-24**: the genuine OBS-T record was minted 2026-08-16 (concept DOI `10.5281/zenodo.21346705`); the originally recorded DOI `10.5281/zenodo.15834721` had resolved to an unrelated topology preprint — the sweep (`scripts/fix_obs_t_doi.py`) repointed all authoritative files, `ZENODO_RECORD_ID` = 21965649, and the tier now measures OBS-T's own downloads (title/creator verification guard kept on). Build 76 links / smoke 30 plots / catalog 52 files green. **Extension:** systematic Scholar/OpenAlex citation sweep. |

## What is left (truth-pass 24-09-2026, H5360)

Everything above this section is the shipped record; the drain-relevant residue
is exactly these gated checkboxes. Gate syntax: `human:MG` = the named person's
action (each carries a dated row in
[Uprava/GTD_NEXT_ACTIONS.md](https://github.com/gasyoun/Uprava/blob/main/GTD_NEXT_ACTIONS.md));
`until:` = real future trigger; no token = ungated agent work.

- [x] A3 residual (ungated, agent): add a `consent` field to `data/contributors_map.json` and flag it in `scripts/contributor_identity.py` — the A3 acceptance names this gap and it is unminted as of 24-09-2026 (no live handoff carries it; verified 0 `consent` hits in map+script). ✅ 01-10-2026, [PR #241](https://github.com/sanskrit-lexicon/csl-observatory/pull/241): `consent` landed on all 15 non-bot entries of `scripts/contributors_map.json` (the per-person identity map the script and the A3 acceptance actually consume — the checkbox's `data/contributors_map.json` path is the login-alias twin with no per-person fields), `needs-consent` status + `consent` column flagged in `scripts/contributor_identity.py`, outputs regenerated. Values left empty by design — filling them is the C1/A3 human fill below.
- [ ] C1/A3 fill (human:MG): register ORCIDs for the 7 named contributors, identify the 9 unknown logins, record consent values — tracked upstream as [issue #20](https://github.com/sanskrit-lexicon/csl-observatory/issues/20); Gasūns' ORCID already registered → GTD row 24-09-2026.
- [ ] D3 rehearsal (human:MG): grant (or decline) Cologne production-server credential 'C2' for the live-server rehearsal ([REFRESH_SCRIPT_MODERNIZATION_PLAN.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/REFRESH_SCRIPT_MODERNIZATION_PLAN.md) steps 7–9); a decline closes D3 as "blockers documented" → GTD row 24-09-2026.
- [ ] D4 hardening (human:MG): provision GitHub Actions secrets/PAT for `refresh-observatory.yml` (the scheduled-workflow credential hardening D4 names) → GTD row 24-09-2026. **26-12-2026:** the weekly runs succeed, but their pull requests #345 and #346 have waited since 23-11-2026 with none of the required checks started; see task 27.1 in the five-year roadmap.
- [x] F2 samples: dropped on 26-12-2026. Nobody labels them, and the paper says so (27.8 in [`ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP.md)).
- [ ] G5 text-read (human:MG): read the [`/story`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/story.md) page text — gate open since 03-07-2026 → GTD row 24-09-2026.
- [ ] E5 release (until:2027-04-15; task 27.7 in the five-year roadmap, which absorbed the duplicate PR1): annual snapshot release — tag with generated reports, data snapshot, manifest, known caveats.
- [ ] F3 artifact (until:2027-06-15): paper reviewer artifact — frozen corpus, reports, datasheet, license, reproduction instructions.

Not carried forward: E4 (contributor guide page) — its deliverable already
exists as the C3 page [CONTRIBUTOR_ENTRY_PATH.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CONTRIBUTOR_ENTRY_PATH.md)
(setup, safe work, AI policy, boundaries, decisions); A1–A5/B1–B4/C2–C4/D1–D2/D5/E1–E3/E6/G1–G6
are shipped (per-item evidence in the H5360 PR body); F1 is a standing
regression gate (`scripts/obs_t_regression.py`), not a discrete item.

## Review Cadence

- Weekly: update status in `ROADMAP.md` and this file.
- Monthly: use `docs/MAINTAINER_REVIEW_CHECKLIST.md`, rerun core reports, and
  refresh the evidence base.
- Quarterly: decide whether to move scheduled items forward, archive completed
  implementation plans, and update the contributor/reviewer surfaces.

## Out Of Scope But Linked

- Dictionary microstructure and genealogy: `csl-atlas`.
- Standards/export work: `csl-standards`.
- DCS/corpus/grammar: `VisualDCS` or future grammar repo.
- Broad publication planning: archived docs unless a new maintainer decision
  assigns a live home.

## Related documents (awareness weave H1728)

- Agent/ops roadmap (same repo, different job): [AGENT_ROADMAP.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/AGENT_ROADMAP.md)


_Dr. Mārcis Gasūns_
