### Task 17 — Carry the wrapper and the graph into this repository's own scripts

**Goal:** Update the self-adopted copies under `scripts/` and the configuration schema's description, so this repository runs what it ships.

**Depends on:** Task 1, which changes `commit-on-branch.sh` and `lib/unit-commit-lib.sh`, and Task 2, which changes `flows/task_docs_survey.graph.json`, all under `cli/templates/scripts/`.

### Targets

- `scripts/commit-on-branch.sh`
- `scripts/lib/unit-commit-lib.sh`
- `scripts/flows/task_docs_survey.graph.json`
- `schemas/devscene.config.schema.json`

**Work:**

- [ ] Copy the three files byte for byte from `cli/templates/scripts/`, keeping each copy's mode.
- [ ] `schemas/devscene.config.schema.json`, the description of `execution.scriptDrivenPlanning`: "Phase D's docs survey and its target list" becomes the docs phase whole: the survey, its target list, the documents, their reviews and the index. Correct the clause on the engine session: after a passing gate round it starts at Phase D's docs entry only when the docs row left it open, as it does for a target list that holds another run's section. Change no key, type or default.

**Verification:**

- `cmp` of each of the three copies with its template prints nothing.
- `git diff -- schemas/devscene.config.schema.json` shows the one description changed, and the file still parses as JSON.
