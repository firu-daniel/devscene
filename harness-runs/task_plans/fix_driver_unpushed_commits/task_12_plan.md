### Task 12 — Describe the held push in the flow host's README

**Goal:** `devscene-flow-host/README.md` tells a contributor where a held push stops a drive, what the stop leaves behind and how the run goes on.

**Depends on:** Tasks 5 to 9. The facts to document, to be checked against the code before writing:
- `records/git_tracked.py` → `unpushed_workflow_paths` reads local refs only; `host/held_push.py` → `held_push_paths` confirms a hit with one push call.
- `host/engine_run.py` checks at a drive's start and after each row; `publish_landed` and `report_push` raise `HeldPushError` at a row's start and at a commit that pushes; `commands/run_driver.py` checks before and after the end-of-run step.
- The kill switch, STOP and PAUSE win over the park. The park is raised by `held-push`, and its `held:` line names every answered question the drive did not use.
- In a GitHub job (`HARNESS_JOB_MODE` is `1`) no push is held: it is refused, recorded, and the drive exits `2`.
- The flows' own `push_branch` nodes still park at themselves in a local run.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it reads, answers and keeps`: add one paragraph, **A held push.**, holding the facts above, beside **The graph-change gate.** Say once that the stop is the same as a kill between a commit and its recorded outcome, which is why no work is repeated.
- [ ] **The drive start.** and the `push_branch` row of `## The planning functions`: a held publish raises and parks the run before the walk is entered, and in a job the push is refused. Point to the new paragraph instead of repeating it. `## Where a planning walk enters` step 2: a `held-push` origin (`host/push_points.py` → `HELD_PUSH_RAISER`) joins the origins that are not writer pairs.
- [ ] `## The layers`: add `HeldPushError` (`host/push_points.py`) and `held_push_paths`, `park_held_push` and `answered_held_push` (`host/held_push.py`) to the `host` row and `unpushed_workflow_paths` to the `records` row.
- [ ] `## The command line`, the exit-status table: `stopped: park` can be a held push, before or after the end-of-run checks, and its `held:` line then appears on a docs catalog run too, while the end-of-run step's own park still prints none. In `## What it reads, answers and keeps`, **How the run ends.**: `stopped: park` is also the answer when a push is held before or after the end-of-run step, and the next launch then checks the remote first.

**Deviations from plan:**

- The plan's exit-status bullet can be read as giving every held-push park a `held:` line. `commands/run_driver.py` → `_park_if_push_held` returns none, so the README gives the line only to a park by `run_engine`.
- The plan has the kill switch, STOP and PAUSE win over every held-push park. `host/engine_run.py` → `_stop_at_held_push` reads them only when `HeldPushError` stops the drive; the two checks around the end-of-run step do not, and the README says so by scoping the sentence.
- Two clauses beyond the listed work, so that existing lists stay complete: the held-push check in **The run driver.**'s order of steps, and an answered held-push park in exit `0`'s `consumed:` list.

**Verification:**

- Each statement was read off the module it names, and each name in the new text is found by `git grep -n "<name>" -- devscene-flow-host/src`.
- `git grep -n "holds nothing\|never has a" -- devscene-flow-host/README.md` shows no sentence the new behaviour contradicts.
