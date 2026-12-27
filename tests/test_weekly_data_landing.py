"""The weekly data must reach main, and it must be loud when it does not."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from conftest import REPO_ROOT

REPO = "o/r"
SHA = "a" * 40
WORKFLOWS = REPO_ROOT / ".github" / "workflows"


@pytest.fixture
def landing():
    import land_refresh_pr
    return land_refresh_pr


def result(stdout="", code=0, stderr=""):
    return SimpleNamespace(returncode=code, stdout=stdout, stderr=stderr)


class FakeGitHub:
    """Answers the calls of land_refresh_pr and records them."""

    def __init__(self, open_prs=(), states=("MERGED",), runs=(), refuse=None):
        self.open_prs, self.states, self.runs = list(open_prs), list(states), list(runs)
        self.refuse = refuse
        self.calls = []

    def __call__(self, *args, **_):
        args = list(args[0]) if isinstance(args[0], list) else list(args)
        self.calls.append(args)
        if self.refuse and self.refuse in args:
            return result(code=1, stderr="refused")
        if args[:2] == ["pr", "list"]:
            return result(json.dumps([{"number": n} for n in self.open_prs]))
        if args[:2] == ["pr", "create"]:
            return result("https://github.com/o/r/pull/7\n")
        if args[:2] == ["pr", "view"]:
            state = self.states.pop(0) if len(self.states) > 1 else self.states[0]
            return result(json.dumps({"state": state, "headRefOid": SHA,
                                      "mergeStateStatus": "BLOCKED"}))
        if args[0] == "api" and "actions/runs" in args[1]:
            return result(json.dumps({"workflow_runs": self.runs}))
        return result()

    def install(self, monkeypatch, module):
        monkeypatch.setattr(module, "gh", self)
        monkeypatch.setattr(module, "gh_cli_retry", self)
        monkeypatch.setattr(module.time, "sleep", lambda _: None)
        return self

    def started(self):
        return [c[2] for c in self.calls if c[:2] == ["workflow", "run"]]


def run_row(name, conclusion, run_id=1, status="completed"):
    return {"id": run_id, "name": name, "status": status, "conclusion": conclusion,
            "html_url": f"https://x/{run_id}"}


def land(module, timeout=0):
    return module.land(REPO, "bot/x", SHA, "title", "body", timeout, 0)


def test_new_pull_request_starts_all_required_checks(landing, monkeypatch):
    fake = FakeGitHub().install(monkeypatch, landing)
    assert land(landing) == 7
    assert fake.started() == list(landing.REQUIRED_WORKFLOWS)
    assert not any("--admin" in call for call in fake.calls)


def test_open_pull_request_is_reused_and_retitled(landing, monkeypatch):
    fake = FakeGitHub(open_prs=[345]).install(monkeypatch, landing)
    assert land(landing) == 345
    assert not any(c[:2] == ["pr", "create"] for c in fake.calls)
    assert any("PATCH" in c and "title=title" in c for c in fake.calls)


def test_waits_until_merged(landing, monkeypatch):
    FakeGitHub(states=["OPEN", "OPEN", "MERGED"]).install(monkeypatch, landing)
    assert land(landing, timeout=60) == 7


@pytest.mark.parametrize("fake, message", [
    (FakeGitHub(states=["OPEN"]), "not merged"),
    (FakeGitHub(states=["CLOSED"]), "closed without merging"),
    (FakeGitHub(states=["OPEN"], runs=[run_row("smoke", "failure")]), "red check"),
    (FakeGitHub(refuse="smoke-tests.yml"), "start smoke-tests.yml"),
    (FakeGitHub(refuse="--auto"), "auto-merge"),
])
def test_every_way_not_to_land_is_an_error(landing, monkeypatch, fake, message):
    fake.install(monkeypatch, landing)
    with pytest.raises(landing.LandingError, match=message):
        land(landing)


def test_main_exits_1_when_not_landed(landing, monkeypatch, capsys):
    FakeGitHub(states=["CLOSED"]).install(monkeypatch, landing)
    code = landing.main(["--repo", REPO, "--branch", "b", "--sha", SHA,
                         "--title", "t", "--body", "b"])
    assert code == 1
    assert "::error::" in capsys.readouterr().out


def test_only_the_newest_run_of_a_check_counts(landing):
    runs = [run_row("smoke", "success", 2), run_row("smoke", "failure", 1),
            run_row("claims", None, 3, status="in_progress")]
    assert landing.failed_checks(runs) == []


def test_required_workflows_can_be_started_by_the_bot(landing):
    for name in landing.REQUIRED_WORKFLOWS:
        assert "\n  workflow_dispatch:" in (WORKFLOWS / name).read_text(encoding="utf-8"), name


@pytest.mark.parametrize("name", ["refresh.yml", "refresh-observatory.yml"])
def test_refresh_workflows_land_through_the_script(name):
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert "scripts/land_refresh_pr.py" in text
    assert "actions: write" in text
    assert "|| true" not in text


NOW = datetime(2026, 12, 27, tzinfo=timezone.utc)


@pytest.mark.parametrize("name, scripts", [
    ("refresh-observatory.yml", ["identity_linkage.py", "data_index.py", "update_headline_numbers.py --check"]),
    ("refresh.yml", ["org_reference_graph.py", "data_index.py", "update_headline_numbers.py --check"]),
])
def test_refresh_rebuilds_what_the_checks_compare_with_the_data(name, scripts):
    """On 27-12-2026 both refreshes were refused over files derived from the data but not rebuilt."""
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    before_commit = text[:text.index("git commit -m")]
    for script in scripts:
        assert f"python scripts/{script}" in before_commit
    for path in ("observatory/site/src/data", "docs/ANTHOLOGY_ALIGNMENT_2026Q4.md"):
        assert path in before_commit[before_commit.index("git add"):]
    assert "refresh left unshipped tracked changes" in before_commit


def test_reference_graph_registers_its_counts(tmp_path, monkeypatch):
    import org_reference_graph as graph
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": {}, "dataset_ids": {
        "org-reference-graph": {"id": "x", "nodes": 1, "edges": 1}}}), encoding="utf-8")
    monkeypatch.setattr(graph, "MANIFEST_JSON", manifest)
    graph._register_counts(7, 5)
    assert json.loads(manifest.read_text(encoding="utf-8"))["dataset_ids"]["org-reference-graph"] == {
        "id": "x", "nodes": 7, "edges": 5}


def write_stamps(root, manifest, summary):
    (root / "data").mkdir()
    (root / "data/manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "data/summary.json").write_text(json.dumps(summary), encoding="utf-8")


@pytest.mark.parametrize("manifest, summary, expected", [
    ({"transformed_at": "2026-12-21T10:00:00.5"}, {"fetched_at": "2026-12-23T00:00:00Z"}, [True, True]),
    ({"transformed_at": "2026-11-16T10:39:19"}, {"fetched_at": "2026-12-23T00:00:00Z"}, [False, True]),
    ({"transformed_at": "2026-12-21T10:00:00"}, {"fetched_at": "2026-11-21T18:52:16Z"}, [True, False]),
    ({}, {"fetched_at": "not a date"}, [False, False]),
])
def test_each_pipeline_is_checked_on_its_own(tmp_path, manifest, summary, expected):
    import data_freshness
    write_stamps(tmp_path, manifest, summary)
    assert [ok for ok, _ in data_freshness.check(tmp_path, 14, NOW)] == expected


def test_missing_files_are_stale(tmp_path):
    import data_freshness
    assert [ok for ok, _ in data_freshness.check(tmp_path, 14, NOW)] == [False, False]
