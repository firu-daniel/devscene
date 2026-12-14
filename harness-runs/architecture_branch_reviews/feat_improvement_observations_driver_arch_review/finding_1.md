### 1. The unit-commit label words are spelled in two modules

**Site:** `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py` → `_LABEL_WORDS` and `_TEST_FIX_WORDS`; the other copy is `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` → `_TOKEN_WORDS`.

**Grade:** Should Fix.

**Problem.** A unit commit's subject opens with fixed label words: `Task`, `Parity review finding`, `Architecture review finding`, `Code review finding`, `Skeptic review finding` and `Test fix`. `records/unit_commits.py` is the module that reads them, and it holds them as the keys of the private `_TOKEN_WORDS`. `host/closing_observations.py` retypes all six, five as the values of `_LABEL_WORDS` and the sixth as `_TEST_FIX_WORDS`, and compares the labels it builds with the `UnitCommit.label` values the reader returns.

This breaks `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: "A record's fixed file name, directory name and fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there".

Both copies agree today, so nothing is wrong at run time. If one copy changes alone, no label matches: the review's findings look as if they had no commit, and `closing_entries` silently leaves out the conditions that depend on them. That is a possible later failure, not a present one, so this is not a Must Fix.

**Fix.** Keep the words in the `records` module and import them in `host`. The import points down, which the layer contract allows.

1. In `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`, add one public module-level `Final` constant per label, for example:

   ```python
   TASK_LABEL: Final = "Task"
   PARITY_FINDING_LABEL: Final = "Parity review finding"
   ARCHITECTURE_FINDING_LABEL: Final = "Architecture review finding"
   CODE_FINDING_LABEL: Final = "Code review finding"
   SKEPTIC_FINDING_LABEL: Final = "Skeptic review finding"
   TEST_FIX_LABEL: Final = "Test fix"
   ```

   Use them as the keys of `_TOKEN_WORDS`. Its values, the record tokens `Task` and `Finding`, stay as they are, and so does `_SUBJECT`, which is built from the keys.
2. In `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py`, import those constants from `devscene_flow_host.records.unit_commits`. Use the first five as the values of `_LABEL_WORDS`, and use `TEST_FIX_LABEL` in `_own_commits` in place of `_TEST_FIX_WORDS`, which is then removed. The flow-to-label mapping itself stays in `host`, because the flows are declared there (`host/loop_rows.py`).
3. Leave the literals in `devscene-flow-host/tests/test_unit_commits.py` and `devscene-flow-host/tests/test_closing_observations.py` as they are: this layer's tests state expected values as literals.

Behaviour does not change.
