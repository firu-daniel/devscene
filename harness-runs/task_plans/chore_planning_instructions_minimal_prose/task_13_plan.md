### Task 13 — Bring the orchestration core's setup and review phases to the bar

**Goal:** In the part of the core from its opening to the end of Phase C2, cut the run driver's behaviour, what each review hunts for, the argument for the dispatch ceiling, and reasons for the phase order. The reader is an orchestrator session running these phases.

**Depends on:** Tasks 5 and 9, which edited this file's shared blocks; leave them. Tasks 14 and 15 own Phase E onward.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; every fenced block; every heartbeat; the label `2. **Establish file paths.**` and, in its table, the `Placeholder` cells and the backticked paths; `MAX_TOTAL_DISPATCHES = 800`; `` `>= 5` `` under B.2 and C2.2; the two revision sentences opening `Adjust the`; in `## Review questions — every one parks`, the bold labels, both origins, the `Review park: <index path>` line with the index placeholders beside it, `live answer`, ` Park answer: <question_file> + <answer_file>.` and `Park answer consumed:`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`, from the top to the end of `## Phase C2`
- **FC** `plugin/instructions/user_review_fixes_instructions_core.md`, for three copies: the `MAX_TOTAL_DISPATCHES` bullet, the notes of its Setup step 2 table that repeat this file's, and the opening of `## Phase A`

**Work:**

- [ ] **Token table and Setup.**
  - `<default_branch>` row: keep that `origin/<default_branch>` is the diff base and the delivery count's base, that no step fetches it, and `Never a remembered branch name.` Cut the account of how the ref goes stale.
  - Delete this file's `<parity_vocabulary>` / `<reference_impl>` row: the openings of Phases A1.5 and C2, cut below, hold its only uses. Search the file for both tokens first.
  - `MAX_TOTAL_DISPATCHES` bullet: ``- `MAX_TOTAL_DISPATCHES = 800` — the ceiling on Agent dispatches across the session. If you hit it, halt.`` FC's bullet takes the same text with its own `450`.
  - Setup step 2: keep its first two sentences; cut the closing parenthesis. In the Notes column:
    - keep `<story_path>`'s rule for a missing file, `<qa_review_findings_dir>`'s and `<qa_fix_findings_root>`'s round suffix, and the two pointers to `#### Notes on the QA-review paths`;
    - cut every other note: what an index or folder contains, what a path mirrors, which step takes the next free index, where a file comes from, and that the test-fix paths are resolved again each round, which Phase G states. A row left with no note gets `—`;
    - replace every `(will be created later …)` with one line under the table: `A review, QA or test-fix path that does not exist yet is created by the phase that writes it; its absence is no missing-file stop.`
    - FC's table: cut the same notes from `<qa_review_path>`, `<test_fix_plan_path>` and the three test-fix rows after it, and add the same line. Keep `<gate_key>`'s rule for `<n>`, the two passed-in paths, and the `<round>` rules, which are that flow's own.
  - Binding table: in the `<escalate>` row, cut the sentences on Phase D, whose one escalation `## Stop conditions` lists.
  - `#### Notes on the QA-review paths`: cut the opening line. State once that the orchestrator assembles the round index `qa_review_<iteration>.md` in E.2, that the round suffix is in the folder name only, and that a per-test `qa-tester.findings_file` is not that index. Keep the per-dispatch file names and the two example paths.
- [ ] **Driver paragraphs.** Cut every paragraph opening `On the opt-in script-driven planning path` in Phases A, A1.5, A2, B, C and C2. `docs/flow-graph-walker.md` records that behaviour, and Task 18 confirms it. An engine session that starts after the driver finds the resolved entries in its ledger, which the autonomous fork's **Resume-from-ledger.** paragraph already tells it to skip.
- [ ] **Phases A, A1.5 and A2.**
  - Phases A: cut the sentences on what the cited file owns and that nothing is restated here. Do the same in Phase C and in FC's `## Phase A`, where the citation also keeps row `UR-A`'s `### Named exceptions`.
  - Phases A1.5 and A2, opening paragraph: keep when the phase runs and what follows it. Cut what it catches and why it comes before the next.
  - Phase A1.5, ledger paragraph: keep that a seeded entry is not re-entered, that the recorded `phases:` line is what D.2 reports from, and that a flow with no ledger notes the gate when it skips.
- [ ] **Phase B.**
  - B.1: cut the reason after `two-pass mode`, keeping what the argument triggers.
  - B.2: cut the first paragraph, which the `iteration = 0` line and the cap already state. In step 1 keep how `<meta_review_index>` is found and that it is never the loop counter; cut the rest of the explanation. Keep the argument paragraph's meaning of `review_path` and `findings_dir`.
  - B.3: in the parenthesis, keep `Pass --extra unconditionally: the wrapper skips an absent path with a warning.`
- [ ] **Phase C2.**
  - Opening: keep that it runs after Phase C and before Phase E and what follows it. Cut the list of flaw classes and the paragraph on why it runs after B and C.
  - C2.2: replace the first paragraph with `Meta-review the skeptic review as Phase B.2 meta-reviews the code review.` Make step 1's cut as in B.2.
  - C2.3: in the parenthesis, keep that `--extra` is passed unconditionally and that the fixed subject is reused as it is.

**Setup step 2, kept sentences and who needs them:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The first two sentences of the step | An orchestrator of the user-review family reading Phase E or G here, which would take this table's paths instead of its own core's. |
| `<story_path>`: the file must exist; if not, `<escalate>` naming `<planning_command>` | An orchestrator started on a branch with no plan, which would look for tasks in an empty index. |
| The round suffix of the two QA folders | An orchestrator on a re-test round, which would write over round 1's folder. |
| `<qa_review_path>`: never pre-computed as a literal | An orchestrator that fixes the path once in Setup and commits round 1's index on round 2. |
| The line under the table | An orchestrator that finds no review file before its phase and takes the missing-file stop. |

**`## Review questions — every one parks`, read against the bar with no cut found.** Each sentence has a reader: an orchestrator holding a reviewer's return with a question on it, which must commit before it asks and route the question ungraded; one that gets the answer in the same session, and one that finds it on disk after a resume, which send it in two different forms; and one that gets a clean `PASS` after the answer and must not start a fix loop.

**Verification:**

- Every literal listed above is still present, and no fenced line changed.
- Every token declared in the orchestration core's `## Resolved values` table appears in that file outside its own row. Search for each one.
- `git grep -n -F -e 'Nothing of the loop is restated here' -e 'hard ceiling on Agent dispatches' -e 'will be created later' -- plugin/instructions` prints nothing.
- Each phase still states its entry condition, its dispatch block, every outcome with its route, its commit call and its next phase.
- `git grep -n -e 'script-driven planning path' -- plugin/instructions/plan_orchestration_instructions_core.md` prints only lines in Phases G and D.

**Deviations from plan:**

- FC's `<qa_review_path>` row keeps `Bind it at runtime to <qa_review_findings_dir>qa_review_<iteration>.md`: that row's Path cell states no path, so the note is the only place in FC that gives it.
- The pre-cut search ran as combined `git grep -n -F` calls over the distinctive parts, not one call per cut; the per-cut loop form was refused. It found one further plugin copy, the ledger paragraph of FC's `## Phase QA`, left alone because Task 14 owns that section. No test file under `cli/test` or `devscene-flow-host` matched a cut phrase.
