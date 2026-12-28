#!/usr/bin/env python3
"""Issue #121's word-initial-capital cohort, counted again against the shipped release.

Release 1.0 read the form's headword as Harvard-Kyoto, and `looks_hk` tested
`tok[1:]`, so a cell whose only capital was word-initial was left as typed.
Issue #121 counted 113 such cells as proven missed decodes. PR #416 replaced the
letter rule with per-word evidence (scripts/headword_spelling.py); this script
rebuilds the 113 from release 1.0 and says, row by row, what the release ships.

The issue's test has two clauses. The first carries the count: the HK decode is a
`<k1>` of the cell's own dictionary. The second ("the raw form is not") compared a
capitalised ASCII cell with a lower-case IAST inventory, so it could never fire.
Here it is applied lower-cased and reported as `strict`; the rows that fail it
have a short-vowel twin in the same dictionary (pw `adeya` beside `ādeya`).

    python scripts/looks_hk_word_initial_recount.py --csl-orig <path>   # rewrite CSV + report
    python scripts/looks_hk_word_initial_recount.py --csl-orig <path> --check  # fail on drift
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from _common import git  # noqa: E402
from attribute_components import norm  # noqa: E402
from build_correction_events import hk_to_iast, looks_hk  # noqa: E402
from headword_spelling import DECISIONS, RELEASE, load_decisions, read_table, v1_0_table  # noqa: E402
from reconstruct_git_events import slp1_to_iast  # noqa: E402

STEM = 'looks_hk_word_initial_recount_2026-12-28'
OUT_CSV = os.path.join(ROOT, 'reports', STEM + '.csv')
OUT_MD = os.path.join(ROOT, 'reports', STEM + '.md')
META = RELEASE.replace('_release.csv', '_release.meta.json')
CREATED, UPDATED = '28-12-2026', '29-12-2026'
BLOB = 'https://github.com/sanskrit-lexicon/csl-observatory/blob/main'
CELL = re.compile(r'[A-Za-z]+')
K1 = re.compile(r'<k1>([^<]*)')
FIELDS = ['dict', 'event_id', 'raw', 'hk_decode', 'release', 'outcome',
          'evidence', 'strict', 'twin_attested']
csv.field_size_limit(10_000_000)


def candidates(rows):
    """Release 1.0 cells the letter rule skipped although the HK decode differs."""
    return [(i, r) for i, r in enumerate(rows)
            if CELL.fullmatch(r['headword_iast'])
            and not looks_hk(r['headword_iast'])
            and hk_to_iast(r['headword_iast']) != r['headword_iast']]


def headwords(path):
    """`<k1>` of one dictionary as lower-case IAST. A missing file is an empty set."""
    words = set()
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            for line in f:
                if line.startswith('<L>'):
                    for m in K1.finditer(line):
                        words.add(norm(slp1_to_iast(m.group(1))))
    return words


def inventories(dicts, csl_orig):
    return {d: headwords(os.path.join(csl_orig, 'v02', d, d + '.txt'))
            for d in sorted(dicts)}


def classify(cands, inv, rows_now, evidence):
    """The cohort: cells whose HK decode is a `<k1>` of their own dictionary.

    `strict` is the issue's second clause applied lower-cased (raw spelling not
    a headword); `twin_attested` is its complement. `outcome` says what the
    release ships: the decode, the raw cell, or something else.
    """
    out = []
    for i, r in cands:
        raw = r['headword_iast']
        dec = norm(hk_to_iast(raw))
        own = inv.get(r['dict'], set())
        if dec not in own:
            continue
        now = rows_now[i]['headword_iast']
        out.append({
            'dict': r['dict'], 'event_id': r['event_id'], 'raw': raw,
            'hk_decode': hk_to_iast(raw), 'release': now,
            'outcome': 'decoded' if norm(now) == dec else 'kept' if now == raw else 'other',
            'evidence': evidence.get(i, ''),
            'strict': str(norm(raw) not in own).lower(),
            'twin_attested': str(norm(raw) in own).lower(),
        })
    out.sort(key=lambda t: (t['dict'], t['raw'], t['event_id']))
    return out


def derive(csl_orig):
    with v1_0_table() as v1_0:
        rows_10 = read_table(v1_0)[0]
    rows_now = read_table(RELEASE)[0]
    if len(rows_10) != len(rows_now):
        raise SystemExit(f'release rows moved: {len(rows_10)} vs {len(rows_now)}')
    cands = candidates(rows_10)
    inv = inventories({r['dict'] for _, r in cands}, csl_orig)
    evidence = {int(d['release_row']): d['evidence'] for d in load_decisions(DECISIONS)}
    cohort = classify(cands, inv, rows_now, evidence)
    with open(META, encoding='utf-8') as f:
        meta = json.load(f)
    facts = {
        'candidates': len(cands),
        'events': len(cohort),
        'pairs': len({(t['dict'], t['raw']) for t in cohort}),
        'raws': len({t['raw'] for t in cohort}),
        'dicts': len({t['dict'] for t in cohort}),
        'strict': sum(t['strict'] == 'true' for t in cohort),
        'twin': sum(t['twin_attested'] == 'true' for t in cohort),
        'twin_decoded': sum(t['twin_attested'] == 'true' and t['outcome'] == 'decoded'
                            for t in cohort),
        'flipped': sum(t['outcome'] != 'kept' for t in cohort),
        'outcome': dict(sorted(Counter(t['outcome'] for t in cohort).items())),
        'per': dict(sorted(Counter(t['dict'] for t in cohort).items(),
                           key=lambda kv: (-kv[1], kv[0]))),
        'version': meta.get('datasetVersion', '?'),
        'rows': len(rows_now),
        'pin': git(csl_orig, 'rev-parse', '--short', 'HEAD').stdout.strip(),
        'kept': [t for t in cohort if t['outcome'] != 'decoded'],
    }
    return cohort, facts


def csv_text(cohort):
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(cohort)
    return buf.getvalue()


def md_text(cohort, f):
    per = ', '.join(f'{d} {n}' for d, n in f['per'].items())
    out = ' · '.join(f'{k} {v}' for k, v in f['outcome'].items())
    kept = '\n'.join(f'- `{t["dict"]}` `{t["raw"]}` stays `{t["release"]}` ({t["evidence"]})'
                     for t in f['kept']) or '- none'
    lines = [
        '# Word-initial capitals in `looks_hk`: the 113 of issue #121, recounted (H9318)',
        '',
        f'_Created: {CREATED} · Last updated: {UPDATED}_',
        '',
        f'_Generated by [`scripts/looks_hk_word_initial_recount.py]({BLOB}/scripts/'
        'looks_hk_word_initial_recount.py); do not edit by hand. Recount: OxAlpha, '
        'GLM-5.4 (`zai-coding-plan/glm-5.4`), H9318; the first strict pass was '
        'GLM-5.3-Flash (`zai-coding-plan/glm-5.3-flash`). Attestation: csl-orig v02 '
        f'`<k1>` at `{f["pin"]}`, release {f["version"]} ({f["rows"]} rows)._',
        '',
        '## Verdict',
        '',
        'The defect is fixed on `main`, and not by a patch to `looks_hk`. '
        '[PR #416](https://github.com/sanskrit-lexicon/csl-observatory/pull/416) '
        'found the cause larger than [issue #121]'
        '(https://github.com/sanskrit-lexicon/csl-observatory/issues/121) describes: '
        'the form headword column is typed in SLP1, so every capital was affected, '
        'not only the word-initial one. The headword is now decided per word, with the '
        'evidence recorded, in '
        '[`correction_events_headword_decisions.csv]'
        f'({BLOB}/observatory/site/src/data/correction_events_headword_decisions.csv).',
        '',
        f'This recount rebuilds the issue\'s cohort from release 1.0 and reads it against '
        f'release {f["version"]}:',
        '',
        f'- candidate pool: **{f["candidates"]}** cells, the issue\'s own figure '
        '(pure-ASCII, skipped by `looks_hk`, changed by `hk_to_iast`);',
        f'- cohort: **{f["events"]} events** in **{f["dicts"]} dictionaries** '
        f'({f["pairs"]} dictionary-word pairs, {f["raws"]} distinct words). '
        f'Per dictionary: {per}.',
        f'- outcome: {out}. {f["flipped"]} of {f["events"]} no longer ship the raw cell.',
        f'- the issue\'s second clause, applied lower-cased: **{f["strict"]} strict**, '
        f'**{f["twin"]}** with a short-vowel twin in the same dictionary.',
        '',
        '## Why the strict count is lower than 113',
        '',
        'The issue says "decoded form is a real headword of that dictionary, raw form '
        'is not" and reports zero ambiguous cases. The second half compared `Adeya` '
        'with a lower-case IAST inventory, so it was true for every candidate and '
        'removed nothing. Lower-cased, it drops the events whose short-vowel spelling '
        f'is also a headword of the same dictionary (pw has `adeya`): {f["twin"]} of '
        f'them, leaving {f["strict"]}. The dropped rows are not artefacts. The cell is '
        'SLP1, where `A` is ā, so the decode is still the right spelling, and the '
        f'release decodes {f["twin_decoded"]} of them. The clause marks the limit of '
        'a letter rule, not a smaller defect.',
        '',
        f'## Recount table ({f["events"]} rows)',
        '',
        'Machine copy: [`' + STEM + '.csv](' + BLOB + '/reports/' + STEM + '.csv). '
        '`release` is what the current release ships; `strict` = raw spelling, '
        'lower-cased, is not a headword of that dictionary.',
        '',
        '| # | Dict | Event | Raw | HK decode | Release ships | Outcome | Evidence '
        '| Strict | Twin |',
        '|---|---|---|---|---|---|---|---|---|---|',
    ]
    for n, t in enumerate(cohort, 1):
        lines.append(
            f'| {n} | {t["dict"]} | `{t["event_id"]}` | {t["raw"]} | {t["hk_decode"]} '
            f'| {t["release"]} | {t["outcome"]} | {t["evidence"]} '
            f'| {"yes" if t["strict"] == "true" else "no"} '
            f'| {"yes" if t["twin_attested"] == "true" else "no"} |')
    lines += [
        '',
        '### Rows the release does not decode',
        '',
        'In an `other` row the release ships neither the raw cell nor the Harvard-Kyoto '
        'decode; each row carries the evidence for its own reading.',
        '',
        kept,
        '',
        '## Checks',
        '',
        '- `python scripts/looks_hk_word_initial_recount.py --csl-orig <csl-orig> --check` '
        'rebuilds this table and fails on any difference;',
        '- `pytest tests/test_looks_hk_word_initial_recount.py` pins the cohort rule and '
        'the committed table.',
        '',
        '## Residual',
        '',
        '- `looks_hk` itself is unchanged on `main` and still feeds `normalize_to_iast`, '
        '`detect_script` and `scripts/obs_t_translit_check.py`; only the headword '
        'column is decided by `headword_spelling.py`.',
        '- The old and new word columns have their own fix, tracked as #415.',
        '- Attestation moves with the csl-orig checkout named by `--csl-orig`; the pin '
        'is written above so a later difference can be told apart from a code change.',
        '',
        '_Dr. Mārcis Gasūns_',
        '',
    ]
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--csl-orig', default=os.path.join(ROOT, '..', 'csl-orig'),
                    help='csl-orig checkout whose v02/<dict>/<dict>.txt is read')
    ap.add_argument('--check', action='store_true',
                    help='compare with the committed CSV and report; write nothing')
    args = ap.parse_args(argv)
    csl_orig = os.path.abspath(os.path.expanduser(args.csl_orig))
    if not os.path.isdir(csl_orig):
        raise SystemExit(f'no csl-orig checkout at {csl_orig}; pass --csl-orig')
    cohort, facts = derive(csl_orig)
    texts = {OUT_CSV: csv_text(cohort), OUT_MD: md_text(cohort, facts)}
    if args.check:
        drift = [p for p, text in texts.items()
                 if not os.path.exists(p) or open(p, encoding='utf-8', newline='').read() != text]
        for p in drift:
            print(f'DRIFT {os.path.relpath(p, ROOT)}')
        print(f'cohort {facts["events"]} events, {facts["dicts"]} dicts: '
              + ('PASS' if not drift else f'FAIL {len(drift)} file(s)'))
        return 1 if drift else 0
    for p, text in texts.items():
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print(f'cohort {facts["events"]} events, {facts["dicts"]} dicts, '
          f'strict {facts["strict"]}, outcome {facts["outcome"]}; '
          f'wrote {os.path.relpath(OUT_CSV, ROOT)} and {os.path.relpath(OUT_MD, ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
