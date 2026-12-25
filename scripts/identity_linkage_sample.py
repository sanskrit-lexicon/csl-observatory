#!/usr/bin/env python3
"""Measurement sample and the false-match measurement for the identity-linkage ladder.

Companion module of `scripts/identity_linkage.py` (the instrument contract and
measurement rule live in that file's docstring).

The gold labels are the repository's hand-curated identity maps:
`scripts/contributors_map.json` (canonical login -> identity, aliases, consent)
and `data/contributors_map.json` (alias -> canonical login). Two strings declared
under one canonical identity form a **same-person** pair; strings under two
declared-distinct identities form a **different-person** pair. Pairs touching an
unidentified login are *unknown* and are excluded, never imputed.
"""
import csv
import json
import math
import os
import re
from collections import defaultdict

from identity_linkage_ladder import (
    BackendUnavailable,
    Rec,
    consent_admits,
    has_recorded_consent,
    is_real_orcid,
    ladder,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'observatory', 'site', 'src', 'data')
CMAP = os.path.join(HERE, 'contributors_map.json')
ALIAS_TABLE = os.path.join(ROOT, 'data', 'contributors_map.json')
CONTRIB = os.path.join(DATA, 'contributors.csv')
OUT_MD = os.path.join(ROOT, 'reports', 'identity_linkage_measurement.md')

# Pre-declared measurement rule (fixed a priori, never tuned on the sample).
MIN_PROPOSED = 30

# Map entries that are not attributable to a person at all (their own notes:
# "commits cannot be reliably attributed" / "attribution unclear"). Pairs
# touching them are unknown, never a negative.
NON_PERSON_ENTRIES = {'you@example.com', 'root@localhost.localdomain'}
_DISTINCT_NOTE = re.compile(r'not an alias|distinct contributor', re.I)


# --------------------------------------------------------------- sample + gold
class Sample:
    def __init__(self):
        self.recs = []            # all identity strings of non-bot, attributable entries
        self.labels = {}          # frozenset({a, b}) -> ('same'|'different', source)
        self.counts = {}          # sample accounting printed in the report


def load_sample(cmap_path=CMAP, alias_path=ALIAS_TABLE, contrib_path=CONTRIB):
    """Consented rows + hand-checked pairs. Nothing is imputed; unknown stays unknown."""
    cmap = json.load(open(cmap_path, encoding='utf-8'))
    entries = {k: v for k, v in cmap.items() if not k.startswith('_')}
    aliases = json.load(open(alias_path, encoding='utf-8')).get('aliases', {}) if os.path.exists(
        alias_path) else {}

    # contributor dataset: row count + the human logins (the "9 unidentifiable" denominator)
    rows = list(csv.DictReader(open(contrib_path, encoding='utf-8')))
    # same bot rule as scripts/contributor_identity.py: typed bot in the dataset OR flagged in the map
    humans = {r['login'] for r in rows
              if r['type'].strip().lower() != 'bot'
              and not (entries.get(r['login']) or {}).get('is_bot')}

    recs, owners = [], defaultdict(set)
    placeholder_orcids = 0
    consented, empty_consent = 0, 0
    identified, declared_distinct = set(), set()
    unattributable = 0

    present = set()

    def add(s, person, consented_flag):
        if (s, person) in present:  # a real_name repeated in its own alias list is one string
            return
        present.add((s, person))
        recs.append(Rec(s, person, consented_flag))
        owners[s].add(person)

    for key, m in entries.items():
        if m.get('is_bot'):
            continue
        consented_flag = has_recorded_consent(m.get('consent'))
        consented += consented_flag
        empty_consent += not consented_flag
        if key in NON_PERSON_ENTRIES:
            unattributable += 1
            continue
        name = (m.get('real_name') or '').strip()
        is_identified = bool(name) and (name.casefold() != key.casefold() or ' ' in key.strip())
        if is_identified:
            identified.add(key)
        if _DISTINCT_NOTE.search(m.get('notes') or ''):
            declared_distinct.add(key)
        add(key, key, consented_flag)
        if name and name.casefold() != key.casefold():
            add(name, key, consented_flag)
        orcid = (m.get('orcid') or '').strip()
        if orcid:
            if is_real_orcid(orcid):
                add(orcid, key, consented_flag)
            else:
                placeholder_orcids += 1
        for a in m.get('aliases') or []:
            if a.casefold() != key.casefold():
                add(a, key, consented_flag)
    for alias, canon in aliases.items():
        if canon in entries and not entries[canon].get('is_bot') and alias.casefold() != canon.casefold():
            cflag = has_recorded_consent(entries[canon].get('consent'))
            if not any(r.s == alias and r.person == canon for r in recs):
                add(alias, canon, cflag)
            owners[alias].add(canon)

    by_person = defaultdict(list)
    for r in recs:
        by_person[r.person].append(r)
    distinct_persons = identified | declared_distinct

    # a login is unidentifiable when no confirmed name is on file: absent from the map,
    # or carrying no real_name, or a real_name that merely echoes the login
    unidentifiable = sorted(lg for lg in humans if lg not in identified)

    labels = {}
    n_explicit = n_canonical = 0

    def put(a, b, label, source):
        labels.setdefault(frozenset((a.s, b.s)), (label, source))

    for _person, rs in by_person.items():
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                if a.s != b.s:
                    put(a, b, 'same', 'alias-declared')
    persons = sorted(by_person)
    for i, p in enumerate(persons):
        for q in persons[i + 1:]:
            if p not in distinct_persons or q not in distinct_persons:
                continue
            src = 'explicit-distinct-note' if (p in declared_distinct or q in declared_distinct) \
                else 'canonical-map-distinct'
            n_explicit += src == 'explicit-distinct-note'
            n_canonical += src == 'canonical-map-distinct'
            for a in by_person[p]:
                for b in by_person[q]:
                    put(a, b, 'different', src)

    # a string owned by two identities makes every pair touching it unknown
    contested = {s for s, o in owners.items() if len(o) > 1}

    def label(a, b):
        if a.person == b.person and a.s != b.s:
            return labels.get(frozenset((a.s, b.s)))
        if a.s in contested or b.s in contested:
            return None
        return labels.get(frozenset((a.s, b.s)))

    s = Sample()
    s.recs = recs
    s.label = label
    s.contested = contested
    s.counts = {
        'contributor_rows': len(rows),
        'human_logins': len(humans),
        'consented_rows': consented,
        'empty_consent_entries': empty_consent,
        'unidentifiable_logins': len(unidentifiable),
        'unattributable_entries': unattributable,
        'placeholder_orcids': placeholder_orcids,
        'identity_strings': len(recs),
        'persons': len(by_person),
    }
    return s


