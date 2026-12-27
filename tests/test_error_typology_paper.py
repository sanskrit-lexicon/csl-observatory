"""The error-typology paper must quote the figures of the current reports.

The paper kept the figures of data release 1.0 through three corrected releases.
This test rebuilds every table row and the main figures of the text from the
report data and looks for them in the paper, so a new release that moves a figure
fails here until the paper follows."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'observatory' / 'site' / 'src' / 'data'
PAPER = ' '.join((ROOT / 'paper-obs-t-error-typology.md').read_text(encoding='utf-8').split())


def load(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))


def signed(x):
    return f'{x:.3f}'.replace('-', '−')


def expected():
    summary, rigor, robust = (load(f'obs_t_{n}.json') for n in ('summary', 'rigor', 'robustness'))
    base, field, silver = (load(f'obs_t_{n}.json')
                           for n in ('baselines', 'baselines_field_metrics', 'silver'))
    release = load('correction_events_release.meta.json')
    gold = json.loads((ROOT / 'validation' / 'gold_metrics.json').read_text(encoding='utf-8'))

    yield f'release {release["datasetVersion"].removesuffix(".0")}'
    yield f'**{summary["events"]:,}-event**'
    ev = summary['evidence']
    yield f'{summary["derivedPct"]} % carry a derived'
    yield f'({ev["derived"]:,} derived / {ev["inferred"]:,} inferred)'

    for name, n in summary['locationDerived']:
        label = 'sense (definition)' if name == 'sense' else name
        yield f'| {label} | {n:,} | {n / ev["derived"]:.1%} |'.replace('%', ' %')
    for name, n in summary['editType']:
        label = '(none)' if name == 'none' else name
        yield f'| {label} | {n:,} | {n / summary["events"]:.1%} |'.replace('%', ' %')
    for name, d in rigor['h1_micro_edit']['minor_rate_by_location'].items():
        lo, hi = d['ci95']
        yield (f'| {name} | {d["n"]:,} | {d["minor_rate"] * 100:.1f} % '
               f'[{lo * 100:.1f}, {hi * 100:.1f}] |')
    dist = rigor['h1_micro_edit']['edit_distance']
    yield f'(p90 {dist["p90"]}, max {dist["max"]})'

    h2 = rigor['h2_cross_dictionary']
    yield f'χ² = {h2["chi2"]:,}, dof = {h2["dof"]}'
    lo, hi = h2['block_bootstrap_v_ci95']
    yield f'V = {h2["cramers_v"]}** (commit-block bootstrap CI [{lo}, {hi}])'
    yield f'alone (V = {robust["h2_location"]["git_only_v"]})'
    yield f'{robust["h1_minor_edit"]["all"][0]:.1%} of all events'.replace('%', ' %')

    def trend(d):
        return (f'{signed(d["tau"])} | {d["p_value"]:.4f} | {d["q_value"]:.4f} | '
                f'{d["first"]:.2f} → {d["last"]:.2f} |')
    for c in ('headword', 'markup', 'sense'):
        yield f'| location | {c} | ' + trend(rigor['h3_location_trends'][c])
    for c in ('spacing', 'punctuation', 'spelling', 'source-raw'):
        yield f'| edit-type | {c} | ' + trend(rigor['h3_edittype_trends'][c])
    layers = robust['h3_within_layer']
    for layer, cats in (('form', ('headword', 'sense')), ('git', ('headword', 'markup', 'sense'))):
        first, last = layers[layer]['location']['years']
        for c in cats:
            yield (f'| {layer}, {first}–{last} | {c} | '
                   + trend(layers[layer]['location']['trends'][c]))

    ocr, text = dict(summary['ocr']), dict(summary['textcrit'])
    yield (f'substitution {ocr["substitution"]:,}, insertion {ocr["insertion"]:,}, '
           f'segmentation {ocr["segmentation"]:,}, deletion {ocr["deletion"]:,}')
    yield (f'addition {text["addition"]:,}, substitution {text["substitution"]:,}, '
           f'omission {text["omission"]:,}')
    yield f'({text["metathesis"]} / {text["haplography"]} / {text["dittography"]})'
    yield f'leads ({summary["topFormConsonantConfusions"][0]["count"]},'

    yield f'on the {silver["testable_overlap"]:,} form events'
    yield f'accuracy **{base["detection"]["pairwise_accuracy"]:.3f}**'
    yield f'acc@1 **{base["correction"]["accuracy_at_1"]:.3f}**'
    loc = base['location_classification']
    yield f'accuracy **{loc["accuracy"]:.3f}** (macro-F1 {loc["macro_f1"]:.3f})'
    yield f'FPR {_find(field, "fpr"):.3f}'

    ev, n = gold['accuracyByEvidence'], gold['countsByEvidence']
    yield f'in {ev["derived"]:.1%} of the'.replace('%', ' %')
    yield f'(n = {n["derived"]}) and in {ev["inferred"] * 100:.1f} % of those'


def _find(node, key):
    """First number stored under a key that starts with `key`, at any depth."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k.lower().startswith(key):
                return v if isinstance(v, (int, float)) else _find(v, 'value')
        for v in node.values():
            if (hit := _find(v, key)) is not None:
                return hit
    return None


@pytest.mark.parametrize('text', list(expected()))
def test_paper_quotes_the_current_figure(text):
    assert text in PAPER


def test_no_category_trends_inside_one_source():
    """The paper says so in §5.6; if a release changes it, the text must change."""
    layers = load('obs_t_robustness.json')['h3_within_layer']
    q = min(d['q_value'] for la in layers.values() for axis in la.values()
            if isinstance(axis, dict) for d in axis['trends'].values())
    assert q >= 0.05
    assert f'the smallest q is {q:.2f}' in PAPER


def test_paper_claims_no_human_check_and_no_error_rate():
    assert 'No label in this corpus has been checked by a person' in PAPER
    for gone in ('entry-level error rate', 'await human expert review', 'human expert pass'):
        assert gone not in PAPER
