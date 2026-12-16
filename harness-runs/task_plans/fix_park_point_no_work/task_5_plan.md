### Task 5 — Record the park-point close in the walker doc and refresh the self-adopted graphs

**Goal:** `docs/flow-graph-walker.md` records the decision of record. A park point whose change is on `HEAD` closes on `park_point_landed` in every loop row, and its commit is made without `--require-work` while a drive entered past `pick` still requires work. This repository's self-adopted graphs under `scripts/flows/` become byte-identical to the templates Task 1 changed. Otherwise, after merge, the plugin's new outcome would meet graphs that refuse it.

**Depends on:**

- **Task 1.** It added `park_point_landed` (vocabulary key, and an `implement` edge `{ "to": "advance", "reset": "iteration" }`) to six files under `cli/templates/scripts/flows/`: `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review`, `task_skeptic_review` and `task_run_gates`, each `.graph.json`.
- **Task 4.** It made the flow host leave `UnitNotes.report_implemented` uncalled on `park_point_landed` (`host/loop_prompts.py`), and documented `UnitNotes.require_work` as *"only a unit every layer of which closed `prohibited`, `already_passing` or `park_point_landed` in this drive commits without it"* (`host/entry_loop.py`).

**Background this task acts on.**

- The name `park_point_landed` was chosen over the task prompt's suggestions `waiting_answer` and `waiting_user_owed`. Those describe the wait, and this outcome fires only once the person's change has landed.
- Per the task prompt's 2026-12-15 decision, the outcome covers both park-point kinds: the workflow park point, and a maintainer step such as a re-lock, a provisioning step, a symlink or a file mode. There is no plan-writer marker, and the host does not tell a park point from an ordinary unit. The accepted risk is an ordinary unit closed with it.
- `init` copies outer-loop scripts **byte for byte**, flows included (`cli/src/generators/outerLoopScripts.ts`, the `subdir: 'flows'` rows). A byte-identical copy is exactly what `init --upgrade` would write. Do not run `init` here: it also rewrites the permission profile with this run copy's paths.

### Targets

- `docs/flow-graph-walker.md`
- `scripts/flows/task_implementation.graph.json`
- `scripts/flows/task_parity_review.graph.json`
- `scripts/flows/task_architecture_review.graph.json`
- `scripts/flows/task_branch_review.graph.json`
- `scripts/flows/task_skeptic_review.graph.json`
- `scripts/flows/task_run_gates.graph.json`

**Work:**

- [ ] `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop`:
  - In the **The resume rule is `decide_loop_entry`'s** bullet, extend *"Every commit passes `--require-work` unless this drive saw every layer of the unit close `prohibited` or `already_passing`"* with `park_point_landed`.
  - Add one decision bullet in that section's `**…** … **Reason:** …` form, stating:
    - `implement`'s `park_point_landed` goes to `advance` in every loop row, skipping review.
    - The host does not call `report_implemented` for it, so the unit's index-only commit lands without `--require-work`.
    - A fresh drive still requires work.
    - The not-on-tip park is unchanged.
    - The name was chosen over the two suggestions.
    - The accepted risk.

    The reason is the `refactor_python_workspace_layout` Task 3 loop. That re-lock park point returned `implemented` with no work file, was refused twice and parked again.
- [ ] `scripts/flows/`: make each of the six files byte-identical to its `cli/templates/scripts/flows/` counterpart, one plain `cp cli/templates/scripts/flows/<file> scripts/flows/<file>` per file from the checkout root. If `cp` is refused, Read the template and Write its exact bytes. Touch no other file under `scripts/`.
  - **Deviations from plan:** every `cp` was refused (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*). `git diff --no-index` showed each self-adopted copy differed from its template only by Task 1's two hunks (the `park_point_landed` vocabulary key and its `implement` edge), so those two hunks were applied with Edit rather than rewriting whole files with Write; `git diff --no-index --exit-code cli/templates/scripts/flows scripts/flows` then printed nothing and exited 0.

**Verification:**

- `git diff --no-index --exit-code cli/templates/scripts/flows scripts/flows` prints nothing and exits 0.
- `git diff --stat -- scripts/flows` lists exactly the six files above.
- `git grep -n park_point_landed -- docs/flow-graph-walker.md` shows the extended resume-rule sentence and the new bullet. Every backticked path and `→` anchor the new bullet cites exists: `host/loop_prompts.py`, `host/entry_loop.py` → `UnitNotes.require_work`, `devscene-flow-host/tests/entry_loop_graph.py`.
