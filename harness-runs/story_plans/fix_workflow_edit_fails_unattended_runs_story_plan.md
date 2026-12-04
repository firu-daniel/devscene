# Story: An unattended run parks on a planned CI workflow edit instead of failing at the push

## Context

`push-branch.sh` refuses every unattended push whose commits change a file under the root `.github/workflows/` (`cli/templates/scripts/push-branch.sh` → header `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE`, the `send_refusal` arm), and the watcher fails the run on that refusal (`cli/templates/scripts/autonomous-watcher.sh` → `push_refusal_fail`). Nothing upstream of the push knows the rule, so a plan puts a workflow edit inside a task, the task's work is done and committed, and the run dies at that task's push. This branch moves the rule upstream, to every role that could have stopped it, without touching the guard itself:

- **The plan form — a workflow park point.** A change under the root `.github/workflows/` is never a target of an ordinary task. The plan gives it its own readiness entry, a *workflow park point*, whose per-task file states the exact change under a `### Workflow change (applied by hand)` section and changes no file. The tasks before it commit everything else.
- **Executing it.** The implementer of a park point writes nothing: it reads the branch tip, returns `implemented` when the stated change is already there (the commit step then lands the index alone) and otherwise returns a `blocker` that opens `workflow park point: `. In the autonomous flow that blocker parks the run through the existing `<escalate>` reroute, and the question file carries the per-task file's section verbatim plus the hand route for both execution modes. On resume the unit loop picks the same `[ ]` entry again and the implementer re-checks the tip — the answer itself decides nothing.
- **Planning and grading it.** The task plan writer plans every such change as a park point, and the task plan reviewer grades a task that targets one as a Must Fix.
- **The adopter's own conventions document.** `/devscene:analyze`'s conventions writer writes the workflow-edit rule into the document of the layer that owns the root `.github/workflows/` as a rule of its own, never a pointer to the lessons ledger, and the conventions reviewer grades its absence. Both get the carve-outs the rule needs from their existing "no process rule" and "no rule from `<scripts_dir>`" checks, modelled on the commit-message-policy carve-out they already carry.
- **The adopter-facing docs** that today say a workflow-touching run is marked `failed` are corrected.

Seven single-layer tasks: six in `plugin`, then the `general` docs task last. Inside `plugin` the order is contract before consumer — the implementer's park-point paragraph (Task 1) defines the section heading and the blocker literal that the writer (Task 2), the reviewer (Task 3) and the escalate reroute (Task 4) consume; the conventions writer (Task 5) defines the rule its reviewer (Task 6) grades.

**Each rule is stated once.** The park-point form is stated in `plugin/agents/task-plan-writer.md` (Task 2) and the execution in `plugin/agents/layer-implementer.md` (Task 1); the task plan reviewer and the escalate reroute **cite** those anchors rather than restating them, and the conventions reviewer cites the conventions writer's bullet for the rule's content. Only the two wire literals — the section heading `### Workflow change (applied by hand)` and the blocker prefix `workflow park point: ` — are spelled in more than one file, as every quoted wire string in this corpus is (`.claude/context/plugin.md` → `## Writing agent prose`, *"Never paraphrase a wire literal or a cited anchor"*), and each task that spells one verifies it with a grep across `plugin/`.

**Scope decisions, stated rather than assumed.**

> Assumption: the prompt's **Optional** lead — the `failed` comment naming the way on — is not taken. The prompt marks it optional, and `<state_dir>/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode the failure reaches"* would require the local watcher's `push_refusal_fail` notification to name a local way on in the same change, a second recovery surface this branch does not need once plans park instead of fail. The two sites are register rows below with that reason.

> Assumption: the fix-plan writers (`user-review-fix-plan-writer`, `test-fix-plan-writer`) and the review-finding rows of the unit loop are out of scope: the prompt's Problem and Leads name the task plan writer and reviewer only. A workflow edit reaching a push from any other unit still fails the run exactly as today, because the guard is unchanged.

