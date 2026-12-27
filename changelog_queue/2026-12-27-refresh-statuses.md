- **fix(refresh): the results of the refresh's own checks now count**
  GitHub ignores a check started by `workflow_dispatch` when it decides whether a pull request may merge, so the refresh stayed blocked with three green checks. The landing step now reports each finished check as a commit status under the required name: "success" only for a run on that commit that succeeded.
