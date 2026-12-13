# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_18_plan.md` — the user-review fork is told to take a rule from the task fork, a fork→fork citation no sanctioned class covers**
   Offending file: `task_18_plan.md`. Rule source: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` (*"A fork→fork citation is admissible only under a class … already names; anything else is a Must Fix"*), and `plugin/instructions/mode_contract.md` → `### Sanctioned cross-fork anchors`.
   The task puts the test for a counted QA round (the round folder holds a merged `qa_review_<iteration>.md`; a folder without one is not a failing round) in `plan_orchestration_instructions_autonomous.md` → `## Override I` (b), then has `user_review_fixes_instructions_autonomous.md` point there for it. Both files are forks. `## Override I` is not on the closed list: class (i) covers the two `## Override 2` sections, (i-b) the clarification channel and ask-vs-assume sections, (ii) the clean-tree invariant and commit-point ownership, (iii) readership statements that take no rule. The user-review fork's existing mention of the task flow's `Override I` only calls itself its analogue and takes no rule from it.
   **Raised against:** "The user-review fork's **QA rounds** bullet: the same test for a counted round folder, by pointer where the task fork already states it."
   **Must hold:** The rule for which QA round folder counts has one owner both autonomous forks may cite, and neither fork takes it from the other.
   **Class:** Broken contract
   **Failure:** If the implementer does the step "by pointer where the task fork already states it", then `user_review_fixes_instructions_autonomous.md` carries a fork→fork citation of `## Override I` that none of the classes in `mode_contract.md` → `### Sanctioned cross-fork anchors` covers, which that file grades a Must Fix.
   **Fix:** In `task_18_plan.md`, state the test once in `plugin/instructions/improvement_observations_instructions.md`, already a target of this task, where it describes the **round-suffixed folder** shape. Both forks already read that module and take their counting method from it. Change the `## Override I` (b) bullet and the user-review fork's **QA rounds** bullet so each points at that module for the test, and remove "by pointer where the task fork already states it".

2. **`task_5_plan.md`, `task_6_plan.md`, `task_16_plan.md`, `task_17_plan.md`, `task_18_plan.md` — the new module's roster lists four documents no task tells to cite it**
   Offending files: the roster in `task_5_plan.md`, and the tasks that edit the four documents. Rule source: `.claude/context/plugin.md` → `## What accompanies a new unit of each kind`, the row *A shared instruction module* (the module carries the roster of the documents that point at it).
   Task 5 fixes a roster of 16 documents "Tasks 6–18 make a citer". For four of them no Work bullet adds a pointer to `review_files.md`:
   - `user_review_fixes_instructions_core.md`: Task 6's `### D.2 Done summary` bullet and Task 16's QA.1+ bullet name none.
   - `qa_test_instructions.md`: Task 16's bullet names none; the module appears only under **Depends on:**.
   - `autonomous_pause_and_ledger.md`: Task 17's two bullets for it name none; its one "by pointer to `review_files.md`" is in the bullet for **Zero-finding rounds**, which is in the autonomous fork.
   - `improvement_observations_instructions.md`: Task 18's bullet names none.

   Task 30 asserts that the files naming `review_files.md` equal the roster, both ways, and its only target is the new test file, so it may not repair a mismatch. In the other direction, Task 18 tells the two flow documents under `plugin/docs/` to agree with `review_files.md` → `## The verdict`; a pointer added there is a citer the roster lacks.
   **Raised against:** "a roster naming every document Tasks 6–18 make a citer"
   **Must hold:** Every document on the `review_files.md` roster is given its pointer by a Work bullet of the task that edits it, and no document off the roster gains one.
   **Class:** Broken contract
   **Failure:** If the implementer of Task 30 runs "equal its `## Who may cite this` roster, both ways" over Tasks 6, 16, 17 and 18 built as written, then the citation check fails on four rostered documents that name no `review_files.md`.
   **Fix:** Add an explicit pointer to the owning Work bullet of each document: Task 6 (`### D.2 Done summary`) or Task 16 (QA.1+) for `user_review_fixes_instructions_core.md`; Task 16 for `qa_test_instructions.md` (→ `## The saving rule`); Task 17 for `autonomous_pause_and_ledger.md` (→ `## Reading a saved review`); Task 18 for `improvement_observations_instructions.md` (→ `## A file with no finding`). Where a document needs no pointer, drop it from Task 5's roster instead. In Task 18, say that `AUTONOMOUS_FLOW.md` and `AUTONOMOUS_FLOW_WHITEBOARD.md` gain no citation of the module, or add them to Task 5's roster.

## Should Fix
1. **`task_29_plan.md` — the README's layer table and module list are left describing removed and changed names.** `devscene-flow-host/README.md` → `## The layers` lists `FLIP_REVIEW_ENTRY` and `PASS_QUESTIONS_OUTCOME` in its `host` row, and `is_tracked` and `committed_text` in its `records` row, where Task 19 adds `committed_files`. The module list says `host/stale_review.py` "removes an untracked review index and findings folder", which Task 19 changes to restoring the committed state. No Work bullet names these places. The task's verification pattern catches `PASS_QUESTIONS`, but it has only the lower-case `flip_review_entry`, so `FLIP_REVIEW_ENTRY` would survive it. Add a bullet for the two table rows and the module-list sentences, and add `FLIP_REVIEW_ENTRY` to the pattern. This text only describes the package, so no step fails.
