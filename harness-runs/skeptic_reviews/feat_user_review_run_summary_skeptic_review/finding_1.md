### 1. A relaunch that commits a leftover ledger edit moves the round's start, so the section drops the round's earlier work

**File:** `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` (`RoundScope._range`) — "start = found.commits[starts[-1]].sha"
**Class:** Wrong behaviour
**Failure:** If the run driver relaunches a round whose ledger holds an uncommitted `R5d` tick, then `write-round` writes a section that says no statistics were written and no dispositioned unit is owed, although the round has both.

**Problem.** `_range` starts the round at the newest commit whose subject is `chore: Add flow-progress ledger for <branch>`, on the assumption that a round has exactly one. It can have two:

- `cli/templates/scripts/flows/user_review_setup.graph.json` routes `write_ledger`'s `present` outcome to `commit_ledger`, so every driver launch runs that commit, mid-round ones included.
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → `_commit_ledger` commits the ledger as it is on disk with `--artifact ledger`, whose subject is that same line (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`).

A second one lands whenever the ledger is modified on disk at a relaunch. A flip-alone entry gets there by design: the engine session edits the ledger, then commits it (`plugin/instructions/autonomous_pause_and_ledger.md` §1.6). A session killed between the two, or a refused commit that parks, leaves the edit. `host/fix_item_entry.py` → `reopen_uncommitted_tick` undoes such a tick only for `R3`, `RU`, `RG` and `R5c`, so an `R5d`, `R5s` or `R5o` tick is committed under the ledger subject.

The second commit's ledger names the same round, so the header check passes and no error appears. Every fact counted from the start commit then loses the round's work before it: UI-test plan, QA rounds, statistics, observations, digest, dispositions, reviewer observations and dispatch additions. The section is never rewritten, so the wrong text stays on the branch and in `/devscene:branch-status`.

**Proof.** A probe ran on the fixture of `devscene-run-report/tests/test_review_round_command.py` (`_planted`), with `bash scripts/python-service.sh --package devscene-run-report probe`. It committed `R5d` as `[ ]`, ticked it on disk only, then ran the launch's own steps (`reopen_uncommitted_tick`, `write_ledger`, `commit_ledger`, `check_tree`) and `write-round`. `reopen_uncommitted_tick` answered `False`, the tip became `chore: Add flow-progress ledger for feat_x`, and the section read:

```
- **Branch statistics:** no branch statistics were written for this round — no artifact records the cause; it is in the run log
- **Improvement observations:** none added in this round — …
- **Clarification digest:** none added in this round — …
**Dispositioned units:**
- none
- **Dispositioned units to settle:** none
```

The correct section for that fixture has the `72.0%` rate, 2 observations, 3 clarifications, and `User review finding 2` and `Test fix 1` to settle.

**Fix.** Start the round at its first ledger write, not its newest.

1. In `RoundScope._range`, replace the code from `start = found.commits[starts[-1]].sha` to the `return` with:

   ```python
   path = ledger_path(self.repo_root, self._state_dir, self.branch)
   rel = path.relative_to(self.repo_root).as_posix()
   first: int | None = None
   for at in reversed(starts):
       sha = found.commits[at].sha
       header = parse_ledger_header(self._text(sha, rel))
       if header is not None and header.round_number == self.number:
           first = at
           continue
       if first is None:
           raise RecordError(
               f"the newest ledger write, {sha}, is not round {self.number}'s: "
               f"{rel} there is {_described(header)}"
           )
       break
   assert first is not None
   return found.commits[first].sha, found.commits[first + 1 :]
   ```

   The error text does not change, so the existing expected messages stay.
2. In the module docstring, replace the rule's first sentence with: a round starts at the first of the newest unbroken run of commits whose subject is exactly `LEDGER_SUBJECT` and whose ledger names that round, and owns every commit after it; a relaunch may commit the round's ledger again under the same subject. Remove the sentence saying Override I's **D.2 Done summary.** counts from the same commit.
3. In `devscene-run-report/tests/test_review_round_scope.py`, change "the newest" in the module docstring's rule to "the round's first", and add a case: a task run, a round 1 with one commit, then round 2's ledger write, a fix commit that also adds an observation heading, a second `_SUBJECT` commit whose ledger is `_ROUND_2` plus one extra line, and a second fix commit. Assert that round 2's `commits` holds the first fix, the second ledger write and the second fix, in that order, and that `added_headings` counts the first fix's heading.
4. In `docs/flow-graph-walker.md` → `### A user-review round's section of the run summary`, bullet **The round's own ledger write is the one boundary for every figure.**, change "the commits after the newest `chore: Add flow-progress ledger for <branch>`" to "the commits after the first `chore: Add flow-progress ledger for <branch>` whose ledger names the round", and replace the **Reason** with: a relaunch can commit the round's ledger again under that subject, and finding numbers and unit labels repeat across rounds and the task run.

Change no plugin file: the fallback arm's own counting rules predate this branch.
