### Task 31 — Record the decision in the flow, return and watcher documents

**Goal:** The documents of record state what the driver and the return schemas now do, as dated changes to the decisions they supersede.

**Depends on:** Tasks 1, 2, 7–12 and 19–25, whose behaviour these documents describe.

**How these documents are edited.** `docs/flow-graph-walker.md` records decisions with dates. A decision that changed keeps its text and gets a **Changed 2026-12-13 (`fix_reviewers_always_save_review_file`).** paragraph beside it, as the existing dated entries do. A **Not yet run.** paragraph quotes what a past run logged and is never rewritten, old narration lines included.

### Targets

- `docs/flow-graph-walker.md`
- `docs/structured-agent-returns.md`
- `docs/watcher.md`

**Work:**

- [ ] `flow-graph-walker.md` → `### Phases A1.5 and A2`: one dated paragraph. `PASS` and `FAIL` both commit the index with the `*g` tick; any finding fails these reviews and is fixed; `pass_flip` and `flip_review_entry` are removed; a clean index lists no entry, so `pick` answers `done`. Give the reason: in the `feat_test_fix_loop_driver` run of 2026-12-13 the architecture reviewer found one Should Fix, wrote its files, had to return `PASS`, could not delete them, and the driver parked on the leftover index. Say that it supersedes **Two routes, and what each commits.** and the 2026-12-08 removal entry: the review is now returned to its committed state.
- [ ] `### Phase C2`: one dated paragraph superseding **The meta-review runs only on `FAIL`.** in its no-file half only, **Commit, then park, when there is an index; park alone when there is none.**, **An answer's `PASS` over the committed index …** (now: a `PASS` over any index that lists a finding is read as `FAIL`) and **On the `PASS` route the `C2g` flip consumes the answer.** (now the review's commit does). In `### Phases B and C`, one sentence that the meta-review's `PASS` file is committed with the review.
- [ ] `### Phase G`: one sentence in a dated paragraph that the architecture gate's `PASS` carries its saved file, and that the driver refuses one that names none.
- [ ] `structured-agent-returns.md`: beside the docs-and-QA decision about a disabled `PASS`, record that `business-parity-reviewer` with its phase off and `ui-tests-plan-reviewer` with no plan return `blocker`, because `PASS` now requires the saved file, `const` values must be distinct, and both agents' outcomes must equal the planning graph's. In the decision on a return that fails its check, the missing-file rule covers every reviewer's `PASS`.
- [ ] `watcher.md`: the `commit-on-branch.sh` row says `ui_test_pass` can take the passing test's review file through `--extra`; the sentence on a review answer's consumption drops *"or on the skeptic row's `PASS` route once its `C2g` flip lands"*.

**Verification:**

- `git grep -nE "PASS. route once its .C2g. flip" -- docs/watcher.md` returns no hit.
- `git diff -- docs/flow-graph-walker.md` shows added paragraphs and no edit inside a **Not yet run.** paragraph.
- Each new paragraph names the file and symbol that holds the behaviour, and no line number.
