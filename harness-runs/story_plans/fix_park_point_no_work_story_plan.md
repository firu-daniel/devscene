# Story: A park point whose change is on the branch tip closes with its tick

## Context

A park point is a unit that waits on a change only a person can make. There are two kinds: a workflow park point (`### Workflow change (applied by hand)`) and a maintainer step, such as a re-lock, a provisioning step, a symlink or a file mode. Today, once the person's change is on `HEAD`, the unit cannot close. The implementer changes no file and returns `implemented`. That clears `UnitNotes`' no-work allowance, so the host commits with `--require-work`. The wrapper refuses an index-only commit (exit 5, `no_work`), the unit is redone from `pick` with the same result, and the `redo` cap parks the run.

This branch gives that case its own implementer outcome, **`park_point_landed`**, beside `prohibited` and `already_passing`. The task prompt suggested `waiting_answer` and `waiting_user_owed`. Both describe the state *before* the person's change lands, and this outcome fires only once it has landed. The chosen name says what the implementer found and stays one routable token. In every loop flow the outcome routes like `prohibited`: it skips per-unit review, goes to `advance`, and leaves the unit's commit without `--require-work`, so the wrapper lands the readiness index alone, with its existing `mark <token> done — <set>` body record. Nothing in `commit-on-branch.sh` changes.

Constraints that bind every task:

- The guarantee from `feat_commit_push_tick` stands. A drive entered past `pick` still requires work, and an ordinary unit that returns `implemented` with no work file still gets `no_work`. Only a unit every layer of which returned `prohibited`, `already_passing` or `park_point_landed` in this drive commits without a work file.
- Per the task prompt's 2026-12-15 decision, no plan-writer marker or other rule is added for the maintainer-step kind, and the host does not try to tell a park point from an ordinary unit. The outcome is defined once, in `layer-implementer`'s contract. The accepted risk is that an implementer closes an ordinary unit with it.
- A park point whose change is **not** on `HEAD` still returns `blocker` and parks with the person's step, as today.
- The outcome is a wire literal: `park_point_landed`, byte-identical in the schema, the agent, the instruction cores, the host, the graphs and the docs.

The tasks ship in the configured layer order (`cli`, `plugin`, `devscene-flow-host`, then the catch-all `general`), with no exception.

