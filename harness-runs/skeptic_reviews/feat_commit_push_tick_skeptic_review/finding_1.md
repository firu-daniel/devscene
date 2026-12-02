### 1. A push that succeeds on a retry is classified `failed`, so a published commit is recorded as a silent failure

**File:** `devscene-flow-host/src/devscene_flow_host/host/push_points.py` (`_classify`) — "or body(line).startswith(_PUSH_FAILED)"
**Class:** Wrong behaviour
**Failure:** If the planning driver's push node (`push_round_pass`, `push_round_fail`, `push_ui_test_plan`, `push_p2_no_ui` or `push_task_plan`), or the drive start's publish, runs `push-branch.sh` and the first `git push` attempt fails transiently but a retry succeeds, then `push_branch` returns `PushResult("failed", …)`, and the run records a `silent-failure` observation saying the landed commit could not be published, although the remote now has it.

`push-branch.sh` retries a failed push. After every failed attempt except the last, it prints a retry line on stdout. If a later attempt succeeds, it then prints the success line (`cli/templates/scripts/push-branch.sh`, the retry loop):

```bash
  echo "push-branch.sh: push failed for $branch (attempt $attempt of $PUSH_ATTEMPTS); retrying in ${delay}s"
  ...
    echo "push-branch.sh: pushed $branch to $remote"
```

So a push that recovers prints both lines:

```text
push-branch.sh: push failed for feat_x (attempt 1 of 3); retrying in 2s
push-branch.sh: pushed feat_x to origin
```

`_classify` reads every line and lets the first matching rule decide. Its `failed` rule accepts any line whose body starts with `push failed for `, so the retry line matches. That rule runs before the `pushed` fall-through, so the push is graded `failed` and the deciding `line` is the retry line.

The module claims to mirror `commit-on-branch.sh` → `fe_push` (its docstring: "It mirrors `commit-on-branch.sh` → `fe_push`"), and `push-branch.sh`'s header → **CALLERS THAT CLASSIFY ITS LINES** names both callers as matching its line shapes. `fe_push` deliberately excludes the retry line. It treats only the two terminal failure shapes as failed:

```bash
        | 'push-branch.sh: push failed for '*': '* | 'push-branch.sh: push failed for '*' attempts (see output above)')
```

The retry line contains no `: ` (a branch name cannot contain `:`), and it does not end in ` attempts (see output above)`. So the wrapper's `pushed:` reads `yes` for the same output where the push node reads `failed`.

**Why it is reachable.** Every push node calls `push_points.push_branch` with no other filter, and so does the drive start's publish:

- `PlanningFunctions._push_branch` (`host/planning_functions.py`) maps `failed` to `Completed(PUSHED_OUTCOME)`. It also calls `self._observations.add("silent-failure", "A push node could not publish a landed commit", pushed.line, "the landed commit stays unpushed until the next push")`.
- `prepare_drive` (`host/drive_start.py`) narrates `publish: <retry line>` and adds `"The drive start could not publish a landed commit"`.

Each of those observations is false. The intake that `improvement_observations_instructions.md` describes then counts a successful push as a publishing failure. The routing does not change, because `failed` and `pushed` both continue the walk. What is wrong is the recorded output.

**Proof.** `grep -n 'attempt\|retrying'` over `devscene-flow-host/tests/test_push_points.py`, `tests/drive_scripts.py` and `tests/test_drive_start.py` finds nothing, so no case plants the retry line. The suite's only `failed` fixture is the terminal `push failed for feat_x: origin has commits…` line.

_Confirmed by reading `push_points.py` → `_classify`, `push-branch.sh`'s retry loop and `commit-on-branch.sh` → `fe_push`. No probe was run._

**Fix:** in `devscene-flow-host/src/devscene_flow_host/host/push_points.py`, make the `failed` rule accept only the two terminal `push failed for` shapes that `fe_push` accepts.

1. Beside `_PUSH_FAILED`, add:

   ```python
   _PUSH_FAILED_CAUSE: Final = ": "
   _ATTEMPTS_EXHAUSTED: Final = " attempts (see output above)"
   ```

2. In `_classify`, replace the condition `or body(line).startswith(_PUSH_FAILED)` in the `failed` generator with:

   ```python
               or (
                   body(line).startswith(_PUSH_FAILED)
                   and (_PUSH_FAILED_CAUSE in body(line) or line.endswith(_ATTEMPTS_EXHAUSTED))
               )
   ```

   The retry line `push failed for <branch> (attempt <k> of <n>); retrying in <d>s` then matches no rule, and the output falls through to `pushed`.

3. In the module docstring's rule bullet, replace "`push failed for `" in the `failed` list with "`push failed for <branch>: …` or `push failed for <branch> after <n> attempts (see output above)` — never the `(attempt <k> of <n>); retrying` line, which a later `pushed` line may follow".

Then add a case to `devscene-flow-host/tests/test_push_points.py`. Plant the script with `_plant_script(tmp_path, stdout=…)`, its stdout these two lines followed by a newline, and status 0:

```text
push-branch.sh: push failed for feat_x (attempt 1 of 3); retrying in 2s
push-branch.sh: pushed feat_x to origin
```

Assert that `_push(script, _worktree(tmp_path))` equals `PushResult("pushed", (), "push-branch.sh: pushed feat_x to origin")`. Add a second case with stdout `push-branch.sh: push failed for feat_x after 3 attempts (see output above)` and status 0, and assert `PushResult("failed", (), "push-branch.sh: push failed for feat_x after 3 attempts (see output above)")`. Both expected values are literals. Run that file on its own: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_push_points.py`.
