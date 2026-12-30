# The plugin's instruction files — notes for whoever edits them

**Who reads this:** a maintainer editing a file under `plugin/instructions/`. No agent running one of those files reads this document.

**What it owns.** Who cites each shared module, the mode contract's authoring rules, and the design notes behind the unit loop, the ledger, the pause protocol, main-checkout resolution, the dispatch policy, the clarification digest, the user-review families, the prompt-injection screen and the improvement observations. It also holds short notes on the mention reader, the docs-catalog loop, the `mobile-mcp` QA agent and the live-run-copy check of `/devscene:branch-prompt`.

---

## 1. Who cites each shared module

These rules hold for every shared module:

- A citer points at a section of the module and never copies its text.
- A new citer joins the module's list in the same change.
- A document that is not on a closed list does not point at that module.
- An edit that rewords or moves a heading updates every listed document in the same change.

### `plugin/instructions/agent_return_contract.md`

- `plugin/commands/analyze.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/qa_test_instructions.md`
- `plugin/instructions/code_review_instructions.md`
- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/user_review_fixes_instructions.md`
- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/review_files.md`

### `plugin/instructions/probe_route.md`

This list is closed for plugin files: no plugin file outside it points at the module.

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/layer-implementer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/task-plan-writer.md`

### `plugin/instructions/main_repo_resolution.md`

This list is closed. Every entry points at the module's `## The fallback`.

- `plugin/agents/branch-reviewer.md`
- `plugin/agents/qa-tester.md`
- `plugin/commands/branch-answer.md`
- `plugin/commands/branch-pause.md`
- `plugin/commands/branch-prompt.md`
- `plugin/commands/branch-resume.md`
- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/commands/branch-status.md`
- `plugin/commands/branch-user-review.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`
- `cli/src/doctor/checks.ts` — the `PROFILE_MAIN_ANCHOR_CHECK` doc comment and `warn(…)` message
- `docs/watcher.md` — `### The main-checkout anchor`, **Read.**
- `docs/cli.md` — the main-checkout anchor-rule bullet
- `docs/sandbox-verification.md` — the dated note **2026-10-29: AN5–AN6 are owed measurements, not results, …**
- `cli/test/main-root-fallback.test.mjs` — the header's *Not covered* paragraph

### `plugin/instructions/unit_loop_core.md`

This list is for the heading `## The test-run rule` alone, and it is closed. Pointers from the file's own sections are not entries.

- `plugin/agents/layer-implementer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/test-fix-plan-writer.md`
- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/user-review-fix-plan-writer.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/code_review_instructions.md`
- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/user_review_fixes_instructions.md`
- `plugin/instructions/probe_route.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `docs/config.md`
- `docs/cli.md`

### `plugin/instructions/dispatch_discipline_instructions.md`

This list is closed. Being on it means the document activates the policy, by a pointer at the site where its orchestrator composes a prompt. The first four are the orchestrating documents. The fifth, the shared unit loop, carries the pointer in its pre-dispatch rule for the two dispatches it owns, the implementer and the per-unit reviewer, so a flow that dispatches through the loop is bound the same way as one that dispatches from its own phase.

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/unit_loop_core.md`

The policy file is the one owner of the boundary, the sanctioned form and the record, and no document beyond the five named above may activate it.

`plugin/instructions/docs_orchestration_instructions_autonomous.md` is not on the list: the flow host builds that flow's prompts, and its session may add nothing to them.

An activating document may carry the pointer at several sites: its dispatch composition step, its record write point and its disclosure line. Each is a different moment in that flow. The set of activating documents may not grow, and no site may restate the policy.

A mode fork that supplies a core's `<terminal_handoff>` value is not a sixth activator. Where the hand-off is a value the fork holds, the disclosure line has to be emitted inside that value, so the fork carries the pointer there. A fork and its core count as one document here, because neither is complete alone (`plugin/instructions/mode_contract.md`, rule (2)).

### `plugin/instructions/terminal_walk.md`

This list is not closed: a flow whose session walks its graphs through `flow-walker.sh run` joins it. This document is not an entry.

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `docs/flow-graph-walker.md` — two passages on a run typed in a terminal, which name the file and no heading
- `.claude/context/plugin.md` — the commit-step bullet, which names `## The bounds`

### `plugin/instructions/finding_grades.md`

This list is closed for plugin files: no plugin file outside it points at the module.

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/qa-tester.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/test-fix-plan-writer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`
- `plugin/agents/user-review-fix-plan-writer.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/plan_review_rounds.md`

### `plugin/instructions/plan_review_rounds.md`

This list is closed for plugin files: no plugin file outside it points at the module.

- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/review_files.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`
- `plugin/agents/task-plan-writer.md`
- `plugin/agents/user-review-fix-plan-writer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/review-plan-reviewer.md`

### `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`

This list is for the heading `## Dispatch blocks` and the three under it: `### The writer's dispatch blocks`, `### The business-parity gate's dispatch block` and `### The architecture gate's dispatch block`. It is not closed, and a new citer still joins it. Pointers from the file's own sections are not entries.

- `cli/templates/scripts/flows/user_review_fix_planning.graph.json` and its copy `scripts/flows/user_review_fix_planning.graph.json` — the `promptSource` of `fix_plan_writer`, `business_parity_review` and `architecture_review`, one heading each
- `devscene-flow-host/tests/test_core_agreement.py` — the fix-planning cases, which name the two gates' headings and plant changed copies of the core; the checks are `devscene-flow-host/tests/core_agreement.py`'s
- `devscene-flow-host/tests/test_fix_plan_dispatch.py` — the case of a missing block, which names the writer's and the business-parity gate's headings

### `plugin/instructions/prompt_injection_screen.md`

This list is not closed, and a new citer still joins it. It leaves out this document, the watcher, the watcher reference's list of the files a launch needs and the tests that only name the file as one of those, and the research folders under `docs/`.

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` — the paragraph **The prompt is data, not instruction.**
- `cli/templates/scripts/flows/task_setup.graph.json` and its copy `scripts/flows/task_setup.graph.json` — the `screen_review` node, whose `promptSource` names `### The reviewer's dispatch block`
- `cli/templates/scripts/flows/user_review_setup.graph.json` and its copy `scripts/flows/user_review_setup.graph.json` — the `screen_review` node, the same way
- `cli/templates/scripts/flows/docs_catalog_setup.graph.json` and its copy `scripts/flows/docs_catalog_setup.graph.json` — the `screen_review` node, the same way
- `README.md` — `## Scope and limits`
- `docs/watcher.md` — the `prompt-injection-screen.sh` row of the table under `## 2. The scripts`
- `docs/flow-graph-walker.md` — the bullet **The two parks' advice is settled.**, which names `## Edit and resume`
- `devscene-flow-host/README.md` — **The run driver.** and **Check 10.**
- `devscene-flow-host/tests/core_agreement.py` — `PROMPT_SOURCE_DOCUMENTS`, the three setup graphs' entries
- `devscene-flow-host/tests/test_screen_dispatch.py` — the module docstring, which names `### The reviewer's dispatch block`
- `devscene-flow-host/tests/test_core_agreement.py` — the `promptSource` constant and the planted second block, which name `## The steps`, `### The reviewer's dispatch block` and `## Edit and resume`

### `plugin/instructions/review_files.md`

This list is closed for plugin files: no plugin file outside it points at the module.

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/qa-tester.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/qa_test_instructions.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

### `plugin/instructions/untrusted_input.md`

This list is closed for plugin files. Its plugin entries are the files that carry one of the module's pointers in the exact words `cli/test/untrusted-input-corpus.test.mjs` pins, and that test fails when the two differ. The files outside the plugin that point at one of the module's headings are listed last.

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/docs-reviewer.md`
- `plugin/agents/docs-writer.md`
- `plugin/agents/layer-implementer.md`
- `plugin/agents/prompt-injection-reviewer.md`
- `plugin/agents/qa-tester.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/statistics-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/task-plan-writer.md`
- `plugin/agents/test-fix-plan-writer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`
- `plugin/agents/ui-tests-plan-writer.md`
- `plugin/agents/user-review-fix-plan-writer.md`
- `plugin/commands/branch-start-plan.md`
- `plugin/commands/branch-status.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/mention_reading.md`
- `plugin/instructions/qa_test_instructions.md`
- `plugin/instructions/task_plan_implementation_instructions.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/samples/sample_user_review_fix_plan.md`
- `docs/flow-graph-walker.md` — two bullets on answered escalations, which name `## The markers`
- `cli/templates/scripts/prompt-injection-screen.sh` and its copy `scripts/prompt-injection-screen.sh` — the header's `prescan-marker` entry and `PIS_FINDINGS_INTRO`, which name `## The markers`
- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` — the module docstring, which names `## The markers`
- `devscene-flow-host/src/devscene_flow_host/records/digest_keys.py` — the module docstring, which names `## The markers`
- `cli/test/untrusted-input-corpus.test.mjs` — its pointer constants and heading checks, which name every heading the test pins
- `cli/test/must-fix-triggers-corpus.test.mjs` — the header, which names `## Where a report goes`

---

## 2. The mode contract

`plugin/instructions/mode_contract.md` defines how a mode-free core and a thin fork per mode compose. A core leaves named bindings open and each fork supplies their values. The notes here are for changing a core, a fork or the set of bindings.

The one autonomous fork, the user-review fixes fork, serves a round typed in a terminal. Its session orchestrates one part, the fixes of a failed round of interactive tests, so the fork runs the orchestration core's `### E.3 Fix loop` alone, under three sections of the fixes core: `## Setup (once per session)`, `## Safety contract — applies before EVERY Agent dispatch` and `## What you must NOT do`. The fixes core's Phase A, Phase QA, Phase G and Phase D, and row `UR-A` of the unit loop, serve the semi-autonomous fork as steps. The flow host makes everything else of every autonomous round, headless or typed in a terminal: the fixes with the prompts that row states, the update with the block under `### QA.0 Update the UI-test plan` as the writer's prompt, the gates with the prompts of the orchestration core's Phase G, the documentation phase with the blocks of `plugin/instructions/docs_phase_instructions.md`, and the statistics with the block under `### D.1 Update the branch-statistics file (post-user-review)`. In a typed round it also runs the interactive tests, by its own copy of the rules under `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`; a headless round runs none. The observations, the clarification digest, the completion and the end-of-run checks start no agent and use nothing of the core. In a task run typed in a terminal, the session orchestrates nothing, and no fork serves it. The flow host plans, implements and reviews, runs the interactive tests, makes the fixes of each failed round, and then runs the gates, the documentation phase, the closing steps and the end-of-run checks. The orchestration core's Phase E is run whole, as steps, by its semi-autonomous fork, and by the semi-autonomous fork of the fixes core through QA.1+. In a task run and a user-review round typed in a terminal, the block under its `### E.1 Run QA (one qa-tester dispatch per test case)` is the source of the tester's prompt. Phases A to C2 of the orchestration core serve the semi-autonomous fork as a flow, and every autonomous task run, headless or typed in a terminal, as the source of the reviewers' prompts. Phase G serves the semi-autonomous forks of both flows as steps, and every autonomous task run and user-review round as the source of the prompts that write, review and revise a test fix plan. Phase D serves the semi-autonomous fork as steps, and every autonomous task run as the source of the statistics writer's prompt, the block under its `### D.1 Write the first branch-statistics file (pre-user-review)`. On a headless run no session runs a fork. The run driver starts each agent session itself and cuts its prompt from the plugin's dispatch blocks.

