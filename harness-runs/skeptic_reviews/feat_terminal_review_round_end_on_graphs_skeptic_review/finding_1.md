### 1. An answered held push at the start of a new round sends the run back to the round that already ended

**File:** `devscene-flow-host/src/devscene_flow_host/host/round_at_work.py` (`round_is_finishing`) — "return push_answered or _saved_at_a_function_node(repo_root, branch, graph)"; its callers `host/engine_run.py` (`_run_start`) and `host/terminal_observations.py` (`header_at_work`)
**Class:** Wrong behaviour
**Failure:** If a user drops round 2's review file after round 1 has ended, types the command, and answers the held-push question that start asks, then the call goes on with finished round 1 and ends at `action: done`, and round 2 does not start.

**Problem.** `round_is_finishing` takes any used answer to a held push as proof that the push of the round's last commit was outstanding. A held push is also asked about by the check at the very start of a drive (`engine_run.py` → `_drive`, "await _raise_on_held_push(request, confirm=push_answered)"), before any row runs. That question has the same origin, `held-push`, and nothing tells the two apart.

**How it is reached.** Round 1 ended and the user saw its end. The user then commits a change under `.github/workflows/` by hand, adds `<branch>_review_2.md` and types the command. The start finds the unpushed workflow commit and asks. The user pushes and answers. `HEAD`'s ledger is still round 1's with `R5` resolved, and `push_answered` is true, so `_run_start` sets `fixing` and hands the setup row round 1 as `fixing_round`.

**What the user sees.** Every row prints `resolved`, the session shows round 1's section a second time as if it had just finished it, and says that the review file waits. The command has to be typed once more. Where the graphs changed since round 1, for example after `init --upgrade`, the call also asks a graph-change question about the finished round.

**Why it is wrong.** The task prompt says *"The user's answer continues the round in the same session"* and, of a newer review file, *"typing the command after that starts the newer round"*. `docs/cli.md` → **A newer review file.** says *"The command you type after that starts the newer round."* Before this branch, `_round_under_way` was false with `R5` resolved, so the answer started round 2.

**Proof.** A probe over `tests/test_terminal_round_starts.py`'s planted runs, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py`. Round 1 was driven to its end by a typed run, then round 2's file was dropped:

- control, no held push: `dispatch`, and the ledger's first line names round 2;
- held push asked, pushed and answered: `done`, every phase `resolved`, the note `the review file state/user_reviews/feat_x_review_2.md waits: …`, and the ledger's first line still names round 1. Only the next typed command dispatched `fix_plan_writer`;
- the same over `plant_finished_round`, whose ledger holds an older graph digest, `typed` true and false: the answer led to a second question, about the changed graphs, on round 1.

That the old code started round 2 was read from `_round_under_way` at `origin/dev`, not run.

**Fix.** Record that a round's end was reached, and let an answered push count only while that is not recorded.

1. In `host/round_at_work.py` add:

   ```python
   ENDED_ROUNDS_DIRECTORY: Final = "ended_rounds"


   def ended_round_path(repo_root: Path, state_dir: str, branch: str) -> Path:
       if not branch:
           raise ValueError("a walk's branch is empty")
       name = quote(branch, safe="") + ".json"
       return repo_root / state_dir / STATE_DIRECTORY / ENDED_ROUNDS_DIRECTORY / name


   def note_round_ended(repo_root: Path, state_dir: str, branch: str) -> None:
       document = json.dumps({"ledger": _ledger_digest(repo_root, state_dir, branch)})
       with RefusalStore(repo_root, state_dir, branch).lock():
           replace_file(
               ended_round_path(repo_root, state_dir, branch), document.encode("utf-8")
           )
   ```

   `_ledger_digest` is the SHA-256 hex digest of `committed_bytes` of the ledger's repo-relative path, or `None` when `HEAD` holds none. Add `_end_was_reached`, which is true when the record decodes to an object whose `ledger` is a string equal to `_ledger_digest`, and false for a missing or undecodable record. The digest, and not the round's number, is stored so that a branch created again under the same name is not taken for the old one. Import `STATE_DIRECTORY` from `host/store.py`, `RefusalStore` from `host/refusals.py`, `replace_file` from `records/atomic_file.py` and `committed_bytes` from `records/git_tracked.py`.

2. End `round_is_finishing` with:

   ```python
       if _saved_at_a_function_node(repo_root, branch, graph):
           return True
       return push_answered and not _end_was_reached(repo_root, state_dir, branch)
   ```

3. In `host/engine_run.py`, call `note_round_ended` on the `user_review` engine whenever a drive hands off with no entry open: in `_hand_to_the_session` after its screening checks and before `_hand_off`, when `entry is None`; and in `_run_table` before its last line, `return _hand_off(drive, consumed)`, for a headless round. Run it through `asyncio.to_thread` and suppress `OSError` and `RecordError` at both places: a failed git call in `committed_bytes` raises `RecordError` (`records/git_tracked.py` → `_git`), which is not an `OSError`. Without the record the start behaves as it does now, and no run may fail over it. A headless run changes in nothing else.

   A round whose last commit's push is held stops before either place, since `_run_table` raises `HeldPushError` after the row, so its answer still shows that round's end first.

4. State the rule in the docstrings of `round_at_work.py` (its `round_is_finishing` bullet) and `engine_run.py` (the paragraph that opens "After a `PromptEdited`"). In `devscene-flow-host/README.md`, add the new names to the `host/round_at_work.py` entry of `## The layers`, correct **Until when.**, and add the record to the list under "Besides the walk, the driver writes:", as written under `RefusalStore`'s lock and never committed.

5. Tests:
   - `tests/test_round_at_work.py`: with every entry resolved and `push_answered` true, `round_is_finishing` is false after `note_round_ended`, true again once another ledger text is committed, and true with an undecodable record. With the walk saved at a call it stays true after `note_round_ended`. State the rule in the file's docstring.
   - `tests/test_terminal_round_starts.py`: one case, parametrized by whether round 1 was ended by a typed or by a headless run. End round 1 from `_observed_round`, drop round 2's file, commit a workflow change with `await_push_of_a_workflow`, hold the push, type the command, take the pushes and answer. The same session then hands out `fix_plan_writer`, and the ledger's first line names round 2. State it in the file's docstring. The existing case `test_a_round_whose_last_commit_landed_is_shown_at_its_end_before_the_newer_one_starts` stays as it is.

**Verification:** `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_round_at_work.py tests/test_terminal_round_starts.py`, then that package's `lint` and `typecheck`.

**Deviations from plan:**

- `tests/round_planning_run.py` gains `RoundPlanningRun.hold_pushes`, which the plan did not name: its `hold_push_after` holds only from a named commit on, and the new case needs the push held before the start.
