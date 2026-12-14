# IMPLEMENTATION — csl-observatory Anthology Move 7 instrument

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md).

## W1a — Move 7 instrument (GLM, hard (glm-5.4) — re-tiered back 14-12-2026)

1. Build the linkage ladder over the contributor dataset: deterministic rungs
   (exact login/ORCID/name keys where consent allows) first, then the
   embedding/LLM matcher rung, following the alignment plan's methodology.
2. Assemble the measurement sample from consented rows and hand-checked
   pairs; record sample size and exclusion counts (empty-consent rows and the
   9 unidentifiable logins excluded, never imputed).
3. Measure per-level false-match rates on that sample; a level whose sample
   is too small to measure honestly is reported as unmeasured, not estimated.
4. Ship instrument + measurement report only. No linked-identity output
   dataset, no consent backfill — production waits on #20 (O-F1).

## W1b — lint drain to floor (DeepSeek, medium)

1. Migrate the remaining private subprocess wrappers onto `_common` in the
   December pattern (small re-pin steps, timeout ratchet kept), until only
   the deployed-copy floor remains; re-pin the baseline at each step.
2. Any site that cannot migrate without behaviour change stays, with the
   reason recorded at the baseline site (S311-style justified entry).
3. Freeze at the floor (O-F2): reaching 30 → floor ends the wave; zero is
   not the target.

## Conditional step (not a wave-1 handoff)

O-F3: on evidence that H1714 has landed, regenerate
`data/pwg_scan_index_tracker/scan_target_audit.tsv` and §7 of
`reports/pwg_scan_index.md` (they currently state the `ls_resolver` defect as
live). Trigger = landing evidence, verified in the executing session.

## Out of scope for wave 1

Production linkage run; consent solicitation (#20/#306 are human steps);
Move 4 adjudication spend; the stale snapshot PRs (#345/#346) beyond leaving
them untouched.
