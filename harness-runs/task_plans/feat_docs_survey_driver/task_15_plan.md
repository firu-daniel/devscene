### Task 15 — Carry the graph and the watcher change into this repository's own scripts

**Goal:** Update the self-adopted copies under `scripts/`, the schema validation list and the schema's description, so this repository runs and checks the new row.

**Depends on:** Task 1, which adds `cli/templates/scripts/flows/task_docs_survey.graph.json`, and Task 2, which changes `cli/templates/scripts/autonomous-watcher.sh`.

### Targets

- `scripts/flows/task_docs_survey.graph.json` (new)
- `scripts/autonomous-watcher.sh`
- `package.json`
- `schemas/devscene.config.schema.json`

**Work:**

- [ ] Copy both files byte for byte from `cli/templates/scripts/`, keeping the watcher's executable mode.
- [ ] `package.json` → `validate:graphscene-schema`: add `-d cli/templates/scripts/flows/task_docs_survey.graph.json` after the `task_run_gates` graph.
- [ ] `schemas/devscene.config.schema.json`, the description of `execution.scriptDrivenPlanning`: in "Phase D's branch statistics, improvement observations, …", put "docs survey and its target list," before "branch statistics", and correct the clause about Phase D's docs entry: the engine session starts there only when the survey found documents to write. Change no key, type or default.

**Verification:**

- `cmp cli/templates/scripts/flows/task_docs_survey.graph.json scripts/flows/task_docs_survey.graph.json` and `cmp cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh` each print nothing.
- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_docs_survey.graph.json` accepts the graph.

**Deviations from plan:**

- Plan said the engine session starts at the docs entry only when the survey found documents to write. `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` → `check_docs_survey` also leaves the entry open for a list holding only another run's section and for a docs phase found off. The schema description therefore says "only when the docs survey left it open, as it does when it found documents to write".
