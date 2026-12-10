### 1. `gate_round.py`'s module docstring still promises the round ends, in its opening line and in the best-effort bullet itself

**File:** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` (module docstring) — "end it on STOP, the kill" and "so the round is ended to free the machine"

The task prompt's first `## Done when` item requires every statement of what ending a Run gates round does — code comments included — to say it is best effort, with none promising that the round's processes end. Task 3 reworded the docstring's `What tries to end the round, case by case:` bullet, but two clauses in the same docstring still state the end as a fact:

1. The opening summary line: `"""Runs one Run gates round as G.1 does: launch it, wait on its lane, end it on STOP, the kill switch or PAUSE.` It is the first thing a reader of the module sees, and it promises an end with no qualifier.
2. Inside the reworded bullet: `Each halts the run until someone resumes it, so the round is ended to free the machine.` That contradicts the bullet's own opening clause ("each try to end the round's process group, best effort") and the sentence after it ("A round not ended, or whose end is not confirmed, is narrated…"). `docs/flow-graph-walker.md` → row G → **What tries to end the round, case by case** words the same reason as "so the machine is freed where the attempt lands", and the docstring should agree with it.

Neither derivation entry in the story plan's scope register reaches either clause: entry A's regex has no `end it` form, entry B runs only over `*.md`, and the register leaves code comments to the tasks. That is how both survived.

This is a docstring, so under `finding_grades.md` → `## Never a Must Fix on its own` it is a Should Fix, not a Must Fix.

**Fix:** edit only the module docstring of `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`. Change no code and no narration literal.

- Replace the opening two lines

  ```
  """Runs one Run gates round as G.1 does: launch it, wait on its lane, end it on STOP, the kill
  switch or PAUSE.
  ```

  with

  ```
  """Runs one Run gates round as G.1 does: launch it, wait on its lane, and try to end it on STOP,
  the kill switch or PAUSE, best effort.
  ```

- In the `What tries to end the round, case by case:` bullet, replace

  ```
  halts the run until someone resumes it, so the round is ended to free the machine. A round not
  ```

  with

  ```
  halts the run until someone resumes it, so the attempt frees the machine where it lands. A round not
  ```

  Re-wrap the rest of the bullet so that no line goes past `ruff`'s `line-length = 100`.

This fix edits no test file, so it runs no test file of its own; the tree guards whose `covers` globs the change matches are the loop's to select and run.
