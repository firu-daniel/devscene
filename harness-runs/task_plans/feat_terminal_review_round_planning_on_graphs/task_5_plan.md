### Task 5 — Let the fix plan's writer and gates be handed out and taken back

**Goal:** Give the fix-planning executor and entry what a later process needs: the writer's files are never put back over what it just wrote, a file of the user's is asked about before a restore would discard it, and a saved hand-out goes on with the answers its prompt carried.

**Depends on:** Task 2, which edited `fix_plan_dispatch.py` before this task. `writer_files(graph, repo_root, state_dir, branch, review_round) -> tuple[str, ...]` in that module is the one list of the files a writer's restore puts back, and `restore_writer_files` already takes its paths from it. This task keeps that and computes no second list. The judgement over those files is in `host/fix_plan_files.py`, which imports `fix_plan_dispatch.py`; this task never imports it back, and takes the judgement as the callable `users_files()` below.

**Where this task stops.** It builds the parts. Task 6 composes them into the row.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_entry.py`
- `devscene-flow-host/tests/test_fix_plan_dispatch.py`
- `devscene-flow-host/tests/test_fix_plan_entry.py`

**Work:**

- [ ] `FixPlanExecutor` takes an optional `hand_out: WriterHandOut | None`, a value with two callables: `owed()`, whether the writer's return is there to be taken, and `users_files()`, the user's changes among the files the restore puts back. Without it the executor works as today.
- [ ] With it, a writer dispatch whose return is owed skips the restore: the restore would remove the very files the writer wrote between two calls. The checks after `returned` and the line in the answers record stay the same.
- [ ] With it, a writer dispatch that would go out first asks `users_files()`. With any file named it raises the new `UsersFilesInTheWay`, which carries the paths, and restores nothing. Otherwise it restores and hands out. A retry of the writer takes the same way.
- [ ] `resumed_fix_plan_entry(walker, repo_root, state_dir, branch, *, appended) -> ContinueWalk`, in `fix_plan_entry.py`: the saved `Dispatch` or `DispatchSet` continued with `outcome=None`. When its node is the writer, the pairs are exactly the answered pairs whose number is in `appended`. `decide_fix_plan_entry` cannot be asked here: it would find those pairs unused and start the writer again. A saved step of another kind is a `ValueError`.
- [ ] `FixPlanPromptBuilder` answers `variant` and `pairs_for` for such a dispatch as the call that handed it out did: the first writer dispatch asked about carries the pairs. Update both docstrings.

**Verification:**

- `test_fix_plan_dispatch.py`: a plan, a note and a lesson the writer left are still on disk after its owed return was taken; a return with no index is still the `infra` failure, and the retry restores before it goes out; a user's line in `lessons.md` raises, and the file keeps its bytes; the answers record gets its line once, in the call that takes the return.
- `test_fix_plan_entry.py`: `resumed_fix_plan_entry` for a writer with pairs, a writer without, a revision, a set of gates and one gate; a pair answered after the hand-out is not added.
- The existing cases of both files pass unchanged.
