### 3. Move the rule for a waiting review file from `commands` to `host/round_at_work.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` → `_Call._waiting_review` and `_Call._ledgers_round`.

**Grade:** Should Fix. The code sits in the wrong layer, but no wrong result was found.

**Problem.** `_waiting_review` reads the ledger's round and the newest review file's round, compares them (`newest <= ended`), and so decides whether a later round is waiting. That is a harness rule over the harness's records. `.claude/context/devscene-flow-host.md` → `## The internal layers` puts it in `host`: *"answering a GraphScene protocol over it, or a harness rule over it, is `host`; parsing, rendering and exit statuses are `commands`"*.

The branch already created the owner. `devscene-flow-host/src/devscene_flow_host/host/round_at_work.py` tells whether the ledger's round is still at work, *"so that a newer review file waits for it"*. It also has its own private `_ledgers_round`, which `terminal_run.py` repeats. `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"*.

**Fix.**

1. In `host/round_at_work.py`, rename `_ledgers_round` to the public `ledgers_round`, body unchanged: `None` with no ledger on disk and for a ledger whose first line names no round.
2. In the same module, add:

   ```python
   def waiting_round(repo_root: Path, state_dir: str, branch: str) -> int | None:
       ended = ledgers_round(repo_root, state_dir, branch)
       newest = active_review_round(repo_root, state_dir, branch)
       if ended is None or newest is None or newest <= ended:
           return None
       return newest
   ```

   Import `active_review_round` from `devscene_flow_host.records.review_rounds`. Name both functions in the docstring's opening and state them under *"The rule:"*. `waiting_round` is the newest review file's round when it is later than the ledger's, else `None`. It does not ask whether the ledger's round has ended: the caller asks it only then.
3. In `commands/terminal_run.py`, keep only the wording. `_waiting_review` returns `[]` on another engine or when `waiting_round` is `None`, and otherwise the `REVIEW_WAITS` line for that round's path. `_done` takes the heading's number from `ledgers_round`. Remove `_Call._ledgers_round` and the import of `read_ledger_header`. Keep `LedgerHeader`, which `_header_at_work` uses.
4. Add `ledgers_round` and `waiting_round` to the `host/round_at_work.py` entry in the `host` row of `devscene-flow-host/README.md` → `## The layers`.
5. In `devscene-flow-host/tests/test_round_at_work.py`, add cases for `waiting_round` beside round 2's ledger: no review file; the newest of round 2; the newest of round 3, which answers `3`; a task run's ledger; and no ledger. State the rule in the file's docstring.

What the command prints does not change.

**Verification:** the new cases of `tests/test_round_at_work.py` pass, and the type check passes.
