# CDSL ecosystem dashboard

**Snapshot date**: 2026-12-28 · **Fetched**: 2026-12-28T15:56:22.099247Z · **Snapshot**: `csl-obs/org-live@1.0.0` (as of 2026-12-28)

## Headline numbers

| Metric | Value |
|---|---|
| Repositories in `sanskrit-lexicon` | 89 |
| Repositories with issues enabled | 89 |
| Total issues (incl. closed) | 9,487 |
| Total pull requests | 3,684 |
| Total commits in default branches | 16,092 |
| Distinct contributors (commit authors + issue authors) | 75 |
| Triaged repositories (taxonomy applied) | 63 |

## Issue type distribution across all triaged repos

| Type | Count | % of typed issues |
|---|---:|---:|
| `link-target` | 106 | 2.4 % |
| `link-splitting` | 10 | 0.2 % |
| `markup` | 332 | 7.6 % |
| `text-correction` | 2884 | 65.9 % |
| `content-enhancement` | 323 | 7.4 % |
| `encoding` | 73 | 1.7 % |
| `scan-quality` | 46 | 1.1 % |
| `bug` | 321 | 7.3 % |
| `question` | 282 | 6.4 % |

```mermaid
pie title Issue type distribution
    "link-target" : 106
    "link-splitting" : 10
    "markup" : 332
    "text-correction" : 2884
    "content-enhancement" : 323
    "encoding" : 73
    "scan-quality" : 46
    "bug" : 321
    "question" : 282
```

## Type × repository heatmap

| Type | ACC | AMAR | AP | AP90 | ApteES | ArabicInSanskrit | BEN | BHS | BOP | BOR | BUR | CAE | CCS | COLOGNE | DCS | FRI | GRA | GreekInSanskrit | IEG | INM | KNA | KOW | KRM | LRV | MCI | MD | MW72 | MWS | MWinflect | PUI | PWG | PWK | SCH | SHS | SKD | STC | VCP | VEI | WIL | Wil-YAT | alternateheadwords | cologne-stardict | csl-apidev | csl-app | csl-corrections | csl-devanagari | csl-doc | csl-inflect | csl-kale | csl-ldev | csl-lnum | csl-lslink | csl-newsletter | csl-observatory | csl-orig | csl-pywork | csl-sqlite | csl-westergaard | hwnorm1 | hwnorm2 | literarysource | mw-dev | rvlinks | total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `link-target` | 0 | 0 | 2 | 3 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 74 | 7 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **106** |
| `link-splitting` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 8 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **10** |
| `markup` | 12 | 1 | 20 | 10 | 6 | 0 | 12 | 4 | 1 | 1 | 1 | 1 | 1 | 9 | 1 | 3 | 8 | 0 | 0 | 4 | 0 | 0 | 1 | 11 | 1 | 3 | 1 | 54 | 0 | 0 | 38 | 57 | 5 | 1 | 2 | 2 | 4 | 1 | 6 | 3 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **332** |
| `text-correction` | 0 | 0 | 2 | 4 | 3 | 0 | 0 | 1 | 4 | 1 | 3 | 1 | 0 | 0 | 1 | 0 | 6 | 0 | 0 | 1 | 0 | 0 | 0 | 3 | 0 | 4 | 1 | 46 | 0 | 1 | 7 | 9 | 0 | 0 | 4 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 130 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2645 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **2884** |
| `content-enhancement` | 2 | 0 | 3 | 6 | 2 | 0 | 3 | 2 | 1 | 0 | 2 | 2 | 1 | 125 | 1 | 5 | 15 | 0 | 1 | 3 | 1 | 1 | 3 | 3 | 0 | 6 | 0 | 30 | 0 | 0 | 22 | 23 | 4 | 1 | 5 | 1 | 7 | 0 | 10 | 1 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **323** |
| `encoding` | 1 | 0 | 2 | 4 | 0 | 0 | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 5 | 0 | 1 | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 10 | 0 | 2 | 11 | 1 | 2 | 1 | 2 | 0 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **73** |
| `scan-quality` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 5 | 3 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **46** |
| `bug` | 0 | 1 | 3 | 1 | 2 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 40 | 1 | 1 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 1 | 0 | 19 | 0 | 0 | 16 | 4 | 0 | 0 | 2 | 0 | 5 | 0 | 1 | 0 | 1 | 13 | 13 | 4 | 39 | 9 | 3 | 1 | 2 | 6 | 0 | 0 | 0 | 2 | 85 | 17 | 0 | 1 | 4 | 0 | 0 | 1 | 1 | **321** |
| `question` | 4 | 0 | 2 | 3 | 2 | 3 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 79 | 1 | 0 | 1 | 3 | 1 | 2 | 0 | 0 | 0 | 5 | 1 | 0 | 2 | 22 | 8 | 1 | 12 | 10 | 1 | 1 | 4 | 0 | 6 | 0 | 0 | 0 | 5 | 1 | 4 | 1 | 46 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 38 | 2 | 0 | 0 | 3 | 0 | 0 | 2 | 0 | **282** |

