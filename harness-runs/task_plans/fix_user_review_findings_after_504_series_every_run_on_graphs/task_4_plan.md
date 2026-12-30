### Task 4 — Give the blocked-test wording one owner in the records

**Goal:** The two committed forms that hold a blocked interactive test's cause are written and read through one `records` module, so the run summary's package can read them without copying a literal.

**The two forms, both of which stay byte for byte as they are:**

- In a failed test round's merged index, `qa_review_0.md`, the `## Context` line ends in ` Blocked: Test 5 — <cause>; Test 6 — <cause>` (`host/test_findings.py` → `merged_index_text`).
- In the improvement observations, an entry headed `## UI test 5 was blocked`, or `## UI test 5 was blocked in user-review round 2` for a round, whose `- **evidence:** ` line is the cause (`host/test_observations.py` → `note_blocked`).

**Why a move.** `devscene-run-report` may import only `devscene_flow_host.records`, and these literals sit in `host` modules today.

**What this task defines for Task 7**, in `devscene_flow_host.records.blocked_tests`:

- `blocked_problem(test: int, review_round: int | None) -> str`: the observation's heading text, without `## `.
- `blocked_list(causes: Sequence[tuple[int, str]]) -> str`: ` Blocked: Test 5 — a; Test 6 — b`, or `""` for none.
- `listed_causes(text: str) -> Mapping[int, str]`: the causes of a merged index's text, by test number. A test with an empty cause is left out.

**Where this task stops.** Nothing here reads a file or decides which record wins: that is Task 7's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/blocked_tests.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/test_findings.py`
- `devscene-flow-host/src/devscene_flow_host/host/test_observations.py`
- `devscene-flow-host/README.md`
- `devscene-flow-host/tests/test_blocked_tests.py` (new)

**Depends on:** Task 3, which edits another passage of `devscene-flow-host/README.md`.

**Work:**

- [ ] `records/blocked_tests.py`: the three functions. `listed_causes` reads only lines of the `## Context` section, takes the text after the first ` blocked. Blocked: ` of a line, and splits it only where `; Test <digits> — ` follows. The docstring names both writers, says that no bash reader exists, and lists under *"Deliberately not covered"* a cause that itself holds `; Test <digits> — `, which reads as two.
- [ ] `test_findings.py`: build the `blocked_tests` value with `blocked_list`. The cause is still made one encodable line and cleaned before it goes in.
- [ ] `test_observations.py`: move `BLOCKED_PROBLEM` and `IN_REVIEW_ROUND` to the new module and import them, and build `note_blocked`'s heading with `blocked_problem`. `note_unchecked_server` keeps using `IN_REVIEW_ROUND`.
- [ ] `README.md`: where `host/test_observations.py` and `host/test_findings.py` are described, name `records/blocked_tests.py` as the owner of the blocked-test wording.
- [ ] `test_blocked_tests.py`: each function against literals: a heading with and without a round; a list of none, one and two; reading back a whole merged index of the template's shape with two blocked tests; a cause holding `; ` and ` — `; an empty cause; a `Blocked: ` in a finding's text outside `## Context`; and an index with no blocked test.

**Verification:**

- `tests/test_blocked_tests.py` passes, and `listed_causes` over a line ending in `blocked_list(…)` gives the causes it was built from.
- `git grep -n "was blocked\"" devscene-flow-host/src` prints a hit in `records/blocked_tests.py` alone.
- `bash scripts/python-service.sh --package devscene-flow-host lint` reports nothing.

**Deviations from plan:**

- The plan has `test_observations.py` import both `BLOCKED_PROBLEM` and `IN_REVIEW_ROUND`. It imports `IN_REVIEW_ROUND` and `blocked_problem` only: with the heading built by `blocked_problem`, an imported `BLOCKED_PROBLEM` would be unused and fail lint.
