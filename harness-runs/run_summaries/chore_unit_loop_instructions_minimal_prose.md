# Run summary — chore_unit_loop_instructions_minimal_prose

## Task run

**Outcome:** ready for review — 51 commit(s) on chore_unit_loop_instructions_minimal_prose ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 17 of 17 done (290 of 290 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 5 of 5 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/chore_unit_loop_instructions_minimal_prose/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/chore_unit_loop_instructions_minimal_prose.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 4: in `improvement_observations_instructions.md` → `## Activation (wired via Override I — recorded here for reference)`, cutting "Do not add a second activation point" left the last paragraph's "and does not violate that rule" with no rule to refer to, so that clause is cut too, with the paragraph's closing sentence naming "the single activation point". Reversible: both are wording in one paragraph, and what the early pointer may read and write is unchanged.
- Task 9: two further sentences fail the bar and were cut: `One subsection per row that needs more than a cell.` under `### Named exceptions`, and `derived the same way row A derives task_heading …` in row `C`'s `Heading source` cell. Reversible: neither carries a value a step substitutes.
- Task 9: row `UR-A`'s **Commit staging.** bullet, which the plan neither keeps nor cuts, stays in a shorter form, matching row `A`'s. Reversible: wording only.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/plugin.md. Its rules that a shared module names its own citers (`## Cores, forks and the single-owner rule`, `## Registries — a name routed to an implementation`, and the shared-module row of `## What accompanies a new unit of each kind`) no longer hold for agent_return_contract.md, run_reports.md, main_repo_resolution.md, probe_route.md, unit_loop_core.md and dispatch_discipline_instructions.md, whose lists move to docs/instruction-files.md. The same document cites mode_contract.md → `### Sanctioned cross-fork anchors` and `## Which files use this` for lists that move there too, and rule (4) for the literal classes a core may not hold. The restatement would name docs/instruction-files.md sections 1 and 2 as the home of those lists and state the binding and core-literal rules itself; the story index quotes the text under **Owed after the merge**. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — its statements that a shared module lists its own citers, that mode_contract.md carries the list of binding files and the sanctioned fork-to-fork citations, and that the dispatch policy carries its own activation list stop being true, because this branch moves those lists to docs/instruction-files.md. The restatement would point at docs/instruction-files.md sections 1 and 2, and carry the binding-minting and literal-free core rules quoted under the story index's 'Owed after the merge, by hand'. Route: a supervised /devscene:analyze plugin re-run or a hand edit after the merge.
  - plan writer: stale-rule: .claude/context/plugin.md — its statements that a shared module lists its own citers, that fork-to-fork citations and the binding files are listed in mode_contract.md (including a new core's entry in `## Which files use this`), and that the receiving-side roster section states its exclusions stop being true, because this branch moves those lists and notes to docs/instruction-files.md. The restatement points at docs/instruction-files.md sections 1, 2 and 6; the story index quotes the replacement text for the citer, fork-citation and binding rules under **Owed after the merge, by hand.**, but not yet for the new-core entry or the exclusions. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit after the merge.
  - plan writer: stale-rule: .claude/context/plugin.md — its statements that a shared module lists its own citers, and what it says about the fork-to-fork citations and minting a binding, no longer match once those notes move to docs/instruction-files.md. The restatement would say that docs/instruction-files.md sections 1 and 2 hold the citer lists and the kept fork-to-fork citations, and would carry the binding-minting rule itself; the exact wording is in the story index under 'Owed after the merge, by hand'. Route: a supervised /devscene:analyze plugin re-run or a hand edit.
  - branch-reviewer: stale-rule — `.claude/context/plugin.md`: the rule that a shared module names its citers itself, and the statements that depend on it or on the lists this branch moved to `docs/instruction-files.md`. They are: `## Naming` (the `## Which files use this` citation still resolves, but that section now holds only the two item loops); `## The sections an asset carries` (the receiving-side roster "also states its exclusions"); `## Cores, forks and the single-owner rule` (the opening statement that the mode contract's numbered rules bind every instruction file, rules 2 to 5 as summarised there, the fork-to-fork list under `### Sanctioned cross-fork anchors`, the flows `## Which files use this` "does not list", and the citer-list bullet); `## Registries — a name routed to an implementation` (the `mode_contract.md`, `## Who may cite this` and `## Activation` entries); and `## What accompanies a new unit of each kind` (the instruction-core row's entry in `## Which files use this` and "every literal class rule (4) names", and the shared-module row's roster). The story index's **Owed after the merge, by hand** list does not name the exclusions, the instruction-core row or the "does not list" sentence. Follow-up: a hand edit, or `/devscene:analyze plugin`.
  - branch-reviewer: stale-rule — `.claude/context/conventions.md`: `## Commit-message policy`, the **Re-derive that list, never carry it over** paragraph, says `chore: Flow progress P0 for <branch>` is a worked instance in `plugin/instructions/autonomous_pause_and_ledger.md`. This branch removed it, and no file under `plugin/instructions/` carries that string now. Follow-up: a hand edit that drops the clause, or `/devscene:analyze general`.
  - skeptic-reviewer: stale-rule — .claude/context/plugin.md: its rules that a shared module names its own citers (`## Cores, forks and the single-owner rule`, `## Registries — a name routed to an implementation`, and the shared-module row of `## What accompanies a new unit of each kind`) no longer hold for the modules whose lists moved to docs/instruction-files.md. The same document still sends readers to mode_contract.md → `### Sanctioned cross-fork anchors` and `## Which files use this` (a new core's entry and the flows it does not list included) and to dispatch_discipline_instructions.md → `## Activation` for lists that moved, says the receiving-side roster section states its exclusions, and cites mode_contract.md rules (3) and (4) for binding-minting and core-literal rules now stated in docs/instruction-files.md section 2. The story index's 'Owed after the merge, by hand' list does not cover the new-core entry, the flows not listed, or the exclusions. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit after the merge.
  - skeptic-reviewer: stale-rule — .claude/context/conventions.md: `## Commit-message policy`, the 'Re-derive that list, never carry it over' paragraph, leaves out `chore: Flow progress P0 for <branch>` as a worked instance in plugin/instructions/autonomous_pause_and_ledger.md under script-driven planning; this branch removed that instance, so the exclusion names text the file no longer carries. Follow-up: a supervised `/devscene:analyze general` re-run or a hand edit that drops that clause.
