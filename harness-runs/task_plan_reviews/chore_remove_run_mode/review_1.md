# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **The walker doc's new note says the walker no longer reads the ledger, which Tasks 19 and 13 contradict** — `task_18_plan.md`
   Task 18 was not updated for the round-0 revision. That revision added Task 19, whose `HarnessPredicateHost` answers `ledger_<p1|p2|p3>_skipped` from the ledger's planning marks. Task 1's graph asks `ledger_p2_skipped` at `ui_writer`, and Task 13 keeps the pattern (its Goal: "`ledger_<p1|p2|p3>_skipped`, Task 19's, read from the flow-progress ledger's planning marks"). Task 18 still says otherwise in three places:
   - **Depends on:** "Task 1: … so the walker reads nothing from the ledger".
   - **Depends on:** "Task 13: the predicate host answers `phase_<p>_off` only".
   - The first `docs/flow-graph-walker.md` note: "the walker no longer reads the ledger at all. Its predicate host answers `phase_<p>_off` from `devscene.config.json` only, so **Which record wins.**'s 'reads nothing from the ledger but its run-mode block' now reads 'reads nothing from the ledger'".

   `docs/flow-graph-walker.md` → `### Item 3a` → **Which record wins.** really does say "the walker reads no plan artifact, and reads nothing from the ledger but its run-mode block". Planning sessions read that paragraph as the record of what the walker reads.
   **Raised against:** "the walker no longer reads the ledger at all. Its predicate host answers `phase_<p>_off` from `devscene.config.json` only"
   **Must hold:** Every statement Task 18 asks to be written about what the walker and its predicate host read agrees with Tasks 19 and 13. After this branch the host answers `phase_<p>_off` from `devscene.config.json` and `ledger_<p1|p2|p3>_skipped` from the ledger's planning marks. It reads nothing from the `## Run mode` block. Task 18's **Depends on:** entries say the same.
   **Class:** Wrong build
   **Failure:** If the Task 18 implementer appends the `### Item 3a` note as written, then `docs/flow-graph-walker.md` records that the walker reads nothing from the ledger and that its host answers `phase_<p>_off` only. Meanwhile `devscene-flow-host/src/devscene_flow_host/host/predicates.py`, as Tasks 19 and 13 leave it, reads the ledger's `P2` mark on every arrival at `ui_writer`. The two tasks contradict each other in the shipped tree.
   **Fix:** In `task_18_plan.md`:
   - Restate the two **Depends on:** bullets for Task 1 and Task 13 to name `ledger_p2_skipped` / `ledger_<p1|p2|p3>_skipped`, and add Task 19 to the list.
   - Reword the `### Item 3a` note to the true change: the walker no longer reads the ledger's `## Run mode` block. It reads only the planning marks, through `ledger_<entry>_skipped`. So **Which record wins.**'s clause now reads "reads nothing from the ledger but its planning marks".

