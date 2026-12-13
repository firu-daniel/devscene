### Task 14 — Commit and route every verdict in Phases A1.5 and A2 and in the review-question section

**Goal:** The orchestration core commits the parity and architecture reviews whatever their verdict, opens the fix loop only on a `FAIL`, and commits a reviewer's index before every question park.

**Depends on:** Task 5 — `plugin/instructions/review_files.md` (`## The saving rule`, `## The verdict`, `## Reading a saved review`); Tasks 7, 8 and 9 — `architecture-reviewer.findings_file`, `business-parity-reviewer.findings_file` and `skeptic-reviewer.index_path` are present on `PASS` and `FAIL`, and `must_fix_count` may be `0`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `## Phase A1.5`, `## Phase A2` and `## Review questions — every one parks` only. Task 15 edits Phases B, C2 and G, and Task 16 Phase E.

**Work:**

- [ ] A1.5.1 and A2.1, the creates-the-folder parenthesis: the reviewer writes the index on every review and creates the findings folder with its first finding; keep the instruction not to `mkdir -p`. Leave each fenced dispatch block byte-identical: the run driver cuts it as its prompt.
- [ ] A1.5.1 and A2.1, the return arms: `PASS` (the index lists no finding) → commit it at A1.5.2 / A2.2, then the next phase with no fix loop. `FAIL` (any finding, whatever its grade; a `must_fix_count` of `0` included) → commit, then A1.5.3 / A2.3. Point at `review_files.md` → `## Reading a saved review` for a verdict the index contradicts. The `blocker` arm is unchanged.
- [ ] A1.5.2 and A2.2: the same `<commit_call>` on either verdict; on `PASS` it stages the index alone. The phase introductions' *"On FAIL the fixes loop back … until the branch passes"* stays true and may stay.
- [ ] The two driver paragraphs (*"On the opt-in script-driven planning path no session runs this phase …"*): on either verdict the driver commits the index with `--flip A1.5g` / `--flip A2g`; on `FAIL` it runs the unit loop's row, one `review_item` commit per finding; then it ticks `A1.5f` / `A2f`. A `PASS` dispatches no implementer.
- [ ] `## Review questions — every one parks` → **Commit, then ask.**: the reviewer always wrote an index, so the phase's closing call always comes first. Remove the *"on `FAIL` in Phase C2"* condition. In **Its return.** and **A resumed session.**, an answer re-dispatch returning a question-free `PASS` over an index with no finding commits it and closes the phase, and *"A missing index names no answer file"* stays for an index not yet committed. Keep byte-identical the origins `Phase B review questions` and `Phase C2 review questions`, the `Review park: <index path>` line, the fenced `Adjust the …` lines and ` Park answer: <question_file> + <answer_file>.`: `devscene-flow-host/tests/test_review_literals.py` compares them.

**Verification:**

- Within the three sections, `git grep -nE "agent wrote no file|only when it has findings to write" -- plugin/instructions/plan_orchestration_instructions_core.md` finds nothing.
- Each phase says what happens for no finding, for only Should Fix and Nice to Have, and for a Must Fix.
- Every `<agent>.<field>` citation names a field its schema declares for that outcome.
