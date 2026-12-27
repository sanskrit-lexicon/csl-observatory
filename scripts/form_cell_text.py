#!/usr/bin/env python3
"""OBS-T cell text: what is correction and what is remark in a form cell (issue #421).

Volunteers sometimes wrote a remark behind the correction: `koSa (slp1)`. Up to
release 1.2 each cell was cut on its own at two blanks, ` - ` or a bracket. That
also cut dictionary text: `{#nivi(bi) qa#}` against `{#nivi(bi)qa#}` became
`{#nivi` twice, and the correction was gone. Now the two cells are read together.
In order:

    by_hand       settled by reading the row; see TEXT, REMARK and LAST_BRACKET
    both_cells    both cells go on behind the cut: that is dictionary text
    part_of_word  the bracket touches the word before it: `putrA(ttrA)din`
    note          the cell is a note, `uccA -> NOT A HEADWORD`, and stays whole
    joined        `AND` or `LB` (a new line) follows: a second correction
    markup        the tail has dictionary markup
    remark        anything else is a remark and is cut off, as before

Vowels in hiatus: SLP1 tells `titau` (four sounds, a-u) from `titO` (au), IAST does
not. The old and new words now have `aï` and `aü` for vowels in hiatus, in the form
years and the git years. `headword_iast` keeps `ai` and `au`, because it is compared
with the headwords of the dictionaries.

The rows that differ from release 1.2 are frozen in
`correction_events_cell_decisions.csv`. Release 1.2 is rebuilt from them byte for
byte, and `word_pair_spelling.py` goes on to 1.1.

    python scripts/form_cell_text.py --check
    python scripts/form_cell_text.py --restore-v1-2 v1.2.csv
    python scripts/form_cell_text.py --decide v1.2.csv --csl-orig DIR --cfr FILE
"""
import argparse
import functools
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import headword_spelling as hs
import word_pair_spelling as wp

DECISIONS = os.path.join(hs.DATA, 'correction_events_cell_decisions.csv')
V1_2_SHA256 = '131c57828ec0dbc279032c00a58f3e50a88d08b46e22ce42709d8d45cc07dcec'
FIELDS = ['release_row', 'event_id', 'rule', 'old_remark', 'new_remark', 'hiatus',
          'reading', 'evidence', 'words', *(f'{c}_v1_2' for c in wp.KEPT)]

# Rows settled by reading them, by position in the release (counted from 0).
# The tail is dictionary text or belongs to the correction.
TEXT = {
    53, 449, 456, 469, 546, 3601, 3603, 4912, 4929, 4930, 5046, 5078, 20355, 21902,
    23315, 23687, 24045, 24071, 24177, 24179, 24216, 24327, 24367}
# Both tails are remarks, or repeat the correction in another spelling.
REMARK = {
    26, 93, 103, 294, 582, 4856, 4867,
    18708, 18965, 19092, 19292, 19550, 19669, 19851, 20068, 23998}
# Only the last bracket is a remark: `KE  sTEryye  (KE is the headword)`.
LAST_BRACKET = {435, 779, 898, 996, 2425, 23616, 24353}
# One cell of each kind: (remark of the old cell, remark of the new cell).
MIXED = {4862: (' (gender)', ''), 23949: ('', '   Also 176192, 176194')}

MARKUP = re.compile('[¯‹›{}]|<[^<>]+>')
MAYBE_HIATUS = re.compile('a[iu]')
SLP1 = {'slp1', 'either', 'marked', 'phrase_slp1'}


# ------------------------------------------------------------------- deciding
def tail_of(cell):
    """What release 1.2 cut off the end of the cell."""
    _, bce = hs._tools()
    return cell[len(bce.split_new(cell)[0]):]


def rule_for_tail(cell, tail):
    head = cell[:len(cell) - len(tail)]
    if tail.startswith('('):
        return 'part_of_word'
    if head.endswith('->'):
        return 'note'
    if re.match(r'\s*(AND|LB)\b', tail):
        return 'joined'
    return 'markup' if MARKUP.search(tail) else 'remark'


def remarks_of(number, old, new):
    """(rule, remark of the old cell, remark of the new cell)."""
    tails = tail_of(old), tail_of(new)
    if number in MIXED:
        return 'by_hand', *MIXED[number]
    if number in REMARK:
        return 'by_hand', *tails
    if number in TEXT:
        return 'by_hand', '', ''
    if number in LAST_BRACKET:
        return 'by_hand', '', re.search(r'\s*[(\[][^(\[]*$', new)[0]
    if all(tails):
        return 'both_cells', '', ''
    if not any(tails):
        return '', '', ''
    cell, tail = (old, tails[0]) if tails[0] else (new, tails[1])
    rule = rule_for_tail(cell, tail)
    return rule, *(tails if rule == 'remark' else ('', ''))


