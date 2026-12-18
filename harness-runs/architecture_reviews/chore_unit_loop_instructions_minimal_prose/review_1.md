# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`chore_unit_loop_instructions_minimal_prose_story_plan.md` — the "Owed after the merge, by hand" list does not cover every rule in `.claude/context/plugin.md` this branch makes stale.**
   The three quoted texts replace the shared-module citer rule, the fork-to-fork citation rule and the binding and core-literal rules. Three other statements in `.claude/context/plugin.md` also lose what they cite:
   - `## The sections an asset carries` says the `## The receiving side — the roster that carries the backstop` section "also states its exclusions". Task 10 cuts both exclusions, and Task 2 records them in `docs/instruction-files.md` section 6.
   - `## What accompanies a new unit of each kind`, row *An instruction core*, requires "its entry in `## Which files use this`". Task 6 reduces that section to the sentence about the two item loops, and Task 1 moves the list to `docs/instruction-files.md` section 2.
   - `## Cores, forks and the single-owner rule` uses the same section's list to say which flow families it covers ("which `plugin/instructions/mode_contract.md` → `## Which files use this` does not list").

   The run's `corpus_staleness` entries name the moved list of binding files in general terms, but not the new-core row or the exclusions. The task prompt asks for a rule that belongs in that document to be quoted in full.
   **Fix:** add the replacement text for these three statements to the owed list: a new core's entry joins `docs/instruction-files.md` → `## 2. The mode contract`, and the two exclusions are stated or pointed at in section 6.

## Nice to Have

1. **`task_1_plan.md` — the number of tests Task 3 changes is wrong.** "Task 3 points three tests at the rosters written here" disagrees with `task_3_plan.md`, whose Targets list two, and with Task 1's own last Work bullet, which says "both tests". Say two.
