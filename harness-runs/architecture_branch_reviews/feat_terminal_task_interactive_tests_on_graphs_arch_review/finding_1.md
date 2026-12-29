### 1. Take the tests' shared names from one owner each

**Sites**, all under `devscene-flow-host/src/devscene_flow_host/`:

- `host/phases.py` → `INTERACTIVE_TESTS_PHASE`, *`Phase("task_interactive_tests", (QA_ENTRY,), "[tests-drive] ")`*, and `host/test_round_functions.py` → `INTERACTIVE_TESTS_FLOW`
- `host/test_dispatch.py` → `_FINDINGS_FILE_FIELD`
- `host/test_results.py` → `PASS_OUTCOME`, `FAIL_OUTCOME`
- `records/ui_test_rounds.py` → `_TEST_WORD`, and `host/test_round_functions.py` → `_TEST_WORD`

**Problem.** The branch spells four values a second time where an owner exists or where it creates one itself:

1. The flow name `task_interactive_tests` is a literal in `phases.py` and a constant in `test_round_functions.py`. The engine runs the row by the first; `cap_answered` finds the round cap's answered question by the second. Where the source holds a constant for a flow, `phases.py` imports it, as it does `REVIEW_DOCS_FLOW` from `host/review_docs_flow.py`, whose docstring calls it *"the flow's one name"*.
2. `"findings_file"` is `FINDINGS_FILE_FIELD` in `host/loop_prompts.py`, which `host/gates_dispatch.py` imports. `test_dispatch.py` already imports `render_loop_template` from that same module.
3. `"PASS"` and `"FAIL"` are `PASS_OUTCOME` and `FAIL_OUTCOME` in `host/loop_prompts.py`, which `host/docs_documents_dispatch.py` imports.
4. The readiness entry word `"Test"` is a private constant in both of the branch's own modules, so a reader and a writer of the same entries each hold a copy.

**Rules.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's in-record literals *"are module-level `Final` constants in the module that reads or writes them, and other modules import them from there"*. `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"Before adding a copy of anything, grep for it, and import the owner instead"*.

This is a Should Fix: the copies agree today, so no step gives a wrong result.

**Fix.**

- [x] Add `host/interactive_tests_flow.py`, holding `INTERACTIVE_TESTS_FLOW` alone and importing nothing from `devscene_flow_host`, with a docstring in the form of `host/review_docs_flow.py`. Such a module is needed because `host/call_failures.py` imports `host/phases.py` back. Import the constant from it in `host/phases.py`, in place of the literal, in `host/test_round_functions.py`, in place of the definition, and in `devscene-flow-host/tests/core_agreement.py`, which imports it from `test_round_functions` now.
- [x] In `host/test_dispatch.py`, delete `_FINDINGS_FILE_FIELD` and import `FINDINGS_FILE_FIELD` from `host/loop_prompts.py`.
- [x] In `host/test_results.py`, delete the definitions of `PASS_OUTCOME` and `FAIL_OUTCOME` and import both from `host/loop_prompts.py`. In `host/test_dispatch.py`, `host/test_findings.py` and `host/test_round_functions.py`, import the two from `host/loop_prompts.py` too, since `mypy` `strict` refuses a name re-exported by import. `BLOCKED_OUTCOME` stays in `host/test_results.py`.
- [x] In `records/ui_test_rounds.py`, rename `_TEST_WORD` to `TEST_WORD`. In `host/test_round_functions.py`, delete `_TEST_WORD` and import `TEST_WORD` from there.

No behaviour changes, so no new case is needed.

**Deviations from plan:** `devscene-flow-host/README.md` is edited too, which the fix does not list: it named `host/test_round_functions.py` as the home of `INTERACTIVE_TESTS_FLOW`, and it lists each flow-name module.

**Verification:** `bash scripts/typecheck.sh` passes, and a search of `devscene-flow-host/src` finds `"task_interactive_tests"` as a flow-name constant in the new module alone.
