"""Writes and reads the line by which a question names the layer and the review that spent a limit.

The rule: the line is `Review limit: <layer> — <review file path>`. `parse_review_limit` gives the
layer and the file's number from the first line of `text`, a trailing CR stripped, that has this
shape: the layer is cut at the last ` — ` and is not empty, and the path's last part is
`review_<n>.md`. With no such line it is `None`. No bash reader of this line exists.

Deliberately not checked:
- Whether the file exists, and which unit it belongs to.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.round_files import review_numbers

REVIEW_LIMIT_PREFIX: Final = "Review limit: "
_SEPARATOR: Final = " — "


def review_limit_line(layer: str, file: str) -> str:
    return f"{REVIEW_LIMIT_PREFIX}{layer}{_SEPARATOR}{file}"


def parse_review_limit(text: str) -> tuple[str, int] | None:
    for line in text.split("\n"):
        if not line.startswith(REVIEW_LIMIT_PREFIX):
            continue
        value = line.removeprefix(REVIEW_LIMIT_PREFIX).removesuffix("\r")
        layer, _, file = value.rpartition(_SEPARATOR)
        numbers = review_numbers((Path(file),))
        if layer and numbers:
            return layer, numbers[0]
    return None
