"""H7122 — the headline-claims gate must pass on a clean tree and REFUSE a
mutated one. A gate that only ever passes proves nothing, so every refusal path
gets a positive control here."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

import headline_claims as hc  # noqa: E402


@pytest.fixture()
def mutate():
    """Rewrite a repo file for the duration of one test, then restore it byte-exactly."""
    originals: dict[Path, str] = {}

    def _mutate(rel: str, old: str, new: str) -> Path:
        path = ROOT / rel
        if path not in originals:
            originals[path] = path.read_text(encoding='utf-8')
        text = originals[path]
        assert old in text, f'mutation anchor not found in {rel}: {old!r}'
        path.write_text(text.replace(old, new, 1), encoding='utf-8')
        return path

    yield _mutate
    for path, text in originals.items():
        path.write_text(text, encoding='utf-8')


def test_clean_tree_passes():
    """The committed tree must be claim-clean — otherwise the gate is noise."""
    assert hc.check(ROOT) == []


def test_registry_covers_every_surfaced_number():
    """Every claim points at a real file and actually matches something."""
    claims = hc.load_claims(ROOT)
    assert claims, 'registry is empty'
    for claim in claims:
        path = ROOT / claim.file
        assert path.exists(), f'{claim.id}: missing surface {claim.file}'
        text = path.read_text(encoding='utf-8')
        assert __import__('re').search(claim.pattern, text), (
            f'{claim.id}: pattern matches nothing in {claim.file}')


def test_snapshots_disagree_which_is_why_the_gate_exists():
    """The two snapshots are genuinely different — if they ever converge, the
    authority document and the divergence report need revisiting."""
    snaps = hc.snapshots(ROOT)
    live, offline = snaps[hc.LIVE_ID], snaps[hc.OFFLINE_ID]
    assert live.values['repos'] != offline.values['repos']
    assert live.values['issues_prs'] != offline.values['issues_prs']
    for snap in (live, offline):
        assert snap.values['issues'] + snap.values['prs'] == snap.values['issues_prs']


def test_mutated_number_is_refused_and_named(mutate):
    """Cross-snapshot contamination: the offline report quoting the live commit count."""
    # Anchor on whatever the committed report currently says — the monthly
    # refresh rewrites this number, so a literal anchor here would rot every
    # month (it did, on the 2026-11-08 refresh).
    text = (ROOT / 'reports/velocity_timeline.md').read_text(encoding='utf-8')
    current = re.search(
        r'\| Commits \(all repos, all years\) \| (?P<commits>[\d,]+) \|',
        text).group('commits')
    live = hc.snapshots(ROOT)[hc.LIVE_ID].values['commits']
    other = f'{live:,}'
    if other == current:  # snapshots converged for this value — perturb instead
        other = f'{int(current.replace(",", "")) + 1:,}'
    mutate('reports/velocity_timeline.md',
           f'| Commits (all repos, all years) | {current} |',
           f'| Commits (all repos, all years) | {other} |')
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'velocity.headline.commits' and f.line == 9 for f in findings), findings
    message = str(next(f for f in findings if f.claim_id == 'velocity.headline.commits'))
    assert other in message and current in message
    assert 'csl-obs/org@1.0.0' in message


def test_unregistered_number_is_refused(mutate):
    """A hand-typed headline number on a swept surface, with no claim behind it."""
    # The injected values must be CURRENT live tokens (they are what the
    # uncovered guard sweeps); literals here rotted on the 2026-11-18 landing.
    live = hc.snapshots(ROOT)[hc.LIVE_ID].values
    injected = (f'same population as the {live["repos"]} repos, '
                f'{live["commits"]:,} commits, and the 76 repositories')
    mutate('article/00-report-narrative.md',
           'same population as the 76 repositories',
           injected)
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'uncovered-number' and f.file == 'article/00-report-narrative.md'
               for f in findings), findings


def test_per_contributor_repo_stat_cannot_collide_with_headline_token():
    """2026-11-21 refresh: the LIVE human count (74) equalled dependabot's
    repos_touched_count (74), so 'across 74 repos' tripped the swept-number
    guard and blocked the snapshot commit. The generator writes 'distinct
    repos' so the number is not immediately followed by the trigger word;
    pin both the generator phrasing and the guard's non-match."""
    import render_reports  # noqa: PLC0415 — sibling module, path set at import

    rendered = render_reports.render_contributors([{
        'login': 'dependabot[bot]', 'role': 'contributor',
        'commits_total': 336, 'repos_touched_count': 74,
        'issues_created': 0, 'additions_total': 0, 'deletions_total': 0,
        'commits_per_repo': {},
    }])
    assert 'across 74 distinct repos' in rendered, rendered

    n = hc.snapshots(ROOT)[hc.LIVE_ID].values['contributors']
    patterns = hc._headline_tokens(ROOT)
    old = f'- **Commits**: 336 across {n} repos'
    new = f'- **Commits**: 336 across {n} distinct repos'
    assert any(p.search(old) for p in patterns), 'positive control rotted'
    assert not any(p.search(new) for p in patterns), new