def pair_label(s, a, b):
    return s.label(a, b)



# ------------------------------------------------------------------- measuring
def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p), in log space (n is small here, but stay safe)."""
    if p <= 0:
        return 1.0
    if p >= 1:
        return 0.0
    lg = math.lgamma(n + 1)
    lp, lq = math.log(p), math.log1p(-p)
    return sum(math.exp(lg - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
               for i in range(k + 1))


def clopper_pearson(k, n, alpha=0.05):
    """Exact 95% interval for k successes in n trials. Returns (lo, hi) in [0, 1]."""
    if n == 0:
        return (0.0, 1.0)
    lo = 0.0 if k == 0 else _solve(lambda p: 1.0 - binom_cdf(k - 1, n, p), 1 - alpha / 2)
    hi = 1.0 if k == n else _solve(lambda p: binom_cdf(k, n, p), alpha / 2)
    return (lo, hi)


def upper_bound_onesided(k, n, alpha=0.05):
    """One-sided 95% upper confidence bound for k successes in n trials.

    This is the bound the measurement bar is stated in: with 29 clean pairs it is
    9.8% (< 10%), with 28 it is 10.2%. The table's interval stays two-sided.
    """
    if n == 0:
        return 1.0
    return 1.0 if k == n else _solve(lambda p: binom_cdf(k, n, p), alpha)


def _solve(f, target, iters=80):
    """Bisection for f(p) == target on a monotone-decreasing tail."""
    lo, hi = 0.0, 1.0
    for _ in range(iters):
        mid = (lo + hi) / 2
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def measure(s, levels=None, llm=None, embedding=None):
    """One row per level: proposed true / false / unlabelled, exact interval, verdict."""
    ctx = {'llm': llm, 'embedding': embedding}
    pairs = all_pairs(s)
    def is_same(lab):
        return bool(lab) and lab[0] == 'same'

    def is_diff(lab):
        return bool(lab) and lab[0] == 'different'
    meta = {
        'pos_total': sum(1 for a, b in pairs if is_same(pair_label(s, a, b))),
        'pos_consented': sum(1 for a, b in pairs
                             if consent_admits(a, b) and is_same(pair_label(s, a, b))),
        'neg_consented': sum(1 for a, b in pairs
                             if consent_admits(a, b) and is_diff(pair_label(s, a, b))),
    }
    out = []
    for lv in levels or ladder():
        cand = [(a, b) for a, b in pairs if lv.candidate(a, b)]
        cand_pos = sum(1 for a, b in cand if is_same(pair_label(s, a, b)))
        cand_neg = sum(1 for a, b in cand if is_diff(pair_label(s, a, b)))
        tp = fm = unl = 0
        missing = None
        for a, b in cand:
            try:
                got = lv.propose(a, b, ctx)
            except BackendUnavailable as e:
                missing = str(e)
                tp = fm = unl = 0  # a partial count is not a measurement; report none
                break
            if not got:
                continue
            lab = pair_label(s, a, b)
            if lab is None:
                unl += 1
            elif lab[0] == 'same':
                tp += 1
            else:
                fm += 1
        n = tp + fm
        if missing:
            verdict = f'unmeasured — no {missing} backend configured (nothing leaves the machine)'
        elif cand_neg == 0:
            why = 'consent gate' if lv.backend else 'no second record carries this key'
            verdict = f'unmeasured — no admissible different-person pair ({why})'
        elif n < MIN_PROPOSED:
            verdict = f'unmeasured — sample too small ({n} labelled pairs proposed, < {MIN_PROPOSED})'
        else:
            verdict = 'measured'
        lo, hi = clopper_pearson(fm, n)
        out.append({
            'level': lv.name, 'folds': lv.folds, 'true': tp, 'false': fm, 'unlabelled': unl,
            'n': n, 'lo': lo, 'hi': hi, 'recall': (tp / cand_pos) if cand_pos else 0.0,
            'cand_pos': cand_pos, 'cand_neg': cand_neg, 'verdict': verdict,
            'backend': lv.backend or '',
        })
    return out, meta


def all_pairs(s):
    """Every unordered pair of distinct identity strings in the sample."""
    return [(a, b) for i, a in enumerate(s.recs) for b in s.recs[i + 1:] if a.s != b.s]

