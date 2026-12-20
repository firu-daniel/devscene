### 1. In a GitHub job, an interrupted fix's leftover edits are committed with the fix

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (`_start_fix_items`) — "if rerun_whole or (parked is None and fix_items.unfinished):"; and `cli/templates/scripts/restore-run-copy.sh` — `if [ "$HR_TARGET_KIND" != clone ]; then`
**Class:** Wrong behaviour
**Failure:** If the job's watcher relaunches the run driver after an API overload inside a fix, then the interrupted implementer's half-made source edits land in that fix's commit.

**Problem.** The task prompt's "Done when" covers a round "local or in a GitHub job", and says that an API overload or a lost session "leads to no commit of a half-made one".

The next drive relies on `restore-run-copy.sh` to undo source edits. In a job the run copy is the main checkout, so the script prints `restored: not a run copy` and changes nothing. `unfinished_fix` still answers `True`, so `run_engine` passes `WHOLE_TREE` and `check_tree` no longer parks on those edits. The fix then runs again over them. `ucl_stage_set` (`cli/templates/scripts/lib/unit-commit-lib.sh`) stages every changed path outside the findings folder, so each leftover the second implementer does not touch is committed. `loop_templates/earlier_review.md` also tells the implementer that the layer's edits "have since been undone", which is false there.

**Why it is reachable.** A job does not always get a fresh checkout. `cli/templates/scripts/autonomous-watcher.sh` → `run_job` answers an `overload` pause and a `failed` exit with `job_auto_resume`, which calls `begin_pause_resume` and `spawn_engine` in the same checkout, with no reset. Only the stall watchdog resets the tree (`hr_run_reset_var`).

`devscene-flow-host/README.md` documents the gap ("A checkout that is not a run copy keeps an interrupted fix's source edits"), but the task prompt does not allow it. `harness-runs/lessons.md` says a recovery covers "the local watcher and the remote job alike" and that leaving a mode out is "never a documented residual".

**Proof.** A probe over `tests/fix_item_drive_run.py`, run as `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/probe_skeptic_fixes.py`. Its restore script printed the real script's line, `restored: not a run copy`. The first drive's implementer wrote `half-written` to `src/a.py` and `src/left.py` and was overloaded three times. The second drive's implementer wrote only `src/button.py`.

- First drive: `stopped: undelivered`.
- Second drive: handed off at `RG`, with the fix committed as `('src/a.py', 'src/button.py', 'src/left.py', …/review_0.md, …/feat_x_fix_plan.md)`.
- `HEAD:src/a.py` held `half-written`.

The watcher's relaunch in the same checkout was confirmed by reading `run_job` and `job_auto_resume`, not by running a job.

**What may permit the restore.** The script runs unsandboxed and removes files, and a person's checkout is a main checkout too. `harness-runs/lessons.md` → `## Trust checks` says: "An unsandboxed script takes its mode and the path of every trust input from a record the session cannot write, such as the run registry, and never from the argument's shape or an environment variable." So the permission comes from the main checkout's run registry. `--job` is only the fix row's request, and `HARNESS_JOB_MODE` is never read by the script.

The registry separates the two cases. These facts were confirmed by reading the code, and the fix was not built:

- In a job, `run_job` sets the branch's `worktree` to the main checkout and its `status` to `running` before it launches. `begin_pause_resume` sets `running` again before a relaunch.
- On a person's machine, `spawn_engine` refuses a record whose `copy_kind` is not `clone`, so a local run never has a running record that names the main checkout.
- The unattended profile write-protects the registry (`cli/src/generators/writeProtection.ts` → `runRegistryPath`).

**Fix.** Let the fix row, and only that row, ask the script to restore a job's own checkout. A task run passes nothing new, so it behaves as it does today.

