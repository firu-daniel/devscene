"""`replace_file`, the whole-file write that a record writer uses, in this package and in
`devscene-run-report`.

The rule: a reader sees the old bytes or the new ones, never a part. The data goes to a temporary
file in the target's own directory, created when absent, which takes mode `0o644` and then the
target's name through `os.replace`. On any failure the temporary file is removed, the target is left
as it was, and the error propagates.

Deliberately not covered:
- Surviving a power loss: nothing is synced to disk.
"""

import contextlib
import os
import tempfile
from pathlib import Path
from typing import Final

_FILE_MODE: Final = 0o644
_TEMPORARY_PREFIX: Final = ".replace."


def replace_file(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=_TEMPORARY_PREFIX)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        os.chmod(temporary, _FILE_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
