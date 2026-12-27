#!/usr/bin/env python3
"""OBS-T headword spelling: read the form-era headword column as SLP1 (issue #121).

The headword column of the correction-form export is typed in SLP1, the spelling
of csl-orig `<k1>`. Version 1.0 of the release read it as Harvard-Kyoto, so
`BAratI` became `Bāratī` instead of `bhāratī`. A minority of cells really is
Harvard-Kyoto, so no cell is converted without evidence. In order:

    same_in_both   both spellings give the same word; v1.0 had left the cell as typed
    own_record     the cell equals `<k1>` of the record the row points to
    own_correction the row corrects the headword itself, and the corrected word is
                   a headword of the dictionary in SLP1 but not in Harvard-Kyoto
    dictionary     the SLP1 reading is a headword, the Harvard-Kyoto one is not
    near_record    the cell is one letter away from `<k1>` of its own record
    letters        the cell has a letter Harvard-Kyoto does not use (f q w x B C ...)
    sequence       the SLP1 reading is at least 20 times likelier as a Sanskrit
                   word; --decide prints the error rate of this test
    by_hand        settled by reading the row; see BY_HAND
    harvard_kyoto  only the Harvard-Kyoto reading is a headword: v1.0 stays
    both_words     both readings are headwords: v1.0 stays
    undecided      no evidence either way: v1.0 stays

The decisions are frozen in `correction_events_headword_decisions.csv`, so a
rebuild does not depend on the state of csl-orig. The file also keeps the v1.0
values, and `--restore-v1-0` rebuilds the v1.0 table from them byte for byte. The
old and new words were corrected later, in version 1.2 (word_pair_spelling.py), so
the way back to 1.0 goes through 1.1.

    python scripts/headword_spelling.py --check
    python scripts/headword_spelling.py --restore-v1-0 v1.0.csv
    python scripts/headword_spelling.py --decide v1.0.csv --csl-orig DIR --cfr FILE

`--decide` rewrites the decisions and the release. Version 1.1 used csl-orig at
2db2f2b (07-06-2026), the text version 1.0 was built on.
"""
import argparse
import csv
import hashlib
import os
import re
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'observatory', 'site', 'src', 'data')
RELEASE = os.path.join(DATA, 'correction_events_release.csv')
DECISIONS = os.path.join(DATA, 'correction_events_headword_decisions.csv')
V1_0_SHA256 = 'a27fec9e6a5b0a4d641d8c95078823c8606f8d5c31a85b88e5196a50abccfaaf'

ATTRIBUTION = ('error_component', 'attribution_route', 'evidence_level')
FIELDS = ['release_row', 'event_id', 'headword_raw', 'headword_v1_0', 'headword_v1_1',
          'evidence', *(f'{c}_v1_0' for c in ATTRIBUTION)]
SEQUENCE_MARGIN = 3.0     # natural logarithm: 20 times likelier
# Headwords in these dictionaries are English (`Dam`, `Tear`), not Sanskrit.
ENGLISH = {'ae', 'apes', 'bor', 'mwe'}
NOT_HK = set('fqwxBCEFKOPQVWX')
# (dict, cell, record) -> why the cell is SLP1 although both readings are headwords.
BY_HAND = {
    ('pw', 'viS', '104494'): 'the row lists forms of the root viś',
    ('pw', 'viS', '104495'): 'the row lists forms of the root viś',
    ('pw', 'haTa', '133450'): 'the row corrects the meaning "Schlag", that of haṭha/hatha',
    ('ben', 'vAD', '13013'): 'the row prints the headword as VADH',
    ('ben', 'vizAya', '13719'): 'the row prints the headword as VISHAYA',
}
csv.field_size_limit(10_000_000)


