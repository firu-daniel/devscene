# The plugin's instruction files — notes for whoever edits them

**Who reads this:** a maintainer editing a file under `plugin/instructions/`. No agent running one of those files reads this document.

**What it owns.** Who cites each shared module, the mode contract's authoring rules, and the design notes behind the unit loop, the ledger, the pause protocol, main-checkout resolution, the dispatch policy and the clarification digest.

---

## 1. Who cites each shared module

These rules hold for every module below:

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
- `plugin/instructions/prompt_injection_screen.md`
- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/docs_phase_instructions.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/review_files.md`
- `plugin/instructions/run_reports.md`

### `plugin/instructions/run_reports.md`

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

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
- `plugin/instructions/clarification_digest_instructions.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`
- `plugin/instructions/run_reports.md`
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
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/code_review_instructions.md`
- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/user_review_fixes_instructions.md`
- `plugin/instructions/probe_route.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `docs/config.md`
- `docs/cli.md`

### `plugin/instructions/dispatch_discipline_instructions.md`

This list is closed. Being on it means the document activates the policy, by a pointer at the site where its orchestrator composes a prompt. The first five are the orchestrating documents. The sixth, the shared unit loop, carries the pointer in its pre-dispatch rule for the two dispatches it owns, the implementer and the per-unit reviewer, so a flow that dispatches through the loop is bound the same way as one that dispatches from its own phase.

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/unit_loop_core.md`

The policy file is the one owner of the boundary, the sanctioned form and the record, and no document beyond the six named above may activate it.

An activating document may carry the pointer at several sites: its dispatch composition step, its record write point, its disclosure line and its prohibitions list. Each is a different moment in that flow. The set of activating documents may not grow, and no site may restate the policy.

A mode fork that supplies a core's `<terminal_handoff>` value is not a seventh activator. Where the hand-off is a value the fork holds, the disclosure line has to be emitted inside that value, so the fork carries the pointer there. A fork and its core count as one document here, because neither is complete alone (`plugin/instructions/mode_contract.md`, rule (2)).

---

## 2. The mode contract

`plugin/instructions/mode_contract.md` defines how a mode-free core and a thin fork per mode compose. A core leaves named bindings open and each fork supplies their values. The notes here are for changing a core, a fork or the set of bindings.

The families are numbered: 1 is the orchestrator loop, 2 task-plan writing, 3 user-review fixing and 4 user-review fix-plan writing.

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

This is the closed list of fork-to-fork citations that are kept on purpose. Do not "fix" one that is on it. **A fork-to-fork citation that none of the three classes covers is a Must Fix:** classify it here or remove it.

**Class (i): sections cited by an `Override <n>` label.** A family-neutral core has no Overrides, so it cannot carry the label.

- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`, cited as `Override 2(a)`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`, cited as `Override 2(a)`

*Reason.* The label is what blocks moving these sections to a core. Other files name them as `Override 2(a)` without the heading, so a move has to rewrite each of those sites and cannot only repoint them:

- `plugin/instructions/autonomous_pause_and_ledger.md` §1.7 names the planner's section. It also cites that section by file and heading, and that citation only needs repointing.
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`, in the **Headless / watcher entry point** bullet, names the planner's section.
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`, in **On resume**, names the fix-plan fork's section.
- `plugin/instructions/prompt_injection_screen.md`, in **Discarded, never consumed.**, names the label for a planning fork in general.
- `cli/templates/scripts/autonomous-watcher.sh` and `cli/templates/scripts/prompt-injection-screen.sh` name the label in comments only. No script parses it.

The fix-plan fork's section mirrors the planner's and opens by citing it, so the two move together.

**Class (i-b): shared autonomous-only contracts that could move to a family-neutral core.**

- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`, cited by the other three autonomous forks

*Reason.* Each is one contract that every autonomous flow shares, so it keeps one owner. No script parses either heading:

- The prompt that `cli/templates/scripts/autonomous-watcher.sh` builds mentions both in plain prose, which stays true after a move.
- A comment in `cli/templates/scripts/prompt-injection-screen.sh` names the channel's file and heading, so a move repoints it.
- What the watcher does depend on is the artifact path: the names `question_<n>.md` and `answer_<n>.md` and their shared index. Changing those breaks its park and resume detection.

To move either section, find every citer with a repo-wide grep at that time. No list of them is closed. The set includes at least `plugin/commands/branch-answer.md`, `plugin/commands/branch-start-plan-autonomous.md` and `plugin/docs/AUTONOMOUS_FLOW.md`; the last two also say that the planning fork owns these contracts, which a move makes false. Documents that do not ship cite the channel too, such as `docs/watcher.md` → `## 4. Pausing, parking and the usage gate` and `.claude/context/plugin.md`. Carry the heading text across byte-identical: a move only repoints citers, while a rename strands them.

**Class (ii): autonomous-only coordination facts that no core can state.**

- The sentences in which the four autonomous forks tell each other which fork owns which commit point or ledger range.

*Reason.* They describe one mode's forks to each other, and rule (3) keeps that in the fork.

**Two moves not to make** on any entry above:

- Do not inline a copy. It gives the contract a second owner.
- Do not delete the pointer. The park and resume contract and the clean-tree invariant depend on it resolving for a reader of the instruction files.

**Before renaming, moving or removing an anchor, sweep for its citers.** Shared modules and files outside the plugin cite these anchors too, and no list of those citers can be closed. Run:

```bash
git grep -in "clarification channel"
git grep -in "override 2"
git grep -Ein "overrides? [34dei]"
git grep -in "ask-vs-assume"
git grep -in "clean-tree invariant"
```

A hit that is a negation, or that mentions the concept without naming the file or the heading, is not a citation. Resolve each hit to a pointer before grading it.
