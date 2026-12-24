### Task 21 — Remove the setting from this repository and sweep the documents

**Goal:** this repository's own `devscene.config.json` no longer holds the setting, and a final sweep shows that no document still describes the driver as optional.

**Depends on:** Tasks 1 to 20. Task 6 makes the watcher take the driver without the setting. Tasks 10 to 20 changed the documents this sweep reads.

**After the merge.** This repository runs its own copies of the scripts, under `scripts/`, and they are not part of this branch. Until the owner re-renders them in the main checkout, the old watcher finds no setting and sends headless runs here to an engine session. That is a step for a person, listed in the story index; do not edit `scripts/` for it.

### Targets

- `devscene.config.json`

**Work:**

- [ ] Delete the `execution` section: `scriptDrivenPlanning` is its only key. Keep every other line as it is.
- [ ] Run this from the repository root and read each line it prints:

  ```
  git grep -n -i -E "scriptDrivenPlanning|opt-in (script-driven|planning|run driver|pilot)|planning pilot|the pilot|driver is (on|off)" -- "*.md" "*.txt" "*.json" "*.yml" ":!harness-runs" ":!docs/*research*"
  ```

  A line is allowed in three cases: it calls the setting removed (`docs/config.md`, `docs/cli.md`); it is part of a dated record (`docs/flow-graph-walker.md`, `docs/converging-plan-reviews.md`, `docs/orchestrator-cost-measurement.md`, `ROADMAP.md`'s finished pilot row); or it is about another feature. Report any other line as a flag in your return, naming the file and the task that owns it. Do not edit another task's file.
- [ ] Run the same check over the code: `git grep -n "scriptDrivenPlanning\|hr_script_driven_planning" -- cli/src cli/templates devscene-flow-host/src devscene-run-report/src` prints only `cli/src/config/check.ts`, which names the removed setting.

**Verification:**

- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json` exits 0.
- `git diff -- devscene.config.json` shows the `execution` section removed and nothing else but the comma before it.
- `git diff --name-only HEAD` lists `devscene.config.json` and no file under `scripts/`.
