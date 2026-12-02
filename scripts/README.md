# Observatory Scripts

_Created: 02-12-2026 · Last updated: 02-12-2026_

`scripts/` contains **105 Python modules** spanning snapshot ingestion, reproducible org-process findings, the OBS-T error-typology and `obst-bench v1` benchmark pipeline, CI/hygiene gates, and historical rollout/repair utilities.

For report outputs and live dashboard links, see [`../reports/README.md`](../reports/README.md). For reviewer reproduction commands, see [`../docs/REVIEWER_REPRODUCIBILITY.md`](../docs/REVIEWER_REPRODUCIBILITY.md).

## Methodological Attitude & Contracts

1. **Shared subprocess contract ([`_common.py`](_common.py)):** `gh_cli_retry` and `gh_api_harvest` own GitHub CLI/API retry and rate-limit handling (H7360). New git/GitHub subprocess call sites delegate here rather than introducing private wrappers.
2. **Offline reproducibility & snapshot authority:** Analysis scripts read only committed CSVs/JSONs under `data/` and `observatory/site/src/data/` — no live API calls. Public numbers are verified against their registered snapshot (`csl-obs/org-live@1.0.0` vs `csl-obs/org@1.0.0`) by [`headline_claims.py`](headline_claims.py) and `update_headline_numbers.py --check`.
3. **Boundary discipline (`docs/BOUNDARY_RULES.md`):** Dictionary-content research belongs in `csl-atlas` and standards in `csl-standards`. GitHub-evidence extractors such as [`org_reference_graph.py`](org_reference_graph.py) explicitly strip `<ls>` lexical citations before matching.
4. **Honest channel & negative-result reporting:** Cross-model IAA is never relabelled as human×human, human-gated validation sheets (`obs_t_gold.py`, `obs_t_errorsample.py`, `obs_t_external_validity.py`) leave human columns empty until adjudicated, and failed estimator families (e.g. `lowm_estimators.py`) are documented rather than suppressed.

## Scientific Value Map

| Track | Core Scripts | Research Output |
|---|---|---|
| **OBS-T & `obst-bench v1`** (`A12`, `A73`) | `build_correction_events.py`, `reconstruct_git_events.py`, `attribute_components.py`, `attribute_crosswalks.py`, `obs_t_typology.py`, `obs_t_rigor.py`, `obs_t_robustness.py`, `obs_hypotheses_phase3.py`, `obs_t_baselines.py`, `obst_bench.py`, `obs_t_external_validity.py` | 52,498-event two-axis correction corpus (`csl-obs/correction-events@1.0.0`), frozen AED benchmark splits/scorer (`obst-bench/v1/`), and pre-registered 400-row external-validity instrument |
| **Error recapture** (`A48`) | `headword_linkage.py`, `error_recapture.py`, `corrector_recapture.py`, `lowm_estimators.py`, `recapture_sensitivity.py`, `recapture_mutation_check.py` | Two-era Chapman recapture, within-era corrector recapture, low-`m` failure analysis, and γ-sensitivity bounds |
| **Org-process & network** (`A15`, `H7123`, Part 4.5) | `bus_factor.py`, `repo_health.py`, `workflow_health.py`, `taxonomy_adoption.py`, `velocity_timeline.py`, `issue_lifecycle.py`, `agent_lane.py`, `org_reference_graph.py`, `org_metrics_dataset.py`, `external_reach.py`, `citation_sweep.py` | 13-year org-health metrics (`org_metrics_dataset.json`), PR agent-lane census, and 1,536-node / 989-edge cross-repo reference graph (`csl-obs/org-reference-graph@1.0.0`) |
| **PWG scan-index & linguistics** | `pwg_scan_index.py`, `pwg_ls_counts.py`, `pwg_citation_count_provenance.py`, `pwg_kosa_ocr_probe.py`, `pwg_kosa_hocr_ingest.py`, `chandas_meter.py`, `token_penalty_h6049.py`, `token_penalty_report_h6049.py`, `paradigm_cell_coverage.py`, `pos_distribution_per_text.py` | Provenance-gated PWG citation counts, Devanagari vs SLP1/HK tokenizer penalty measurements, and Chandas meter profiling |

