### 2. Read the open UI tests in one place

**Site:** `devscene-flow-host/src/devscene_flow_host/host/round_test_report.py` → `_open_tests`, at `entry.word == TEST_WORD and entry.open`

**Problem.** `_open_tests` in this new `host` module reads the UI-test plan index and works out which tests are open. `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py` → `_open_tests` already owns that reading, and its docstring states the rule for it: ticks come from the file on disk, and a `Test` entry whose id is no number is a `RecordError`. The copy already differs, because it keeps ids as text and lets such an id through.

Two rules are broken:

- `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*, and *"Before adding a copy of anything, grep for it, and import the owner instead"*.
- `.claude/context/devscene-flow-host.md` → `## The internal layers`: *"Reading a record into a value is `records`"*.

It is not a Must Fix: both readings give the same tests for every plan the harness writes.

**Fix.**

1. In `records/ui_test_rounds.py`, move the loop of `_open_tests` into a public function, `read_open_tests(plan: Path) -> tuple[int, ...]`. It calls `read_readiness(plan)`, so a missing or unreadable index is a `RecordError`, and it keeps the `RecordError` for an id that is no number. `_open_tests(repo_root, state_dir, branch)` keeps its `is_file()` check, returns `()` for an absent plan as now, and otherwise returns `read_open_tests(plan)`. Name the new function in the module's docstring, with what it does for a missing index.
2. In `host/round_test_report.py`, have `_open_tests` return `read_open_tests(index)`, or `None` on a `RecordError` or an `OSError`. Its return type becomes `tuple[int, ...] | None`, and `report_lines` compares `test in still_open` without `str(...)`. Drop the imports of `read_readiness` and `TEST_WORD`, which nothing else there uses.

What the user is told stays the same: with an index that is missing or cannot be read, every recorded test is still named.

**Tests.** `devscene-flow-host/tests/test_round_test_report.py` keeps its cases and expected values unchanged. In `devscene-flow-host/tests/test_ui_test_rounds.py`, add one case for what no other case there proves: `read_open_tests` over a missing index is a `RecordError` with its exact message.
