### 3. The flow host's in-memory-facts rule does not list the round digest row as a `row_ran` recipient

**Site:** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, the bullet opening **"The records are the source of truth, re-read on every arrival, and nothing passes between phases in memory, except the facts `run_engine` alone sets on `EngineRequest`"**, at *"the user-review round's statistics row and the user-review round's observations row as `worked_in_this_drive`"*.

**Problem.** That bullet is a closed list of the facts that may pass between phases in memory, and of the rows that receive each one. This branch hands `row_ran` to one more row: `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_run_review_digest_row` passes `worked_in_this_drive=request.row_ran` to `host/review_digest_run.py` → `run_review_digest_row`.

The code is right. It follows the statistics and observations rows, and the `EngineRequest` docstring already names the new row. Only the rule's list is out of date, so the new row reads as an exception the rule does not allow.

This is a Should Fix: the list is a description that became incomplete, and no step fails because of it.

**Fix.** Edit that one bullet in `.claude/context/devscene-flow-host.md`:

1. Replace *"the user-review round's statistics row and the user-review round's observations row as `worked_in_this_drive`"* with *"the user-review round's statistics row, the user-review round's observations row and the user-review round's clarification-digest row as `worked_in_this_drive`"*.
2. In the bullet's closing citation list, directly after `` `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py` → `run_review_observations_row`; ``, add `` `devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py` → `run_review_digest_row`; ``.

Then, in the document's last line, replace *"last for the user-review round's observations row's `row_ran` fact"* with *"last for the user-review round's clarification-digest row's `row_ran` fact"*.

Add no other sentence: the document's first rule allows only lines that carry a rule.

**Verification:**

- `git grep -n "run_review_digest_row" -- .claude/context/devscene-flow-host.md` prints the bullet.
- `git grep -n "last for the user-review round's observations row" -- .claude/context/devscene-flow-host.md` prints nothing.
