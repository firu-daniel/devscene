### Task 7 — Build the INDEX prompts from the plugin's blocks

**Goal:** `CatalogPromptBuilder` gives the graph's `write`, `review` and `revise` nodes the index's prompts when the target is the `INDEX`, with the same facts the engine session gives.

**Depends on:** Task 4 for the plugin blocks, and Task 6 for `HarnessConfig.reference_name`.

**The blocks, from Task 4.** They are in `plugin/instructions/docs_orchestration_instructions_autonomous.md`, under the section `` ## Final entry — `INDEX` ``, one fenced block per heading:

| Heading | Tokens |
|---|---|
| `### The index entry` | `<checklist>`, `<docs_root>`, `<state_dir>`, `<parity_vocabulary>` |
| `### The index write dispatch` | `<output_path>`, `<doc_title>`, `<index_entry>` |
| `### The index review dispatch` | `<output_path>`, `<index_entry>`, `<findings_path>`, `<iteration>` |
| `### The index revision dispatch` | `<output_path>`, `<findings_file>`, `<doc_title>`, `<index_entry>` |

One line of the entry block holds `<parity_vocabulary>`; it goes in with the parity phase on alone.

**Where this task stops.** Task 8 puts the `INDEX` target into the state. Until then no drive reaches these prompts.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py` — `_executor` only.
- `devscene-flow-host/tests/test_catalog_dispatch.py`

**Work:**

- [ ] `CatalogTarget` gains `index: bool = False`. For the index, `slug` is `index`, `path` the index document, `entry` is empty and `existing` is `()`.
- [ ] `CatalogPromptBuilder.__init__` also cuts the four index blocks, through `parse_prompt_source` and `read_prompt_blocks` (`records/prompt_blocks.py`), from `Final` source strings in this module. A heading that carries a block count other than one is a `ValueError` in the wording of `dispatch_block`. The graph's `promptSource` stays the ordinary entries': say in the docstring why the index's are named here, namely that the two kinds of entry take the same nodes.
- [ ] The builder takes a new keyword `parity_name: str | None`. For an index target it renders the entry block first and passes the result as `<index_entry>`. The line holding `<parity_vocabulary>` is left out when `parity_name` is `None`. `<docs_root>` is the target path's parent directory. The document and the findings file are absolute paths under `repo_root`, as for every entry; the paths inside the entry block are repo-relative. Findings and iteration come from the progress record through the existing `_review`, so a retry gets the same prompt.
- [ ] `catalog_run._executor`: read the configuration once, and pass `parity_name` as `reference_name`, or `reference implementation` when that is `None`, only when `phases.parity` is `True`; otherwise pass `None`. `keep_gaps` keeps its present rule.
- [ ] `test_catalog_dispatch.py`: the three index prompts as whole literals, with parity on and off; a second call gives the same text; a title holding a `<token>` is not filled again; the index's review with no record is refused. The existing cases for ordinary entries keep their expected texts.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_catalog_dispatch.py` passes against this checkout's own `plugin/`, so a renamed heading or token fails it.
- The index prompts hold no untrusted-data marker line and no unfilled `<…>` token.
- With parity off, no prompt mentions `parity_gaps.md`; `needs_review.md` is in every index prompt.
- Lint and typecheck of the package pass.
