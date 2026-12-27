# Correction-event data, release 1.1

_Created: 27-12-2026 · Last updated: 27-12-2026_

> **The current data is [release 1.2](../e32-correction-events-release-1.2-2026-12-27/README.md)**,
> of the same day. It also corrects the old and new words.

52,498 corrections to 43 Cologne Sanskrit dictionaries, 2014–2026. This release
replaces [release 1.0](../e32-correction-events-release-2026-10-10/README.md). It
corrects how the headwords of the web-form years (2014–2019) were read
([#121](https://github.com/sanskrit-lexicon/csl-observatory/issues/121)).

## What was wrong

Volunteers typed the headword in SLP1, the spelling the dictionary files use.
Release 1.0 read it as Harvard-Kyoto, another spelling with the same letters. So
`BAratI` became `Bāratī`; it is `bhāratī`. The issue counted 113 such headwords
in one export. In the whole table there were 14,750 of 24,441.

## What changed

| Column | Rows that differ from 1.0 |
|---|---:|
| `headword_iast` | 14,750 |
| `attribution_route` | 497 |
| `error_component` | 274 |
| `evidence_level` | 260 |

The last three follow from the first: a headword that is now found in its
dictionary can be placed in its entry. All other columns, the row order and every
`event_id` are the same. No row of the git years (2019–2026) changed.

To compare the two releases, match rows by position. `event_id` is not a unique key:
1,935 ids stand on more than one row, often for different headwords. `release_row` in
the file below is the row position, counted from 0.

Each reading and its evidence are in
[`correction_events_headword_decisions.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_headword_decisions.csv):

| Evidence | Rows | Meaning |
|---|---:|---|
| `own_record` | 7,548 | the cell equals the headword of the record the row points to |
| `own_correction` | 4,971 | the row corrects the headword, and the corrected word is a headword only when read as SLP1 |
| `letters` | 1,073 | the cell has a letter that Harvard-Kyoto does not use |
| `sequence` | 540 | the SLP1 reading is at least 20 times likelier as a Sanskrit word |
| `dictionary` | 288 | only the SLP1 reading is a headword of the dictionary |
| `same_in_both` | 179 | both spellings give the same word; 1.0 had left it as typed |
| `near_record` | 146 | the cell is one letter away from the headword of its own record |
| `by_hand` | 5 | settled by reading the row |
| **Corrected** | **14,750** | |
| `undecided` | 367 | no evidence either way; as in 1.0 |
| `harvard_kyoto` | 104 | only the Harvard-Kyoto reading is a headword; as in 1.0 |
| `both_words` | 4 | both readings are headwords; as in 1.0 |

## Effect on the results

- **Errors still to be found: much lower.** The misread headwords hid entries
  corrected in both periods. For `pw` the estimate of all wrong entries falls from
  about 67,900 to 37,000, for `mw` from about 61,000 to 48,000
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md)).
- **Where in the entry errors sit: almost the same.** Cramér's V goes from 0.432 to
  0.431 ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_rigor.md)).

## What is still wrong in 1.1

`old_iast`, `new_iast` and `edit_ops` of the web-form years have the same fault. Do
not draw conclusions about letter confusions from them. Release 1.2 corrects them
([#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415)).

## Check it, or go back to 1.0

The repository now holds release 1.2. `SHA256SUMS` in this folder describes the files
as they were at commit `24e5795c`. From the root of the repository, with Git LFS:

```bash
python scripts/word_pair_spelling.py --restore-v1-1 v1.1.csv   # the exact bytes of 1.1
python scripts/headword_spelling.py --check                    # 1.0 rebuilds from it
python scripts/headword_spelling.py --restore-v1-0 v1.0.csv    # its exact bytes
```

The benchmark [`obst-bench/v1`](../../../obst-bench/v1/README.md) and the 400-row
validation sample stay on release 1.0 and rebuild it themselves.

A full rebuild from the form export differs from this file in the corrector name of
580 rows. On 26-12-2026 the export replaced some names with a placeholder. This
file keeps the pseudonyms of release 1.0.

## Citation and licence

- **Release 1.1** has no DOI and will not get one. Cite release 1.2 instead.
- **Release 1.0** stays citable:
  [10.5281/zenodo.22853818](https://doi.org/10.5281/zenodo.22853818).
- Data: CC BY 4.0 ([`DATA_LICENSE.md`](../../../DATA_LICENSE.md)). Code: GPL-3.0.

_Dr. Mārcis Gasūns_
