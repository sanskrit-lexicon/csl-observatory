# CDSL Observatory: Five-Year Roadmap, 2027–2031

_Created: 30-05-2026 · Last updated: 27-12-2026_

**Period:** 1 January 2027 to 31 December 2031.
**Replaces:** the one-year plan for June 2026 to June 2027, now in
[`archive/ROADMAP_2026_2027.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/archive/ROADMAP_2026_2027.md).
**Task-level detail:** [`OBSERVATORY_ROADMAP.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/OBSERVATORY_ROADMAP.md)
holds the workstream tables for the observatory's own scripts and pages.
**Dictionary code and publishing:** [`ROADMAP_CODE_REDESIGN_2027.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CODE_REDESIGN_2027.md),
a separate plan. Only its first quarter is approved.

## Where we want to be at the end of 2031

`csl-observatory` measures the work of digitising and correcting the Cologne
Sanskrit dictionaries: repositories, issues, commits, contributors and
corrections. Five years from now:

1. **The record is unbroken.** Dated snapshots from 2027 to 2031 exist, land
   without anyone touching them, and can be restored without GitHub.
2. **Someone else can run it.** At least one person other than the lead
   maintainer has done the full refresh and the annual release.
3. **The correction figures say how they were made.** The labels come from scripts
   and language models, and no claim goes further than that supports.
4. **Others use it.** Researchers outside the project have run their own systems
   on the correction benchmark, and the measurements have been tried on a second
   organisation.
5. **There is a decision about what comes next**: continue, slow down, hand over
   or freeze.

One theme per year: **2027 make it trustworthy · 2028 make it survivable · 2029
learn from the record · 2030 make it portable · 2031 conclude and decide.**

The plan is deliberately uneven. 2027 has dated tasks. 2028 has half-year goals.
2029–2031 have outcomes only, and are rewritten at the mid-point review in June
2029.

## Where we start

Figures come from the reports on `main`, which use the snapshot of 16 November
2026 (`csl-obs/org@1.0.0`) unless a row says otherwise. **The targets are
proposals set with this plan**; the December review can change them.

| Measure | Now | End 2027 | End 2029 | End 2031 | Source |
|---|---:|---:|---:|---:|---|
| Age of the data on `main` | 40 days (26-12-2026) | ≤ 14 days | ≤ 14 days | ≤ 14 days | [`data/manifest.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/manifest.json) |
| Dated organisation snapshots kept | 14 (27-12-2026) | ≥ 50 | ≥ 150 | ≥ 250 | [`data/snapshots/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/data/snapshots) |
| Contributors whose name, ORCID and consent status is settled | 1 of 16 | 16 of 16 | all | all | [`contributor_identity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/contributor_identity.md) |
| Core repositories (9) with a second person who has done a release or refresh | not recorded | recorded for all 9 | ≥ 4 | ≥ 7 | [`BUS_FACTOR_ACTION_PLAN.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/BUS_FACTOR_ACTION_PLAN.md) |
| Open issues nobody has ever answered | 230 | ≤ 100 | ≤ 50 | ≤ 50 | [`issue_lifecycle.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/issue_lifecycle.md) |
| Open issues older than two years | 600 | ≤ 550 | ≤ 400 | ≤ 250 | same |
| Issues opened that year with complete labels and milestone | 29% (2026) | ≥ 80% | ≥ 90% | ≥ 90% | [`taxonomy_adoption.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/taxonomy_adoption.md) |
| Outside teams that have entered the correction benchmark | none recorded | open for entries | ≥ 1 | ≥ 3 | [`obst-bench/v1/`](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/obst-bench/v1) |

The nine core repositories are the ones named in the bus-factor plan: `csl-orig`,
`csl-corrections`, `CORRECTIONS`, `cologne-stardict`, `csl-json`, `csl-app`,
`csl-websanlexicon`, `csl-pywork` and `csl-observatory`.

**Why "62 of 77 repositories depend on one person" is not a target.** That figure
([`bus_factor.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/bus_factor.md))
counts all contributions since the beginning, so a new co-maintainer would barely
move it for years. Task 27.12 adds a version over the last 24 months; a target
follows once that has a baseline.

## 2027 — Make it trustworthy

### January to March

