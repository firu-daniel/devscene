### Task 2 — Move the digest keys and statistics failure titles to `records`, and read a round's docs targets

**Goal:** Let `devscene-run-report` count a digest's blocks, recognise the statistics step's failure titles, and read a round's docs targets, by moving the first two into `devscene_flow_host.records` and widening the third.

**Where this task stops.** The driver writes and reads exactly what it does today. The readers that use these names are Tasks 5's and 6's. Only the titles are shared: the function that finds a failure's cause in an observations file serves the run summary alone, so Task 6 defines it in `devscene_run_report.records` and this task adds none.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/digest_keys.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/statistics_failures.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`
- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest.py`, `host/agent_prompts.py` and `host/statistics_step.py`
- `devscene-flow-host/tests/test_digest_keys.py` (new), `tests/test_statistics_failures.py` (new), `tests/test_docs_targets.py` and `tests/test_clarification_digest.py`

**Work:**

- [ ] `digest_keys.py`: move `digested_indices(text: str) -> frozenset[int]` here with its two patterns and its marker padding, and the constant `UNTRUSTED_END_MARKER`. `host/agent_prompts.py` re-exports the constant and `host/clarification_digest.py` re-exports the function, each in the `import X as X` form `host/observations.py` uses for `OBSERVATIONS_DIRECTORY`, so no other importer changes. The docstring carries the function's rule: a key is a line at column 0 opening `## question_<n>`, with or without text after the number, outside quoted text.
- [ ] `statistics_failures.py`: move the four observation titles `host/statistics_step.py` passes to `observations.add` into named `Final`s, with `STATISTICS_FAILURE_PROBLEMS` as the tuple of all four: *The statistics writer wrote no branch statistics*, *The statistics writer reported a file it did not write*, *The statistics writer reported an update it did not make*, *The branch statistics were written but not committed*. `statistics_step.py` imports them. The module holds these constants and nothing else; its docstring names who writes the titles (`host/statistics_step.py`) and who matches them (the run summary's reader in `devscene-run-report`).
- [ ] `docs_targets.py`: `read_docs_targets`, `parse_docs_targets` and `parse_docs_section` take a keyword `run: str = TASK_RUN`, with `TASK_RUN = "task"`, and read the section `## Survey — <run>`. Add `review_round_run(number: int) -> str`, `user_review round <n>`, the form `plugin/instructions/docs_phase_instructions.md` → `## The target list` gives a round. Every error message names the heading that was read. With the default, every answer and message stays the same. Correct the docstring's *"Deliberately not covered"* entry on a round's section.
- [ ] Tests. Move the `digested_indices` cases to `test_digest_keys.py` with their expected values unchanged, and keep the `append_blocks` cases where they are. For the failures: `STATISTICS_FAILURE_PROBLEMS` equals the four titles written as literals. For the docs targets: a list holding a task section and rounds 1 and 2 gives each run its own targets, a missing round's section is `NoDocsTargetList`, and a malformed round section names that heading.

**Verification:**

- Every existing case in `test_docs_targets.py` is unedited and passes.
- `grep -rn "The statistics writer\|The branch statistics were written but" devscene-flow-host/src` finds the titles in `records/statistics_failures.py` alone.
- No module under `records/` imports `host` or `graphscene`.

**Deviations from plan:**

- `records/digest_keys.py` also holds `untrusted_end_line(source)`, formerly `host/clarification_digest.py` → `_end_marker`: `digested_indices` and the block writer both need it, and `records` cannot import `host`.
- **Assumption:** *"Every error message names the heading that was read"* and *"With the default, every answer and message stays the same"* conflict for the four messages that name no heading today. The task run's keep their wording; a round's end in `, in '## Survey — user_review round <n>'`. Reversible: it is one suffix in `_parse`, and no caller matches the text.
