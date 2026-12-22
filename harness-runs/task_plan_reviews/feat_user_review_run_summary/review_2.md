# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **The docstring does not name the one case a failed unstage still leaves behind** — `task_9_plan.md`. The new order protects a summary `HEAD` holds. Where `HEAD` does not hold the file and the unstage fails, the file stays staged, and `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` → `modified_tracked_files` counts a staged new file, so the next launch parks on it. `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` states the same limit (*"a new file still staged then stays on disk"*). Add it to what the `put_back.py` docstring leaves out.
2. **The unstage runs with the repository's hooks on** — `task_9_plan.md`. The rewritten bullet still calls `run_git(repo_root, "reset", "-q", "HEAD", "--", <rel>)`. `host/docs_files.py` → `unstage` passes `-c core.hooksPath=/dev/null` for the same reset.
