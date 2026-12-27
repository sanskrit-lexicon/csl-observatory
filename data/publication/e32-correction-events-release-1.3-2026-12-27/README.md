# Correction-event data, release 1.3

_Created: 27-12-2026 · Last updated: 27-12-2026_

52,498 corrections to 43 Cologne Sanskrit dictionaries, 2014–2026. This release
replaces [release 1.2](../e32-correction-events-release-1.2-2026-12-27/README.md). It
brings back corrections that were lost when remarks were cut off
([#421](https://github.com/sanskrit-lexicon/csl-observatory/issues/421)).

## What was wrong

In the web-form years (2014–2019) volunteers sometimes wrote a remark behind the
correction: `koSa (slp1)`. Releases 1.0 to 1.2 cut each cell off at the first bracket,
` - ` or double space. That also cut dictionary text. The correction
`{#nivi(bi) qa#} > {#nivi(bi)qa#}` became `{#nivi > {#nivi`, and nothing seemed to change.

Vowels had a similar fault. SLP1, the spelling the volunteers typed, tells `titau`
(ti-ta-u, separate vowels) from `titO` (with the diphthong au). IAST writes both as
`titau`. So `titO > titau` also showed no change.

Together this hid the correction in 415 form rows and shortened the text of others.

## What changed

**Remarks.** The two cells of a row are now read together. If both go on behind the
cut, that is dictionary text and stays. If only one does, it is a remark and is cut off as
before, with the exceptions listed here:

| Rule | Rows | Meaning |
|---|---:|---|
| `both_cells` | 933 | both cells go on behind the cut |
| `part_of_word` | 241 | the bracket touches the word before it: `putrA(ttrA)din` |
| `by_hand` | 32 | settled by reading the row |
| `note` | 17 | the cell is a note, `uccA -> NOT A HEADWORD`, and stays whole |
| `markup` | 10 | the text behind the cut has dictionary markup |
| `joined` | 8 | `AND` or `LB` (new line) follows: a second correction |

**Separate vowels.** They are now written `aï` and `aü` in the old and new words:
`titau > titaü`. This changes 77 further rows of the form years and 22 of the git years
(2019–2026). `headword_iast` keeps `ai` and `au`, because it is compared with the
headwords of the dictionaries.

**Swapped markup signs.** `}#` for `#}` no longer counts as a transposition of letters.

The 1,340 rows that differ from 1.2 are listed with their reasons in
[`correction_events_cell_decisions.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_cell_decisions.csv).

| Column | Rows that differ from 1.2 |
|---|---:|
| `old_iast` / `new_iast` | 1,012 / 1,268 |
| `edit_ops` / `edit_distance` / `edit_type` | 1,312 / 1,261 / 1,134 |
| `inline_comment` | 1,241 |
| `ocr_class` / `errant_type` / `textcrit_class` | 1,119 / 708 / 624 |
| `script_old` / `script_new` / `edit_space` | 337 / 313 / 319 |
| `error_type_empirical` | 9 |
| `attribution_route` / `error_component` / `evidence_level` | 4 / 2 / 2 |

All other columns, the row order and every `event_id` are the same.

How the 24,441 form rows are read now: 14,506 as typed, 6,643 SLP1, 2,339 the same in
both spellings, 362 with only the marked Sanskrit converted, 275 IAST, 263 Devanagari,
40 Harvard-Kyoto and 13 phrases.

## Effect on the results

- **Kinds of change.** Spacing gains most, 959 rows
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_typology.md)). 290 are lost corrections: a missing or extra
  space. In 398 rows of `ap` the markup of a whole line was redone, which used to
  count as punctuation. 245 rows of `pw` have no real correction, see "Known limits".

  | Kind | 1.2 | 1.3 |
  |---|---:|---:|
  | `source-raw` | 30.2% | 30.0% |
  | `spacing` | 19.6% | 21.3% |
  | `spelling` | 17.3% | 17.3% |
  | `punctuation` | 18.2% | 17.2% |
  | `diacritic` | 5.8% | 6.0% |
  | `digit` | 5.5% | 5.4% |
  | `none` (no change recorded) | 2.5% | 1.7% |
  | `transposition` | 1.0% | 1.1% |

- **Share of small word changes: the same.** 41.3% of all rows, was 41.4%.
- **Where in the entry errors sit: the same.** Two rows lose their place in the entry.
- **Errors still to be found: almost the same.** The estimate of all wrong entries is
  about 37,000 for `pw` (was 36,900) and 30,400 for `cae` (was 30,300). It stays at
  51,000 for `mw` and 12,500 for `bur`
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md)).
- **The simple test models: the same.** Telling the wrong word from the right one stays
  at chance: 0.501, was 0.502
  ([report](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines.md)).

## Known limits

- **14 form rows still show no change.** In 6 the change is an accent or a sign that IAST
  does not write. In 3 the letter `th` or `dh` was typed as two letters, which look the
  same in IAST. In 5 a word was typed in Devanagari in one cell and in Latin letters
  or another spelling in the other. Use `old_raw` and `new_raw` for these rows.
- In 310 rows of `pw` the new text is only the machine note `paren change(s)`. The change
  itself was never recorded in the form, so it cannot be brought back. Leave these rows
  out when you count kinds of change: 258 of them count as `spacing`.
- `event_id` is not a unique key: 1,935 ids stand on more than one row. To compare
  releases, match rows by position. `release_row` in the decisions files is the
  position, counted from 0.
- `event_id` was computed from the words as release 1.0 read them. It is kept so
  that old references stay valid, and cannot be recomputed from the words of 1.3.
- 367 headwords have no evidence for either spelling and are as in 1.0.

## Check it, or go back

From the root of the repository, with Git LFS:

```bash
sha256sum -c data/publication/e32-correction-events-release-1.3-2026-12-27/SHA256SUMS
python scripts/form_cell_text.py --check                       # 1.2 rebuilds from 1.3
python scripts/form_cell_text.py --restore-v1-2 v1.2.csv       # its exact bytes
python scripts/word_pair_spelling.py --restore-v1-1 v1.1.csv   # release 1.1
python scripts/headword_spelling.py --restore-v1-0 v1.0.csv    # release 1.0
```

The benchmark [`obst-bench/v1`](../../../obst-bench/v1/README.md) and the 400-row
validation sample stay on release 1.0 and rebuild it themselves.

A full rebuild from the form export differs from this file only in the corrector name of
580 rows. On 26-12-2026 the export replaced some names with a placeholder. This
file keeps the pseudonyms of release 1.0.

## Citation and licence

- **Release 1.3** has no DOI yet; it gets one with the annual release of April 2027.
  Until then cite this folder and the SHA-256 of the CSV.
- **Release 1.0** stays citable:
  [10.5281/zenodo.22853818](https://doi.org/10.5281/zenodo.22853818).
- Data: CC BY 4.0 ([`DATA_LICENSE.md`](../../../DATA_LICENSE.md)). Code: GPL-3.0.

_Dr. Mārcis Gasūns_
