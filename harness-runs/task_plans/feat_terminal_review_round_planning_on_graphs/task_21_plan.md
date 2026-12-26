### Task 21 — Document the typed round in the flow host's README

**Goal:** The flow host's README describes a user-review round typed in a terminal: what it drives, what it prints, what it keeps between two calls and where it stops.

**Depends on:** Tasks 1 to 10 for the behaviour, and Task 18 for the script header the README cites.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it is` and `## The command line`: `run` and `returned` take `user_review`; the round is driven up to the committed fix plan and handed over at its first open entry; no end-of-run check runs; the verb `observations` with its two lines and exit statuses.
- [ ] The modules: `host/run_files.py` and `host/fix_plan_files.py`, the fix-planning row's state between two calls, and `require_screened_round`.
- [ ] `## What it reads, answers and keeps`: the record `.flow_walker_state/fix_plan_files/<branch>.json`, and the `handed_over` mark of the observations record with what clears it.
- [ ] Where the README says that a user-review round typed in a terminal is its session's, limit that to the part from `R3` on.

**Verification:**

- Every module, function and file the new text names exists.
- `git grep -nE "user-review round (typed|started)" -- devscene-flow-host/README.md` shows no sentence that gives the session a step the flow host now takes.
