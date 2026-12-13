### Task 1 — Add the fix loop and the round-cap park to `task_run_gates.graph.json`

**Goal:** Let the Run gates graph walk a committed test fix plan's open findings and stop on a park at the round cap, so the only edge left to the engine session is the launcher's `in-session` answer.

**Where this task stops.** It changes the graph's data and one doc comment. The functions and the prompts the new nodes name are the flow host's: Task 7 binds `pick_entry`, `advance_layer` and `commit_entry` and answers the new `fix` outcome, and Task 6 builds the `implement` prompt. Task 10 holds these nodes to the canonical loop. The self-adopted copy `scripts/flows/task_run_gates.graph.json` is not edited: it is re-rendered after the merge.

### Targets

- `cli/templates/scripts/flows/task_run_gates.graph.json`
- `cli/src/config/model.ts` — the `scriptDrivenPlanning` doc comment only.

**Work:**

- [ ] **The arms.** In `resolve`, replace the `hand_off` outcome with `fix`, going to `pick`. In `gates`, change `round_cap` from `{"to": "gates_end"}` to `{"binding": "<escalate>", "reason": "round_cap"}`. `in_session` still goes to `gates_end`.
- [ ] **The loop nodes.** Add, after `plan_push`, the five loop nodes of `cli/templates/scripts/flows/task_branch_review.graph.json`, copied as they are there except as stated:
  - `pick` (`pick_entry`): `next` to `implement` resetting `layer`; `done` to `resolve`; `error` to `<ask>` resuming at `pick`.
  - `implement` (dispatch, `layer-implementer`, heartbeat `[entry-loop · iter {iteration}] → layer-implementer`, no `promptSource`): `implemented`, `prohibited` **and `already_passing`** each to `advance` resetting `iteration`; `blocker` and `error` to `<escalate>` with those reasons.
  - `advance` (`advance_layer`): unchanged.
  - `commit` (`commit_entry`, `atomicWithPredecessor` true): `committed` to `fix_push`; `no_work`, `landed_wrong` and `error` unchanged.
  - `fix_push` (`push_branch`): that graph's `push` node renamed, because `push` is already the node after `flip`; `pushed` to `pick` resetting `redo`; `push_held` and `error` to `<ask>` resuming at `fix_push`; `branch_gone` to `<escalate>`.
- [ ] **The vocabulary.** In `outcomes`, remove `hand_off` and add `fix`, `next`, `done`, `implemented`, `prohibited`, `already_passing`, `more_layers`, `last_layer` and `no_work`, each `{}`. Add `pick_entry`, `advance_layer` and `commit_entry` to `functions`, `round_cap` and `no_work` to `<escalate>`'s `reasons`, and the counters `layer` (cap 20) and `redo` (cap 2). `iteration` keeps its cap of 5.
- [ ] **The description.** Rewrite the sentences that state the hand-offs: on G.0's fix arm the walk runs the unit loop over the plan's first open finding, with one commit and one push per finding, and returns to `resolve` when none is open; a finding whose test already passes is closed; a `fail` at the round cap parks; the engine session is handed off at `G` only on a launcher answer of `in-session`.
- [ ] **The doc comment.** In `model.ts`, `scriptDrivenPlanning`'s comment says Phase G's part is the gate round, its test fix plan **and its fix loop** (G.4's fixes, the next round's gates and the round-cap park). Task 14 makes the same change in the schema and `docs/config.md`; use the phrase `Phase G's gate rounds, test fix plans and fix loop` in all three.

**Verification:**

- `node_modules/.bin/ajv` is not needed by hand: the graph stays valid format 6, which gate 3 checks. Confirm by reading that every `to` and `resume` names a node of the file, that every outcome used is declared and every declared one is used, and that no edge carries two `reset` keys.
- `git diff --stat` for this task lists the two targets and nothing under `scripts/`.
- The typecheck command passes: the `model.ts` change is comment-only.
