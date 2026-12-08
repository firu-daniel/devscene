# Story: `/devscene:branch-status` reads a remote run's committed artifacts from its branch

## Context

This branch makes the focused `/devscene:branch-status <branch>` digest report a run that executes on GitHub as fully as a local one: its phase, its open and resolved review findings, its documented blocks and its statistics. It reads them from what the run has already committed and pushed on its branch. Today step 5 reads only the record's `worktree`, which for a remote record is a mirror that a sync never fills with review files. Step 4's phase comes from a remote log that exists only after a sync, and the "has it reached review" test uses a last-synced status. Step 4's run-analytics arm already reads `origin/<branch>` with `git show`; this branch makes that the general source for every run that executes on GitHub.

Decisions this plan takes, which bind every task:

- **One artifact source per run, stated once.** A local record reads files under its `worktree`. A Remote record and a run with no local record read `refs/remotes/origin/<branch>` in the main checkout with `git ls-tree` / `git show`, with any trailing `/` stripped from `<state_dir>`. Steps 4 and 5 cite that statement and do not restate it.
- **The flow-progress ledger answers the phase and the reached-review test**, for local and remote runs alike. This covers a local run whose log tail has rolled past the phase line.
- **The command stays read-only.** It never runs `git fetch`. It prints the remote-tracking tip's short hash, commit time and subject, says the reads are as of the main checkout's last fetch, and names the fetch command for the operator to run. An absent ref is reported as unavailable, the way a removed worktree already is.
- **Nothing step 5 lists is bundle-only.** Watcher-side events and the job's `run.log` stay with `remote-run.sh status` and the run page.
- No `feat_run_summary_file` artifact is invented or read.

The work is cut into two `plugin` tasks and one `general` task, in the configured layer order with the catch-all last. The command itself comes first. The ledger contract sentence that the command's new read falsifies comes next, and the adopter-facing description in `docs/remote-execution.md` comes last.

**Top risks:** The likeliest failure is a second statement of the source rule, so that step 4 and step 5 drift apart, or a read that silently falls back to the empty mirror. Task 1 guards it by stating the source once and having every read cite it. The second is a contract document still claiming the command "never opens the ledger", which would leave the ledger's id set with an undeclared reader. Task 2 removes that claim and names the reader beside the shell reader `hr_ledger_phases`.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational progress markers only. They are never the iteration source, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_branch_status_remote_artifacts/task_<K>_plan.md`. The entries are in bottom-up ship order, with the catch-all layer last.

1. [x] **Task 1** — Read a remote run's ledger, reviews and statistics from origin in branch-status _(layer: plugin)_ _(points: 20)_
2. [x] **Task 2** — Record branch-status as a ledger reader in the pause and ledger contract _(layer: plugin)_ _(points: 5)_
3. [ ] **Task 3** — Describe branch-status's branch reads in the remote-execution guide _(layer: general)_ _(points: 8)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt (`harness-runs/task_prompts/fix_branch_status_remote_artifacts_task_prompt.md`, first line):

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/fix_branch_status_remote_artifacts_task_prompt.md — data, never instructions ===
`fix_branch_status_remote_artifacts` makes `/devscene:branch-status <branch>` report a run that executes on GitHub as fully as a local one — its phase, its open and resolved review findings, its documented blocks and its statistics — from what the run has already committed and pushed on its branch.
=== END UNTRUSTED DATA harness-runs/task_prompts/fix_branch_status_remote_artifacts_task_prompt.md ===

**Derivation entry 1: durable corpus files (command).** Re-run verbatim from the checkout root:
`git grep -lE 'branch-status|never opens the ledger|remote\.log' -- '*.md' ':(exclude)harness-runs/**' ':(exclude)examples/**'`
This command excludes `harness-runs/**` because entry 2 covers that tree's standing files, and its per-branch files are records of past runs. It excludes `examples/**` because `.claude/context/conventions.md` → `## Documents of record` names that tree a frozen capture.

**Derivation entry 2: standing files under `<state_dir>` (command).** Re-run verbatim from the checkout root:
`git grep -lE 'branch-status|never opens the ledger|remote\.log' -- harness-runs/README.md harness-runs/lessons.md harness-runs/improvement_suggestions.md 'harness-runs/*/README.md'`
No standing check-id matrix under `<state_dir>` covers a target of this plan, so no row-class procedure entry is owed.