def test_derived_delta_line_token_collision_is_not_uncovered(mutate):
    """2026-12-21 refresh red: the regenerated delta line's commit delta
    (15,783 − 13,942) landed on 1,841 — the offline snapshot's PR count —
    and the uncovered-number guard called the derived restatement uncovered.
    The delta line is recomputed by update_headline_numbers from the
    claim-covered rows above it, so a token collision there must stay green
    (the allowlist route flip-flops: on a collision-free week the entry
    excuses nothing and stale-allowlist fires)."""
    offline_prs = f"{hc.snapshots(ROOT)[hc.OFFLINE_ID].values['prs']:,}"
    snaps = hc.snapshots(ROOT)
    gap = snaps[hc.LIVE_ID].values['repos'] - snaps[hc.OFFLINE_ID].values['repos']
    old = f'**Delta** (live − offline): {gap} repositories'
    new = f'**Delta** (live − offline): {offline_prs} repositories'
    assert old in (ROOT / 'reports/snapshot_divergence.md').read_text(encoding='utf-8')
    mutate('reports/snapshot_divergence.md', old, new)
    assert any(p.search(new) for p in hc._headline_tokens(ROOT)), 'positive control rotted'
    assert hc.check(ROOT) == []


def test_uncovered_token_outside_the_delta_line_still_fires(mutate):
    """Negative control for the derived-line exemption: the same colliding
    token on an UNLABELED line of the same file must still be refused — the
    exemption is keyed to the generator's line prefix, not to the file."""
    offline_prs = f"{hc.snapshots(ROOT)[hc.OFFLINE_ID].values['prs']:,}"
    snaps = hc.snapshots(ROOT)
    gap = snaps[hc.LIVE_ID].values['repos'] - snaps[hc.OFFLINE_ID].values['repos']
    old = f'**Delta** (live − offline): {gap} repositories'
    new = f'Delta-ish prose: {offline_prs} repositories'
    mutate('reports/snapshot_divergence.md', old, new)
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'uncovered-number'
               and f.file == 'reports/snapshot_divergence.md' for f in findings), findings


def test_unrelated_number_equal_to_a_total_is_not_uncovered(mutate):
    """A measurement that happens to equal this week's total quotes nothing.

    Before 27-12-2026 the guard matched bare digits, so roughly one weekly refresh
    in three would have been refused over a number that had stood there for months.
    """
    commits = f"{hc.snapshots(ROOT)[hc.LIVE_ID].values['commits']:,}"
    anchor = '## Why they differ'
    mutate('reports/snapshot_divergence.md', anchor, f'The corpus has {commits} tokens.\n\n{anchor}')
    assert hc.check(ROOT) == []


@pytest.mark.parametrize('added', [
    'The organisation has {n} commits.',
    '| Commits | Year |\n|---|---|\n| {n} | all |',
])
def test_same_number_named_as_a_total_still_fires(mutate, added):
    """Negative control: say what is counted, in the line or the table header, and it is a quote."""
    commits = f"{hc.snapshots(ROOT)[hc.LIVE_ID].values['commits']:,}"
    anchor = '## Why they differ'
    mutate('reports/snapshot_divergence.md', anchor, added.format(n=commits) + f'\n\n{anchor}')
    assert any(f.claim_id == 'uncovered-number' for f in hc.check(ROOT))


def test_missing_claim_pattern_is_refused(mutate):
    """A surface rewritten so the claim no longer matches must fail, not silently pass."""
    mutate('reports/bus_factor.md',
           '| Distinct human contributors |',
           '| Human beings who contributed |')
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'busfactor.headline.contributors' for f in findings), findings


def test_stale_allowlist_entry_is_refused(monkeypatch):
    """An exemption that no longer excuses anything is dead weight and must fail."""
    monkeypatch.setattr(hc, 'load_allowlist', lambda root=ROOT: [
        {'file': 'README.md', 'contains': 'text that appears nowhere in the repo',
         'reason': 'stale test fixture'}])
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'stale-allowlist' for f in findings), findings


def test_pinned_historical_claim_requires_its_label(mutate):
    """A historical vintage that loses its snapshot ID must fail — that is the
    relabel half of the handoff, enforced."""
    mutate('docs/OBSERVATORY_ROADMAP.md',
           '*(historical vintage `csl-obs/org@hist-2026-06-17`)* ',
           '')
    findings = hc.check(ROOT)
    assert any(f.claim_id == 'roadmap.repo_health.historical'
               and 'must name its snapshot' in f.message for f in findings), findings


def test_check_cli_exit_codes():
    """--check is exit 0 on the clean tree and 1 on a mutation (the CI contract)."""
    clean = subprocess.run([sys.executable, 'scripts/update_headline_numbers.py', '--check'],
                           cwd=ROOT, capture_output=True, text=True)
    assert clean.returncode == 0, clean.stdout + clean.stderr
    assert 'PASS' in clean.stdout

    victim = ROOT / 'STATUS.md'
    original = victim.read_text(encoding='utf-8')
    try:
        # Anchor on whatever STATUS currently quotes (the refresh rewrites it
        # weekly); perturb to a value no snapshot will ever hold.
        m = re.search(r'\| Issues \+ PRs \(lifetime\) \| (?P<v>[\d,]+) \|', original)
        assert m, 'STATUS row anchor rotted'
        current = m.group('v')
        mutated = original.replace(f'| Issues + PRs (lifetime) | {current} |',
                                   '| Issues + PRs (lifetime) | 7,006 |', 1)
        assert mutated != original
        victim.write_text(mutated, encoding='utf-8')
        red = subprocess.run([sys.executable, 'scripts/update_headline_numbers.py', '--check'],
                             cwd=ROOT, capture_output=True, text=True)
        assert red.returncode == 1, red.stdout + red.stderr
        assert 'FAIL' in red.stdout and 'status.headline.issues_prs' in red.stdout
    finally:
        victim.write_text(original, encoding='utf-8')


def test_registry_is_valid_json_and_claims_are_unique():
    raw = json.loads((ROOT / 'data/headline_claims.json').read_text(encoding='utf-8'))
    ids = [c['id'] for c in raw['claims']]
    assert len(ids) == len(set(ids)), 'duplicate claim ids'
    assert 'claims' in raw and 'allow_uncovered' in raw
