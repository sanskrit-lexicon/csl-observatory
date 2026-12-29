_Created: 05-06-2026 · Last updated: 29-12-2026_

# Observatory reports

Offline, reproducible analyses of the `sanskrit-lexicon` GitHub organization.
Each finding is produced by a script in [`../scripts/`](../scripts/) over the
committed CSV snapshots in
[`../observatory/site/src/data/`](../observatory/site/src/data/) — no live API
calls — and is mirrored on the [Observable dashboard](https://sanskrit-lexicon.github.io/csl-observatory/).

**Start here:** [`synthesis.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/synthesis.md) ties the four findings into one
picture.

Which snapshot a given surface quotes (live-API pipeline vs offline transform):
[`../docs/SNAPSHOT_AUTHORITY.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/SNAPSHOT_AUTHORITY.md).
The numbers themselves are verified in CI by `scripts/update_headline_numbers.py --check`.

Reviewer reproduction path: [`../docs/REVIEWER_REPRODUCIBILITY.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/REVIEWER_REPRODUCIBILITY.md)
and the dashboard [Reproducibility](https://sanskrit-lexicon.github.io/csl-observatory/reproducibility)
page.

## Findings

| Report | Script | Site page | Headline |
|---|---|---|---|
| [`bus_factor.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/bus_factor.md) | `bus_factor.py` | [Community](https://sanskrit-lexicon.github.io/csl-observatory/community) | Core trio = 98.6% of contributions; 62/77 repos have bus factor 1; Gini 0.817 |
| [`repo_health.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/repo_health.md) | `repo_health.py` | [Repo Health](https://sanskrit-lexicon.github.io/csl-observatory/repo-health) | 4/77 repos unlicensed; 1/77 default to `master`; 68/77 fully clean |
| [`workflow_health.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/workflow_health.md) | `workflow_health.py` | [Workflow Health](https://sanskrit-lexicon.github.io/csl-observatory/workflow-health) | 71/73 active repos have workflows; 10 scheduled; 51 artifact/refresh; 69 Dependabot; 6 CodeQL; 5 with releases |
| [`taxonomy_adoption.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/taxonomy_adoption.md) | `taxonomy_adoption.py` | [Issue Taxonomy](https://sanskrit-lexicon.github.io/csl-observatory/coverage) | 85% of issues typed, 63% fully conformant; 92% peak in 2025; 1,232 carry a stray label |
| [`devanagari_token_penalty.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/devanagari_token_penalty.md) | `token_penalty_h6049.py` + `token_penalty_report_h6049.py` | — | Devanagari token penalty vs SLP1 on MW articles (n=9,438) and DCS prose (n=1,961): 1.07× under GPT o200k but 2.0–2.2× under cl100k and GLM-4; HK near-free (1.02–1.04) everywhere; all p<10⁻⁴ |
| [`snapshot_divergence.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/snapshot_divergence.md) | `headline_claims.py` | — | The repo publishes two organisation snapshots that disagree; every quoted number is now registered against the one it must match |
| [`velocity_timeline.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/velocity_timeline.md) | `velocity_timeline.py` | [Activity](https://sanskrit-lexicon.github.io/csl-observatory/activity) | 14,756 commits over 13 yrs; peak 13 distinct authors/yr; backlog 1,743 (2025) → 741 (2026) |
| [`contributor_identity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/contributor_identity.md) | `contributor_identity.py` | — | 1/16 authors have a registered ORCID; 6 named await registration, 9 to identify |
| [`obs_q_correction_sustainability.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_q_correction_sustainability.md) | _(probe; `obs_q_correction.py` is next)_ | — | Content corrections are single-person-burst-driven: ≤4 correctors/yr, lead 51–100%; resolution median 6 d but a tail to 6.4 yr |
| [`identity_linkage_measurement.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/identity_linkage_measurement.md) | `identity_linkage.py` | — | Anthology Move 7 instrument (H9007): an 11-rung identity-linkage ladder with a consent fence, **no level measured** on the committed sample — 1 consented contributor, 9 unidentifiable logins and 17 empty-consent entries excluded, never imputed; production linkage stays gated on #20 |
| [`pwg_citation_coverage.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_citation_coverage.md) | _(external: [`build_citation_index.py`](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/build_citation_index.py))_ | — | PWG `<ls>` link coverage (translated subset): 83.2% of 50,065 citation occurrences resolve (69% scan / 14% HTML); 446 works un-digitised |
| [`pwg_scan_index.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_scan_index.md) | `pwg_scan_index.py` | [Scan-Index Campaign](https://sanskrit-lexicon.github.io/csl-observatory/scan-index) | The 2025–26 volunteer indexing campaign that built those scan targets: 55/82 works done, 73.7% of tracked citation mass, 28,963 pages, 8 volunteers; 7 works unclaimed, 5 of them Vedic |
| [`pwg_citation_count_provenance.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_citation_count_provenance.md) | `pwg_citation_count_provenance.py` (counts: `pwg_ls_counts.py`) | — | Where that campaign's `Citation count` column came from, after H1706 recorded it as unrecoverable: the 2024-09-11 `lsextract_all.txt` work-family rollup, `ALL` 739,056, 66/67 rows exact. Ships the denominator contract — `citation_count_safe`, fold-by-family, same-snapshot `ALL` — and a `--check` gate that refuses unproven values |
| [`ruff_security_triage_2026-12-11.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/ruff_security_triage_2026-12-11.md) | manual triage (census: `ruff --select S`) | — | 151 S-class sites → 19 resolved, 132 accepted with a written rationale; baseline 160 → 141 |
| [`pwg_kosa_etext_pilot.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/pwg_kosa_etext_pilot.md) | `pwg_kosa_ocr_probe.py` | — | Measured NO-GO on OCR-from-scratch for the two heaviest PWG kośa scans: local tesseract 5 `san` 17.8% valid tokens vs 43.8% for the hOCR the Bayerische Staatsbibliothek already publishes — 2.5×, free. Re-scoped to ingest-and-correct |
| [`external_reach.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/external_reach.md) | `external_reach.py` | [External Reach](https://sanskrit-lexicon.github.io/csl-observatory/reach) | The stars-vs-clones gap: ~112 stars org-wide against 6,923 clones in a single 14-day window — CDSL is consumed as infrastructure, not favourited; 10 named consumers + 17 code-search dependents |
| [`citation_sweep.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/citation_sweep.md) | `citation_sweep.py` | [External Reach](https://sanskrit-lexicon.github.io/csl-observatory/reach) | The G6 citation extension: a systematic OpenAlex sweep replaces Tier 4's five hand-picked citations with a documented **lower bound** — 36 works demonstrably naming/citing the *digital* resource, with a separately-fenced 228-work print-dictionary envelope and four stated recall bounds |
| [`agent_lane.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/agent_lane.md) | `agent_lane.py` (snapshot: `build_pulls_snapshot.py`) | — | The regime change, measured (H7123): 1,481 org PRs — 36 in 2014–2025, 1,445 in 2026 — split human 129 / agent 1,144 / bot 208 by a marker rule with 0.0% measured misclassification on a hand-checked 30-PR sample; agent PRs merge at 93.9% (median 0.06 h) with a 0.7% follow-up-defect rate; 19/30 sampled PRs carry zero reviews — no peer-review step exists |
| [`org_reference_graph.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/org_reference_graph.md) | `org_reference_graph.py` | [Network](https://sanskrit-lexicon.github.io/csl-observatory/network) | Cross-repo `org/repo#N` and URL reference graph (Part 4.5, `csl-obs/org-reference-graph@1.0.0`), first build 02-12-2026: 1,536 nodes, 989 directed edges across 47 connected repos and 13 bridge repos (`csl-orig` → `csl-corrections` 297, `PWG` 103, `MWS` 101); `<ls>` tags explicitly excluded |
| [`obs_t_translit_sanskrit_util_audit_2026-12-26.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_translit_sanskrit_util_audit_2026-12-26.md) | manual parity audit (H9383) | — | `obs_t_translit_check.py` holds no table of its own; its SLP1→IAST converter now delegates to `sanskrit_util.from_slp1` (0 diffs over 4,000 csl-orig `<k1>` tokens), while Devanagari (10/843 cfr tokens diverge on danda/avagraha/digits/nukta/candrabindu) and HK (no canonical scheme) stay local |
| [`looks_hk_word_initial_recount_2026-12-28.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/looks_hk_word_initial_recount_2026-12-28.md) | `looks_hk_word_initial_recount.py` (`--check`) | — | Issue #121's 113 word-initial-capital headwords, rebuilt from release 1.0 and read against the release (H9318): 571 candidates, 113 events in 14 dictionaries; 108 ship the decode, 3 ship their SLP1 reading, 2 are kept. The issue's "raw form is not" clause never fired — lower-cased it leaves 55 strict |

## OBS-T — error typology (language-resource track, Phases 1–8)

A generated correction corpus + two-axis typology (location × edit-type), with a
released resource, NLP baselines, and a validation suite. Design:
[`../docs/ERROR_TYPOLOGY_DESIGN.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ERROR_TYPOLOGY_DESIGN.md) · datasheet:
[`../docs/DATASHEET.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET.md) · live:
[Error Typology](https://sanskrit-lexicon.github.io/csl-observatory/error-typology).

| Report | Script | Headline |
|---|---|---|
| [`obs_t_typology.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_typology.md) | `obs_t_typology.py` | Location: sense 48% · headword 25% · markup 16% · citation 9%. Edit-type: source text as typed 30% · spacing 21% · spelling 17% · punctuation 17% · diacritic 6% |
| [`obs_t_rigor.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_rigor.md) | `obs_t_rigor.py` | H1: 64% of changes are 2 characters or fewer; small word changes dominate in headwords (89%), not in the sense (38%); H2 reports Cramér's V plus commit-block bootstrap; H3 uses BH-adjusted trend claims |
| [`obs_t_robustness.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_robustness.md) | `obs_t_robustness.py` | Commit-block bootstrap for location×dictionary V, minus-PW and git-only sensitivity; micro-edit rates reported by layer |
| [`obs_t_campaigns.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_campaigns.md) | `obs_t_campaigns.py` | 361 campaigns, 34,971 documented; citation-source standardization largest (11,966); campaign vs organic separated |
| [`obs_t_baselines.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines.md) | `obs_t_baselines.py` | Detection 0.501 (chance .5); correction acc@1 0.070; location classifier 0.639 vs 0.402 for the best constant answer |
| [`obs_t_baselines_field_metrics.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines_field_metrics.md) | `obs_t_baselines.py` | Field-standard metrics (H6388): detection P/R/F0.5, FPR, Krippendorff α + Cohen κ with denominators; E32-pin vs recomputation anchor table |
| [`obs_t_translit_validation.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_translit_validation.md) | `obs_t_translit_check.py` | SLP1→IAST 100%, Devanagari 98.5%, HK 95.6% vs `indic_transliteration`; found HK/SLP1 convention mixing |
| [`obs_t_silver.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_silver.md) | `obs_t_silver.py` | Silver validation that surfaced the location/edit-type axis confound (resolved in Phase 8) |
| [`obs_t_issuelabel.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_issuelabel.md) | `obs_t_issuelabel.py` | Independent issue-typing corroborates: surface/text 65.6% vs content 17.1% |
| [`error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md) | `error_recapture.py` · `headword_linkage.py` | Two-era Chapman capture–recapture on a measured linkage ladder (`form_key`): recaptures pw 363 · mw 175 · bur 67 · cae 24 · ben 15; caps from all 44 csl-orig v02 record counts |
| [`corrector_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/corrector_recapture.md) | `corrector_recapture.py` | Within-era design — correctors as capture occasions, pairwise Chapman + Chao2; gives `pwg` its first population estimate (~26,515) |
| [`error_recapture_lowm.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture_lowm.md) | `lowm_estimators.py` | Do any estimators survive the m < 10 floor? Four candidate families scored against pw/mw/cae/bur under a pre-registered rule: every strength-borrowing one fails (×0.45–×3.01), because prevalence spans ×4.3. The floor is a precision convention, not a boundary — the measured median shift (×0.54 at m=1) divides out and gives 13 dictionaries their first bounded estimate; 15 with m=0 stay unreachable. **Run before `error_recapture.py`**, which reads its output |
| [`recapture_sensitivity.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity.md) | `recapture_sensitivity.py` | How much of the recapture result is assumption? Every violation of independence *between the two eras* enters as one dependence factor γ (closure and linkage error do not, and stay outside the envelope), and a two-list table cannot identify γ — an exact fit at every value, with the likelihood discriminating by 0.12 log-units across a fourfold range of N̂. A 9% departure exhausts pw's whole 95% CI; the pw/ben ordering flips at γ = 0.691 and the sequential-removal mechanism alone reaches γ = 0.583; cae/pw flips at γ = 1.254. Controls 93/95 PASS (the 2 misses are `ben`, whose sample is small) and 36 selftest invariants hold; §9a lists all twelve deviations from the preregistration after two independent `gpt-6-astra` reviews both returned FAIL — the second by corrupting the joint model 20% and watching every control still pass, now fixed by pinning it against an independent closed-form derivation. Preregistered in [`recapture_sensitivity_prereg.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity_prereg.md) |
| [`recapture_sensitivity_prereg.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/recapture_sensitivity_prereg.md) | — (preregistration) | The grid, controls and decision rules of the sensitivity study, committed before any of its numbers were computed |
| [`record_linkage_rejected_alternatives.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/record_linkage_rejected_alternatives.md) | — (documentation) | The keys that were tried and rejected: edit-distance-1 (rejected twice, independently), full diacritic folding, and the `<L>` join — form-era `<L>` numbers are 97.9% valid in pw and 64% over all dictionaries (release 1.1), so an L-number join is safe only in pw |

Human-gated (awaiting annotation): `python scripts/obs_t_gold.py --make`,
`python scripts/obs_t_gold.py --score`, `python scripts/obs_t_errorsample.py --make`,
and `python scripts/obs_t_errorsample.py --score` — blank sheets in
[`../validation/`](../validation/). Release regression checks are in
`python scripts/obs_t_regression.py`.

## Research-paper hypotheses (OBS-*)

A separate line of work frames probes as falsifiable hypotheses for lexicography
/ Indology journals. **OBS-Q** (above) is org-process evidence and lives here.
**OBS-R** (redundancy/derivation) and **OBS-C** (citations) are *dictionary-content*
findings and belong in [`csl-atlas`](https://github.com/sanskrit-lexicon/csl-atlas)
per the boundary rules — [`obs_rc_atlas_bridge.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_rc_atlas_bridge.md) records
their corpus-wide numbers and routes each to the existing `csl-atlas` hypothesis it
extends (`M1-M2-MACRO`, `XREF-CORE`, `INDIG-CITE`).

## Synthesis

[`synthesis.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/synthesis.md) — *State of the observatory.* A productive,
well-governed, actively-maintained but structurally fragile ecosystem whose
risks are **continuity** (3 people carry it) and **reuse metadata** (licenses,
ORCIDs), not abandonment.

## From findings to action

Each finding's actionable follow-ups are filed on the
[Tooling Roadmap (project #9)](https://github.com/orgs/sanskrit-lexicon/projects/9),
split by a `Category` field into **Findings** (issues #22–#25) and **Actions**
(#15–#21). The action drafts and their rationale live in
[`../docs/hygiene_issues_draft.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/hygiene_issues_draft.md).

## Reproducing

```sh
python scripts/refresh_observatory.py --dry-run
python scripts/refresh_observatory.py
```

The refresh runner regenerates the local finding reports and dashboard inputs,
runs regression/smoke checks, builds the Observable site, and writes a JSON
manifest plus Markdown summary under `reports/`. It also refreshes
`observatory/site/src/data/data_index.csv`, the public catalog behind the
dashboard's Data page.

For targeted reruns:

```sh
python scripts/bus_factor.py
python scripts/repo_health.py
python scripts/repo_health_regression.py
python scripts/taxonomy_adoption.py
python scripts/velocity_timeline.py
python scripts/contributor_identity.py
python scripts/workflow_health.py
python scripts/data_index.py
python scripts/pwg_scan_index.py          # add --fetch to re-snapshot the upstream sheet
python scripts/pwg_citation_count_provenance.py   # --check for the denominator gate alone
python scripts/build_pulls_snapshot.py    # add --samples 10 for review/CI stratified samples (live gh api, cached)
python scripts/agent_lane.py              # offline; --selftest / --check for the gates
python scripts/pwg_ls_counts.py --recount # rebuild the CURRENT <ls> count table only
python scripts/pwg_kosa_ocr_probe.py      # OCR engine comparison; --sweep for the parameter sweep
```

`pwg_scan_index.py` reads its `citation_count_safe` / `_provenance` / `_full` columns
from the provenance dataset, so run `pwg_citation_count_provenance.py` first when the
tracker snapshot changes. `pwg_ls_counts.py --recount` never touches the frozen
2024-09-11 table — that one is dated evidence, not a derivation.

Each finding script writes its `reports/<name>.md` and refreshes the matching
`observatory/site/src/data/<name>.csv`. `repo_health_regression.py` is read-only:
it checks that the generated repository-health CSV/report still match the
expected schema, flags, cleanup candidates, and headline counts.

---

_Other files in this directory (`contributors.md`, `coverage.md`,
`dashboard.md`, `timeline.md`) are generated summary tables from the
`render_reports.py` pipeline, distinct from the analytical findings above._

_Dr. Mārcis Gasūns_
