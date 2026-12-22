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

## Disposition

**Cause:** tool-layer guard refused the write to `.claude/context/devscene-flow-host.md`, the edit this finding asks for

- **(a) Attempted:** the `Edit` tool on `.claude/context/devscene-flow-host.md`, once for each of the three replacements under **Fix.**, and the first replacement a second time. No byte of that file changed, and no other target was tried.
- **(b) Refusal, quoted (the same on every attempt):** `Permission to use Edit has been denied because Claude Code is running in don't ask mode.`
- **(c) Why no permission entry lifts it:** the run's rendered profile, `feat_user_review_digest_driver.json` in the machine-local run-profile directory, already carries a `permissions.allow` entry for `Edit` on every file of a `devscene-*` run copy, which covers this path. Its `Edit` deny entries under `.claude/` name only `settings.json`, `settings.local.json`, `settings.autonomous.json` and `settings.autonomous.local.json`, never `.claude/context/`. The write is refused although the profile allows it, so the refusal is the tool layer's guard on `.claude/**` writes, evaluated ahead of the profile.
- **(d) Remedy for an operator:** in a supervised session, from the root of a checkout of this branch, make these three replacements in `.claude/context/devscene-flow-host.md`; each old text occurs once.
  1. In `## Records, and which one is the truth`, replace

     ```
     the user-review round's statistics row and the user-review round's observations row as `worked_in_this_drive`
     ```

     with

     ```
     the user-review round's statistics row, the user-review round's observations row and the user-review round's clarification-digest row as `worked_in_this_drive`
     ```
  2. In the same bullet's citation list, replace

     ```
     `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py` → `run_review_observations_row`;
     ```

     with

     ```
     `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py` → `run_review_observations_row`; `devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py` → `run_review_digest_row`;
     ```
  3. In the document's last line, replace

     ```
     last for the user-review round's observations row's `row_ran` fact
     ```

     with

     ```
     last for the user-review round's clarification-digest row's `row_ran` fact
     ```

  Then run the two commands under **Verification:**.
