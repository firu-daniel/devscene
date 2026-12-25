### Task 13 — Document the typed reviews in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how the flow host drives a typed task run up to `C2f`, how it keeps the user's files out of a review, and that both routes take back a tick no commit holds.

**Depends on:** Tasks 2 to 8, which own the behaviour. Each module's docstring owns its rule; the README says how the parts work together.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A task run typed in a terminal.** under `## What it reads, answers and keeps`: the call runs the setup, planning, implementation and four review rows, and hands off at the first open entry after `C2f`. Correct each of its items that says `A` is the end or that the reviews are the session's, **An edited task prompt.** among them.
- [ ] The item on the files of a task covers a review and its findings: the record's flow, what follows before a reviewer goes out, at a review's commit and at a finding's, why the meta-review folder is kept, and what cannot be told apart.
- [ ] The row's state between two calls, with a review's part, and when a reviewer's answered question is archived.
- [ ] The passage on the loop rows' drive start and `clear_stale_review`: a headless drive runs it, a terminal drive runs `prepare_review`. The passage on a taken-over walk: every fresh `task` drive opens again the ticks no commit holds, and `moved_the_walk_last` is gone.
- [ ] `## The layers`' list of public names, **The verbs of a run typed in a terminal** under `## The command line`, and the entry **Two more verbs.** under `## Differences from flow-walker.sh`, where each speaks of what a typed task run covers.

**Verification:**

- `grep -nE "tick of .A.|A. is ticked|reviews first" devscene-flow-host/README.md` finds no sentence that ends a typed run there.
- Every path and symbol the changed text names exists.

**Deviations from plan:**

- Sentences the Work list does not name were falsified by the same change and are corrected too: the introduction under `## What it is`, **`TerminalExecutor`** under `## The executor`, **The drive start.** under `## The planning functions`, and the two passages that had a typed flow's session run `devscene-run-reports`. The last two read as Task 14 words `run-summary.sh`'s header, and hold for the session once Task 16 removes its recording step.
