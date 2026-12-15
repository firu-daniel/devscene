### Task 11 — Add the run reports instruction module and record reports in the planning fork and the core

**Goal:** When an engine session, not the run driver, receives a plan writer's return, or a `branch-reviewer` or `skeptic-reviewer` return carrying `corpus_staleness`, it records that return in the committed run reports record through `run-summary.sh report`. State that procedure once, in a new shared instruction module. Wire it into the autonomous planning fork. Tell the mode-free core that a reviewer's `corpus_staleness` never parks and belongs to the Done summary.

**Depends on:**

- **Task 2.** `branch-reviewer` (`returned`) and `skeptic-reviewer` (`PASS` / `FAIL`) declare an optional `corpus_staleness` return field, an array of strings, each entry opening with `stale-rule` or `undescribed-layer`. A plugin file may cite `` `branch-reviewer.corpus_staleness` `` only because Task 2 declared that field.
- **Task 1.** `commit-on-branch.sh --artifact run-reports` commits only `<state_dir>/run_summaries/<branch>_reports.json`, subject `chore: Record run reports for <branch>`, and exits 3 when unchanged.
- **Task 10.** It ships `<scripts_dir>/run-summary.sh`, whose `report` verb is exactly `bash <scripts_dir>/run-summary.sh report <branch> <agent> <state_dir>/scratch/<file>.json`.
  - `<agent>` is one of `task-plan-writer`, `branch-reviewer` and `skeptic-reviewer`.
  - The file holds the agent's return **object**: the JSON object of its return block, not the `Agent` result frame.
  - Exit `0` prints `recorded: <agent> <n>`. Exit `1` is a refusal and `2` a fault, each with one `run-summary: <cause>` line on stderr.
  - The script scrubs machine paths itself.
- **Task 9.** It made the command record an absent `corpus_staleness` as an empty list, which the summary reads as "none reported". A recorded return with no field is therefore meaningful for the plan writer.

**Where this layer stops.** This task states the recording procedure and wires the planning side and the core. The autonomous **task** fork's own wiring is Task 12's: its record step after the Phase B and C2 returns, its Done summary and its commit-point list. Task 12 cites this module's `## Recording a report` heading, so carry that heading text exactly. The driver path records in Python (Task 5), and no session runs this procedure there.

### Targets

