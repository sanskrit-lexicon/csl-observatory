# VERIFICATION — csl-observatory Anthology Move 7 instrument

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md).

## Automated checks

- `python -m pytest` (repo suite, `pytest.ini`) — green after each wave PR;
  the lint contract test covering `observatory/` is the O-F2 pin.
- W1a measurement acceptance: every ladder level carries a measured
  false-match rate on the recorded consented/hand-checked sample, or an
  explicit "unmeasured — sample too small" verdict; exclusion counts
  (empty-consent rows, 9 unidentifiable logins) stated in the report.
- W1a fence check: the diff adds no production linkage dataset and writes no
  consent value (grep-able acceptance: no new rows in the contributor
  dataset, `consent` values unchanged).
- W1b: baseline re-pins only move down with migrated sites; justified
  non-migratable sites carry recorded reasons; timeout ratchet intact.

## Acceptance

- W1a: instrument + measurement report merged; production gate (#20) still
  closed and stated in the report's header.
- W1b: baseline at the deployed-copy floor; suite green; freeze recorded.
- PR-only landing throughout: a human merges to
  `sanskrit-lexicon/csl-observatory`.
- Any stop condition from the autonomy contract produces a report naming the
  blocking evidence, and the wave halts there.