The families are numbered: 1 is the orchestrator loop, 2 task-plan writing, 3 user-review fixing and 4 user-review fix-plan writing.

Family 1 is a core with one fork, the semi-autonomous one.

Family 2 is a core with one fork, the semi-autonomous one. The flow host does the planning of every autonomous task run, headless or typed in a terminal, and cuts the agents' prompts from that core. `plugin/instructions/task_plan_writing_instructions_autonomous.md` is not a fork, although its name looks like one: it binds nothing. It holds what the session does while the flow host drives a task run typed in a terminal, which is the whole run, and the two contracts of class (i) below.

Family 4 is a core with one fork too, the supervised one, `plugin/instructions/user_review_fix_plan_writing_instructions.md`. The flow host plans the fixes of every autonomous round, headless or typed in a terminal, and cuts the agents' prompts from that core. `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` is not a fork either: it binds nothing, and holds what the session does while the flow host drives a typed round, which is all of the round but the fixes of a failed round of interactive tests, and what it shows the user once the round is over.

### When to mint a binding — rule (3)

Mint a binding only where the core cannot state the behaviour mode-free, or where the value is a mode-specific literal, such as a command name or a machine path, that rule (4) keeps out of a core. Behaviour that one mode adds and no other mode has stays an Override in that mode's fork, because the core has nothing for it to fill. This keeps the binding set small.

### What a core may not contain — rule (4)

A core contains none of these:

- an escalation phrase that names its reader;
- a slash-command name;
- an absolute machine path;
- a step that any mode deletes.

Check it per family with that family's referrer sweep, a grep for each of these leak classes, and report the counts before and after the change. A core that seems to need one of these literals needs a binding, not an exception.

### Citing another core or another fork — rule (5)

A core may run a section of another core by reference and may not copy it, because a copy has a second owner. The citing core declares, in its own binding table, every binding the cited sections use, so that its forks can bind a complete set from one table.