def _tools():
    """The decoders, imported late: they need the sibling sanskrit-util package."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import attribute_components as ac
    import build_correction_events as bce
    return ac, bce


def decide(row, raw, own, attested):
    """(v1.1 headword, evidence) for one form row; evidence '' = nothing to decide.

    `own` is the SLP1 `<k1>` of the row's own record or None; `attested` is the
    set of the dictionary's headwords in IAST."""
    ac, bce = _tools()
    now, dct = row['headword_iast'], row['dict']
    if dct in ENGLISH or not re.fullmatch('[A-Za-z]+', raw):
        return now, ''
    slp1, hk = ac.slp1_to_iast(raw), bce.hk_to_iast(raw)
    if slp1 == now:
        return now, ''
    if slp1 == hk:
        return slp1, 'same_in_both'
    if own == raw:
        return slp1, 'own_record'
    old, new = (bce.split_new(row[c])[0].strip() for c in ('old_raw', 'new_raw'))
    if old == raw and re.fullmatch('[A-Za-z]+', new):
        as_slp1, as_hk = ac.slp1_to_iast(new), bce.hk_to_iast(new)
        if as_slp1 != as_hk and as_slp1 in attested and as_hk not in attested:
            return slp1, 'own_correction'
    in_hk = hk in attested or now in attested
    if slp1 in attested:
        if not in_hk:
            return slp1, 'dictionary'
        if (dct, raw, row['lcode']) in BY_HAND:
            return slp1, 'by_hand'
        return now, 'both_words'
    if in_hk:
        return now, 'harvard_kyoto'
    if own and ac.within1(raw, own) and not ac.within1(hk, ac.slp1_to_iast(own)):
        return slp1, 'near_record'
    if set(raw) & NOT_HK:
        return slp1, 'letters'
    return now, 'undecided'


def _decide_dictionary(job):
    """Decide one dictionary's rows; also give back its headwords in IAST."""
    path, rows = job
    ac, _ = _tools()
    own, attested = {}, set()
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            heads = re.findall(r'^<L>([^<]*)<pc>[^<]*<k1>([^<\n]*)', f.read(), re.M)
        own = dict(heads)
        attested = {ac.slp1_to_iast(k1) for _, k1 in heads}
    return attested, [(i, raw, *decide(row, raw, own.get(row['lcode']), attested))
                      for i, row, raw in rows]


def _attribute_dictionary(job):
    """Re-derive where in the entry the error sat, as attribute_components.py does."""
    path, rows = job
    ac, _ = _tools()
    need = set()
    for _, row in rows:
        old, new = row['old_iast'], row['new_iast']
        need.update(ac.norm(v) for v in (row['headword_iast'], old, new,
                                         ac.first_tok(old), ac.first_tok(new)))
    need.discard('')
    index = ac.build_index(path, need) if os.path.exists(path) else {}
    out = []
    for i, row in rows:
        comp, level, route = ac.form_component(row, index)
        out.append((i, (comp, route, level)))
    return out


def settle_by_sequence(decided, headwords):
    """Give rows without evidence the likelier reading, and print how often this
    test is wrong on the settled rows, whose words it was not trained on."""
    ac, bce = _tools()
    from headword_sequence import SoundSequence
    settled = {head for *_, head, evidence in decided if evidence != 'undecided'}
    model = SoundSequence(headwords - settled)
    kept, seen = [], defaultdict(Counter)
    for i, raw, head, evidence in decided:
        if evidence:
            slp1 = ac.slp1_to_iast(raw)
            likely = model.margin(slp1, bce.hk_to_iast(raw)) >= SEQUENCE_MARGIN
            seen[evidence][likely] += 1
            if likely and evidence == 'undecided':
                head, evidence = slp1, 'sequence'
        kept.append((i, raw, head, evidence))
    for evidence, n in seen.items():
        print(f'  sequence test says SLP1 for {n[True]} of {n.total()} {evidence}')
    return kept


