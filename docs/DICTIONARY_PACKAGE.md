# The weekly dictionary package

_Created: 26-12-2026 · Last updated: 26-12-2026_

These are items 1.5 and 1.6 of the [code redesign roadmap](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CODE_REDESIGN_2027.md).

Every Monday a [workflow](https://github.com/sanskrit-lexicon/csl-observatory/actions/workflows/dictionary-package.yml) builds all dictionaries from the current Cologne repositories. It keeps the result as one numbered package, such as `2026-12-28.7`: the date, then the number of the run. It only reads the other repositories and changes nothing on the server.

## What a package holds

| File | Content |
|---|---|
| `<code>.tar.gz` | One dictionary: its web folder with the databases, its XML and its headword file |
| `<code>.records.gz` | Every record: number, headword and checksum |
| `package.json` | Version, previous version, the exact commit of each source repository, and for each dictionary its [list entry](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DICTIONARY_LIST.md), record count, size and checksum |
| `homepage_dict_updates.json` | The "latest corrections" data of the homepage, made by the homepage's own script |
| `SHA256SUMS` | Checksums of all files. Check them with `sha256sum --check SHA256SUMS` |

Scanned pages and the files for the download page are not included.

## Download a package

Open the latest green run of the [workflow](https://github.com/sanskrit-lexicon/csl-observatory/actions/workflows/dictionary-package.yml) and download `dictionaries-<version>`, or run:

```sh
gh run download <run number> -R sanskrit-lexicon/csl-observatory -n dictionaries-<version>
```

GitHub keeps a package for 90 days and asks for a login. A permanent public place has not been chosen. Do not publish packages as releases of this repository: each release here creates a permanent DOI at Zenodo.

## When a package is stopped

| Line | Meaning | What to do |
|---|---|---|
| `STOP … record numbers are gone or have fewer records` | Links and citations to these records would break | Restore the numbers in csl-orig. If the removal is right, retire them as shown below |
| `STOP … missing from the package` | A dictionary of the list was not built | Read the log of the build part |
| `STOP … not a public dictionary` | csl-orig has a dictionary the list does not know | Add it to the [dictionary list](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DICTIONARY_LIST.md) |
| `NOTE … have another headword` | The package is made, but these numbers now lead to another word | A few are corrections. Thousands mean that records were renumbered |

The next package is compared with the last one that was not stopped. So a loss keeps stopping packages until someone deals with it.

## Retire a record number

Add the number and the reason to [`data/retired_records.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/retired_records.json):

```json
"retired": { "mw": { "12345": "duplicate of 12344" } }
```

## If there is no previous package

After 90 days without a package, the record lists expire and the workflow stops rather than skip the comparison. Start it by hand with `first` switched on.

_Dr. Mārcis Gasūns_
