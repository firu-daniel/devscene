### Task 21 — Document the typed round in the flow host's README

**Goal:** The flow host's README describes a user-review round typed in a terminal: what it drives, what it prints, what it keeps between two calls and where it stops.

**Depends on:** Tasks 1 to 10 for the behaviour, Tasks 11 to 15 for the suites named below, and Task 18 for the script header the README cites.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it is` and `## The command line`: `run` and `returned` take `user_review`; the round is driven up to the committed fix plan and handed over at its first open entry; no end-of-run check runs; the verb `observations` with its two lines and exit statuses.
- [ ] The modules: `host/run_files.py` and `host/fix_plan_files.py`, the fix-planning row's state between two calls, and `require_screened_round`.
- [ ] `## What it reads, answers and keeps`: the record `.flow_walker_state/fix_plan_files/<branch>.json`, and the `handed_over` mark of the observations record with what clears it.
- [ ] `## Differences from flow-walker.sh` → **Chosen** → **Two more verbs.** becomes **Three more verbs.**:
  - `run` and `returned` also take `user_review`, which they drive up to the committed fix plan and then hand over, where `docs` and `task` go to their end. `observations` puts what the flow host noticed during such a round's planning into the branch's observations file, and drives nothing.
  - The refusal of a value carrying a `$` holds for all three verbs. The two refusals that list the verbs still keep bash's words and name none of the three.
  - The suites that pin this, each with what it pins: `tests/test_arguments.py` and `tests/test_flow_walker.py` the verb `observations`; `tests/test_terminal_review_round.py` the `user_review` engine's actions; `tests/test_run_files.py` and `tests/test_fix_plan_files.py` which files are the user's; `tests/test_terminal_fix_planning.py` the fix-planning row; `tests/test_terminal_round_agreement.py`, `tests/test_terminal_round_starts.py`, `tests/test_terminal_round_interruptions.py`, `tests/test_terminal_round_users_changes.py` and `tests/test_terminal_round_observations.py` the whole round, `tests/round_planning_run.py` planting the run these five drive.
- [ ] Where the README says that a user-review round typed in a terminal is its session's, limit that to the part from `R3` on.

**Verification:**

- Every module, function, suite and file the new text names exists.
- The **Chosen** entry names the three verbs, the `user_review` engine and every suite listed above, and no sentence of the README still says that only `run` and `returned` refuse a `$`.
- `git grep -nE "user-review round (typed|started)" -- devscene-flow-host/README.md` shows no sentence that gives the session a step the flow host now takes.