## Activity by year

| Year | Commits | Issues opened | Issues closed |
|---|---:|---:|---:|
| 2014 | 125 | 190 | 65 |
| 2015 | 420 | 271 | 170 |
| 2016 | 396 | 175 | 140 |
| 2017 | 276 | 268 | 130 |
| 2018 | 152 | 98 | 30 |
| 2019 | 417 | 246 | 144 |
| 2020 | 631 | 470 | 485 |
| 2021 | 1705 | 639 | 485 |
| 2022 | 707 | 451 | 382 |
| 2023 | 580 | 534 | 542 |
| 2024 | 620 | 372 | 381 |
| 2025 | 873 | 1169 | 213 |
| 2026 | 9190 | 920 | 1898 |

## Top contributors (by commits)

| Real name | GitHub | Role | Commits | Repos | Span | Lines + / − |
|---|---|---|---:|---:|---|---:|
| Mārcis Gasūns | [@gasyoun](https://github.com/gasyoun) | lead | 5,463 | 77 | 2014-01 → 2026-12 | +45,230,694 / −2,835,928 |
| Jim Funderburk | [@funderburkjim](https://github.com/funderburkjim) | maintainer | 2,615 | 55 | 2014-01 → 2026-09 | +54,147,070 / −4,989,564 |
| drdhaval2785@gmail.com | [@drdhaval2785@gmail.com](https://github.com/drdhaval2785@gmail.com) | contributor | 2,186 | 10 | 2015-11 → 2026-12 | +0 / −0 |
| funderburkjim@gmail.com | [@funderburkjim@gmail.com](https://github.com/funderburkjim@gmail.com) | contributor | 2,008 | 6 | 2014-01 → 2026-07 | +0 / −0 |
| Dhaval Patel | [@drdhaval2785](https://github.com/drdhaval2785) | core | 1,671 | 33 | 2015-11 → 2026-12 | +24,275,800 / −5,408,666 |
| gasyoun@users.noreply.github.com | [@gasyoun@users.noreply.github.com](https://github.com/gasyoun@users.noreply.github.com) | contributor | 623 | 10 | 2015-02 → 2026-12 | +0 / −0 |
| dependabot[bot] | [@dependabot[bot]](https://github.com/dependabot[bot]) | contributor | 375 | 75 | 2026-05 → 2026-12 | +1,715 / −1,111 |
| drdhaval2785gmail.com | [@drdhaval2785gmail.com](https://github.com/drdhaval2785gmail.com) | contributor | 344 | 1 | 2026-03 → 2026-11 | +0 / −0 |
| GitHub Actions (bot) | [@github-actions[bot]](https://github.com/github-actions[bot]) | bot | 230 | 3 | 2026-04 → 2026-12 | +2,589,473 / −328,007 |
| gasyoun@ya.ru | [@gasyoun@ya.ru](https://github.com/gasyoun@ya.ru) | contributor | 226 | 10 | 2014-01 → 2026-12 | +0 / −0 |
| Anna Rybakova | [@AnnaRybakovaT](https://github.com/AnnaRybakovaT) | occasional | 82 | 11 | 2020-12 → 2023-06 | +67,265 / −4,309 |
| GitHub Actions (bot) | [@actions-user](https://github.com/actions-user) | bot | 47 | 4 | 2026-04 → 2026-12 | +67,902 / −39,708 |
| 49699333+dependabot[bot]@users.noreply.github.com | [@49699333+dependabot[bot]@users.noreply.github.com](https://github.com/49699333+dependabot[bot]@users.noreply.github.com) | contributor | 44 | 10 | 2026-06 → 2026-12 | +0 / −0 |
| 75209130+Andhrabharati@users.noreply.github.com | [@75209130+Andhrabharati@users.noreply.github.com](https://github.com/75209130+Andhrabharati@users.noreply.github.com) | contributor | 38 | 1 | 2021-01 → 2021-03 | +0 / −0 |
| (misconfigured git client) | [@you@example.com](https://github.com/you@example.com) | occasional | 30 | 5 | 2021-01 → 2021-09 | +11,395 / −8,887 |
| actions@github.com | [@actions@github.com](https://github.com/actions@github.com) | contributor | 26 | 1 | 2026-04 → 2026-12 | +0 / −0 |
| Nagabhushana Rao | [@Andhrabharati](https://github.com/Andhrabharati) | core | 24 | 2 | 2021-05 → 2023-04 | +1,374,787 / −226,487 |
| Scott Rhodes | [@aumsanskrit](https://github.com/aumsanskrit) | contributor | 17 | 1 | 2024-01 → 2024-01 | +0 / −0 |
| shenyileirob | [@shenyileirob](https://github.com/shenyileirob) | occasional | 8 | 1 | 2024-01 → 2025-11 | +0 / −0 |
| root@localhost.localdomain | [@root@localhost.localdomain](https://github.com/root@localhost.localdomain) | occasional | 5 | 3 | 2019-10 → 2019-10 | +3 / −3 |

## Per-repository summary

| Repo | Commits | Issues | Open | Closed | Triaged | First | Last |
|---|---:|---:|---:|---:|:---:|---|---|
| [csl-orig](https://github.com/sanskrit-lexicon/csl-orig) | 2,363 | 2816 | 31 | 2785 | ✓ | 2019-07-20 | 2026-12-14 |
| [csl-corrections](https://github.com/sanskrit-lexicon/csl-corrections) | 1,299 | 404 | 86 | 318 | ✓ | 2019-12-16 | 2026-12-28 |
| [csl-atlas](https://github.com/sanskrit-lexicon/csl-atlas) | 968 | 66 | 4 | 62 |  | 2026-05-23 | 2026-12-28 |
| [cologne-stardict](https://github.com/sanskrit-lexicon/cologne-stardict) | 900 | 48 | 2 | 46 | ✓ | 2017-04-04 | 2026-12-27 |
| [csl-apidev](https://github.com/sanskrit-lexicon/csl-apidev) | 844 | 70 | 19 | 51 | ✓ | 2018-04-17 | 2026-12-28 |
| [csl-observatory](https://github.com/sanskrit-lexicon/csl-observatory) | 818 | 63 | 15 | 48 | ✓ | 2026-05-07 | 2026-12-28 |
| [CORRECTIONS](https://github.com/sanskrit-lexicon/CORRECTIONS) | 739 | 443 | 0 | 443 |  | 2014-09-29 | 2026-12-27 |
| [MWS](https://github.com/sanskrit-lexicon/MWS) | 650 | 221 | 34 | 187 | ✓ | 2014-01-16 | 2026-12-28 |
| [csl-pywork](https://github.com/sanskrit-lexicon/csl-pywork) | 630 | 60 | 4 | 56 | ✓ | 2019-07-20 | 2026-12-28 |
| [PWG](https://github.com/sanskrit-lexicon/PWG) | 589 | 199 | 31 | 168 | ✓ | 2014-09-25 | 2026-12-28 |
| [PWK](https://github.com/sanskrit-lexicon/PWK) | 363 | 117 | 35 | 82 | ✓ | 2014-11-08 | 2026-12-28 |
| [csl-guides](https://github.com/sanskrit-lexicon/csl-guides) | 341 | 37 | 2 | 35 |  | 2026-06-13 | 2026-12-28 |
| [COLOGNE](https://github.com/sanskrit-lexicon/COLOGNE) | 330 | 473 | 171 | 302 | ✓ | 2014-01-14 | 2026-12-28 |
| [csl-standards](https://github.com/sanskrit-lexicon/csl-standards) | 294 | 16 | 4 | 12 |  | 2026-06-04 | 2026-12-28 |
| [hwnorm1](https://github.com/sanskrit-lexicon/hwnorm1) | 264 | 21 | 12 | 9 | ✓ | 2015-11-19 | 2026-12-28 |
| [csl-app](https://github.com/sanskrit-lexicon/csl-app) | 227 | 43 | 1 | 42 | ✓ | 2026-03-18 | 2026-11-12 |
| [csl-devanagari](https://github.com/sanskrit-lexicon/csl-devanagari) | 223 | 43 | 13 | 30 | ✓ | 2021-09-02 | 2026-12-27 |
| [BEN](https://github.com/sanskrit-lexicon/BEN) | 179 | 28 | 5 | 23 | ✓ | 2020-04-30 | 2026-12-28 |
| [AP](https://github.com/sanskrit-lexicon/AP) | 179 | 35 | 11 | 24 | ✓ | 2025-07-06 | 2026-10-26 |
| [LRV](https://github.com/sanskrit-lexicon/LRV) | 175 | 32 | 3 | 29 | ✓ | 2022-09-20 | 2026-12-27 |
| [VCP](https://github.com/sanskrit-lexicon/VCP) | 162 | 32 | 18 | 14 | ✓ | 2014-01-22 | 2026-10-27 |
| [sanskrit-util](https://github.com/sanskrit-lexicon/sanskrit-util) | 146 | 14 | 0 | 14 |  | 2026-06-15 | 2026-12-26 |
| [GRA](https://github.com/sanskrit-lexicon/GRA) | 132 | 40 | 10 | 30 | ✓ | 2015-01-04 | 2026-12-28 |
| [alternateheadwords](https://github.com/sanskrit-lexicon/alternateheadwords) | 130 | 25 | 18 | 7 | ✓ | 2016-10-01 | 2026-10-26 |
| [MWinflect](https://github.com/sanskrit-lexicon/MWinflect) | 130 | 50 | 48 | 2 | ✓ | 2018-10-16 | 2026-12-28 |
| [MD](https://github.com/sanskrit-lexicon/MD) | 117 | 16 | 6 | 10 | ✓ | 2020-04-17 | 2026-10-26 |
| [csl-json](https://github.com/sanskrit-lexicon/csl-json) | 115 | 9 | 0 | 9 |  | 2021-08-16 | 2026-12-27 |
| [WIL](https://github.com/sanskrit-lexicon/WIL) | 107 | 19 | 12 | 7 | ✓ | 2014-12-28 | 2026-10-26 |
| [csl-inflect](https://github.com/sanskrit-lexicon/csl-inflect) | 99 | 21 | 12 | 9 | ✓ | 2019-11-27 | 2026-12-28 |
| [PUI](https://github.com/sanskrit-lexicon/PUI) | 99 | 4 | 2 | 2 | ✓ | 2026-04-05 | 2026-10-27 |
| [SKD](https://github.com/sanskrit-lexicon/SKD) | 90 | 20 | 11 | 9 | ✓ | 2014-07-19 | 2026-12-28 |
| [AP90](https://github.com/sanskrit-lexicon/AP90) | 87 | 32 | 14 | 18 | ✓ | 2020-03-14 | 2026-12-14 |
| [csl-ldev](https://github.com/sanskrit-lexicon/csl-ldev) | 84 | 9 | 7 | 2 | ✓ | 2021-10-05 | 2026-10-27 |
| [sanskrit-lexicon.github.io](https://github.com/sanskrit-lexicon/sanskrit-lexicon.github.io) | 83 | 0 | 0 | 0 |  | 2015-11-24 | 2026-12-28 |
| [ApteES](https://github.com/sanskrit-lexicon/ApteES) | 76 | 17 | 2 | 15 | ✓ | 2014-07-15 | 2026-10-26 |
| [BOP](https://github.com/sanskrit-lexicon/BOP) | 76 | 9 | 1 | 8 | ✓ | 2022-05-02 | 2026-12-28 |
| [BHS](https://github.com/sanskrit-lexicon/BHS) | 74 | 8 | 4 | 4 | ✓ | 2016-01-02 | 2026-10-26 |
| [mw-dev](https://github.com/sanskrit-lexicon/mw-dev) | 74 | 23 | 16 | 7 | ✓ | 2023-01-19 | 2026-12-25 |
| [SCH](https://github.com/sanskrit-lexicon/SCH) | 72 | 12 | 4 | 8 | ✓ | 2014-01-15 | 2026-12-28 |
| [csl-newsletter](https://github.com/sanskrit-lexicon/csl-newsletter) | 72 | 4 | 2 | 2 | ✓ | 2021-09-13 | 2026-10-26 |
| [csl-lnum](https://github.com/sanskrit-lexicon/csl-lnum) | 72 | 4 | 1 | 3 | ✓ | 2021-10-02 | 2026-10-27 |
| [CAE](https://github.com/sanskrit-lexicon/CAE) | 70 | 4 | 3 | 1 | ✓ | 2020-04-12 | 2026-12-28 |
| [BUR](https://github.com/sanskrit-lexicon/BUR) | 68 | 6 | 1 | 5 | ✓ | 2020-04-09 | 2026-12-28 |
| [csl-pyutil](https://github.com/sanskrit-lexicon/csl-pyutil) | 65 | 6 | 0 | 6 |  | 2026-07-14 | 2026-12-28 |
| [hwnorm2](https://github.com/sanskrit-lexicon/hwnorm2) | 64 | 5 | 4 | 1 | ✓ | 2020-02-01 | 2026-12-10 |
| [csl-doc](https://github.com/sanskrit-lexicon/csl-doc) | 62 | 6 | 2 | 4 | ✓ | 2018-10-23 | 2026-10-26 |
| [csl-santam](https://github.com/sanskrit-lexicon/csl-santam) | 57 | 4 | 0 | 4 |  | 2015-06-02 | 2026-12-28 |
| [PD](https://github.com/sanskrit-lexicon/PD) | 56 | 1 | 1 | 0 |  | 2026-07-21 | 2026-12-27 |
| [SHS](https://github.com/sanskrit-lexicon/SHS) | 54 | 4 | 3 | 1 | ✓ | 2025-12-22 | 2026-10-27 |
| [VEI](https://github.com/sanskrit-lexicon/VEI) | 53 | 2 | 1 | 1 | ✓ | 2016-01-02 | 2026-12-28 |
| [KRM](https://github.com/sanskrit-lexicon/KRM) | 50 | 4 | 3 | 1 | ✓ | 2020-03-31 | 2026-12-28 |
| [CCS](https://github.com/sanskrit-lexicon/CCS) | 48 | 3 | 2 | 1 | ✓ | 2020-04-15 | 2026-12-28 |
| [BOR](https://github.com/sanskrit-lexicon/BOR) | 48 | 4 | 3 | 1 | ✓ | 2021-09-14 | 2026-10-26 |
| [INM](https://github.com/sanskrit-lexicon/INM) | 47 | 11 | 3 | 8 | ✓ | 2021-12-03 | 2026-10-26 |
| [STC](https://github.com/sanskrit-lexicon/STC) | 45 | 3 | 2 | 1 | ✓ | 2020-04-19 | 2026-12-28 |
| [MCI](https://github.com/sanskrit-lexicon/MCI) | 43 | 2 | 1 | 1 | ✓ | 2026-05-15 | 2026-12-28 |
| [literarysource](https://github.com/sanskrit-lexicon/literarysource) | 43 | 3 | 3 | 0 | ✓ | 2022-02-12 | 2026-12-01 |
| [FRI](https://github.com/sanskrit-lexicon/FRI) | 43 | 12 | 4 | 8 | ✓ | 2024-01-26 | 2026-10-26 |
| [ACC](https://github.com/sanskrit-lexicon/ACC) | 41 | 19 | 9 | 10 | ✓ | 2017-05-28 | 2026-12-28 |
| [temp_corrections_ap90](https://github.com/sanskrit-lexicon/temp_corrections_ap90) | 41 | 2 | 1 | 1 |  | 2021-01-13 | 2026-12-27 |
| [AMAR](https://github.com/sanskrit-lexicon/AMAR) | 40 | 3 | 2 | 1 | ✓ | 2024-01-30 | 2026-12-28 |
| [DCS](https://github.com/sanskrit-lexicon/DCS) | 39 | 5 | 5 | 0 | ✓ | 2014-01-17 | 2026-12-01 |
| [rvlinks](https://github.com/sanskrit-lexicon/rvlinks) | 38 | 2 | 1 | 1 | ✓ | 2018-08-29 | 2026-12-28 |
| [MW72](https://github.com/sanskrit-lexicon/MW72) | 36 | 6 | 1 | 5 | ✓ | 2014-08-24 | 2026-10-26 |
| [csl-lslink](https://github.com/sanskrit-lexicon/csl-lslink) | 35 | 2 | 2 | 0 | ✓ | 2026-03-31 | 2026-12-01 |
| [avlinks](https://github.com/sanskrit-lexicon/avlinks) | 30 | 1 | 1 | 0 |  | 2021-04-08 | 2026-12-01 |
| [csl-kale](https://github.com/sanskrit-lexicon/csl-kale) | 28 | 3 | 1 | 2 | ✓ | 2019-11-09 | 2026-12-27 |
| [csl-westergaard](https://github.com/sanskrit-lexicon/csl-westergaard) | 27 | 2 | 1 | 1 | ✓ | 2019-11-08 | 2026-12-27 |
| [KNA](https://github.com/sanskrit-lexicon/KNA) | 27 | 1 | 1 | 0 | ✓ | 2026-02-21 | 2026-12-27 |
| [Wil-YAT](https://github.com/sanskrit-lexicon/Wil-YAT) | 25 | 7 | 1 | 6 | ✓ | 2015-03-10 | 2026-12-27 |
| [KOW](https://github.com/sanskrit-lexicon/KOW) | 24 | 1 | 1 | 0 | ✓ | 2026-02-21 | 2026-10-26 |
| [GreekInSanskrit](https://github.com/sanskrit-lexicon/GreekInSanskrit) | 23 | 44 | 1 | 43 | ✓ | 2015-04-15 | 2026-12-23 |
| [csl-whitroot](https://github.com/sanskrit-lexicon/csl-whitroot) | 23 | 1 | 0 | 1 |  | 2019-11-08 | 2026-12-27 |
| [cologne-skills](https://github.com/sanskrit-lexicon/cologne-skills) | 21 | 0 | 0 | 0 |  | 2026-06-16 | 2026-12-27 |
| [csl-usage](https://github.com/sanskrit-lexicon/csl-usage) | 21 | 0 | 0 | 0 |  | 2026-11-09 | 2026-12-27 |
| [IEG](https://github.com/sanskrit-lexicon/IEG) | 20 | 2 | 1 | 1 | ✓ | 2026-06-24 | 2026-12-27 |
| [temp_corrections_mw](https://github.com/sanskrit-lexicon/temp_corrections_mw) | 19 | 2 | 1 | 1 |  | 2021-04-11 | 2026-12-27 |
| [csl-sqlite](https://github.com/sanskrit-lexicon/csl-sqlite) | 19 | 1 | 1 | 0 | ✓ | 2026-04-08 | 2026-12-04 |
| [ArabicInSanskrit](https://github.com/sanskrit-lexicon/ArabicInSanskrit) | 18 | 16 | 0 | 16 | ✓ | 2015-01-18 | 2026-10-26 |
| [sanskrit-fonts](https://github.com/sanskrit-lexicon/sanskrit-fonts) | 15 | 0 | 0 | 0 |  | 2018-09-05 | 2026-10-27 |
| [.github](https://github.com/sanskrit-lexicon/.github) | 9 | 0 | 0 | 0 |  | 2026-10-18 | 2026-12-27 |
| [pwg-ru-lod](https://github.com/sanskrit-lexicon/pwg-ru-lod) | 5 | 0 | 0 | 0 |  | 2026-10-11 | 2026-12-27 |
| [csl-homepage](https://github.com/sanskrit-lexicon/csl-homepage) | 0 | 0 | 0 | 0 |  | - | - |
| [csl-websanlexicon](https://github.com/sanskrit-lexicon/csl-websanlexicon) | 0 | 0 | 0 | 0 |  | - | - |

---
*Generated by `scripts/render_reports.py`. Data: `data/snapshots/2026-12-28/`. License: data CC BY-SA 4.0.*
