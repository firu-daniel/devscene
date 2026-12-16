### Task 15 — Bring the self-adopted copies of the changed templates level

**Goal:** This repository has adopted its own harness. `scripts/` at the root holds `init`'s byte-for-byte copies of the outer-loop scripts, and `init` skips writing them here, so a template change reaches this checkout only by a copy (`.claude/context/conventions.md` → `## Documents of record`). Copy each template this branch changed, so this checkout's own `run-summary.sh` routes by verb and its library lists the third package. This checkout's `hr_flow_host_exec` then puts `scripts/python/devscene-run-report/src` on `PYTHONPATH`, through the link Task 4 committed.

**Depends on:**

- **Task 12** changed `cli/templates/scripts/lib/harness-run-lib.sh` (`HR_FLOW_HOST_PACKAGES='graphscene devscene-flow-host devscene-run-report'`) and `cli/templates/scripts/run-summary.sh` (routing `report` to `devscene-run-reports` and everything else to `devscene-run-summary`).
- **Task 4** committed `scripts/python/devscene-run-report` → `../../devscene-run-report`.

**Where this layer stops.** Copy only: no template is edited here. `scripts/python-service.sh` and `scripts/run-gates.sh` are hand-written and not copies; Task 3 and Task 16 own them. Nothing under `.claude/` is touched. No environment is rebuilt.

### Targets

- The self-adopted twins of the template scripts this branch changed, derived below. Expected: `scripts/lib/harness-run-lib.sh` and `scripts/run-summary.sh`.

**Work:**

- [ ] Derive the copy set: run `git diff --name-only origin/dev...HEAD -- cli/templates/scripts`, and keep each printed path whose twin `scripts/<path after cli/templates/scripts/>` exists. List any printed path with no twin under `**Deviations from plan:**` rather than creating it.
- [ ] Bring each `scripts/<rel>` byte-identical to `cli/templates/scripts/<rel>`, keeping the target's mode. Use a plain `cp` per file, or, where the profile refuses `cp`, apply the template diff with the Edit tool.

**Verification:**

- `cmp cli/templates/scripts/<rel> scripts/<rel>` prints nothing for every copied path.
- `git diff --summary` shows no mode change, and `git diff --name-only` for this unit lists only the copied scripts.

**Deviations from plan:**

- The copy-set probe also printed `cli/templates/scripts/README.md`; `scripts/README.md` does not exist, so it has no twin and was not created.
- The permission profile refused `cp` (both the compound and a single `cp cli/templates/scripts/run-summary.sh scripts/run-summary.sh`: "Permission to use Bash has been denied because Claude Code is running in don't ask mode"). Per the Work bullet's fallback, the template diff (`git diff --no-index scripts/<rel> cli/templates/scripts/<rel>`) was applied with the Edit tool. Byte-identity rests on `cmp` printing nothing for both files; `git diff --summary` printed nothing, so `scripts/run-summary.sh` keeps mode 100755.
- `git diff --name-only` also lists `harness-runs/improvement_observations/refactor_run_summary_package.md`, which was already modified in the working tree before this unit started (`git status --short` at dispatch); this unit did not touch it.
