### Task 9 — A review row's drive enters at the reviewer, the fix loop or its close

**Goal:** `decide_loop_entry` and `run_entry_loop` learn the generating half. A review row whose generating entry (`*g`) is open starts at the reviewer; once `*g` is resolved the reviewer is never dispatched again — a resume after a clean pass, with no index on disk, goes straight to the `*f` flip; with both entries `[-]` (parity off) the row is done and runs nothing. Parks are read against their own graph.

**Depends on:**
- Task 6: `call_failures.origin_node(graph, raised_by) -> str`.
- Task 7: `entry_loop.GENERATE_NODE`, `LoopRow.generator: ReviewGenerator | None` (fields `agent`, `step`, `label`, `review_entry`, `tokens`), and `entry_loop.open_unit(row, *, repo_root, state_dir, branch) -> ReadinessEntry | None` — `None` for a generator row whose index is absent and whose `review_entry` is resolved; `pick`'s `done` reaches `close`, which ticks the row's `ledger_entry`.
- Task 8: `LoopPromptBuilder(row, *, repo_root, state_dir, branch, findings, notes, graph=None, plugin_dir=None)`, which needs `graph` and `plugin_dir` for a generator row.

**Story-wide constraints this task acts on.** A park is left only by its answer, and both park checks run before any ledger read (`harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as all done"*, *"A park is left only by its answer"*). A gated-off entry is `[-]` from the ledger's seeding and is never flipped.

**Where this task stops.** Writing the qualified park is Task 10's; the rows' values Task 12's; driving both routes through `run_engine` Task 14's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/tests/test_loop_entry.py`
- `devscene-flow-host/tests/test_loop_run.py`
- `devscene-flow-host/tests/fake_claude.py` — only if a scenario cannot already make a fake reviewer write its index and finding file

**Work:**

- [ ] `decide_loop_entry`, in this order: an open question whose `origin_node(walker.graph, question.raised_by)` is a node of the graph → `LoopStillParked`; `answered_park` → `ContinueLoop`; for a generator row, the ledger mark of `generator.review_entry` — `[ ]` or no line → `StartLoop(GENERATE_NODE)`; `[-]` with the row's `ledger_entry` `[-]` → `LoopDone`; `[-]` with the `ledger_entry` anything else → `RecordError` worded `the ledger '<path>' has <review_entry> [-] but <ledger_entry> not` — then, as today, `open_unit(…)` being `None` with the `ledger_entry` resolved → `LoopDone`, else `StartLoop(PICK_NODE)`. Docstring rule restated in its existing style.
- [ ] `run_entry_loop`: `start_run(…, entry=entry.entry)` rather than `PICK_NODE`; the `LoopPromptBuilder` is built with `graph=graph` and `plugin_dir=plugin_dir`. Docstring step 4 names the entry node.
- [ ] `tests/test_loop_entry.py`, with a generator row built in the test (agent `architecture-reviewer`, `review_entry` `A2g`, `ledger_entry` `A2f`) over the shipped `cli/templates/scripts/flows/task_architecture_review.graph.json`: `A2g` `[ ]` → `StartLoop("generate")`; `A2g` `[x]`, no index, `A2f` `[ ]` → `StartLoop("pick")`; both `[x]`, no index → `LoopDone`; both `[-]` → `LoopDone`; `A2g` `[-]`, `A2f` `[ ]` → the exact `RecordError`; an open question raised by `task_architecture_review implement` → `LoopStillParked("implement")`, and the same question tested against `task_implementation.graph.json` with row `A` is no park.
- [ ] `tests/test_loop_run.py`, in the suite's style (its fake `claude`, planted wrapper and ledger): a `PASS` drive — one `architecture-reviewer` session, `A2g` then `A2f` ticked by two `ledger-flip` commits, no index written, outcome `run` ending `End`; a `FAIL` drive — the fake reviewer writes the index with one `### 1.` finding and `finding_1.md`, the index commit carries `A2g`, one `layer-implementer` unit commits `--unit review_item --id 1`, `A2f` ticks; a resumed drive with `A2g` `[x]` and no index runs no session and ticks `A2f`. Extend `fake_claude.py` only if needed, in its own style.
- [ ] Every row-`A` case in both test files passes unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_entry.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes.

**Deviations from plan:**
- The Targets name `tests/fake_claude.py` as the fake to extend, but `tests/test_loop_run.py` drives its sessions through `tests/fake_planning_agent.py`, which had no way to make the reviewer write its index and `finding_1.md`. I extended `fake_planning_agent.py` instead, with a `writes` key on a scripted entry (paths relative to the working directory, written before answering), and left `fake_claude.py` untouched.
- `tests/loop_plants.py` is outside the Targets, and I edited it so the review drive could reuse the suite's wrapper. Its tick script now matches `**<Word> <id>**` for any word, not just `**Task <id>**`, so a `review_item` commit's `plan_flipped:` names `Finding 1`. I also added `plant_review_wrapper(root, ledger)`, which runs that tick for `--unit review_item` and `drive_scripts.return_block` for every other call. Row `A`'s cases pass unchanged.
- Other suites also import the two edited fakes: `test_planning_run.py`, `test_run_driver_control.py`, `test_loop_exits.py`, `test_run_driver_walk.py` and `test_engine_run.py`. They were not run here, because this unit neither created nor edited them. The Run gates phase's `bash scripts/test.sh` runs them.
- The `RecordError` in the `[-]`-but-not-`[-]` case gives the ledger path relative to the repo root (`state/flow_progress/feat_x_progress.md`). The plan does not say which form to use; I followed `commit_points.flip_ledger_entry`'s `the ledger '<rel>'` wording.
  - **Assumption:** the plan's wording leaves the path form open, and the choice is reversible. The test pins the exact string.
