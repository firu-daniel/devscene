### Task 12 — Make `qa-tester` save its file for a passing test

**Goal:** A test that passes leaves its per-dispatch index, named on the return, as a failing one does. A blocked test still leaves none.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule` (a blocked interactive test counts as one that could not review), `## The verdict` (any finding fails), `## A file with no finding`.

**What a caller relies on.** Task 16 passes the `PASS` return's `findings_file` to the commit that ticks the test. In per-single-test mode that is `<findings_folder>/qa_review_<iteration>_t<T>.md`; in the ad-hoc full run it is `<findings_folder>/qa_review_<iteration>.md`.

### Targets

- `plugin/agents/qa-tester.md`
- `plugin/schemas/qa-tester.return.json`

The two mobile variants return `blocker` alone and write nothing, so neither they nor their schemas change.

**Work:**

- [ ] `### 1. All tests pass`: `mkdir -p <findings_folder>`, write the per-dispatch index in the split-index shape of `review_files.md` → `## A file with no finding`, its `## Context` the short paragraph `### 2.` asks for (branch, date, the cases run, the pass/fail/blocked counts), and return `PASS` with its path. The namespaced name applies in per-single-test mode, as the section's opening paragraph states for every file.
- [ ] `### 2.`: keep *"any finding, a Should Fix alone included"* and the `must_fix_count` of `0`. Point at `review_files.md` → `## The verdict` in place of a second statement of the rule if one results.
- [ ] `### 3.` and `### 4.`: no file, unchanged. In the full-run mode a run with no finding and at least one blocked test returns `blocked` and writes no index.
- [ ] `### Return fields` and the schema together: `findings_file` on `PASS` and `FAIL`, required on both; remove *"`PASS` stands alone"*; `must_fix_count` `FAIL` only, at least 0. The `PASS` description says the index was written and lists no finding.
- [ ] The frontmatter `description:` and any other sentence that says the agent writes QA findings only now cover a passing test's index. It still never edits the UI-test plan or application code.

**Verification:**

- `git grep -nE "Write nothing\. Return|PASS. stands alone" -- plugin/agents/qa-tester.md` returns no hit.
- The four outcomes and the priority FAIL over blocked over PASS are unchanged.
- The file never tells the tester to write the round-level `qa_review_<iteration>.md` in per-single-test mode.
