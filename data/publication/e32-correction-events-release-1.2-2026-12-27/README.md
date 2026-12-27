# Correction-event data, release 1.2

_Created: 27-12-2026 · Last updated: 27-12-2026_

> **The current data is [release 1.3](../e32-correction-events-release-1.3-2026-12-27/README.md)**,
> of the same day. It also restores text that was cut off the old and new words.

52,498 corrections to 43 Cologne Sanskrit dictionaries, 2014–2026. This release
replaces [release 1.1](../e32-correction-events-release-1.1-2026-12-27/README.md). It
corrects how the old and new words of the web-form years (2014–2019) were read
([#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415)).

## What was wrong

Volunteers typed Sanskrit in SLP1, the spelling the dictionary files use. The table
read it as Harvard-Kyoto, another spelling with the same letters. So the correction
`BarAtI > BAratI` became `Barātī > Bāratī`; it is `bharātī > bhāratī`. Citations and
German or English words were converted too: `HARIV.` became `ḥāṛīV.`

Release 1.1 corrected the headwords. This release corrects the words themselves.

## What changed

Every one of the 24,441 form rows now has one recorded reading, used for both cells:

| Reading | Rows | What the table holds |
|---|---:|---|
| `as_typed` | 14,806 | citations, abbreviations, remarks, German and English: as typed, without a remark at the end |
| `slp1` | 6,644 | Sanskrit typed in SLP1. All of these were wrong in 1.1 |
| `either` | 2,342 | the word is the same in both spellings |
| `devanagari` | 249 | typed in Devanagari |
| `iast` | 248 | typed with diacritics |
| `marked` | 99 | only the part between Sanskrit markup is converted |
| `harvard_kyoto` | 40 | real Harvard-Kyoto |
| `phrase_hk`, `phrase_slp1` | 13 | a phrase in which only the named Sanskrit words are converted |

An SLP1 or Harvard-Kyoto reading always has recorded evidence:

| Evidence | Rows | Meaning |
|---|---:|---|
| `own_record` | 3,326 | the corrected word is the headword of the record the row points to |
| `row_headword` | 2,965 | the cell is the row's headword, whose spelling release 1.1 had settled |
| `dictionary` | 221 | only this reading is a headword of the dictionary |
| `period` | 82 | nothing else decides. After October 2014, 6,427 words settled by other evidence are SLP1 and 10 are Harvard-Kyoto |
| `letters` | 45 | the word has a letter that Harvard-Kyoto does not use |
| `any_dictionary` | 31 | only this reading is a headword of another Cologne dictionary |
| `by_hand` | 14 | settled by reading the row |

The reading and the evidence of every row are in
[`correction_events_word_decisions.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_word_decisions.csv).

| Column | Rows that differ from 1.1 |
|---|---:|
| `old_iast` / `new_iast` | 17,229 / 17,391 |
| `script_old` / `script_new` | 19,979 / 19,938 |
| `edit_space` | 14,806 |
| `edit_ops` / `edit_distance` | 10,340 / 3,972 |
| `edit_type` | 9,178 |
| `errant_type` / `textcrit_class` / `ocr_class` | 4,650 / 4,032 / 3,846 |
| `attribution_route` / `error_component` / `evidence_level` | 5,568 / 3,786 / 3,749 |
| `headword_iast` | 167 |

A headword changes where it is the same cell as the old or new word. All other
columns, the row order and every `event_id` are the same. No row of the git years
(2019–2026) changed.

`edit_space` now means the same in both halves of the table. `iast` marks Sanskrit;
`slp1_raw` and `markup_raw` mark text that is kept as typed. **To count changes of
Sanskrit letters, use only the rows with `edit_space` = `iast`.**

## Effect on the results

- **Kinds of change.** A capital letter changed in a citation used to count as a
  change of case, and so did misread SLP1 letters. A citation now counts as
  `source-raw`, as in the git years ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_typology.md)).

  | Kind | 1.1 | 1.2 |
  |---|---:|---:|
  | `source-raw` | 15.0% | 30.2% |
  | `spacing` | 19.5% | 19.6% |
  | `punctuation` | 18.1% | 18.2% |
  | `spelling` | 22.3% | 17.3% |
  | `diacritic` | 9.1% | 5.8% |
  | `case` | 7.3% | 0.0% |

- **Share of small word changes: lower.** 41.4% of all rows, was 53.1%; in the form
  years 53.4%, was 78.6%. Citations no longer count as words. 64% of all
  changes are still two characters or fewer
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_robustness.md)).
- **Where in the entry errors sit.** 3,574 more rows are recognised as corrections
  of the headword. Rows without a known place fall from 18,617 to 15,124. The
  difference between dictionaries stays the same (Cramér's V 0.431, now 0.439).
- **Errors still to be found: small changes.** The estimate of all wrong entries is
  about 36,900 for `pw` (as before), 51,000 for `mw` (was 48,000), 30,300 for `cae`
  (31,100) and 12,500 for `bur` (12,000)
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md)).
- **The simple test models.** Telling the wrong word from the right one stays at
  chance: 0.502, was 0.515
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines.md)).

## Known limits

- `event_id` is not a unique key: 1,935 ids stand on more than one row. To compare
  releases, match rows by position. `release_row` in the decisions file is the
  position, counted from 0.
- `event_id` was computed from the words as release 1.0 read them. It is kept so
  that old references stay valid, and cannot be recomputed from the words of 1.2.
- 415 form rows show the same old and new word although the typed cells differ
  ([#421](https://github.com/sanskrit-lexicon/csl-observatory/issues/421)). In 338 the
  change was cut off together with a remark at the end of the cell, as in 1.0 and 1.1.
  In 77 IAST writes both spellings alike: `titO > titau`. Use `old_raw` and `new_raw`
  for these rows. Release 1.3 corrects this.
- 367 headwords have no evidence for either spelling and are as in 1.0.

## Check it, or go back

The repository now holds release 1.3. `SHA256SUMS` in this folder describes the files
as they were at commit `b9d76dbb`. From the root of the repository, with Git LFS:

```bash
python scripts/form_cell_text.py --restore-v1-2 v1.2.csv       # the exact bytes of 1.2
python scripts/word_pair_spelling.py --check                   # 1.1 rebuilds from 1.2
python scripts/word_pair_spelling.py --restore-v1-1 v1.1.csv   # its exact bytes
python scripts/headword_spelling.py --restore-v1-0 v1.0.csv    # release 1.0
```

The benchmark [`obst-bench/v1`](../../../obst-bench/v1/README.md) and the 400-row
validation sample stay on release 1.0 and rebuild it themselves.

A full rebuild from the form export differs from this file in the corrector name of
580 rows. On 26-12-2026 the export replaced some names with a placeholder. This
file keeps the pseudonyms of release 1.0.

## Citation and licence

- **Release 1.2** has no DOI and will not get one. Cite release 1.3 instead.
- **Release 1.0** stays citable:
  [10.5281/zenodo.22853818](https://doi.org/10.5281/zenodo.22853818).
- Data: CC BY 4.0 ([`DATA_LICENSE.md`](../../../DATA_LICENSE.md)). Code: GPL-3.0.

_Dr. Mārcis Gasūns_
