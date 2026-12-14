# ARCHITECTURE — csl-observatory Anthology Move 7 instrument

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md).

## Surfaces in scope

- Identity linkage (Move 7, issue #20 dependency): 286 contributor rows,
  9 unidentifiable logins, `consent` field landed but empty; identity quality
  drives bus-factor and recapture measures downstream. The instrument is the
  linkage ladder (deterministic rungs first) plus an embedding/LLM matcher
  rung, each rung carrying a measured false-match rate — the repo methodology
  already documented in the alignment plan, including the rejection of
  edit-distance-1 (70–98% false links).
- Measurement sample: consented rows plus hand-checked pairs only. The
  9 unidentifiable logins and every empty-consent row are exclusion criteria
  for measurement claims, not edge cases to be guessed through.
- Lint surface (O-F2): the remaining private subprocess wrappers over the
  shared `_common` helpers, baseline currently 30 after the December re-pins;
  the floor is the deployed-copy set the contract test already covers.

## Invariants

- Instrument ≠ production: W1a publishes rates and code, never a linked
  identity dataset. The production run exists only behind the #20 gate (O-F1).
- No consent inference: empty consent stays empty until a human fills #20
  (worksheet #306); the instrument must treat empty as excluded, never as
  implicit yes.
- Lint drain is behaviour-preserving migration: each site moves onto `_common`
  (with the timeout ratchet) or stays with a recorded reason; the baseline
  only moves down by re-pin, never by suppression without triage (the S311
  precedent).
- O-F3 stays conditional: regeneration triggers on H1714 landing evidence,
  not on this plan's say-so.
