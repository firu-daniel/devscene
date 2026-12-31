"""`REVIEW_COMPLETE_FLOW`, the `user_review_run_complete` graph's flow name.

The rule: this is the flow's one name, kept in a module that imports nothing from this package, so
that `host/phases.py` can import it without reaching `host/call_failures.py`, which imports
`host/phases.py` back.

Deliberately not covered:
- The row's runner: `host/review_complete_run.py`.
- The row's table entry: `host/phases.py`.
"""

from typing import Final

REVIEW_COMPLETE_FLOW: Final = "user_review_run_complete"
