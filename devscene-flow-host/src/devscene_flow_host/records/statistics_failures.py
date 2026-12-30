"""The observation titles a failed branch-statistics step leaves in the run's observations file.

The rule: `host/statistics_step.py` writes these titles and the run summary's reader in
`devscene-run-report` matches them, both from here; `STATISTICS_FAILURE_PROBLEMS` is all of them.

Deliberately not covered:
- Finding a failure's cause in an observations file: the run summary's reader's.
"""

from typing import Final

NO_STATISTICS_PROBLEM: Final = "The statistics writer wrote no branch statistics"
NO_FILE_PROBLEM: Final = "The statistics writer reported a file it did not write"
NO_UPDATE_PROBLEM: Final = "The statistics writer reported an update it did not make"
NOT_COMMITTED_PROBLEM: Final = "The branch statistics were written but not committed"
STATISTICS_FAILURE_PROBLEMS: Final = (
    NO_STATISTICS_PROBLEM,
    NO_FILE_PROBLEM,
    NO_UPDATE_PROBLEM,
    NOT_COMMITTED_PROBLEM,
)
