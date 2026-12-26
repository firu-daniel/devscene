"""The rule this file exists to enforce: `STATISTICS_FAILURE_PROBLEMS` is the four observation
titles a failed statistics step leaves, word for word, so an observations file a past run wrote
still matches.

Deliberately not covered:
- Which failure writes which title: `test_statistics_step.py`'s.
"""

from devscene_flow_host.records.statistics_failures import STATISTICS_FAILURE_PROBLEMS


def test_the_failure_titles_are_the_four_the_step_writes() -> None:
    assert STATISTICS_FAILURE_PROBLEMS == (
        "The statistics writer wrote no branch statistics",
        "The statistics writer reported a file it did not write",
        "The statistics writer reported an update it did not make",
        "The branch statistics were written but not committed",
    )
