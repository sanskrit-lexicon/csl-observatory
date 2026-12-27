_Created: 13-06-2026 · Last updated: 27-12-2026_

# Surface, Not Substance: A Two-Axis Error Typology of Twelve Years of Correction to the Cologne Digital Sanskrit Lexicon

*Draft manuscript for a computational-linguistics / language-resource venue (target:
LREC-COLING; the* International Journal of Lexicography *as a metalexicographic
alternate). Empirical basis: the OBS-T correction-event track — the released corpus
[`correction_events_release.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_release.csv)
with its datasheet
([`docs/DATASHEET.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET.md)),
the design spec
([`docs/ERROR_TYPOLOGY_DESIGN.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/ERROR_TYPOLOGY_DESIGN.md)),
and the generated findings
([`reports/obs_t_typology.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_typology.md),
[`reports/obs_t_rigor.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_rigor.md),
[`reports/obs_t_robustness.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_robustness.md),
[`reports/obs_t_baselines.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines.md),
[`reports/obs_t_silver.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_silver.md)).
Process companion to the correction-sustainability finding OBS-Q
([`reports/obs_q_correction_sustainability.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_q_correction_sustainability.md));
lexicographic-structure companion to the* csl-atlas *microstructure papers. All counts
are those of [release 1.3](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/publication/e32-correction-events-release-1.3-2026-12-27/README.md)
of the 52,498-event corpus (27-12-2026) and are reproducible from committed data and
stdlib-only scripts. Since 28-07-2026 (H1759) this is the single canonical A12 manuscript; the earlier
one-axis draft at*
[`reports/obs_t_paper_draft.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_paper_draft.md)
*is retired.*

**Mārcis Gasūns**  
Independent Researcher  
ORCID: 0000-0003-4513-884X  
`sanskrit.research.institute@gmail.com`

---

## Abstract

I present a twelve-year, **52,498-event** corpus of corrections to the Cologne Digital
Sanskrit Lexicon (CDSL — 43 dictionaries, 208 corrector names, 2014–2026) and a
**two-axis typology** of the errors those corrections repair. Unifying a 2014–2019
correction-form archive with the 2019–2026 source git history, I normalise the Sanskrit
in every edit to IAST — which requires finding out, cell by cell, which transliteration
each volunteer typed, a finding in itself — and describe each correction on two orthogonal
axes: its **location** in the dictionary microstructure (headword, sense, citation, markup, …),
recovered by joining the edit to the XML-tagged source, and its **edit-type** (spelling,
punctuation, spacing, diacritic, …), read from a character-level edit-operation trace.
The two axes are orthogonal: a location-join and an edit-type heuristic that a
naïve single-axis design conflated agree only 0.1 % of the time, a near-zero I show to be
structural, not noise. Three results follow. **(H1)** Corrections are short — the median
edit distance is 2, and 64 % change at most two characters — and concentrate in
**sense** (47.7 % of located edits) and **headword** (24.9 %); the rate of small word
changes varies sharply by location (headword 88.9 %, sense 37.8 %, markup 5.2 %).
**(H2)** The location profile differs sharply by dictionary (χ² = 30,049.2, Cramér's
V = 0.439), also within the git years alone (V = 0.353). **(H3)** Over all twelve years
headword corrections seem to fall and markup corrections to rise, but this coincides with
the change of source from form to git in 2019: no trend is significant inside either source.
Among the consonant substitutions of the form years *b*/*v* leads. The location codebook is tested by a blind
cross-model double annotation of a frozen 390-event sample: Cohen κ = 0.906
(95 % CI 0.872–0.938) between two LLM annotators — agreement that shows the codebook
can be applied consistently, not that its labels are correct; no person has checked them.
I release the corpus with per-event evidence labels, three crosswalk typologies (ERRANT,
OCR, Katre textual-criticism), a temporal train/test split, and reference baselines for
error detection, correction and location classification. One caveat governs every reading:
these are *corrected* events — a measure of curatorial attention — not an error rate.

**Keywords:** error typology; digital lexicography; Sanskrit; correction corpus;
language resource; edit operations; diachronic analysis; ERRANT; Cologne Digital
Sanskrit Lexicon.

---

## 1. Introduction

Digitised historical dictionaries are corrected continuously after publication, and the
record of those corrections is itself a dataset — one that answers a question rarely
asked of a dictionary: not *what does it say* but *what was wrong with it, where, and how
did that change over time*. For the Cologne Digital Sanskrit Lexicon (CDSL), the largest
digital Sanskrit lexicographic resource, that record spans twelve years, two distinct
collection regimes (a public correction form, then a source git repository), forty-three
dictionaries and 208 corrector names. This paper assembles it into a single
typed corpus and reads an error typology off it.

The analysis is enabled by a data advantage particular to this project: I hold both the
corrections **and** the XML-tagged source files (`csl-orig`) locally, so each edit can be
located inside the dictionary microstructure it repairs — a headword versus a definition
versus a source citation — rather than treated as an undifferentiated string change. That
single capability is what turns a changelog into a typology.

My contributions are: (i) a unified, IAST-normalised, evidence-labelled corpus of 52,498
correction events with full provenance from two sources (§3); (ii) a **two-axis
typology** — *location* × *edit-type* — whose orthogonality I establish empirically
(§4); (iii) three tested findings on the shape, dictionary-dependence and diachrony of the
error profile (§5); and (iv) a released language resource with a temporal split and
reference baselines for Sanskrit error detection, correction and type classification (§6).
Throughout, I keep one caveat in view and return to it in §7: the corpus measures
*corrected* errors — where curators chose to act — not the latent error rate of any
dictionary.

## 2. Background and framing

**Two questions, two tracks.** A companion finding (OBS-Q) measures the correction
*process* — who corrects, when, and how fast. This paper (OBS-T) measures the corrected
*content* — what was wrong and where. The two share an identity-resolution layer (named,
alias-merged contributors) but answer different questions.

**Why two axes.** Error typologies in the adjacent literatures are single-axis by
construction: ERRANT (Bryant et al. 2017) types grammatical-error edits by an
operation × part-of-speech scheme; the OCR/digitisation literature types by
substitution/segmentation/reading-order; classical textual criticism (Katre 1941) types
by omission/addition/substitution/transposition. Each is a *kind-of-change* taxonomy. The
dictionary adds a second, orthogonal question those schemes do not ask — *which part of
the entry* was repaired — and I show (§4.3) that collapsing the two into one column, as my own first design did, is a measurable error. I therefore report the typology as
two axes and crosswalk the edit-type axis to all three external schemes so reviewers from
any tradition can read it.

**Adjacent correction corpora.** The nearest NLP resources are the English
grammatical-error corpora — the Cambridge Learner Corpus (Yannakoudakis et al. 2011),
the CoNLL-2014 shared task (Ng et al. 2014), and BEA-2019 (Bryant et al. 2019) — whose
parallel old/new pairs OBS-T's event schema mirrors, though the errors here arise from OCR
artifacts, transliteration inconsistency and a multi-script transcription history rather
than from learner grammar. OCR gold standards for historical documents (Springmann et
al. 2016; Clematide et al. 2016) share the concern with character-level noise but
operate at document level, without the entry-microstructure attribution that makes a
correction record readable as lexicography; Piotrowski (2012) identifies the
multi-script polyglot entry as the hardest class for automated processing, which is the CDSL record type. Digital-humanities correction logs (the DTA base format, Haaf et al.
2015; OCR4all, Reul et al. 2019) maintain comparable provenance chains for historical
German printing. On the lexicographic side, the structured-release formalisms of the
wordnet and OntoLex-Lemon communities (Bond and Paik 2012; McCrae et al. 2012) frame
CDSL as one of the largest open historical-dictionary corpora in that ecosystem; for
Sanskrit NLP the Digital Corpus of Sanskrit (Hellwig 2010–; Hellwig 2016) provides the
parsed-text complement — OBS-T contributes not the dictionaries' semantic content but
the *error signal* in their digitisation history.

**Post-correction lineage for the edit-type axis.** Because Axis B classifies *kind of
change* rather than *location*, it inherits directly from the OCR/digitisation
post-correction literature rather than from lexicography — and that literature has converged on the error granularity Axis B reports (spelling, diacritic, case,
spacing, punctuation, digit, transposition). Richter et al. (2018) correct a
low-resource historical corpus (Faroese) with a character-level HMM decoded by a
modified Viterbi search, escalating only the harder residual cases to a small set of
targeted heuristics — a two-tier design (cheap channel model first, human/heuristic
effort where it counts) that reduced word error rate from 7.6% to 1.3% at roughly 65
human-hours, comparable in spirit to my own edit-op trace plus crosswalk
fallback. Lyu et al. (2021) instead learn the character-substitution channel end-to-end
with a recurrent+convolutional network and a correction-aware loss. Both pre-date large
language models; more recently, Thomas et al. (2024) show an instruction-tuned Llama 2
correcting historical newspaper OCR at a 54.5% character-error-rate reduction against
23.3% for a fine-tuned BART baseline on BLN600, and Boros et al. (2024) benchmark
fourteen foundation LLMs across post-correction tasks spanning languages, periods, and
document types. I read this lineage as *prior art for what a corrector
looks like once an error is typed* — the CDSL is not OCR-sourced, but a large share of
its correction events (the spelling/diacritic/case/spacing/punctuation clusters that
dominate Axis B, §5.3) are the same class of small, local, channel-model-tractable
errors these systems target. The released baselines in §6 are deliberately the cheap
end of this spectrum (trigram LM, Norvig edit-1); the natural next step this typology
enables is applying a Viterbi- or neural-channel corrector of this kind per edit-type
cluster, using the location axis to decide where correction effort is worth spending.

**Relation to the lexicographic-structure work.** The *interpretation* of the location
axis — what it means that a dictionary's errors sit in its citations versus its
definitions — connects to the microstructure analyses in the sibling `csl-atlas` project
(citation registers, sense inheritance, indigenous microstructure). Here the object of
analysis is strictly the corrections and commits over the source text, in keeping with the
observatory's boundary rule; the structural reading is cross-linked, not duplicated.

## 3. Data

### 3.1 Two sources, one schema

Every event comes from one of two sources (Table 1) and is stamped with its
`source_layer`, so any figure can be sliced or audited by origin. The 2014–2019
correction-form export is the richer per event: it carries the corrector's own
free-text description. The `csl-orig` git history is the larger and extends the
record to the present. The two do not overlap: the last form row is dated 21-07-2019,
the first git row 04-11-2019.

**Table 1.** Sources of the events.

| Source | Rows | Era | Per-event richness |
|---|---:|---|---|
| Correction-form responses (`cfr.tsv`) | 24,441 | 2014–2019 | highest (old/new/type/who/when) |
| `csl-orig` git diffs | 28,057 | 2019–2026 | high (old/new from diff hunks) |

One row is one correction event: a dated old→new edit to a dictionary source, with
dictionary, headword, normalised old/new strings, a verbatim audit copy, an edit-op
trace, both typology axes, three crosswalk columns, the resolved corrector, and an
**evidence label** — `observed` (present in the source cell), `derived` (a deterministic
rule succeeded), or `inferred` (a heuristic). No figure in this paper hides that label.

Three constructions deserve note. **Exclusion of bulk edits:** the git rows come from
commits classified as corrections, and only from dictionary entry files. A commit that
changes more than 250 lines is treated as a reformatting and left out; this removes 304
commits. Repeated git events are then merged (28,314 → 28,057). **Identity
resolution:** the form archive records correctors by email or username, the git history
by committer; a manually curated alias map merges attested alias variants onto
canonical identities, leaving 208 release-safe corrector labels; historical aliases
whose identity is not attested remain separate labels rather than being guessed.
**Rows without a usable change:** in 310 form rows of PW the new text is only the machine
note `paren change(s)`. They are kept, but 258 of them count as spacing in Table 3
although the actual change was never recorded. In 14 further form rows the change shows
only in the typed text, not in IAST.

### 3.2 The encoding problem

Normalising the form archive to IAST is not a formality. Volunteers typed Sanskrit in
SLP1, the scheme of the source files, but also in Devanagari, in IAST and occasionally in
Harvard-Kyoto (`bharahezaravRtti` = *bharaheśaravṛtti*). Many cells hold no Sanskrit at
all: citations, abbreviations, and German or English words. SLP1 and Harvard-Kyoto use
the same letters with different values, so a wrong guess raises no error. It just gives
another word: `BAratI` is *bhāratī* in SLP1 and *Bāratī* in Harvard-Kyoto.

Release 1.0 of this corpus made that mistake: it read the roman cells as
Harvard-Kyoto. Since release 1.2 every form row carries a recorded reading with its
evidence — for example, that the corrected word is the headword of the very record the row
points to. In release 1.3, 14,506 of the 24,441 rows stay as typed, 6,643 are SLP1, 2,339
read the same in both schemes, 362 have only their marked Sanskrit converted, 275 are IAST,
263 Devanagari, 40 Harvard-Kyoto, and 13 are phrases in which single words are converted.
The headwords, decided separately, were wrong in 14,750 rows.

The size of the effect is itself a result. Between releases 1.0 and 1.3 the share of
events with a derived location rises from 64.3 % to 71.2 %, the headword share of the
located events from 17.3 % to 24.9 %, and "case" corrections all but vanish, from
3,813 to 17: they were misread SLP1 capitals and capitals in citations. A cross-dictionary
statistic over such an archive depends on settling the transliteration of each cell first,
and on recording how it was settled. The decisions are released with the corpus
([release notes](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/publication/e32-correction-events-release-1.3-2026-12-27/README.md)).

## 4. Method

### 4.1 The edit-operation trace

For every event I compute a Damerau–Levenshtein alignment over **NFD** characters — so a
diacritic is its own combining character and therefore its own edit — yielding a typed op
list (`sub`/`ins`/`del`/`transpose` × `diacritic`/`vowel`/`consonant`/`whitespace`/
`punctuation`/`digit`/…). This trace drives both the edit-type axis and the three external
crosswalks, and gives the edit-distance statistics of §5.4.

### 4.2 Axis A — location

Each event is attributed to the microstructure component it repairs by joining to the
`csl-orig` record and locating the changed text among its XML tags (`<k1>`/`<h>` →
headword, `<lex>` → grammar, `<ls>` → citation, definition prose → sense, tag delimiters
→ markup, …). On the **git layer the join is 100 % positional** — the changed source line
carries its own tags — so location is read off directly. On the **form layer only 38.1 %**
get a derived location, for two legacy-data reasons: the form's "L-code" cell
is free text, and the 2014-era sequential record ids have **drifted** against today's
sources (a form pointer to record 4477 once meant *utkaṇṭhā*; that slot now holds
*utkalaṃ*). The form also cannot show a `markup` location, because its cells carry the
corrected text and not the tags around it; §5.6 depends on this. Location is reported on **derived labels only** — join failures are labelled
`unattributed`, never guessed.

### 4.3 Why two axes, established empirically

My first design used a single "component" column, filling it from the location-join where
possible and from an edit-type heuristic otherwise. A human-free reliability check exposed
the mistake: on the 9,243 form events where both signals are available, they agree only
**0.1 %** of the time (9 of 9,243; [`obs_t_silver.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_silver.md)).
That near-zero is structural — the join answers *where* (a headword typo → `headword`)
while the heuristic answers *what kind* (a typo → `orthography`); they disagree because
they measure different things. The fix is the two-axis design: derive **location** from
the source join, keep **edit-type** in its own axis and in the ERRANT/OCR crosswalks, and
never file a type value into the location column. The 0.1 % is thus the measurement that justifies the paper's central methodological move, not a data-quality failure.

### 4.4 Crosswalks

The edit-type axis is additionally typed under three external schemes from the same op
trace: **ERRANT** (operation × unit), **OCR/digitisation** (substitution / segmentation /
insertion / deletion / transposition), and **textual criticism** (Katre 1941:
substitution / omission / addition / transposition, plus haplography / dittography /
metathesis). One corpus thus admits four readings.

### 4.5 Evaluation lineage

OBS-T label validation, its confusion/alignment analysis (§4.3), and any future
cross-dictionary sense/headword mapping are instances of the ELEXIS/GlobaLex
**Monolingual Word Sense Alignment (MWSA)** shared-task family (Ahmadi et al. 2020). Rather
than invent a bespoke validation method, I adopt the MWSA evaluation contract — a **frozen
sample, two annotators, Cohen's κ, and per-class precision/recall/F1** — with one
difference: both annotators are language models (§4.6). The harness
([`scripts/obs_t_gold.py`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/scripts/obs_t_gold.py))
implements the stratified sampling, blind annotation sheets, κ, and per-class P/R/F1 this
lineage prescribes. Naming the lineage here does not itself change what OBS-T releases: if a
cross-dictionary sense-alignment dataset is ever emitted from this corpus, the alignment
content routes to *csl-atlas*, with OBS-T keeping only the process metrics.

### 4.6 Validation: a frozen sample and cross-model agreement

The validation instrument is a frozen, stratified 390-event sample
([`validation/gold_sample.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/gold_sample.csv)),
drawn by component × `evidence_level` under the MWSA-style contract of §4.5. **All of its
labels were made by models.** No person has labelled or checked them, and none of the
figures below is an accuracy against human ground truth. The reference column holds 136
labels of a first machine pass and 254 labels taken over from the first of the two
annotators described next, where the first pass had used a retired one-axis vocabulary.
The automatic location of release 1.3 agrees with this column in 74.4 % of the
sample rows that have a derived label (n = 215) and in 1.9 % of those that do not (n = 162)
([`obs_t_validation.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_validation.md)).
This is why §5 reports location on derived labels only.

**Cross-model inter-annotator agreement (measured 21-07-2026).** Two fresh, mutually
blind annotation passes over all 390 rows were run by two LLM annotators from
different model families — Opus 4.8 (`claude-opus-4-8`) and Sonnet 5
(`claude-sonnet-5`) — against the location-axis codebook in
[`validation/COMPONENT_GUIDE.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/COMPONENT_GUIDE.md),
with all label columns and notes stripped from the input and row order shuffled (seed
20260721; every other random step in the pipeline also has a fixed seed).
Cross-model agreement on the 8-value location axis is **Cohen κ = 0.906 (95 %
bootstrap CI 0.872–0.938, 2,000 resamples; raw agreement 92.8 %, 362/390)**; at the
pre-registered coarser 4-group granularity κ = 0.896 [0.855–0.935]. Label stability was also measured: over three repeated runs on a fixed 30-row subsample the
flip-rate was 4.4 % and 5.6 % per annotator, below the pre-registered 10 % threshold.
The κ gate, granularity ladder, seeds and annotator models were pre-registered and
committed before either pass ran; the 28 disagreement rows and full statistics are
published
([`component_kappa_disagreements.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/component_kappa_disagreements.csv),
[`component_kappa_stats.json`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/component_kappa_stats.json)).
Two caveats. First, this is agreement between two LLM annotators: it
shows that the codebook can be executed and that its labels are stable across the two
models, not that the labels are right. Models can share a mistake. Second, the annotators
saw the sample as it was drawn, before release 1.1. They had the typed text next to the
converted text, but in 177 of the 213 form rows of the sample the headword or the words now
read differently, and the agreement has not been measured again on the corrected text.

**No error rate.** A model also read 120 random entries (20 from each of six dictionaries)
and flagged none ([`obs_t_errorbench.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_errorbench.md)).
How many errors it misses is unknown, so this says nothing about how many errors the
dictionaries still contain, and I claim no such rate.

## 5. Results

### 5.1 Headline

52,498 correction events over **2014-03-18 to 2026-05-30**, across 43 dictionaries and 208
corrector names; **71.2 % carry a derived (non-heuristic) label** (37,372 derived /
15,126 inferred). Where the form layer records a resolution date (1,580 rows), the median
correction latency is **12 days** (p90 73, max 447).

### 5.2 Axis A — where corrections land

On derived labels (n = 37,372), corrections concentrate most strongly in **sense**
fields, followed by the headword; markup and citation form the next tier (Table 2).

**Table 2.** Location of corrections (derived labels).

| Location | Events | Share |
|---|---:|---:|
| sense (definition) | 17,843 | 47.7 % |
| headword | 9,295 | 24.9 % |
| markup | 5,902 | 15.8 % |
| citation | 3,406 | 9.1 % |
| meta | 629 | 1.7 % |
| grammar | 297 | 0.8 % |

The two sources differ. The form years are 90.2 % headword, the git years 61.3 % sense,
21.0 % markup and 3.2 % headword. Part of this comes from the method: a form row is placed
most easily when the corrected word is itself a headword, so other locations are
under-represented among the located form rows.

### 5.3 Axis B — what kind of change

The edit-type is read from the characters that change, so the scheme has **no "content
rewrite" category**; it cannot tell a changed meaning from a changed spelling (§8). The
largest class, `source-raw`, holds changes in text that is kept as typed — citations,
abbreviations, markup, source lines — where a letter change is not a change of Sanskrit
spelling (Table 3, all 52,498 events).

**Table 3.** Edit-type of corrections.

| Edit type | Events | Share |
|---|---:|---:|
| source-raw | 15,749 | 30.0 % |
| spacing | 11,201 | 21.3 % |
| spelling | 9,074 | 17.3 % |
| punctuation | 9,049 | 17.2 % |
| diacritic | 3,126 | 6.0 % |
| digit | 2,834 | 5.4 % |
| (none) | 884 | 1.7 % |
| transposition | 564 | 1.1 % |
| case | 17 | 0.0 % |

### 5.4 H1 — short edits, uneven by location

Corrections are usually short. The median edit distance is **2**, and **64 %** are ≤ 2
characters (p90 20, max 816). A stricter measure counts only small *word* changes: at most
three characters, and not `source-raw`. By it 41.3 % of all events are minor edits, and the
rate depends strongly on location (Table 4). Headword corrections are overwhelmingly small
form fixes; sense is the largest location, but its edit-type mix is more varied, and markup,
citation, and grammar often involve longer structural/source edits.

**Table 4.** Minor-edit rate (small word change) by location, with 95 % Wilson CIs.

| Location | n | minor-edit rate (95 % CI) |
|---|---:|---|
| sense | 17,843 | 37.8 % [37.1, 38.5] |
| headword | 9,295 | 88.9 % [88.2, 89.5] |
| markup | 5,902 | 5.2 % [4.6, 5.7] |
| citation | 3,406 | 22.7 % [21.3, 24.2] |
| meta | 629 | 65.8 % [62.0, 69.4] |
| grammar | 297 | 11.1 % [8.0, 15.2] |

The split is itself interpretable: the high-minor-rate fields (especially headword and
meta) are where volunteers fix compact forms; the low-rate fields (markup, citation, grammar)
are where edits are structural — re-tagging or re-sourcing — and so span more characters.

### 5.5 H2 — the location profile differs by dictionary

Location is not independent of dictionary. A chi-square test of location × dictionary
(top 15 by volume, derived labels) gives χ² = 30,049.2, dof = 70. Row-level p-values
are descriptive because events cluster by commit/campaign; the effect size is
**Cramér's V = 0.439** (commit-block bootstrap CI [0.414, 0.485]). Part of it reflects the
two sources, whose weight differs by dictionary, but the effect remains in the git years
alone (V = 0.353) and without PW (V = 0.457). Dictionaries differ in *where* their
corrections sit and not merely in how many they have.

### 5.6 H3 — an apparent shift that is a change of source

Over all twelve years, Mann–Kendall diagnostics on the yearly shares (Table 5) seem to show
a shift from headwords to structure: headword corrections fall (τ = −0.487; 0.92 → 0.10 of
the yearly share) and markup corrections rise (τ = 0.590; 0.00 → 0.17). After
Benjamini–Hochberg correction the markup trend is even significant (q = 0.036). It is the
only one that is.

**Table 5.** Trend diagnostics over all years (Mann–Kendall on yearly share).

| Axis | Category | τ | *p* | q (BH) | first → last |
|---|---|---:|---:|---:|---|
| location | headword | −0.487 | 0.0240 | 0.0720 | 0.92 → 0.10 |
| location | markup | 0.590 | 0.0060 | 0.0360 | 0.00 → 0.17 |
| location | sense | 0.359 | 0.0995 | 0.1690 | 0.07 → 0.67 |
| edit-type | spacing | 0.487 | 0.0240 | 0.0794 | 0.06 → 0.17 |
| edit-type | punctuation | 0.436 | 0.0441 | 0.0794 | 0.03 → 0.23 |
| edit-type | spelling | −0.436 | 0.0441 | 0.0794 | 0.63 → 0.18 |
| edit-type | source-raw | 0.128 | 0.5830 | 0.5830 | 0.07 → 0.26 |

I do not read this as a change in what curators correct. The form years end where the git
years begin, the form cannot show a markup location at all (§4.2), and those of its rows that can
be located are mostly headwords (§5.2). Replacing one source by the other in 2019 produces both trends without
any change of practice. Tested inside each source (Table 6), no category on either axis shows
a significant trend; the smallest q is 0.19.

**Table 6.** The same test inside each source.

| Source | Category | τ | *p* | q (BH) | first → last |
|---|---|---:|---:|---:|---|
| form, 2014–2019 | headword | −0.600 | 0.1329 | 0.2215 | 0.92 → 0.36 |
| form, 2014–2019 | sense | 0.600 | 0.1329 | 0.2215 | 0.07 → 0.56 |
| git, 2019–2026 | headword | 0.286 | 0.3865 | 0.5797 | 0.07 → 0.10 |
| git, 2019–2026 | markup | 0.143 | 0.7105 | 0.7105 | 0.72 → 0.17 |
| git, 2019–2026 | sense | −0.286 | 0.3865 | 0.5797 | 0.19 → 0.67 |

With six and eight yearly values these tests would miss a moderate trend, so the result is
"not shown", not "absent". The full table is in
[`obs_t_robustness.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_robustness.md).

### 5.7 Cross-dictionary error density

Normalising by entry count (`<L>` markers), correction *density* ranges widely among
dictionaries with ≥ 30 events — and read over the full 43-dictionary table the spread is
≈**4.5–160.8 per 1,000 entries**: 160.8 (PGN) and 91.4 (BUR) at the top, down to 4.48
(mwe, 145 events) at the floor, with PUI (~56) nowhere near the bottom of the range.
PW, the largest dictionary, carries the most raw events (13,662) at 80.1 per
1,000. I stress in §7 that high density reflects curatorial attention as much as latent
error.

### 5.8 Crosswalks and the character-confusion signal

Read through the external schemes, the same edits distribute as: **OCR** — substitution
16,292, insertion 13,460, segmentation 11,238, deletion 10,097; **Katre textual criticism**
— addition 19,199, substitution 17,005, omission 14,056, with the classical
metathesis/haplography/dittography tail (564 / 521 / 269). Among the consonant substitutions
in the Sanskrit words of the form layer, **b → v** leads (340, against 123 for *v* → *b*):
the classic Sanskrit orthographic merger, spread over several dictionaries. Next comes
*k* → *t* (255), but 230 of these belong to one campaign in one dictionary (CCS, April 2016).
*n* → *m* (102) and *g* → *d* (101) follow. The counts partly show what particular campaigns
set out to correct, so a Sanskrit OCR system or spell-checker that uses them should weigh
them by dictionary.

### 5.9 Who repairs what

Correction labour is concentrated: **Jim Funderburk** (35,057 events, most often in sense) and
**Dhaval Patel** (8,248, sense) account for 82 % of all events, with a long tail of named
volunteers (I am among them, at 445, most often in headwords). The process detail —
latency, throughput, the contributor network's growth — is the subject of the OBS-Q
companion.

## 6. The released resource and baselines

The corpus is released as
[`correction_events_release.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/observatory/site/src/data/correction_events_release.csv)
with a Gebru-style datasheet
([`docs/DATASHEET.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/docs/DATASHEET.md)),
per-event evidence labels, the three crosswalk columns, and a **temporal split** (train on
the past, test on recent edits) under **CC-BY-4.0**. It supports three tasks, for which I give stdlib-only **reference baselines** that define the task rather than tune a system
([`obs_t_baselines.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines.md)):

1. **Error detection** — does a character-trigram LM prefer the corrected form? Pairwise
   accuracy **0.501** (chance 0.5; 3,034 test pairs): the model cannot tell the wrong form
   from the right one.
2. **Error correction** — a Norvig-style noisy-channel edit-1 model reaches acc@1 **0.070**,
   with 78.2 % of test errors within its edit-distance-1 reach.
3. **Location classification** — Naïve Bayes over edit-op features predicts the location
   component at accuracy **0.639** (macro-F1 0.459). The commonest class of the training years
   is headword, which is rare in the test years (accuracy 0.056), so the fair comparison is a
   constant answer of "sense" (0.402). Location is partly *learnable* from surface features.

A companion report,
[`obs_t_baselines_field_metrics.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_baselines_field_metrics.md),
adds the field-standard metrics reviewers expect, each with its stated
denominator: on the detection flagging decisions, per-class precision 0.506 /
recall 0.501 / F0.5 0.505 for the erroneous class (mirror class 0.506/0.511/0.507),
FPR 0.489, and chance-corrected model–gold agreement Krippendorff's α = 0.012 (Cohen's
κ = 0.012 on non-tie tokens), which is chance level; on the location classifier, α = 0.467
(κ = 0.475). "Gold" here means the released labels, not human judgment.

These low numbers are the point of a baseline: they establish headroom for the neural
sequence models the resource is meant to enable.

**Citation.** This paper uses release 1.3, which has no DOI yet; it gets one with the annual
release of April 2027. Until then it is identified by the SHA-256 of the table,
`ffd84916fc872a64d5eec76415c5c1df7ea7e88ed3f7e90efce0787582e734a6`
([release 1.3](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/data/publication/e32-correction-events-release-1.3-2026-12-27/README.md)).
Release 1.0, whose form-era words and headwords are misread (§3.2), stays archived as
[`10.5281/zenodo.22853818`](https://doi.org/10.5281/zenodo.22853818) and can be rebuilt byte
for byte from release 1.3.

## 7. Discussion

**Corrected ≠ wrong.** The single most important reading rule for this corpus is that it
records *corrected* events — where curators looked and acted — not a dictionary's latent
error rate. A dictionary with high correction density (§5.7) may be **better** maintained,
not worse; the falling-headword trend (§5.6) reflects a change of source, not improving
typists. Every share in this paper is a share of curatorial attention. I state this because the alternative reading — "PGN is the buggiest dictionary" — is both tempting and
wrong.

**Short edits have a lesson for QA.** That almost two thirds of all corrections change at
most two characters (§5.4) suggests that the highest-yield
automated quality tooling for digital Sanskrit lexicography is not semantic; it is spelling, spacing, punctuation and diacritic normalisation, targeted by the
character-confusion profile of §5.8. The error mass is where a transducer can reach it, which is the class of corrector the OCR/digitisation post-correction lineage
(§2) was built for, from channel-model HMMs (Richter et al. 2018) through LLM-based
correctors (Thomas et al. 2024; Boros et al. 2024).

**The two-axis lesson generalises.** The 0.1 % silver agreement (§4.3) is a cautionary
result for any digitisation-correction study: *where* an edit lands and *what kind* of edit
it is are orthogonal, and a single typology column that mixes them will be dominated by
whichever axis its fallback heuristic happens to encode. Separate the axes first.

## 8. Limitations and future work

**Form-layer linkage.** Only 38.1 % of form-era events have a derived location, so
the location axis leans on the git layer; raising the form link rate (fuzzy headword
matching, per-dictionary encoding profiles, id-drift reconciliation) is the main avenue to
extend location coverage backward in time.

**Two sources, two periods.** The form and the git history do not overlap in time, so no
comparison across 2019 can separate a change of practice from the change of source (§5.6).

**The labels are checked by models only.** The typology is
machine-derived; its checks are the comparison with the heuristic labels (§4.3) and the blind
cross-model double annotation of §4.6 (κ = 0.906 [0.872–0.938] on the location
axis). No label in this corpus has been checked by a person, and no such check is
planned. The κ therefore supports a claim about consistency, not about correctness, and
this paper gives no accuracy against human judgment and no error rate for any dictionary.
The samples stay frozen and public
([`validation/gold_sample.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/gold_sample.csv),
[`validation/error_sample.csv`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/validation/error_sample.csv))
for anyone who wants to test the labels.

**Surface ops cannot see intent.** Edit-type is computed from character operations, so a
meaning-changing correction that happens to be one character (a wrong vowel that flips the
lemma) is counted as a small edit; the "surface, not substance" claim is about edit *size*
and *location*, not a claim that no correction ever changes meaning.

**Coverage gaps.** Of PW's events 80.5 % are `unattributed` (form-era, unjoined), so its density figure is real but its location mix is partly unknown; dictionaries below the
≥ 30-event floor are omitted from the density and dictionary-difference tests.

## 9. Conclusion

Twelve years of correcting the Cologne Digital Sanskrit Lexicon answer most of the question the introduction posed (what was wrong, where, and how that changed). Where it can be located, the correction falls in a
definition or a headword in 73 % of cases, and it is usually short: almost two thirds of all
corrections change at most two characters. The profile differs from dictionary to
dictionary. How it changed over time the record cannot show, because its source changes in 2019
and no trend holds inside either source. The oldest part of the record also carries a warning
of its own: read in the wrong transliteration, it still looked plausible.
I release the corpus, its two-axis typology (location codebook with
cross-model κ = 0.906, not checked by people), three crosswalk readings and reference
baselines as a language resource for Sanskrit error detection and correction — with the
standing caveat that it measures the repairs a community chose to make, which is a different and more human record than a list of a dictionary's mistakes.

---

## References

Ahmadi, S., McCrae, J. P., Nimb, S., Khan, F., Monachini, M., Pedersen, B. S. et al. (2020).
A Multilingual Evaluation Dataset for Monolingual Word Sense Alignment. *LREC 2020*,
3232–3242. https://aclanthology.org/2020.lrec-1.395/ — [MWSA shared task; data/format:
https://github.com/elexis-eu/MWSA]

Bond, F. and Paik, K. (2012). A survey of wordnets and their licenses. In *Proceedings
of the 6th Global WordNet Conference*, 64–71.

Boros, E., Ehrmann, M., Romanello, M., Najem-Meyer, S. and Kaplan, F. (2024).
Post-Correction of Historical Text Transcripts with Large Language Models: An
Exploratory Study. *LaTeCH-CLfL 2024.* https://aclanthology.org/2024.latechclfl-1.14/

Bryant, C., Felice, M. and Briscoe, T. (2017). Automatic annotation and evaluation of
error types for grammatical error correction. *ACL 2017.* — [ERRANT]

Bryant, C., Felice, M., Andersen, Ø. E. and Briscoe, T. (2019). The BEA-2019 shared
task on grammatical error correction. In *Proceedings of the 14th Workshop on
Innovative Use of NLP for Building Educational Applications*, 52–75.

Clematide, S., Furrer, L. and Volk, M. (2016). Crowdsourcing an OCR gold standard for
a German and French heritage corpus. In *Proceedings of LREC 2016*, 975–980.

Gebru, T. et al. (2021). Datasheets for Datasets. *Communications of the ACM* 64(12).

Haaf, S., Geyken, A. and Wiegand, F. (2015). The DTA 'base format': A TEI subset for
the compilation of a large reference corpus of printed historical German. *Journal
of the Text Encoding Initiative*, 8.

Hellwig, O. (2010–). Digital Corpus of Sanskrit. Department of Indology, Heinrich
Heine University Düsseldorf.

Hellwig, O. (2016). Morphological disambiguation of classical Sanskrit. In
*Proceedings of COLING 2016*, 1082–1093.

Hartmann, R. R. K. and James, G. (1998). *Dictionary of Lexicography.* Routledge.

Kapp, D. and Malten, T. *Cologne Digital Sanskrit Dictionaries*, University of Cologne
(sanskrit-lexicon.uni-koeln.de).

Katre, S. M. (1941). *Introduction to Indian Textual Criticism.* Karnatak Publishing House.

Kendall, M. G. (1948). *Rank Correlation Methods.* Griffin.

Levenshtein, V. I. (1966). Binary codes capable of correcting deletions, insertions,
and reversals. *Soviet Physics Doklady*, 10(8), 707–710.

Lyu, L., Koutraki, M., Krickl, M. and Fetahu, B. (2021). Neural OCR Post-Hoc Correction
of Historical Corpora. *Transactions of the Association for Computational Linguistics*
9. https://aclanthology.org/2021.tacl-1.29/

Mann, H. B. (1945). Nonparametric tests against trend. *Econometrica*, 13(3), 245–259.

McCrae, J., Aguado-de-Cea, G., Buitelaar, P., Cimiano, P., Declerck, T., Gómez-Pérez,
A., … Unger, C. (2012). Interchanging lexical resources on the Semantic Web.
*Language Resources and Evaluation*, 46(4), 701–719.

Ng, H. T., Wu, S. M., Briscoe, T., Hadiwinoto, C., Susanto, R. H. and Bryant, C.
(2014). The CoNLL-2014 shared task on grammatical error correction. In *Proceedings
of the CoNLL-2014 Shared Task*, 1–14.

Norvig, P. (2007). How to write a spelling corrector.
https://norvig.com/spell-correct.html

Piotrowski, M. (2012). *Natural Language Processing for Historical Texts.* Morgan &
Claypool.

Reul, C., Christ, D., Hartelt, A., Balbach, N., Wehner, M., Springmann, U., … Puppe, F.
(2019). OCR4all — an open-source tool providing a (semi-)automatic OCR workflow for
historical printings. *Applied Sciences*, 9(22), 4853.

Richter, C., Wickes, M., Beser, D. and Marcus, M. (2018). Low-resource Post Processing
of Noisy OCR Output for Historical Corpus Digitisation. *LREC 2018.*
https://aclanthology.org/L18-1369/

Springmann, U., Lüdeling, A. and Bollmann, M. (2016). OCR of historical printings of
Latin texts: Problems, prospects, progress. In *Proceedings of Digital Humanities
2016*, 578–580.

Svensén, B. (2009). *A Handbook of Lexicography.* Cambridge University Press.

Thomas, A., Gaizauskas, R. and Lu, H. (2024). Leveraging LLMs for Post-OCR Correction
of Historical Newspapers. *LT4HALA Workshop @ LREC-COLING 2024.*
https://aclanthology.org/2024.lt4hala-1.14/

Wiegand, H. E. (1998–). *Wörterbuchforschung.* De Gruyter.

Yannakoudakis, H., Briscoe, T. and Medlock, B. (2011). A new dataset and method for
automatically grading ESOL texts. In *Proceedings of ACL 2011*, 180–189.

*Plus the OBS-Q correction-sustainability companion and the* csl-atlas *microstructure
papers (citation registers; sense inheritance; indigenous microstructure), cross-linked
above.*

---

*Canonical A12 pre-submission draft, reconciled 28-07-2026 (H1759): the two-axis
manuscript absorbed the validation, IAA, related-work and data-statement material of
the retired one-axis draft
([`reports/obs_t_paper_draft.md`](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/reports/obs_t_paper_draft.md)),
with every count restated to the released 52,498-event snapshot; all counts brought to
release 1.3 on 27-12-2026. Target venue: LREC-COLING (IJL alternate). Pending human steps:
byline confirmation, read-and-sign.*

_Dr. Mārcis Gasūns_
