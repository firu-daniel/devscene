"""The `docs_catalog_documents` graph's three dispatches, `write`, `review` and `revise`:
`CatalogPromptBuilder`, their `AgentPromptBuilder`, with `CatalogTarget` and `CatalogState`, what
the graph's `next` node hands to it.

The rule:
- The three blocks are cut at construction by `dispatch_block`, which raises `ValueError` for a node
  with no `promptSource` or whose heading carries a block count other than 1.
- Each call fills the block's tokens in one pass, so a token inside the entry's own text stays as it
  is. With no existing document, the block's `existing_doc` line is taken out.
- An index target's prompts are the plugin's index blocks, named here: the index takes the same
  nodes as an ordinary entry, and a node's `promptSource` names the ordinary entry's block alone.
  They are cut at construction too, with the same `ValueError` for a block count other than 1.
- The index's entry block is filled first and goes in as `<index_entry>`. Its line holding
  `<parity_vocabulary>` is taken out when `parity_name` is `None`.
- The document, the existing documents and the findings file are absolute paths under `repo_root`;
  the checklist and the paths inside the index's entry are repo-relative.
- The findings file is the progress record's `review_path`, and the iteration the index in that
  file's name, so a retried dispatch gets the same prompt.
- Another node, no target and, for `review` and `revise`, no record or no review file in it are each
  a `ValueError`, before any launch.

Deliberately not covered:
- Choosing the entry, and refusing one whose text holds the untrusted-data end marker: the `next`
  node's.
- What an answer changes: `host/docs_documents_dispatch.py` → `DocsDocumentsExecutor`'s.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final

from graphscene import Dispatch, FlowGraph

from devscene_flow_host.host.docs_documents_dispatch import REVIEW_NODE, WRITE_NODE
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_survey_dispatch import dispatch_block
from devscene_flow_host.host.entry_loop import REVISE_NODE
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks
from devscene_flow_host.records.round_files import review_numbers

CATALOG_NODES: Final = (WRITE_NODE, REVIEW_NODE, REVISE_NODE)
_EXISTING_TOKEN: Final = "<existing_doc>"
_PARITY_TOKEN: Final = "<parity_vocabulary>"
_INDEX_SECTION: Final = (
    "instructions/docs_orchestration_instructions_autonomous.md → ## Final entry — `INDEX`"
)
_INDEX_ENTRY_SOURCE: Final = f"{_INDEX_SECTION} → ### The index entry"
_INDEX_SOURCES: Final[Mapping[str, str]] = MappingProxyType(
    {
        WRITE_NODE: f"{_INDEX_SECTION} → ### The index write dispatch",
        REVIEW_NODE: f"{_INDEX_SECTION} → ### The index review dispatch",
        REVISE_NODE: f"{_INDEX_SECTION} → ### The index revision dispatch",
    }
)


@dataclass(frozen=True)
class CatalogTarget:
    """`path` and `existing` are repo-relative. `digest` and `line` are the `ChecklistEntry`'s.

    With `index` set the target is the checklist's `INDEX`: `slug` is `index`, `path` the index
    document, `entry` empty and `existing` `()`."""

    slug: str
    path: str
    doc_type: str
    title: str
    entry: str
    existing: tuple[str, ...]
    digest: str
    line: int
    index: bool = False


@dataclass
class CatalogState:
    """`left` is set when an entry stays open and ends the run."""

    target: CatalogTarget | None = None
    left: bool = False


def _index_block(plugin_dir: Path, value: str, reader: str) -> str:
    """`reader` is what needs the block, as the message names it."""
    source = parse_prompt_source(value)
    blocks = read_prompt_blocks(plugin_dir, source)
    if len(blocks) != 1:
        raise ValueError(
            f"CatalogPromptBuilder: the heading '{source.heading}' carries "
            f"{len(blocks)} fenced block(s) in '{source.document}', where {reader} needs 1"
        )
    return blocks[0]


def _without_line(block: str, token: str) -> str:
    return "\n".join(line for line in block.split("\n") if token not in line)


class CatalogPromptBuilder:
    """`parity_name` is what the index calls the reference implementation, `None` with the parity
    phase off."""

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
        parity_name: str | None,
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._checklist = DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
        self._state = state
        self._progress = progress
        self._parity_name = parity_name
        self._blocks = {
            name: dispatch_block(graph, plugin_dir, name, builder="CatalogPromptBuilder")
            for name in CATALOG_NODES
        }
        self._index_entry_block = _index_block(plugin_dir, _INDEX_ENTRY_SOURCE, "the index entry")
        self._index_blocks = {
            name: _index_block(plugin_dir, value, f"node '{name}'")
            for name, value in _INDEX_SOURCES.items()
        }

    def __call__(self, dispatch: Dispatch) -> str:
        block = self._blocks.get(dispatch.node)
        if block is None:
            raise ValueError(f"graph has no catalog dispatch node '{dispatch.node}'")
        target = self._state.target
        if target is None:
            raise ValueError("the docs catalog run holds no target")
        values = {"output_path": self._absolute(target.path), "doc_title": target.title}
        if target.index:
            block = self._index_blocks[dispatch.node]
            values["index_entry"] = self._index_entry(target)
        else:
            values["doc_type"] = target.doc_type
            values["doc_slug"] = target.slug
            values["checklist"] = self._checklist
            values["entry"] = target.entry
            if target.existing:
                values["existing_doc"] = ", ".join(self._absolute(path) for path in target.existing)
            else:
                block = _without_line(block, _EXISTING_TOKEN)
        if dispatch.node != WRITE_NODE:
            findings, iteration = self._review()
            values["findings_path"] = findings
            values["findings_file"] = findings
            values["iteration"] = iteration
        return render_loop_template(block, values)

    def _index_entry(self, target: CatalogTarget) -> str:
        block = self._index_entry_block
        values = {
            "checklist": self._checklist,
            "docs_root": str(PurePosixPath(target.path).parent),
            "state_dir": self._state_dir,
        }
        if self._parity_name is None:
            block = _without_line(block, _PARITY_TOKEN)
        else:
            values["parity_vocabulary"] = self._parity_name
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