# ------------------------------------------------------------------- applying
def without(cell, remark):
    if not cell.endswith(remark):
        raise SystemExit(f'{cell!r} does not end in {remark!r}')
    return cell[:len(cell) - len(remark)].strip()


def render(cell, reading, words=''):
    """One cell in IAST, with vowels in hiatus marked."""
    from reconstruct_git_events import mark_hiatus, slp1_to_iast
    if reading not in SLP1:
        return wp.render(cell, reading, words)

    def convert(text):
        return slp1_to_iast(mark_hiatus(text))
    if reading in ('slp1', 'either'):
        return convert(cell)
    return wp._on_sanskrit(cell, reading, words, convert)


def set_remark(row, remarks):
    """The columns that come from the remarks of a row."""
    _, bce = hs._tools()
    row['inline_comment'] = ' '.join(filter(None, (r.strip(' (') for r in remarks)))
    row['error_type_empirical'] = bce.empirical_cluster(
        f"{row['comment_raw']} {row['inline_comment']}")


def apply_form(row, remarks, reading, words=''):
    """Give one form row the words of release 1.3, in place."""
    old, new = (without(row[c], r) for c, r in
                zip(('old_raw', 'new_raw'), remarks, strict=True))
    wp._set_words(row, render(old, reading, words), render(new, reading, words),
                  wp.space_of(old, new, reading))
    row['script_old'], row['script_new'] = wp._script(old, reading), wp._script(new, reading)
    set_remark(row, remarks)


def apply_git(row, hiatus):
    """Set the words of a git row from its lines, with or without marked hiatus."""
    import reconstruct_git_events as rg
    old, new, *_, space = rg.git_edit_payload(row['old_raw'], row['new_raw'], hiatus)
    wp._set_words(row, old, new, space)


def restore_v1_2(rows, decisions):
    """Put the 1.2 values back into 1.3 rows, in place."""
    before = {d['release_row']: d for d in hs.read_table(wp.DECISIONS)[0]}
    for d in decisions:
        row = rows[int(d['release_row'])]
        if row['event_id'] != d['event_id']:
            raise SystemExit(f"row {d['release_row']}: the release and the decisions disagree")
        if row['source_layer'] == 'git':
            apply_git(row, hiatus=False)
        else:
            was = before[d['release_row']]
            wp.apply_reading(row, was['reading'], was['words'])
            set_remark(row, [tail_of(row[c]) for c in ('old_raw', 'new_raw')])
        for c in wp.KEPT:
            row[c] = d[f'{c}_v1_2']
    return rows


def v1_2_rows():
    """The rows of release 1.2 and their column names."""
    rows, fields = hs.read_table(hs.RELEASE)
    return restore_v1_2(rows, hs.read_table(DECISIONS)[0]), fields


def write_v1_2(path):
    """Rebuild release 1.2 at `path` and refuse anything but its exact bytes."""
    hs.write_table(path, *v1_2_rows())
    got = hs.sha256(path)
    if got != V1_2_SHA256:
        raise SystemExit(f'release 1.2 does not rebuild: {got} != {V1_2_SHA256}')
    return got


@functools.lru_cache(maxsize=1)
def _decided_cells():
    cells = {d['event_id']: d for d in hs.read_table(wp.DECISIONS)[0]}
    released, _ = hs.read_table(hs.RELEASE)
    for d in hs.read_table(DECISIONS)[0]:
        r = released[int(d['release_row'])]
        cells[d['event_id'], r['old_raw'], r['new_raw']] = d
    return cells


def decided_text(row):
    """(remarks, reading, words) of a form row, for build_correction_events.py."""
    cells = _decided_cells()
    d = cells.get((row['event_id'], row['old_raw'], row['new_raw']))
    if d:
        return (d['old_remark'], d['new_remark']), d['reading'], d['words']
    d = cells[row['event_id']]
    return tuple(tail_of(row[c]) for c in ('old_raw', 'new_raw')), d['reading'], d['words']


