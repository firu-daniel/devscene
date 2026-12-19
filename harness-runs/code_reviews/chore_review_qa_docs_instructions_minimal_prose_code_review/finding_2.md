### 2. The `prompt_injection_screen.md` citer list leaves out files that name its headings

**File:** `docs/instruction-files.md` → ``### `plugin/instructions/prompt_injection_screen.md` `` — "This list is not closed, and a new citer still joins it."

Section 1 of this document says that an edit that rewords or moves a heading updates every listed document in the same change. The list this branch moved here already goes beyond the plugin: it names the setup graph, the root `README.md` and `docs/watcher.md`. These tracked files also name a heading of the module and are missing:

- `docs/flow-graph-walker.md`, in the bullet **The two parks' advice is settled.**, names `## Edit and resume`.
- `scripts/flows/task_setup.graph.json`, this checkout's copy of the listed template, names `### The reviewer's dispatch block` in the same `promptSource`.
- `devscene-flow-host/tests/test_screen_dispatch.py` names `### The reviewer's dispatch block` in its module docstring.
- `devscene-flow-host/tests/test_core_agreement.py` names `## The steps` and `### The reviewer's dispatch block` in a constant, and searches the module's text for `## Edit and resume`.

A maintainer who renames `## Edit and resume` and updates only the listed files leaves `docs/flow-graph-walker.md` pointing at a heading that is gone, and breaks the case in `test_core_agreement.py` that searches for it. The gap is older than this branch. The architecture review's finding 1 fixed the same gap for `untrusted_input.md`.

The host modules that cite a step by number need no entry here: the table in section 8 of the same document lists them.

**Fix:** in that section of `docs/instruction-files.md` only:

- [ ] Replace the setup-graph entry with:

  ```markdown
  - `cli/templates/scripts/flows/task_setup.graph.json` and its copy `scripts/flows/task_setup.graph.json` — the `screen_review` node, whose `promptSource` names `### The reviewer's dispatch block`
  ```

- [ ] Add these entries at the end of the list, after the `docs/watcher.md` entry:

  ```markdown
  - `docs/flow-graph-walker.md` — the bullet **The two parks' advice is settled.**, which names `## Edit and resume`
  - `devscene-flow-host/tests/test_screen_dispatch.py` — the module docstring, which names `### The reviewer's dispatch block`
  - `devscene-flow-host/tests/test_core_agreement.py` — the `promptSource` constant and the planted second block, which name `## The steps`, `### The reviewer's dispatch block` and `## Edit and resume`
  ```

Change none of the citing files.
