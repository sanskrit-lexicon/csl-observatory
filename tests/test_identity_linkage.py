"""Anthology Move 7 identity-linkage instrument (H9007) — ladder, consent fence, measurement rule.

Covers `scripts/identity_linkage.py`: the sample is consented rows plus hand-checked
pairs (never imputed), a level is measured only above MIN_PROPOSED, matcher rungs
are consent-gated, and the instrument leaves its inputs byte-identical while
writing nothing but its own report.
"""
from __future__ import annotations

import ast
import hashlib
import json
import sys

import pytest
from conftest import REPO_ROOT

sys.path.insert(0, str(REPO_ROOT / 'scripts'))

import identity_linkage as il  # noqa: E402
import identity_linkage_ladder as ll  # noqa: E402
import identity_linkage_report as rp  # noqa: E402
import identity_linkage_sample as sm  # noqa: E402
from identity_linkage_sample import OUT_MD  # noqa: E402


# --------------------------------------------------------------------- ladder
def _rec(s, person='p', consented=False):
    return ll.Rec(s, person, consented)


def test_keys_fold_names_and_keep_login_orcid_email_distinct():
    assert ll.key_name_fold(_rec('Mārcis Gasūns')) == ll.key_name_fold(_rec('Marcis Gasuns'))
    assert ll.key_name_exact(_rec('Mārcis Gasūns')) != ll.key_name_exact(_rec('Marcis Gasuns'))
    assert ll.key_name_tokens(_rec('Dr. Dhaval Patel')) == ll.key_name_tokens(_rec('Dhaval Patel'))
    assert ll.key_name_fold(_rec('Jim Funderburk')) != ll.key_name_fold(_rec('James Funderburk'))
    assert ll.key_login(_rec('Gasyoun')) == ll.key_login(_rec('gasyoun'))
    assert ll.key_email(_rec('A@B.de')) == ll.key_email(_rec('a@b.de'))
    assert ll.key_login(_rec('Jim Funderburk')) is None  # a name is not a login


def test_placeholder_orcid_is_never_a_key():
    assert ll.is_real_orcid('0000-0003-4513-884X')
    for bad in ('PLACEHOLDER-PATEL', '', '0000-0003-4513-884', None):
        assert not ll.is_real_orcid(bad)
    assert ll.key_orcid(_rec('PLACEHOLDER-PATEL')) is None


def test_noreply_address_derives_the_login_and_drops_the_numeric_id():
    assert ll.key_noreply(_rec('74726889+AnnaR@users.noreply.github.com')) == ('login', 'annar')
    assert ll.key_noreply(_rec('AnnaR')) == ('login', 'annar')
    assert ll.key_noreply(_rec('someone@gmail.com')) is None


def test_within1_is_substitution_insertion_deletion_only():
    assert ll.within1('abc', 'abc') and ll.within1('abc', 'abd') and ll.within1('abc', 'abcd')
    assert not ll.within1('abc', 'ade') and not ll.within1('abc', 'a')


# -------------------------------------------------------------- measurement rule
def test_clopper_pearson_matches_the_declared_bar():
    """29 clean pairs bound a zero rate under 10%; 28 do not — that is why MIN_PROPOSED is 30."""
    assert sm.MIN_PROPOSED == 30
    assert sm.upper_bound_onesided(0, 29) < 0.10 < sm.upper_bound_onesided(0, 28)
    assert sm.upper_bound_onesided(0, 29) == pytest.approx(1 - 0.05 ** (1 / 29))
    assert sm.clopper_pearson(0, 0) == (0.0, 1.0)  # nothing proposed: no information
    assert sm.clopper_pearson(0, 29)[1] > 0.10  # the two-sided interval is the wider one


def _sample(specs):
    """specs: (person, consented, distinct, [strings]) — a tiny hand-checked sample."""
    s = sm.Sample()
    s.recs = [ll.Rec(x, person, consented) for person, consented, _, xs in specs for x in xs]
    distinct = {p for p, _, d, _ in specs if d}

    def label(a, b):
        if a.person == b.person:
            return ('same', 'alias-declared')
        if a.person in distinct and b.person in distinct:
            return ('different', 'explicit-distinct-note')
        return None

    s.label = label
    return s


def test_unmeasured_verdicts_below_the_bar_and_measured_above_it():
    many = [(f'n{i}', False, True, [f'Name{i} Person']) for i in range(8)]  # 28 distinct pairs
    rows, _ = sm.measure(_sample(many), levels=[ll.ladder()[4]])
    assert rows[0]['verdict'].startswith('unmeasured — sample too small (0')
    big = [(f'n{i}', True, True, [f'Name{i} Person']) for i in range(9)]  # 36 consented pairs
    rows, _ = sm.measure(_sample(big), levels=[ll.ladder()[-1]], llm=_AlwaysSame())
    assert rows[0]['verdict'] == 'measured'
    assert rows[0]['false'] == 36 and rows[0]['hi'] == 1.0  # a judge that says yes to everything


class _AlwaysSame:
    def __init__(self):
        self.calls = []

    def same_person(self, a, b):
        self.calls.append((a, b))
        return True

    def embed(self, _s):
        return [1.0, 0.0]


def test_consent_gate_never_submits_an_unconsented_string():
    llm = _AlwaysSame()
    s = _sample([('a', True, True, ['Ann One', 'A. One']),
                 ('b', False, True, ['Bob Two']),
                 ('c', True, True, ['Cy Three'])])
    rows, _ = sm.measure(s, levels=[ll.ladder()[-1]], llm=llm)
    sent = {x for pair in llm.calls for x in pair}
    assert sent == {'Ann One', 'A. One', 'Cy Three'}  # Bob never leaves the machine
    assert rows[0]['true'] == 1 and rows[0]['false'] == 2 and rows[0]['cand_neg'] == 2


