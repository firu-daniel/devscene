# Run summary — chore_planning_instructions_minimal_prose

## Task run

**Outcome:** ready for review — 56 commit(s) on chore_planning_instructions_minimal_prose ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 18 of 18 done (300 of 300 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 8 of 8 findings fixed
- **Skeptic review:** 4 of 4 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/chore_planning_instructions_minimal_prose/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/chore_planning_instructions_minimal_prose.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 3: in the `<scripts_dir>` rows of `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md` and `improvement_observations_instructions.md`, the outer-loop-scripts sentence is reworded to ``The one script this file names by path, `commit-on-branch.sh` in `## Commit mechanics`, runs the `push-branch.sh` beside it under `--push`.`` rather than cut whole. The plan cuts the `--push` tail only in the two planning forks, and the kept next sentence, `It is invoked under <MAIN_REPO> …`, needs the script named before it. Reversible: one sentence per file.
- Task 8: `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 1 and `## Substitution table` row `A` also say where the readiness section sits and that there is no `## Tasks` section, in their own words. They are not copies of the clause cut here, so they are left alone; cutting them later is a wording edit.
- Task 9: the bold label of the seeded-`P2` paragraph, `A seeded `P2` is a third terminal state.`, became `A seeded `P2`.`: it ranked the state as the cut sentence did, and nothing under `plugin`, `cli`, `devscene-flow-host` or `docs` quotes it. Reversible wording.
- Task 14: the refused-probe paragraph states that a readable log with no bind or exit error lets the flow go on to step 4. The old text only implied it; reversible by deleting one clause in the core and in QT.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/plugin.md → the rule opening "A shared module is pointed at and never restated, and names its citers itself." It cites plugin/instructions/review_files.md and plugin/instructions/untrusted_input.md → "## Who may cite this" as the source for "an edit that rewords or moves a heading updates every member". Task 3 cuts that sentence from both files. The rule still holds, but those two files will no longer state that half of it. The restatement would keep the rule and cite the two sections only for the citer list. Route: a supervised /devscene:analyze plugin re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` cites `## Who may cite this` in `plugin/instructions/review_files.md` and `plugin/instructions/untrusted_input.md` as the source for "an edit that rewords or moves a heading updates every member". Task 3 cuts that sentence from both files, so the citation no longer holds for that half of the rule. The restatement would keep the rule as the conventions document's own and cite the two sections only for the roster. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
