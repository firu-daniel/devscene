### Task 17 — Re-copy the self-adopted scripts and ledger README

**Goal:** This repository's own adopted copies match the templates the earlier tasks changed, byte for byte, so the harness that runs on this repository after merge is the one the branch ships. This repository has adopted its own harness, and the copies under `scripts/` and `harness-runs/` are `init`'s output here (`.claude/context/conventions.md` → `## Documents of record`).

**Depends on:**
- Task 1: `cli/templates/scripts/flows/task_plan_writing.graph.json` without the `run_mode_skips_*` predicates, and `cli/templates/scripts/flow-walker.sh` without `--skipped` in its header.
- Task 2: `cli/templates/state-dir/flow_progress/README.md` without the run mode.
- Task 10: `cli/templates/scripts/prompt-injection-screen.sh` without `run-mode-abuse` in `PI_CHECK_IDS`.

This task copies those files and changes nothing in them.

**How this task's implementer reads the conventions.** This is the catch-all task, so it reads every configured layer's conventions document. In particular, `.claude/context/cli.md` → *"`cli/templates` … change what a future adopter receives and change nothing here"* explains why the copies are a separate change.

### Targets

- `scripts/flows/task_plan_writing.graph.json`
- `scripts/flow-walker.sh`
- `scripts/prompt-injection-screen.sh`
- `harness-runs/flow_progress/README.md`

**Work:**

- [ ] Overwrite each target's **content** with its template's, keeping each target's existing file mode. `scripts/*.sh` are executable here and their templates are not.
  - `scripts/flows/task_plan_writing.graph.json` ← `cli/templates/scripts/flows/task_plan_writing.graph.json`
  - `scripts/flow-walker.sh` ← `cli/templates/scripts/flow-walker.sh`
  - `scripts/prompt-injection-screen.sh` ← `cli/templates/scripts/prompt-injection-screen.sh`
  - `harness-runs/flow_progress/README.md` ← `cli/templates/state-dir/flow_progress/README.md`
- [ ] Touch no other file under `scripts/` or `harness-runs/`. The per-branch ledgers under `harness-runs/flow_progress/` are records of their runs and keep their `## Run mode` blocks as written.

**Verification:**

- `cmp cli/templates/scripts/flows/task_plan_writing.graph.json scripts/flows/task_plan_writing.graph.json`, `cmp cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh`, `cmp cli/templates/scripts/prompt-injection-screen.sh scripts/prompt-injection-screen.sh` and `cmp cli/templates/state-dir/flow_progress/README.md harness-runs/flow_progress/README.md` each exit 0 with no output.
- `git diff --summary -- scripts harness-runs/flow_progress/README.md` reports no mode change.
- `git diff --name-only HEAD` lists exactly the four targets.
