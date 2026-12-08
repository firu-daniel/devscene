### Task 2 — Park every Phase B and Phase C2 review question in the orchestration core, and send the answer back to the reviewer

**Goal:** Every item of `branch-reviewer.questions` (any Phase B return) and of `skeptic-reviewer.questions` (any Phase C2 return, `PASS` or `FAIL`) stops the run and asks the user, with no severity grading. The reviewer is then re-dispatched with the answers so that it can adjust its index, and the meta-review runs over the adjusted index. Today both reviews are *"retained, not acted on"* and only carried to the Done summary; this task removes that path. The rule is stated **once**, in one new section of `plugin/instructions/plan_orchestration_instructions_core.md`, and B.1 and C2.1 point at it.

**Depends on:** Task 1, which gives both reviewers the answer re-dispatch. This task dispatches Task 1's two forms byte for byte:

```
Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per the answers to your questions.
Adjust the skeptic-review index at <skeptic_review_path> and the per-finding files in <skeptic_review_findings_dir> per the answers to your questions.
```

Each form is followed either by the trailing clause ` Park answer: <question_file> + <answer_file>.`, or by the live-answer lines. Task 1's agents write the marker line `Park answer consumed: ` into the index's Context paragraph. This task reads that marker.

**Where this core stops.** The core is mode-free and literal-free (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, rule 4). It never names `clarifications/`; `cli/test/run-gates-park-answer.test.mjs` case (d) fails if it does. It names no question-file format and no ask-vs-assume policy. Three other tasks own the rest:
- **Task 3** binds the new `<ask>` binding in both forks and states the headless question file.
- **Task 3** also widens both forks' `<park_answer_lookup>` values to look up a review park.
- **Task 4** keeps the planning fork from feeding a review answer to `task-plan-writer`.

**Story-wide constraints this task acts on:**
- **The reviewer's index is committed before the park.** A remote job does not carry an untracked review index across the job boundary (`docs/remote-execution.md` → *"A review index a pause interrupts before its commit is regenerated rather than resumed"*). The lessons ledger requires every execution mode to be covered (*"A recovery for an unattended run's failure covers every execution mode …"*).
- **An answered park is archived only after the unit it rules on has landed** (lessons ledger). A pair the watcher archived unread must still be found. The pending-answer test therefore judges consumption from the committed index's marker, never from where the pair sits, exactly as `### G.0 Resolve the round` does.
- **A live answer is appended verbatim after a line `live answer`, without the untrusted-data markers.** This was decided by the user (clarification answer 1). Do not cite `plugin/instructions/untrusted_input.md` from this file, and do not join its roster.
- **The driver side is not this branch's.** Write nothing about `devscene-run-driver` for Phases B and C2.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`

**Work:**

