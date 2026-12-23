"""The `docs_catalog_documents` graph's three dispatches, `write`, `review` and `revise`:
`CatalogPromptBuilder`, their `AgentPromptBuilder`, with `CatalogTarget` and `CatalogState`, what
the graph's `next` node hands to it.

The rule:
- The three blocks are cut at construction by `dispatch_block`, which raises `ValueError` for a node
  with no `promptSource` or whose heading carries a block count other than 1.
- Each call fills the block's tokens in one pass, so a token inside the entry's own text stays as it
  is. With no existing document, the block's `existing_doc` line is taken out.
- The document, the existing documents and the findings file are absolute paths under `repo_root`;
  the checklist is repo-relative.
- The findings file is the progress record's `review_path`, and the iteration the index in that
  file's name, so a retried dispatch gets the same prompt.
- Another node, no target and, for `review` and `revise`, no record or no review file in it are each
  a `ValueError`, before any launch.

Deliberately not covered:
- Choosing the entry, and refusing one whose text holds the untrusted-data end marker: the `next`
  node's.
- What an answer changes: `host/docs_documents_dispatch.py` → `DocsDocumentsExecutor`'s.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import Dispatch, FlowGraph

from devscene_flow_host.host.docs_documents_dispatch import REVIEW_NODE, WRITE_NODE
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_survey_dispatch import dispatch_block
from devscene_flow_host.host.entry_loop import REVISE_NODE
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.round_files import review_numbers

CATALOG_NODES: Final = (WRITE_NODE, REVIEW_NODE, REVISE_NODE)
_EXISTING_TOKEN: Final = "<existing_doc>"


@dataclass(frozen=True)
class CatalogTarget:
    """`path` and `existing` are repo-relative. `digest` and `line` are the `ChecklistEntry`'s."""

    slug: str
    path: str
    doc_type: str
    title: str
    entry: str
    existing: tuple[str, ...]
    digest: str
    line: int


@dataclass
class CatalogState:
    """`left` is set when an entry stays open and ends the run."""

    target: CatalogTarget | None = None
    left: bool = False


class CatalogPromptBuilder:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        repo_root: Path,
        state_dir: str,
        branch: str,
        state: CatalogState,
        progress: DocsProgressStore,
    ) -> None:
        self._repo_root = repo_root
        self._checklist = DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
        self._state = state
        self._progress = progress
        self._blocks = {
            name: dispatch_block(graph, plugin_dir, name, builder="CatalogPromptBuilder")
            for name in CATALOG_NODES
        }

    def __call__(self, dispatch: Dispatch) -> str:
        block = self._blocks.get(dispatch.node)
        if block is None:
            raise ValueError(f"graph has no catalog dispatch node '{dispatch.node}'")
        target = self._state.target
        if target is None:
            raise ValueError("the docs catalog run holds no target")
        values = {
            "doc_type": target.doc_type,
            "doc_slug": target.slug,
            "output_path": self._absolute(target.path),
            "checklist": self._checklist,
            "doc_title": target.title,
            "entry": target.entry,
        }
        if target.existing:
            values["existing_doc"] = ", ".join(self._absolute(path) for path in target.existing)
        else:
            block = "\n".join(line for line in block.split("\n") if _EXISTING_TOKEN not in line)
        if dispatch.node != WRITE_NODE:
            findings, iteration = self._review()
            values["findings_path"] = findings
            values["findings_file"] = findings
            values["iteration"] = iteration
        return render_loop_template(block, values)

    def _review(self) -> tuple[str, str]:
        record = self._progress.read()
        if record is None:
            raise ValueError("the docs catalog run holds no progress record")
        if record.review_path is None:
            raise ValueError("the docs progress record names no review file")
        numbers = review_numbers([Path(record.review_path)])
        if not numbers:
            raise ValueError(
                f"the docs progress record's review file '{record.review_path}' has no index"
            )
        return self._absolute(record.review_path), str(numbers[0])

    def _absolute(self, rel: str) -> str:
        return str(self._repo_root / rel)
