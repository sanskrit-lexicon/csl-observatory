#!/usr/bin/env python3
"""OBS-T word spelling: read the form-era old and new cells as typed (issue #415).

Release 1.1 read every old and new cell of the correction form as Harvard-Kyoto.
Most cells hold SLP1, the spelling of csl-orig, and many hold no Sanskrit at all:
`BAratI` became `Bāratī`, and the citation `¯BURNELL.T.` became `¯BūṛṇEḷḷ.ṭ.`.
Each row now gets one reading, which holds for both of its cells:

    slp1           one Sanskrit word in SLP1
    harvard_kyoto  one Sanskrit word in Harvard-Kyoto
    either         one word that both spellings read alike
    marked         text with markup; the SLP1 inside `{#...#}` is converted
    phrase_slp1    a phrase; the words listed in `words` are converted
    phrase_hk      the same, in Harvard-Kyoto
    iast           typed in IAST; stays as typed
    devanagari     as in release 1.1
    as_typed       a citation, abbreviation, foreign word or remark; stays as typed

Marked text and phrases follow the rule of the git years: they are converted only
when the whole correction lies in the Sanskrit, and stay as typed otherwise.
`edit_space` is `iast` for converted cells and `markup_raw` or `slp1_raw` for cells
left as typed, so that letters of a citation are not counted as Sanskrit letters.

Evidence for the spelling of one word, in this order:

    by_hand         settled by reading the row; see BY_HAND
    own_record      the new word is the headword of the row's own record, or stands
                    there as Sanskrit
    row_headword    the cell is also the row's headword, settled in release 1.1
    dictionary      the new word is a headword of the dictionary in this reading only
    any_dictionary  the same, in another Cologne dictionary
    own_text        the new word stands in the German, English or French text of the
                    row's own record
    letters         a letter that Harvard-Kyoto does not use
    period          no other evidence; from November 2014 on the form was filled in
                    in SLP1 (--decide prints how often that is wrong)

A headword that is also the old or new cell takes the reading of the pair.

The decisions are frozen in `correction_events_word_decisions.csv`. Release 1.1 is
rebuilt from them byte for byte, and `headword_spelling.py` goes on to 1.0.

    python scripts/word_pair_spelling.py --check
    python scripts/word_pair_spelling.py --restore-v1-1 v1.1.csv
    python scripts/word_pair_spelling.py --decide v1.1.csv --csl-orig DIR --cfr FILE
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import headword_spelling as hs

DECISIONS = os.path.join(hs.DATA, 'correction_events_word_decisions.csv')
V1_1_SHA256 = 'a8f7e8e294b83f750517c74d84681c50f7abab7397836f42a1440cea548f6ef8'

KEPT = ('headword_iast', *hs.ATTRIBUTION)     # 1.1 values that cannot be recomputed
FIELDS = ['release_row', 'event_id', 'reading', 'evidence', 'words',
          *(f'{c}_v1_1' for c in KEPT)]
WORD = re.compile(r"[A-Za-z/\\^'~|-]*[A-Za-z][A-Za-z/\\^'~|-]*")
PHRASE_WORD = re.compile(r"(?<![\w°*√])[A-Za-z](?:[A-Za-z/\\^'-]*[A-Za-z])?(?![\w°])")
MARKED = re.compile(
    r'(?<=\{#)(?:(?!#\}).)+|^(?:(?!\{#).)+?(?=#\})|(?<=\{)[^{}%#]+(?=\})', re.S)
SANSKRIT_SPAN = re.compile(r'\{#(.*?)#\}|<(s|s1)>(.*?)</\2>', re.S)
IAST_LETTER = re.compile('[āīūṛṝḷḹṅñṭḍṇśṣṃṁḥ]', re.I)
SANSKRIT_TEXT = {'skd', 'vcp'}                # dictionaries written in Sanskrit
SLP1_SINCE = '2014-11'

# Phrases whose spelling the other rules get wrong.
HK_PHRASES = {'vAyuvaTTitA latAH', 'aheSuH pakSapAto yastasya nAsti pratikriyA'}
# Pairs that no rule settles, as "old>new" with _ for a blank, read one by one.
BY_HAND = {
    'as_typed': '''
        Anschen>Ansehen Arcoka>NO Battledoor>Battledore Bharata-varsha>Bharata
        Brahma>brahma Cyumbeln>Cymbeln Dulness>Dullness Einde>Ende English>Sanskrit
        Erreichnng>Erreichung Ertws>Erty Ganz>Gans Gemeine>Gemeinde Hand>Hund
        Lehn>Lehm Malar>Maler Mane>Manen POLE-GAT>POLE-CAT Schlaf>Schlag Schne>Sehne
        Stiz>Sitz Teri>Teori Timimgilas-garlanded>Timi-garlanded Ungeheuer>ungeheuer
        Unwahrkeit>Unwahrheit Vihb>Vieh Wahrnehiner>Wahrnehmer
        Wiederverheirathnng>Wiederverheiratung Zusammenhbng>Zusammenhang
        aodwitya>aodwilya appropiate>appropriate audessous>au-dessous aufruhr>Aufruhr
        axala>axata beleibt>beliebt beschiessen>beschliessen bestimmmen>bestimmen
        bezichend>beziehend binde>binden brigend>bringend commwenced>commenced
        compilativen>copulativen concentritt>concentrirt cr>or devanagari>keyboard
        die>dice dopppelsinnige>doppelsinnige durchschrciten>durchschreiten
        earing>caring einem>einen erschnen>ersehnen gefasst>gefasste harska>harsha
        herbetrufen>herbeirufen icibas>ici-bas kampf>Kampf kannn>kann
        lezterem>letzterem mfn>ind mosquitos>mosquitoes nachrungsreich>nahrungsreich
        niSsapatna>nissapatna niSsneha>nissneha niSswa>nisswa ofter>often
        porceed>proceed porperties>properties pretwan>prertwan
        proprietory>proprietary reinigeh>reinigen schenswerth>sehenswerth
        timiMgIla-swallower>timiMgila-swallower titaxe>titixe unverschrt>unversehrt
        vollommen>vollkommen zukommmt>zukommt
        CONqUER> Macdonell> Manasa>Maanasa Parama> Pattra> Prajna> Srinagar>
        Seesahasra>See_sahasra Seetailayantra>See_tailayantra''',
    'slp1': '''
        ES>eS aDiziYjayati>aDiziYcayati aN>aNa bahvAsintva>bahvASintva
        tavAnaDe>tavAnaGe viramaRa>viramamRa''',
    'harvard_kyoto': '''
        azikSithTa>azikSiSTa khatvAm>khaTvAm n>nairghRRiNya
        nAtyAyataSTakRzAMrgaH>nAtyAyatakRSTazArGgaH paDitamAnin>paMDitamAnin
        paNDiza-mAnika>paNDita-mAnika raMvasaMdRS>raNvasaMdRS
        zucirbibodugrAhe>zucirbiMbodgrAhe''',
}
HAND = {pair: reading for reading, pairs in BY_HAND.items() for pair in pairs.split()}


def _tools():
    """The decoders and labels, imported late: they need sanskrit-util."""
    ac, bce = hs._tools()
    import attribute_crosswalks as xw
    return ac, bce, xw


def bare(word):
    """The word without its accent marks."""
    return re.sub(r'[/\\^]', '', word)


def cells_of(row):
    _, bce = hs._tools()
    return tuple(bce.split_new(row[c])[0].strip() for c in ('old_raw', 'new_raw'))


# ------------------------------------------------------------------- applying
def render(cell, reading, words=''):
    """One cell in IAST, given the reading of its row."""
    ac, bce = hs._tools()
    if reading == 'devanagari':
        return bce.normalize_to_iast(cell)
    if reading in ('slp1', 'either'):
        return ac.slp1_to_iast(cell)
    if reading == 'harvard_kyoto':
        return bce.hk_to_iast(cell)
    if reading in ('marked', 'phrase_slp1', 'phrase_hk'):
        to_iast = bce.hk_to_iast if reading == 'phrase_hk' else ac.slp1_to_iast
        return _on_sanskrit(cell, reading, words, to_iast)
    return cell


def _on_sanskrit(cell, reading, words, change):
    """Change the Sanskrit of marked text or of a phrase, and nothing else."""
    if reading == 'marked':
        return MARKED.sub(lambda m: change(m[0]), cell)
    listed = set(words.split())
    return PHRASE_WORD.sub(lambda m: change(m[0]) if m[0] in listed else m[0], cell)


def only_sanskrit_changed(old, new, reading, words=''):
    outside = [_on_sanskrit(c, reading, words, lambda _: '\0') for c in (old, new)]
    return old != new and outside[0] == outside[1]


def space_of(old, new, reading):
    if reading != 'as_typed':
        return 'iast'
    return 'markup_raw' if set(old + new) & set('<>{}#') else 'slp1_raw'


def _script(cell, reading):
    _, bce = hs._tools()
    if reading in ('slp1', 'marked') and re.search('[A-Za-z]', cell):
        return 'slp1'
    found = bce.detect_script(cell)
    return 'latin' if found == 'hk' and not reading.endswith(('hk', 'kyoto')) else found


def _set_words(row, old, new, space):
    """Set the words of a row and everything that is computed from them."""
    _, bce, xw = _tools()
    if (row.get('old_iast'), row.get('new_iast')) != (old, new):
        ops, distance = bce.edit_ops(old, new)
        row.update(old_iast=old, new_iast=new, edit_distance=str(distance),
                   edit_ops=json.dumps(ops, ensure_ascii=False))
    ops = json.loads(row['edit_ops'])
    row['edit_space'] = space
    row['edit_type'] = xw.edit_type_of(ops, space)
    row['errant_type'], row['ocr_class'], row['textcrit_class'] = xw.classify(ops, old, new)


def apply_reading(row, reading, words=''):
    """Give one form row the words of release 1.2, in place."""
    old, new = cells_of(row)
    _set_words(row, render(old, reading, words), render(new, reading, words),
               space_of(old, new, reading))
    row['script_old'], row['script_new'] = _script(old, reading), _script(new, reading)


def headword_of(headword, typed, row, reading):
    """The headword takes the reading of the pair when it is the same cell."""
    if reading in ('slp1', 'harvard_kyoto') and bare(typed) in map(bare, cells_of(row)):
        return render(typed, reading)
    return headword


def restore_v1_1(rows, decisions):
    """Put the 1.1 values back into 1.2 rows, in place."""
    _, bce = hs._tools()
    for d in decisions:
        row = rows[int(d['release_row'])]
        if row['event_id'] != d['event_id']:
            raise SystemExit(f"row {d['release_row']}: the release and the decisions disagree")
        old, new = cells_of(row)
        _set_words(row, bce.normalize_to_iast(old), bce.normalize_to_iast(new), 'iast')
        row['script_old'], row['script_new'] = map(bce.detect_script, (old, new))
        for c in KEPT:
            row[c] = d[f'{c}_v1_1']
    return rows


def v1_1_rows():
    """The rows of release 1.1 and their column names."""
    rows, fields = hs.read_table(hs.RELEASE)
    return restore_v1_1(rows, hs.read_table(DECISIONS)[0]), fields


def write_v1_1(path):
    """Rebuild release 1.1 at `path` and refuse anything but its exact bytes."""
    hs.write_table(path, *v1_1_rows())
    got = hs.sha256(path)
    if got != V1_1_SHA256:
        raise SystemExit(f'release 1.1 does not rebuild: {got} != {V1_1_SHA256}')
    return got


def reading_lookup():
    """event_id -> (reading, words), for build_correction_events.py."""
    return {d['event_id']: (d['reading'], d['words']) for d in hs.read_table(DECISIONS)[0]}


# ------------------------------------------------------------------- deciding
class Dictionaries:
    """Headwords of the Cologne dictionaries, in SLP1 and as IAST."""

    def __init__(self, heads):
        ac, _ = hs._tools()
        self.iast = {d: set() if d in hs.ENGLISH else {ac.slp1_to_iast(k) for k in ks}
                     for d, ks in heads.items()}
        self.any = set().union(*self.iast.values())


def _split_only(old, new):
    """`muwmowati > muw mowati`: the correction only divides the word."""
    return ' ' in new and new.replace(' ', '') == old


def _words(text):
    return set(re.findall(r'[^\W\d_]+', text))


def spelling_of_word(row, typed, headword_evidence, record, dictionaries):
    """(reading, evidence) of a row whose cells are one word each."""
    ac, bce = hs._tools()
    old, new = cells_of(row)
    pair = f'{old}>{new}'.replace(' ', '_')
    if pair in HAND:
        return HAND[pair], 'by_hand'
    word = bare(old if _split_only(old, new) else new.rstrip(':') or old)
    slp1, hk = ac.slp1_to_iast(word), bce.hk_to_iast(word)
    head, text = record or ('', '')
    sanskrit = ' '.join(m[1] or m[3] or '' for m in SANSKRIT_SPAN.finditer(text))
    foreign = _words(SANSKRIT_SPAN.sub(' ', text))
    if row['dict'] in SANSKRIT_TEXT:
        sanskrit, foreign = text, set()
    in_foreign = len(word) > 2 and word in foreign

    if all(ac.slp1_to_iast(bare(c)) == bce.hk_to_iast(bare(c)) for c in (old, new)):
        known = (slp1 in dictionaries.any or bare(typed) in (bare(old), bare(new))
                 or ac.slp1_to_iast(bare(old)) in dictionaries.any)
        return ('as_typed', 'own_text') if in_foreign and not known else ('either', '')

    if head and head == word or len(word) > 2 and word in _words(bare(sanskrit)):
        return 'slp1', 'own_record'
    if head and ac.slp1_to_iast(head) == hk != slp1:
        return 'harvard_kyoto', 'own_record'
    if bare(typed) in (bare(old), bare(new)) and ac.slp1_to_iast(typed) != bce.hk_to_iast(typed):
        if headword_evidence == 'harvard_kyoto':
            return 'harvard_kyoto', 'row_headword'
        if headword_evidence not in (None, 'undecided', 'both_words'):
            return 'slp1', 'row_headword'
    for known, evidence in ((dictionaries.iast.get(row['dict'], ()), 'dictionary'),
                            (dictionaries.any, 'any_dictionary')):
        if (slp1 in known) != (hk in known):
            return 'slp1' if slp1 in known else 'harvard_kyoto', evidence
    if in_foreign:
        return 'as_typed', 'own_text'
    if set(old + new) & (hs.NOT_HK | {'Y'}):
        return 'slp1', 'letters'
    if row['date'] >= SLP1_SINCE:
        return 'slp1', 'period'
    raise SystemExit(f'{pair}: nothing settles this row; read it and add it to BY_HAND')


def spelling_of_phrase(row, typed, dictionaries):
    """(reading, words) of a phrase. The words that are headwords in one spelling
    only tell the spelling of the row; words with a capital inside follow it."""
    ac, bce = hs._tools()
    found = list(dict.fromkeys(w for c in cells_of(row) for w in PHRASE_WORD.findall(c)))
    capital_inside = [w for w in found if len(w) > 2 and re.search('[a-z][^a-z]*[A-Z]', w)]
    votes = Counter(phrase_hk=cells_of(row)[0] in HK_PHRASES and len(found))
    for w in capital_inside:
        core = bare(w).strip("'-")
        votes['phrase_slp1'] += ac.slp1_to_iast(core) in dictionaries.any
        votes['phrase_hk'] += bce.hk_to_iast(core) in dictionaries.any
    is_head = [w for w in found if len(w) > 2 and w == typed]
    if not is_head and not votes.total():
        return 'as_typed', ''
    reading = 'phrase_hk' if votes['phrase_hk'] > votes['phrase_slp1'] else 'phrase_slp1'
    return reading, ' '.join(dict.fromkeys(is_head + capital_inside))


def decide(row, typed, headword_evidence, record, dictionaries):
    """(reading, evidence, words) of one form row."""
    old, new = cells_of(row)
    both = f'{old} {new}'
    if re.search('[ऀ-ॿ]', both):
        return 'devanagari', '', ''
    if '{#' in both or '#}' in both or re.search(r'\{[^{}%]*\}1\{', both):
        whole = only_sanskrit_changed(old, new, 'marked')
        return 'marked' if whole else 'as_typed', '', ''
    if '¯' in both or '‹' in both or not re.search('[A-Za-z]', both):
        return 'as_typed', '', ''
    if (all(not c or WORD.fullmatch(c.removesuffix(':')) for c in (old, new))
            or WORD.fullmatch(old) and _split_only(old, new)):
        return *spelling_of_word(row, typed, headword_evidence, record, dictionaries), ''
    reading, words = spelling_of_phrase(row, typed, dictionaries)
    if reading != 'as_typed' and not only_sanskrit_changed(old, new, reading, words):
        reading, words = 'as_typed', ''
    if reading == 'as_typed' and IAST_LETTER.search(both):
        reading = 'iast'
    return reading, '', words


def _read_dictionary(job):
    """Headwords of one dictionary and the records its form rows point to."""
    path, wanted = job
    if not os.path.exists(path):
        return [], {}
    with open(path, encoding='utf-8') as f:
        text = f.read()
    heads, records = [], {}
    for m in re.finditer(r'^<L>([^<]*)<pc>[^<]*<k1>([^<\n]*)(.*?)^<LEND>', text, re.M | re.S):
        heads.append(m[2])
        if m[1] in wanted:
            records[m[1]] = m[2], m[3]
    return heads, records


def run_decide(source, csl_orig, cfr):
    if hs.sha256(source) != V1_1_SHA256:
        raise SystemExit(f'{source} is not release 1.1')
    rows, fields = hs.read_table(source)
    first, _ = hs.read_table(source)
    settled = hs.load_decisions()
    hs.restore_v1_0(first, settled)
    export = hs.typed_cells(cfr)
    evidence_1_1 = {int(d['release_row']): d['evidence'] for d in settled}
    form = [i for i, r in enumerate(rows) if r['source_layer'] == 'form']
    typed = {}
    for i in form:
        typed[i], = export[hs._identity(first[i])]
    by_dict = defaultdict(list)
    for i in form:
        by_dict[rows[i]['dict']].append(i)
    names = sorted(by_dict, key=lambda d: -len(by_dict[d]))
    paths = [os.path.join(csl_orig, 'v02', d, d + '.txt') for d in names]

    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        wanted = [{rows[i]['lcode'] for i in by_dict[d]} for d in names]
        read = dict(zip(names, pool.map(_read_dictionary, zip(paths, wanted, strict=True)),
                        strict=True))
        dictionaries = Dictionaries({d: heads for d, (heads, _) in read.items()})
        decisions = []
        for i in form:
            row = rows[i]
            reading, evidence, words = decide(
                row, typed[i], evidence_1_1.get(i),
                read[row['dict']][1].get(row['lcode']), dictionaries)
            decisions.append(dict(zip(FIELDS, (
                i, row['event_id'], reading, evidence, words, *(row[c] for c in KEPT)),
                strict=True)))
            row['headword_iast'] = headword_of(row['headword_iast'], typed[i], row, reading)
            apply_reading(row, reading, words)
        jobs = [(p, [(i, rows[i]) for i in by_dict[d]])
                for p, d in zip(paths, names, strict=True)]
        for part in pool.map(hs._attribute_dictionary, jobs):
            for i, values in part:
                rows[i].update(zip(hs.ATTRIBUTION, values, strict=True))

    seen = {}
    for d in decisions:
        key, value = d['event_id'], (d['reading'], d['words'])
        if seen.setdefault(key, value) != value:
            raise SystemExit(f'{key}: two readings for one event')
    with open(DECISIONS, 'w', encoding='utf-8', newline='\n') as f:
        w = hs.csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
        w.writeheader()
        w.writerows(decisions)
    hs.write_table(hs.RELEASE, rows, fields)
    print(f'wrote {hs.RELEASE}  sha256 {hs.sha256(hs.RELEASE)}')
    late = Counter(d['reading'] for d in decisions
                   if rows[d['release_row']]['date'] >= SLP1_SINCE
                   and d['reading'] in ('slp1', 'harvard_kyoto') and d['evidence'] != 'period')
    print(f'  since {SLP1_SINCE}, words settled without the period rule: {dict(late)}')
    report(decisions)


def report(decisions):
    for (reading, evidence), n in sorted(Counter(
            (d['reading'], d['evidence']) for d in decisions).items()):
        print(f'  {n:6d} {reading} {evidence}')


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='1.1 rebuilds byte for byte')
    mode.add_argument('--restore-v1-1', metavar='OUT')
    mode.add_argument('--decide', metavar='V1_1_CSV')
    ap.add_argument('--csl-orig')
    ap.add_argument('--cfr')
    args = ap.parse_args(argv)
    if args.decide:
        if not (args.csl_orig and args.cfr):
            ap.error('--decide needs --csl-orig and --cfr')
        run_decide(args.decide, args.csl_orig, args.cfr)
        return 0
    if args.restore_v1_1:
        print('release 1.1 rebuilt, sha256', write_v1_1(args.restore_v1_1))
        return 0
    with hs.tempfile.TemporaryDirectory() as folder:
        write_v1_1(os.path.join(folder, 'v1.1.csv'))
    print('OK: release 1.1 rebuilds, sha256', V1_1_SHA256)
    report(hs.read_table(DECISIONS)[0])
    return 0


if __name__ == '__main__':
    sys.exit(main())