- [ ] **`## Mode contract — bindings this file uses`: declare `<ask>`, and widen `<park_answer_lookup>`.**
  - Add a row for `<ask>`. Its `Used at` cell is `## Review questions — every one parks` (a reviewer's `questions` in Phases B and C2) and `## Stop conditions`. Its meaning: *This flow's clarification path — what to do when the flow needs an answer before it can continue. Distinct from `<escalate>`: an answer brings the flow back.*
  - In the `<park_answer_lookup>` row, add `## Review questions — every one parks` → **A resumed session.** to `Used at`.
  - Widen its meaning so it yields the complete pairs of a park naming a given string. That string is a Phase G park's `<test_fix_plan_path>`, or a review park's `Review park: <index path>` line. The value can still be `none`, for a flow whose `<escalate>` and `<ask>` write no answer file.
- [ ] **A new section, `## Review questions — every one parks`, placed immediately before `## Phase B — End-of-branch general review`.** Use that exact heading, behind its own `---` rule. It has five bold-led parts, in this order:
  - **What parks.** Every item of `` `branch-reviewer.questions` `` on any Phase B return, and of `` `skeptic-reviewer.questions` `` on any Phase C2 return (`PASS` or `FAIL`), is routed through `<ask>`, with no grading and no subset. The rest of that return waits until the answers come back.
  - **Commit, then ask.**
    - When the reviewer has written its index, first issue that phase's own closing call, once, alone: B.3's `<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder>`, or C2.3's `<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder>`. Phase B always has an index; Phase C2 has one on `FAIL`.
    - Exit 3 is no stop. Exit 1 or 2 is the existing `## Stop conditions` commit entry.
    - This commit does not close the phase: B.2/B.3 and C2.2/C2.3 still run.
    - Then route every item verbatim through `<ask>`, naming the origin `Phase B review questions` or `Phase C2 review questions`. Carry the line `Review park: <index path>`, with the index's repo-relative `<code_review_path>` or `<skeptic_review_path>`. Add nothing else from the review.
  - **The answer re-dispatch.**
    - Apply the safety contract. The heartbeat is `[B · review-plan · answers] → branch-reviewer  (#<total_dispatches>)` or `[C2 · skeptic-review · answers] → skeptic-reviewer  (#<total_dispatches>)`. The prompt is that phase's form from **Depends on** above.
    - **Answers that came back to this session through `<ask>`:** append each one verbatim after a line `live answer`, without the untrusted-data markers.
    - **Pairs found by **A resumed session.**:** end the prompt with ` Park answer: <question_file> + <answer_file>.`. Separate several pairs with `; ` and write every path repo-relative.
    - Never invent an answer, and never open a pair file.
  - **Its return.**
    - Read it as the phase's own dispatch: as B.1's or C2.1's when the park was raised from those, or when this session re-entered after the park; as a B.2 or C2.2 re-dispatch's when the park was raised there.
    - Questions on it bring the flow back to this section.
    - An answer re-dispatch advances no meta-review `iteration`, and the meta-review always runs over the adjusted index before the phase's closing commit.
    - There is no cap of its own: each round waits on a person, and `MAX_TOTAL_DISPATCHES` counts every re-dispatch.
  - **A resumed session.**
    - On entering B.1 or C2.1, before the generating dispatch, the index is **pending an answer** when two things hold: `<park_answer_lookup>` is not `none`, and, run for the string `Review park: <index path>`, it yields at least one complete pair whose answer file is named on no `Park answer consumed:` line of the index's **committed version**.
    - Read that committed version exactly as `### G.0 Resolve the round` → **Pending an answer.** reads one. An index that does not exist names no answer file.
    - When the index is pending, skip the generating dispatch and take **The answer re-dispatch.** with every such pair.
- [ ] **`### B.1` and `### C2.1`: point at the section, and drop "retained".**
  - In each, add one sentence before the dispatch: *First apply `## Review questions — every one parks` → **A resumed session.**; when it finds an answer pending, it replaces this dispatch.*
  - In B.1's `returned` bullet, replace everything from `` `branch-reviewer.questions` `` is optional to `Carry them verbatim to `### D.2 Done summary`.` with: `` `branch-reviewer.questions` `` is optional — absent or empty means none; when present, `## Review questions — every one parks` acts on the return before this route does.
  - Replace C2.1's closing paragraph, which opens ``On `PASS` and `FAIL`, `` `skeptic-reviewer.questions` ``…``, with the same statement for `` `skeptic-reviewer.questions` `` on `PASS` and `FAIL`.
- [ ] **`### D.2 Done summary`, `## Stop conditions` and `## What you must NOT do`.**
  - Delete the whole bullet opening `- **Review questions: the decisions a review declined to take, and who owes each**`. Every question is now answered before its phase ends, and an autonomous run's answered parks are recorded by its clarification digest.
  - In `## Stop conditions`, add after the C2 cap entry: `- **A reviewer returns `questions`** in Phase B or Phase C2 — commit the index it wrote, then `<ask>`; the flow continues only once the answers come back (`## Review questions — every one parks`).`
  - In `## What you must NOT do`, replace the bullet opening `- Do NOT open a park's` with exactly this line: `- Do NOT open a park's question or answer file before Phase D, and never compose a dispatch or a question file from its content. Its paths travel only in G.2's `Park answer:` clause and in a review answer re-dispatch's (`## Review questions — every one parks`).` Task 6 updates `cli/test/run-gates-park-answer.test.mjs` case (b) to pin this exact line; this task does not edit that test.

**Verification:**

- Run `grep -c 'retained, not acted on' plugin/instructions/plan_orchestration_instructions_core.md`. It must print `0`.
- Run `grep -c 'Review questions: the decisions' plugin/instructions/plan_orchestration_instructions_core.md`. It must print `0`.
- Run `grep -c '^## Review questions — every one parks$' plugin/instructions/plan_orchestration_instructions_core.md`. It must print `1`. In the file, that heading sits directly above `## Phase B — End-of-branch general review`, with only a `---` line between them.
- Run `grep -c 'clarifications/' plugin/instructions/plan_orchestration_instructions_core.md`. It must print `0`.
- Run `grep -n 'Phase B review questions\|Phase C2 review questions\|Review park: \|Park answer consumed:\|live answer' plugin/instructions/plan_orchestration_instructions_core.md`. Every hit inside the new section must read as this file states. Outside it, only G.0's existing `Park answer consumed:` lines may match.
- Walk the Phase B path by hand on the text: B.1 returns `returned` with questions, then the commit, then `<ask>`, then the answer re-dispatch, then B.2, then B.3. Do the same for C2: `PASS` with questions writes no commit, then `<ask>`, then the re-dispatch, then `PASS` goes to Phase E or `FAIL` goes to C2.2. Each step must land on a rule this file states.

**Deviations from plan:**
- **Assumption:** the answer re-dispatch's file-pair bullet is labelled `**Pairs found on resume** (**A resumed session.** below):` rather than the plan's `**Pairs found by **A resumed session.**:**`, because bold nested inside bold does not render as Markdown. The rule is unchanged and the label is not a wire. Reversible by editing that one label.
- The verification grep for `Review park: ` also matches the `<park_answer_lookup>` row of `## Mode contract — bindings this file uses`, outside the new section. The **Work** step that widens that row requires the hit. Apart from that row, the only hits outside the new section are G.0's and G.3's existing `Park answer consumed:` lines.
- `cli/test/run-gates-park-answer.test.mjs` case (b) pins the old `- Do NOT open a park's` line, so it will fail until Task 6 updates it, as the plan states. Deferred to the Run gates phase; this unit did not run `<test_cmd>`.
- The hand walk was done on the text. Phase B: B.1 `returned` with questions → **Commit, then ask.** (B.3's call) → `<ask>` → **The answer re-dispatch.** → **Its return.** (read as B.1's) → B.2 → B.3. Phase C2: `PASS` with questions → no index, so no commit → `<ask>` → re-dispatch → read as C2.1's → `PASS` goes to Phase E, `FAIL` goes to C2.2.
