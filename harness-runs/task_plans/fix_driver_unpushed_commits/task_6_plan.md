### Task 6 — Add the held-push check, its error and its park

**Goal:** `host/held_push.py` answers whether the run's push is held and writes the one question that asks for a hand push, and `host/push_points.py` gains the error that carries a held push out of a row.

**Depends on:** Task 5, which provides `unpushed_workflow_paths(repo_root: Path) -> tuple[str, ...]` in `records/git_tracked.py`: the workflow files changed by commits the remote is not known to hold, read from local refs, `()` when there are none. It also makes `push_branch(script, worktree) -> PushResult` hold in a local run (`kind == "held"`, `held_paths`) and be refused in a GitHub job (`kind == "refused"`).

**Where the error lives, and why.** `host/run_exits.py` imports `host/planning_run.py`, which imports `host/drive_start.py`. The new module needs the first and Task 8 raises the error from the last, so the error goes in `host/push_points.py`, which imports none of them. The raiser's name goes there too: `host/planning_entry.py` reads it, and `host/run_exits.py` imports that module, so a constant in `host/held_push.py` would be an import cycle.

**Why the planning entry changes.** `_writer_pairs` keeps every answered pair it does not name, and a pair it keeps starts planning again at a writer. An answered held push is no answer to a writer. Without the skip, a run held with planning unfinished would write a finished task plan again.

**Where this task stops.** Nothing calls the module yet. Task 7 catches the error and parks in the engine, Task 8 raises it in the rows, and Task 9 runs the check around the end-of-run step.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/held_push.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/held_push_templates/held_push.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/push_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_start.py` — the import of the two moved texts only
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`
- `devscene-flow-host/tests/test_held_push.py` (new)
- `devscene-flow-host/tests/test_planning_entry.py`

**Work:**

- [ ] `host/push_points.py`: `HeldPushError(Exception)`, built as `HeldPushError(paths: tuple[str, ...] = ())` and keeping `paths`. It is **not** a `CommitPointError`: the steps catch that type and turn it into a failed call, and this error must pass through them. Beside it, `HELD_PUSH_RAISER: Final = "held-push"`. `host/planning_entry.py` → `_writer_pairs` skips a pair whose origin's first word is `HELD_PUSH_RAISER`, as it skips `GRAPH_CHANGE_RAISER`, so the pair changes neither where planning enters nor what a writer's prompt carries; name it in the module docstring's list of origins that are not writer pairs.
- [ ] `host/held_push.py`: `async def held_push_paths(main_repo: Path, worktree: Path, narrate: Callable[[str], None]) -> tuple[str, ...]`. First `unpushed_workflow_paths(worktree)` off the event loop; `()` there returns `()` with no push call and no log line. Otherwise run `push_branch(push_script_path(main_repo), worktree)`, whose script refreshes a stale remote ref. `held` returns its `held_paths`, or the local paths when it lists none. `pushed` narrates `publish: pushed` and returns `()`. `failed` narrates `publish: <line>` and returns `()`, since a push that fails for another reason stays non-fatal. `gone` and `refused` raise `PushPointError` with the texts `publish_landed` uses. Move those two texts to `host/push_points.py` as `Final`s that both modules import, rather than copying them.
- [ ] The park, in `host/held_push.py`. `park_held_push(*, repo_root, state_dir, branch, paths, narrate)`: while any question of the branch is open (`read_open_questions`), narrate `run_exits.STILL_PARKED_LINE` with the open questions' origins and write nothing, since a park is left only by its answer. Otherwise write one through `run_records.write_park`, raised by `HELD_PUSH_RAISER`, titled `Commits that change a workflow file need a push by hand`, and narrate `run_exits.PARKED_LINE`. `answered_held_push(repo_root, state_dir, branch) -> tuple[int, ...]` is the indices of the answered pairs whose `raised_by` is exactly `HELD_PUSH_RAISER + RAISED_BY_SUFFIX`.
- [ ] `held_push_templates/held_push.md`, read through `importlib.resources` less its one trailing newline, its tokens replaced in one pass (`host/end_of_run_parks.py` shows the shape). It says, in this order: the run's commits change these workflow files; the files, one per line in a fenced block, each through `encodable_line`; no unattended run may push such a change, and nothing was pushed; push the branch by hand from the run's working copy or the main checkout, `git push origin <branch>` in its own fenced block, then answer; the run checks the remote, continues where it stopped, and asks again if the commits are still not there. It ends with the section `## Q1 — Have these commits been pushed by hand?`. It names no absolute path.
- [ ] `tests/test_held_push.py`: every result kind of `held_push_paths`, with the push script a planted fake recording its calls; no call at all when the local read is empty; the exact question text for two files; a path holding a newline stays on one line; no second question while any question is open; `answered_held_push` ignores an open question and another raiser's pair; and `HeldPushError` is not a `CommitPointError`. `tests/test_planning_entry.py`, each with an answered pair raised by `held-push (script-driven planning)`: with no saved walk, `P1` and `P2` resolved and `P3` open enters `commit_task_plan`, and `P1` open with the story index on disk enters `plan_round`, both with no pairs; a usable saved `plan_writer` dispatch is continued with no pairs; and beside an answered `plan-writer` question, only that question's pair is kept.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_held_push.py`, and the same for `tests/test_planning_entry.py`, pass.
- `bash scripts/python-service.sh --package devscene-flow-host typecheck` reports nothing in the files this task touches.
- The module's docstring states its rule and what it leaves out: which stop a held push becomes, and archiving the answer.

**Deviations from plan:**

- **Assumption:** the still-parked line gives each open question's origin without the ` (script-driven planning)` suffix, as the other rows' lines name bare nodes, and the question's path where it has no `Raised by:` line; only a narrated line depends on it, so it is reversible.
