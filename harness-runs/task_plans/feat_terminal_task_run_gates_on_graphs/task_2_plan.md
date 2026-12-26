### Task 2 — Keep a round's verdict while the user has uncommitted files

**Goal:** In a typed run, a finished gate round is not run again when nothing the gates read has changed since it started, also when the user has uncommitted files.

**Why it is needed.** `run-test-suite.sh` reuses a finished verdict only when `git status` lists nothing outside the state directory (its header, `ONE RUN PER LABEL`). In a headless run the tree is clean, so an answered question goes on from the finished `fail`. In a typed run one uncommitted file of the user's would run the whole suite again after every answer.

**Depends on:** Task 1: `run_gate_round(…, terminal=TerminalRound(…))` is the typed start. A headless call passes `terminal=None` and must not reach this code.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/started_round.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/tests/test_started_round.py` (new)
- `devscene-flow-host/tests/test_gate_round.py`
- `devscene-flow-host/tests/test_git_tracked.py`

**Work:**

- [ ] `git_tracked.py`: `same_content_outside(repo_root, commit, folder) -> bool`, whether `commit` and `HEAD` hold the same files outside the repo-relative `folder`. A commit this checkout does not have is `False`.
- [ ] `started_round.py`: `StartedRoundStore`, one file per branch, `<stateDir>/.flow_walker_state/started_rounds/<percent-encoded branch>.json`, written whole under `RefusalStore`'s lock, never committed; a missing file and one that does not decode are both `None`. It holds the round's label, the `HEAD` commit at the start, and the fingerprints `uncommitted_changes` gives for every path outside the state directory, less those `stored_as_committed` names.
- [ ] `verdict_stands(…)` in the same module is true when the record names this label, the lane holds a `pass` or `fail`, the lane's `<label>.commit` file is there, `same_content_outside` holds for the recorded commit and the state directory, and the fingerprints now equal the recorded ones. The `.commit` file is asked for because the round-cap question tells the user to delete it to get a fresh run.
- [ ] `gate_round.py`: a typed start that is not `resumed` first asks `verdict_stands`. When it holds, the verdict is taken from the lane and no script runs. Otherwise the record is written just before the script starts; a round that is joined writes none. On a clean tree the script's own rule still decides, with the same result.
- [ ] The docstring of `started_round.py` states the rule and what it cannot see: a file changed and changed back while the round ran, and a file git ignores.

**Verification:**

- `test_started_round.py`: the verdict stands with an unchanged uncommitted file, a new file and a deleted one, and after a commit that touches only the state directory. It does not stand once such a file changed, once a commit changed a file outside the state directory, without the `.commit` file, for another label, or with no record or an unreadable one.
- `test_gate_round.py`: a typed start over a standing verdict runs no script; one over a changed file starts the round and writes the record; a headless start writes no file under `started_rounds/`. Its other headless cases do not change.
