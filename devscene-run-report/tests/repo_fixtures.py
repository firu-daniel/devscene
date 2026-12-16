"""The rule this module exists to enforce: every repository a test plants runs `git` with the
machine's configuration shut out (`GIT_CONFIG_GLOBAL` at `os.devnull`, `GIT_CONFIG_NOSYSTEM=1`, a
fixed identity and no signing).

`git` is `devscene-flow-host/tests/round_fixtures.py` → `git`, copied because a suite never imports
another package's tests.
"""

import os
import subprocess
from pathlib import Path


def git(root: Path, *args: str) -> str:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    result = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=r",
            "-c",
            "user.email=r@r",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout
