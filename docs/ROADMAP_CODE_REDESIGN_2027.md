# Sanskrit-Lexicon code redesign: diagnosis and roadmap for 2027

_Created: 26-12-2026 · Last updated: 26-12-2026_

**Status: Q1 approved on 26-12-2026.** Later quarters are still a proposal. Changes to Cologne repositories also need the agreement of the people who maintain them. Every retirement, merge or archive of a repository needs its own decision.

This page covers the code and the way it is published. The observatory's own data, papers and community work stay in the [five-year roadmap](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP.md). Security work on the web code stays in the [csl-websanlexicon roadmap](https://github.com/sanskrit-lexicon/csl-websanlexicon/blob/main/docs/ROADMAP_2026_2027.md).

## 1. Summary

1. **The worst problem is publishing, not code quality.** Fixes are merged and tested, then wait for one person to run commands by hand on the Cologne server. The oldest open request has waited 111 days ([csl-apidev #167](https://github.com/sanskrit-lexicon/csl-apidev/issues/167), opened 06-09-2026).
2. **The build itself works.** A weekly job rebuilds all 45 dictionaries from the source text in under 10 minutes. It checks that the XML is valid. It does not check that the output is the same as before.
3. **Three things need a remake:** the XML builder, the page display code, and the way generated files are stored and delivered.
4. **The dictionary text, its record numbers and the public web addresses stay as they are.** They are the most valuable part, and they are stable.
5. **No big rewrite.** Each old part keeps running until its replacement gives the same output for all 45 dictionaries.
6. **Approve only the first quarter now.** It is useful even if the rest never happens. Each later quarter starts when the previous one meets its exit test.

## 2. What is bad

Measured on 26-12-2026 unless another date is given. Section 9 explains the method and its limits.

| # | Problem | Evidence | What it causes |
|---|---|---|---|
| 1 | Publishing is done by hand | Four open requests for a server pull: [csl-apidev #167](https://github.com/sanskrit-lexicon/csl-apidev/issues/167), [#178](https://github.com/sanskrit-lexicon/csl-apidev/issues/178), [#231](https://github.com/sanskrit-lexicon/csl-apidev/issues/231), [csl-homepage #35](https://github.com/sanskrit-lexicon/csl-homepage/issues/35). The csl-websanlexicon fixes merged since 03-11 wait too ([COLOGNE #497](https://github.com/sanskrit-lexicon/COLOGNE/issues/497)) | Security fixes and bug fixes do not reach readers. The PWG entry `kim` still returned an empty error page on 23-12-2026 |
| 2 | Too few people can run it | 62 of 77 repositories depend on one person, and three people made 98.6% of contributions (16-11-2026). The long-time server maintainer has retired from that role | One absence stops publishing |
| 3 | No test compares output before and after a change | The [weekly rebuild](https://github.com/sanskrit-lexicon/csl-orig/blob/main/.github/workflows/validate-all-xml.yml) checks validity only | Large changes to the builder or the display are unsafe today |
| 4 | The XML builder is one large template | [`make_xml.py`](https://github.com/sanskrit-lexicon/csl-pywork/blob/main/v02/makotemplates/pywork/make_xml.py): 1,413 lines and about 70 dictionary-specific branches. It is a template, so it cannot be imported, linted or unit-tested directly | A fix for one dictionary can break another without notice |
| 5 | The display code exists twice | `basicadjust.php` (4,000 lines) and `basicdisplay.php` (1,065 lines) are kept identical in csl-websanlexicon and csl-apidev by a check. Five companion files have already diverged, by 65 to 330 lines each | Every display fix is made and published twice |
| 6 | Most citation links are written as program code | PWG and PW links moved to a [table](https://github.com/sanskrit-lexicon/csl-websanlexicon/blob/main/v02/makotemplates/web/webtc/link_targets.php) in November 2026. MW is still one 979-line function, and SCH one of 784 | For those dictionaries, adding a book means editing PHP |
| 7 | The web code is copied for every dictionary | The generator writes about 45 PHP files into each of 45 dictionary folders, roughly 2,000 copies | A one-line fix needs a full regeneration on the server |
| 8 | There is no single list of dictionaries | At least five separate lists: [csl-pywork](https://github.com/sanskrit-lexicon/csl-pywork/blob/main/v02/dictparms.py), [csl-websanlexicon](https://github.com/sanskrit-lexicon/csl-websanlexicon/blob/main/v02/dictparms.py), [csl-apidev](https://github.com/sanskrit-lexicon/csl-apidev/blob/main/dictinfo.php), [csl-homepage](https://github.com/sanskrit-lexicon/csl-homepage/blob/main/indexdirs.xml), [hwnorm2](https://github.com/sanskrit-lexicon/hwnorm2/blob/main/dictlist.txt) | Adding or renaming a dictionary means finding every list |
| 9 | Generated files are stored in git | Six output repositories take about 4.4 GB, 55% of the organization's 8.1 GB. `cologne-stardict` alone is 2.8 GB | Slow clones and copies that go out of date |
| 10 | Generated copies go stale | Last data refresh: csl-json 14-06-2022, csl-ldev 01-03-2022 (plus one file in 2023), csl-lnum 25-03-2025. csl-homepage has failed its own check since 04-12-2026 because a committed data file is out of date | Users of those copies get old text and are not told |

**A problem that looks worse than it is: copied scripts.** `digentry.py` exists 178 times and `updateByLine.py` 116 times. Most copies sit in old issue folders as a record of how a correction was made. They do no harm. Cleaning them up would cost effort and damage the record.

## 3. What needs a remake

| Part | Today | Target | Why this way |
|---|---|---|---|
| Publishing | A person pulls and regenerates on the server | The build job produces a numbered release: data, code, dictionary list, checksums. The server downloads it, checks it, switches to it, and keeps the previous one | The server needs no build tools, and undoing a bad release is one command |
| XML builder | One template with branches | A normal Python package in csl-pywork, with one settings file per dictionary and named functions for the few real exceptions | It can be tested, and dictionaries stop affecting each other |
| Display | Two copies of the PHP code | One PHP library that takes its inputs as arguments instead of reading global request data | One fix, one place |
| Web pages | 45 generated folders | One application, based on csl-apidev, which already serves many dictionaries from one checkout. The old addresses keep working through small forwarding files | Removes about 2,000 generated copies |
| Citation links | A table for PWG and PW, PHP functions for the rest | The same kind of table for every dictionary: abbreviation, pattern, target address. Code remains only for cases a table cannot express | Editors can add a book without touching PHP |
| Dictionary list | Five or more lists | One file in csl-pywork. The others are generated from it or checked against it. The [manifest script in csl-sqlite](https://github.com/sanskrit-lexicon/csl-sqlite/blob/main/scripts/make_manifest.py) is a working start | One edit per new dictionary |
| Generated data | Committed to git | Attached to releases, as csl-sqlite already does (54 files, 229 MB, on 20-12-2026) | Git stays small, and every file states which source version it came from |

PHP and SQLite stay. The Cologne server already runs them, and changing the language would add risk without fixing any problem in section 2.

## 4. What to keep

1. **The csl-orig text format and its correction process.** The code redesign makes no edits there.
2. **The `<L>` record numbers.** In 22 dictionaries, 1,234,908 of 1,235,356 records (99.96%) kept both number and headword over the past year. A new identifier scheme is unnecessary. A check that reports lost numbers is enough.
3. **SLP1 as the internal encoding**, and `sanskrit-util` as the shared Sanskrit library.
4. **All public web addresses and API answers.**
5. **hwnorm1 and hwnorm2 as two repositories**, as decided on 29-11-2026.
6. **Old issue folders**, frozen as an archive.

## 5. Roadmap

The dates are latest dates. Writing the code is not what sets the pace. Server access, maintainer review and periods of running old and new side by side do.

### Q1, January to March: make publishing safe

| # | Work | Done when |
|---|---|---|
| 1.1 | Publish what is already merged, using the [prepared steps](https://github.com/sanskrit-lexicon/csl-apidev/blob/main/doc/DEPLOY_REQUEST_JIM_REFACTOR_AND_VIDYUT.md) (section 1a). Needs a person with server access, about 30 minutes | PWG `kim` opens, and the four requests are closed |
| 1.2 | Settle who has server access and record the server's PHP version, folders, scheduled jobs and backups | Two named people can publish. If this is not settled by 31-01-2027, decision A in section 7 applies |
| 1.3 | **Done on 26-12-2026.** Save a [reference output](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/REFERENCE_OUTPUT.md) for all 45 dictionaries: XML, database contents and a fixed sample of rendered entries | An unchanged rebuild shows zero differences, and a deliberate error is caught |
| 1.4 | **Done on 26-12-2026.** Create the [single dictionary list](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DICTIONARY_LIST.md) and check the existing lists against it | The check fails when any list disagrees |
| 1.5 | **Built on 26-12-2026, two weekly runs still to come.** Turn the weekly rebuild into a [numbered release](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DICTIONARY_PACKAGE.md) with checksums and source versions | Two releases in a row are produced without manual steps |
| 1.6 | **Done on 26-12-2026.** Compare record numbers with the previous release | Any lost `<L>` number stops the release until it is listed as retired |
| 1.7 | **Written on 26-12-2026, not yet rehearsed on the real server.** Write the [server script](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DICTIONARY_PACKAGE.md#install-a-package-on-the-server): download, check, switch, undo | An undo has been rehearsed on the real server |
| 1.8 | **Each package now holds fresh data; csl-homepage does not use it yet.** Repair the stale csl-homepage data file by generating it during the release | The csl-homepage check is green |

**Exit test:** a merged change is live within 7 days, twice in a row, and the second person did one of the two.

Item 1.2 depends on the same people as task 27.10 in the [five-year roadmap](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ROADMAP.md), which waits until 30-06-2027. That task only needs access for a rehearsal. Publishing cannot wait that long, so this plan asks for an answer by 31-01-2027, and one answer should settle both.

### Q2, April to June: replace the XML builder

1. Move the common path of `make_xml.py` into the Python package.
2. Move dictionaries in groups: those with no special branches first, then the small special cases, and MW, PW and PWG last.
3. For each dictionary, require zero unexplained differences from the reference output. Then delete its branches from the template.
4. Replace the old Python 2 patterns in csl-pywork files as they are touched (16 files still have them).

**Exit test:** the package builds 45 of 45 dictionaries, the template is gone, and one full release built this way is live.

### Q3, July to September: one display engine

1. Extract the PHP library from the two identical files. Then reconcile the five diverged ones.
2. Move the remaining citation links into tables, starting with MW and SCH.
3. Make the single application answer the old addresses at a preview location.
4. Compare old and new pages on the reference sample for every dictionary. Any intended visual change goes to the maintainers with before and after screenshots.

**Exit test:** both web surfaces use one library, the fork check is no longer needed, and the preview matches for 45 of 45 dictionaries.

### Q4, October to December: switch over and clean up

1. Replace the 45 generated folders with forwarding files, in groups, with at least two quiet weeks between groups.
2. Publish new generated data as releases. Check who downloads from each output repository before changing it, and leave `cologne-stardict` until last.
3. Remove the dictionary snapshots in `csl-websanlexicon/webbackup/` (2,921 files) from the current version. They remain in git history.
4. Re-measure section 6 and decide whether 2028 needs a further stage.

**Exit test:** no generated PHP folders are left, every generated file names its source version, and old addresses still answer.

## 6. How we will know it works

| Measure | 26-12-2026 | End of Q1 | End of 2027 |
|---|---|---|---|
| Longest wait from merge to live | 111 days and counting | 7 days or less | 7 days or less |
| People able to publish | 1 named, access being clarified | 2 | 2 or more |
| Dictionaries with a reference output | 0 | 45 | 45 |
| Separate hand-kept dictionary lists | 5 or more | 1 | 1 |
| Dictionary branches in `make_xml.py` | about 70 | about 70 | 0 |
| Hand-synchronized PHP files | 7 | 7 | 0 |
| Generated PHP folders | 45 | 45 | 0 |
| Output repositories receiving new generated commits | 6 | 6 | 0 |

Existing git history does not get smaller. Rewriting it would break every existing clone, so this plan only stops the growth.

## 7. Decisions a person must make

**A. What to do if server access is not settled by 31-01-2027.**
- *Keep waiting.* Costs nothing, but fixes stay unpublished and Q1 cannot finish.
- *Run a read-only mirror elsewhere.* Fixes reach readers. It costs hosting money, needs a check of each dictionary's licence, and creates a second address that can compete with Cologne.
- **Recommendation:** wait until 31-01, then prepare the mirror as a fallback, openly and with the Cologne maintainers. A confirmed access route at any time cancels it.

**B. Whether to retire the 45 generated folders in Q4.**
- *Keep them.* No risk to old links, but every web fix still needs a full regeneration.
- *Replace them with forwarding files.* One application to maintain. A mistake could break links in published papers.
- **Recommendation:** replace them, but only after the Q3 comparison passes. Decide in September.

**C. Whether to stop committing generated data to git.**
- *Continue.* Nothing changes for downloaders, and repositories keep growing.
- *Use releases.* Git stops growing. People with direct file links must change them.
- **Recommendation:** use releases, starting with csl-json, csl-lnum and csl-ldev, whose copies are already old. Decide `cologne-stardict` separately.

**D. How much of this to approve now.** The 2027 portfolio guarantees no resources to these repositories.
- **Decided on 26-12-2026:** Q1 only. It fixes the worst problem, and stopping afterwards would leave nothing half-built.

## 8. What could go wrong

| Failure | Early sign | Response |
|---|---|---|
| The new builder changes dictionary text without anyone noticing | Any unexplained difference from the reference output | Stop that dictionary and keep the old builder for it |
| The redesign stalls with two systems to maintain | A dictionary group has been unfinished for more than 6 weeks | Finish or undo that group before starting another |
| Server access never arrives | No confirmed route by 31-01-2027 | Decision A |
| Old links break at the switch | More than 1% of sampled old addresses fail | Switch back the same day |
| Maintainers do not want the change | No review reply within 3 weeks | Pause that repository and discuss it before writing more code |

**Hard to undo:** switching the old addresses (decision B) and ending generated commits that others download (decision C). Everything else can be reversed by returning to the previous release.

**Not planned:** a new programming language, one giant repository, new record identifiers, cleaning up old issue folders, or rewriting git history.

## 9. Method and limits

- Repository count (89, of which 84 are active), sizes and issue states come from the GitHub API. File counts come from the GitHub file trees. Three trees were cut off by GitHub (csl-ldev, csl-lnum, pwg-ru-lod) and at least one could not be read, so file and copy counts are minimums.
- The number of people per repository comes from this observatory's own report of 16-11-2026.
- Record numbers were compared between csl-orig on 25-12-2025 and 26-12-2026 for 22 dictionaries: 312 numbers now have a different headword, 136 are gone and 62,029 are new. The other 23 dictionaries were not compared.
- Branch counts are pattern counts and therefore approximate.
- The csl-homepage failure was read from its check log: `homepage_dict_updates.json is stale`.
- The live site was not fully tested. After a few requests the server began refusing them, probably because of its request limit. The `kim` result comes from a [test of 23-12-2026](https://github.com/sanskrit-lexicon/PWG/issues/224#issuecomment-7992690114).
- The server's PHP version is unknown. Item 1.2 must settle it before Q3.
- To repeat the copy counts on local clones, run [`code_duplication_census.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/code_duplication_census.py). It covers a different set of files, so totals will differ slightly.

_Dr. Mārcis Gasūns_
