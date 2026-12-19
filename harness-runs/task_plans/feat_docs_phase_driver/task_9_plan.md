### Task 9 — Dispatch the writer and the reviewer and keep what they answer

**Goal:** Add `host/docs_documents_dispatch.py`: the prompts of the graph's nodes `write`, `review`, `revise` and `index`, and the executor that records each answer before the walk moves on.

**Constraint.** An answer is on disk before its node completes, so a drive that ends right after it loses nothing. No answer faults the run.

**Depends on:**

- Task 2, the nodes: `write`, `revise` and `index` dispatch `docs-writer` and declare `written`, `phase_disabled`, `blocker`, `error`; `review` dispatches `docs-reviewer` and declares `PASS`, `FAIL`, `phase_disabled`, `blocker`, `error`.
- Task 3, one fenced block under each `promptSource` heading. Tokens: `<action>`, `<slug>`, `<output_path>`, `<reason>`, `<hints>`, `<names_command>`, `<diff_command>`, `<findings_file>`, `<findings_path>`, `<iteration>`, `<written_documents>`, `<state_dir>`.
- Task 5: `DocsTarget`. `records/survey_range.py` → `SurveyRange(surveyed, names, names_command, diff_command)`.
- Task 7: `TargetProgress`, its step constants, `DocsProgressStore.read()` / `write()`, `document_digest(path)`.
- Task 8: `next_review_path(repo_root, state_dir, slug)`.

**Where this task stops.** Task 10 fills the state and writes the first progress record of a target, with the step `open`, before any dispatch. Task 11 commits.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` (new)
- `devscene-flow-host/tests/test_docs_documents_dispatch.py` (new)

**Work:**

- [ ] `DocsDocumentsState`, a mutable dataclass: `target: DocsTarget | None`, `range: SurveyRange | None`, `written: tuple[DocsTarget, ...]`, the section's written documents, for the index. `DocsDocumentsPromptBuilder(graph, *, plugin_dir, state, progress, state_dir)` cuts the four blocks at construction and fills them in one pass, as `DocsSurveyPromptBuilder` does. `<findings_path>` and `<findings_file>` are the progress record's `review_path`, and `<iteration>` is its `fixes`, so a retried dispatch gets the same prompt. A missing state is a `ValueError` before any launch.
- [ ] `DocsDocumentsExecutor(inner, *, graph, documents, state, progress, repo_root, main_repo, state_dir, home, narrate, observations)`. `run` narrates the node's heartbeat, `{iteration}` being the record's `fixes`, and `D: docs target {slug}: {path}`, then acts on the inner result:
  - `written` needs a `doc_path` naming the target's path, relative or under the worktree, and a regular file there. From `write` and `revise` the record becomes step `written` with a new digest, a new `review_path` from `next_review_path`, no cause, and one more in `fixes` after `revise`. From `index` it becomes step `passed`.
  - `PASS` makes the record `passed`. `FAIL` needs a non-empty file at `review_path` and makes it `failed`, with the review's `summary`. Both clear `cause`, since a cause left on a `failed` record means the revision could not be made, and add `missed_docs` to `missed`, without duplicates.
  - `phase_disabled` and `blocker` put their `reason` or `blocker` in `cause` and are returned unchanged.
  - A missing field, a wrong path, a missing file and an outcome the node does not declare are `Failed("infra", <one line>)`, which GraphScene retries a bounded number of times. An `OSError` is `Failed("agent", …)`. Every `Failed` but `undelivered` puts its reason in `cause`.
- [ ] Keep the reports. Each `notes` item of the writer is one log line. A note opening with `docs_survey_dispatch.UNTRUSTED_REPORT_PREFIX`, and a reviewer's `summary` holding that text anywhere, is added to `reports`, whatever the verdict.
- [ ] Clean every text taken from a return or from the inner result's failure reason in one helper, before it is compared, logged, put in a `Failed` reason or kept in `cause`, `summary`, `missed` or `reports`:
  - flatten it with `one_line`;
  - make it encodable with `.encode("utf-8", errors="replace").decode("utf-8")`, as `host/docs_survey_dispatch.py` → `_report_notes` does. A session's JSON can carry a lone surrogate, which would make the log write here, and Task 11's writes of the target list and `needs_review.md`, raise `UnicodeEncodeError`;
  - pass it through `machine_path_cleaner`, since it ends up in committed files. `doc_path` skips this step until it has been compared, since it may be an absolute path under the worktree. Compare it as text before any file is looked up.

  Log each failure as `D: docs {node} of {slug} failed: {cause}`.
- [ ] `test_docs_documents_dispatch.py`, with a stub inner executor: the four prompts whole, over the real plugin file; the record after each outcome of each node; a `doc_path` given as an absolute path; each refused answer with the record's step unchanged; a retry's prompt equal to the first; reports from notes and from a `PASS` summary; a machine path taken out of a cause; a lone surrogate (`\ud83d`) in a `blocker`, in a `FAIL` summary, in a writer's note that opens with `UNTRUSTED_REPORT_PREFIX`, in a `missed_docs` slug, in a `doc_path` and in an inner failure's reason, each with every text of the record encodable as UTF-8 and the log line written by a `narrate` that appends to a file opened as UTF-8; `undelivered` passed on with nothing recorded.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_documents_dispatch.py` passes.
- No path through the executor raises for anything an agent returned, a lone surrogate included, and every text it logs or keeps in the progress record can be encoded as UTF-8.

**Deviations from plan:**

- **Assumption:** the plan gives the executor `observations` without saying what it adds. It adds one `agent-contract` observation the first time a report is kept, as the survey's executor does; `phase_disabled` and `blocker` add none, since Task 11's `close` adds the `silent-failure` one. Reversible: one call.
- **Assumption:** reports and notes are kept from a refused answer too, once each, so a retry that does not repeat a report does not lose it. Reversible: the order of two statements.
- **Assumption:** a symbolic link at the target's path is not a regular file, as Task 8's `put_back` refuses one. Reversible: one condition.
- **Assumption:** an `index` answer also gets the new digest and clears `cause`, since Task 10 trusts a `passed` record only with its document's digest. Reversible: two fields.
- **Assumption:** each line of `<written_documents>` is `- <slug> · <action> · <path>`, the plan and the plugin giving the fields but no format. Reversible: one constant.
