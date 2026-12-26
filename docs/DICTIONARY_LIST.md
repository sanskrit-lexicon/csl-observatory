# The dictionary list

_Created: 26-12-2026 · Last updated: 26-12-2026_

This is item 1.4 of the [code redesign roadmap](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CODE_REDESIGN_2027.md).

[`data/dictionaries.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/dictionaries.json) lists all 46 dictionaries: 45 with a public text, and PD. Until now, each Cologne repository has kept its own list by hand. Adding a dictionary meant editing at least 14 files, and some were forgotten.

A [weekly check](https://github.com/sanskrit-lexicon/csl-observatory/actions/workflows/dictionary-list.yml) reads those 14 lists and compares them with this one. It only reads the other repositories.

## What each entry holds

| Field | Meaning |
|---|---|
| `name` | Full name shown on the site |
| `group` | Language pair, or `Specialized` |
| `headwords` | `sanskrit` or `english` |
| `accent` | Whether the display offers accents |
| `folder_year` | Year in the server folder, as in `LRVScan/2022`. It is not the year of the book |
| `public` | Whether the text is published in csl-orig |

## When the check is red

| Line | What to do |
|---|---|
| `NEW` | A list disagrees. Correct that list. If the difference is right, record it under `differences` with a reason |
| `FIXED` | A recorded difference is gone. Remove it from `differences` |
| `UNREAD` | A list could not be read. If its format changed, update its reader in `scripts/dictionary_list.py` |

Recorded differences are `intended` or `open`. Open ones are printed on every run but do not make it red.

## Add a dictionary

1. Add it to `data/dictionaries.json`.
2. Run `python scripts/dictionary_list.py`. It names every list that still lacks the dictionary.
3. Repeat until no `NEW` line is left.

## Open differences on 26-12-2026

- **NYBJ** is missing from three lists in csl-apidev. The API answers "Unknown dictionary code" for it.
- **LRV** has the folder year 2020 in the website code, but the server folder is `LRVScan/2022`. The website code builds the addresses of scanned pages from this year.
- **PWKVN** is missing from the download page.
- **Combined headword list (hwnorm2)** lacks six dictionaries with Sanskrit headwords: ABCH, ACPH, ACSJ, NMMB, NYBJ and PWKVN.
- **csl-devanagari** does not convert AP, FRI, NMMB, NYBJ and PWKVN.
- **csl-pywork** has older names for GRA and LAN.

_Dr. Mārcis Gasūns_