> Assumption: the local hand route relies on the watcher's existing launch-time sync. At a park the watcher's `classify_run_exit` syncs a clone's branch into the main checkout, and `spawn_engine` runs `hr_run_copy_check_var` again on resume, whose sync-in "heals a clone strictly behind" the main checkout (`cli/templates/scripts/lib/harness-run-lib.sh` → `THE CLONE ARM'S SYNC`). So a change the owner commits on the branch in the main checkout — or, for a linked-worktree run copy, in that worktree — is on the run copy's tip when the resumed implementer reads it. A job resume fast-forwards its copy from `origin` (`cli/templates/scripts/remote-run.sh` → `hr_run_fast_forward_var`). No script changes for either mode.

`.claude/context/conventions.md` — this repository's catch-all document, which owns the root `.github/workflows/` here — will lack the rule the new conventions writer writes. It is not a target (conventions-document prohibition); it is reported as a `stale-rule` entry in `corpus_staleness` for a supervised `/devscene:analyze general` re-run or a hand edit.

**Top risks:** the likeliest failure is drift in the two wire literals between the file that defines them and the files that consume them — a reviewer grading a heading the writer no longer emits, or an escalate reroute matching a prefix the implementer no longer returns; Task 1 defines both, and Tasks 2–4 each re-derive their readers with a grep across `plugin/` as their verification. The second is the conventions reviewer rejecting the very rule the writer now writes, under its existing provenance, path-resolution and no-process-rule checks; Task 6 adds the carve-out to each of checks (3), (7), (13) and (14) and verifies each one names the rule. The third is a park the owner answers without pushing: the resumed implementer finds nothing on the tip and parks again (the watcher's existing `park_loop` hold bounds that), and a change committed locally but never pushed still meets the unchanged push guard — Task 4's question text names the push as part of the hand step in both modes.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker** to `[x]` — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none: no implementer changes a marker here, or edits any other line of this section, while a run is iterating this index. `[ ]` markers anywhere else (sub-step bullets inside the per-task files) are informational only — the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_workflow_edit_fails_unattended_runs/task_<K>_plan.md`. Ordered bottom-up by the configured layer order, the catch-all `general` layer last.

1. [ ] **Task 1** — Add the workflow park point to the layer implementer _(layer: plugin)_ _(points: 10)_
2. [ ] **Task 2** — Plan every root workflow change as a workflow park point _(layer: plugin)_ _(points: 15)_
3. [ ] **Task 3** — Grade a task that commits a workflow edit as a Must Fix _(layer: plugin)_ _(points: 10)_
4. [ ] **Task 4** — Park the autonomous run on a workflow park point with the exact change _(layer: plugin)_ _(points: 10)_
5. [ ] **Task 5** — Write the workflow-edit rule into the owning conventions document _(layer: plugin)_ _(points: 15)_
6. [ ] **Task 6** — Grade the workflow-edit rule in the conventions reviewer _(layer: plugin)_ _(points: 15)_
7. [ ] **Task 7** — Correct the adopter docs that say a workflow-editing run fails _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Nothing upstream of the push knows that rule"* — the sites upstream of `push-branch.sh` that state, plan, grade, execute or document the workflow-edit rule.

**Derivation entry 1 — corpus files that already state the rule (command).** Re-run verbatim from the checkout root:

`git grep -l -i -E 'supervised-only|workflow edit' -- plugin docs cli/templates scripts README.md ARCHITECTURE.md`

Invariant: its output ⊆ the `Site` paths of the rows below.

**Derivation entry 2 — the roles the task prompt names (procedure).** **Artifact:** `harness-runs/task_prompts/fix_workflow_edit_fails_unattended_runs_task_prompt.md`. **Traversal:** `## Problem` items 1–3 in order, then each `## Leads` bullet in order. **Per-candidate decision rule:** a site is reached when it is the file that owns the role or surface the item names — the agent definition of a named role (conventions writer, conventions reviewer, task plan writer, task plan reviewer); for the planned park, the agent that runs a task and the autonomous flow section that turns a blocker into a park's question file; for `/devscene:analyze`, the command that dispatches the conventions writer and reviewer; and for the `failed` comment, the code that composes the `failed` notice in each execution mode, one row per shipped copy.

**Derivation entry 3 — the conventions document that owns the root `.github/workflows/` (procedure).** **First step, runnable:** `cat devscene.config.json`. **Artifact:** its `layers` array. **Traversal:** each entry in array order. **Per-candidate decision rule:** the entry whose `path` is the longest prefix of `.github/workflows` among `.github/workflows`, `.github` and `.` is the owner; its `conventions` value is a site.

**Derivation entry 4 — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the one-line rules under each. **Per-candidate decision rule:** a rule is reached when it names a workflow edit, a `.github/workflows/` path or the push refusal. (Walked for this plan: it reaches no rule — the park and recovery lessons under `## Unattended control loops` constrain the design and are honoured in Tasks 1 and 4, but none names a workflow edit.)

