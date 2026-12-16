# ROADMAP — csl-observatory (2026-12 window)

_Created: 14-12-2026 · Last updated: 16-12-2026_

_Dr. Mārcis Gasūns_

Programme view for the December 2026 `/ask-batch` tranche 2. Index:
[PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md).
Landing route: PR only to `sanskrit-lexicon/csl-observatory` — a human merges.

| Wave | Content | Gate / trigger | State |
|---|---|---|---|
| W1a | Move 7 linkage instrument: ladder + LLM matcher, measured per-level false-match rates on consented/hand-checked sample (O-F1) | Consented or hand-checked sample only; #20 remains open | 🟡 Not yet verified |
| W1b | Lint drain 30 → deployed-copy floor, baseline re-pins (O-F2) | Lint floor held at 30; timeout baseline 7 → 5, raw-site floor 26 → 24. Follow-up disclosure: [#379](https://github.com/sanskrit-lexicon/csl-observatory/pull/379) | ✅ Merged 14-12-2026, [#378](https://github.com/sanskrit-lexicon/csl-observatory/pull/378) |
| W2 | Production Move 7 linkage run | #20 consent/ORCID fill landed | ⏸ gated on #20 |
| Cond. | Scan-target audit regeneration on H1714 landing (O-F3) | H1714 landing evidence | ⏸ conditional |

Background facts the roadmap assumes (measured October–December 2026, see
[.ai_state.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/.ai_state.md)
and [ANTHOLOGY_ALIGNMENT_2026Q4.md](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ANTHOLOGY_ALIGNMENT_2026Q4.md)):
Moves 1–3 & 5–6 shipped, Move 4 instrument shipped (human-gated); 286
contributor rows, 9 unidentifiable logins, `consent` field landed but empty;
lint baseline drained 105 → 30 in December with the contract test covering
`observatory/`.
