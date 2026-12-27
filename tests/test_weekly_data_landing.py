"""The weekly data must reach main, and it must be loud when it does not."""
from __future__ import annotations

import json
import re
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

    def __init__(self, open_prs=(), states=("MERGED",), runs=(), earlier=(), refuse=None):
        self.open_prs, self.states, self.runs = list(open_prs), list(states), list(runs)
        self.earlier = list(earlier)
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
            return result(json.dumps(
                {"workflow_runs": self.earlier + (self.runs if self.started() else [])}))
        return result()

    def install(self, monkeypatch, module):
        monkeypatch.setattr(module, "gh", self)
        monkeypatch.setattr(module, "gh_cli_retry", self)
        monkeypatch.setattr(module.time, "sleep", lambda _: None)
        return self

    def started(self):
        return [c[2] for c in self.calls if c[:2] == ["workflow", "run"]]

    def statuses(self):
        """What was reported on the commit: {check: state}."""
        posts = [c for c in self.calls if c[:4] == ["api", "-X", "POST", f"repos/{REPO}/statuses/{SHA}"]]
        fields = [dict(v.split("=", 1) for v in c[4:] if v != "-f") for c in posts]
        assert len({f["context"] for f in fields}) == len(fields), "a check was reported twice"
        return {f["context"]: f["state"] for f in fields}


def run_row(workflow, conclusion, run_id=1, status="completed", **other):
    return {"id": run_id, "path": f".github/workflows/{workflow}.yml", "status": status,
            "conclusion": conclusion, "html_url": f"https://x/{run_id}", "head_sha": SHA,
            "head_branch": "bot/x", "event": "workflow_dispatch", **other}


ALL_GREEN = [run_row("paper-priv-guard", "success", 11), run_row("headline-claims", "success", 12),
             run_row("smoke-tests", "success", 13)]


def land(module, timeout=0):
    return module.land(REPO, "bot/x", SHA, "title", "body", timeout, 0)


def test_new_pull_request_starts_all_required_checks(landing, monkeypatch):
    fake = FakeGitHub().install(monkeypatch, landing)
    assert land(landing) == 7
    assert fake.started() == list(landing.REQUIRED_CHECKS)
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
    (FakeGitHub(states=["OPEN"], runs=[run_row("smoke-tests", "failure")]), "red check"),
    (FakeGitHub(refuse="smoke-tests.yml"), "start smoke-tests.yml"),
    (FakeGitHub(refuse="--auto"), "auto-merge"),
    (FakeGitHub(states=["OPEN"], runs=ALL_GREEN, refuse="context=smoke"), "report smoke"),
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


def test_green_checks_are_reported_under_the_required_names(landing, monkeypatch):
    """GitHub does not count a check started by workflow_dispatch; #345 stayed blocked with three green ones."""
    fake = FakeGitHub(states=["OPEN", "OPEN", "MERGED"], runs=ALL_GREEN).install(monkeypatch, landing)
    land(landing, timeout=60)
    assert fake.statuses() == {"paper-priv-guard": "success", "headline-claims": "success",
                               "smoke": "success"}


@pytest.mark.parametrize("conclusion", ["failure", "cancelled", "skipped", "timed_out",
                                        "action_required", "neutral", "stale", None])
def test_only_success_is_reported_as_success(landing, monkeypatch, conclusion):
    fake = FakeGitHub(states=["OPEN"], runs=[*ALL_GREEN[:2], run_row("smoke-tests", conclusion, 13)])
    fake.install(monkeypatch, landing)
    with pytest.raises(landing.LandingError, match="red check"):
        land(landing)
    assert fake.statuses()["smoke"] == "failure"


@pytest.mark.parametrize("other", [
    {"head_sha": "b" * 40}, {"head_branch": "main"}, {"event": "pull_request"},
    {"path": ".github/workflows/other.yml"}, {"status": "in_progress"},
])
def test_a_run_that_is_not_this_check_on_this_commit_is_not_reported(landing, monkeypatch, other):
    fake = FakeGitHub(states=["OPEN"], runs=[{**run_row("smoke-tests", "success", 13), **other}])
    fake.install(monkeypatch, landing)
    with pytest.raises(landing.LandingError, match="not merged"):
        land(landing)
    assert fake.statuses() == {}


@pytest.mark.parametrize("old", ["success", "failure"])
def test_runs_from_before_this_landing_are_ignored(landing, monkeypatch, old):
    fake = FakeGitHub(states=["OPEN"], earlier=[run_row("smoke-tests", old, 5)])
    fake.install(monkeypatch, landing)
    with pytest.raises(landing.LandingError, match="not merged"):
        land(landing)
    assert fake.statuses() == {}


def test_only_the_newest_run_of_a_check_counts(landing):
    runs = [run_row("smoke-tests", "success", 2), run_row("smoke-tests", "failure", 1),
            run_row("headline-claims", "success", 3),
            run_row("headline-claims", None, 4, status="in_progress")]
    finished = landing.finished_checks(runs, "bot/x", SHA, 0)
    assert {check: run["id"] for check, run in finished.items()} == {"smoke": 2}


def test_required_workflows_can_be_started_by_the_bot(landing):
    """One job per workflow, named as the check: then the run's result is the check's result."""
    for name, check in landing.REQUIRED_CHECKS.items():
        text = (WORKFLOWS / name).read_text(encoding="utf-8")
        assert "\n  workflow_dispatch:" in text, name
        jobs = re.findall(r"^  ([\w-]+):$", text[text.index("\njobs:\n"):], re.M)
        assert jobs == [check], name
        assert "continue-on-error" not in text, name


@pytest.mark.parametrize("name", ["refresh.yml", "refresh-observatory.yml"])
def test_refresh_workflows_land_through_the_script(name):
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert "scripts/land_refresh_pr.py" in text
    landing_job = text[text.index("\n  land:\n"):]
    assert "actions: write" in landing_job
    assert text.count("statuses: write") == landing_job.count("statuses: write") == 1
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