def read_table(path):
    with open(path, encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return list(reader), reader.fieldnames


def write_table(path, rows, fields):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load_decisions(path=DECISIONS):
    return read_table(path)[0]


def headword_lookup(path=DECISIONS):
    """(event_id, raw cell) -> v1.1 headword, for build_correction_events.py."""
    return {(d['event_id'], d['headword_raw']): d['headword_v1_1']
            for d in load_decisions(path)}


def restore_v1_0(rows, decisions):
    """Put the v1.0 values back into v1.1 rows, in place."""
    for d in decisions:
        row = rows[int(d['release_row'])]
        if (row['event_id'], row['headword_iast']) != (d['event_id'], d['headword_v1_1']):
            raise SystemExit(f"row {d['release_row']}: the release and the decisions disagree")
        row['headword_iast'] = d['headword_v1_0']
        for c in ATTRIBUTION:
            row[c] = d[f'{c}_v1_0']
    return rows


def write_v1_0(path):
    """Rebuild version 1.0 at `path` and refuse anything but its exact bytes."""
    from word_pair_spelling import v1_1_rows
    rows, fields = v1_1_rows()
    write_table(path, restore_v1_0(rows, load_decisions()), fields)
    got = sha256(path)
    if got != V1_0_SHA256:
        raise SystemExit(f'version 1.0 does not rebuild: {got} != {V1_0_SHA256}')
    return got


@contextmanager
def v1_0_table():
    """Path of a rebuilt v1.0 table, for work frozen on that version."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'correction_events_release_v1.0.csv')
        write_v1_0(path)
        yield path


def _identity(row):
    """What pairs a release row with its line in the form export. The two are in
    different order: v1.0 was sorted by event ids that were reissued later."""
    return tuple(row[c] for c in ('event_id', 'headword_iast', 'old_raw', 'new_raw',
                                  'comment_raw'))


def typed_cells(cfr):
    """Identity of a form row -> the set of headword cells typed for it."""
    _, bce = _tools()
    cells = defaultdict(set)
    for row in bce.read_form_rows(cfr)[0]:
        cells[_identity(row)].add(row['headword_raw'])
    return cells


def run_decide(source, csl_orig, cfr):
    if sha256(source) != V1_0_SHA256:
        raise SystemExit(f'{source} is not the v1.0 table')
    rows, fields = read_table(source)
    form = [(i, r) for i, r in enumerate(rows) if r['source_layer'] == 'form']
    typed = typed_cells(cfr)
    by_dict = defaultdict(list)
    for i, row in form:
        cells = typed.get(_identity(row), ())
        if len(cells) != 1:
            raise SystemExit(f'row {i}: {len(cells)} cells in the form export match it')
        by_dict[row['dict']].append((i, row, *cells))
    def jobs(rows_of):
        return [(os.path.join(csl_orig, 'v02', d, d + '.txt'), rows_of[d])
                for d in sorted(rows_of, key=lambda d: -len(rows_of[d]))]

    decisions, headwords, decided = [], set(), []
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        for (attested, part), (_, own_rows) in zip(
                pool.map(_decide_dictionary, jobs(by_dict)), jobs(by_dict), strict=True):
            decided += part
            if own_rows[0][1]['dict'] not in ENGLISH:
                headwords |= attested
        again = defaultdict(list)
        for i, raw, head, evidence in settle_by_sequence(decided, headwords):
            row = rows[i]
            if evidence:
                decisions.append(dict(zip(FIELDS, (
                    i, row['event_id'], raw, row['headword_iast'], head, evidence,
                    *(row[c] for c in ATTRIBUTION)), strict=True)))
            row['headword_iast'] = head
            again[row['dict']].append((i, row))
        listed = {d['release_row'] for d in decisions}
        for part in pool.map(_attribute_dictionary, jobs(again)):
            for i, values in part:
                row = rows[i]
                if i not in listed and values != tuple(row[c] for c in ATTRIBUTION):
                    raise SystemExit(f'row {i}: location moved, headword did not')
                row.update(zip(ATTRIBUTION, values, strict=True))
    decisions.sort(key=lambda d: d['release_row'])
    seen = {}
    for d in decisions:
        key = d['event_id'], d['headword_raw']
        if seen.setdefault(key, d['headword_v1_1']) != d['headword_v1_1']:
            raise SystemExit(f'{key}: two readings for one event')
    with open(DECISIONS, 'w', encoding='utf-8', newline='\n') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
        w.writeheader()
        w.writerows(decisions)
    write_table(RELEASE, rows, fields)
    print(f'wrote {RELEASE}  sha256 {sha256(RELEASE)}')
    report(decisions)


def report(decisions):
    for evidence, n in Counter(d['evidence'] for d in decisions).most_common():
        print(f'  {n:6d} {evidence}')
    changed = sum(d['headword_v1_0'] != d['headword_v1_1'] for d in decisions)
    print(f'  {changed:6d} headwords corrected, {len(decisions) - changed} left as in v1.0')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='v1.0 rebuilds byte for byte')
    mode.add_argument('--restore-v1-0', metavar='OUT')
    mode.add_argument('--decide', metavar='V1_0_CSV')
    ap.add_argument('--csl-orig')
    ap.add_argument('--cfr')
    args = ap.parse_args(argv)
    if args.decide:
        if not (args.csl_orig and args.cfr):
            ap.error('--decide needs --csl-orig and --cfr')
        run_decide(args.decide, args.csl_orig, args.cfr)
        return 0
    if args.restore_v1_0:
        print('version 1.0 rebuilt, sha256', write_v1_0(args.restore_v1_0))
        return 0
    with v1_0_table():
        print('OK: version 1.0 rebuilds, sha256', V1_0_SHA256)
    report(load_decisions())
    return 0


if __name__ == '__main__':
    sys.exit(main())