# ------------------------------------------------------------------ the release
def _recut(rows, was, csl_orig, cfr, pool):
    """Decide the rows whose text changed; give back {row number: decision}."""
    cut = {}
    for i in was:
        old, new = rows[i]['old_raw'], rows[i]['new_raw']
        rule, *remarks = remarks_of(i, old, new)
        if tuple(remarks) != (tail_of(old), tail_of(new)):
            cut[i] = rule, remarks
    first = [dict(r) for r in rows]
    settled = hs.load_decisions()
    hs.restore_v1_0(wp.restore_v1_1(first, hs.read_table(wp.DECISIONS)[0]), settled)
    export = hs.typed_cells(cfr)
    evidence_1_1 = {int(d['release_row']): d['evidence'] for d in settled}

    names = sorted({rows[i]['dict'] for i in was})
    paths = [os.path.join(csl_orig, 'v02', d, d + '.txt') for d in names]
    wanted = [{rows[i]['lcode'] for i in cut if rows[i]['dict'] == d} for d in names]
    read = dict(zip(names, pool.map(wp._read_dictionary, zip(paths, wanted, strict=True)),
                    strict=True))
    dictionaries = wp.Dictionaries({d: heads for d, (heads, _) in read.items()})
    out = {}
    for i, (rule, remarks) in cut.items():
        row = rows[i]
        typed, = export[hs._identity(first[i])]
        cells = tuple(without(row[c], r) for c, r in
                      zip(('old_raw', 'new_raw'), remarks, strict=True))
        reading, evidence, words = wp.decide(
            {**row, 'cells': cells}, typed, evidence_1_1.get(i),
            read[row['dict']][1].get(row['lcode']), dictionaries)
        out[i] = rule, *remarks, reading, evidence, words
    return out


def run_decide(source, csl_orig, cfr):
    if hs.sha256(source) != V1_2_SHA256:
        raise SystemExit(f'{source} is not release 1.2')
    rows, fields = hs.read_table(source)
    was = {int(d['release_row']): d for d in hs.read_table(wp.DECISIONS)[0]}
    decisions = []
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        recut = _recut(rows, was, csl_orig, cfr, pool)
        again = defaultdict(list)
        for i, row in enumerate(rows):
            if i not in recut and not MAYBE_HIATUS.search(row['old_iast'] + ' ' + row['new_iast']):
                continue
            kept = [row[c] for c in wp.KEPT]
            words = row['old_iast'], row['new_iast']
            if row['source_layer'] == 'git':
                if row['edit_space'] != 'iast':
                    continue
                apply_git(row, hiatus=True)
                decision = '', '', '', '', '', ''
            else:
                d = was[i]
                decision = recut.get(i) or (
                    '', tail_of(row['old_raw']), tail_of(row['new_raw']),
                    d['reading'], d['evidence'], d['words'])
                apply_form(row, decision[1:3], decision[3], decision[5])
            hiatus = i not in recut
            if hiatus and words == (row['old_iast'], row['new_iast']):
                continue
            if not hiatus:
                again[row['dict']].append((i, row))
            rule, old_remark, new_remark, *read = decision
            decisions.append(dict(zip(FIELDS, (
                i, row['event_id'], rule, old_remark, new_remark,
                'yes' if hiatus else '', *read, *kept), strict=True)))
        jobs = [(os.path.join(csl_orig, 'v02', d, d + '.txt'), part)
                for d, part in again.items()]
        for part in pool.map(hs._attribute_dictionary, jobs):
            for i, values in part:
                rows[i].update(zip(hs.ATTRIBUTION, values, strict=True))
    with open(DECISIONS, 'w', encoding='utf-8', newline='\n') as f:
        w = hs.csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
        w.writeheader()
        w.writerows(decisions)
    hs.write_table(hs.RELEASE, rows, fields)
    print(f'wrote {hs.RELEASE}  sha256 {hs.sha256(hs.RELEASE)}')
    report(decisions)


def report(decisions):
    for (rule, hiatus), n in Counter((d['rule'], d['hiatus']) for d in decisions).most_common():
        print(f"  {n:6d} {rule}{'vowels in hiatus' if hiatus else ''}")


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='1.2 rebuilds byte for byte')
    mode.add_argument('--restore-v1-2', metavar='OUT')
    mode.add_argument('--decide', metavar='V1_2_CSV')
    ap.add_argument('--csl-orig')
    ap.add_argument('--cfr')
    args = ap.parse_args(argv)
    if args.decide:
        if not (args.csl_orig and args.cfr):
            ap.error('--decide needs --csl-orig and --cfr')
        run_decide(args.decide, args.csl_orig, args.cfr)
        return 0
    if args.restore_v1_2:
        print('release 1.2 rebuilt, sha256', write_v1_2(args.restore_v1_2))
        return 0
    with hs.tempfile.TemporaryDirectory() as folder:
        write_v1_2(os.path.join(folder, 'v1.2.csv'))
    print('OK: release 1.2 rebuilds, sha256', V1_2_SHA256)
    report(hs.read_table(DECISIONS)[0])
    return 0


if __name__ == '__main__':
    sys.exit(main())
