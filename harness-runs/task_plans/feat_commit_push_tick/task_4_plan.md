### Task 4 — Reshape the planning graph: flips ride their commits, a push node follows each commit

**Goal:** Change the shipped planning graph so `P1`, `P2` and `P3` land in the commits that make their phase's last artifact durable, and so every commit node is followed by its own `push_branch` function node. Convergence goes from up to four commits to two, and no flagged node has a flagged predecessor.

**Depends on:** Task 1. The graph's `args` name the wrapper's new `--flip`, which Task 1 adds. The functions these nodes name are bound by **Task 11** (`host/planning_functions.py` → `FUNCTIONS`). Until then the flow-host suites that load this graph fail check 11 `function-bound`, as the story index's **Mid-branch state.** paragraph records. This task edits the template only, and `scripts/flows/task_plan_writing.graph.json` is **Task 14's** copy.

### Targets

- `cli/templates/scripts/flows/task_plan_writing.graph.json`

**Work:**

- [ ] Vocabulary, keeping `formatVersion` 6 (no key is added):
  - `outcomes` gains `committed`, `landed_wrong`, `pushed`, `push_held` and `branch_gone`. `done` is removed once no node uses it.
  - `<escalate>`'s `reasons` gains `branch_gone`.
  - `functions` gains `push_branch`.
  - `entries` replaces `commit_ui_test_plan` with `commit_task_plan`.
  - `description` names the function nodes as "the host's commit, ledger and push points".
- [ ] The task-plan loop:
  - `plan_round`'s `PASS` still routes to `commit_round_pass` with `"ledger": "P1"`.
  - `commit_round_pass` (`commit_plan_round`, `"args": {"flip": "P1"}`, flagged) routes `committed` → `push_round_pass`.
  - `commit_round_fail` (`commit_plan_round`, no args, flagged) routes `committed` → `push_round_fail`.
  - `push_round_pass` routes `pushed` → `ui_writer`, and `push_round_fail` routes `pushed` → `plan_writer` with `"prompt": "revision"`, moved here from the old `done` edge.
  - `flip_p1` is removed.
- [ ] The UI-test loop and convergence:
  - `ui_review`'s `PASS` routes to `commit_ui_test_plan` with `"ledger": "P2"` and its `ui_test` report. That node is `"args": {"flip": "P2"}`, flagged, and routes `committed` → `push_ui_test_plan` → `pushed` → `commit_task_plan`.
  - `ui_writer`'s `no_ui` keeps routing to `flip_p2_no_ui` (`flip_ledger`, `"args": {"entry": "P2"}`, flagged), which routes `committed` → `push_p2_no_ui` → `pushed` → `commit_task_plan`.
  - Both `ui_writer` skips keep `commit_task_plan`.
  - `commit_task_plan` is `"args": {"flip": "P3"}` and **not** flagged, because three edges reach it. It routes `committed` → `push_task_plan` → `pushed` → `convergence`.
  - `flip_p2` and `flip_p3` are removed.
- [ ] Every function node's outcomes:
  - A commit node (`commit_round_pass`, `commit_round_fail`, `flip_p2_no_ui`, `commit_ui_test_plan`, `commit_task_plan`) routes `landed_wrong` and `error` each to `<ask>` resuming at the node itself.
  - A push node (`push_round_pass`, `push_round_fail`, `push_ui_test_plan`, `push_p2_no_ui`, `push_task_plan`, each `"function": "push_branch"`, unflagged) routes `push_held` and `error` each to `<ask>` resuming at itself, and `branch_gone` to `<escalate>` with `"reason": "branch_gone"`.
  - Each flagged node (`commit_round_pass`, `commit_round_fail`, `flip_p2_no_ui`, `commit_ui_test_plan`) has exactly one predecessor other than itself, and that predecessor is unflagged: `plan_round`, `plan_round`, `ui_writer` and `ui_review` respectively. This is the shape Task 8's check 13 enforces.

**Verification:**

- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json` prints `{"stage": null, "violations": []}` (run after `bash scripts/python-service.sh provision`, per `.claude/context/graphscene.md` → `## The stack, in the words the rules below use`).
- `grep -nE '"(flip_p1|flip_p2|flip_p3|done)"' cli/templates/scripts/flows/task_plan_writing.graph.json` finds nothing.
- Walk each flagged node's incoming edges by reading the file. Each has one source other than itself, and that source carries no `atomicWithPredecessor`.

**Deviations from plan:**

- Evidence downgrade: the `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json` bullet was not executed. The permission layer refused the call ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). What the claim rests on instead: `bash scripts/typecheck.sh` (`PASS: typecheck`); the tree guard `test/agent-return-schemas.test.mjs`, whose case "the planning graph dispatches only schema-carrying agents, for outcomes they declare" parses this graph (55/55 pass); the `grep` bullet, which found nothing (exit 1); and a by-hand walk of every `"to"` edge. That walk found the flagged nodes' only non-self sources to be `plan_round` → `commit_round_pass` / `commit_round_fail`, `ui_writer` `no_ui` → `flip_p2_no_ui` and `ui_review` `PASS` → `commit_ui_test_plan`, all unflagged. The graphscene structural check itself still has to run; Phase G or the reviewer runs it.