- `plugin/instructions/run_reports.md` (new)
- `plugin/instructions/task_plan_writing_instructions_autonomous.md` (new override section)
- `plugin/instructions/plan_orchestration_instructions_core.md` → `### B.1 Generate the review plan`, `### C2.1 Generate the skeptic review`, and `### D.2 Done summary`'s Corpus staleness bullet
- `plugin/instructions/README.md` (its enumeration of what the directory holds)
- `plugin/instructions/agent_return_contract.md` → `## Who may cite this` (one roster entry)
- `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` (one roster entry and the roster sentence's count)

**Why the two rosters are this task's.** The new module cites `agent_return_contract.md` and carries the `<MAIN_REPO>` resolution clause of `main_repo_resolution.md`. Both modules keep a closed `## Who may cite this` roster, and a tree guard over `plugin/**/*.md` holds each roster equal to the files that cite it:

- `cli/test/agent-return-schemas.test.mjs` fails with `<file> names the module but is not on its roster` when a citer is missing.
- `cli/test/main-repo-resolution-corpus.test.mjs` builds its expected carrier set from `main_repo_resolution.md`'s roster (`readRoster`, which reads only the `` - `${CLAUDE_PLUGIN_ROOT}/…` `` entries). Case `main-repo-resolution-clause` requires each roster member to carry the resolution clause exactly once. Case `main-repo-resolved-values-row` requires each member not in its `EXEMPT` map to carry the row it calls `MAIN_REPO_ROW` byte for byte. `run_reports.md` is not exempt, so it carries that row.

The unit that adds a citation adds its roster entry, so both roster edits land in this task.

**Work:**

- [ ] **The module.** Create `plugin/instructions/run_reports.md`: an instruction file opening on `# Run reports`, with no frontmatter. It holds:
  - **`## Resolved values`** — a three-column `| Token | Class | How to resolve it |` table for `<state_dir>`, `<scripts_dir>`, `<repo_root>` and `<MAIN_REPO>`. Copy the `<MAIN_REPO>` row byte for byte from `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Resolved values` (its line opening `` | `<MAIN_REPO>` | derived at runtime | ``), literal-spelling sentence *"Spell it as a literal absolute path in the command, never through a substitution or a variable."* included. That line is the `MAIN_REPO_ROW` `main-repo-resolution-corpus.test.mjs` requires of every carrier. Spell the resolution clause nowhere else in the file: the guard counts it, and expects one. State that `<branch>` and `<agent>` are bound at the point of use.
  - **`## Who may cite this`** — the roster of the documents that point at this module, as `` - `${CLAUDE_PLUGIN_ROOT}/…` `` lines: today `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md`. Close it with the sentence that a citer points here and never restates the steps, and that a new citer joins this list.
  - **`## Recording a report`** — direct instructions:
    1. **Which returns.** Every `task-plan-writer` return whose `outcome` is `returned`, with or without the field. Every `branch-reviewer` return whose `outcome` is `returned`, and every `skeptic-reviewer` return whose `outcome` is `PASS` or `FAIL`, that carries `corpus_staleness`.
    2. **The file.** Write the return object, as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` reads it, verbatim with the file tool to `<repo_root>/<state_dir>/scratch/run-report-<agent>.json`, replacing any earlier file of that name.
    3. **The report.** Run `bash <scripts_dir>/run-summary.sh report <branch> <agent> <state_dir>/scratch/run-report-<agent>.json` as one plain foreground command, every value literal.
    4. **The commit.** On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-reports --push` once, alone, with `<MAIN_REPO>` and `<repo_root>` spelled as literal absolute paths and no `$` anywhere.
    5. **Best-effort, never a gate.** A non-zero exit from either call is logged with its stderr or `error:` line and the flow continues. Exit `3` is normal. A record left uncommitted by a refusal is carried by the next `run-reports` commit.
    6. **What it never does.** Never a question, never a finding: a reported entry changes no route and parks nothing.
- [ ] **The planning fork.** In `task_plan_writing_instructions_autonomous.md`, add `## Override 7 — record the plan writer's report`, before `## Clarification channel — file format (canonical, single source of truth)`.
  - Scope: the session-run planning path only. Under script-driven planning the run driver records the return, and no session runs this loop.
  - After each `task-plan-writer` return with `outcome` `returned` (core `### 1. Spawn task-plan-writer`), apply `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` → `## Recording a report` with `<agent>` = `task-plan-writer`, before the walker is told the outcome.
  - Add one line to its `## What this file does NOT redefine` if that list names the core's Loop step 1.
- [ ] **The core.** Keep it mode-free: no script path, no fork name.
  - In `### B.1` (and so B.2's re-dispatch reading) and `### C2.1`, add one bullet each to the return-reading list: `` `branch-reviewer.corpus_staleness` `` / `` `skeptic-reviewer.corpus_staleness` `` is optional, absent meaning none. It never parks and never routes: `## Review questions — every one parks` does not act on it. Hold its entries for `### D.2`'s Corpus staleness bullet. Where the fork records reports, its own step records them.
  - Extend `### D.2 Done summary`'s Corpus staleness bullet to name the reviewers' entries too, each labelled with its reporter, after the plan writer's state. Keep its existing "none reported" versus "not reported in this session" distinction for the plan writer, word for word where it stands.
- [ ] **The README and the two rosters.**
  - In `plugin/instructions/README.md`'s enumeration, name the run reports module with the shared modules it lists, in that paragraph's own style.
  - `agent_return_contract.md` → `## Who may cite this`: append `` - `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` `` as the last `- ` line of the list, before the closing sentence. The list keeps no sort order, and the sentence states no count.
  - `main_repo_resolution.md` → `## Who may cite this`: insert `` - `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` `` among the `${CLAUDE_PLUGIN_ROOT}/instructions/…` entries in their alphabetical order, between `plan_orchestration_instructions_semi_autonomous.md` and `task_plan_writing_instructions_autonomous.md`. Raise the closing sentence's count by one: today it reads *"no document beyond these 28 points at `## The fallback`"*, so it becomes 29. Count the roster's `- ` lines after the edit and write that number.

**Verification:**

- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them. Among them are the checks of `` `<agent>.<field>` `` citations and of `commit-on-branch.sh` call forms, and the two roster guards named above: `agent-return-schemas.test.mjs`'s roster test and `main-repo-resolution-corpus.test.mjs`'s `main-repo-resolution-clause` and `main-repo-resolved-values-row` cases. Those guards are point 7's run, not tests this task creates or edits.
- `grep -h '^| `<MAIN_REPO>`' plugin/instructions/run_reports.md plugin/instructions/plan_orchestration_instructions_autonomous.md` prints one line per file, and the lines are identical.
- `grep -rln "instructions/run_reports.md" plugin` lists only documents on the module's own roster, plus the module itself. Task 12 and Task 13 add citers that the roster already names or that they add to it.
- `grep -n "^## Recording a report$" plugin/instructions/run_reports.md` finds the heading.
- `head -1 plugin/instructions/run_reports.md` prints `# Run reports`, with no frontmatter fence before it.

**Deviations from plan:**

- `grep -rln "instructions/run_reports.md" plugin` lists `task_plan_writing_instructions_autonomous.md` (on the roster) plus `agent_return_contract.md` and `main_repo_resolution.md`, whose roster entries this task adds and which name the path for that reason; the module itself is not listed, because it never spells its own path. `plan_orchestration_instructions_autonomous.md` is on the roster ahead of Task 12's citation, as the plan asks. The roster tests of `agent-return-schemas.test.mjs` and `main-repo-resolution-corpus.test.mjs` both pass.
- The planning fork's `## What this file does NOT redefine` names `## Loop` steps 1–5, so the one line was added to that bullet as an "Unchanged, **except** Override 7 …" sentence, the form its Safety-contract bullet already uses. The fork's opening paragraph, which enumerates the overrides (3)–(6), now also names Override 7, so that list stays complete.
- Override 7 cites the core's `## Loop` step 1 rather than the plan's `### 1. Spawn task-plan-writer`; that heading is spelled ``### 1. Spawn `task-plan-writer` `` in the core, and this fork already cites the step as `## Loop` step 1.
