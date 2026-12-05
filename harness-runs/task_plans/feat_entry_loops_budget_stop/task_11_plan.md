### Task 11 — Build the loop's implementer and reviewer prompts and its executor wrapper

**Goal:** Give a loop row the two pieces that sit around each `layer-implementer` and `layer-reviewer` dispatch.

- **`LoopPromptBuilder`** — the `AgentPromptBuilder` the loop hands `ClaudeExecutor`. It builds each prompt in the forms `plugin/agents/layer-implementer.md` → `## Invocation contract` and `plugin/instructions/unit_loop_core.md` → `### Per-unit review step` fix, from the index's first open entry and the `layer` and `iteration` counters the `Dispatch` carries.
- **`EntryLoopExecutor`** — a `graphscene.Executor` over the inner one. It does three things:
  - narrates the unit loop's heartbeat before each dispatch;
  - remembers each layer's last review `FAIL` findings file, for the fix prompt;
  - adds the implementer's flags and its disposition or already-passing cause to the unit's progress line.

The prompt texts are package data, never string literals joined in code (`harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*).

**Depends on:** Tasks 8 and 10.
- **Task 8:** `records/readiness.py` → `read_readiness` (`ReadinessEntry.word`, `.id`, `.title`, `.layers`, `.position`), and `records/config.py` → `HarnessConfig.layers`, a tuple of `LayerConfig(name, path, conventions)`.
- **Task 10:** `host/entry_loop.py` → `first_open_unit(entries) -> ReadinessEntry | None`, `LoopRow` (`row`, `index`, `word`, `detail_file`, `heading_in_index`, `findings_folder`, `review_first_line`, `unit_label`, `implementer_extras`), `loop_path`, `LAYER_COUNTER`, `ITERATION_COUNTER` and `UnitNotes` (`add`, `drain`).

**What this task hands on:** Task 14 constructs both classes, the builder with the same `FindingsMemory` the executor writes, and passes `NodeSessions.return_document` as `documents`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/implement.md`, `fix.md`, `review.md` (new)
- `devscene-flow-host/tests/test_loop_prompts.py` (new)

**Work:**

- [ ] `host/loop_templates/`, package data beside the module, read through `importlib.resources.files` as `host/ledger_creation.py` reads `ledger_templates/`.
  - `implement.md`: `Implement <heading> from <detail_file>.<extras>`.
  - `fix.md`: `Fix <heading> per <findings_file> from <detail_file>.`
  - `review.md`: the per-unit review block's lines, `<review_first_line>`, `task_file: <detail_file>`, `task_heading: <heading>`, `findings_folder: <findings_folder>` and `iteration: <review_index>`.
  - Each template then carries the three dispatch values `layer-implementer` and `layer-reviewer` read out of the prose: `layer: <layer>`, `layers[].path: <layer_path>` and `layers[].conventions: <layer_conventions>`.
- [ ] `host/loop_prompts.py` → `LoopPromptBuilder(row, *, repo_root, state_dir, branch, findings: FindingsMemory)`, whose `__call__(dispatch) -> str` builds each prompt as follows.
  - **The unit** is the first open entry. Its layer is `entry.layers[dispatch.counters[LAYER_COUNTER]]`, with that layer's `LayerConfig`.
  - **`<heading>`** is the detail file's first `### ` line without its `### `, or with `heading_in_index` the index's `### <id>. ` line.
  - **`<extras>`** is `""`, or a newline and `implementer_extras` rendered through `loop_path`.
  - **`<review_index>`** is one past the highest `review_<n>.md` in the rendered findings folder, `0` when the folder is absent or holds none.
  - **Which template.** `layer-reviewer` takes `review.md`. `layer-implementer` takes `implement.md` at iteration 0, and `fix.md` above it, with `<findings_file>` the `FindingsMemory` entry for that layer. A fix iteration with no recorded findings file is a `ValueError`. Any other agent is a `ValueError`.
  - The tokens are replaced over the whole text; every other `<…>` stays literal.
- [ ] `FindingsMemory`, with `record(layer: str, path: str)` and `last(layer: str) -> str | None`, and `EntryLoopExecutor(inner, *, row, repo_root, state_dir, branch, notes: UnitNotes, findings: FindingsMemory, documents: Callable[[str], Mapping[str, object] | None], narrate)`. Its `run(dispatch)`:
  - narrates `[<row> · <unit label> · <layer> · iter <iteration>] → <agent>` before delegating, e.g. `[A · Task 3 · cli · iter 0] → layer-implementer`;
  - on a `layer-reviewer` `Completed` whose outcome is `FAIL`, records its `detail`. `host/session_stream.py` resolves that detail against the session's `cwd`, so it is absolute; record it repo-relative when it sits under `repo_root`. A `FAIL` with no `detail` becomes `Failed("infra", "FAIL carries no findings_file")`, as `host/planning_executor.py` treats a verdict without one.
- [ ] After a `layer-implementer` `Completed`, `EntryLoopExecutor` reads `documents(dispatch.node)`.
  - It adds each string item of `flags` to `notes`.
  - For an outcome of `prohibited` it adds `dispositioned: <cause>`, and for `already_passing` it adds `already passing: <cause>`, `<cause>` being the document's `cause`. Only the first such clause per unit is kept, with `dispositioned` before `already passing`, as `unit_loop_core.md` → step 6's *"One clause, one cause"* states.
  - The module docstring opens on *"The rule:"*: each prompt is built from the index's first open entry and the `layer` and `iteration` counters the `Dispatch` carries, and the one-clause precedence above holds, citing `unit_loop_core.md` step 6. It then lists under *"Deliberately not covered"*: choosing the unit (`host/entry_loop.py` → `first_open_unit`), the commit and its progress line (`host/entry_loop.py` → `EntryLoopFunctions`'s `commit_entry` function node), and delivering an answered escalation's text to the implementer.
- [ ] `tests/test_loop_prompts.py`, opening on its rule. It plants an index, a detail file, a config with two `layers` and a findings folder holding `review_0.md` under `tmp_path`, and hand-builds `graphscene.Dispatch` values. Every expected prompt is a literal written from the templates.
  - The implement prompt of a two-layer `Finding` at layer counter 1 names the second layer's path and conventions.
  - The fix prompt carries the recorded findings path.
  - The review prompt's `iteration: 1`.
  - An in-test inner executor returns `Completed("FAIL", <an absolute path under tmp_path>)`, and the memory then holds the repo-relative path.
  - Flags and the first disposition land in `UnitNotes` and a second cause does not.
  - The heartbeat line is exact.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes.
- The FAIL-detail case feeds an absolute path, the value `host/session_stream.py` emits, never a repo-relative stand-in (`harness-runs/lessons.md` → *"test with the values its producer actually emits"*).
