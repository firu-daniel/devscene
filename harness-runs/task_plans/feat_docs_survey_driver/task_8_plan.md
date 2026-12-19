### Task 8 — Dispatch the docs survey and write its answer to the target list

**Goal:** Add `host/docs_survey_dispatch.py`: the survey's prompt, and the executor that turns the agent's return into the list's task section before the walk moves on.

**Why the executor writes the file.** The return lives in memory only. Once the section is on disk, a drive that dies at any later point can commit it without a second survey.

**Depends on:**

- Task 1: the graph `cli/templates/scripts/flows/task_docs_survey.graph.json`, whose dispatch node `survey` declares the outcomes `targets`, `targets_none`, `phase_disabled`, `blocker` and `error`.
- Task 3: the one fenced block under `### The survey dispatch`, with the tokens `<names_command>`, `<diff_command>` and `<docs_root>`.
- Task 5: `host/docs_target_list.py` → `SurveyTarget(action, slug, output_path, reason, hints)`, `targets_section(surveyed, targets)`, `nothing_section(surveyed, reason)`, `with_section(text, branch, section)`. Each raises `ValueError` for a value the reader would refuse.
- Task 7: `host/docs_survey.py` → `SurveyRange(surveyed, names, names_command, diff_command)`.

**Where this task stops.** It never commits or ticks. Task 9 fills `DocsSurveyState` and commits the file.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` (new)
- `devscene-flow-host/tests/test_docs_survey_dispatch.py` (new)

**Work:**

- [ ] `DocsSurveyState`, a mutable dataclass with `range: SurveyRange | None = None` and `docs_root: str | None = None`, and `DocsSurveyPromptBuilder(graph, *, plugin_dir, state)`, modelled on `host/screen_dispatch.py` → `ScreenPromptBuilder`: it cuts each dispatch node's block at construction, needs exactly one, and fills the three tokens in one pass at each call. With no range or no docs root it raises `ValueError` before any launch.
- [ ] `write_section(*, repo_root, state_dir, branch, section) -> None`: append the section to the list on disk (`records/branch_artifacts.py` → `DOCS_TARGETS`) with `with_section`, and write it whole through `replace_file`. Task 9 uses it too.
- [ ] `DocsSurveyExecutor(inner, *, graph, documents, state, repo_root, main_repo, state_dir, branch, home, narrate, observations)`, whose `run` narrates the node's heartbeat as `host/statistics_step.py` → `StatisticsExecutor` does, then acts on the inner result:
  - `targets`: one `SurveyTarget` per item of the return's `targets`, `hints` from `entry_hints`, an entry for `<docs_root>/INDEX.md` last; write the section. `targets_none`: write `nothing_section` with the return's `reason`.
  - Clean every value first with `rewrite_machine_paths`, then `scrub_absolute_paths` with `roots` the names directly under `/`, as `host/clarification_digest_step.py` → `_cleaner` does. Then refuse a path that is absolute, holds a `..` segment or is not under `<docs_root>/`.
  - A refused value, a builder's `ValueError`, and an outcome the node does not declare (such as `written`) are each `Failed("infra", <one line>)`, so GraphScene retries the survey a bounded number of times and an unexpected outcome never faults the run.
  - An `OSError` on the write is `Failed("agent", <one line>)`.
  - `phase_disabled` and `blocker` are returned unchanged.
- [ ] Log every failure before returning: `D: the docs survey failed: {cause}` for each `Failed` but `undelivered`, and `D: no docs survey: {cause}` with one `silent-failure` observation for `phase_disabled` (its `reason`) and `blocker` (its `blocker`). Flatten causes with `one_line`.
- [ ] `test_docs_survey_dispatch.py`, with a stub inner executor: the prompt over the real plugin file; the section written for `targets`, for `targets_none` and with INDEX last; a list that already has a title; each refused value with nothing written; an undeclared outcome; a machine path taken out of a reason; `undelivered` returned with no line; each log line and observation.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_dispatch.py` passes.
- After a `Failed` result the list on disk is byte-identical to what it was before the call.

**Deviations from plan:**

- The plan refuses a path that is absolute, holds `..` or is not under `<docs_root>/`. One more is refused: a path that carries a label the cleaning left. An absolute path into the main checkout is cleaned to `docs/guide.md (main checkout)`, which passes the three planned checks and names no real file.
- **Assumption:** a return whose document is missing, or lacks a field the schema requires, is `Failed("infra", …)` like a refused value. The plan does not name the case; it is reversible because it is one `ValueError` route.
