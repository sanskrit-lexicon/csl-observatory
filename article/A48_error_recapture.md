# How much correction work is left? A capture–recapture estimate of residual error populations in the Cologne Digital Sanskrit Lexicon

_Created: 03-07-2026 · Last updated: 27-12-2026_

**Status: readiness 3/5 (method complete, two designs, external validation outstanding). ID: A48.**

## Claim

Treating the CDSL's two historical correction channels (2014–2019 web-form submissions; 2019–2026 git commits) as two capture occasions over error-prone dictionary records, Chapman mark–recapture estimation shows that the twelve-year correction effort has completed only ~7–29% of the estimated work in the five estimable dictionaries (PW ~29%, MW ~14%, BUR ~14%, CAE ~8%, BEN ~7%) — the first quantitative answer to "how much proofreading remains" for any retro-digitised dictionary, with the method transferable to any correction-logged digital edition.

Two methodological results carry the paper beyond the headline number. First, **the linkage instrument is part of the finding**: the two eras spell headwords differently (ASCII fallbacks, SLP1 residue, homonym digits), and joining them by exact string silently loses recaptures and inflates the estimate — while the obvious cure, edit-distance matching, is worse, since 81% (BUR) to over 99% (PW) of its links join real, distinct lemmas in a language whose headword lists are dense with minimal pairs. A measured ladder of linkage keys, each scored for false matches against the dictionaries' own inventories, is what makes the estimate defensible. Second, **a second, independent design** — correctors within one era as capture occasions — cross-checks the two-era figure at the same order of magnitude and gives population estimates for dictionaries the two-era design cannot reach at all.

## Data inventory

