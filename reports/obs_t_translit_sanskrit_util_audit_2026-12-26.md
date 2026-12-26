# OBS-T transliteration audit — sanskrit-util import-from opportunities (H9383)

_Created: 26-12-2026 · Last updated: 26-12-2026_

_Dr. Mārcis Gasūns_

Audit of the queued SHARED_CODE §1–2 "next consumer" site
`csl-observatory/scripts/obs_t_translit_check.py` (census note "own translit") against the
canonical [`sanskrit-util`](https://github.com/sanskrit-lexicon/sanskrit-util) v0.13.0
(`ecb89dc`) and [`csl-pyutil`](https://github.com/sanskrit-lexicon/csl-pyutil).

## Verdict

`obs_t_translit_check.py` contains **no transliteration table of its own**: it is the
validation harness that imports the OBS-T converters and checks them against
`indic_transliteration` (sanscript). The real hand-rolled sites are three converter functions
in two pipeline scripts:

| Converter (module) | Used by | Canonical equivalent in `sanskrit-util` 0.13.0 | Measured parity | Disposition |
|---|---|---|---|---|
| `slp1_to_iast` (`reconstruct_git_events.py`) | `obs_t_translit_check.py`, `attribute_components.py`, `obs_t_errorsample.py` | `sanskrit_util.from_slp1` | **0 diffs** over 4,000 real `<k1>` tokens from `csl-orig/v02/{mw,pw,ap90}`; full SLP1 alphabet + extras byte-equal | **delegated** to the shared package in this pass (old private 60-entry `_SLP1` table removed; only corpus-side extras kept) |
| `deva_to_iast` (`build_correction_events.py`) | `obs_t_translit_check.py`, `normalize_to_iast`, `reconstruct_git_events.py` | `sanskrit_util.deva_to_iast` | **10 of 843** Devanāgarī tokens in `CORRECTIONS/cfr.tsv` differ | **stays local** — canonical is a simpler `reader.js` mirror; swapping changes output |
| `hk_to_iast` (`build_correction_events.py`) | `obs_t_translit_check.py`, `looks_hk`, `normalize_to_iast` | none — no HK scheme in `sanskrit-util` or `csl-pyutil` | n/a | **stays local** — corpus-specific HK/SLP1 convention (see below) |

`csl-pyutil` offers no import-from opportunity: it is explicitly the generic non-Sanskrit
helper package, distinct from `sanskrit-util` which owns Sanskrit string/transcoding work
([`csl-pyutil/README.md`](https://github.com/sanskrit-lexicon/csl-pyutil/blob/main/README.md)).

## What changed

- `reconstruct_git_events.slp1_to_iast` now calls `sanskrit_util.from_slp1` through the shared
  loader `_common.load_sanskrit_util()` (installed copy first, sibling `sanskrit-util` checkout
  fallback — the same shim contract as `headword_linkage.py`, whose private loader was promoted
  to `_common.py`). `_SLP1_EXTRAS` keeps the non-SLP1 corpus noise the old table handled:
  Vedic accent marks `^ / \ + | &` dropped, `~`→`m̐`, `'`→`’`, `˚`→`°`, `—`→`-`.
- Golden parity vectors from the OLD private table are frozen in
  `tests/test_slp1_to_iast_delegation.py`.

## Why `deva_to_iast` does not swap

The 10 divergent cfr tokens are not noise — `sanskrit-util`'s `deva_to_iast` intentionally
differs from the OBS-T converter on five classes the OBS-T pipeline needs for the correction
form cells:

| Input class | OBS-T `build_correction_events.deva_to_iast` | `sanskrit_util.deva_to_iast` |
|---|---|---|
| danda `।` / `॥` | `\|` / `\|\|` | passed through (`।`, `॥`) |
| avagraha `ऽ` | `'` | dropped |
| Devanāgarī digits `१२३` | `123` | passed through |
| nukta letters `क़` `ज़` `फ़` | `qa` `za` `fa` | `ka़` `ja़` `pha़` |
| candrabindu `ँ` | `m̐` | `ṃ` |

Examples from `CORRECTIONS/cfr.tsv`: `रजस्तमोऽभिभवे` → OBS-T `rajastamo'bhibhave` vs canonical
`rajastamobhibhave`; `मन्यते।` → `manyate|` vs `manyate।`; `मृ२` → `mṛ2` vs `mṛ२`.
Swapping would silently change 1.2% of Devanāgarī cell tokens and break the "no behaviour
change" rule. A canonical OBS-T-identical converter would need options for danda/digit/nukta/
candrabindu handling (or a documented scheme variant) — recorded as a `sanskrit-util` API gap,
not a local defect.

## Why `hk_to_iast` does not become canonical

There is no Harvard-Kyoto converter in `sanskrit-util` or `csl-pyutil`. The local map is also
deliberately **corpus-specific**: it maps `Y → ñ` and `z → ś` to match the mixed HK/SLP1
romanization in the correction form, and `looks_hk()` decides token-by-token whether a latin
token is HK at all. Lifting it as a generic HK scheme would change its contract; if
`sanskrit-util` ever adds an HK scheme with explicit convention flags, this site can delegate.

## Reproduce

```python
# corpus SLP1 parity: 4,000 k1 tokens, 0 diffs (old private table vs new delegation)
import re, sys, unicodedata
sys.path.insert(0, 'scripts')
from reconstruct_git_events import slp1_to_iast, SU  # SU.from_slp1 is the canonical fn
# (old table snapshot in the H9383 PR body / tests/test_slp1_to_iast_delegation.py)

# Devanagari divergence: 10 / 843 cfr.tsv tokens differ
import csv, re
csv.field_size_limit(10_000_000)
from build_correction_events import deva_to_iast as local
from sanskrit_util import deva_to_iast as canonical
rows = list(csv.reader(open('../CORRECTIONS/cfr.tsv', encoding='utf-8'), delimiter='\t'))[1:]
toks = {t for r in rows for c in r for t in c.split() if re.search(r'[\u0900-\u097F]', t)}
diffs = [(t, local(t), canonical(t)) for t in toks if local(t) != canonical(t)]
print(len(diffs), 'of', len(toks))  # 10 of 843
```