**Top risks:** the shipped graphs and the flow host's canonical generator must agree exactly, or the walker refuses the outcome mid-run. Task 1 edits the graphs. Task 4 extends the generator and ships a static check that fails when any loop flow routes the outcome anywhere but `advance`, or lacks it. The second risk is quietly weakening `--require-work`. Task 4 changes no `UnitNotes` logic and adds cases proving that `implemented` with no work file still gets `no_work` and that a fresh drive still requires work. The third is a mid-version window after merge: this repository's own `scripts/flows/` copies would lack the outcome the new plugin returns. Task 5 brings them byte-identical with the templates.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets inside per-task files) are informational only — the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_park_point_no_work/task_<K>_plan.md`.

1. [ ] **Task 1** — Route `park_point_landed` to `advance` in every shipped unit-loop graph _(layer: cli)_ _(points: 10)_
2. [ ] **Task 2** — Declare the `park_point_landed` outcome in the layer-implementer contract and schema _(layer: plugin)_ _(points: 15)_
3. [ ] **Task 3** — Route `park_point_landed` through the unit loop's instruction cores _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Commit a landed park point without `--require-work` in the flow host _(layer: devscene-flow-host)_ _(points: 20)_
5. [ ] **Task 5** — Record the park-point close in the walker doc and refresh the self-adopted graphs _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Fix the unit loop so that a park-point unit whose change is already on the branch tip lands its readiness tick without parking on `no_work`."* together with *"Give that case its own implementer outcome, beside `prohibited` and `already_passing`, rather than reusing `implemented`."* The corpus sites in scope are those that enumerate the implementer's closing outcomes, state what a park point returns, or state when a unit commit requires work.

**Derivation entry E1 — outcome enumerations (command).** Re-run verbatim from the checkout root: `git grep -l 'already_passing' -- '*.md' ':!harness-runs' ':!examples'`

**Derivation entry E2 — park-point statements (command).** `git grep -l -e 'lands the readiness index alone' -e 'workflow park point' -- '*.md' ':!harness-runs' ':!examples'`

**Derivation entry E3 — the work requirement (command).** `git grep -l -e 'require_work' -e 'require-work' -- '*.md' ':!harness-runs' ':!examples'`

**Derivation entry P1 — standing ledger rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under each heading. **Decision rule:** a rule is reached when it names a park or parking, a unit's tick or the work its commit requires, or a value a script or graph routes on.

**Closure invariant:** every site any of E1, E2, E3 or P1 reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/layer-implementer.md` → **A workflow park point, in every mode.** ("return an `outcome` of `implemented` — the commit step lands the readiness index alone") and `### Return fields` | — | E1, E2 | `change` | Task 2 |
| 2 | `plugin/instructions/unit_loop_core.md` → `## The unit loop` steps 3 and 6, the `<escalate>` row, `### The dispositioned outcome` | — | E1 | `change` | Task 3 |
| 3 | `plugin/instructions/plan_orchestration_instructions_core.md` → the stop-condition bullet's **One exclusion:** | — | E1 | `change` | Task 3. Its other hit, the Run gates driver's "the `already_passing` close included", is row-`G.4`-only and stays as it is |
| 4 | `plugin/instructions/user_review_fixes_instructions_core.md` → the `<escalate>` row and the stop-condition bullet's **Not one kind:** | — | E1 | `change` | Task 3 |
| 5 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → the closed list of "a supervised flow would stop and surface here" paths | — | E1 | `no-change` | It lists only escalating returns, and `park_point_landed` never escalates |
| 6 | `devscene-flow-host/README.md` → "`implement`'s `prohibited` goes to `advance`" and "unless this drive saw every layer of the unit close `prohibited` or `already_passing`" | — | E1, E3 | `change` | Task 4 |
| 7 | `docs/flow-graph-walker.md` → "Every commit passes `--require-work` unless this drive saw every layer of the unit close `prohibited` or `already_passing`" | — | E1, E3 | `change` | Task 5. Its other hits (the `no_work` route, the closing-variant bullet, the Run gates `already_passing` bullet, the observations-file bullet) stay true unchanged |
| 8 | `.claude/context/plugin.md` → `## Wires: dispatch in, return out` (`already_passing` as a token example) | — | E1 | `no-change` | A conventions document is never a plan target, and its example stays true |
| 9 | `docs/run-phases-graph-research/03-commit-push-tick.md` | — | E1, E3 | `no-change` | A research record of the design as proposed then |
| 10 | `docs/run-phases-graph-research/05-runtime-sized-sets.md` | — | E1 | `no-change` | A research record |
| 11 | `docs/run-phases-graph-research/README.md` | — | E1, E3 | `no-change` | A research record |
| 12 | `docs/run-phases-graph-research/reviews/05-runtime-sized-sets.md` | — | E1 | `no-change` | A review record of a research document |
| 13 | `docs/run-phases-graph-research/reviews/03-commit-push-tick.md` | — | E3 | `no-change` | A review record of a research document |
| 14 | `docs/work-report-research/committer.md` | — | E1 | `no-change` | A measurement record of a past contract's word counts |
| 15 | `docs/remote-execution.md` → the "Workflow edits are supervised-only" bullet | — | E2 | `no-change` | The push refusal of workflow files is unchanged |
| 16 | `plugin/agents/conventions-writer.md` → **The workflow-edit rule, in the document that owns `.github/workflows/`.** | — | E2 | `no-change` | The conventions-document rule is unchanged |
| 17 | `plugin/agents/task-plan-reviewer.md` → **No task commits a workflow edit.** | — | E2 | `no-change` | It grades the park point's per-task file shape, which is unchanged |
| 18 | `plugin/agents/task-plan-writer.md` → **Workflow edits:** ("stating no outcome itself") | — | E2 | `no-change` | The plan still names no outcome, and the 2026-12-15 decision adds no plan-writer marker |
| 19 | `plugin/docs/AUTONOMOUS_FLOW.md` → the three unconditional parks | — | E2 | `no-change` | A park point not on the tip still parks unconditionally |
| 20 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **A workflow park point.** | — | E2 | `no-change` | "re-runs the park point, which re-checks the change on the branch tip" stays true, and the blocker prefix is unchanged |
| 21 | `docs/watcher.md` → the `commit-on-branch.sh` row | — | E3 | `no-change` | The wrapper and its exit 5 are unchanged |
| 22 | `plugin/instructions/autonomous_pause_and_ledger.md` → the wrapper's exit list ("5 (`--require-work` found no work file") | — | E3 | `no-change` | The wrapper is unchanged |
| 23 | `harness-runs/lessons.md` → "An unattended driver retries a unit's infrastructure-class failure … before parking" | — | P1 | `no-change` | Retry and park behaviour is unchanged |
| 24 | `harness-runs/lessons.md` → "A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone" | — | P1 | `no-change` | The commit node's park is unchanged |
| 25 | `harness-runs/lessons.md` → "A resume decision checks the saved walk for a parked step before it reads the ledger as \"all done\"" | — | P1 | `no-change` | `decide_loop_entry` is unchanged |
| 26 | `harness-runs/lessons.md` → "A park the run cannot honour on resume is not a park" | — | P1 | `no-change` | This branch makes the answered park-point park honourable. The rule stands |
| 27 | `harness-runs/lessons.md` → "A park is left only by its answer" | — | P1 | `no-change` | Unchanged |
| 28 | `harness-runs/lessons.md` → "A unit's tick never lands without its work" | — | P1 | `no-change` | It already exempts a unit every layer of which closed without work in this drive. `park_point_landed` is one more such close, and a resumed drive still owes work |
| 29 | `harness-runs/lessons.md` → "An answered park is archived only once the unit it rules on has landed" | — | P1 | `no-change` | Archiving is unchanged |
| 30 | `harness-runs/lessons.md` → "A static check guarding a \"must route to X\" rule fails when the guarded outcome routes anywhere else or is missing" | — | P1 | `no-change` | Task 4's static check is written to it |
| 31 | `harness-runs/lessons.md` → "A value a script or graph may route on (an outcome, a key, an id) is one token with no space" | — | P1 | `no-change` | `park_point_landed` complies |
