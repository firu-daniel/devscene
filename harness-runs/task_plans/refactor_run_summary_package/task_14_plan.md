### Task 14 — Name the third shipped package and both console scripts in the cli READMEs

**Goal:** Bring the `cli` layer's three READMEs level with the shipped layout and the routing Task 12 made. The build stages three workspace members, not two, and `run-summary.sh` hands `write` and `report` to two console scripts in two packages.

**Depends on:** Task 12.

- `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` is `['graphscene', 'devscene-flow-host', 'devscene-run-report']`.
- `run-summary.sh` hands `write <branch>` to `devscene-run-summary` (`devscene-run-report`) and `report <branch> <agent> <file>` to `devscene-run-reports` (`devscene-flow-host`), both in `<scriptsDir>/python/.venv` through `hr_flow_host_exec`.

**Where this layer stops.** README prose under `cli/` only. `docs/` is Task 17's, and the flow host's README is Task 11's. Write no sentence that says a name or a home changed. Each sentence below names the list's owner, so a later member needs no edit here.

### Targets

- `cli/README.md`.
- `cli/templates/README.md`.
- `cli/templates/scripts/README.md`.

**Work:**

- [ ] `cli/README.md`: in *"The build also stages the repository root's `graphscene/` and `devscene-flow-host/` Python packages into `dist/python/`"*, stage instead the members of the repository root's uv workspace that `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` lists: `graphscene/`, `devscene-flow-host/` and `devscene-run-report/`.
- [ ] `cli/templates/README.md`: in *"… and its `graphscene/` and `devscene-flow-host/`"*, name the same members the same way.
- [ ] `cli/templates/scripts/README.md`, two sentences in the paragraph that opens **The other family in this directory is not generated.**:
  - *"`run-summary.sh` hands each call to `devscene-run-summary` in `<scriptsDir>/python/.venv`"* becomes: `run-summary.sh` hands `write <branch>` to `devscene-run-summary`, `devscene-run-report`'s command, and `report <branch> <agent> <file>` to `devscene-run-reports`, the flow host's, both in `<scriptsDir>/python/.venv`. The text after it, on what each verb does, stays.
  - *"`<scriptsDir>/python/` carries the two packages it syncs from, `graphscene/` and `devscene-flow-host/`"* becomes: `<scriptsDir>/python/` carries the packages it syncs from, the members `FLOW_HOST_PACKAGES` lists, `graphscene/`, `devscene-flow-host/` and `devscene-run-report/`.

**Verification:**

- `git grep -n -E 'graphscene/. and .devscene-flow-host/|the two packages|devscene-run-summary. in' -- cli/README.md cli/templates/README.md cli/templates/scripts/README.md` finds nothing.
- Every command the edited paragraphs already fence stays in its own fenced block.
