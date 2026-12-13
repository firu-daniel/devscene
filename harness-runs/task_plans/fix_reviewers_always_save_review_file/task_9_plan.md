### Task 9 — Make `skeptic-reviewer` save its index on every dispatch

**Goal:** The skeptic reviewer writes its index on every review, with or without a finding and with or without questions, and its `outcome` states what the index holds: `PASS` when it lists no finding, `FAIL` when it lists any.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule`, `## The verdict`, `## A file with no finding`, `## Reading a saved review`.

**What a caller relies on.** Tasks 15, 20 and 27 read: `PASS` and `FAIL` both carry `index_path`, the path the dispatch gave; `must_fix_count` on `FAIL` is at least 0; `questions` may accompany either; the index's readiness list has an entry on `FAIL` and none on `PASS`, on the first dispatch, on a meta-review re-dispatch and on an answer re-dispatch alike.

### Targets

- `plugin/agents/skeptic-reviewer.md`
- `plugin/schemas/skeptic-reviewer.return.json`

**Work:**

- [ ] `## Invocation contract`: replace the paragraph *"You create `<findings_folder>` yourself, and only when you have findings to write …"* with the pointer to `review_files.md` → `## The saving rule`: the index is written on every review, the findings folder with the first finding. The routing paragraph says `PASS` goes to the review's commit and on to the next phase, past the meta-review and the fix loop, and `FAIL` opens both.
- [ ] **Re-dispatch with answers.** Delete the paragraph *"When no index exists, because your earlier return was `PASS`, …"*: an index always exists. An answer that adds no finding to an index with none leaves it with none and returns `PASS`; one that adds a finding adds its file, pointer, severity section and readiness entry, replaces the `No findings.` line, and returns `FAIL`. The `Park answer consumed: ` line is written in both cases. Keep the fenced `Adjust the skeptic-review index …` line byte-identical: `devscene-flow-host/tests/test_review_literals.py` compares it.
- [ ] `## Output contract`: `### 1.` writes the index in the split-index shape of `review_files.md` → `## A file with no finding`, its `## Context` paragraph carrying what `## Findings format` asks of it; `### 2.` applies to any net-new finding, and says that only Should Fix or Nice to Have findings is a `FAIL` with a `must_fix_count` of `0`. State once, for every dispatch, that the outcome describes the index as it stands after the dispatch, findings from an earlier dispatch included. Reword `## Confidence bar`'s `PASS` sentence only where it implies no file.
- [ ] `### Return fields`: `index_path` on `PASS` and `FAIL`; `PASS` when the index lists no finding, `FAIL` when it lists any; the rest unchanged.
- [ ] `skeptic-reviewer.return.json`: `PASS` gains a required `index_path`; the `PASS` and `FAIL` descriptions say the index was written and what it holds.

**Verification:**

- `git grep -nE "must not touch disk|do not write any file|write no file|only when (it|you) (has|have) findings to write" -- plugin/agents/skeptic-reviewer.md` returns no hit.
- The definition still tells the reviewer to emit net-new findings only and never to pad: grading and the confidence bar do not change.
- The `### Must Fix triggers` table is byte-unchanged.