2. **The autonomous planning fork and its entry command drop the run-mode UI-test variant but never add the seeded-`P2` state that Task 4 keeps** — `task_5_plan.md`
   Task 4 keeps four UI-test terminal states in the core: `PASS`, the No-UI short-circuit, the seeded `P2` (`ui_test: skipped — P2 was seeded [-] when the ledger was created`), and the loop not running because `phases.qa` is `false`. Two of those are the loop never running. Task 5 was not updated for that revision:
   - In `### <terminal_handoff> — no approval gate`, it removes the fourth variant ("when that loop never ran because `qa` is among the recorded skipped ids, emit `ui_test: skipped by run mode` …"). It adds nothing for the seeded `P2`. `plugin/instructions/task_plan_writing_instructions_autonomous.md` is the fork that creates the ledger, so it is exactly the fork that resumes a pre-branch ledger holding `- [-] P2.`. Its own **Resume-from-ledger (planning)** already skips the UI-test loop on a `[-]` `P2`.
   - Its `branch-start-plan-autonomous.md` step-5 edit says the core enumerates "**three**, one of which is that loop never running at all (`phases.qa` is `false`)". Task 4 leaves four in the core, two of them never-running. That sentence points the reader at the core ("read the condition there; it … enumerates the UI-test-plan loop's **four**").
   **Raised against:** "Step 5: the UI-test-plan loop's terminal states become \"**three**, one of which is that loop never running at all (`phases.qa` is `false`)\"." / "the variant \"when the UI-test loop never ran because `qa` is among the recorded skipped ids, emit `ui_test: skipped by run mode` …\", with the clause that introduces it"
   **Must hold:** After Task 5, the autonomous fork's convergence-summary bullet names a variant for every UI-test terminal state the core (per Task 4) enumerates, the seeded `P2` included, worded as the core's `## Convergence` words it. `branch-start-plan-autonomous.md` step 5 states the same count of terminal states as the core, and names the same never-running states.
   **Class:** Wrong build
   **Failure:** If the Task 5 implementer applies the `<terminal_handoff>` and step-5 edits after Task 4, then:
   - the autonomous fork's convergence summary has no line for a resumed run whose UI-test loop was skipped because the ledger already held `P2` `[-]` with `phases.qa` `true`;
   - `branch-start-plan-autonomous.md` says the core enumerates three UI-test terminal states, one never running, while `task_plan_writing_instructions_core.md` enumerates four, two never running.
   **Fix:** In `task_5_plan.md`:
   - In the `<terminal_handoff>` bullet edit, replace the run-mode variant with the seeded variant: when the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped`), emit `ui_test: skipped — P2 was seeded [-] when the ledger was created`. No writer ran, so it never borrows the `no_ui` wording or a writer's `reason`.
   - Make the step-5 edit say the core enumerates **four**, two of which are the loop never running: `phases.qa` is `false`, or the ledger already held `P2` `[-]`.
   - Add Task 1's seeded-skipped report to **Depends on:**.

## Should Fix
- **Story index → `## Context` → Ordering ("The `cli` tasks run next: … while the host still accepts both").** That sentence states that the intermediate tree stays coherent, and Task 1's graph change breaks it for the flow host's own suites. Three cases fail from Task 1 until Tasks 11 and 13 land, and no task between them edits those files:
  - `devscene-flow-host/tests/test_walking.py` → `test_the_ledgers_run_mode_wins_over_phases_on_and_the_argument` asserts `SkipPassage("business_parity_review", "passed-by-exclusion")` on the real graph;
  - `test_walking.py` → `test_an_unanswerable_predicate_refuses_and_writes_nothing` expects a refusal naming `run_mode_skips_parity`;
  - `devscene-flow-host/tests/test_flow_walker.py` → `test_an_unresolved_run_mode_is_refused_with_the_hosts_reason`.

  The same gap opens from Task 9 to Task 12: `core_agreement.py` → `_run_mode_violations` refuses on every graph once `run_mode_instructions.md` is gone. Task 9 names that one. No unit's own run or tree-guard run reaches any of these suites, and the branch end state passes, so this is not a Must Fix. The index should still name these windows beside the Task 9/10 one, rather than state that the order is coherent.
- **`task_15_plan.md`** — "Remove any import (`Literal`) the deletions leave unused" still names `Literal` as its example. `records/ledger.py` keeps using it in `PlanningMark` and `LedgerMark` (carried over from round 0).
- **`task_16_plan.md`** — The README opening-paragraph edit ("answers the planning graph's phase predicates") drops the ledger predicate that Task 16's own **Predicates.** edit adds. The opening should name both kinds: phase and ledger-mark predicates.

## Nice to Have
- **`task_18_plan.md`** — The `## 3.` **Superseded** note says case `(6)` of `cli/test/flow-walker.test.mjs` pins that a pre-branch `- skipped: parity` line changes nothing. In Task 1 that claim is case `(5)`'s title, and `(6)` pins the configuration skip. Cite `(5)`, or both.
