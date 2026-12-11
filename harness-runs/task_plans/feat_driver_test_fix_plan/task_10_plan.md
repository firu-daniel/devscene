### Task 10 — Drive G.2 and G.3 end to end with a fake `claude` and launcher

**Goal:** Prove the whole chain on the shipped graph, the real core and the installed package's templates, from the drive's entry to its exit: a failed round's plan written, gated, committed, pushed and handed off at G.4; a `fixable: 0` plan committed, pushed and parked; and that park answered, written in answer mode, committed and followed by the next round's gates on the driver. This is the end-to-end walk for the story's user-facing flow, the index's second and third `Top risks:` entries.

**Depends on:** Tasks 1–8. Each one's contract is used here as stated:
- Task 2's graph: `resolve` → `gates` → `failed` → `write` → `returned` → `arch` → `PASS` → `commit_plan` → `committed` → `plan_push` → `resolve`, and `not_fixable` → `commit_plan` → `unfixable` → `unfixable_push` → `<escalate>` `not_fixable`.
- Task 6's narrations: `ANSWER_LINE`, `FIX_LINE`, `ROUND_CAP_LINE` and `COMMITTED_PLAN_LINE`.
- Task 7's parks, written through `write_park` and raised by `task_run_gates <node> (script-driven planning)`, and its `consumed`.
- Task 8's `held`.

**Where this layer stops.** Test code only. A failure here is fixed in the task that owns the failing piece's file; this file asserts the contract and changes no `src` module.

### Targets

- `devscene-flow-host/tests/test_run_gates_drive.py` — new cases beside its existing drives.
- `devscene-flow-host/tests/fake_claude.py` — only if a scenario needs a writer return shape it cannot yet plant, such as a return document carrying `fixable`.

**Work:**

- [ ] **Fix route.** The fake launcher reports round 1 `fail`. The fake writer writes an index with one `[ ]` entry and returns `returned` with `fixable` 1. The fake gate returns `PASS`. Assert:
  - the narrated heartbeats `[G · test-fix-plan · iter 0] → test-fix-plan-writer` and `[G · test-fix-plan · arch · iter 0] → architecture-reviewer`, byte for byte;
  - the commit wrapper's argv `--unit review_plan_file --plan <state_dir>/test_fix_plans/<branch>_task_round_1.md --extra <state_dir>/test_fix_plan_reviews/<branch>_task_round_1/`;
  - one push;
  - the `FIX_LINE` hand-off, with the row's outcome `handed_off` and `next_entry` `G`.
- [ ] **Gate revision route.** The gate returns `FAIL` with a findings file, then `PASS`. Assert the `revise` prompt names that file and has no `Park answer:` clause, and the second gate dispatch's `iteration:` line reads `1` when `review_0.md` exists.
- [ ] **Not-fixable route.** The writer returns `fixable` 0 on round 1. Assert:
  - the commit, then the push;
  - one question file whose body carries `Origin: Phase G test-fix-plan-writer`, `Test fix plan: <index path>` and the three route lines;
  - the drive is `park`.

  A second drive with the question still unanswered runs nothing and narrates still parked.
- [ ] **Answer route.** Plant the answer to that park.
  - Next drive: narrates `ANSWER_LINE`, and the writer's prompt ends ` Park answer: <question> + <answer>.`. The fake writer writes `Park answer consumed:` and returns `fixable` 0. Assert that the commit lands, `resolve` derives round 2 with arm `run`, and the launcher is asked for label `task_round_2`: G.5's re-run on the driver. The drive's `consumed` holds the answered pair.
  - A variant where that writer returns `questions`: assert the new park's body carries the `Test fix plan:` line, and the pair is in `held` and not in `consumed`. Drive this variant through `host/engine_run.py` → `run_engine`, the layer that reports `held`.
- [ ] **Round-cap seam.** Plant four complete indices; the launcher reports round 5 `fail`. Assert `ROUND_CAP_LINE`, no writer dispatch, and a hand-off at `G`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py` passes, and if `tests/fake_claude.py` was edited it is exercised by these cases.
- Every planted record sits under `tmp_path`, and no case writes inside this checkout (`.claude/context/conventions.md` → `## The testing bar`).
