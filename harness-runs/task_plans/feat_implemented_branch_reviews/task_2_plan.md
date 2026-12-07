### Task 2 — Launch the run driver while an implemented-branch review is pending

**Goal:** The watcher takes the script-driven sequence not only while planning or Phase A is pending, but also while any of the ledger entries the two new review rows own — `A1.5g`, `A1.5f`, `A2g`, `A2f` — is still `[ ]`. Without this, a run that pauses or stops inside Phase A1.5 or A2 relaunches into the engine session instead of the driver, and never reaches Phase B headless.

**Story-wide constraint this task acts on.** The four ids are owned by the flow host's phase table (`devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`, rows added by Task 15); the watcher cannot import Python, so its list is a **mirror** of those rows, and the header declares it as one. A `[-]` entry is resolved, never pending.

**Where this task stops.** The driver itself, its rows and its hand-off are the flow host's (Tasks 4–15). Until Task 15 lands, a driver launched with only a review entry pending hands off `next: A1.5g` or `next: A2g` at once and the engine session runs the phase — harmless. This task changes nothing else about readiness: the key, the engine check, the environment check, the runtime-root check and the answered-park clause are untouched.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — `planning_driver_ready`, and the header `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT.` READY bullet
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/src/config/model.ts` → the doc comment above `scriptDrivenPlanning?: boolean;` in `HarnessConfig`'s `execution` shape — that one line only

**Work:**

- [ ] Add a constant beside `PLANNING_DRIVER_RAISED_BY_SUFFIX`'s definition: `PLANNING_DRIVER_REVIEW_ENTRIES="A1.5g A1.5f A2g A2f"`, with a comment naming it a mirror of the `task_parity_review` and `task_architecture_review` rows of `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`. Add a function `planning_driver_review_pending <ledger>`: `0` when the ledger holds a line opening `- [ ] <id>.` for any id of that list, else `1`; plain `bash` 3.2 line reading, no `jq`, no subshell pipeline, as `hr_ledger_phases` reads the ledger (`cli/templates/scripts/lib/harness-run-lib.sh`).
- [ ] `planning_driver_ready`: the condition after `set -- $phases` becomes — not ready only when planning (`$3`) and Phase A (`$4`) are both not `pending`, `planning_driver_review_pending` fails on the ledger, and no answered driver park waits; the off reason becomes `the ledger's planning, Phase A and the implemented-branch reviews are all done, so none is pending`. Also add `instructions/plan_orchestration_instructions_core.md` to the `for f in …` list of plugin files that must be readable — the driver now cuts the reviewers' prompts from it.
- [ ] The header READY bullet: *"its planning phase or Phase A is pending"* becomes *"its planning phase, Phase A or an implemented-branch review (`A1.5g`, `A1.5f`, `A2g`, `A2f` — PLANNING_DRIVER_REVIEW_ENTRIES, a mirror of the flow host's `PHASE_TABLES` review rows) is pending"*, and the readable-files clause names the new core.
- [ ] `cli/test/watcher-planning-driver.test.mjs`: the existing assertion on the off reason takes the new literal; add cases, in the suite's style (its stub `uv`, its planted ledger helpers): planning and `A` done, `A2g` `[ ]` → the driver is launched; planning and `A` done, `A1.5g` / `A1.5f` `[-]`, `A2g` `[x]`, `A2f` `[ ]` → launched; planning, `A` and all four review entries resolved (`[-]` or `[x]`), `Bg` onward open, no answered pair → off with the new reason. The plugin root each case plants carries `instructions/plan_orchestration_instructions_core.md` as well. Update the header's rule sentence on *"a launch whose planning is no longer pending"* to name the review entries.
- [ ] `cli/src/config/model.ts`, the `scriptDrivenPlanning` field's doc comment: *"drives the task engine's planning and Phase A by script"* becomes *"drives the task engine's planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2) by script"*; nothing else on the line changes. A configuration key is one contract in four places — `schemas/devscene.config.schema.json`, `cli/src/config/model.ts`, `cli/src/config/check.ts`, `docs/config.md` §5 (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` and `## What accompanies a new unit of each kind` → *A configuration key*) — and the model field carries the schema's description condensed to one line. Task 17 (layer `general`) changes the schema description and the §5 row to the same scope, with the same phrase *"planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2)"*; this task owns the `cli/src` copy so that no layer boundary is crossed. `cli/src/config/check.ts` carries no scope sentence and is not touched.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, the new cases included.
- The off-reason literal in the script and in the test is byte-identical.
- `git grep -n "planning and Phase A" -- cli/src` prints nothing, and `git grep -n "planning, Phase A and the implemented-branch reviews (Phases A1.5 and A2)" -- cli/src/config/model.ts` prints the field's doc comment line.