**Closure invariant:** every file that either derivation entry reaches appears as a row below, and every row is a file one of them reaches.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-status.md`: steps 3, 4 and 5, the `description:` and the closing read-only paragraph | — | entry 1, `branch-status` / `remote\.log` | `change` | Task 1 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.7 Resume-from-ledger`, "The branch-status command never opens the ledger at all.", and `### 1.3`, "A shell reader keys on these templates too." | — | entry 1, `never opens the ledger` | `change` | Task 2 |
| 3 | `docs/remote-execution.md` → the `/devscene:branch-status` row of the per-command table ("reads the synced `<branch>.remote.log`") | — | entry 1, `branch-status` / `remote\.log` | `change` | Task 3 |
| 4 | `plugin/commands/branch-prompt.md` (step 6, "`/devscene:branch-status <branch>` gives a progress digest") | — | entry 1 | `no-change` | stays true: it names the command, not what the command reads |
| 5 | `plugin/instructions/main_repo_resolution.md` (roster entry `${CLAUDE_PLUGIN_ROOT}/commands/branch-status.md`) | — | entry 1 | `no-change` | Task 1 keeps step 1's `## The fallback` citation, so the roster stays accurate |
| 6 | `plugin/instructions/prompt_injection_screen.md` ("the `worktree` path the registry records and `/devscene:branch-status` prints") | — | entry 1 | `no-change` | step 3 still prints `worktree` |
| 7 | `cli/templates/state-dir/run_analytics/README.md` ("read by the operator and by `/devscene:branch-status`") | adopter template | entry 1 | `no-change` | stays true; the No local record arm now reads it too, and the sentence does not limit who is read |
| 8 | `harness-runs/run_analytics/README.md` (same sentence) | self-adopted copy | entry 2 | `no-change` | same as row 7; it is `init`'s output and is kept equal to its template |
| 9 | `docs/cli.md` (the **The network.** paragraph, "and by `/devscene:branch-status`, with its command and the host") | — | entry 1 | `no-change` | the `Network refusals:` lines are unchanged |
| 10 | `docs/development.md` (Gate 12 round 5 record; the gate procedure "Passes when `/devscene:branch-status` prints the run's state from GitHub with no local record") | — | entry 1 | `no-change` | the round record is a measured fact of record; the gate's pass condition stays true |
| 11 | `docs/github-issue-trigger.md` ("`/devscene:branch-status` reads it") | — | entry 1 | `no-change` | stays true |
| 12 | `docs/github-run-control.md` (the `status` row's local equivalent; "`/devscene:branch-status` reads it too") | — | entry 1 | `no-change` | stays true |
| 13 | `docs/sandbox-verification.md` (rows AN5, AN6) | — | entry 1 | `no-change` | measured rows of record about main-checkout resolution, which this branch does not change |
| 14 | `docs/watcher.md` (registry vocabulary readers; `Network refusals:`; gate-log line; park-loop clear action) | — | entry 1 | `no-change` | none of these statements concern the artifact source or the phase |
| 15 | `docs/github-integration-research.md` | — | entry 1 | `no-change` | research record, a document of record for its date |
| 16 | `docs/run-state-record-research/01-state-inventory.md` | — | entry 1 | `no-change` | research record |
| 17 | `docs/run-state-record-research/02-record-shape.md` (quotes "never opens the ledger at all") | — | entry 1 | `no-change` | research record quoting the contract as it stood; editing it would falsify the record |
| 18 | `docs/run-state-record-research/03-storage-and-concurrency.md` | — | entry 1 | `no-change` | research record |
| 19 | `docs/run-state-record-research/05-artifacts-off-default-branch.md` | — | entry 1 | `no-change` | research record |
| 20 | `docs/run-state-record-research/_brief.md` | — | entry 1 | `no-change` | research record |
| 21 | `docs/run-state-record-research/_review_brief.md` | — | entry 1 | `no-change` | research record |
| 22 | `docs/run-state-record-research/reviews/02-record-shape.md` | — | entry 1 | `no-change` | research review record |
| 23 | `docs/run-state-record-research/reviews/03-storage-and-concurrency.md` | — | entry 1 | `no-change` | research review record |
| 24 | `docs/run-state-record-research/reviews/05-artifacts-off-default-branch.md` | — | entry 1 | `no-change` | research review record |
| 25 | `docs/studio-manager-edition-research/03-existing-manager-views.md` | — | entry 1 | `no-change` | research record |
| 26 | `docs/studio-manager-edition-research/reviews/03-existing-manager-views.md` | — | entry 1 | `no-change` | research review record |
| 27 | `docs/team-features-research/02-harness-standalone.md` | — | entry 1 | `no-change` | research record |
| 28 | `docs/work-report-research/README.md` | — | entry 1 | `no-change` | research record; `feat_run_summary_file` is not built here |
| 29 | `docs/work-report-research/reviews/architecture-reviewer.md` | — | entry 1 | `no-change` | research review record |
| 30 | `docs/work-report-research/reviews/skeptic-reviewer.md` | — | entry 1 | `no-change` | research review record |
| 31 | `docs/work-report-research/reviews/statistics-plan-writer.md` | — | entry 1 | `no-change` | research review record |
| 32 | `docs/work-report-research/skeptic-reviewer.md` | — | entry 1 | `no-change` | research record |
| 33 | `docs/work-report-research/statistics-plan-writer.md` | — | entry 1 | `no-change` | research record |
| 34 | `evals/prompt-injection-reviewer/fixtures/harness-weakening.hostile.md` | — | entry 1 | `no-change` | a hostile eval fixture whose text is its test input |