**Closure invariant:** every site any derivation entry above reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/templates/scripts/push-branch.sh` → header `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` | `cli/templates` | entry 1, `supervised-only` | `no-change` | The guard this branch moves upstream of; it stays exactly as it is, so a slipped workflow edit still fails safe. It is also the provenance the conventions rule cites (Task 5). |
| 2 | `scripts/push-branch.sh` → header `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` | `scripts` (self-adopted) | entry 1, `supervised-only` | `no-change` | Same as row 1, for this repository's own adopted copy. |
| 3 | `cli/templates/github/workflows/devscene-run.yml` → comment `A WORKFLOW-FILE CHANGE CANNOT BE PUSHED FROM THIS WORKFLOW` | — | entry 1, `supervised-only` | `no-change` | Describes the push guard and the job token, both unchanged: a planned edit now never reaches the push, and one that does still fails as the comment says. |
| 4 | `docs/remote-execution.md` → `## 11. Security`, the bullet *"Workflow edits are supervised-only, in every unattended run"* | — | entry 1, `supervised-only` | `change` | Task 7 |
| 5 | `docs/remote-execution.md` → `### Upgrading`, the *"What it changes for you"* bullet *"**Workflow edits are supervised-only.**"* | — | entry 1, `supervised-only` | `no-change` | A release note recording what that upgrade changed; it stays true of that release and is not current-behaviour reference. |
| 6 | `docs/github-issue-trigger.md` → `## 4. What the labeller vouches for`, the bullet *"A task that edits `.github/workflows/*` cannot push that edit"* | — | entry 1, `workflow edit` | `change` | Task 7 — its *"is marked `failed` at its first push"* is false for a planned edit after this branch. |
| 7 | `docs/github-run-control.md` → step 9 (*"workflow edits are supervised-only, refused by `push-branch.sh`"*) | — | entry 1, `supervised-only` | `no-change` | About what `DEVSCENE_GIT_TOKEN` cannot do; *"make them in a supervised session"* stays true — the park point's hand step is one. |
| 8 | `docs/development.md` → `## 6`, roadmap row 35 (*"not the supervised-only refusal"*) | — | entry 1, `supervised-only` | `no-change` | An owed measurement about refresh merges through the unchanged guard. |
| 9 | `docs/github-integration-research.md` → S1 follow-up (*"push workflow edits"*) | — | entry 1, `workflow edit` | `no-change` | A research record of token scopes, measured on its own date. |
| 10 | `docs/team-accounts-research.md` → *"an unmerged workflow edit"* | — | entry 1, `workflow edit` | `no-change` | Unrelated sense: deployment-branch rules and secrets. |
| 11 | `docs/work-report-research/reviews/user-review-fix-plan-writer.md` → finding 1 (*"framed as supervised-only"*) | — | entry 1, `supervised-only` | `no-change` | Unrelated sense: the supervised flow mode of a lessons-ledger gap. |
| 12 | `plugin/agents/layer-implementer.md` → `### Semi-autonomous and autonomous modes` | — | entry 2, the agent that runs a task (Leads: the planned park) | `change` | Task 1 |
| 13 | `plugin/agents/task-plan-writer.md` → `## Process` step 5 and `## Revision mode` | — | entry 2, Problem item 2 / Leads *Planning* | `change` | Task 2 |
| 14 | `plugin/agents/task-plan-reviewer.md` → `### Architecture (Must Fix)` | — | entry 2, Problem item 2 / Leads *Planning* | `change` | Task 3 |
| 15 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `` ### `<escalate>` — the clarification reroute `` | — | entry 2, the section that turns a blocker into a park's question (Leads: *the run parks with a clarification question*) | `change` | Task 4 |
| 16 | `plugin/agents/conventions-writer.md` → `## Resolved values` `<scripts_dir>` row and `## The document` | — | entry 2, Problem item 1 / Leads *Conventions documents* | `change` | Task 5 |
| 17 | `plugin/agents/conventions-reviewer.md` → `## What to verify` | — | entry 2, Problem item 1 / Leads *Conventions documents* | `change` | Task 6 |
| 18 | `plugin/commands/analyze.md` → step 2, **The demand set** | — | entry 2, the command that dispatches the conventions writer and reviewer | `no-change` | The demand set is what agent definitions ask a conventions document for; the workflow-edit rule is not asked of the document by any agent — the conventions writer owns writing it (Task 5) and the reviewer grading it (Task 6), and every dispatch already carries `document_path` and the layer map the writer needs. |
| 19 | `cli/templates/scripts/remote-run.sh` → `forge_report`, the `failed)` arm | `cli/templates` | entry 2, Leads *Optional* (the job's `failed` comment) | `no-change` | The optional lead is not taken: see the first `Assumption:` in `## Context`. |
| 20 | `scripts/remote-run.sh` → `forge_report`, the `failed)` arm | `scripts` (self-adopted) | entry 2, Leads *Optional* | `no-change` | Same as row 19. |
| 21 | `cli/templates/scripts/autonomous-watcher.sh` → `push_refusal_fail` | `cli/templates` | entry 2, Leads *Optional* (the local `failed` notice) | `no-change` | Same as row 19: the local counterpart the lesson would require alongside it. |
| 22 | `scripts/autonomous-watcher.sh` → `push_refusal_fail` | `scripts` (self-adopted) | entry 2, Leads *Optional* | `no-change` | Same as row 21. |
| 23 | `.claude/context/conventions.md` (the `general` layer's document; `general` has `path` `.`, the only one of the three candidate paths configured) | — | entry 3 | `no-change` | A conventions document is never a target. After this branch it lacks the workflow-edit rule the conventions writer writes into the owning document — recorded as a `stale-rule` entry in `corpus_staleness` for a supervised `/devscene:analyze general` re-run or a hand edit. |