## Inventory by Role

- **Snapshot & data pipeline:** `_common.py`, `_gh.py`, `pull_data.py`, `retry_via_clone.py`, `retry_failed_commits.py`, `compute_metrics.py`, `build_pulls_snapshot.py`, `build_article_snapshot.py`, `repo_metadata_snapshot.py`, `refresh_observatory.py`, `refresh_repo_licenses.py`, `data_index.py`, `org_metrics_dataset.py`, `clone_org.py`, `git_ops.py`.
- **Org-process & reach findings:** `bus_factor.py`, `contributor_identity.py`, `contributor_stats.py`, `repo_health.py`, `workflow_health.py`, `taxonomy_adoption.py`, `velocity_timeline.py`, `issue_lifecycle.py`, `monitor_deltas.py`, `agent_lane.py`, `agent_lane_report.py`, `org_reference_graph.py`, `obs_q_correction.py`, `external_reach.py`, `citation_sweep.py`, `render_reports.py`, `article_figures.py`, `gen_cllg_comparison_page.py`.
- **OBS-T, recapture & benchmark:** `build_correction_events.py`, `reconstruct_git_events.py`, `attribute_components.py`, `attribute_crosswalks.py`, `migrate_event_ids_v1.py`, `obs_t_typology.py`, `obs_t_campaigns.py`, `obs_t_rigor.py`, `obs_t_robustness.py`, `obs_t_silver.py`, `obs_t_issuelabel.py`, `obs_t_translit_check.py`, `obs_hypotheses_phase3.py`, `obs_t_baselines.py`, `obst_bench.py`, `obs_t_release.py`, `obs_t_regression.py`, `obs_t_gold.py`, `obs_t_gold_rekey.py`, `obs_t_gold_roundtrip_check.py`, `obs_t_second_sheet.py`, `obs_t_errorsample.py`, `obs_t_external_validity.py`, `headword_linkage.py`, `error_recapture.py`, `corrector_recapture.py`, `lowm_estimators.py`, `recapture_sensitivity.py`, `recapture_mutation_check.py`.
- **PWG, meter & token probes:** `pwg_scan_index.py`, `pwg_ls_counts.py`, `pwg_citation_count_provenance.py`, `pwg_kosa_ocr_probe.py`, `pwg_kosa_hocr_ingest.py`, `pwgbib_additions_215.py`, `andhrabharati_ls_diff.py`, `chandas_meter.py`, `token_penalty_h6049.py`, `token_penalty_report_h6049.py`, `paradigm_cell_coverage.py`, `pos_distribution_per_text.py`, `nws_halle_intersections.py`.
- **CI, verification & hygiene gates:** `check_workspace.py`, `headline_claims.py`, `update_headline_numbers.py`, `repo_health_regression.py`, `site_visualization_smoke.py`, `ruff_baseline_gate.py`, `changelog_duplicate_bullets.py`, `changelog_released_headings.py`, `pre_push_stale_base_check.py`, `encoding_xml_guard.py`, `envelope_check.py`, `eol_census.py`, `code_duplication_census.py`, `validate_mermaid.py`, `pyfloor.py`, `dict_runbook.py`, `tooling_runbook.py`.
- **One-off rollout & repair utilities:** `rh1_state.py`, `rh1_apply_license.py`, `rh1_apply_dual.py`, `rh1_delete_file.py`, `rh1_put_file.py`, `rh1_infra_probe.py`, `rh1_inspect_noassertion.py`, `rh1_mixed_probe.py`, `rh3_archive.py`, `propagate_templates.py`, `fix_obs_t_doi.py`, `g17_delta_audit.py`, `g17_historical_check.py`.
