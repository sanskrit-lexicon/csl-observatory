#!/usr/bin/env python3
"""Land one data-refresh branch on `main`, and fail when it does not land.

The refresh workflows push their commit to a bot branch. GitHub parks every
`pull_request` check of a pull request opened by the built-in token as
`action_required` until a person approves it, so those pull requests waited
for weeks while the refresh runs stayed green (#345, #346).

The built-in token may start the same checks by `workflow_dispatch`, but GitHub
never counts such a check for a pull request, even when it is green. What does
count is a commit status, and GitHub documents it as the way to report a result
with the built-in token. This script therefore

1. opens the pull request, or updates the title of the one already open;
2. turns on auto-merge, so `main`'s own rules still decide;
3. starts the required checks on the branch by `workflow_dispatch`;
4. reports each result on the commit under the name `main` requires;
5. waits, and exits 1 unless the pull request is really merged.

A status says "success" only when the check it names ran on this very commit,
after this landing began, and succeeded. There is no `--admin`, and a red check
stops the landing. Needs `contents`, `pull-requests`, `actions` and `statuses`
write permission.
https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

from _common import force_utf8_stdio, gh, gh_cli_retry

# The checks that `main` requires, by the workflow that runs each. The name is
# the workflow's only job, so the result of the run is the result of the check.
REQUIRED_CHECKS = {
    "paper-priv-guard.yml": "paper-priv-guard",
    "headline-claims.yml": "headline-claims",
    "smoke-tests.yml": "smoke",
}


class LandingError(RuntimeError):
    """The refresh did not reach `main`."""


def must(result, what: str) -> str:
    if result.returncode != 0:
        raise LandingError(f"{what}: {(result.stderr or '').strip()[:400]}")
    return result.stdout


def open_or_update_pr(repo: str, branch: str, title: str, body: str) -> int:
    listed = must(gh_cli_retry(["pr", "list", "-R", repo, "--head", branch, "--base", "main",
                                "--state", "open", "--json", "number"]), "list pull requests")
    existing = json.loads(listed)
    if existing:
        number = existing[0]["number"]
        # REST, not `gh pr edit`: that one also asks for project access.
        must(gh("api", "-X", "PATCH", f"repos/{repo}/pulls/{number}",
                "-f", f"title={title}", "-f", f"body={body}"), "update pull request")
        return number
    url = must(gh("pr", "create", "-R", repo, "--head", branch, "--base", "main",
                  "--title", title, "--body", body), "open pull request")
    return int(url.strip().rsplit("/", 1)[-1])


def list_runs(repo: str, sha: str):
    return gh_cli_retry(["api", f"repos/{repo}/actions/runs?head_sha={sha}"
                                "&event=workflow_dispatch&per_page=100"])


def finished_checks(runs: list[dict], branch: str, sha: str, after: int) -> dict[str, dict]:
    """The newest run of each required check on this commit, if it has finished.

    Runs up to id `after` existed before this landing and are ignored, so an old
    red run cannot stop a retry and an old green one cannot stand in for a new run.
    """
    newest: dict[str, dict] = {}
    for run in runs:
        check = REQUIRED_CHECKS.get(run["path"].rsplit("/", 1)[-1])
        if (check and run["id"] > after and run["event"] == "workflow_dispatch"
                and run["head_branch"] == branch and run["head_sha"] == sha
                and run["id"] > newest.get(check, {"id": 0})["id"]):
            newest[check] = run
    return {check: run for check, run in newest.items() if run["status"] == "completed"}


def report_status(repo: str, sha: str, check: str, run: dict) -> None:
    """Put the result of one finished run on the commit, where `main`'s rules read it."""
    state = "success" if run["conclusion"] == "success" else "failure"
    must(gh("api", "-X", "POST", f"repos/{repo}/statuses/{sha}",
            "-f", f"state={state}", "-f", f"context={check}",
            "-f", f"target_url={run['html_url']}",
            "-f", f"description=Started by the data refresh: {run['conclusion']}"),
         f"report {check}")
    print(f"{check}: {run['conclusion']} {run['html_url']}", flush=True)


def wait_for_merge(repo: str, number: int, branch: str, sha: str, after: int,
                   timeout: float, poll: float) -> None:
    deadline = time.monotonic() + timeout
    state: dict = {}
    reported: set[str] = set()
    while True:
        seen = gh_cli_retry(["pr", "view", str(number), "-R", repo,
                             "--json", "state,headRefOid,mergeStateStatus"])
        if seen.returncode == 0:
            state = json.loads(seen.stdout)
            if state["state"] == "MERGED":
                return
            if state["state"] == "CLOSED":
                raise LandingError(f"#{number} was closed without merging")
        listed = list_runs(repo, sha)
        if listed.returncode == 0:
            finished = finished_checks(json.loads(listed.stdout)["workflow_runs"],
                                       branch, sha, after)
            for check in sorted(finished.keys() - reported):
                report_status(repo, sha, check, finished[check])
                reported.add(check)
            red = [f"{check}: {run['conclusion']} {run['html_url']}"
                   for check, run in sorted(finished.items()) if run["conclusion"] != "success"]
            if red:
                raise LandingError(f"#{number} has a red check: " + "; ".join(red))
        if time.monotonic() >= deadline:
            raise LandingError(f"#{number} is not merged after {timeout / 60:.0f} minutes "
                               f"(state: {state.get('mergeStateStatus', 'unknown')})")
        time.sleep(poll)


def land(repo: str, branch: str, sha: str, title: str, body: str,
         timeout: float, poll: float) -> int:
    number = open_or_update_pr(repo, branch, title, body)
    print(f"pull request #{number} for {branch} at {sha[:10]}", flush=True)
    earlier = json.loads(must(list_runs(repo, sha), "list earlier runs"))["workflow_runs"]
    after = max((run["id"] for run in earlier), default=0)
    must(gh("pr", "merge", str(number), "-R", repo, "--squash", "--auto"), "turn on auto-merge")
    for workflow in REQUIRED_CHECKS:
        must(gh("workflow", "run", workflow, "-R", repo, "--ref", branch), f"start {workflow}")
        print(f"started {workflow}", flush=True)
    wait_for_merge(repo, number, branch, sha, after, timeout, poll)
    print(f"#{number} is merged")
    return number


def main(argv: list[str] | None = None) -> int:
    force_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--branch", required=True)
    parser.add_argument("--sha", required=True, help="the commit pushed to the branch")
    parser.add_argument("--title", required=True)
    parser.add_argument("--body", required=True)
    parser.add_argument("--timeout-minutes", type=float, default=25)
    parser.add_argument("--poll-seconds", type=float, default=20)
    args = parser.parse_args(argv)
    if not args.repo:
        parser.error("--repo or GITHUB_REPOSITORY is required")
    try:
        land(args.repo, args.branch, args.sha, args.title, args.body,
             args.timeout_minutes * 60, args.poll_seconds)
    except LandingError as error:
        print(f"::error::The refresh did not reach main. {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