| ID | Task | Owner | Done when |
|---|---|---|---|
| **27.1** | **Get the weekly data onto `main` again.** **Repaired 27-12-2026**; open until three Mondays are proven. See the note below. | Agent | The refresh lands three Mondays in a row with no one touching it, and a check turns red when the data on `main` is more than 14 days old. |
| 27.2 | Decide how much history to keep. A full snapshot is now about 10 MB on disk, so one a week to the end of 2031 is roughly 2.6 GB in every checkout. The download stays small: git stores a further week in about 0.04 MB. Proposed: the small `summary.json` every week, the full files once a month. | Agent | The rule is written down and the refresh workflow follows it. |
| 27.3 | Settle contributor identity. One reply with ORCID and consent has been waiting on [#306](https://github.com/sanskrit-lexicon/csl-observatory/issues/306) since 11 November; the 8 December reply date has passed. | MG + agent | Each of the 16 people is recorded as confirmed, declined or not reached, and [#1](https://github.com/sanskrit-lexicon/csl-observatory/issues/1), [#20](https://github.com/sanskrit-lexicon/csl-observatory/issues/20) and #306 are closed. |
| 27.4 | Fix the transliteration fault in the correction data ([#121](https://github.com/sanskrit-lexicon/csl-observatory/issues/121)). **Done 27-12-2026:** the issue counted 113 wrongly read headwords, there were 14,750. [Release 1.1](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/publication/e32-correction-events-release-1.1-2026-12-27/README.md) corrects them. | Agent | The corrected data is a new version and the old one stays citable. |
| 27.5 | Settle what belongs here. **Done 26-12-2026:** the corpus and dictionary-structure pages already published stay, and no new ones are added. The metre study ([#304](https://github.com/sanskrit-lexicon/csl-observatory/issues/304)) was finished in November and stays too; further work on metre goes to [`VisualDCS`](https://github.com/gasyoun/VisualDCS). | MG | The exception is written into the [boundary rules](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/BOUNDARY_RULES.md). |
| 27.6 | Move the site build off Node 20, whose support ended in April 2026, and the one workflow still on Python 3.11 (support ends October 2027). | Agent | All workflows run on supported versions. |

**Note on 27.1.** From 23 November to 27 December the Monday refresh ran green, but
its two pull requests ([#345](https://github.com/sanskrit-lexicon/csl-observatory/pull/345), [#346](https://github.com/sanskrit-lexicon/csl-observatory/pull/346)) never merged.
GitHub holds the checks of a pull request opened by a workflow until a person
approves them, and nobody did. Since 27 December:

- the refresh starts the three required checks itself, reports each result on the
  commit and waits for the merge; if the data does not reach `main`, the run is red.
  Starting the checks was not enough: GitHub does not count a check started that way
  ([`land_refresh_pr.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/land_refresh_pr.py));
- [`data-freshness.yml`](https://github.com/sanskrit-lexicon/csl-observatory/actions/workflows/data-freshness.yml)
  is red every day that the data on `main` is more than 14 days old;
- a snapshot that did not land is carried into the next one, not overwritten. The
  five overwritten since 23 November were recovered;
- everything the required checks compare with the data now moves with it: the quoted
  totals, the identity report and the reference graph. The first two test runs, on
  27 December, had failed on these. A number that only happens to equal a new total no
  longer blocks a refresh; that would have happened about one week in three.

The three Mondays to prove it are 28 December, 4 January and 11 January. With 14
snapshots, the trend test registered in
[`obs_phase3_rigor.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_phase3_rigor.md)
has passed its minimum of 10 and can be run.

### April to June

| ID | Task | Owner | Due | Done when |
|---|---|---|---|---|
| 27.16 | Correct the old and new words of the 2014–2019 correction data ([#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415)). **Done 27-12-2026:** words were misread in 6,644 rows, other text wrongly converted in 14,806, and 415 corrections hidden. [Release 1.3](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/publication/e32-correction-events-release-1.3-2026-12-27/README.md) has the fixes. | Agent | 31-03-2027 | The release has the corrected words and unchanged event ids, and the reports on kinds of change are rerun. |
| 27.7 | First annual release: data, reports, known limits and the commands to reproduce them. Needs 27.1. The deposit must hold the correction table itself, not a Git LFS pointer as the [general DOI](https://doi.org/10.5281/zenodo.21346705) does. A rebuild from the form export must take the corrector names of 580 rows from release 1.3. | MG + agent | 15-04-2027 | A tagged release with a DOI. The same is due every April. |
| 27.8 | Bring the [error-typology paper](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/paper-obs-t-error-typology.md) into line with the decision that no person labels the samples. It already says its labels are model-made. Still to change: the "0.0 % entry-level error rate" in §4.6, and the human reviews it promises in §4.6, §8 and the closing note. Its figures are also those of release 1.0 of the data and have to be brought to the current release. The file is over the size limit for commits, so it has to be split first. | Agent, then MG signs | 30-04-2027 | The paper claims no true error rate and promises no human labelling. |
| 27.9 | Freeze a package for paper reviewers: exact data, scripts, reports and instructions. | MG + agent | 15-06-2027 | A reviewer can reproduce every number from the package alone. |
| 27.10 | Ask Cologne once for access to the server, needed to rehearse the modernised [refresh script](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/REFRESH_SCRIPT_MODERNIZATION_PLAN.md). The [code redesign plan](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CODE_REDESIGN_2027.md) needs an answer from the same people by 31-01-2027, so one request should cover both. | MG | 30-06-2027 | The rehearsal has run, or there is no access by the due date and the task closes. The observatory then reports only the date of the public build. |

### July to December

| ID | Task | Owner | Done when |
|---|---|---|---|
| 27.11 | One definition for each count. Two pipelines disagree today: 89 or 77 repositories, 66 or 16 human contributors ([why](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/snapshot_divergence.md)). | Agent | One pipeline feeds the front page and the reports. The change of method is marked in every time series. |
| 27.12 | Count people, AI agents and bots separately, and add the 24-month version of the dependency figure. In the October count, 77% of all pull requests carried agent markers, so raw activity no longer shows how many people are at work ([`agent_lane.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/agent_lane.md)). | Agent | Every activity chart shows the three groups. |
| 27.13 | Answer or close the unanswered issues, and restore labelling of new ones. Complete labelling fell from 92% of issues opened in 2025 to 29% in 2026. | MG + agent | The two end-of-2027 targets above are met. |
| 27.14 | Fill the holes in the workflow report, where 44 rows carry fetch warnings ([`workflow_health.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/workflow_health.md)). | Agent | No row is "unknown" for lack of a successful fetch. |
| 27.15 | Submit the papers whose data is settled, starting with the pair for the *Indo-Iranian Journal* ([#2](https://github.com/sanskrit-lexicon/csl-observatory/issues/2)). The error-typology paper waits for 27.8. | MG | At least two are submitted. |

## 2028 — Make it survivable

| ID | Goal | By | Done when |
|---|---|---|---|
| 28.1 | A second person runs the observatory. They are found by an open call to existing contributors in January. | June | Someone other than the lead maintainer completes a refresh and the April release using only the [continuity packet](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/MAINTAINER_CONTINUITY_PACKET.md). Every question they had to ask is answered in it afterwards. |
| 28.2 | Each core repository has a named second person or a written acceptance of the risk. | June | All nine are listed in the bus-factor plan with a date. |
| 28.3 | A copy outside GitHub. | June | Repositories, issues and releases are archived elsewhere on a schedule, and one restore has been tested. |
| 28.4 | Decide the future of the site software. Observable Framework has had one release since April 2025. | June | It is kept with a reason, or replaced. Either way, every chart's data stays downloadable without it. |
| 28.5 | Move off Python 3.12 before its support ends in October. | September | All workflows run on a supported version. |
| 28.6 | Re-estimate how many errors remain in each dictionary. There are no human labels to test it against. | December | The [estimate](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md) carries a range that covers its assumptions, or is withdrawn for dictionaries where it cannot. |
| 28.7 | Second version of the correction benchmark. Its test part is checked by people only if outside researchers offer to do it; otherwise it says the labels are machine-made. | December | Published with a DOI and entry instructions, and announced to researchers. |

## 2029 — Learn from the record

- **Three years of trends.** Say plainly which efforts changed anything: licences,
  issue labels, the backlog work, AI agents. Publish the ones that did not.
- **Did the AI-assisted corrections hold?** Compare how often corrections made by
  agents and by people had to be corrected again.
- **A third period of corrections** (2026–2029) for the estimate of remaining
  errors, which now rests on two.
- **First outside entry** in the benchmark. If there is none by December, ask the
  researchers approached why, and decide whether to keep maintaining it.
- **Mid-point review by 30 June 2029.** Compare the table above with reality and
  rewrite 2030 and 2031.

## 2030 — Make it portable

- **A reusable package** of the measurements that are not specific to Cologne:
  repository health, dependency on individuals, issue life, agent share.
- **One trial elsewhere**: another public digital-dictionary or text project, with
  its maintainers' agreement and public repository data only.
- **A joint data release** of both organisations, showing which findings are
  peculiar to Cologne.

## 2031 — Conclude and decide

- **Five-year report**: what was measured, what changed, what the measuring cost,
  and which numbers people used.
- **Decision by 30 June 2031**: continue as now, reduce to a quarterly refresh,
  hand over, or freeze. Freezing is a respectable outcome if the archive is sound.
- **Final archive** of all data and code, whatever the decision.
- **The next plan, or a closing note**, by 31 December 2031.

## Every year

| When | What |
|---|---|
| Every week | The refresh lands by itself. A failure is fixed before new work starts. |
| Last Friday of the month | [Maintainer review](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/MAINTAINER_REVIEW_CHECKLIST.md): update the statuses in this file. |
| 15 April | Annual release. |
| June | Check the end of support for Python, Node and the site software over the next 18 months. |
| December | Review this plan: fill in the year's actual figures and give the next year dated tasks. |

## Decisions taken

All four were taken by MG on 26-12-2026. None is open.

| Question | Decision | Task |
|---|---|---|
| Who labels the 400-row error sample, and who is the second annotator? | Nobody. The papers say the labels were made by models and not checked by people, and claims about true error rates are removed. | 27.8 |
| Do the corpus and dictionary-structure pages stay here? | Yes, but no new ones are added. | 27.5 |
| How is Cologne server access handled? | One request. Without access by 30-06-2027 the task closes. | 27.10 |
| Who is the second operator? | An open call to existing contributors in January 2028. | 28.1 |

## What could break the plan

| Risk | Early sign | Response |
|---|---|---|
| The lead maintainer is unavailable. All 652 recorded contributions to this repository are by one person. | Two monthly reviews missed in a row. | 28.1 and 28.3 move ahead of everything else. |
| Agents produce more than people can review. | Unanswered issues rise two months running. | Pause new agent work until the count falls. |
| The Cologne site moves or closes. | The public build is more than 12 months old, or the university gives notice. | Bring 28.3 forward and extend it to the published dictionary data. |
| GitHub changes its limits or terms. | Two refreshes in a row fail on limits. | Refresh monthly, and work from the outside copy. |
| Reviewers do not accept labels made only by models. | A review asks for human validation. | Reopen the labelling decision. The 400-row sample stays frozen and ready to use. |

## Not in this plan

Research on the dictionaries themselves
([`csl-atlas`](https://github.com/sanskrit-lexicon/csl-atlas)), TEI and OntoLex
exports ([`csl-standards`](https://github.com/sanskrit-lexicon/csl-standards)),
corpus studies ([`VisualDCS`](https://github.com/gasyoun/VisualDCS)), statistics on
website visitors, and any ranking of individual contributors.

## Carried over from the 2026–27 plan

| Old row | Now |
|---|---|
| SC1, contributor identity | 27.3 |
| RH3, archive `temp_corrections_ap90` and `temp_corrections_mw` | Still waiting for the owner of the last open issue in each. Checked at the monthly review; not forced. |
| AR1, refresh script rehearsal | 27.10 |
| AR3, scheduled refresh ([#12](https://github.com/sanskrit-lexicon/csl-observatory/issues/12)) | 27.1 |
| AR5, reproducible outputs | Standing practice, enforced by the checks on `main` |
| PR1 (due 31-01-2027) and E5 (due 15-04-2027), two dates for the same annual release | 27.7, one release, 15 April |
| PR4, "where to help" page | Done: [`CONTRIBUTOR_ENTRY_PATH.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/CONTRIBUTOR_ENTRY_PATH.md) |
| OT1, correction data checks stay green | Standing practice, `scripts/obs_t_regression.py` |
| OT2, human validation samples | Dropped on 26-12-2026; see "Decisions taken" and 27.8 |
| OT3 and OT4, paper package and reviewer artefact | 27.9 and 27.15 |
| Parking lot: reusable report package, comparison with other projects | 2030 |

RH1, RH2, RH4–RH7, SC2–SC6, AR2, AR4, PR2, PR3 and PR5 are done; the archived plan
has the evidence. The December 2026 tranche, including the paused contributor-linkage
run, stays in
[`ROADMAP_CSL_OBSERVATORY_2026-12.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CSL_OBSERVATORY_2026-12.md).

_Dr. Mārcis Gasūns_
