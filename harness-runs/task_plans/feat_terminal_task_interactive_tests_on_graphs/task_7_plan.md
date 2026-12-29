### Task 7 — Put a failed round's findings into one list

**Goal:** From the indices of a round's failed tests the flow host writes the round's merged index, `qa_review_0.md`, with each finding once, in the form the session writes today.

**The form.** `plugin/instructions/plan_orchestration_instructions_core.md` → `### E.2 Aggregate the per-test returns into the round verdict and index`, under **Assemble the merged round index**, owns it: a `## Context` paragraph with the branch, the date and the counts of passed, failed and blocked tests; one `## Phase 2 Readiness — Ordered Fix List` with entries `N. [ ] **Finding K** — short description. _(layer: …)_`; then `## Must Fix`, `## Should Fix` and `## Nice to Have` with one `### K. Title` pointer heading per finding.

**Depends on:** Task 3 for `merged_index_path` and `test_index_path`; Task 4 for `RoundResults`, whose `results` give each open test's `outcome`, `files` and `cause`, and whose `passed` names the tests whose pass the round committed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_findings.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/test_round_templates/merged_index.md` (new)
- `devscene-flow-host/tests/test_test_findings.py` (new)

**Work:**

- [ ] `read_test_findings(repo_root, index)`: the findings of one test's index. Each has its title from the `### K. Title` heading, its short description and its layers as the readiness entry writes them, its group, and its pointer line byte for byte. An entry with no heading, a heading with no entry, a pointer to a file that is missing or lies outside the round's folder, and an index that lists no finding are each a `RecordError` naming the index and the cause.
- [ ] `merged_index_text(...)`: the findings numbered afresh from 1, the same number in the entry's token and its heading. The order is by group, Must Fix first, then by test number, then by the tester's own order. The layer tag and the pointer are carried over unchanged. A group with no finding is left out.
- [ ] The Context counts are of the whole round: the tests passed in it, those that failed, and each blocked test with its cause.
- [ ] The text around the findings is a `.md` template read as package data, filled in one pass.
- [ ] The suite: two failed tests with findings in several groups that both number from 1; a finding with two layers; a blocked test in the counts; a passed test's index in the same folder, which adds nothing; each `RecordError`.

**Verification:**

- `records/readiness.py` → `read_readiness` reads every entry of the result, and no two entries have the same id.
- The order differs from today's only in being fixed: the session is told to choose "recommended ship order". The docstring states it, and Task 19 lists it as a difference.


**Deviations from plan:**

- **Assumption:** a pointer is resolved against the parent of the round's folder, the form `plugin/agents/qa-tester.md` gives, and then against the folder itself, because a link relative to the index is as plain. Reversible: it is one entry of a loop.
- `read_test_findings` also refuses, as a `RecordError`, a number used by two entries or by two headings, and a finding with no pointer line: none of them can be paired with one finding. Each finding also carries `file`, the repo-relative path its pointer names, which Task 8 needs for `TestResult.files`. `merged_index_text` takes `today` and `clean`; Task 11 passes the machine-path cleaner, since a blocked test's cause is agent text that gets committed.