def test_one_consented_person_leaves_no_admissible_negative_pair():
    llm = _AlwaysSame()
    s = _sample([('a', True, True, ['Ann One', 'A. One']), ('c', False, True, ['Cy Three'])])
    rows, _ = sm.measure(s, levels=[ll.ladder()[-1]], llm=llm)
    assert rows[0]['cand_neg'] == 0
    assert rows[0]['verdict'] == 'unmeasured — no admissible different-person pair (consent gate)'
    assert len(llm.calls) == 1


def test_matcher_rungs_refuse_to_run_without_a_backend():
    rows, _ = sm.measure(_sample([('a', True, True, ['Ann One', 'A. One'])]))
    by = {r['level']: r for r in rows}
    assert 'no llm backend configured' in by['llm_pair']['verdict']
    assert 'no embedding backend configured' in by['embedding_cos']['verdict']
    assert by['llm_pair']['true'] == 0  # a partial count is not reported as one


def test_parse_llm_verdict_accepts_only_the_strict_object():
    assert ll.parse_llm_verdict('{"same": true}') is True
    assert ll.parse_llm_verdict('{"same": null}') is None
    for bad in ('{"same": "yes"}', '{"same": true, "note": "x"}', 'same!', '[true]'):
        with pytest.raises((ValueError, TypeError)):
            ll.parse_llm_verdict(bad)


def test_http_backend_refuses_a_plain_remote_url():
    with pytest.raises(ValueError):
        ll.HttpLlmBackend('http://example.com/v1/chat/completions', 'm')
    assert ll.HttpLlmBackend('https://example.com/v1/chat/completions', 'm').model == 'm'
    assert ll.HttpLlmBackend('http://localhost:11434/v1/chat/completions', 'm')


# ------------------------------------------------------------ committed sample
def test_committed_sample_reproduces_the_documented_exclusions():
    s = sm.load_sample()
    c = s.counts
    # Counts of the weekly dataset are compared with that dataset, not with a literal:
    # `== 286` turned the first refresh with a new contributor red (27-12-2026).
    manifest = json.loads((REPO_ROOT / 'data' / 'manifest.json').read_text(encoding='utf-8'))
    assert c['contributor_rows'] == manifest['files']['contributors.csv']
    assert c['consented_rows'] == 1  # consent is recorded by a person, never by a refresh
    # Known identities can only grow from the map, so newcomers stay unidentified.
    assert c['human_logins'] >= 16
    assert c['human_logins'] - c['unidentifiable_logins'] <= len(
        json.loads(INPUTS[0].read_text(encoding='utf-8')))
    assert 0 < c['unidentifiable_logins'] < c['human_logins']
    _rows, meta = sm.measure(s)
    assert meta['neg_consented'] == 0  # one consented person: no different-person pair exists


def test_no_level_is_claimed_measured_on_the_committed_sample():
    rows, _ = sm.measure(sm.load_sample())
    assert all(r['verdict'].startswith('unmeasured') for r in rows)
    assert all(r['false'] == 0 for r in rows)


# ----------------------------------------------------------------------- fence
INPUTS = [
    REPO_ROOT / 'scripts' / 'contributors_map.json',
    REPO_ROOT / 'data' / 'contributors_map.json',
    REPO_ROOT / 'observatory' / 'site' / 'src' / 'data' / 'contributors.csv',
]


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_fence_inputs_are_byte_unchanged_by_a_run():
    before = {p: _digest(p) for p in INPUTS}
    text = rp.build_report()
    assert before == {p: _digest(p) for p in INPUTS}
    assert rp.consent_digest() in text  # the canary a reviewer can grep
    assert _digest(INPUTS[2]) in text  # contributor dataset digest printed
    assert json.loads(INPUTS[0].read_text(encoding='utf-8'))['gasyoun']['consent'] == 'yes'


def test_consent_values_are_only_yes_no_or_empty():
    cmap = json.loads(INPUTS[0].read_text(encoding='utf-8'))
    values = {(v.get('consent') or '') for k, v in cmap.items() if not k.startswith('_')}
    assert values <= {'yes', 'no', ''} and 'yes' in values


def test_instrument_has_exactly_one_write_target_and_no_linkage_output_mode():
    modules = sorted((REPO_ROOT / 'scripts').glob('identity_linkage*.py'))
    assert len(modules) == 4
    writes, sources = [], []
    for path in modules:
        src = path.read_text(encoding='utf-8')
        sources.append(src)
        tree = ast.parse(src)
        writes += [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                   and isinstance(n.func, ast.Name) and n.func.id == 'open' and any(
                       isinstance(k, ast.Constant) and k.value in ('w', 'a') for k in n.args[1:2])]
    assert len(writes) == 1 and 'OUT_MD' in ast.unparse(writes[0])
    assert not any('subprocess' in src for src in sources)  # nothing shelled out; no raw site
    assert not any('--allow' in src for src in sources)  # no flag lifts the consent gate
    assert not (REPO_ROOT / 'reports' / 'identity_links.csv').exists()


def test_cli_check_mode_is_green_and_has_no_output_mode_but_the_report():
    assert il.main(['--check']) == 0  # argparse wiring, no network, no write
    assert OUT_MD.endswith('identity_linkage_measurement.md')


def test_committed_report_matches_a_fresh_regeneration():
    committed = (REPO_ROOT / 'reports' / 'identity_linkage_measurement.md').read_text(
        encoding='utf-8')
    assert committed == rp.build_report()
    assert any('PRODUCTION GATE' in line for line in committed.splitlines()[:12])  # header gate