| Intended result | Committed artifact | Status |
|---|---|---|
| Per-dictionary Chapman N̂ + CI + Chao heterogeneity scenario (pw/mw/cae/bur/ben) | [`observatory/site/src/data/error_recapture.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/error_recapture.csv) | exists |
| Method + sensitivity analyses (component key, campaign exclusion, exact-vs-linked join) | [`reports/error_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture.md) | exists |
| Generator (offline, stdlib, reproducible) | [`scripts/error_recapture.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/error_recapture.py) | exists |
| Underlying event corpus (52,498 events; figures here use release 1.3, release 1.0 is DOI-backed) | [`correction_events_release.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_release.csv) + [10.5281/zenodo.22853818](https://doi.org/10.5281/zenodo.22853818) (release 1.0) | exists; the latest release gets its own DOI with the annual release (roadmap 27.7) |
| Record-count denominators for ALL dicts (not just 3) | [`dict_record_counts.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/dict_record_counts.csv) — 44 csl-orig v02 dictionaries | exists (H1477) |
| Record-linkage of the two eras' headwords, with a measured false-match rate | [`scripts/headword_linkage.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/headword_linkage.py) + [`linkage_ladder.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/linkage_ladder.csv) + [`headword_key_collisions.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/headword_key_collisions.csv) | exists (H1477) |
| Within-era corrector-pair recapture (validates against the two-era design) | [`scripts/corrector_recapture.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/corrector_recapture.py) + [`reports/corrector_recapture.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/corrector_recapture.md) | exists (H1477) |
| Below-floor estimator comparison + calibrated bands (four candidate families scored against pw/mw/cae/bur under a pre-registered rule) | [`scripts/lowm_estimators.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/lowm_estimators.py) + [`reports/error_recapture_lowm.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture_lowm.md) + [`error_recapture_calibrated.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/error_recapture_calibrated.csv) | exists (H3986) |
| External validation: error rate on a random record sample vs model prediction | — | needs deriving + HUMAN annotation (small gold sample; ties into the A12 second-annotator recruit) — the one gate between 3/5 and 4/5 |

## Outline

- **Introduction** — proofreading endpoints are unknown for every retro-digitised dictionary; correction logs are by-catch data that can answer it.
- **Related work** — mark–recapture beyond ecology: software defect estimation (capture–recapture code review), record-linkage census estimation, OCR error-rate estimation; digital-lexicography quality literature (link to A12's related-work base).
- **Data** — the OBS-T corpus, two-era structure, site definition (dict + headword record).
- **Method I: linkage** — the two eras' orthographies; the key ladder (`exact` → `clean` → `repair` → `form_key` → `norm` → `ed1`); the two offline false-match measurements (key-collision rate against the dictionary's own inventory; attestation test on the matched pairs); why the length-preserving fold is the operating level and why edit distance is not. The section doubles as a transferable warning for record linkage over any morphologically dense headword list.
- **Method II: estimation** — Chapman estimator, CI; assumption violations stated as first-class results (sequential occasions, heterogeneous catchability, imperfect closure) with bias directions; record-count capping; Chao scenario as range end.
- **Method III: the second design** — correctors within one era as occasions; identity resolution (aliases, joint cells); pairwise Chapman and Chao2 incidence; what the comparison can and cannot settle.
- **Results** — per-dictionary estimates; the near-disjointness of the two eras as the central empirical fact; the non-estimable dictionaries as a finding about effort concentration; the two designs side by side.
- **Sensitivity** — component-in-key, campaign exclusion, exact-vs-linked join, joint-cell treatment.
- **Implications** — planning correction campaigns; what "done" could mean for CDSL; transferability to other correction-logged editions.

## Results tables

Two tables, deliberately kept apart. The first carries mark–recapture estimates; the
second carries numbers that are *not* mark–recapture estimates and must never be read as
if they were. Keeping them in one table with a flag column would invite exactly that
misreading, which is why they are separated here and why the second carries its warrant in
its own caption (MG ruling, 06-09-2026: «в таблицу» — the calibrated bands are published,
in a table of their own).

**Table 1. Chapman mark–recapture estimates, dictionaries at or above the m ≥ 10 recapture
floor.** N̂ is the Chapman bias-corrected Lincoln–Petersen estimate over the two correction
eras (2014–2019 web-form submissions; 2019–2026 git commits), joined at the `form_key`
linkage level; the interval is the Chapman CI. BEN is capped at its own record count.
All figures use release 1.3 of the corpus, which reads the form-era headwords and the corrected
words in the right spelling and in full ([#121](https://github.com/sanskrit-lexicon/csl-observatory/issues/121), [#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415), [#421](https://github.com/sanskrit-lexicon/csl-observatory/issues/421)). Release 1.0 misread 14,750
headwords, hid recaptures (PW 196, now 363) and gave estimates up to 1.8 times as high.
Source: [`error_recapture.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/error_recapture.csv).

| Dict | n₁ (form era) | n₂ (git era) | m | Sites seen | N̂ | 95% CI | Corrected | Remaining |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| PW | 9,836 | 1,369 | 363 | 10,842 | 37,023 | 33,829–40,217 | 29.3 % | 26,181 |
| MW | 1,610 | 5,575 | 175 | 7,010 | 51,038 | 44,055–58,022 | 13.7 % | 44,028 |
| CAE | 2,235 | 339 | 24 | 2,550 | 30,409 | 19,221–41,597 | 8.4 % | 27,859 |
| BUR | 961 | 883 | 67 | 1,777 | 12,505 | 9,772–15,238 | 14.2 % | 10,728 |
| BEN | 613 | 600 | 15 | 1,198 | 17,310 (capped) | 12,388–17,310 | 6.9 % | 16,112 |

**Table 2. Calibrated below-floor estimates — NOT mark–recapture estimates.** Each N̂ here is
a raw Chapman value divided by a measured small-sample correction factor, not an estimate
any recapture estimator produced. The factor is the median downward shift Chapman shows
when PW, MW, CAE and BUR — the only four dictionaries with an uncapped Chapman estimate — are
thinned to the same recapture count: ×0.54 at m = 1, ×0.71 at m = 2, ×0.86 at m = 5. The
calibration rests on those **four dictionaries only**; it generalises because the four
agree to within ×1.11 at m = 1 and ×1.08 from m = 2 up. CAE is a real test of it: the calibration was first
built on three, and CAE became the fourth when release 1.1 took it off its cap. The
band is the 5–95 % range of the thinning distribution, capped at the dictionary's
record count where that binds (WIL, AP, YAT). These thirteen are
the dictionaries that gain a genuinely new bounded estimate; nine further dictionaries with
1 ≤ m < 10 cap out at their own record count and are reported as *unproofread* rather than
estimated, and the 15 dictionaries with m = 0 are not estimated at all. Source:
[`error_recapture_calibrated.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/error_recapture_calibrated.csv),
method in [`reports/error_recapture_lowm.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture_lowm.md).

| Dict | m | Sites seen | Chapman raw | Factor | N̂ calibrated | Band | Corrected | Remaining |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| WIL | 4 | 2,190 | 27,289 | ×0.830 | 32,874 | 16,262–44,577 | 6.7 % | 30,684 |
| AP | 8 | 1,605 | 62,549 | ×0.924 | 67,657 | 39,556–90,843 | 2.4 % | 66,052 |
| SKD | 4 | 719 | 14,999 | ×0.830 | 18,069 | 8,938–30,696 | 4.0 % | 17,350 |
| YAT | 3 | 631 | 24,158 | ×0.790 | 30,583 | 15,276–45,206 | 2.1 % | 29,952 |
| BHS | 1 | 304 | 4,277 | ×0.538 | 7,954 | 3,735–16,068 | 3.8 % | 7,650 |
| STC | 5 | 256 | 2,736 | ×0.858 | 3,188 | 1,676–5,305 | 8.0 % | 2,932 |
| IEG | 3 | 234 | 3,198 | ×0.790 | 4,049 | 2,023–7,237 | 5.8 % | 3,815 |
| AE | 2 | 211 | 1,181 | ×0.709 | 1,665 | 635–3,220 | 12.7 % | 1,454 |
| MWE | 1 | 154 | 3,079 | ×0.538 | 5,726 | 2,689–11,567 | 2.7 % | 5,572 |
| VEI | 3 | 150 | 1,462 | ×0.790 | 1,850 | 924–3,307 | 8.1 % | 1,700 |
| INM | 3 | 141 | 1,121 | ×0.790 | 1,419 | 709–2,537 | 9.9 % | 1,278 |
| PE | 1 | 86 | 884 | ×0.538 | 1,644 | 772–3,321 | 5.2 % | 1,558 |
| MCI | 1 | 72 | 512 | ×0.538 | 952 | 447–1,923 | 7.6 % | 880 |

The bands are wide by construction and should be quoted as bands, never as point
estimates: on the "corrected" column they run 2.3–8.0 % for SKD and 6.6–33.2 % for AE. What
Table 2 supports is a planning statement — every one of these thirteen dictionaries is early in
its correction life — not a per-dictionary figure of record.

## Comparanda / literature

- Eick, Loader et al. on capture–recapture for software-inspection defect estimation (the closest methodological analog: reviewers = correctors).
- Chao (1987), Chapman (1951) — estimator sources.
- Piotrowski (2012), Reul et al. (2019) on OCR/digitisation error rates — the field the number lands in.

## Venue candidates

Digital Scholarship in the Humanities, or International Journal of Lexicography (methods note); LREC-COLING resource-paper track if bundled with A12's corpus release. Serious shortlist = `/venue-scout A48` later.

## Open questions

- **The "more estimable dictionaries" bet did not pay off the way it was framed.** The linkage was expected to lift several dictionaries over the m ≥ 10 recapture floor; under a key with a measured false-match rate it lifts exactly one (CAE, m 2 → 24). Reading the words in the right spelling did more than any key: it doubled the exact matches in PW (169 → 361) and brought in BEN. Raising the others would need a key that merges distinct lemmas, and the measurement says what that costs. The finding stands on its own — the two eras really are near-disjoint — but it means the two-era design will not scale to the whole CDSL, and the within-era design is the more promising route for the remaining dictionaries.
- **"Use a different estimator for the rest" is now answered, and the answer is mostly no** (H3986, 06-09-2026 — [`reports/error_recapture_lowm.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/error_recapture_lowm.md)). Four candidate families were scored against pw, mw, cae and bur under a rule fixed before the numbers were read. Every estimator that *borrows strength across dictionaries* — pooled prevalence, correction-density extrapolation — misses the known answers by ×0.45 to ×3.01, and the reason is structural rather than technical: error-site prevalence across the four dictionaries where the truth is known spans a factor of 4.3, so the exchangeability those estimators require is false. Chao2 over the two eras and Chao2 over correctors fail too (×1.01–×2.34, ×1.58–×2.59). An empirical-Bayes shrinkage estimator passed the rule and was rejected on inspection: its prior contributes under 8% of the estimate, so it is Lincoln–Petersen in disguise and needs exactly the overlap the below-floor dictionaries lack. **This is a publishable negative result with a control** — it converts "we need a better estimator" into a measured ceiling.
- **The m ≥ 10 floor itself turned out to be the softer target, and this is the paper's second methodological result.** Thinning pw, mw, cae and bur to sub-floor sample sizes shows Chapman is not incoherent below the threshold but median-shifted by a factor that depends on the sample size and almost not at all on the dictionary (×0.54 at m = 1, ×0.71 at m = 2, ×0.86 at m = 5; the four agree within 11% at m = 1 and 8% from m = 2 up). Dividing the measured shift out gives thirteen dictionaries (`wil`, `ap`, `skd`, `yat`, `bhs`, `stc`, `ieg`, `ae`, `mwe`, `vei`, `inm`, `pe`, `mci`) their first bounded estimate, and labels nine more unproofread on the cap argument. The 15 dictionaries with m = 0 remain unreachable by any estimator over these events — that is a data limit, not a method gap, and the paper should say so rather than leave it open. Generalisable claim for the methods literature: **a recapture floor should be published as a calibrated correction curve, not as a discard threshold.** Whether the calibrated bands belong in the paper's tables at all was a genuine editorial fork — a calibrated band is not a recapture estimate, and a reviewer may read it as one despite a label. **Ruled 06-09-2026 (MG, «в таблицу»): they are published**, as Table 2 above — a table of their own, with the calibration and its basis stated in the caption rather than in a footnote, so the claim and its warrant sit in one eyeline. The stated condition for reversing it was a fourth Chapman-computable dictionary whose median shift falls outside the ×1.09 band. Release 1.1 supplied that dictionary (`cae`, off its cap, now ~30,409), and it falls inside. On releases 1.2 and 1.3 the four spread ×1.11 at m = 1, a little over that band; the two ends are `mw` and `bur`, not `cae`.
- **Structured division of labour** is not repaired by any incidence estimator: if two correctors split a dictionary alphabetically they are not sampling one population. Measuring the overlap structure of corrector territories is the natural next step.
- **External validation** (a small annotated random sample against the model's predicted error rate) remains the one thing no amount of re-analysis of the correction log can substitute for.

## Provenance

Restated again 27-12-2026 by Opus 5.6 (`claude-opus-5-6`) on release 1.3, which brings back text that was cut off corrected words ([#421](https://github.com/sanskrit-lexicon/csl-observatory/issues/421)). 52 more records count as corrected. PW rises from ~36,936 to ~37,023 and CAE from ~30,341 to ~30,409; MW and BUR stay the same.

Restated again 27-12-2026 by Opus 5.6 (`claude-opus-5-6`) on release 1.2, which corrects the old and new words of the form era ([#415](https://github.com/sanskrit-lexicon/csl-observatory/issues/415)). More events are now known to correct the headword itself (8,401, were 4,947), so more records are found in both eras. MW rises from ~48,026 to ~51,038; the other estimates move by less than 5%.

Restated 27-12-2026 by Opus 5.6 (`claude-opus-5-6`) on release 1.1 of the corpus, which corrects the spelling of 14,750 form-era headwords ([#121](https://github.com/sanskrit-lexicon/csl-observatory/issues/121)). Every figure above changed; the notes below describe the state on their own dates.

Scaffolded 03-07-2026 by Fable 5 (`claude-fable-5`) executing [H089](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H089-Fable_csl-observatory_obs_capture_recapture_03.07.26.md); analysis shipped same session (commit `acd8687`).

Tabled 06-09-2026 by Opus 5 (`claude-opus-5`): the **Results tables** section above, on MG's ruling «в таблицу» that day. Table 1 restates the Chapman estimates; Table 2 publishes the five calibrated below-floor bands separately, with the calibration's three-dictionary basis and its ×1.09 agreement band in the caption rather than a footnote. The separation is the substance of the ruling's execution — a calibrated band is arithmetic on a Chapman value, not an estimator's output, and one table with a flag column would have blurred that.

Extended 06-09-2026 by Opus 5 (`claude-opus-5`) executing [H3986](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H3986-Opus_csl-observatory_error-population-low-recapture-estimator_03.09.26.md): the below-floor estimator comparison against a pre-registered rule, the censoring stress test with Chapman as its control, and the calibrated bands. Readiness held at 3/5 — this closes a stated open question and adds a second methodological result, but external validation remains the gate to 4/5.

Extended 27-07-2026 by Opus 5 1M (`claude-opus-5[1m]`) executing [H1477](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H1477-Opus_csl-observatory_capture-recapture-fuzzy-linkage-corrector-pair_22.07.26.md): the measured record-linkage ladder, the record-count sweep over all 44 csl-orig v02 dictionaries, and the within-era corrector-pair design. Readiness 2/5 → 3/5 (all three of the criteria stated for that step are now met; external validation is the remaining gate).

_Dr. Mārcis Gasūns_
