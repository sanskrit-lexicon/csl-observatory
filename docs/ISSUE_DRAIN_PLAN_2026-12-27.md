_Created: 27-12-2026 · Last updated: 27-12-2026_

# Working through the open issues of sanskrit-lexicon: plan, December 2026 – January 2027

Goal: every open issue either gets an answer backed by a check against current data, gets the work it asks for, or is listed under a named decision that only a maintainer can make.

## Where the tracker stands (27-12-2026)

792 open issues in 89 repositories, 5,111 comments, 20 open pull requests. Each issue is counted once, in the first row that fits.

| Group | Issues | Route |
|---|---:|---|
| Daily corrections (csl-corrections) | 81 | Correction queue, one batch per dictionary |
| Labelled `bug` | 52 | Already claimed by the bug sweep H9304–H9326; not touched here |
| Already has agent findings | 15 | Wait for the maintainer's reply |
| Nobody has answered | 152 | **First** — waves 1 and 2 |
| `question`, has a discussion | 81 | Wave 3 |
| Opened by gasyoun, has a discussion | 57 | Wave 4 |
| Everything else, has a discussion | 354 | Wave 5 |

Largest trackers: COLOGNE 180, csl-corrections 91, MWinflect 48, PWK 38, MWS 37, PWG 32, csl-orig 31.

## Rules

1. A comment is posted only with a concrete, reproducible result: a count, a line, a commit. "Inconclusive" is not posted.
2. An issue opened by someone else is never closed by the agent; it gets the evidence and the author decides. An issue opened by gasyoun is closed only when its own acceptance condition is met by a check.
3. No commits or pull requests to `csl-orig`. Text corrections go through [csl-corrections](https://github.com/sanskrit-lexicon/csl-corrections) and the monthly batch.
4. A reading that depends on the printed page is queued only after the scan has been looked at.
5. Code changes go through a pull request with green checks. Publishing to the Cologne server stays with the maintainer.
6. Every count is re-run just before it is posted.

## Waves

1. **Already done, never reported.** Unanswered issues whose work has landed since. Evidence comment, close where rule 2 allows.
2. **Unanswered, with a small fix.** Page title of the home site, case-collision guard in csl-pywork, correction links in cologne-stardict, and similar.
3. **Questions.** Each is answered from the dictionary text, the code or the commit history.
4. **Own issues with a discussion.** Reconcile with current state; close, or reduce to the part that is left.
5. **The rest, by repository**, largest first. Long-running design discussions (MWinflect, alternateheadwords) get one summary per tracker instead of a comment on every issue.

## What is waiting for a maintainer

- csl-orig [#2885](https://github.com/sanskrit-lexicon/csl-orig/pull/2885) (MW, 21,811 lines) and [#2884](https://github.com/sanskrit-lexicon/csl-orig/pull/2884) (57 changes) have been open since August. Later MW corrections touch the same file, so these two come first.
- Regeneration of the live sites: the build seen on 25-12-2026 dates from 13-10-2026, so fixes merged later are not visible to readers.

## Progress

**27-12-2026, end of the first pass:** 290 issues have an answer backed by a check, and 35 of them are closed. 753 issues are open; there were 792 at the start. Waves 1 to 4 are done. Wave 5 has covered COLOGNE, the daily corrections and most dictionary repositories. What is left there is mostly discussion that the data cannot settle.

Queued for the next monthly batch:

- four VCP headwords that lost their final `u` ([#533](https://github.com/sanskrit-lexicon/csl-corrections/pull/533));
- 32 headwords in seven dictionaries where the print has another spelling ([#534](https://github.com/sanskrit-lexicon/csl-corrections/pull/534));
- one MW line where the English word *stump* is tagged as Sanskrit ([#535](https://github.com/sanskrit-lexicon/csl-corrections/pull/535));
- 118 corrections in 13 dictionaries, from the reader reports and 81 IEG search keys ([#536](https://github.com/sanskrit-lexicon/csl-corrections/pull/536)).

Waiting for a person:

- csl-corrections [#537](https://github.com/sanskrit-lexicon/csl-corrections/pull/537): 45 AP alternate keys that kept only the printed ending, and one MW key (`sanaprokta` for `samprokta`). Checks are green. Not compared with the scan.
- csl-corrections [#527](https://github.com/sanskrit-lexicon/csl-corrections/issues/527): 68 headwords are printed that way in the book, 8 are not readable with certainty.
- csl-corrections [#528](https://github.com/sanskrit-lexicon/csl-corrections/issues/528): 112 MW entries in `-tA` have no meaning, while the `-tva` entry next to them has it.
- IEG: 71 search keys are cut off at letters like `d̤`, `l̤`, `r̤`. They need a decision on the encoding first.

### Findings for csl-orig

Kept here because bot comments are not allowed in that repository. Read on `main` at [`6fc1ae9`](https://github.com/sanskrit-lexicon/csl-orig/tree/6fc1ae9665faeac7297a693c717f944a2e98217d). Nothing in this table is queued yet.

| Dictionary | Finding |
|---|---|
| mw | The level looks wrong in L=187486 `varRanA`, L=241497 `sAdyaHkra` and L=244367.1 `sidDatA`. L=1559 repeats L=1555 word for word. |
| bop | Line 1784 has the private-use character U+F88A. |
| acph, acsj | Line 51 has a byte order mark (U+FEFF). |
| mw72 | Line 287969 has a soft hyphen (U+00AD). |
| pwg, fri | No-break spaces (U+00A0): pwg lines 553963, 582720 and 582835, and ten places in fri. |
| abch, nybj, lrv | Zero-width characters (U+200C, U+200D), among them abch line 8456, nybj line 1205 and nine in lrv. |
| vcp | Line 210504 has a low quotation mark where the reviewer reads a comma. |

### Still to do

- COLOGNE [#246](https://github.com/sanskrit-lexicon/COLOGNE/issues/246) and AP90 [#10](https://github.com/sanskrit-lexicon/AP90/issues/10) look finished in the code. They need a look at the live site, which did not answer on 27-12-2026. Leave a few seconds between requests: the server blocks bursts.
- The bug sweep H9304–H9326 is a separate lane and was not touched.

## Measure

Progress is the number of issues closed or answered with evidence, not the number of comments. The table above is the baseline.

_Dr. Mārcis Gasūns_
