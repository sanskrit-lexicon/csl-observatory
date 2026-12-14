# PLAN — csl-observatory Anthology Move 7 instrument (2026-12)

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Staged by `/ask-batch` (December 2026 window, tranche 2) — see the staging manifest
[ASK_BATCH_STAGING_2026-12.md](https://github.com/gasyoun/Uprava/blob/main/ASK_BATCH_STAGING_2026-12.md)
in Uprava. **Nothing in this plan executes until a queued handoff is launched.**
Prior-art consumed, not rebuilt: Anthology Moves 1–3 & 5–6 shipped and the
Move 4 instrument shipped human-gated
([ANTHOLOGY_ALIGNMENT_2026Q4.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ANTHOLOGY_ALIGNMENT_2026Q4.md));
the December subprocess lint drain onto `_common` with baseline re-pins
105 → 30 and its timeout ratchet; the consent field already landed (empty) on
the contributor dataset. Landing is PR-only to `sanskrit-lexicon/csl-observatory`
— a human merges.

## Layer documents

- [ROADMAP_CSL_OBSERVATORY_2026-12.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CSL_OBSERVATORY_2026-12.md) — waves and gates
- [ARCHITECTURE_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ARCHITECTURE_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md) — linkage instrument, consent gate, lint floor
- [IMPLEMENTATION_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/IMPLEMENTATION_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md) — wave steps per handoff
- [VERIFICATION_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/VERIFICATION_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT.md) — tests, measurement acceptance, gates

## Decisions taken

| # | Decision | Source |
|---|---|---|
| O-F1 | Anthology Move 7 (LLM record linkage with a measured error rate) is built now as an instrument — linkage ladder + matcher with per-level false-match rates measured on a consented/hand-checked sample — while any production linkage stays gated on the #20 consent/ORCID fill | MG ruling, interactive tranche-2 R2, 14-12-2026 |
| O-F2 | The subprocess lint drain continues from baseline 30 to the deployed-copy floor (mechanical `_common` migration + re-pins); it freezes at the floor, it does not chase zero | `(default, not separately ruled)` |
| O-F3 | When H1714 (`ls_resolver` mislink fix) lands, the scan-target audit regeneration it triggers (`data/pwg_scan_index_tracker/scan_target_audit.tsv` + §7 of `reports/pwg_scan_index.md`) is a recorded conditional step here — executed on landing evidence, not minted speculatively now | `(default, not separately ruled)` |

## Wave 1 (queued handoffs)

| Handoff slug | Model tier | Deliverable |
|---|---|---|
| `observatory-move7-linkage-instrument` | DeepSeek (hard, retiered from GLM at mint 14-12-2026 — GLM lane DEAD) | Linkage ladder + LLM matcher instrument; per-level false-match rates measured on the consented/hand-checked sample; zero production linkage output |
| `observatory-lint-drain-floor` | DeepSeek (medium) | Drain the remaining private subprocess wrappers onto `_common` to the deployed-copy floor; re-pin the baseline; contract test stays green |

Later waves (not minted by this batch): the production Move 7 run, gated on
#20 consent fill (O-F1); the H1714-triggered regeneration (O-F3), on landing
evidence; Move 4's human-gated adjudication budget, which is a human step.

## Autonomy contract

- Scope fence: instrument and hygiene only. No production identity linkage is
  published, and no consent value is inferred, imported, or backfilled by any
  wave — #20 is a human fill (contributors' name/ORCID/display consent).
- Stop policy: stop and report when measurement would require unconsented
  identity data, when the hand-checked sample is too small to measure a level
  honestly, or when a lint site cannot migrate without behaviour change.
- Ambiguity policy: measurement discipline follows the repo's own ladder
  precedent (per-level false-match rates; the documented rejection of
  edit-distance-1 at 70–98% false links stands). Ambiguities resolve toward
  the O-F1 ruling: instrument yes, production no.
- Every wave lands by PR to `sanskrit-lexicon/csl-observatory` with the repo
  test suite green; a human merges (PR-only repo).

## Open @DECIDE

None.

_Dr. Mārcis Gasūns_
