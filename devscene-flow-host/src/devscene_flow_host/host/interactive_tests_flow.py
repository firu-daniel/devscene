"""The flow names of the interactive tests: `INTERACTIVE_TESTS_FLOW`, the task run's, and
`REVIEW_INTERACTIVE_TESTS_FLOW`, a user-review round's.

The rule: these are the flows' one names, kept in a module that imports nothing from
`devscene_flow_host`, so that `host/phases.py` can import them without reaching
`host/call_failures.py`, which imports `host/phases.py` back.

Deliberately not covered:
- The row's runner: `host/interactive_tests_run.py`.
- The row's table entry: `host/phases.py`.
- What else differs between the two: `host/qa_scope.py`.
"""

from typing import Final

INTERACTIVE_TESTS_FLOW: Final = "task_interactive_tests"
REVIEW_INTERACTIVE_TESTS_FLOW: Final = "user_review_interactive_tests"
