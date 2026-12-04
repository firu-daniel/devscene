### Task 6 — Add the screen's prompt builder and reply sink, and `reply_text` in `session_stream`

**Goal:** Give the setup row's `ClaudeExecutor` two things. The first is an agent-prompt builder that cuts the `screen_review` node's block from its `promptSource` and fills it for the file `screen_plan` chose. The second is a usage sink that, for a `Completed` reviewer session, writes the session's final reply verbatim where `prompt-injection-screen.sh verdict` reads it. Together they keep the script as the return's only reader.

**Depends on:**

- **Task 2.** `plugin/instructions/prompt_injection_screen.md` → `## The steps` → `### The reviewer's dispatch block` holds one fenced block whose only placeholders are `<repo-relative path>`, `<engine>` and `<branch>`.
- **Task 3.** It provides `host/screen_calls.py` → `verdict_file_path(state_dir, branch)` and `SCREEN_AGENT`.
- **Task 5.** It provides `host/screen_functions.py` → `ScreenState`, whose `target: ScreenTarget(path, sha) | None` is set by `screen_plan` before the dispatch.

**Where this layer stops.** This task builds the two parts. Constructing `ClaudeExecutor` with them, and acting on the node's result, is **Task 7**'s (`host/setup_run.py`). Parsing the verdict is the script's, through **Task 5**'s `screen_verdict`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/session_stream.py`: `reply_text`
- `devscene-flow-host/tests/test_session_stream.py`
- `devscene-flow-host/src/devscene_flow_host/host/screen_dispatch.py` (new)
- `devscene-flow-host/tests/test_screen_dispatch.py` (new)

**Work:**

- [ ] **`session_stream.py`.**
  - Add `reply_text(stream: str) -> str | None`: the `result` string of the last `result` event, read as `judge_session` reads its events, verbatim, or `None` when there is no such event or its `result` is not a string.
  - Add it to the docstring's rule.
  - `test_session_stream.py` adds cases over the suite's real-shaped events (`tests/session_events.py`):
    - a reply with prose and a fenced block is returned byte-for-byte;
    - no `result` event gives `None`;
    - a non-string `result` gives `None`.
- [ ] **`screen_dispatch.py`: `ScreenPromptBuilder(graph, *, plugin_dir, state, engine, branch)`.** It is the `AgentPromptBuilder` for the setup graph.
  - Construction cuts each dispatch node's block through `records/prompt_blocks.py` → `parse_prompt_source` / `read_prompt_blocks`. It raises `ValueError` for a node with no `promptSource`, or with a block count other than 1, as `CorePromptBuilder` refuses.
  - `__call__(dispatch)` returns the block with these replacements:
    - `<repo-relative path>` → `state.target.path`;
    - `<engine>` → `engine`;
    - `<branch>` → `branch`.
  - It appends nothing else: no pairs and no `context_notes:` line (`prompt_injection_screen.md` step 3).
  - With `state.target` `None`, it raises `ValueError("the screen holds no target for '<node>'")` before any launch.
  - **Per-target, never per-dispatch.** `__call__` reads `state.target` afresh on **every** call and rebuilds the text from the cut block. It keeps no cache keyed on the dispatch alone. The same dispatch with the same target gives the same text because the build is deterministic, not because of a cache. The returned prompt always names the file `state.target` holds at the moment of the call.
    - Why: a setup-graph `Dispatch` carries no per-file value. Its `prompt_variant` is `None` (no `prompts`), its `counters` are empty, it has no round, and `closed_round` is `()` (`graphscene/src/graphscene/model/walk_actions.py` → `Dispatch`). So every `screen_review` dispatch of a drive equals every other one, and dispatch equality cannot tell two files apart.
    - Do **not** copy `CorePromptBuilder.__call__`'s `for built, text in self._built: if built == dispatch: return text` (`host/agent_prompts.py`). Built that way, the second file of a drive would be dispatched with the first file's prompt. `screen_verdict` would then run `verdict --path <file 2>` over a reply about file 1, and `record_screened` would record file 2 as `SAFE` although no reviewer read it.
- [ ] **`screen_dispatch.py`: `ScreenReplySink(inner: UsageSink, *, repo_root, state_dir, branch)`.**
  - `record(usage)` runs first when `usage.agent` is `SCREEN_AGENT`, `usage.result` is `Completed` and `reply_text(usage.stream)` is not `None`. It then writes that text to `repo_root / verdict_file_path(state_dir, branch)`, creating the directory, through a temporary file in the same directory and `os.replace`.
  - Then it calls `inner.record(usage)` unchanged, on every path.
  - It writes nothing for any other agent or result.
  - The module docstring's rule names `prompt_injection_screen.md` step 3, whose verdict file holds "the reply alone" as one form the script accepts. Its *"Deliberately not covered"* names the verdict parse, which is the script's.
- [ ] **`test_screen_dispatch.py`.** The header opens *"The rule this file exists to enforce"*. It loads the real `cli/templates/scripts/flows/task_setup.graph.json` and the real `plugin/` directory as read-only input. It asserts:
  - the built prompt is exactly the four lines with the planted target's path, `task` and the branch;
  - no target raises the `ValueError` above;
  - **two targets, one dispatch:** build a prompt for a `Dispatch`, set `state.target` to a second `ScreenTarget` with a different path, and build again from the **same** `Dispatch` value. The second prompt names the second path and not the first;
  - the sink writes a `Completed` reviewer usage's reply verbatim at the verdict path and forwards to a recording inner sink;
  - a `Failed` usage writes no file and is still forwarded.

  Expected literals come from the plugin block's text and the task contract.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_session_stream.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_dispatch.py` passes.
