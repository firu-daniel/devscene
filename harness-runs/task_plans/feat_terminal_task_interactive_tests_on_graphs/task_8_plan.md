### Task 8 — Hand out one tester and take its return

**Goal:** The graph's `test` node sends `qa-tester` out for one test with the prompt the core states, and what it returns is checked and kept as that test's result.

**Depends on:**

- Task 1: the prompt is the one fenced block under `### E.1 Run QA (one qa-tester dispatch per test case)`.
- Task 2: the node `test`, with the outcomes `PASS`, `FAIL`, `blocked`, `blocker` and `error`.
- Task 3: `test_round_folder`, `test_index_path`, and `is_test_file(name, test)`, whether a file name is that test's index or one of its findings. Task 4: `RoundResultsStore`, whose `current` is the test that is due, and `TestResult`.
- Task 7: `read_test_findings(repo_root, index)`, a `RecordError` for an index that is not usable.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_dispatch.py` (new)
- `devscene-flow-host/tests/test_test_dispatch.py` (new)

**Work:**

- [ ] `TesterPromptBuilder`: fills `<ui_test_index>`, `<ui_test_files_dir>`, `<N>`, `<base_url>`, `<qa_review_findings_dir>` and `<iteration>`, the last always `0`, and leaves out the block's `# test_credentials` comment line. The folder is the round's, with its suffix from round 2 on. The test is the record's `current`; none is a `ValueError`. Nothing else is added to the prompt.
- [ ] `tester_heartbeat(test)`: `[E · qa · test <N> · iter 0] → qa-tester`.
- [ ] Before a tester goes out, and never while a return is owed, `clear_leftovers`: every uncommitted file in the round's folder that `is_test_file` names as this test's goes through `host/set_aside.py` → `set_aside`, which keeps a copy. The copies' folder is narrated. A cut tester's files can then not pass for this one's.
- [ ] `TesterExecutor`, around the row's agent executor. `PASS` and `FAIL` need a `findings_file` that is this test's index in this round's folder and exists; `PASS` needs that index to list no finding, and `FAIL` needs `read_test_findings` to read it. `blocked` needs an item for this test. Anything else is `Failed("infra", <cause>)`, which GraphScene tries again, up to its three attempts. A return that holds is stored as the test's `TestResult`, with `current` cleared, before the outcome goes on. `blocker` stores nothing and keeps its text for the question.
- [ ] The suite: the whole prompt for round 1 and for round 2 as literals; each outcome's stored result; each return that is refused; leftovers of this test moved away and those of another test left alone.

**Verification:**

- The prompt equals the core's block with its tokens filled, but for the comment line.
- A `returned` call that takes an owed return moves no file away.
- A tester's index that lies outside the round's folder, or is another test's, is never stored.
