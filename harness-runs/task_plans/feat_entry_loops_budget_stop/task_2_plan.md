### Task 2 — State the `deadline` pause in `remote-run.sh` and pin that `continue` chains it under `DEVSCENE_MAX_CHAIN`

**Goal:** Make `remote-run.sh` name the `deadline` pause where it states the pause reasons it carries, and prove with a case that `continue` chains a new job on it. That chain works the way `continue` chains after a hosted self-pause, and it stays bounded by `DEVSCENE_MAX_CHAIN`.

**Depends on:** Task 1. After Task 1, the run watcher in job mode records a driver budget stop as `status: paused`, `pause_reason: deadline`, and writes `decision: continue` to the bundle's `remote_status.json`, which `save` places as the bundle's `status.json`. `verb_continue` already dispatches on `decision` alone (`continue` → `continue_redispatch`), so no dispatch code changes. The case pins that this holds for the new reason.

**Where this layer stops.** `remote-run.sh` derives nothing from `deadline` itself: `sync` and `fetch` copy `pause_reason` verbatim, and `report` sends no event for it, because job mode sends none. The watcher is Task 1's. The developer documents and the self-adopted `scripts/remote-run.sh` copy are Task 17's.

### Targets

- `cli/templates/scripts/remote-run.sh`
- `cli/test/remote-run.test.mjs`

**Work:**

- [ ] `remote-run.sh` header, the `continue` paragraph: where it says a job killed by its step timeout re-dispatches because job mode writes `decision: continue`, add one sentence. A run the driver stopped before a unit that did not fit the job's remaining time (`pause_reason: deadline`) also ends with `decision: continue`, and is chained like the hosted self-pause, under the same `DEVSCENE_MAX_CHAIN` bound.
- [ ] `remote-run.sh` header: the settledness passage's *"(a budget chain's included)"* becomes *"(a `budget` or `deadline` chain's included)"*. Grep the header for every other enumeration of `pause_reason` values (`usage`, `killed`, `expired`, `budget`) and add `deadline` wherever the enumeration lists the reasons a chained job leaves.
- [ ] `cli/test/remote-run.test.mjs` — two `continue` cases in the suite's existing bundle-and-`gh`-stub pattern.
  - A bundle whose `status.json` carries `status: paused`, `pause_reason: deadline`, `decision: continue`, `engine: task` and `chain: 2` dispatches `dispatch <branch> --engine task --resume pause --chain 3`.
  - The same bundle with `DEVSCENE_MAX_CHAIN=2` dispatches nothing and sends one `failed` notification naming *"chain limit reached (3 over DEVSCENE_MAX_CHAIN 2)"*.

**Verification:**

- `remote-run.test.mjs` passes when run alone through `npm test --workspace cli -- test/remote-run.test.mjs`.
- `bash -n cli/templates/scripts/remote-run.sh` exits `0`, and `git diff` of `remote-run.sh` touches comment lines only.
  - **Deviations from plan:** the bare `bash -n cli/templates/scripts/remote-run.sh` call was refused by the tool layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). The parse claim rests instead on the whole-tree `bash scripts/typecheck.sh` run, whose `scripts/check-shell-parse.sh` step parses every git-listed shell script (this tracked file included) and reported `check-shell-parse: 130 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`. The comment-only claim rests on `git diff -U0 cli/templates/scripts/remote-run.sh`, whose every changed line begins with `#`.
