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

**27-12-2026:** 103 issues have an answer backed by a check, and 21 of the maintainer's own issues are closed. 770 issues are open; there were 792 at the start.

Queued for the next monthly batch, each reading checked against the scan:

- four VCP headwords that lost their final `u` ([#533](https://github.com/sanskrit-lexicon/csl-corrections/pull/533));
- 32 headwords in seven dictionaries where the print has another spelling ([#534](https://github.com/sanskrit-lexicon/csl-corrections/pull/534), approved by the maintainer).

Waiting for a person:

- csl-corrections [#535](https://github.com/sanskrit-lexicon/csl-corrections/pull/535): one MW line where the English word *stump* is tagged as Sanskrit.
- rvlinks [#17](https://github.com/sanskrit-lexicon/rvlinks/pull/17): names the edition and the translators on all 1028 hymn pages. A merge publishes it.
- csl-corrections [#527](https://github.com/sanskrit-lexicon/csl-corrections/issues/527): 68 headwords are printed that way in the book, 8 are not readable with certainty.
- csl-corrections [#528](https://github.com/sanskrit-lexicon/csl-corrections/issues/528): 112 MW entries in `-tA` have no meaning, while the `-tva` entry next to them has it.
- cologne-stardict [#59](https://github.com/sanskrit-lexicon/cologne-stardict/pull/59): waits for its maintainer.

Still to do:

- COLOGNE [#246](https://github.com/sanskrit-lexicon/COLOGNE/issues/246) and AP90 [#10](https://github.com/sanskrit-lexicon/AP90/issues/10) look finished in the code. They need a look at the live site, which did not answer on 27-12-2026. Leave a few seconds between requests: the server blocks bursts.
- The rest of wave 4, then wave 5.

## Measure

Progress is the number of issues closed or answered with evidence, not the number of comments. The table above is the baseline.

_Dr. Mārcis Gasūns_
