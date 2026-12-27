# Reference output of the dictionary build

_Created: 26-12-2026 · Last updated: 27-12-2026_

This is item 1.3 of the [code redesign roadmap](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP_CODE_REDESIGN_2027.md). It answers one question: **does a code change alter what the dictionaries show?**

The weekly build in csl-orig checks that the XML is valid. It cannot notice valid output that has changed. Here, all 45 dictionaries are built from fixed source versions, and the result is compared with an accepted recording.

## Test a code change

1. Push the change to a branch of csl-pywork or csl-websanlexicon.
2. Open [Reference output](https://github.com/sanskrit-lexicon/csl-observatory/actions/workflows/reference-output.yml), choose **Run workflow**, and enter the branch name.
3. Read the result of the **compare** job. Green means nothing changed. Red lists each difference by dictionary, with example record numbers or headwords.

Red is not always a mistake. If the change was meant to alter the output, check that the list contains only what you intended.

## What is recorded

| Part | Recorded as |
|---|---|
| XML | One hash for the file and one per record, with its `<L>` number and headword |
| Headword file | One hash |
| SQLite databases | Row count and content hash for each table |
| Other web files | One hash per file, ignoring the build date in `download.html` |
| Pages | The full HTML of a fixed sample, in Roman and in Devanagari |

The sample for each dictionary holds 100 entries chosen by hash, the 10 longest entries, and up to two entries for every kind of markup in that dictionary. Entries that have failed before are always included, such as `kim` in PWG and `agniH` in SKD.

## Accept a new recording

Do this after an intended change, or to move to newer source versions.

1. Update the versions in [`sources.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/reference_output/sources.json) in a pull request. The workflow runs and shows the differences.
2. Download the `reference-output` artifact from that run, and copy its `summary.json` over [`summary.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/reference_output/summary.json) in the same pull request. The next run must be green.

Only hashes are stored. When a dictionary differs, the workflow also builds its accepted version, so it can name the changed records. Do not publish recordings as releases: every release of this repository is archived on Zenodo with a permanent DOI.

## Resolved PWG and GRA display errors

The old accepted recording contained these errors. The entries existed, but the page said "could not be displayed (malformed record data)". A fix turned the comparison red once, and the replacement recording was accepted in [PR #424](https://github.com/sanskrit-lexicon/csl-observatory/pull/424).

| Dictionary | Entries (SLP1) | Cause |
|---|---|---|
| PWG<br>GRA | `kim`, `tAra`, `vart`<br>`A`, `aBi`, `pari`, `pra`, `upa` | In `basicadjust.php` (csl-websanlexicon), the step that removes `<hom>` from the head searches the whole entry. Long entries with `<hom>` in their text exceed PHP's limit for regular expressions, and the text is lost. |
| GRA | `Bf`, `Sri`, `mahAyia`, `mahAyya`, `praBu`, `vfD` | The source has a correction inside a verse link, such as 697,8 changed to 679,8. `make_xml.py` (csl-pywork) pairs the wrong braces, so the link never closes. |

These lists were complete: on 27-12-2026 every entry heavy enough to reach the limit was rendered, not only the sample. The patches and the checks are in the [correction queue](https://github.com/sanskrit-lexicon/csl-corrections/blob/main/batch_pending/repo_housekeeping/display_blank_entries_pwg_gra/readme.txt). The error seen on the live site for `kim` is in [PWG #224](https://github.com/sanskrit-lexicon/PWG/issues/224).

The four entries `tAra`, `aBi`, `pari` and `upa` now stay in `ALWAYS` in `reference_output.py`, so they remain in the sample.

## Limits

- Only sampled pages are rendered. XML, databases and files are compared in full.
- Pages are rendered with the PHP version of the CI machine, not of the Cologne server.
- Pages are produced through `GetwordClass`, the class behind `getword.php`. The list view, advanced search and mobile pages are compared as files only.
- csl-apidev is not covered yet.
- The download archives are not compared.
- Compare recordings from the same kind of machine. A Windows checkout changes line endings, which adds blank lines to every page.

_Dr. Mārcis Gasūns_
