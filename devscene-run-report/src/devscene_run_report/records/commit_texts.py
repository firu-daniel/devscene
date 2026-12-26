"""Reads the text a file has at a commit.

The rule: `CommitTexts` reads each file once per commit. The text is `""` where the commit does not
hold the file, and a `RecordError` where it is not UTF-8.

Deliberately not covered:
- Uncommitted work: a file on disk is read by `devscene_run_report.records.phase_ledger` →
  `read_text`.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_file

HEAD: Final = "HEAD"


class CommitTexts:
    def __init__(self, repo_root: Path) -> None:
        self._repo_root = repo_root
        self._texts: dict[tuple[str, str], str] = {}

    def at(self, commit: str, rel: str) -> str:
        key = (commit, rel)
        if key not in self._texts:
            held = committed_file(self._repo_root, rel, commit=commit)
            try:
                self._texts[key] = "" if held is None else held.data.decode("utf-8")
            except UnicodeDecodeError:
                raise RecordError(f"{self._repo_root / rel} at {commit}: not UTF-8 text") from None
        return self._texts[key]
