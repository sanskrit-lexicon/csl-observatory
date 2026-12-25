#!/usr/bin/env python3
"""Identity record-linkage ladder with measured false-match rates (Move 7 instrument, H9007).

PRODUCTION GATE — read first. This module is an *instrument*, not a production
linkage run. It reports a per-level false-match rate, or an explicit
"unmeasured" verdict, on the consented / hand-checked sample only. It never
writes a linked-identity dataset, never infers consent, and never modifies its
inputs (contributor dataset and identity maps are opened read-only). The
production Move 7 run stays gated on the #20 consent/ORCID fill (O-F1,
docs/PLAN_CSL_OBSERVATORY_ANTHOLOGY_MOVE7_INSTRUMENT_2026-12.md).

The ladder follows the measurement discipline of `scripts/headword_linkage.py`
(a level is chosen on measured evidence, never on taste):

| level            | links two identity strings when ...                               |
|------------------|-------------------------------------------------------------------|
| `login_exact`    | GitHub logins are equal (case-folded)                              |
| `orcid_exact`    | registered ORCIDs are equal — `PLACEHOLDER-*` values are not keys  |
| `email_exact`    | e-mail addresses are equal (case-folded)                           |
| `noreply_login`  | a GitHub noreply address derives the other side's login            |
| `name_exact`     | display names are equal after NFC + casefold + punctuation strip   |
| `name_fold`      | + every combining mark dropped (Gasūns ~ Gasuns)                   |
| `name_token_set` | + honorifics dropped, token order free (Dr. X ~ X)                  |
| `name_ed1`       | + within edit distance 1 (the rung rejected for headwords)         |
| `charngram_cos`  | character-trigram cosine >= 0.75 (offline surface "embedding")     |
| `embedding_cos`  | model-embedding cosine >= 0.85 (needs a model backend)             |
| `llm_pair`       | an LLM judge says "same person" (needs an LLM backend)             |

How the rate is measured
------------------------
The gold labels are the repository's hand-curated identity maps:
`scripts/contributors_map.json` (canonical login -> identity, aliases, consent)
and `data/contributors_map.json` (alias -> canonical login). Two strings declared
under one canonical identity form a **same-person** pair; strings under two
declared-distinct identities form a **different-person** pair. Pairs touching an
unidentified login are *unknown* and are excluded, never imputed.

For each level the instrument counts, over the pairs that level proposes, how
many are same-person (true) and how many are different-person (false). The
false-match share is false / (true + false) — the definition the headword ladder
used to reject edit-distance-1 ("606 of 863 pw links"). Its interval is exact
(Clopper–Pearson, 95%).

A level is **measured** only if it proposes at least MIN_PROPOSED labelled
pairs. Below that, even a zero-false-match result cannot rule out a
double-digit rate at 95% confidence (one-sided upper bound: 9.8% with 29
proposed pairs, 10.2% with 28), so the verdict is "unmeasured — sample too
small": counts and bounds are printed for transparency, but no rate is claimed.

Consent fence on the matcher rungs
----------------------------------
`llm_pair` and `embedding_cos` send identity text to a backend. A backend is
treated as a disclosure, so a pair is submitted only when **both** strings
belong to a contributor whose recorded consent is exactly `yes`. Empty consent
is never read as consent, and there is no flag that lifts the gate. Without a
backend the rungs are reported as unmeasured; nothing leaves the machine.

Usage
-----
    python scripts/identity_linkage.py            # (re)write the measurement report
    python scripts/identity_linkage.py --check    # exit 1 if the committed report drifted

The instrument is split across four modules so each file stays inside the
repository's per-file token gate: `identity_linkage_ladder.py` (keys, rungs,
consent gate, matcher backends), `identity_linkage_sample.py` (sample, gold
labels, measurement), `identity_linkage_report.py` (the report renderer) and
this file (the command line).
"""
import argparse
import os
import sys

from identity_linkage_ladder import LLM_KEY_ENV, HttpLlmBackend
from identity_linkage_report import build_report
from identity_linkage_sample import OUT_MD


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--check', action='store_true',
                    help='regenerate in memory and exit 1 if the committed report differs')
    ap.add_argument('--llm-url', default=os.environ.get('IDENTITY_LINKAGE_LLM_URL'))
    ap.add_argument('--llm-model', default=os.environ.get('IDENTITY_LINKAGE_LLM_MODEL'))
    args = ap.parse_args(argv)
    llm = None
    if args.llm_url and args.llm_model:
        llm = HttpLlmBackend(args.llm_url, args.llm_model, os.environ.get(LLM_KEY_ENV))
    text = build_report(llm=llm)
    if args.check:
        current = open(OUT_MD, encoding='utf-8').read() if os.path.exists(OUT_MD) else ''
        if current != text:
            print(f'DRIFT: {OUT_MD} differs from a fresh regeneration — re-run the script.')
            return 1
        print(f'OK: {OUT_MD} matches a fresh regeneration.')
        return 0
    with open(OUT_MD, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print(f'wrote {OUT_MD}')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
