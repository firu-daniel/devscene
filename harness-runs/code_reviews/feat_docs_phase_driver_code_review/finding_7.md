### 7. The one-block prompt cutter is copied from the survey's dispatch module

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` → `_block`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `DocsSurveyPromptBuilder.__init__`

**Problem.** `_block` repeats the survey builder's steps: find the dispatch node, require its `promptSource`, read the heading's blocks, require exactly one, with the same three messages but for the class name. `docs_documents_dispatch.py` already imports other names from that module. `.claude/context/conventions.md` → `### Where a new responsibility goes` states: "Before adding a copy of anything, grep for it, and import the owner instead". Both copies behave the same today, hence Should Fix.

**Fix.**

1. Move `_block` to `docs_survey_dispatch.py` as a public function:
   ```python
   def dispatch_block(graph: FlowGraph, plugin_dir: Path, name: str, *, builder: str) -> str:
   ```
   Its body is `_block`'s, with `builder` in place of the literal `DocsDocumentsPromptBuilder` in each message.
2. In `DocsSurveyPromptBuilder.__init__`, set `self._block = dispatch_block(graph, plugin_dir, SURVEY_NODE, builder="DocsSurveyPromptBuilder")` and delete the inline steps.
3. In `docs_documents_dispatch.py`, delete `_block`, import `dispatch_block`, and pass `builder="DocsDocumentsPromptBuilder"`. Remove the imports that only `_block` used.

Leave the cutters of `agent_prompts.py`, `screen_dispatch.py` and `gates_dispatch.py` as they are: they are outside this branch's change.

**Verification:** the type check is clean. Every message stays byte-identical, so no test changes.

**Deviations from plan:** Two additions the fix does not name: `dispatch_block` is listed beside its module's other public names in `devscene-flow-host/README.md` → `## The layers`, and the `ValueError` rule in `docs_survey_dispatch.py`'s module docstring moved from `DocsSurveyPromptBuilder` to `dispatch_block`.
