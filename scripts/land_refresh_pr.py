#!/usr/bin/env python3
"""Land one data-refresh branch on `main`, and fail when it does not land.

The refresh workflows push their commit to a bot branch. GitHub parks every
`pull_request` check of a pull request opened by the built-in token as
`action_required` until a person approves it, so those pull requests waited
for weeks while the refresh runs stayed green (#345, #346).

`workflow_dispatch` is the documented exception: the built-in token may start
it. This script therefore

1. opens the pull request, or updates the title of the one already open;
2. turns on auto-merge, so `main`'s own rules still decide;
3. starts the required checks on the branch by `workflow_dispatch`;
4. waits, and exits 1 unless the pull request is really merged.

It never merges past a rule: no `--admin`, and a red check stops the landing.
Needs `contents`, `pull-requests` and `actions` write permission.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

from _common import force_utf8_stdio, gh, gh_cli_retry

# The workflows behind the three checks that `main` requires.
REQUIRED_WORKFLOWS = ("paper-priv-guard.yml", "headline-claims.yml", "smoke-tests.yml")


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


def failed_checks(runs: list[dict]) -> list[str]:
    """Finished runs that did not pass, looking only at the newest run of each workflow."""
    newest: dict[str, dict] = {}
    for run in runs:
        seen = newest.get(run["name"])
        if seen is None or run["id"] > seen["id"]:
            newest[run["name"]] = run
    return sorted(f"{name}: {run['conclusion']} {run['html_url']}"
                  for name, run in newest.items()
                  if run["status"] == "completed" and run["conclusion"] != "success")


def wait_for_merge(repo: str, number: int, sha: str, timeout: float, poll: float,
                   clock=time.monotonic, sleep=time.sleep) -> None:
    deadline = clock() + timeout
    state: dict = {}
    while True:
        seen = gh_cli_retry(["pr", "view", str(number), "-R", repo,
                             "--json", "state,headRefOid,mergeStateStatus"])
        if seen.returncode == 0:
            state = json.loads(seen.stdout)
            if state["state"] == "MERGED":
                return
            if state["state"] == "CLOSED":
                raise LandingError(f"#{number} was closed without merging")
        runs = gh_cli_retry(["api", f"repos/{repo}/actions/runs?head_sha={sha}"
                                    "&event=workflow_dispatch&per_page=50"])
        if runs.returncode == 0:
            red = failed_checks(json.loads(runs.stdout)["workflow_runs"])
            if red:
                raise LandingError(f"#{number} has a red check: " + "; ".join(red))
        if clock() >= deadline:
            raise LandingError(f"#{number} is not merged after {timeout / 60:.0f} minutes "
                               f"(state: {state.get('mergeStateStatus', 'unknown')})")
        sleep(poll)


def land(repo: str, branch: str, sha: str, title: str, body: str,
         timeout: float, poll: float) -> int:
    number = open_or_update_pr(repo, branch, title, body)
    print(f"pull request #{number} for {branch} at {sha[:10]}", flush=True)
    must(gh("pr", "merge", str(number), "-R", repo, "--squash", "--auto"), "turn on auto-merge")
    for workflow in REQUIRED_WORKFLOWS:
        must(gh("workflow", "run", workflow, "-R", repo, "--ref", branch), f"start {workflow}")
        print(f"started {workflow}", flush=True)
    wait_for_merge(repo, number, sha, timeout, poll)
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
