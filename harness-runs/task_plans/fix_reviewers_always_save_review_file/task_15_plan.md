### Task 15 — Commit and route every verdict in Phases B.2, C2 and G.2

**Goal:** The orchestration core states that a meta-review, a skeptic review and a test-fix-plan review save a file on a pass, and commits each one.

**Depends on:** Task 14, which edits other sections of the same file; Task 5 — `plugin/instructions/review_files.md`; Tasks 7, 9 and 10 — `architecture-reviewer.findings_file`, `skeptic-reviewer.index_path` and `review-plan-reviewer.findings_file` are present on `PASS` and `FAIL`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — the `## Setup` path table, `## Phase B`, `## Phase C2` and `## Phase G` only.

**Work:**

- [ ] `## Setup` table: the `<skeptic_review_path>` row's *"(will be created later, only if the skeptic finds something)"* becomes created by every skeptic review.
- [ ] B.2 and C2.2: the meta-reviewer saves its file every time, findings or none; `PASS` means no Must Fix and breaks the loop without re-dispatching the review's author, whatever Should Fix or Nice to Have the file holds. B.3 and C2.3 already pass `--extra` unconditionally; their text says the passing meta-review's file is committed by it. Leave the fenced dispatch blocks and the two `Adjust the … per findings at <findings_file>.` sentences byte-identical: the run driver and its tests read them.
- [ ] C2.1: the parenthesis as in Phase A2 — the index is written every time, the folder with the first finding. `PASS` on this dispatch → C2.3's commit, then Phase E, with no meta-review and no fix loop. `FAIL` (any net-new finding, `must_fix_count` `0` included) → C2.2. A C2.2 re-dispatch returns to C2.2's loop on either. Questions on either act first, as today.
- [ ] The C2 driver paragraph: a question-free `PASS` commits the index with `--flip C2g`, then ticks `C2m` and `C2f`, each alone. Questions on either verdict commit the index with no `--flip`, push, and park. Replace the *"one exception"* about a `PASS` while git tracks the index with the general rule: a `PASS` over an index that lists a finding is read as `FAIL` (`review_files.md` → `## Reading a saved review`), so committed findings whose answer added nothing still get C2.2 to C2.4. Remove *"A `PASS` that leaves an index git does not track fails."* Before either dispatch the driver restores the index and its findings folder to what the branch has committed, which removes them when it has committed neither. Say the same of the B driver paragraph's removal sentence.
- [ ] G.2.1 and G.3: the gate saves a file on every review, so a gate that passed has one for G.3's `--extra` to commit. Rewrite *"a gate that passed on iteration 0 with no finding at all created no `<test_fix_review_folder>`"*; a plan returned with `fixable` `0` still never reached the gate, so the skip-with-a-warning sentence stays for it.

**Verification:**

- `git grep -nE "agent wrote no file|created no .<test_fix_review_folder>|only if the skeptic finds something" -- plugin/instructions/plan_orchestration_instructions_core.md` returns no hit, and *"only when it has findings to write"* remains in Phase E alone, which Task 16 edits.
- The `iteration >= 5` caps and the next-free-index rule are unchanged.
