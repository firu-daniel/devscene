"""`REVIEW_DOCS_FLOW`, the `user_review_docs_survey` graph's flow name.

The rule: this is the flow's one name, kept in a module that imports nothing from
`devscene_flow_host`, so that `host/phases.py` can import it without reaching
`host/call_failures.py`, which imports `host/phases.py` back.

Deliberately not covered:
- The row's runner: `host/review_docs_run.py`.
- The row's table entry: `host/phases.py`.
"""

from typing import Final

REVIEW_DOCS_FLOW: Final = "user_review_docs_survey"
