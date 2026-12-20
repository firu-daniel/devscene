"""Counts the open unit's failed reviews per layer, from its review files: `LayerReviews`.

The rule:
- Every answer is read from the files on each call, so a stopped drive's count holds in the next
  one. Only `last_failed` is the instance's, one drive long.
- `spent` is `host/entry_loop.py`'s `review_limit` callable. It takes the layer's
  `failed_layer_reviews` numbered above `answered_after(<unit>, <layer>)`, the highest review number
  an answered limit question named for them, or `-1`. At `cap` of them or more it is `<unit>:
  <count> failed reviews of layer <layer>, the latest <file>`; below, `None`. `<unit>` is
  `park_unit(row, entry)`.
- `latest` is the layer's latest failed uncommitted review, whether or not an answer settled it.
- `last_failed` is what the last `spent` call that was not `None`, or the last `record` call since,
  named. A `spent` call with room left does not change it.
- A `RecordError` propagates. A row with no findings folder is a `ValueError` on construction.

Deliberately not covered:
- Reading the answered questions: the `answered_after` callable's.
- Writing the limit question, and the line it names the review by: `records/review_limit.py`.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from devscene_flow_host.host.entry_loop import LoopRow, loop_path, park_unit
from devscene_flow_host.records.item_reviews import failed_layer_reviews
from devscene_flow_host.records.readiness import ReadinessEntry


@dataclass(frozen=True)
class FailedReview:
    """`unit` is the unit's `park_unit` name; `file` is repo-relative."""

    unit: str
    layer: str
    file: str


class LayerReviews:
    def __init__(
        self,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        cap: int,
        answered_after: Callable[[str, str], int],
    ) -> None:
        if row.findings_folder is None:
            raise ValueError(f"row {row.row} has no findings folder")
        self._row = row
        self._findings_folder = row.findings_folder
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._cap = cap
        self._answered_after = answered_after
        self._last_failed: FailedReview | None = None

    @property
    def last_failed(self) -> FailedReview | None:
        return self._last_failed

    def spent(self, entry: ReadinessEntry, position: int) -> str | None:
        layer = entry.layers[position]
        unit = park_unit(self._row, entry)
        after = self._answered_after(unit, layer)
        counted = [file for number, file in self._failed(entry, layer) if number > after]
        if len(counted) < self._cap:
            return None
        self.record(entry, layer, counted[-1])
        return f"{unit}: {len(counted)} failed reviews of layer {layer}, the latest {counted[-1]}"

    def latest(self, entry: ReadinessEntry, layer: str) -> str | None:
        failed = self._failed(entry, layer)
        return failed[-1][1] if failed else None

    def record(self, entry: ReadinessEntry, layer: str, file: str) -> None:
        self._last_failed = FailedReview(park_unit(self._row, entry), layer, file)

    def _failed(self, entry: ReadinessEntry, layer: str) -> tuple[tuple[int, str], ...]:
        folder = loop_path(
            self._findings_folder,
            state_dir=self._state_dir,
            branch=self._branch,
            k=entry.id,
            n=str(entry.position),
        )
        return failed_layer_reviews(self._repo_root, folder, layer, entry.layers)
