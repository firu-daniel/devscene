### 3. The `commands` layer works out a document's heartbeat iteration itself

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` → `_Call._iteration`, `return 0 if progress is None else progress.fixes`, and its use in `_Call._dispatch`, `node.heartbeat.replace('{iteration}', iteration)`.

**Rule:** `.claude/context/devscene-flow-host.md` → `## The internal layers`: "Reading a record into a value is `records`; answering a GraphScene protocol over it, or a harness rule over it, is `host`; parsing, rendering and exit statuses are `commands`." `.claude/context/conventions.md` → `### Where a new responsibility goes` adds: "A responsibility that already has a home does not get a second one."

**Problem:** Which number a documents-row heartbeat carries is a harness rule over the docs progress record. It already has a home in `host`: `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` → `DocsDocumentsExecutor.run` narrates `node.heartbeat.replace("{iteration}", str(record.fixes))`. The new command opens `DocsProgressStore`, reads `fixes` and applies the same rule a second time, with a comparison against `DOCS_CATALOG_PHASE.flow` to decide when it applies. Its docstring says so: "as the documents row's own heartbeat counts them". One call prints both results, the executor's as a `note:` line and the command's as the `heartbeat:` line.

The two agree today and no output is wrong, so this is a Should Fix.

**Fix:**

1. In `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py`, add two functions:
   - `document_heartbeat(node: DispatchNode, record: TargetProgress) -> str`, which returns the heartbeat with `{iteration}` replaced by `record.fixes`;
   - `agent_heartbeat(name: str, node: DispatchNode, progress: DocsProgressStore) -> str`, which returns `document_heartbeat` when `name` is in `DOCUMENT_NODES` and the store holds a record, and otherwise the heartbeat with `{iteration}` replaced by `0`.
2. In the same module, have `DocsDocumentsExecutor.run` narrate `document_heartbeat(node, record)`. Add one line to the module docstring's rule naming both functions.
3. In `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`, delete `_Call._iteration` and the `DOCS_CATALOG_PHASE` import. In `_dispatch`, take the text from `agent_heartbeat(agent.node, node, DocsProgressStore(...))` and append only the dispatch number there, which is rendering.
4. In `devscene-flow-host/tests/test_docs_documents_dispatch.py`, add a case for each branch of `agent_heartbeat`: a document node with a record, a document node with no record, and a node outside `DOCUMENT_NODES` while a record exists.

The printed lines do not change, so the expected values in `devscene-flow-host/tests/test_terminal_run.py` stay as they are.

**Deviations from plan:**

- `devscene-flow-host/README.md` → `## The layers` lists the host's names per module, so the two new functions were added to its `host/docs_documents_dispatch.py` entry.
- That the printed lines do not change rests on reading, not on a run: `devscene-flow-host/tests/test_terminal_run.py` was not edited, so its run is deferred to the Run gates phase. The screener's node, `screen`, is not in `DOCUMENT_NODES`, so it still gets iteration 0; the documents row's nodes read the same progress record as before.
