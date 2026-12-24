# Story: Python commands call the real `git`, and gate 13j runs on 5 workers

## Context

On a Mac, `/usr/bin/git` is Apple's shim, which can start `xcodebuild` on each call. A Run gates round already avoids it, but an agent that runs Python tests or a probe outside a round does not. This story gives every `scripts/python-service.sh` command the real `git`, moves gate 13j from 4 to 5 workers, and records in the gates' documentation why gate 13j has become slower.

**What binds the whole story.** Only `git` changes: every other tool resolves as before. A host whose `git` is not the shim sees no difference, and neither does a command inside a round. When the real `git` cannot be found, the command still runs and exits as before. No test is removed, skipped or weakened, and no gate's earlier pass is reused. Making the tests faster, changing gate 4's parallelism and adding workers to the other Python packages are out of scope.

**Evidence.** Five workers is the maintainer's decision, and the measurements behind it show that it is safe, not that it is faster. The run takes no timing of its own. The documentation uses the maintainer's figures and the records earlier rounds committed, and says what they cannot show. The maintainer times a whole round by hand after the merge, and the run does not wait for it.

**Ship order.** The two script changes belong to the catch-all layer but come first, because the `cli` suites pin them and cannot pin behaviour that does not exist. The catch-all layer's documentation comes last, as usual.

**Top risks:** the wrapper's stdout carries a protocol for one command and parsed lines for another, so any new output there would break a caller; Task 1 keeps it silent and Task 3 checks it. A temporary directory could be left behind where the wrapper replaces itself with the probe or sets its own exit trap, which Task 1 handles and Task 3 pins. The documentation could present a likely cause as a proven one, which Task 5 guards by tying each cause to its evidence and listing what was not established.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom, and the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. An implementer never changes a marker here, and never edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets in the per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_python_service_real_git_and_five_workers/task_<K>_plan.md`.

1. [x] **Task 1** — Run every `scripts/python-service.sh` command on the real `git` _(layer: general)_ _(points: 15)_
2. [ ] **Task 2** — Run gate 13j on 5 workers _(layer: general)_ _(points: 5)_
3. [ ] **Task 3** — Pin the wrapper's `git` and gate 13j's 5 workers _(layer: cli)_ _(points: 20)_
4. [ ] **Task 4** — State 5 workers in the `devscene-flow-host` README _(layer: devscene-flow-host)_ _(points: 5)_
5. [ ] **Task 5** — Document the Python commands' `git`, the 5 workers and why gate 13j got slower _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says which `git` the Python commands use and that gate 13j runs on 5 workers."*

**Derivation entry A — text stating a worker count (command).** Re-run verbatim from the checkout root: `git grep -nE '4 (parallel )?.?pytest-xdist|on 4 workers|--workers [0-9]' -- '*.md' ':!harness-runs'`

**Derivation entry B — text on the shim, on the one route for Python commands, or on where the wrapper writes (command).** Re-run verbatim from the checkout root: `git grep -nE "usr/bin/git|Every (Python )?command goes through|every leg runs through|WHERE IT WRITES" -- '*.md' ':!harness-runs'`

**Derivation entry C — text naming gate 13j (command).** Re-run verbatim from the checkout root: `git grep -nE '13j|13h–13j' -- '*.md' ':!harness-runs'`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/development.md` → `## 5. Verifying a change`, the paragraph opening "**Nine of the sixteen run unattended" | — | B | `change` | Task 5: a Python command outside a round uses the real `git` too |
| 2 | `docs/development.md` → **Gate 13 — the Python packages.** | — | A, B, C | `change` | Task 5: which `git`, 5 workers, why 13j got slower |
| 3 | `docs/development.md` → **Gate 13**, the paragraph opening "Without the variable the script prints `SKIPPED 13d`" | — | B | `no-change` | It names the one persistent location a run copy's gates write. The link directory is temporary, and the same paragraph allows a temporary directory |
| 4 | `docs/development.md` → **Gate 13**, "For a runtime dependency, `13j` fails until it is done" | — | C | `no-change` | Still true |
| 5 | `docs/development.md` → **Gate 3**, the paragraph on the generic static checks ("gate 13's leg `13j`") | — | C | `no-change` | It says which leg runs a test, which stays true |
| 6 | `devscene-flow-host/README.md` → `## Running the toolchain`, the parallel test command | — | A | `change` | Task 4 |
| 7 | `devscene-flow-host/README.md` → `## Gating` | — | A, C | `change` | Task 4 |
| 8 | `devscene-flow-host/README.md` → `## Running the toolchain`, "Every command goes through" | — | B | `no-change` | Still true; which `git` is stated once, in Gate 13 |
| 9 | `devscene-run-report/README.md`, "Every command goes through" | — | B | `no-change` | As row 8 |
| 10 | `docs-retrieval-service/README.md`, "Every Python command goes through" | — | B | `no-change` | As row 8 |
| 11 | `graphscene/README.md`, "Every command goes through" | — | B | `no-change` | As row 8 |
| 12 | `docs/retrieval-eval.md` ("`WHERE IT WRITES`") | — | B | `no-change` | It cites the environment and cache locations, which do not move |
| 13 | `docs/remote-execution.md`, the `actions/checkout` row | — | B | `no-change` | A measurement on a Linux runner, where nothing changes |
| 14 | `docs/flow-graph-walker.md` → "**Changed 2026-11-25 (#459).**" | — | C | `no-change` | It says which leg runs a check, which stays true |
| 15 | `docs/flow-graph-walker.md` → "**Not yet run.**" | — | C | `no-change` | A record of a past run |
| 16 | `ROADMAP.md` → the `GraphScene` row | — | C | `no-change` | It names the legs, which do not change |
| 17 | `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`, the "legs 13h–13j" bullet | — | C | `no-change` | Conventions document; still true |
| 18 | `.claude/context/conventions.md` → `## The stack, in the words the rules below use`, "Every Python command goes through" | — | B | `no-change` | Conventions document; still true |
