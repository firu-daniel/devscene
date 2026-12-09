### Task 3 — Ledger contract and the two planning forks: the headless-run clause replaces the remote-job clause

**Goal:** Make the flow-progress ledger contract and the two autonomous planning forks describe the execution-environment exclusion as what it now is. It is the launch prompt's **headless-run clause**, carried by every run the watcher launches, locally or in a GitHub Actions job, and never by a session started from a terminal. Today they describe a remote-job clause that a local run never gets. The `[-]` mechanics do not change. `remote-skipped: qa` still reaches `E` and `R4` only, never `P2`, so a later QA run from a terminal has its UI-test plan.

**Depends on:** Task 1. That task gives every watcher launch with `phases.qa` `true` and the `task` or `user_review` engine this clause, beginning:
`This run is a headless launch by the watcher, locally or in a GitHub Actions job, whose session runs under the sandboxed autonomous profile, where the interactive-test phase cannot drive a browser: record it on the ledger's remote-skipped line, treat Phase E (task engine) and Phase QA / R4 (user-review engine) as skipped for this run, …`
Under script-driven planning it also passes the run driver `--remote-skipped qa`. This file's prose names that clause; it does not quote it.

**The wires stay byte-identical.** Do not rename the `remote-skipped:` line, the id `qa`, the `## Run mode` heading or any `### 1.x` heading. The flow host's writer and readers, §1.8, both forks' Override K and the core's `### D.2 Done summary` arms key on them. Only the prose around them changes.

**Where this layer stops.** The Done-summary wording for the skip is **Task 4**'s (Override K in both orchestration forks). **Task 5** mirrors the task-engine template line below into `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md`. The flow host's suite holds that file byte-equal to this file's task-engine fenced block, so the replacement line here must be exactly the one given, character for character. Until Task 5 lands, the flow host's `tests/test_ledger_creation.py` disagrees with this file. That is expected and is Task 5's to close.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md` — `### 1.3` both templates and its provenance paragraphs; `### 1.4` both creation paragraphs.
- `plugin/instructions/task_plan_writing_instructions_autonomous.md` — **Record the phase lines in that same write.**
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` — the **create** and **re-seed** bullets.

**Work:**

- [ ] **`autonomous_pause_and_ledger.md` → `### 1.3 Templates`, both fenced blocks.** In the task-engine block and the user-review-engine block, replace the `- remote-skipped:` line with exactly:
  `` - remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal) ``
  (The outer double backticks are this plan's quoting only. The line starts at `- remote-skipped:`, keeps the three spaces before `(` and keeps every inner backtick.)
- [ ] **`autonomous_pause_and_ledger.md` → the `[-]` marker's provenances, the switch-to-entry list and **Keep the three provenances apart.**** Make these replacements:
  - "which the launch prompt's remote-job clause states" becomes "which the launch prompt's headless-run clause states — every run the watcher launches, locally or in a GitHub Actions job, runs under the sandboxed autonomous profile, where the phase cannot drive a browser".
  - In item 3, "the UI-test plan is what the later local QA run executes, so in a remote job the `P2` loop still runs" becomes "the UI-test plan is what a later QA run from a terminal executes, so in a headless run the `P2` loop still runs".
  - "a **remote-job exclusion**" becomes "a **headless-run exclusion**", and "The remote-job exclusion's disclosure" becomes "The headless-run exclusion's disclosure".
  - "only a fresh user-review round launched locally, or a local QA-testing run of the branch, runs the phase" becomes "only a fresh user-review round started from a terminal, or a QA-testing run of the branch from a terminal, runs the phase".
  - "a local route to close the gap" becomes "a route, from a terminal session, to close the gap".
- [ ] **`autonomous_pause_and_ledger.md` → `### 1.4 Creation`.** In the task-engine paragraph and the user-review paragraph, each "launch prompt's remote-job clause" becomes "launch prompt's headless-run clause". "a round run locally after a remote one is not excluded" becomes "a round started from a terminal after a headless one is not excluded".
- [ ] **The two planning forks.** In `task_plan_writing_instructions_autonomous.md` → **Record the phase lines in that same write.**, "the launch prompt's remote-job clause excludes it" becomes "the launch prompt's headless-run clause excludes it". In `user_review_fix_plan_writing_instructions_autonomous.md`, the **create** bullet's "this round's launch prompt's remote-job clause" becomes "this round's launch prompt's headless-run clause". The **re-seed** bullet's "a round run locally after a remote one is not excluded" becomes "a round started from a terminal after a headless one is not excluded". Leave each fork's "It fires identically in a local run and in a remote job" / "It runs identically in a local run and in a remote job" sentence alone: it is about the planning commit, not QA.

**Verification:**

- `git grep -n -E 'remote-job|later local QA run|in a remote job the .P2.|launched locally, or a local|round run locally after a remote' -- plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` prints nothing.
- `grep -n -F "(from the launch prompt's headless-run clause, read at this write;" plugin/instructions/autonomous_pause_and_ledger.md` matches the `- remote-skipped:` line of each `### 1.3` fenced template and no other line.
- `grep -n 'remote-skipped' plugin/instructions/autonomous_pause_and_ledger.md` still lists the line in both templates, §1.3 item 3, the `## Run mode` block paragraph and both §1.4 paragraphs. The wire spelling survives everywhere.
- `bash scripts/typecheck.sh` runs clean, or every failure it reports lies outside this task's files.