1. `cli/templates/scripts/restore-run-copy.sh`, and its self-adopted copy `scripts/restore-run-copy.sh`, kept byte-identical:
   - Accept an optional first argument: `restore-run-copy.sh [--job] <run-copy-dir>`. Any other argument count or form is a usage refusal.
   - Without `--job`, every target behaves as today. With `--job`, a clone and a linked worktree also behave as today.
   - With `--job` and `HR_TARGET_KIND` `main`, go on only after this check, every refusal going through `refuse` with nothing written:
     1. Read the branch with `hr_wrapper_branch_var "$main" "$HR_TARGET_GITDIR"` into a variable of its own. Refuse a failure and a name starting with `-`.
     2. Take the registry from `hr_state_path "$main" autonomous_logs/registry.json`. Refuse when it cannot be resolved.
     3. Read that branch's `status` and `worktree` with `hr_registry_peek`. Refuse when either read fails, which covers an absent or unreadable registry and an absent record.
     4. Refuse unless `status` is exactly `running`. The watcher writes that before every launch, so a parked, paused or finished record does not permit a restore.
     5. Refuse unless `worktree` is non-empty and `hr_canonical_path_nogit` of it equals `hr_canonical_path_nogit "$main"`. A failed canonical form is a refusal.
   - Do not use `hr_registry_foreign_copy_var` for this check: it answers 0 for an absent registry and for one with no live run, which is a person's idle checkout.
   - After `hr_run_copy_check_var`, require `HR_RUN_COPY_KIND` to equal the kind accepted above and, for `main`, `HR_RUN_COPY_BRANCH` to equal the branch the check read. For `main` that function already sets `HR_RUN_COPY_TIP` to `HEAD`. The rest of the script runs unchanged: the filter refusal, the second comparison, the one-file removals and the `<stateDir>/` exclusion.
   - Update the header:
     - The usage line, and the `restored: not a run copy` outcome, which a main checkout now gets only without `--job`.
     - Exit 1's causes: `--job` on a main checkout with no running registry record naming it.
     - `THE TARGET IS NOT TRUSTED`: the main checkout is accepted only on the registry's record, and neither `--job` nor an environment variable permits it.
     - `WHY NO DENY-LIST ENTRY IS NEEDED`: in a job the session's own checkout is the main one and its record is running, so a session there can restore it with `--job`. That call is not an excluded command, so it stays in the session's sandbox and reaches only the checkout the session already works in. Remove the claim that no session reaches the script.
     - Two REPRO cases for `--job`: one with a running record naming the main checkout, one with no such record.
2. `devscene-flow-host/src/devscene_flow_host/host/drive_start.py`: add a keyword `job_checkout: bool = False` to `restore_run_copy` and `prepare_drive`. When it is true the argument vector is `bash <script> --job <worktree>`. State in the module docstring that it only asks, and that the script decides from the run registry.
3. `host/loop_run.py` → `_start_fix_items`: pass `job_checkout=request.environ.get("HARNESS_JOB_MODE") == "1"` to `prepare_drive`, with the variable's name in a `Final` constant. This only chooses whether to ask. Leave the other `prepare_drive` calls as they are. Add the job case to the module docstring's list of the three starts.
4. Tests:
   - `cli/test/restore-run-copy.test.mjs`, each case on a dirty main checkout whose registry is `devscene/autonomous_logs/registry.json`. A refusal means exit 1, empty stdout, and the working tree and state directory unchanged:
     - `--job` with a `running` record for the checked-out branch whose `worktree` is the main checkout, and `HARNESS_JOB_MODE` unset: the checkout is restored outside the state directory, and the state directory stays byte-identical.
     - `--job` with `HARNESS_JOB_MODE=1` and no record for the branch: refused.
     - `--job` with `HARNESS_JOB_MODE=1` and no registry file: refused, and no registry file is created.
     - `--job` with an unparseable registry: refused.
     - `--job` with a `running` record whose `worktree` is another directory: refused.
     - `--job` with a record naming the main checkout whose `status` is `completed`: refused.
     - The running record naming the main checkout, without `--job`: `restored: not a run copy`, nothing changed.
     - Case (c) keeps passing unchanged. Update the file header's rule.
   - `devscene-flow-host/tests/test_drive_start.py`: the argument vector with and without `job_checkout`.
   - `devscene-flow-host/tests/test_user_review_fixes_interruptions.py`: with `HARNESS_JOB_MODE` set to `1` and a restore script that acts only when given `--job`, an overloaded fix's leftovers reach no commit in the next drive over the same checkout. Let `fix_item_drive_run.py`'s `_RESTORE` take the optional flag.
5. Documentation:
   - `devscene-flow-host/README.md` → **What an interrupted fix left**: replace the bullet "A checkout that is not a run copy keeps an interrupted fix's source edits, …" with one saying that in a GitHub job the fix row passes `--job`, and the script restores the job's own checkout when the run registry records a running run there.
   - `docs/watcher.md`, the `restore-run-copy.sh` row of the shipped-scripts table: it says the script "never acts on the main checkout". Add the exception: with `--job`, it acts on the main checkout when the run registry holds a running record for the checked-out branch that names it, and refuses otherwise. In the same row, "only the main checkout's copy aimed at a run copy acts" needs the same exception.
   - `docs/watcher.md`, the row "restoring the copy to its tip": it says a job's checkout "is not touched". Add the same exception, and name the registry record as what permits it, never the flag or `HARNESS_JOB_MODE`.
   - `docs/watcher.md`, the paragraph **Why only the `yes` rows carry a profile entry, …**: it says the script's "row says why that reaches no run copy". Add that in a job a session can reach its own checkout with `--job`, inside its sandbox.
