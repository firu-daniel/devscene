### Task 14 — Document the terminal run in the flow host's README

**Goal:** Let a contributor to the flow host find how a terminal run is driven, what it keeps, and which rules differ from a headless drive.

**Depends on:** Task 7 (`EngineRequest.screened_checklist`), Task 9 (the `run` and `returned` verbs), Task 12 (`flow-walker.sh` hands them off with `--flows` and `--main-repo`) and Task 13 (`cli/templates/state-dir/docs_catalog/README.md` → `## Checklist entry format (parse contract)`).

### Targets

- `devscene-flow-host/README.md`
- `devscene-flow-host/src/devscene_flow_host/records/docs_checklist.py`
- `devscene-flow-host/tests/test_docs_checklist.py`

**Work:**

- [ ] `## The command line`: the two verbs with their flags, the four printed actions with their keys, and the refusals of a `returned` call. Say that `flow-walker.sh` still never launches the run driver, and that the two verbs run the docs engine's own code in the call's process.
- [ ] `## The executor`: `TerminalExecutor` beside `ClaudeExecutor`. It starts nothing: it hands the prompt out, and judges the return by the same schema and outcome rules. Name the one difference in what can be judged, that a sub-agent's granted tools, cost and tokens are not in its result.
- [ ] `## What it reads, answers and keeps`: the record under `terminal_runs/` and why a step's results are replayed; the return files under `scratch/`; the rule that a typed `run` starts from the files on disk as a headless launch does; how the user's changes are told from the run's; and what cannot be told apart. Where the README lists the facts `run_engine` alone sets on `EngineRequest`, add `screened_checklist`, the digest of the checklist the run may commit, handed the documents row (Task 7).
- [ ] `docs_checklist.py` and `test_docs_checklist.py`, docstrings only: point at the format's new home in place of the plugin's instruction file.

**Verification:**

- Every symbol and path the new text names exists, checked by grepping each one.
- `git grep -n 'Checklist entry format' -- devscene-flow-host` shows only the new location.
- `## The layers` still describes each module's layer: `commands/terminal_run.py` parses, renders and picks the status, and the `terminal_*` modules of `host` do not print.
