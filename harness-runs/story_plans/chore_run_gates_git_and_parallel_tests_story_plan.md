# Story: Run gates calls the real `git`, and gate 13j runs on 4 workers

## Context

A Run gates round (`scripts/run-gates.sh`) spends almost all its time in gate 4 (the `cli` suite) and gate 13j (the `devscene-flow-host` suite). Both start `git` thousands of times through Apple's `/usr/bin/git` shim, which inside a live round often starts `xcodebuild -license check` first. Gate 13j also runs one test at a time on a mostly idle machine. This story makes the round use the real `git` binary and runs gate 13j on 4 workers.

**What binds the whole story.** Only `git` changes: no other tool may resolve differently, so Xcode's own `bin` directory never goes on `PATH`. A host whose `git` is not Apple's shim sees no difference. No test is removed, skipped or weakened. No gate's earlier pass is reused. The other Python packages stay serial, and gate 4's own files and parallelism stay as they are. The run records no timing: the maintainer measures by hand after the merge.

**One known exception.** One case in `cli/test/outer-loop-scripts.test.mjs` starts the watcher with an empty `PATH` to prove that the watcher's own fallback directories are enough. On a Mac those lead to `/usr/bin/git`. Redirecting it would weaken the test, which the task prompt forbids, so the case stays and the gate documentation names it.

**Parallel runner.** `pytest-xdist`, added to the package's `dev` group. It never reaches adopters, whose environment is built without that group. A read of the suite found per-test temporary directories, no shared fixture scope and no fixed port, so no test is changed in advance.

**Ship order.** The wrapper and the round come before the `cli` suites that pin them, because a suite cannot pin behaviour that does not exist. The `devscene-flow-host` tasks come last, after the catch-all layer's, so that the manifest and its lock are out of step only briefly and the maintainer is needed once, on the finished tree.

**Top risks:** a stale environment without `pytest-xdist` could turn gate 13j red instead of `BLOCKED`, which Task 1 guards in the wrapper. A failure on a worker could lose its test name in the round's log, which Task 3 guards by printing each failure. A test that passes alone could fail beside others, which Task 7 guards with three parallel runs and a serial one.

**Manual setup required:**

- Task 7: outside the sandbox, in the run copy, the maintainer re-locks the workspace and commits `uv.lock`, provisions the environments, runs the `devscene-flow-host` suite three times on 4 workers and once serially, and answers with the results.
- Task 7, only if it had to fix a test: the maintainer repeats those four runs before merging.
- After the merge: the maintainer runs `bash scripts/python-service.sh provision` in the main checkout. Until then gate 13j is `BLOCKED` there.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom, and the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. An implementer never changes a marker here, and never edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets in the per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_run_gates_git_and_parallel_tests/task_<K>_plan.md`.

1. [x] **Task 1** — Add `test --workers <n>` to `scripts/python-service.sh` _(layer: general)_ _(points: 10)_
2. [x] **Task 2** — Pin `test --workers` and take the wrapper suite's `git` from the runner's `PATH` _(layer: cli)_ _(points: 10)_
3. [ ] **Task 3** — Run the round on the real `git` and gate 13j on 4 workers _(layer: general)_ _(points: 20)_
4. [ ] **Task 4** — Pin the round's `git` lookup and gate 13's failure output _(layer: cli)_ _(points: 15)_
5. [ ] **Task 5** — Document which `git` the gates use and gate 13j's workers _(layer: general)_ _(points: 10)_
6. [ ] **Task 6** — Declare `pytest-xdist` and document the parallel test run in `devscene-flow-host` _(layer: devscene-flow-host)_ _(points: 8)_
7. [ ] **Task 7** — Park point: `uv.lock` holds `pytest-xdist` and the suite passes on 4 workers _(layer: devscene-flow-host)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation of the gates says which `git` they use and how many workers gate 13j runs on."*

**Derivation entry A — text naming gate 13j (command).** Re-run verbatim from the checkout root: `git grep -nE '13j|13h–13j' -- '*.md' ':!harness-runs'`

**Derivation entry B — text stating the suite's command, what the round runs, or when a leg is `BLOCKED` (command).** Re-run verbatim from the checkout root: `git grep -nE 'devscene-flow-host test|Nine of the sixteen|no synced environment exists' -- '*.md' ':!harness-runs'`

**Derivation entry C — text stating when the workspace is re-locked, which the new `dev` dependency widens (command).** Re-run verbatim from the checkout root: `git grep -nE "project\] dependencies. re-locks" -- '*.md' ':!harness-runs'`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/development.md` → `## 5. Verifying a change`, the paragraph opening "**Nine of the sixteen run unattended" | — | B | `change` | Task 5: which `git` the round uses, and the wider `BLOCKED` condition |
| 2 | `docs/development.md` → **Gate 13 — the Python packages.**, the 13j command and the "A leg is `BLOCKED`, not failed" sentence | — | A, B | `change` | Task 5 |
| 3 | `docs/development.md` → **Gate 13**, "a change to any member's `[project] dependencies` re-locks the workspace" | — | C | `change` | Task 5 |
| 4 | `docs/development.md` → **Gate 13**, "`13j` fails until it is done" | — | A | `change` | Task 5: true of a runtime dependency only |
| 5 | `docs/development.md` → **Gate 3**, the paragraph on the generic static checks ("in gate 13's leg `13j`") | — | A | `no-change` | It says which leg runs a test, which stays true |
| 6 | `devscene-flow-host/README.md` → `## Running the toolchain`, the two `test` commands | — | B | `change` | Task 6: the parallel form joins them |
| 7 | `devscene-flow-host/README.md` → `## Gating` | — | A | `change` | Task 6 |
| 8 | `devscene-flow-host/README.md` → `## The lock follows GraphScene` | — | C | `change` | Task 6 |
| 9 | `docs/flow-graph-walker.md` → "**Changed 2026-11-25 (#459).**" | — | A | `no-change` | It says which leg runs a check, which stays true |
| 10 | `docs/flow-graph-walker.md` → "**Not yet run.**", the gate 13j failure of an earlier run | — | A | `no-change` | A record of a past run |
| 11 | `ROADMAP.md` → the `GraphScene` row ("gated by gate 13's legs 13h–13j") | — | A | `no-change` | Still true |
| 12 | `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`, the single-file command and the "legs 13h–13j" bullet | — | A, B | `no-change` | Conventions document; both statements stay true |
