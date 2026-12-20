### 1. The Done summary's UI-test plan rule stops at a commit a relaunch can make again

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)`, **The D.2 UI-test plan bullet.** — "down to the first `chore: Add flow-progress ledger for <branch>`"
**Class:** Wrong action from operative text
**Failure:** If the fixes fork's session reads `git log` "down to the first `chore: Add flow-progress ledger for <branch>`" after a relaunch committed a leftover ledger edit, then its Done summary says "nothing to add for this round's fixes" although the plan was updated and committed in that round.

The rule takes the newest `chore: Add flow-progress ledger for <branch>` commit as the start of the round. On a round the run driver starts, that commit is not made only once. The setup graph runs `commit_ledger` on every launch, also when `write_ledger` answered `present` (`cli/templates/scripts/flows/user_review_setup.graph.json` → the `write_ledger` node's `present` edge). It commits whatever the ledger holds under the creation subject (`devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → `_commit_ledger`).

A ledger edit can be left uncommitted: a flip is an edit followed by a separate commit call, and that call can be refused or the session can end between the two. The next launch then lands the edit as `chore: Add flow-progress ledger for <branch>`, after the round's `chore: Add UI-test plan for <branch>`. The rule stops there and never sees the plan commit.

Confirmed with a probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/round_ledger_boundary.py`. It drove a round, committed a UI-test plan, left an `RU` tick uncommitted and drove the same round again. `git log --format=%s` then printed, newest first:

```
chore: Add flow-progress ledger for feat_x
chore: Add UI-test plan for feat_x
```

**Fix:** bound the search by the round's own earlier flips. `R1`, `R2` and `R3` are each flipped once per round, always before QA.0, and no resume flips a resolved entry again. In **The D.2 UI-test plan bullet.**, replace

```
Otherwise run `git log --format=%s` and read it newest first, down to the first `chore: Add flow-progress ledger for <branch>`:
```

with

```
Otherwise run `git log --format=%s` and read it newest first, down to the first `chore: Flow progress <entry-id> for <branch>` whose `<entry-id>` is `R1`, `R2` or `R3`:
```

Leave the three arms below it as they are.