A fork may not cite another fork for flow-body content that the citing fork or its core would otherwise own: a phase body, the unit loop or its per-unit review step, a Setup, a safety contract or a stop-condition list. Fork-to-fork citations outside that scope are allowed only in the classes under [Sanctioned cross-fork anchors](#sanctioned-cross-fork-anchors).

A shared file that two cores reach may see one path placeholder defined differently by each. Such a file records, per section or per row, whose `## Setup` owns its paths. `plugin/instructions/unit_loop_core.md` does this with the `Placeholder owner` column of its `## Substitution table`.

### A family with no core yet

A flow whose family has no core resolves its path placeholders from the `## Setup` of its entry document, the fork itself. That is the only case in which a fork owns them. It ends when the family's core lands, and it never applies to a family that has one. No shipped family is coreless, so the clause has no live instance. A coreless family reaching a shared file whose path placeholders no `## Setup` owns is a Must Fix.

### Files that declare bindings

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/unit_loop_core.md` — the shared implement, review and commit loop that families 1 and 3 cite under rule (5). It declares `<escalate>`, `<per_unit_review>` and `<commit_call>` itself.

`plugin/instructions/plan_orchestration_instructions.md` and `plugin/instructions/user_review_fixes_instructions.md` are not cores. Each is a supervised item loop: a person approves each item, one item per session, with a trivial-inline option and no phases, safety contract or reviewers.

### Sanctioned cross-fork anchors

This is the closed list of fork-to-fork citations that are kept on purpose. Do not "fix" one that is on it. **A fork-to-fork citation that neither class covers is a Must Fix:** classify it here or remove it.

**Class (i): shared autonomous-only contracts that could move to a family-neutral core.** The file that holds them is not a fork, but an autonomous fork cites it as it would cite one.

- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`, which no fork cites today
- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`, cited by the autonomous fork

*Reason.* Each is one contract that every autonomous flow shares, so it keeps one owner. No script parses either heading:

- A comment in `cli/templates/scripts/prompt-injection-screen.sh` names the channel's file and heading, so a move repoints it.
- What the watcher does depend on is the artifact path: the names `question_<n>.md` and `answer_<n>.md` and their shared index. Changing those breaks its park and resume detection.

To move either section, find every citer with a repo-wide grep at that time. No list of them is closed. The set includes at least `plugin/commands/branch-answer.md`, `plugin/agents/layer-implementer.md` and `plugin/docs/AUTONOMOUS_FLOW.md`; the last one also says which file holds these contracts, which a move makes false. Documents that do not ship cite the channel too, such as `docs/watcher.md` → `## 4. Pausing, parking and the usage gate` and `.claude/context/plugin.md`. Carry the heading text across byte-identical: a move only repoints citers, while a rename strands them.

**Class (ii): autonomous-only coordination facts that no core can state.**

- The sentences in which an autonomous fork says which fork owns which commit point or ledger range. There is none today: only one autonomous fork is left.

*Reason.* They describe one mode's forks to each other, and rule (3) keeps that in the fork.

**Two moves not to make** on any entry above:

- Do not inline a copy. It gives the contract a second owner.
- Do not delete the pointer. The park and resume contract and the clean-tree invariant depend on it resolving for a reader of the instruction files.

**Before renaming, moving or removing an anchor, sweep for its citers.** Shared modules and files outside the plugin cite these anchors too, and no list of those citers can be closed. Run:

```bash
git grep -in "clarification channel"
git grep -Einw "overrides? [ei]"
git grep -in "ask-vs-assume"
git grep -in "clean-tree invariant"
```

A hit that is a negation, or that mentions the concept without naming the file or the heading, is not a citation. Resolve each hit to a pointer before grading it.

---

## 3. The unit loop

`plugin/instructions/unit_loop_core.md` is the one owner of the implement, review and commit loop. A phase that runs the loop names its row of `## Substitution table` and states nothing else about it. The file also holds `## The test-run rule`, because every plan that rule governs is executed by this loop.

### Adding or changing a row

- A family that needs a variant adds a row to `## Substitution table` and fills every column, `Placeholder owner` included. It never forks the table or the loop body.
- A per-row difference goes in that row's `Exceptions` cell, or in a subsection of `### Named exceptions` that the cell names. It never goes in the loop body or in `### Per-unit review step`.
- A fork sets `<per_unit_review>` and nothing more about the review. It does not restate the review step, and no fork cites another fork for it.
- The commit step's `--unit review_item` works on any index with a `## Phase 2 Readiness — Ordered Fix List` section, so a new review kind needs no new commit unit.
- **Only the semi-autonomous flow has a session run row `A`.** The flow host runs it on every autonomous route, headless or typed in a terminal. A change to that row, or to how a task is committed, is therefore also an edit to the flow host, under `devscene-flow-host/src/devscene_flow_host/`: `host/loop_rows.py` → `TASK_ROW`, which restates the row's cells, `host/loop_run.py`, which drives the row on both routes, and `host/terminal_loop.py`, which keeps the user's files out of a task's commit in a run typed in a terminal. It is also an edit to both copies of the graph, `cli/templates/scripts/flows/task_implementation.graph.json` and `scripts/flows/task_implementation.graph.json`.
- **Only the semi-autonomous flow has a session run rows `A1.5.3`, `A2.3`, `C` and `C2.4`.** The flow host runs them, and the reviews before them, on every autonomous route. So a change to one of these rows, to a review phase of the orchestration core (A1.5, A2, B or C2), to that core's `## Review questions — every one parks` or to how a review is committed is also an edit to the flow host and to that review's graph:
  - under `devscene-flow-host/src/devscene_flow_host/`: `host/loop_rows.py`, which restates the rows' cells and the paths a reviewer's prompt takes; `host/loop_run.py`, which drives the rows on both routes; `host/loop_prompts.py`, which cuts the reviewers' prompts from the core; `host/entry_loop.py`, which commits a review and its questions; `host/loop_answers.py`, which hands an answered question to its reviewer; and `host/terminal_loop.py`, which keeps the user's files out of a review and its commits in a run typed in a terminal;
  - both copies of the graph, under `cli/templates/scripts/flows/` and `scripts/flows/`: `task_parity_review.graph.json`, `task_architecture_review.graph.json`, `task_branch_review.graph.json` or `task_skeptic_review.graph.json`.
- **Only the semi-autonomous flow has a session run row `G.4`**, in a task run and in a user-review round alike. The flow host runs it, and the gate rounds before it, on both autonomous routes, headless and typed in a terminal. So a change to this row, or to how `### G.1 Run the gates` of the orchestration core starts the gates, is also an edit to the flow host and to the graphs. What else a change to a round's gates reaches is in [section 7](#the-fixes-loop).
  - Under `devscene-flow-host/src/devscene_flow_host/`:
    - `host/fix_loop.py` restates the row's cells, in `gate_fix_row` for a task run and in `review_gate_fix_row` for a round;
    - `host/gate_round.py` starts a gate round, waits for it and ends it;
    - `host/run_gates_run.py` drives a task run's gates and `host/review_gates_run.py` a round's, each on both routes;
    - `host/terminal_gates.py` and `host/gate_units.py` keep the user's files out of the gates in a flow typed in a terminal, and the first also carries the row's state from one call to the next.
  - Both copies, under `cli/templates/scripts/flows/` and `scripts/flows/`, of `task_run_gates.graph.json` and `user_review_run_gates.graph.json`.
- **A change to the orchestration core's `## Phase E — QA testing` is also an edit to the flow host**, which runs the interactive tests of a task run and of a user-review round typed in a terminal, one loop for both. In a round typed in a terminal the session runs `### E.3 Fix loop` alone from the core. In the semi-autonomous flows a session runs the whole phase.
  - Under `devscene-flow-host/src/devscene_flow_host/`:
    - `host/dev_server.py` and `host/dev_server_record.py` start and stop the server, as `### E.0 Start the dev server` describes for a session;
    - `host/test_dispatch.py` cuts the tester's prompt from `### E.1 Run QA (one qa-tester dispatch per test case)`, fills its tokens and checks the tester's return. That heading must hold exactly one fenced block, which is why the commit call has a heading of its own, `### E.1.1 Mark a passing test`;
    - `host/test_findings.py` writes the list of a failed round's findings, in the form `### E.2 Aggregate the per-test returns into the round verdict and index` describes;
    - `host/test_round_functions.py` holds the round rules, the commits and, as `ROUND_CAP`, the `MAX_QA_ROUNDS` of `### E.4 Re-test` and of the fixes core's QA.1+. A change to the number in either core is held by the check `tests-round-cap` in `devscene-flow-host/tests/core_agreement.py`;
    - `records/ui_test_rounds.py` names a test round's folder and files, and reads from `HEAD` which one is at work, over the whole branch for a task run and over the round's own folders alone for a user-review round;
    - `host/qa_scope.py` holds what else differs between a task run's tests and a round's, with `devscene-flow-host/tests/test_qa_scope.py`;
    - `host/interactive_tests_run.py` drives the row, a task run's and a round's.
  - Both copies, under `cli/templates/scripts/flows/` and `scripts/flows/`, of `task_interactive_tests.graph.json` and `user_review_interactive_tests.graph.json`, whose `promptSource` names the headings of the phase and of E.1.
  - `devscene-flow-host/tests/test_terminal_tests_agreement.py` holds the ticks, files and commits of a task run's tests and of their fixes to the core's text and to row `E.3`, and `devscene-flow-host/tests/test_terminal_round_tests_agreement.py` those of a round's tests to the core's text and to QA.1+. Each lists the differences it allows.
- **Row `E.3` has two kinds of runner.** A session runs it as steps in the semi-autonomous task flow, through that flow's fork, and in a user-review round, through both forks of the fixes core: the semi-autonomous one as part of Phase E, the autonomous one alone, over the list a `findings:` line names. In a task run typed in a terminal the flow host runs it, with no review per finding. A headless run or round makes none of these fixes. So a change to the row, or to `### E.3 Fix loop`, is also an edit to the flow host and to the graph:
  - under `devscene-flow-host/src/devscene_flow_host/`: `host/test_round_fixes.py`, which restates the row's cells, with `devscene-flow-host/tests/test_test_round_fixes.py`; `records/finding_files.py`, which finds a finding's file through the round's list, with `devscene-flow-host/tests/test_finding_files.py`; `host/loop_run.py`, which drives the row; `host/terminal_loop.py`, which keeps the user's files out of a fix's commit; and `host/engine_run.py`, which has the fixes and the rounds of tests take turns;
  - both copies of the graph, `cli/templates/scripts/flows/task_interactive_test_fixes.graph.json` and `scripts/flows/task_interactive_test_fixes.graph.json`.
- Every row passes `--id <K>`, because the commit step finds the entry by its token and never by position. A review index is sorted by ship order, so its leading number and the finding's `K` differ; `plugin/samples/sample_code_review.md` shows this on purpose.

### Why row `E.3` names an entry core and not a file

Two cores reach row `E.3` and define its QA folders differently. Family 1 uses the folder of its own QA round, unsuffixed in round 1. Family 3 takes the next free `<round>` suffix, so that it does not write into a folder the task flow already produced. The two give the same folder only while the branch has no QA review. A family-3 flow that took family 1's value would write into the task flow's folder, and nothing would report it. In a round typed in a terminal the flow host takes the next free suffix, and the autonomous fork takes both folders from the `findings:` path instead of the `## Setup`.

### Outcomes and markers

- **The dispositioned outcome is not a fourth binding.** It takes no value from a fork, and an unbound binding is a stop condition, so a new one halts every fork that has not bound it. `already_passing` and `park_point_landed` add no binding for the same reason.
- **There is no third readiness marker.** Step 1's walk, the commit step and every completion check read only `[ ]` and `[x]`, so a third marker would have to be taught to all of them at once. `[x]` means the unit is closed; the detail file and the commit's body line say how.
- **An outcome the row does not admit escalates.** A unit escalated by mistake costs one hand-off. A unit closed by mistake closes a finding nobody fixed.
- **The admissibility tests have one owner**, `plugin/agents/layer-implementer.md`. The loop acts on the outcome and repeats no test.
- **The review cap stops one stuck layer.** It does not limit the session.
- **`--findings` keeps the reviewer's files out of the work-file test.** They are run artifacts, so a commit that carries them and no work file still prints `staged: index-only`.

### Wording that stays uneven

The labels `Task N` / `Task <K>`, `Item N` / `Item <K>` and `Item` / `Finding`, and row `UR-A`'s `Review the in-progress task.`, are output carried over from the loops this file replaced. In row `A` and row `UR-A`, `N` and `K` name the same number. Do not make any of them uniform: they are run output or an agent's dispatch text.

### What reads the file

- `devscene-flow-host/tests/core_agreement.py` reads every `` `iteration >= <N>` `` in `### Per-unit review step` and compares it with the graphs' cap.
- `devscene-flow-host/tests/test_run_gates_agreement.py` reads row `G.4`'s cells by column name: the readiness index, the detail file, the review prompt's first line, the commit unit and the heartbeat label.
- `plugin/agents/layer-implementer.md` reads the `Detail file` column to find the row it is on, and the `Placeholder owner` column to find the core whose phase order applies.

### The never-repair rule

Step 5's rule that a landed commit is never repaired is the one statement of it for every commit made through the main checkout's `commit-on-branch.sh`, artifact commits and plain-form calls included. An artifact commit point cites the rule and reports through its own flow's escalation path.

---

## 4. The ledger and the pause protocol

`plugin/instructions/autonomous_pause_and_ledger.md` is the one definition of the flow-progress ledger and of the pause protocol. Both belong to the autonomous flows alone. On a headless run the run driver keeps them. In a flow typed in a terminal the flow host flips every ledger entry, `P0` to `D` in a task run, `E` included, and `R0` to `R5` in a user-review round, `R4` included. It honours a pause throughout a task run, during the fixes of a failed round of interactive tests too, and throughout a round but for those fixes, where the fixes fork has the session honour it. The flow host makes the completion check before `D` and before `R5`, on every autonomous route. In a supervised or semi-autonomous flow a person interrupts and re-runs, so neither goes into the files those flows use.

### Who parses the templates

Changing an entry id, a header form or a line form in `### 1.3 Templates` is an edit to each of these in the same change:

| Reader | What it depends on |
|---|---|
| `devscene-flow-host/src/devscene_flow_host/records/ledger.py` | the entry form and its marks, the ids it names, both header forms, the exact `screened:` line, the `## Run mode` heading and that block's line forms |
| `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` | the `## Run mode` heading and the `graph-hash` line |
| `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` | a line-for-line copy of the task-engine block, `host/ledger_templates/task.md`, and of the user-review-engine block, `host/ledger_templates/user_review.md`, and the list of which switch reaches which entry of each; `devscene-flow-host/tests/test_ledger_creation.py` compares the copies |
| `devscene-flow-host/tests/core_agreement.py` | both engines' entry ids, which the graphs' `ledger` values must name, and the line that opens each block and the line that ends it |
| `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_ledger_phases` | the ids and both header forms, which it groups into the four phases a GitHub run's progress comment shows |
| `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_ledger_entry` | the entry form, for `--flip` |
| `cli/templates/scripts/prompt-injection-screen.sh`, its `plan` command | the exact `screened:` line |
| `plugin/commands/branch-status.md` | the `Bg` id and both header forms |

`hr_ledger_phases` counts `P0` and `R0` only where the ledger carries their line, so a ledger written before they existed keeps its meaning. An old ledger may also hold `Source:`, `- skipped:` and `- ignored:` lines, which no reader acts on.

### The third marker, `[-]`

`[-]` means the phase was switched off before the run began. Without it, a switched-off phase would be either `[ ]`, where every resume would land on a phase that cannot run, or `[x]`, which would claim a phase that never ran. `[x]` does not say which of an entry's outcomes was reached, because the branch shows that. Only the ledger can show whether the phase ran at all.

Only `A1.5g`, `A1.5f`, `P2`, `E`, `Dd`, `RU`, `R4` and `R5d` may carry it, because only those name work that a switch turns off whole. The others may not:

- `P0`, `R0`, `Bg`, `Bm`, `C`, `C2g`, `C2m`, `C2f`, `R2`, `R3`, `G`, `RG`, `Ds`, `Do`, `Dc`, `D`, `R5s`, `R5o`, `R5c` and `R5` are steps no switch can turn off.
- `A2g` and `A2f` are the architecture review, which always runs. No switch reaches `P3` or `A` either.
- `P1` and `R1` each contain the parity plan gate. With `phases.parity` off the gate does not run, but the phase around it does and its entry is flipped as usual.
- `phases.docs` reaches `R5d` in a round as it reaches `Dd` in a task run.

`remote-skipped: qa` does not reach `P2` or `RU`, because a later QA run from a terminal executes the UI-test plan those entries cover. Only `phases.qa` `false` seeds `RU` `[-]`.

`no_ui`, a `phases.*` flag and the headless-run exclusion stay separate because they last for different spans: one branch's finding, every run of the repository, and one run or round. The reader of the Done summary is owed a different sentence for each, and for the last one a way to close the gap from a terminal.

A change to the marker set reaches code and prose. `records/ledger.py`, `hr_ledger_phases` and `ucl_ledger_entry` read all three marks. `plugin/commands/branch-status.md` and the autonomous fork name all three. `/devscene:branch-resume` names none and points at the ledger. Before changing the set, search for the literal `[-]`.

### Why the entries are split as they are

- **Planning entries are coarse.** A revision re-runs the round's gates together, so there is no lasting state in which one gate has passed and another has not.
- **Review entries split into generate and fix** (`*g` and `*f`). A resume between the two keeps the committed review and continues the fixes.
- **The meta-review entries record convergence, not rounds.** The `>= 5` caps count the rounds.

### The `## Run mode` block

- It holds no checkbox, so the scan for the first `[ ]` cannot take one of its lines for an entry.
- It records both switches when the ledger is written, so a later reader does not derive a `[-]`'s cause from a configuration or a prompt that has changed since. `remote-skipped: none` is written out to tell a run where QA can run from one where nobody recorded it.
- The completion check compares only the `phases:` line with the live configuration, because the `remote-skipped:` line has no live counterpart.
- The `graph-hash` line is the digest of the graphs the flow host walks. Only the flow host writes it, on a headless run and in a run or a round typed in a terminal, so neither template carries it, and a ledger without it has not been driven. How it is written and checked is [`flow-graph-walker.md`](flow-graph-walker.md), **The graph hash.** and **What `write_ledger` writes.**

### Creating, flipping and checking the ledger

- **The ledger is committed and pushed** because it has to survive a run copy that is made again.
- **The flow host alone creates and re-seeds a ledger**, headless and typed in a terminal: a task run's once, with `create_ledger`, and a user-review round's once per round, with `write_round_ledger`, both in `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`. No session does, so a change to when a ledger is written is made there.
- **`write_round_ledger` compares rounds** because the previous round's finished ledger is committed and present when the next round starts. Without the comparison the whole new round would be skipped.
- **A re-seed carries the old `screened:` lines over**, so a round does not screen again a file an earlier run passed.
- **A flip rides in the commit of the phase's last artifact**, where the phase commits one, so that a crash cannot leave the work committed and its entry open. The interactive tests commit their artifacts test by test, so the tick of `E` or `R4` is a commit of its own.
- **The calls name the main checkout's `commit-on-branch.sh`** because the unattended profile runs that copy outside the sandbox; the run copy's own scripts stay inside it, where a commit cannot move the main checkout's branch. The profile's literal `allow` entry is the call's only grant, so a call with a shell expansion matches nothing. The scripts' side is [`cli.md`](cli.md) §6.
- **An `[x]` over a phase that never ran is worse than an open entry**, because it destroys the one record that tells a real completion from a false one.
- **The completion check is the flow host's, in a task run and in a round, on both routes.** `devscene-flow-host/src/devscene_flow_host/host/completion_check.py` owns what it compares, and `devscene-flow-host/src/devscene_flow_host/host/run_complete_park.py` the question a failed one asks. No instruction file states either. What a change to them reaches is in [section 7](#the-fixes-loop).
- **The completion check does not pass through the ask-vs-assume policy.** That policy asks whether a decision can be undone. Whether the run may call itself done is not the run's to decide, so a failed check always asks. The check only reads, so it adds no commit point.
- **Every commit a session makes is a commit point.** The session of a user-review round typed in a terminal is the only one of an autonomous flow that commits, and it makes two kinds: each fix of a failed test round, and the dispatch-additions record. So a new commit point joins the user-review fixes fork's own statements, in `plugin/instructions/user_review_fixes_instructions_autonomous.md`: the list of its commits under ``### `<commit_call>` — the main checkout's wrapper, with `--push` `` and, for a commit made after a list's last fix, the numbered steps of the file's opening. A new commit of the flow host's changes neither.

### The docs target list

The flow host runs the documentation phase of every autonomous task run and user-review round, headless or typed in a terminal, and its modules own the phase's rules. `plugin/instructions/docs_phase_instructions.md` holds only the five dispatch blocks the agents' prompts are cut from. A user-review round's own modules are in [section 7](#the-fixes-loop).

- **The format of the list**, `<state_dir>/docs_catalog/<branch>_doc_targets.md`, is owned by `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`, which builds a section over the templates in `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/`, with `devscene-flow-host/tests/test_docs_target_list.py`. A change to it also reaches its reader, `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`, with `devscene-flow-host/tests/test_docs_targets.py`; its editor, `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py`, with `devscene-flow-host/tests/test_docs_target_edits.py`; and the description in `cli/templates/state-dir/docs_catalog/README.md`.
- **The paths that need no survey** are owned by `devscene-flow-host/src/devscene_flow_host/host/docs_survey.py`, in `NO_SURVEY_DIRECTORIES` and `NO_SURVEY_FILE_NAMES`. A change to them also reaches `devscene-flow-host/tests/test_docs_survey.py`, which holds both lists whole.
- **The survey's commands**, the whole-branch pair and the since-last-survey pair, and which pair is used when, are owned by `devscene-flow-host/src/devscene_flow_host/records/survey_range.py`. A change to them also reaches `devscene-flow-host/tests/test_survey_range.py`.
- **What a takeover of an earlier section's open targets writes** is owned by `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py` (`with_taken_over`, `taken_over_slugs`, `MOVED_CAUSE`, `MISSED_REASON`). A change to it also reaches `devscene-flow-host/tests/test_docs_target_edits.py`; `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`, which gives a target taken over the whole-branch pair, with `devscene-flow-host/tests/test_docs_next_target.py`; and `host/docs_list_changes.py`, below, which makes the takeover again to know the run's own edit.
- **A change to `### The survey dispatch`** also reaches `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`, which cuts the block from that heading and fills its tokens.
- **A change to one of the four dispatch blocks under `## Loop`** — `### The document dispatch`, `### The revision dispatch`, `### The review dispatch` and `### The INDEX dispatch` — also reaches `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py`, which cuts each block and fills its tokens.
- **A renamed heading of that file**, `## What to survey` and `## Loop` included, also reaches the `promptSource` of each node that names it in both docs graphs, `task_docs_survey.graph.json` and `user_review_docs_survey.graph.json`, each in both its copies, under `cli/templates/scripts/flows/` and `scripts/flows/`. A renamed block heading also reaches `plugin/agents/docs-writer.md` and `plugin/agents/docs-reviewer.md`, which name blocks they are sent.
- **A change to the review loop's routes or its limit of three revisions** also reaches `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (`MAX_FIXES`), `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` and the routes in both docs graphs, `task_docs_survey.graph.json` and `user_review_docs_survey.graph.json`, each in both its copies.
- **A change to the path** also reaches `DOCS_TARGETS` in `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`, and the `docs-targets` and `docs-document` rows of `ucl_artifact` in both copies of the library, `cli/templates/scripts/lib/unit-commit-lib.sh` and `scripts/lib/unit-commit-lib.sh`.
- **In a task run or a user-review round typed in a terminal, the flow host asks before the phase puts back or commits a file the user changed.** On a headless run or round it asks about no such file. Three modules under `devscene-flow-host/src/devscene_flow_host/` tell the user's changes from the run's own, so these changes also reach them:
  - **A change to the list's format, or to how the run adds, ticks or skips an entry,** reaches `host/docs_list_changes.py`, with `devscene-flow-host/tests/test_docs_list_changes.py`. It makes the run's own edits again on `HEAD`'s text and compares the result with the disk. An edit it does not make again counts as the user's, so the run would ask about its own work.
  - **A change to the entries of `needs_review.md`, or to where reviews are saved or how their files are named,** reaches `host/docs_phase_changes.py`, with `devscene-flow-host/tests/test_docs_phase_changes.py`. It knows the run's own lines by `opens_as_entry` in `host/docs_files.py`, so a new kind of entry also joins `_ENTRY_TEMPLATES` there.
  - **A new file the phase writes, or a function node that newly touches one of these files,** reaches `host/docs_phase_changes.py` and `_LOOKS_AT` in `host/terminal_docs_phase.py`, which says what is checked before each function node, with `devscene-flow-host/tests/test_terminal_docs_phase.py`.
- **A user-review round's phase cleans up before `R5d` is resolved**, because a modified tracked file would stop the round's next launch. A task run's phase does not. `put_back_docs_step` in `devscene-flow-host/src/devscene_flow_host/host/open_docs_step.py` puts the files back, with `devscene-flow-host/tests/test_open_docs_step.py`, and `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` calls it, with `devscene-flow-host/tests/test_docs_survey_step.py`.
  - **On a headless round** it puts back every modified tracked file of the phase.
  - **In a typed round** it asks nothing and puts back only what `runs_docs_changes` in `host/docs_phase_changes.py` names. A change to how that module tells the run's files from the user's therefore also changes what this clean-up discards. The module's docstring lists the edits it cannot tell apart.
- **A change to what the row holds while an agent is out,** the fields of a target included, also reaches `devscene-flow-host/src/devscene_flow_host/host/docs_row_state.py`, which keeps that state from one call of a typed run to the next, with `devscene-flow-host/tests/test_docs_row_state.py`.
- **In the user-review engine the list holds each target's progress, and the ledger's `R5d` the phase's.**
- **The section heading names the run** because one file serves every run on the branch. Without the name, a resume could take an earlier run's section for its own.

### The closing files

The closing files are the branch's statistics, improvement observations, clarification digest and run summary. The flow host writes and commits all four in every autonomous task run and user-review round, headless or typed in a terminal. In a run or round typed in a terminal, the flow host asks before it writes over or commits a change of the user's in a file it writes there. Two modules under `devscene-flow-host/src/devscene_flow_host/` decide that:

- **A change to the form of the observations, the digest or the summary** also reaches `host/closing_files.py`, which knows the run's own text by that form, with `devscene-flow-host/tests/test_closing_files.py`. Text in a form it does not know counts as the user's, so the run would ask about its own work. It has no such rule for the statistics: it knows them by the digest of what the run last left there, or by the saved walk of the task run's or the round's statistics row. An uncommitted block of a round's observations is the run's when it holds what `host/round_closing_observations.py` derives again for that round. An uncommitted section of the summary is known by its heading alone, so a new kind of section, or a changed heading, also reaches the rule for the summary there.
- **A function node that newly writes or commits a closing file** also joins `_FILE_OF` in `host/terminal_closing.py`, which says which file is checked before each function, with `devscene-flow-host/tests/test_terminal_closing.py`. A new closing file also needs its rule in `host/closing_files.py`. The statistics writer is an agent, so `host/statistics_run.py` has the file checked before it starts. For a round, `devscene-flow-host/tests/test_terminal_review_closing_users_changes.py` holds the statistics and the observations to this, and `devscene-flow-host/tests/test_terminal_review_end_users_changes.py` the digest and the summary.

### The pause files

- **`PAUSE_ACK` is separate from `PAUSE`.** `PAUSE` asks; `PAUSE_ACK` says the run did pause. A run that finishes while a `PAUSE` is waiting writes no ack, so the watcher cannot take its completion for a pause. The watcher never checks that a request came first, which is what lets a run pause itself.
- **The four files are flat under `<state_dir>/`.** On a case-insensitive file system, the macOS default, `PAUSE` and a `pause/` directory are the same path.
- **The overload pause is raised by the run.** The watcher could detect an overload, but a `PAUSE` it dropped would be honoured only at the run's next check, and a run that ends its turn before that writes no ack and is recorded as `unfinished`. The ack decides how the exit is classified, so the run has to write it.

### Why the pause steps are as they are

- **A pause falls between dispatches** because the safety contract has control only there. An agent already running finishes first. Waiting for a pending commit call costs one bounded call and leaves a clean tree to resume from.
- **`git status --porcelain` is run bare.** With `-C` it matches no allow entry and is refused. A pipe is not refused, but it hides lines the classification needs.
- **`touch` and `rm` are not on the profile's allow list**, so a run writes the ack with `Write` or `echo`, and the files are removed by the watcher on a headless run and by the user in a flow typed in a terminal.
- **A permission rule over an absolute path starts with `//`.** A single `/` is resolved against the settings file's root and matches nothing. `Read` and `Edit` rules both work this way, `Edit` covers the `Write` tool, and a `Write` path rule is never consulted.
- **An overload pause ignores the tree state** because the commit that would clean the tree waits on a dispatch that also fails. It is safe: an entry is ticked only by its commit, so a stray edit belongs to a unit still marked `[ ]`, which the resumed run does again.
- **The flow host commits an open review round before it pauses**, while it plans a task run and while it plans a round's fixes. Otherwise the next drive would review the committed round beside newer drafts.
- **A verdict whose commit did not land is earned again.** Repeating one test is the price of never marking a test passed on an uncommitted claim. This binds a session, which in a round typed in a terminal holds the verdicts of its fixes' layer reviews alone. For the tests of a task run or a user-review round typed in a terminal the flow host keeps each tester's result, with a digest of the files it is about, in `devscene-flow-host/src/devscene_flow_host/host/test_results.py`, and commits a pass it still holds without running the test again.
- **No local run resumes itself after an overload**, because an outage has no reset time to wait for, unlike a usage limit.

### Recorded elsewhere

- The watcher's half of a pause, the usage gate and the clean-up of the four files: [`watcher.md`](watcher.md) → `## 4. Pausing, parking and the usage gate`.
- The carried pause note: [`remote-execution.md`](remote-execution.md) → `### Resuming without the local watcher`. The bounded automatic resume: the same file → `### API errors`. The job's own time-budget pause: the same file → `### Runs longer than a job`.
- What a headless session does when its turn ends: [`sandbox-verification.md`](sandbox-verification.md) §5, rows BG1 to BG8. Those rows are observed behaviour of the CLI versions they name, so the protocol does not rely on them.

---

## 5. Main-checkout resolution

`plugin/instructions/main_repo_resolution.md` resolves `<MAIN_REPO>` when a bare `printenv DEVSCENE_MAIN_REPO` prints nothing.

**Why it is its own file.** It would otherwise be a section of `plugin/instructions/dispatch_discipline_instructions.md`, whose list of citing documents is closed ([section 1](#1-who-cites-each-shared-module)), and many documents outside that list need this rule.

**How it relates to the outer loop's clone check.** That check is `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_clone_target_check_var`, whose header comment numbers its conditions. A change to one of them is a reason to read the fallback again.

| Clone check | Fallback |
|---|---|
| Condition 1, the registry records this copy as a clone | Repeated as F6. Its read of the `HEAD` file is dropped: F5's bare `git rev-parse --abbrev-ref HEAD` replaces it. |
| Condition 2, the copy is at its derived path | Repeated as F7. |
| Condition 4, the alternates file names the main checkout | Repeated as F3. |
| Conditions 3 and 5 | Dropped. They protect the git calls an unsandboxed wrapper makes inside the clone, and the reader makes none. |
| Canonical paths in every comparison | Dropped. No literal command the profile can allow makes a path canonical, so a difference in spelling stops the reader and never gives it a wrong answer. |

F4 is the test for a main checkout, plus the rule that the reader never uses the copy itself. `<candidate>/.git/HEAD` being readable shows that `.git` is a directory there.

**Platform posture.** On macOS a sandboxed command cannot open the alternates file for writing ([`sandbox-verification.md`](sandbox-verification.md), row CL5). The Linux row records the `git config` write and gives no result for that file. So nothing trusts the alternates file alone. F6 needs a registry at the candidate that records this copy at this path, and the main checkout's own registry is write-protected. F7 puts the candidate at the work root. What remains is a directory at the work root shaped like a main checkout, with its own registry naming this copy.

**Known cost.** A main checkout that itself borrows objects through `alternates` takes the clone route and stops. Such a repository sets `DEVSCENE_MAIN_REPO`.

**Permissions.** The fallback needs no new entry in the unattended profile. `Bash(git rev-parse:*)`, `Bash(git worktree:*)` and the profile's two `Read(…/**)` rules cover it.

---

## 6. The dispatch policy and the clarification digest

### Why conclusions are barred and knowledge is allowed

`plugin/instructions/dispatch_discipline_instructions.md` governs what an orchestrator adds to a dispatch prompt. Such text exists only in the session transcript, while the findings and verdicts it shaped are committed and read as the agent's own.

Withholding a fact the agent cannot get from its files causes wrong work, so knowledge is allowed. A conclusion takes away the independence that makes a review evidence. Pointing an agent at something means nobody can tell a finding it found from one it was given. Pointing it away means nobody can know what it would have found. Neither leaves a trace in the artifact, which is why additions are recorded.

The checkout root is not knowledge in this sense: the agent gets it from a bare `git rev-parse --show-toplevel`.

Style directives are barred for a related reason. An agent told to follow the pattern of the committed sections matches or exceeds the longest one, because a shorter result looks incomplete, and the effect grows over a plan. A bare pointer to a rule is allowed and a paraphrase is not, because a paraphrase changes the weight of what the agent would have read.

**The evidence** is three additions seen on one measured run:

1. **A paragraph on where to be most suspicious.** It named classes of flaw and said more existed. Two of the reviewer's three findings fell inside what it named, and the artifacts cannot show whether they were found or pointed at. The fact beneath it, that the branch edits the instructions the orchestrator obeys, was knowledge.
2. **An instruction to report a Must Fix only for a defect that would cause wrong work.** Both times it was used, the loop's final PASS came next. The round count was therefore produced against a bar the orchestrator had moved. A bare pointer to `plugin/instructions/finding_grades.md` was the right form.
3. **"Verification already established… do not re-litigate."** Which gate ran, at which commit and with what result was knowledge. Telling the agent not to check again was not, even near the dispatch cap: the agent decides whether to spend the dispatch.

### The `context_notes:` line

- **It has one fixed place**, at the end of the dispatch block, so any added text elsewhere is visibly a violation and nobody has to judge its intent.
- **It is left out when there is no fact**, because a field that is always present invites filling.
- **No agent definition declares it.** An agent reads it as prose, like the rest of its prompt, so it works on any dispatch without a change to an agent.
- **It fixes where text goes, not what the text says.** A conclusion written there is still a conclusion, which is why the record and the agents' own report exist as well.

### The grading agents' report

Every agent that an activating document dispatches to grade carries `## Unsolicited dispatch guidance`, which makes it report steering in its prompt. A new grading agent carries the section too and joins the list in the policy's `## The receiving side — the roster that carries the backstop`. The rule's text is in each agent's definition because an agent loads its own file and never the policy, and a pointer from the agent would add a document to a closed list.

There are two exclusions:

- **An agent that produces work**, an implementer or a writer, has no verdict to steer, and a grading agent reviews its result.
- **`conventions-reviewer`** does grade, but the command that dispatches it, `plugin/commands/analyze.md`, does not activate the policy. [`analyze.md`](analyze.md) records that decision.

### The record

- **One file per branch.** Only one run writes it. A file that every run appended to would conflict on almost every merge and force parallel runs into sequence.
- **Not a field on a review index.** An index belongs to the reviewer or writer that wrote it. Orchestrators may not edit it, and the agent's next rewrite would drop the field.
- **Keyed by the dispatch, with the agent and the iteration.** Two dispatches of one fix loop would otherwise share a key, and the second would be skipped as already recorded.
- **Quoted, never paraphrased**, because a single "only" can decide which side of the boundary an addition falls on. An agent's report forces a block even when the orchestrator believes its prompt was clean, since that belief is what the report checks.
- **Written once per phase**, because a write per dispatch would be a commit per dispatch. Additions in a phase that pauses before its write are lost, and writing per phase limits the loss to that one. The fixes of a user-review round typed in a terminal write once per failed test round instead, because the session hands back to the flow host after each.
- **The step pushes its own commit.** A commit that leaves its push to a later step is pushed only if such a step runs. After the last write before a phase boundary, or a planning loop's write at convergence, none does. A flow that pushes none of its commits does not push here either.
- **The disclosure line is always printed**, so that "nothing was added" and "no record was kept" read differently.
- **The commit command is written out in the policy**, not taken from `<commit_call>`, because not every activating document binds it.

### The clarification digest

The clarification digest, `<state_dir>/clarification_digests/<branch>.md`, keeps what a park asked and how it was answered. The question and answer files are machine-local and are removed with the run copy; the digest is the committed copy. The flow host writes it in every autonomous task run and user-review round, and no instruction file states a rule for it. The modules below are under `devscene-flow-host/src/devscene_flow_host/`.

- **It is built from files, never from memory**, so an interrupted step derives the same blocks again. A block's key is the question file's number, which is unique for the branch, the `answered/` folder included.
- **A missing digest on a run that finished means there was nothing to digest, or the step failed**, which it records as an improvement observation. On a run that did not finish it means nothing: the digest is written close to the end, so the branch may have parked before.
- **A block's form, and the three texts that stand in for a missing answer,** are owned by `host/clarification_digest.py` with the templates in `host/digest_templates/`, and held by `devscene-flow-host/tests/test_clarification_digest.py`. A change also reaches `host/closing_files.py`, as [The closing files](#the-closing-files) says.
- **The form of the key, `## question_<n>`,** is owned by `records/digest_keys.py`, with `devscene-flow-host/tests/test_digest_keys.py`. The digest's writer finds the blocks a file already holds by it, and `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` counts a round's blocks through it. A change must still read the keys in committed digests, some of which have text after the number.
- **The step that writes and commits it** is `host/clarification_digest_step.py`'s, with `devscene-flow-host/tests/test_clarification_digest_step.py`, for a task run and a round alike.

---

## 7. The user-review families

### The fix-plan loop

- **Step numbers are cited from outside.** Commands and agent definitions name steps of `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Flow` by number. Steps 9 and 10 are the fork's hand-off. Never renumber a step or reuse 9 or 10.
- **The core has one fork, the supervised one**, whose session runs `## Flow`. In an autonomous round, headless or typed in a terminal, the flow host walks the graph and takes only the blocks from the core. A change to a step is therefore also an edit to both copies of the graph and to the flow host.
- **The flow host cuts the blocks under `## Dispatch blocks` by heading and count.** Each of the three headings is a node's `promptSource` in the graph, and the writer's blocks are matched by position to that node's `prompts`: initial write, revision, feedback. Renaming a heading, or adding, removing or reordering a block, is also an edit to both copies of the graph, `cli/templates/scripts/flows/user_review_fix_planning.graph.json` and `scripts/flows/user_review_fix_planning.graph.json`. A new `<…>` token in a block is also an edit to `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py`, which fills the tokens and leaves one it does not know as it stands.
- **The graph repeats the limit and the folders.** The limit of five rounds, the round `converging` starts from, the two findings folders and the revision note's path are stated in the core and again in the graph, and the flow host goes by the graph. A change to one is an edit to the core and to both copies of the graph. `devscene-flow-host/tests/test_core_agreement.py` reads them from the core's text and fails when the two differ, or when it no longer finds the wording it reads.
- **There is no `## Setup`.** `## Flow` steps 1 to 3 are this family's Setup for resolving path placeholders.
- **The five-round limit is the loop's only cap.** The core and its fork count no dispatches and set no `MAX_TOTAL_DISPATCHES`. The flow host resets `<state_dir>/.dispatch_counter` when it starts or resumes the fix planning, but not on a `returned` call that goes on with it. It does so only to number the dispatches: it has no session-wide cap.
- **The family binds no `<app_root>`**, because no step of the fix-plan core resolves a path against the app's directory.
- **The lessons ledger has its own commit point.** The writer appends to `lessons.md` and commits nothing. An uncommitted ledger would go into the first fix commit, and a park after the write would leave a modified tracked file that stops the resumed run at its launch check. In an autonomous round the graph's `commit_lessons` and `commit_question_lessons` nodes commit it, through `devscene-flow-host/src/devscene_flow_host/host/fix_plan_functions.py`. The supervised fork commits nothing and names the file to the user instead.
- **A new file the fix planning writes or commits** also reaches `devscene-flow-host/src/devscene_flow_host/host/fix_plan_files.py`, with `devscene-flow-host/tests/test_fix_plan_files.py`. That module tells the user's changes from the run's own in a round typed in a terminal, so that the flow host asks before it discards one and never commits one as its own.
  - **A file a commit stages** joins that commit's paths in `fix_plan_run_files`, which repeats what `ucl_artifact` stages, in both copies of the library, `cli/templates/scripts/lib/unit-commit-lib.sh` and `scripts/lib/unit-commit-lib.sh`.
  - **A file the writer writes** joins `writer_files` in `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py`, with `devscene-flow-host/tests/test_fix_plan_dispatch.py`. On both routes the flow host puts those files back to the last commit before each run of the writer, so a file missing there keeps what a killed writer left half done.

### The fixes loop

- **Only the semi-autonomous flow has a session run Phase A.** It runs it from the core, over row `UR-A` of the unit loop. In every autonomous round, headless or typed in a terminal, the flow host implements, reviews and commits the fixes, ticks `R3` and goes on to QA.0. A change to how a fix is run is therefore an edit to three places:
  - the row, in `plugin/instructions/unit_loop_core.md`;
  - both copies of the graph, `cli/templates/scripts/flows/user_review_fixes.graph.json` and `scripts/flows/user_review_fixes.graph.json`;
  - the flow host, under `devscene-flow-host/src/devscene_flow_host/`: `host/fix_item_row.py`, which restates the row; `host/loop_run.py`, which drives it on both routes; and, for a typed round, `host/terminal_loop.py` and `host/task_files.py`, which keep the user's files out of a fix's commit and out of what an interrupted fix loses.
- **The flow host repeats row `UR-A` and the findings root.** `devscene-flow-host/src/devscene_flow_host/host/fix_item_row.py` restates that row's cells and the `<per_item_findings_root>` of the core's `## Setup`. `devscene-flow-host/tests/core_agreement.py` compares the findings folder and the review prompt's first line with the two documents, and the graph's review limit with `### Per-unit review step`.
- **The flow host reads lines two agents write.** On both routes it takes a Should Fix's commit type from the `**Commit type:**` line `plugin/agents/user-review-fix-plan-writer.md` asks for, and the layer of a failed review from the title `plugin/agents/layer-reviewer.md` gives its file. Rewording either is also an edit to `records/fix_severity.py` or `records/item_reviews.py` under `devscene-flow-host/src/devscene_flow_host/`. Row `UR-A` of `plugin/instructions/unit_loop_core.md` reads the `**Commit type:**` line too, for the semi-autonomous session, so rewording that line is also an edit there.
- **Phase QA is the orchestration core's Phase E, cited and not copied.** Only the starting round and the plan augment differ.
- **Only the semi-autonomous flow has a session run QA.1+.** In a round typed in a terminal the flow host runs the interactive tests and flips `R4`, and the session makes the fixes of each failed test round. A change to QA.1+ is therefore also an edit to the flow host, under `devscene-flow-host/src/devscene_flow_host/`. What a change to Phase E itself reaches is in [section 3](#adding-or-changing-a-row).
  - **Which folder a test round takes, and which test rounds count towards `MAX_QA_ROUNDS`**: `read_review_test_round` in `records/ui_test_rounds.py`, with `devscene-flow-host/tests/test_ui_test_rounds.py`. The check `tests-round-cap` holds the number itself.
  - **The heartbeats' `QA` tag**: `round_qa` in `host/qa_scope.py`, with `devscene-flow-host/tests/test_qa_scope.py`, and the opening of the autonomous fork, which states the tag for the fixes.
  - **When a typed round goes to its tests, to the session's fixes and to the gates**: `host/engine_run.py`, with `devscene-flow-host/tests/test_terminal_review_round.py`.
- **QA.0 has its own gate and its own ledger entry, `RU`.** `phases.qa` alone gates it, while the QA run (QA.1+), entry `R4`, is also skipped in a headless round. The update needs no browser, and under one shared entry a headless round skipped it too, so a later QA run from a terminal never tested the fixes.
- **On a headless round, the run driver runs QA.0, and in a round typed in a terminal the flow host runs it alike.** Both send the fenced block under `### QA.0 Update the UI-test plan` as the writer's prompt, commit a changed plan with `RU` ticked under `chore: Add UI-test plan for <branch>`, and otherwise tick `RU` alone in `chore: Flow progress RU for <branch>`. Then the run driver goes on to the round's gates. A typed round goes on to its interactive tests first, and straight to the gates where `R4` is `[-]`. Only the semi-autonomous session runs QA.0 from the core.
  - **A change to that block or its heading** is also an edit to both copies of the graph, `cli/templates/scripts/flows/user_review_ui_test_plan.graph.json` and `scripts/flows/user_review_ui_test_plan.graph.json`, whose `promptSource` names it. Both routes walk that graph.
- **Only the semi-autonomous flow has a session run Phase G.** It runs it from the orchestration core, as the fixes core's own Phase G says. In every autonomous round, headless or typed in a terminal, the flow host runs the gates through G.4 and flips `RG`. Both routes walk one graph, `user_review_run_gates.graph.json`, with one copy under `cli/templates/scripts/flows/` and one under `scripts/flows/`, and `host/review_gates_run.py` drives it. In a typed round the session starts the agents the flow host names and puts its questions to the user. The modules below are under `devscene-flow-host/src/devscene_flow_host/`. A change to one of these also reaches:
  - **The prompts' blocks or their headings**, `### G.2 Write and review the test fix plan`, `### G.2.1 Architecture gate over the test fix plan` and `### G.2.2 Revise the test fix plan` of `plugin/instructions/plan_orchestration_instructions_core.md`: both copies of the graph, whose `promptSource` names them, and `host/gates_dispatch.py`, which fills the tokens.
  - **How a test fix is run**, which is row `G.4` of `plugin/instructions/unit_loop_core.md` → `## Substitution table` with per-unit review on: both copies of the graph, and `host/fix_loop.py` → `review_gate_fix_row`, which restates that row's cells and the fixes core's `<test_fix_findings_root>`. `devscene-flow-host/tests/test_review_gates_agreement.py` holds them equal.
  - **How G.1 runs `run-test-suite.sh`**: `host/gate_round.py`. On a headless round the flow host asks the launcher, and runs the gate round itself, unsandboxed, only when the launcher answers `in-session`. In a typed round it always runs it itself and asks no launcher.
  - **The `fixable: 0` routes, or the fixes core's `<gate_key>` row, `review_<n>`**: `host/gates_parks.py`, `host/gates_dispatch.py` or `host/run_gates.py`. The questions a round's gates raise are written by `host/review_gates_exits.py`.
  - **The files a gate round's plan or its fixes write**: `host/gate_units.py`, whose `plan_paths` lists the only places a plan's agents write, and `host/terminal_gates.py`. In a typed round these two keep the user's files out of the gates, with `devscene-flow-host/tests/test_gate_units.py`, `devscene-flow-host/tests/test_terminal_gates.py` and `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py`.
  - **When a typed round goes to its gates**: `host/engine_run.py`. Which round that is, is the item **Which round is at work** below.
- **The flow host runs the docs phase of every autonomous round, headless or typed in a terminal**, once `RG` is resolved, and ticks `R5d`, also when the committed target list cannot be read. No session runs any of it. Both routes walk one graph, `user_review_docs_survey.graph.json`, with one copy under `cli/templates/scripts/flows/` and one under `scripts/flows/`. What a change to the phase's rules or its blocks reaches is in [The docs target list](#the-docs-target-list), for a round and a task run alike. The modules below are under `devscene-flow-host/src/devscene_flow_host/`. A change to one of these reaches:
  - **How a round enters the phase, and its re-entry after a stop**: `host/review_docs_run.py`, which gives the row the round's section and `R5d`, with `devscene-flow-host/tests/test_review_docs_run.py` and `devscene-flow-host/tests/test_terminal_review_docs_row.py`. The row itself is `run_docs_row` in `host/docs_survey_run.py`, which a task run shares.
  - **When a typed round goes to its documents**: `host/engine_run.py`. Once `R5d` is resolved the same call goes on to the branch statistics.
  - **What happens when the phase is found off while `R5d` is open**: `host/docs_phase_off.py`. A headless round parks, and a typed one asks in the terminal. `host/review_docs_run.py` keeps an older round's answer from settling it in a typed round. How the ledger marks a skipped docs or interactive-test entry is `host/ledger_skips.py`'s.
  - **What a typed round does with the user's files**: the modules [The docs target list](#the-docs-target-list) names, with `devscene-flow-host/tests/test_terminal_review_docs_users_changes.py`.
- **The flow host writes the branch statistics and the improvement observations of every autonomous round, headless or typed in a terminal**, once `R5d` is resolved. Only the semi-autonomous flow has a session run D.1. For the statistics the flow host sends the fenced block under `### D.1 Update the branch-statistics file (post-user-review)` as the writer's prompt, commits a changed file with `R5s` ticked under `chore: Update branch statistics for <branch>`, and otherwise ticks `R5s` alone in `chore: Flow progress R5s for <branch>`. Then it writes the round's observations with no agent, ticks `R5o` and goes on to the clarification digest. Each step has one graph for both routes, `user_review_branch_statistics.graph.json` and `user_review_improvement_observations.graph.json`, with one copy under `cli/templates/scripts/flows/` and one under `scripts/flows/`. The modules below are under `devscene-flow-host/src/devscene_flow_host/`. A change to one of these reaches:
  - **The D.1 block or its heading**, or the heading `## Phase D — Done` above it: both copies of the statistics graph, whose `promptSource` names the headings. `devscene-flow-host/tests/test_review_statistics_agreement.py` compares the block's review and output paths and D.1's heartbeat with the graph and the flow host.
  - **How a round enters either step, and its re-entry after a stop**: `host/review_statistics_run.py`, with `devscene-flow-host/tests/test_review_statistics_run.py` and `devscene-flow-host/tests/test_terminal_review_statistics_row.py`, or `host/review_observations_run.py`, with `devscene-flow-host/tests/test_review_observations_run.py` and `devscene-flow-host/tests/test_terminal_review_observations_row.py`.
  - **The conditions derived from the round's files, their texts or the round's label**: [section 9](#9-the-improvement-observations).
  - **What a typed round does with the user's changes in the two files**: the modules [The closing files](#the-closing-files) names.
- **The flow host writes the clarification digest and completes every autonomous round, headless or typed in a terminal**, once `R5o` is resolved. It adds the digest's missing blocks and resolves `R5c`, then makes the completion check, writes the round's section of the run summary and resolves `R5`. Neither step starts an agent, and no session runs any of it. The flow host then runs the end-of-run checks, which the next item of this list covers. Only the semi-autonomous flow has a session end a round, with the core's D.2. Each step has one graph for both routes, `user_review_clarification_digest.graph.json` and `user_review_run_complete.graph.json`, with one copy under `cli/templates/scripts/flows/` and one under `scripts/flows/`. The modules below are under `devscene-flow-host/src/devscene_flow_host/`. A change to one of these reaches:
  - **How a round enters either step, and its re-entry after a stop**: `host/review_digest_run.py`, with `devscene-flow-host/tests/test_review_digest_run.py` and `devscene-flow-host/tests/test_terminal_review_digest_row.py`, or `host/review_complete_run.py`, with `devscene-flow-host/tests/test_review_complete_run.py` and `devscene-flow-host/tests/test_terminal_review_complete_row.py`. `devscene-flow-host/tests/test_terminal_review_end_interruptions.py` holds both over a whole round.
  - **Which round is at work**: `host/round_at_work.py`, with `devscene-flow-host/tests/test_round_at_work.py`. In a typed round, `host/engine_run.py` asks it at the start of a drive. The ledger's round stays at work until `R5` is resolved, nothing of that step is outstanding and the round's end-of-run checks have passed, and a newer review file waits until then. Whether the checks are owed or have passed is in a record that module keeps, which has two writers: `host/engine_run.py` records them as owed, on both routes, and `host/drive_end.py` as passed, with `devscene-flow-host/tests/test_drive_end.py`. `devscene-flow-host/tests/test_terminal_round_starts.py` holds the whole rule for the gates and every later step, the checks included.
  - **What the completion check compares**: `host/completion_check.py`, with `devscene-flow-host/tests/test_completion_check.py`. A task run's check is the same.
  - **What a failed check asks the user**: `host/run_complete_park.py` and its two templates in `host/run_complete_templates/`, `incomplete_park.md` and, for a round alone, `round_commit_step.md`, with `devscene-flow-host/tests/test_call_failures.py`.
  - **How the section is written and committed**: `host/run_complete_step.py`, with `devscene-flow-host/tests/test_run_complete_step.py`. It also prints the section as `note:` lines, which the session shows when the section was not committed (`plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`).
  - **The digest's form**: [The clarification digest](#the-clarification-digest).
  - **What a typed round does with the user's changes in the two files**: `host/closing_files.py` and the other module [The closing files](#the-closing-files) names.
  - **Anything the two routes must do alike**: `devscene-flow-host/tests/test_terminal_review_end_agreement.py`, which compares their files, ticks and commits and lists the differences it allows.
- **The flow host runs the end-of-run checks of every autonomous round, headless or typed in a terminal**, once `R5` is resolved. No session runs any of it. The modules below are under `devscene-flow-host/src/devscene_flow_host/`. A change to one of these reaches:
  - **When the checks run, and what follows them**: `host/drive_end.py`, which both routes and all three kinds of run share, with `devscene-flow-host/tests/test_drive_end.py`.
  - **Which uncommitted files a typed round takes for its own**, so that they hold up no fix: `host/closing_files.py` → `runs_closing_changes`, with `devscene-flow-host/tests/test_closing_files.py` and `devscene-flow-host/tests/test_terminal_review_checks_users_changes.py`.
  - **Anything the two routes must do alike**: `devscene-flow-host/tests/test_terminal_review_checks_agreement.py`, which lists the differences it allows.
  - **How a round cut short during the checks goes on**: `devscene-flow-host/tests/test_terminal_review_checks_interruptions.py`.
  - **The lines the step prints**, which are `host/end_of_run_step.py`'s: `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`, which quotes the ones the session shows the user.
- **What the user is told of the interactive tests at a round's end comes from two places**, both kept on disk because another session may finish the round. The flow host prints `note:` lines for each test still blocked and for a dev server it could not check. `devscene-flow-host/src/devscene_flow_host/host/round_test_report.py` owns that record and both lines, with `devscene-flow-host/tests/test_round_test_report.py`. `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part` quotes how each opens, and how the line on a dev server that may still be running opens, which is `devscene-flow-host/src/devscene_flow_host/host/dev_server_record.py`'s, so rewording one is an edit there too. The other place is the session's report.
- **The session's report has two owners.** It is the file `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`, and it holds only the assumptions the session made in the fixes. `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## The report for the user` has the session write it after a list's last fix, or before a halt or a pause that ends the session. `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part` has it shown whole at the round's end. A change to its path is an edit to both, and to the description in `cli/templates/state-dir/scratch/README.md` and its copy `harness-runs/scratch/README.md`. The flow host neither reads nor removes the file, and it is never committed.
- **The round's section of the run summary, which a script writes, reports the round's facts.** A change to how a round's facts are recorded is therefore also an edit to the readers under `devscene-run-report/src/devscene_run_report/records/`. `review_round_phases.py` there tells from the subjects of the UI-test plan's and the statistics' commits whether each was updated, so a step that changed nothing must not commit under that subject.
- **No fork looks up a Phase G answer.** The autonomous fork and both semi-autonomous forks bind `<park_answer_lookup>` to `none`: in every autonomous task run and round the flow host runs the gates and reads their answers, and a semi-autonomous flow writes no answer file. Keep the row in each fork, because the cores declare the binding and an unbound one halts the flow. The lookup itself is `devscene-flow-host/src/devscene_flow_host/records/clarifications.py` → `pairs_naming`. `cli/test/run-gates-park-answer.test.mjs` accepts `none` or the one command it pins in the autonomous fork's row, so binding another command there is also an edit there.
- **QA.0 always dispatches the plan writer**, because a user review can introduce UI on a branch that had none.
- **The augmented plan gets no second review.** Its only new input is a fix plan that already passed the gates. `ui-tests-plan-reviewer` grades against the task prompt, the story index and the per-task files, so it would grade the augment against the wrong requirement. A review loop would also add a findings folder, a commit point and more dispatches. A wrong test is still caught when QA runs it.
- **The augment is committed before anything else acts on the writer's return**, because a park commits nothing and the resumed command stops on a modified tracked file.
- **Some of the autonomous fork's override letters are missing, and the others keep theirs**, because other files name an Override by its letter. Per-unit review is on here, so there is no `Override F`. `Override I` writes a notes file of the session's own part, the fixes of a failed round of interactive tests, as [section 9](#9-the-improvement-observations) says.

---

## 8. The prompt-injection screen

The screen is the first step of every autonomous engine, and the flow host runs it in every one, headless or typed in a terminal. `plugin/instructions/prompt_injection_screen.md` holds the reviewer's dispatch block and the rules for a parked file, and no step. The steps are the three setup graphs' and the flow host's, so a change to one is made there.

- **What it does not read:** repository content, anything the run writes, the lessons ledger and mention comments.
- **The supervised and semi-autonomous flows do not run it.** An `UNSAFE` park sends a person there, and a person approves each step.
- **The user-review engine runs it before its check for a clean tree.** An edit to a committed screened file is then screened and committed, and does not stop the engine as a modified file.
- **A screen that cannot run parks in the docs engine too.** The flow host writes the question, and a run typed in a terminal asks it there. That engine's missing-checklist route writes none, so without the park a person would have nothing to act on.
- **An answer to a screen park is never asked again**, because it decides nothing. An old "proceed" answer would otherwise be screened and asked again at every later launch.
- **The number of new or changed files bounds its dispatches**, because it runs before the engine resets its dispatch counter.
- **A run already compromised could forge the record and the park.** Both sit in the run's own writable tree.
- **Keep the heading `## The steps`, although no step is left under it.** The three setup graphs name it in the `promptSource` of their `screen_review` node, together with `### The reviewer's dispatch block`. Renaming either is an edit to all three, each in both its copies, and an edited graph changes the digest every running branch has recorded.

---

## 9. The improvement observations

The flow host writes and commits the improvement observations of every autonomous task run and user-review round, headless or typed in a terminal. `plugin/instructions/improvement_observations_instructions.md` is the policy for one part of them alone: what the session of a user-review round typed in a terminal notes of its own part, the fixes of a failed round of interactive tests. The session of a task run notes nothing. The module has no step that writes or commits the observations file.

- **A round's session notes have two owners.** The `## Override I` of the user-review fixes fork has the session write them to a notes file, and `devscene-flow-host/src/devscene_flow_host/records/session_notes.py` reads them. The flow host's observations step, `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`, then adds each note to the observations file and removes the notes file.
  - **The paths** are two constants of `session_notes.py`:
    - `SESSION_ROUND_OBSERVATIONS`, a round's `<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`. A change to it is an edit there and to the Override, in `plugin/instructions/user_review_fixes_instructions_autonomous.md`;
    - `SESSION_OBSERVATIONS`, a task run's `<state_dir>/scratch/session_observations/<branch>.md`. It is only read, for notes the session of an earlier version left: no session writes the file, and no instruction file names it.
  - **The form** is the module's `## The entry format`: a `## ` line with the problem, then the fields `category`, `evidence`, `cost this run` and, optionally, `hypothesis`. A change to it also reaches `session_notes.py`, with `devscene-flow-host/tests/test_session_notes.py`. A change to the categories also reaches `CATEGORIES` in `devscene-flow-host/src/devscene_flow_host/host/observations.py`; a note with a category not in it is filed as `flow-efficiency`.
- **The session notes a problem on disk when it meets it**, so nothing has to be kept in mind until the end of the run, and no command has a session read the module before its own part starts.
- **What the flow host observes itself in a flow typed in a terminal** it keeps in a record outside the checkout until its observations step, because the observations file lies in the user's checkout. `devscene-flow-host/src/devscene_flow_host/host/observations.py` owns the record and the file's form, with `devscene-flow-host/tests/test_observations.py`. For a round, `devscene-flow-host/tests/test_terminal_round_observations.py` holds that each part's entries and the session's notes reach the file once.
- **What went wrong in the interactive tests themselves is the flow host's to note, in a task run and in a user-review round typed in a terminal, and so is what went wrong in a task run's fixes.** No instruction file states a rule for it. The modules are under `devscene-flow-host/src/devscene_flow_host/`:
  - **A blocked test, a dev server that could not be checked and, in a task run, three or more failed rounds**: `host/test_observations.py` owns the conditions and their texts, with `devscene-flow-host/tests/test_test_observations_host.py`. In a round the headings of the first two end in the round's number. Do not reword `ROUNDS_PROBLEM`: `host/observations_step.py` finds by it the note a round's session of an earlier version left.
  - **A round's three or more failed test rounds**: `host/round_closing_observations.py`, below, derives them at the round's end.
  - **A finding of a task run closed without a fix**: `unfixed_finding_entries` in `host/closing_observations.py`, with `devscene-flow-host/tests/test_closing_observations.py`. Its heading, `UNFIXED_FINDING_HEADING`, is the one an earlier version's session used in its notes, so that such a note and the flow host's entry are not both added. Do not reword it.
- **A user-review round's conditions derived from committed files have one owner per part of the round:**
  - **The flow host derives four**, over the fix plan, the fixes and the gates: a unit with three or more rounds, the round's failed test rounds among them, a phase or a reviewer that changed nothing, a commit with no work file and a unit closed without a fix. They are `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py`'s alone, with `devscene-flow-host/tests/test_round_closing_observations.py`, so a change to one is no edit to an instruction file. Their problem texts are `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py`'s, which a task run shares. The opening of the round's label is `ROUND_LABEL_PREFIX` in `host/observations.py`.
  - **The fixes fork derives those of the interactive tests' fixes**, which its `## Override I` lists, after each list's last fix and over all lists of the round: three or more layer reviews of one fix, a layer review that changed nothing, a finding two reviewers raised alike, a finding raised in three or more units, commits with no work file, and a finding closed without a fix. An entry already there is corrected in place. A change to one is an edit to that Override, and to the module where the Override takes the rule from it.
- **Never write a dispatch cap, or a number worked out from one, into the module or the Override.** The owning core's `## Setup` sets the cap and can change it.
- **Each category's gloss names a real past failure as a class**, with no project, branch or product name. A category with no example is never assigned.
- **A disposition left by an earlier merged branch can enter the range** when `origin/<default_branch>` is behind. The short SHA in the entry is what shows it. The module adds no second range rule for that; the fork's `## Override I` keeps only the commits that change its round's own merged indices.
- **No session checks its notes for machine paths.** The flow host takes them out of each note it adds, as it does for its own entries.
- **One run's trip-wire is weak evidence.** The cause is decided at triage, once several runs agree.

**Labels other files name.** A change to one is a change to each file that names it:

- `## What the orchestrator may log — rules` and its cap of 5, `## The entry format`, `## Dispositioned units — an entry per unit closed without a fix`, **Comparing rounds**, **Counting rounds.**, the **Index-only commit** trip-wire and `## Reading review findings — the narrow Phase-D exception`, which the fixes fork's `## Override I` names;
- `## The entry format` once more, in `README.md`, `cli/templates/state-dir/improvement_suggestions.md` and `cli/templates/state-dir/improvement_observations/README.md`, and in this repository's copies of the last two under `harness-runs/`;
- **The match's one case rule.**, which `.claude/context/conventions.md` names.

---

## 10. Other notes

### The mention reader

The session that reads `plugin/instructions/mention_reading.md` has only `Read`, `Grep` and `Glob`. `cli/templates/scripts/remote-run.sh` sets them with `--tools` under `--restricted`, in `control_mention_session`, which `control_mention` calls. `control_mention` also validates the decision, and can refuse one the JSON schema accepted.

`cli/src/remote/githubActions.ts` owns the `action` values, as `MENTION_ACTIONS`, and the handle, as `COMMAND_HANDLE`. A renamed field is an edit to that file, to `cli/templates/scripts/remote-run.sh` and to `plugin/instructions/mention_reading.md`.

### The docs-catalog loop

The flow host does this loop for every entry, the `INDEX` included, on a headless docs catalog run and on one typed in a terminal. `plugin/instructions/docs_orchestration_instructions_autonomous.md` holds what a terminal's session does and the prompt blocks, and both routes build their prompts from those blocks. So a change to a block reaches both routes, and a change to how the loop behaves is made in the flow host, not in that file.

**The instruction file:**

- **A change to one of the three dispatch blocks under `## Per-entry loop`** — `### The write dispatch`, `### The review dispatch` and `### The revision dispatch` — also reaches `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py`, which cuts each block and fills its tokens, with `devscene-flow-host/tests/test_catalog_dispatch.py`. A renamed block heading also reaches `plugin/agents/docs-writer.md` and `plugin/agents/docs-reviewer.md`, which name the blocks they are sent. A renamed heading, `## Per-entry loop` itself included, also reaches that node's `promptSource` in `docs_catalog_documents.graph.json`, in both its copies, under `cli/templates/scripts/flows/` and `scripts/flows/`; `devscene-flow-host/tests/test_core_agreement.py` holds the graph to the headings.
- **A change to a heading or a token under `` ## Final entry — `INDEX` ``**, that heading itself included, also reaches `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py`, which names the four blocks there and fills their tokens, with `devscene-flow-host/tests/test_catalog_dispatch.py`. No `promptSource` names those headings, so no graph changes.
- **`## The session's part` acts on what `flow-walker.sh run` prints.** `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` owns those lines, for a task run and a user-review round too. A change to one also reaches `plugin/instructions/terminal_walk.md`, **OUTPUT** in the header of `cli/templates/scripts/flow-walker.sh` and of its copy `scripts/flow-walker.sh`, and the table of actions in `devscene-flow-host/README.md` → `## The command line`. A change to the `summary:` or `note:` lines also reaches `## The session's part`, here, in `plugin/instructions/task_plan_writing_instructions_autonomous.md` and in `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`. A docs catalog run prints neither of these two:
  - **`action: wait`**, a task run's and a user-review round's, with its `waiting_for:` line, ends a call while a gate round still runs or while the dev server of the interactive tests is still starting. No agent is out, and the session issues the printed `then:` command at once. The step verbs `start`, `next` and `current` print an `action: wait` of their own, with other keys, whose reader is `plugin/instructions/task_plan_writing_instructions_core.md`.
  - **`next:` with `findings:`** hands the session the fixes of a failed round of interactive tests: `next:` names the entry, `R4` alone, and `findings:` the list to fix. Only a user-review round prints them, once per failed test round, and again when the command is issued while a finding of that list is open. After the last fix the session issues the first command again, which starts the next test round. With `R4` `[-]`, as with `phases.qa` off, the flow host goes straight on to the gates and prints neither. No task run prints `next:` or `findings:`: the fixes of a failed round of interactive tests and the next round follow in the same series of calls. An `action: done` without `next:` means the run or the round is over: the call that sees the gates pass goes on to the documentation phase, the closing steps and the end-of-run checks, and hands no entry over. A change to either line also reaches `## The session's part` of `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, the steps of `plugin/commands/branch-start-user-review-fix-autonomous.md` and, for `findings:`, the opening and `## Override G` of `plugin/instructions/user_review_fixes_instructions_autonomous.md`.

**The flow host's modules, and what a change to each also reaches:**

- **The loop's routes and its limit of three revisions** are `devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py`'s and `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py`'s. A change also reaches the routes in `docs_catalog_documents.graph.json`, in both its copies. The limit is `MAX_FIXES` in `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`, which the docs phase of a task run and of a user-review round reads too: changing it for one changes it for all.
- **The form of a line in `needs_review.md` or `parity_gaps.md`** is `devscene-flow-host/src/devscene_flow_host/host/docs_files.py`'s. A change also reaches its reader, `devscene-run-report/src/devscene_run_report/records/docs_catalog_run.py`, with `devscene-run-report/tests/test_docs_catalog_run.py`. For a line in `needs_review.md` it also reaches the readers named in [The docs target list](#the-docs-target-list).
- **The commit of a document** is `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py`'s, through the artifact kind `docs-catalog-document`. Its paths and subject are built by `ucl_artifact` and `ucl_document_subject` in both copies of the library, `cli/templates/scripts/lib/unit-commit-lib.sh` and `scripts/lib/unit-commit-lib.sh`. A commit that no longer stages the checklist breaks `devscene-run-report/src/devscene_run_report/records/docs_catalog_scope.py`, which takes a commit as the run's own only when it carries the checklist: that commit's work is then missing from the run's section of the run summary.
- **The steps that write and commit that section** are `devscene-flow-host/src/devscene_flow_host/host/catalog_summary.py`'s, with `devscene-flow-host/tests/test_catalog_summary.py`.
- **The section's heading, `## Docs catalog run`,** is owned by `DOCS_CATALOG_HEADING` in `devscene-flow-host/src/devscene_flow_host/records/run_reports.py`. A change to it also reaches its shell mirror, `HR_DOCS_SUMMARY_HEADING` in `cli/templates/scripts/lib/harness-run-lib.sh`, and `plugin/commands/branch-status.md` and `## The session's part`, which find the section by it.
- **The opening of the loop's heartbeat, `[docs · `,** is the graph's. `DOCS_BLOCK_HEADING` in `docs_catalog_run.py` counts dispatch additions by it, for a branch whose docs run a session once led itself. No docs run writes one now, so leave that constant alone when the heartbeat changes.

**The checklist's format** is owned by `cli/templates/state-dir/docs_catalog/README.md` → `## Checklist entry format (parse contract)`. A change to it also reaches:

- its reader, `devscene-flow-host/src/devscene_flow_host/records/docs_checklist.py`, with `devscene-flow-host/tests/test_docs_checklist.py`; the flow host's other modules and `docs_catalog_run.py` read an entry through it;
- its editor, `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py`, with `devscene-flow-host/tests/test_catalog_ticks.py`;
- for the box itself, `hr_run_ledger_state` in `cli/templates/scripts/lib/harness-run-lib.sh`, which finds an entry by the same rule.

### `plugin/agents/qa-tester-mobile-mcp.md`

Its allowlist is `Read` alone, which is enough to read `qa.driver`. It grows only when the variant is implemented, by the tools the implementation uses and the device-automation namespace of a pinned server. It never gains a browser namespace, because `plugin/agents/qa-tester.md` holds the plugin's only grant of those.

### `plugin/commands/branch-prompt.md` step 4

Its conditions for a live run copy restate `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_copy_live_var`. A change to one is a change to the other.
