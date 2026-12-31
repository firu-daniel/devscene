"""`put_back_to_head`, which returns one file to its bytes at `HEAD` after a step failed, so that it
does not park a user-review round's next launch as modified.

The rule: the answer is whether `HEAD` holds `rel`, by `records/git_tracked.py` →
`committed_bytes`; where it does not, nothing is changed. Bytes already equal to `HEAD`'s are not
written again, and a file that is missing or cannot be read is written. Where `replace_file` fails,
the file is written in place, because a directory that takes no new file refuses `replace_file`'s
temporary file while the file itself may still be writable. A failure of the in-place write, and a
`RecordError` of git, propagate.

Deliberately not covered:
- Git's staging area: a staged change of the file stays staged.
- File modes.
- A file `HEAD` does not hold: the caller decides about it.
"""

from pathlib import Path

from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.git_tracked import committed_bytes


def put_back_to_head(repo_root: Path, rel: str) -> bool:
    committed = committed_bytes(repo_root, rel)
    if committed is None:
        return False
    path = repo_root / rel
    try:
        if path.read_bytes() == committed:
            return True
    except OSError:
        pass
    try:
        replace_file(path, committed)
    except OSError:
        path.write_bytes(committed)
    return True
