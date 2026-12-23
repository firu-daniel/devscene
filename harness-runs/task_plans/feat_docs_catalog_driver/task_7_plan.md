### Task 7 — Build the catalog prompts

**Goal:** Fill the three catalog dispatch blocks for one checklist entry, so the writer and the reviewer get the facts the engine session gives them today.

**Depends on:**

- Task 2, whose blocks carry the tokens `<doc_type>`, `<doc_slug>`, `<output_path>`, `<existing_doc>`, `<checklist>`, `<doc_title>`, `<entry>`, `<findings_file>`, `<findings_path>` and `<iteration>`.
- Task 3, whose graph has the dispatch nodes `write`, `review` and `revise`.
- Task 4, whose `CatalogEntry` has `slug`, `doc_type`, `output_path`, `title` and `entry`.
- Task 6, whose executor reads `state.target`, needing its `slug` and `path`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_dispatch.py` (new)
- `devscene-flow-host/tests/test_catalog_dispatch.py` (new)

**Work:**

- [ ] Define `CatalogTarget`, frozen: `slug`, `path` (repo-relative), `doc_type`, `title`, `entry`, `existing` (repo-relative paths), `digest` and `line`, the entry's place in the checklist. Define `CatalogState`, which Task 9 fills: `target: CatalogTarget | None = None`, and `left: bool = False`, set when an entry stays open and ends the run.
- [ ] Add `CatalogPromptBuilder(graph, *, plugin_dir, repo_root, state_dir, branch, state, progress)`, an `AgentPromptBuilder`. It cuts the three blocks at construction with `host/docs_survey_dispatch.py` → `dispatch_block`, and fills each in one pass with `render_loop_template`, so a token inside the entry's own text is never filled.
- [ ] Give the agents absolute paths under `repo_root` for the document, the existing documents and the findings file. Join several existing documents by `, `, and take the whole `existing_doc` line out when there is none. `<checklist>` is the checklist's repo-relative path.
- [ ] Take the findings file from the progress record's `review_path`, and `<iteration>` from the index in that file's name, as today. A retried dispatch then gets the same prompt. No target, no record, or a record with no review file where the node needs one, is a `ValueError` before any launch.
- [ ] Test the three whole prompts against literals, cut from the real plugin document: a plain entry, a refresh and a merge of two documents. Test an entry whose text holds `<output_path>`, and each `ValueError`.

**Verification:**

- `devscene-flow-host/tests/test_catalog_dispatch.py` passes.
- In every prompt the title and the entry stand between the two untrusted-data markers, and no token of the block is left unfilled.
