### 1. Read the index's prompt blocks through the shared one-block reader

**Site:** `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py` → `_index_block`, `source = parse_prompt_source(value)`; the existing owner is `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `dispatch_block`, `source = parse_prompt_source(node.prompt_source)`.

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*.

**Problem.** `_index_block` parses a prompt source, reads its blocks, refuses any count but 1 and returns the one block. `dispatch_block`, which `catalog_dispatch.py` already imports for the ordinary entry's blocks, ends with the same steps and the same message. The two differ only in where the source string comes from (a graph node's `promptSource`, or a constant) and in the words naming what needs the block. `CatalogPromptBuilder.__init__` therefore cuts its blocks through two copies of one rule, and a change to the rule or its message has to be made in both.

This is a Should Fix: both copies behave alike today, so no wrong result follows from it.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`, move the shared steps out of `dispatch_block` into a public function beside it:

   ```python
   def single_block(plugin_dir: Path, value: str, *, builder: str, reader: str) -> str:
       """`value` is a prompt source, `builder` the calling class's name, which opens the message, and
       `reader` what needs the block, as the message names it."""
       source = parse_prompt_source(value)
       blocks = read_prompt_blocks(plugin_dir, source)
       if len(blocks) != 1:
           raise ValueError(
               f"{builder}: the heading '{source.heading}' carries "
               f"{len(blocks)} fenced block(s) in '{source.document}', where {reader} needs 1"
           )
       return blocks[0]
   ```

   `dispatch_block` keeps its two node checks, then returns `single_block(plugin_dir, node.prompt_source, builder=builder, reader=f"node '{name}'")`. Name `single_block` in the `dispatch_block` bullet of the module docstring's *"The rule:"*.
2. In `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py`, delete `_index_block` and the import of `parse_prompt_source` and `read_prompt_blocks`. Import `single_block` beside `dispatch_block`, and call it with `builder="CatalogPromptBuilder"` for the index entry (`reader="the index entry"`) and for each of `_INDEX_SOURCES` (`reader=f"node '{name}'"`).
3. In `devscene-flow-host/README.md` → `## The layers`, the `host` row, add `single_block` beside `dispatch_block` (`host/docs_survey_dispatch.py`).

Every message keeps its exact text, so the expected texts in `devscene-flow-host/tests/test_catalog_dispatch.py` → `test_an_index_heading_without_exactly_one_block_is_refused` stay as they are.
