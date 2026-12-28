### Task 5 — End a typed round from the command

**Goal:** `flow-walker.sh run` and `returned` with `--engine user_review` print the end of the round that ended: its own section's file, also beside a newer review file, and that the newer one waits. What went wrong in the last two steps lands in that round's improvement observations, once.

**Depends on:** Task 4: `run_engine` drives a typed round through `R5` and hands off with `next_entry` `None`. `host/round_at_work.py` holds `round_under_way(repo_root, state_dir, branch)` and `round_is_finishing(repo_root, state_dir, branch, graph, *, push_answered)`, `graph` being that of `REVIEW_COMPLETE_FLOW`.

**What is there.**

- `commands/terminal_run.py` → `_done` prints `summary:` when `HEAD` holds the section of the *active* round, the newest review file's.
- `_observed` reads `open_step_header` before the drive and hands it to `end_call`, which commits what is left of the observations when `R5o` is resolved in `HEAD` and the ledger is the active round's or has the header read before the drive.
- `host/terminal_observations.py` → `open_step_header` gives that header only while `R5o` is open. A call that starts at `R5c` beside a newer review file would therefore keep a failed digest's entry in the record, from which the newer round would take it.
- `end_drive`, the end-of-run checks, runs on `docs` and `task` alone. A typed round still gets none.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_observations.py`
- `devscene-flow-host/tests/test_terminal_observations.py`

**Work:**

- [ ] `open_step_header` gives the header of `HEAD`'s ledger while `R5` is open there, or while `round_is_finishing` holds. The caller passes the completion row's graph and whether an answer to a held push is waiting. Rename it to what it now means. It still raises nothing. `end_call` keeps its rule that `R5o` must be resolved before it commits.
- [ ] `_done` takes the round from the ledger's first line, never from the newest review file.
- [ ] When a round ends with no entry open and a review file of a later round is there, narrate one line, a `Final` in `terminal_run.py`: `the review file {path} waits: type {command} to start its round`, with the path repo-relative.
- [ ] Update the docstrings of the three modules: a round runs to its end, its one hand-over is at `R4`, the last two rows start no agent, `summary:` names the ledger's round, and no end-of-run check follows a round.

**Verification:**

- `test_terminal_observations.py`:
  - a ledger with `R5o` resolved and `R5` open found at the start beside a newer review file: finished;
  - the same with `R5` resolved and a held push answered: finished;
  - an older round's ledger with every entry resolved and nothing outstanding, found at the start: suspended, as before.
- Reading `_done` and the new line's condition: with no later review file the output of a finished round is what it was.
- What the calls print is proved by Task 7, and the newer round's start by Task 10. No case for either goes here.
